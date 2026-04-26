from __future__ import annotations

import math
import time

import numpy as np

from app.schemas.analysis import (
    FeatureComparison,
    LinearRegressionResponse,
    LogisticRegressionResponse,
    PerformanceMetrics,
)
from app.services.dataset_service import dataset_service
from app.services.he_service import he_service


class RegressionService:
    def secure_linear_regression(
        self,
        dataset_name: str,
        features: list[str],
        target_field: str | None,
        party_count: int,
        seed: int,
        strategy: str,
        ridge_alpha: float,
    ) -> LinearRegressionResponse:
        modeling_frame, resolved_target_field = dataset_service.get_modeling_frame(
            dataset_name=dataset_name,
            features=features,
            target_field=target_field,
        )
        dataset_service.validate_numeric_features(dataset_name, [resolved_target_field])
        partitions = dataset_service.partition_rows(dataset_name, party_count, seed, strategy)

        secure_start = time.perf_counter()
        local_compute_total = 0.0
        encryption_total = 0.0
        aggregation_total = 0.0
        decryption_total = 0.0

        encrypted_xtx = None
        encrypted_xty = None

        for partition in partitions:
            partition_frame = self._rows_to_frame(partition, features, resolved_target_field)
            local_start = time.perf_counter()
            x_augmented, y_vector = self._build_linear_design_matrix(partition_frame, features, resolved_target_field)
            local_xtx = x_augmented.T @ x_augmented
            local_xty = x_augmented.T @ y_vector
            local_compute_total += self._elapsed_ms(local_start)

            encryption_start = time.perf_counter()
            encrypted_local_xtx = he_service.encrypt_vector(local_xtx.flatten().tolist())
            encrypted_local_xty = he_service.encrypt_vector(local_xty.tolist())
            encryption_total += self._elapsed_ms(encryption_start)

            aggregation_start = time.perf_counter()
            encrypted_xtx = (
                encrypted_local_xtx
                if encrypted_xtx is None
                else he_service.add_vectors(encrypted_xtx, encrypted_local_xtx)
            )
            encrypted_xty = (
                encrypted_local_xty
                if encrypted_xty is None
                else he_service.add_vectors(encrypted_xty, encrypted_local_xty)
            )
            aggregation_total += self._elapsed_ms(aggregation_start)

        decryption_start = time.perf_counter()
        secure_xtx = np.array(he_service.decrypt_vector(encrypted_xtx), dtype=float)
        secure_xty = np.array(he_service.decrypt_vector(encrypted_xty), dtype=float)
        decryption_total += self._elapsed_ms(decryption_start)

        secure_beta = self._solve_linear_system(
            xtx=secure_xtx.reshape(len(features) + 1, len(features) + 1),
            xty=secure_xty,
            ridge_alpha=ridge_alpha,
        )
        secure_elapsed = self._elapsed_ms(secure_start)

        plain_start = time.perf_counter()
        full_x_augmented, full_y = self._build_linear_design_matrix(modeling_frame, features, resolved_target_field)
        plain_xtx = full_x_augmented.T @ full_x_augmented
        plain_xty = full_x_augmented.T @ full_y
        plain_beta = self._solve_linear_system(plain_xtx, plain_xty, ridge_alpha)
        plain_elapsed = self._elapsed_ms(plain_start)

        secure_predictions = full_x_augmented @ secure_beta
        plain_predictions = full_x_augmented @ plain_beta

        secure_metrics = self._linear_metrics(full_y, secure_predictions)
        plain_metrics = self._linear_metrics(full_y, plain_predictions)

        return LinearRegressionResponse(
            dataset_name=dataset_name,
            target_field=resolved_target_field,
            features=features,
            party_count=party_count,
            strategy=strategy,
            intercept=self._comparison(secure_beta[0], plain_beta[0]),
            coefficients={
                feature: self._comparison(secure_beta[index + 1], plain_beta[index + 1])
                for index, feature in enumerate(features)
            },
            metrics={
                metric_name: self._comparison(secure_metrics[metric_name], plain_metrics[metric_name])
                for metric_name in ("mse", "rmse", "r2")
            },
            performance=PerformanceMetrics(
                secure_total_ms=round(secure_elapsed, 4),
                plain_total_ms=round(plain_elapsed, 4),
                local_compute_total_ms=round(local_compute_total, 4),
                encryption_total_ms=round(encryption_total, 4),
                aggregation_total_ms=round(aggregation_total, 4),
                decryption_total_ms=round(decryption_total, 4),
            ),
        )

    def secure_logistic_regression(
        self,
        dataset_name: str,
        features: list[str],
        target_field: str | None,
        party_count: int,
        seed: int,
        strategy: str,
        learning_rate: float,
        epochs: int,
        l2_lambda: float,
    ) -> LogisticRegressionResponse:
        resolved_target_field = dataset_service.validate_binary_target(dataset_name, target_field)
        modeling_frame, _ = dataset_service.get_modeling_frame(
            dataset_name=dataset_name,
            features=features,
            target_field=resolved_target_field,
        )
        partitions = dataset_service.partition_rows(dataset_name, party_count, seed, strategy)
        full_x_augmented, full_y, means, scales = self._build_logistic_design_matrix(
            modeling_frame,
            features,
            resolved_target_field,
        )

        secure_start = time.perf_counter()
        local_compute_total = 0.0
        encryption_total = 0.0
        aggregation_total = 0.0
        decryption_total = 0.0

        secure_weights = np.zeros(full_x_augmented.shape[1], dtype=float)
        total_samples = len(full_y)

        for _ in range(epochs):
            encrypted_gradient = None
            encrypted_loss_sum = None

            for partition in partitions:
                partition_frame = self._rows_to_frame(partition, features, resolved_target_field)
                local_start = time.perf_counter()
                x_local = partition_frame[features].to_numpy(dtype=float)
                x_local = (x_local - means) / scales
                x_local_augmented = np.hstack([np.ones((x_local.shape[0], 1)), x_local])
                y_local = partition_frame[resolved_target_field].to_numpy(dtype=float)
                predictions = self._sigmoid(x_local_augmented @ secure_weights)
                local_gradient_sum = x_local_augmented.T @ (predictions - y_local)
                local_loss_sum = self._binary_cross_entropy_sum(y_local, predictions)
                local_compute_total += self._elapsed_ms(local_start)

                encryption_start = time.perf_counter()
                encrypted_local_gradient = he_service.encrypt_vector(local_gradient_sum.tolist())
                encrypted_local_loss = he_service.encrypt_number(local_loss_sum)
                encryption_total += self._elapsed_ms(encryption_start)

                aggregation_start = time.perf_counter()
                encrypted_gradient = (
                    encrypted_local_gradient
                    if encrypted_gradient is None
                    else he_service.add_vectors(encrypted_gradient, encrypted_local_gradient)
                )
                encrypted_loss_sum = (
                    encrypted_local_loss
                    if encrypted_loss_sum is None
                    else he_service.add_ciphertexts(encrypted_loss_sum, encrypted_local_loss)
                )
                aggregation_total += self._elapsed_ms(aggregation_start)

            decryption_start = time.perf_counter()
            gradient_sum = np.array(he_service.decrypt_vector(encrypted_gradient), dtype=float)
            _ = he_service.decrypt_number(encrypted_loss_sum)
            decryption_total += self._elapsed_ms(decryption_start)

            gradient = gradient_sum / total_samples
            regularization = np.concatenate([[0.0], secure_weights[1:]]) * l2_lambda
            secure_weights -= learning_rate * (gradient + regularization)

        secure_elapsed = self._elapsed_ms(secure_start)

        plain_start = time.perf_counter()
        plain_weights = self._train_plain_logistic(
            x_augmented=full_x_augmented,
            y_vector=full_y,
            learning_rate=learning_rate,
            epochs=epochs,
            l2_lambda=l2_lambda,
        )
        plain_elapsed = self._elapsed_ms(plain_start)

        secure_metrics = self._logistic_metrics(full_x_augmented, full_y, secure_weights)
        plain_metrics = self._logistic_metrics(full_x_augmented, full_y, plain_weights)

        return LogisticRegressionResponse(
            dataset_name=dataset_name,
            target_field=resolved_target_field,
            features=features,
            party_count=party_count,
            strategy=strategy,
            learning_rate=learning_rate,
            epochs=epochs,
            intercept=self._comparison(secure_weights[0], plain_weights[0]),
            coefficients={
                feature: self._comparison(secure_weights[index + 1], plain_weights[index + 1])
                for index, feature in enumerate(features)
            },
            metrics={
                metric_name: self._comparison(secure_metrics[metric_name], plain_metrics[metric_name])
                for metric_name in ("accuracy", "precision", "recall", "f1", "log_loss")
            },
            performance=PerformanceMetrics(
                secure_total_ms=round(secure_elapsed, 4),
                plain_total_ms=round(plain_elapsed, 4),
                local_compute_total_ms=round(local_compute_total, 4),
                encryption_total_ms=round(encryption_total, 4),
                aggregation_total_ms=round(aggregation_total, 4),
                decryption_total_ms=round(decryption_total, 4),
            ),
        )

    @staticmethod
    def _rows_to_frame(
        rows: list[dict[str, float | int | str]],
        features: list[str],
        target_field: str,
    ):
        import pandas as pd

        return pd.DataFrame(rows)[features + [target_field]]

    @staticmethod
    def _build_linear_design_matrix(modeling_frame, features: list[str], target_field: str) -> tuple[np.ndarray, np.ndarray]:
        x_matrix = modeling_frame[features].to_numpy(dtype=float)
        y_vector = modeling_frame[target_field].to_numpy(dtype=float)
        x_augmented = np.hstack([np.ones((x_matrix.shape[0], 1)), x_matrix])
        return x_augmented, y_vector

    @staticmethod
    def _build_logistic_design_matrix(modeling_frame, features: list[str], target_field: str):
        x_matrix = modeling_frame[features].to_numpy(dtype=float)
        means = x_matrix.mean(axis=0)
        scales = x_matrix.std(axis=0)
        scales[scales == 0] = 1.0
        x_scaled = (x_matrix - means) / scales
        x_augmented = np.hstack([np.ones((x_scaled.shape[0], 1)), x_scaled])
        y_vector = modeling_frame[target_field].to_numpy(dtype=float)
        return x_augmented, y_vector, means, scales

    @staticmethod
    def _solve_linear_system(xtx: np.ndarray, xty: np.ndarray, ridge_alpha: float) -> np.ndarray:
        regularized = xtx.copy()
        regularized[1:, 1:] += np.eye(xtx.shape[0] - 1) * ridge_alpha
        return np.linalg.pinv(regularized) @ xty

    @staticmethod
    def _linear_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
        residual = y_true - y_pred
        mse = float(np.mean(residual**2))
        rmse = math.sqrt(mse)
        total_variance = float(np.sum((y_true - np.mean(y_true)) ** 2))
        r2 = 0.0 if total_variance == 0 else 1.0 - (float(np.sum(residual**2)) / total_variance)
        return {"mse": mse, "rmse": rmse, "r2": r2}

    def _train_plain_logistic(
        self,
        x_augmented: np.ndarray,
        y_vector: np.ndarray,
        learning_rate: float,
        epochs: int,
        l2_lambda: float,
    ) -> np.ndarray:
        weights = np.zeros(x_augmented.shape[1], dtype=float)
        for _ in range(epochs):
            predictions = self._sigmoid(x_augmented @ weights)
            gradient = (x_augmented.T @ (predictions - y_vector)) / len(y_vector)
            regularization = np.concatenate([[0.0], weights[1:]]) * l2_lambda
            weights -= learning_rate * (gradient + regularization)
        return weights

    def _logistic_metrics(
        self,
        x_augmented: np.ndarray,
        y_true: np.ndarray,
        weights: np.ndarray,
    ) -> dict[str, float]:
        probabilities = self._sigmoid(x_augmented @ weights)
        predictions = (probabilities >= 0.5).astype(int)
        accuracy = float(np.mean(predictions == y_true))
        true_positive = float(np.sum((predictions == 1) & (y_true == 1)))
        false_positive = float(np.sum((predictions == 1) & (y_true == 0)))
        false_negative = float(np.sum((predictions == 0) & (y_true == 1)))
        precision = 0.0 if (true_positive + false_positive) == 0 else true_positive / (true_positive + false_positive)
        recall = 0.0 if (true_positive + false_negative) == 0 else true_positive / (true_positive + false_negative)
        f1 = 0.0 if (precision + recall) == 0 else (2 * precision * recall) / (precision + recall)
        log_loss = self._binary_cross_entropy_sum(y_true, probabilities) / len(y_true)
        return {
            "accuracy": accuracy,
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "log_loss": log_loss,
        }

    @staticmethod
    def _sigmoid(values: np.ndarray) -> np.ndarray:
        clipped = np.clip(values, -30.0, 30.0)
        return 1.0 / (1.0 + np.exp(-clipped))

    @staticmethod
    def _binary_cross_entropy_sum(y_true: np.ndarray, probabilities: np.ndarray) -> float:
        clipped = np.clip(probabilities, 1e-9, 1 - 1e-9)
        return float(-np.sum((y_true * np.log(clipped)) + ((1 - y_true) * np.log(1 - clipped))))

    @staticmethod
    def _comparison(secure_value: float, plain_value: float) -> FeatureComparison:
        return FeatureComparison(
            secure_value=round(float(secure_value), 6),
            plain_value=round(float(plain_value), 6),
            absolute_error=round(abs(float(secure_value) - float(plain_value)), 10),
        )

    @staticmethod
    def _elapsed_ms(start: float) -> float:
        return (time.perf_counter() - start) * 1000


regression_service = RegressionService()
