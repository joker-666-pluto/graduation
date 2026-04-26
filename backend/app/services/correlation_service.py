from __future__ import annotations

import math
import time

from app.schemas.analysis import CorrelationResponse, PerformanceMetrics
from app.services.dataset_service import dataset_service
from app.services.he_service import he_service


class CorrelationService:
    def secure_pearson(
        self,
        dataset_name: str,
        feature_x: str,
        feature_y: str,
        party_count: int,
        seed: int,
        strategy: str,
    ) -> CorrelationResponse:
        secure_start = time.perf_counter()
        dataset_service.validate_numeric_features(dataset_name, [feature_x, feature_y])
        partitions = dataset_service.partition_rows(dataset_name, party_count, seed, strategy)

        local_compute_total = 0.0
        encryption_total = 0.0
        aggregation_total = 0.0
        decryption_total = 0.0

        encrypted_count = None
        encrypted_sum_x = None
        encrypted_sum_y = None
        encrypted_sum_x2 = None
        encrypted_sum_y2 = None
        encrypted_sum_xy = None

        plain_count = 0
        plain_sum_x = 0.0
        plain_sum_y = 0.0
        plain_sum_x2 = 0.0
        plain_sum_y2 = 0.0
        plain_sum_xy = 0.0

        for partition in partitions:
            local_start = time.perf_counter()
            x_values = [float(row[feature_x]) for row in partition]
            y_values = [float(row[feature_y]) for row in partition]
            local_count = len(partition)
            local_sum_x = sum(x_values)
            local_sum_y = sum(y_values)
            local_sum_x2 = sum(value * value for value in x_values)
            local_sum_y2 = sum(value * value for value in y_values)
            local_sum_xy = sum(x_value * y_value for x_value, y_value in zip(x_values, y_values, strict=True))

            plain_count += local_count
            plain_sum_x += local_sum_x
            plain_sum_y += local_sum_y
            plain_sum_x2 += local_sum_x2
            plain_sum_y2 += local_sum_y2
            plain_sum_xy += local_sum_xy
            local_compute_total += self._elapsed_ms(local_start)

            encryption_start = time.perf_counter()
            encrypted_values = (
                he_service.encrypt_number(local_count),
                he_service.encrypt_number(local_sum_x),
                he_service.encrypt_number(local_sum_y),
                he_service.encrypt_number(local_sum_x2),
                he_service.encrypt_number(local_sum_y2),
                he_service.encrypt_number(local_sum_xy),
            )
            encryption_total += self._elapsed_ms(encryption_start)

            aggregation_start = time.perf_counter()
            encrypted_count = self._merge(encrypted_count, encrypted_values[0])
            encrypted_sum_x = self._merge(encrypted_sum_x, encrypted_values[1])
            encrypted_sum_y = self._merge(encrypted_sum_y, encrypted_values[2])
            encrypted_sum_x2 = self._merge(encrypted_sum_x2, encrypted_values[3])
            encrypted_sum_y2 = self._merge(encrypted_sum_y2, encrypted_values[4])
            encrypted_sum_xy = self._merge(encrypted_sum_xy, encrypted_values[5])
            aggregation_total += self._elapsed_ms(aggregation_start)

        decryption_start = time.perf_counter()
        secure_count = he_service.decrypt_number(encrypted_count) if encrypted_count is not None else 0.0
        secure_sum_x = he_service.decrypt_number(encrypted_sum_x)
        secure_sum_y = he_service.decrypt_number(encrypted_sum_y)
        secure_sum_x2 = he_service.decrypt_number(encrypted_sum_x2)
        secure_sum_y2 = he_service.decrypt_number(encrypted_sum_y2)
        secure_sum_xy = he_service.decrypt_number(encrypted_sum_xy)
        decryption_total += self._elapsed_ms(decryption_start)

        secure_value = self._pearson(
            count=secure_count,
            sum_x=secure_sum_x,
            sum_y=secure_sum_y,
            sum_x2=secure_sum_x2,
            sum_y2=secure_sum_y2,
            sum_xy=secure_sum_xy,
        )
        plain_value = self._pearson(
            count=float(plain_count),
            sum_x=plain_sum_x,
            sum_y=plain_sum_y,
            sum_x2=plain_sum_x2,
            sum_y2=plain_sum_y2,
            sum_xy=plain_sum_xy,
        )

        secure_total = self._elapsed_ms(secure_start)
        plain_start = time.perf_counter()
        _ = self._pearson(
            count=float(plain_count),
            sum_x=plain_sum_x,
            sum_y=plain_sum_y,
            sum_x2=plain_sum_x2,
            sum_y2=plain_sum_y2,
            sum_xy=plain_sum_xy,
        )
        plain_total = self._elapsed_ms(plain_start)

        return CorrelationResponse(
            dataset_name=dataset_name,
            metric="pearson",
            feature_x=feature_x,
            feature_y=feature_y,
            party_count=party_count,
            strategy=strategy,
            secure_value=round(secure_value, 6),
            plain_value=round(plain_value, 6),
            absolute_error=round(abs(secure_value - plain_value), 10),
            performance=PerformanceMetrics(
                secure_total_ms=round(secure_total, 4),
                plain_total_ms=round(plain_total, 4),
                local_compute_total_ms=round(local_compute_total, 4),
                encryption_total_ms=round(encryption_total, 4),
                aggregation_total_ms=round(aggregation_total, 4),
                decryption_total_ms=round(decryption_total, 4),
            ),
        )

    @staticmethod
    def _merge(current_value: int | None, encrypted_value: int) -> int:
        return encrypted_value if current_value is None else he_service.add_ciphertexts(current_value, encrypted_value)

    @staticmethod
    def _pearson(
        count: float,
        sum_x: float,
        sum_y: float,
        sum_x2: float,
        sum_y2: float,
        sum_xy: float,
    ) -> float:
        if count == 0:
            return 0.0
        numerator = (count * sum_xy) - (sum_x * sum_y)
        denominator_x = (count * sum_x2) - (sum_x * sum_x)
        denominator_y = (count * sum_y2) - (sum_y * sum_y)
        denominator = math.sqrt(max(denominator_x, 0.0) * max(denominator_y, 0.0))
        if denominator == 0:
            return 0.0
        return numerator / denominator

    @staticmethod
    def _elapsed_ms(start: float) -> float:
        return (time.perf_counter() - start) * 1000


correlation_service = CorrelationService()
