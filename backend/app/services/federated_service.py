from __future__ import annotations

import math
import random
import time

import numpy as np

from app.schemas.federated import (
    FLFeatureComparison,
    FederatedTrainResponse,
    FLPerformanceMetrics,
    RegressionMetricsComparison,
)
from app.services.dataset_service import dataset_service
from app.services.he_service import he_service


class FederatedService:
    def train(self, request) -> FederatedTrainResponse:
        modeling_frame, resolved_target = dataset_service.get_modeling_frame(
            dataset_name=request.dataset_name,
            features=request.features,
            target_field=request.target_field,
        )

        train_frame, test_frame = self._split_train_test(
            modeling_frame, request.seed, request.test_ratio,
        )

        train_rows = len(train_frame)
        test_rows = len(test_frame)

        x_train, y_train, means, scales = self._build_design_matrix(
            train_frame, request.features, resolved_target,
        )
        x_test, y_test, _, _ = self._build_design_matrix(
            test_frame, request.features, resolved_target,
            means=means, scales=scales,
        )

        partition_preview = dataset_service.partition_preview(
            dataset_name=request.dataset_name,
            party_count=request.party_count,
            seed=request.seed,
            strategy=request.strategy,
        )

        partitions = self._partition_dataframe(
            train_frame, request.features, resolved_target,
            request.party_count, request.seed, request.strategy,
        )

        secure_start = time.perf_counter()
        local_compute_total = 0.0
        encryption_total = 0.0
        aggregation_total = 0.0
        decryption_total = 0.0

        n_features = len(request.features) + 1
        global_weights = np.zeros(n_features, dtype=float)
        round_losses: list[float] = []

        for _round in range(request.rounds):
            encrypted_gradient = None
            encrypted_count = None

            for party_x, party_y in partitions:
                local_start = time.perf_counter()
                predictions = party_x @ global_weights
                error = predictions - party_y
                local_gradient = party_x.T @ error
                local_count = float(party_x.shape[0])
                local_compute_total += self._elapsed_ms(local_start)

                encryption_start = time.perf_counter()
                encrypted_local_grad = he_service.encrypt_vector(local_gradient.tolist())
                encrypted_local_count = he_service.encrypt_number(local_count)
                encryption_total += self._elapsed_ms(encryption_start)

                aggregation_start = time.perf_counter()
                encrypted_gradient = (
                    encrypted_local_grad
                    if encrypted_gradient is None
                    else he_service.add_vectors(encrypted_gradient, encrypted_local_grad)
                )
                encrypted_count = (
                    encrypted_local_count
                    if encrypted_count is None
                    else he_service.add_ciphertexts(encrypted_count, encrypted_local_count)
                )
                aggregation_total += self._elapsed_ms(aggregation_start)

            decryption_start = time.perf_counter()
            aggregated_gradient = np.array(
                he_service.decrypt_vector(encrypted_gradient), dtype=float,
            )
            total_count = he_service.decrypt_number(encrypted_count)
            decryption_total += self._elapsed_ms(decryption_start)

            avg_gradient = aggregated_gradient / total_count
            regularization = np.zeros_like(global_weights)
            regularization[1:] = global_weights[1:] * request.l2_lambda
            global_weights -= request.learning_rate * (avg_gradient + regularization)

            train_pred = x_train @ global_weights
            round_mse = float(np.mean((y_train - train_pred) ** 2))
            round_losses.append(round_mse)

        secure_elapsed = self._elapsed_ms(secure_start)

        plain_start = time.perf_counter()
        plain_weights = self._train_plain(
            x_train, y_train,
            learning_rate=request.learning_rate,
            rounds=request.rounds,
            l2_lambda=request.l2_lambda,
        )
        plain_elapsed = self._elapsed_ms(plain_start)

        secure_test_pred = x_test @ global_weights
        plain_test_pred = x_test @ plain_weights

        secure_metrics = self._regression_metrics(y_test, secure_test_pred)
        plain_metrics = self._regression_metrics(y_test, plain_test_pred)

        return FederatedTrainResponse(
            dataset_name=request.dataset_name,
            target_field=resolved_target,
            features=request.features,
            party_count=request.party_count,
            strategy=request.strategy,
            learning_rate=request.learning_rate,
            rounds=request.rounds,
            train_rows=train_rows,
            test_rows=test_rows,
            intercept=self._comparison(global_weights[0], plain_weights[0]),
            coefficients={
                feat: self._comparison(global_weights[i + 1], plain_weights[i + 1])
                for i, feat in enumerate(request.features)
            },
            test_metrics=RegressionMetricsComparison(
                mse=self._comparison(secure_metrics["mse"], plain_metrics["mse"]),
                rmse=self._comparison(secure_metrics["rmse"], plain_metrics["rmse"]),
                mae=self._comparison(secure_metrics["mae"], plain_metrics["mae"]),
                r2=self._comparison(secure_metrics["r2"], plain_metrics["r2"]),
            ),
            round_losses=[round(v, 6) for v in round_losses],
            partition_preview=partition_preview,
            performance=FLPerformanceMetrics(
                secure_total_ms=round(secure_elapsed, 4),
                plain_total_ms=round(plain_elapsed, 4),
                local_compute_total_ms=round(local_compute_total, 4),
                encryption_total_ms=round(encryption_total, 4),
                aggregation_total_ms=round(aggregation_total, 4),
                decryption_total_ms=round(decryption_total, 4),
            ),
        )

    @staticmethod
    def _split_train_test(frame, seed: int, test_ratio: float):
        n = len(frame)
        indices = list(range(n))
        random.Random(seed).shuffle(indices)
        test_size = max(1, int(n * test_ratio))
        test_indices = indices[:test_size]
        train_indices = indices[test_size:]
        train_frame = frame.iloc[train_indices].reset_index(drop=True)
        test_frame = frame.iloc[test_indices].reset_index(drop=True)
        return train_frame, test_frame

    @staticmethod
    def _build_design_matrix(frame, features, target_field, means=None, scales=None):
        x = frame[features].to_numpy(dtype=float)
        if means is None:
            means = x.mean(axis=0)
            scales = x.std(axis=0)
            scales[scales == 0] = 1.0
        x_scaled = (x - means) / scales
        x_augmented = np.hstack([np.ones((x_scaled.shape[0], 1)), x_scaled])
        y = frame[target_field].to_numpy(dtype=float)
        return x_augmented, y, means, scales

    @staticmethod
    def _partition_dataframe(frame, features, target_field, party_count, seed, strategy):
        n = len(frame)
        indices = list(range(n))
        if strategy == "iid":
            random.Random(seed).shuffle(indices)
            party_indices: list[list[int]] = [[] for _ in range(party_count)]
            for i, idx in enumerate(indices):
                party_indices[i % party_count].append(idx)
        else:
            sorted_indices = sorted(
                indices, key=lambda i: float(frame.iloc[i][target_field]),
            )
            party_indices = []
            base_size, remainder = divmod(len(sorted_indices), party_count)
            start = 0
            for i in range(party_count):
                size = base_size + (1 if i < remainder else 0)
                party_indices.append(sorted_indices[start:start + size])
                start += size

        x_full = frame[features].to_numpy(dtype=float)
        means = x_full.mean(axis=0)
        scales = x_full.std(axis=0)
        scales[scales == 0] = 1.0
        x_scaled = (x_full - means) / scales
        x_augmented = np.hstack([np.ones((x_scaled.shape[0], 1)), x_scaled])
        y_full = frame[target_field].to_numpy(dtype=float)

        partitions = []
        for party_idx_list in party_indices:
            if not party_idx_list:
                continue
            px = x_augmented[party_idx_list]
            py = y_full[party_idx_list]
            partitions.append((px, py))
        return partitions

    def _train_plain(self, x, y, learning_rate, rounds, l2_lambda):
        weights = np.zeros(x.shape[1], dtype=float)
        for _ in range(rounds):
            predictions = x @ weights
            error = predictions - y
            gradient = (x.T @ error) / len(y)
            regularization = np.zeros_like(weights)
            regularization[1:] = weights[1:] * l2_lambda
            weights -= learning_rate * (gradient + regularization)
        return weights

    @staticmethod
    def _regression_metrics(y_true, y_pred):
        residual = y_true - y_pred
        mse = float(np.mean(residual ** 2))
        rmse = math.sqrt(mse)
        mae = float(np.mean(np.abs(residual)))
        total_variance = float(np.sum((y_true - np.mean(y_true)) ** 2))
        r2 = 0.0 if total_variance == 0 else 1.0 - float(np.sum(residual ** 2)) / total_variance
        return {"mse": mse, "rmse": rmse, "mae": mae, "r2": r2}

    @staticmethod
    def _comparison(secure_value, plain_value):
        return FLFeatureComparison(
            secure_value=round(float(secure_value), 6),
            plain_value=round(float(plain_value), 6),
            absolute_error=round(abs(float(secure_value) - float(plain_value)), 10),
        )

    @staticmethod
    def _elapsed_ms(start):
        return (time.perf_counter() - start) * 1000


federated_service = FederatedService()
