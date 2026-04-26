from __future__ import annotations

from collections import Counter
import time

from app.schemas.analysis import FeatureComparison, FrequencyBucket, FrequencyResponse, PerformanceMetrics, StatsResponse
from app.services.dataset_service import dataset_service
from app.services.he_service import he_service


class StatsService:
    def secure_mean(
        self,
        dataset_name: str,
        features: list[str],
        party_count: int,
        seed: int,
        strategy: str,
    ) -> StatsResponse:
        secure_start = time.perf_counter()
        dataset_service.validate_numeric_features(dataset_name, features)
        partitions = dataset_service.partition_rows(dataset_name, party_count, seed, strategy)

        local_compute_total = 0.0
        encryption_total = 0.0
        aggregation_total = 0.0
        decryption_total = 0.0

        encrypted_count = None
        encrypted_sums = {feature: None for feature in features}
        plain_count = 0
        plain_sums = {feature: 0.0 for feature in features}

        for partition in partitions:
            local_start = time.perf_counter()
            local_count = len(partition)
            plain_count += local_count
            local_compute_total += self._elapsed_ms(local_start)

            encryption_start = time.perf_counter()
            encrypted_local_count = he_service.encrypt_number(local_count)
            encryption_total += self._elapsed_ms(encryption_start)

            aggregation_start = time.perf_counter()
            encrypted_count = encrypted_local_count if encrypted_count is None else he_service.add_ciphertexts(
                encrypted_count,
                encrypted_local_count,
            )
            aggregation_total += self._elapsed_ms(aggregation_start)

            for feature in features:
                local_feature_start = time.perf_counter()
                local_sum = sum(float(row[feature]) for row in partition)
                plain_sums[feature] += local_sum
                local_compute_total += self._elapsed_ms(local_feature_start)

                encryption_start = time.perf_counter()
                encrypted_local_sum = he_service.encrypt_number(local_sum)
                encryption_total += self._elapsed_ms(encryption_start)

                aggregation_start = time.perf_counter()
                encrypted_sums[feature] = (
                    encrypted_local_sum
                    if encrypted_sums[feature] is None
                    else he_service.add_ciphertexts(encrypted_sums[feature], encrypted_local_sum)
                )
                aggregation_total += self._elapsed_ms(aggregation_start)

        decryption_start = time.perf_counter()
        secure_count = he_service.decrypt_number(encrypted_count) if encrypted_count is not None else 0.0
        decryption_total += self._elapsed_ms(decryption_start)
        result = {}
        for feature in features:
            decryption_start = time.perf_counter()
            secure_sum = he_service.decrypt_number(encrypted_sums[feature])
            decryption_total += self._elapsed_ms(decryption_start)
            secure_mean = secure_sum / secure_count if secure_count else 0.0
            plain_mean = plain_sums[feature] / plain_count if plain_count else 0.0
            result[feature] = FeatureComparison(
                secure_value=round(secure_mean, 6),
                plain_value=round(plain_mean, 6),
                absolute_error=round(abs(secure_mean - plain_mean), 10),
            )

        secure_total = self._elapsed_ms(secure_start)
        plain_start = time.perf_counter()
        for feature in features:
            _ = plain_sums[feature] / plain_count if plain_count else 0.0
        plain_total = self._elapsed_ms(plain_start)

        return StatsResponse(
            dataset_name=dataset_name,
            metric="mean",
            party_count=party_count,
            strategy=strategy,
            features=result,
            performance=PerformanceMetrics(
                secure_total_ms=round(secure_total, 4),
                plain_total_ms=round(plain_total, 4),
                local_compute_total_ms=round(local_compute_total, 4),
                encryption_total_ms=round(encryption_total, 4),
                aggregation_total_ms=round(aggregation_total, 4),
                decryption_total_ms=round(decryption_total, 4),
            ),
        )

    def secure_variance(
        self,
        dataset_name: str,
        features: list[str],
        party_count: int,
        seed: int,
        strategy: str,
    ) -> StatsResponse:
        secure_start = time.perf_counter()
        dataset_service.validate_numeric_features(dataset_name, features)
        partitions = dataset_service.partition_rows(dataset_name, party_count, seed, strategy)

        local_compute_total = 0.0
        encryption_total = 0.0
        aggregation_total = 0.0
        decryption_total = 0.0

        encrypted_count = None
        encrypted_sums = {feature: None for feature in features}
        encrypted_sum_squares = {feature: None for feature in features}

        plain_count = 0
        plain_sums = {feature: 0.0 for feature in features}
        plain_sum_squares = {feature: 0.0 for feature in features}

        for partition in partitions:
            local_start = time.perf_counter()
            local_count = len(partition)
            plain_count += local_count
            local_compute_total += self._elapsed_ms(local_start)

            encryption_start = time.perf_counter()
            encrypted_local_count = he_service.encrypt_number(local_count)
            encryption_total += self._elapsed_ms(encryption_start)

            aggregation_start = time.perf_counter()
            encrypted_count = encrypted_local_count if encrypted_count is None else he_service.add_ciphertexts(
                encrypted_count,
                encrypted_local_count,
            )
            aggregation_total += self._elapsed_ms(aggregation_start)

            for feature in features:
                local_feature_start = time.perf_counter()
                values = [float(row[feature]) for row in partition]
                local_sum = sum(values)
                local_sum_squares = sum(value * value for value in values)
                plain_sums[feature] += local_sum
                plain_sum_squares[feature] += local_sum_squares
                local_compute_total += self._elapsed_ms(local_feature_start)

                encryption_start = time.perf_counter()
                encrypted_local_sum = he_service.encrypt_number(local_sum)
                encrypted_local_sum_squares = he_service.encrypt_number(local_sum_squares)
                encryption_total += self._elapsed_ms(encryption_start)

                aggregation_start = time.perf_counter()
                encrypted_sums[feature] = (
                    encrypted_local_sum
                    if encrypted_sums[feature] is None
                    else he_service.add_ciphertexts(encrypted_sums[feature], encrypted_local_sum)
                )
                encrypted_sum_squares[feature] = (
                    encrypted_local_sum_squares
                    if encrypted_sum_squares[feature] is None
                    else he_service.add_ciphertexts(
                        encrypted_sum_squares[feature],
                        encrypted_local_sum_squares,
                    )
                )
                aggregation_total += self._elapsed_ms(aggregation_start)

        decryption_start = time.perf_counter()
        secure_count = he_service.decrypt_number(encrypted_count) if encrypted_count is not None else 0.0
        decryption_total += self._elapsed_ms(decryption_start)
        result = {}
        for feature in features:
            decryption_start = time.perf_counter()
            secure_sum = he_service.decrypt_number(encrypted_sums[feature])
            secure_sum_squares = he_service.decrypt_number(encrypted_sum_squares[feature])
            decryption_total += self._elapsed_ms(decryption_start)
            secure_mean = secure_sum / secure_count if secure_count else 0.0
            secure_variance = (secure_sum_squares / secure_count) - (secure_mean * secure_mean) if secure_count else 0.0

            plain_mean = plain_sums[feature] / plain_count if plain_count else 0.0
            plain_variance = (
                (plain_sum_squares[feature] / plain_count) - (plain_mean * plain_mean)
                if plain_count
                else 0.0
            )

            result[feature] = FeatureComparison(
                secure_value=round(max(secure_variance, 0.0), 6),
                plain_value=round(max(plain_variance, 0.0), 6),
                absolute_error=round(abs(secure_variance - plain_variance), 10),
            )

        secure_total = self._elapsed_ms(secure_start)
        plain_start = time.perf_counter()
        for feature in features:
            plain_mean = plain_sums[feature] / plain_count if plain_count else 0.0
            _ = ((plain_sum_squares[feature] / plain_count) - (plain_mean * plain_mean)) if plain_count else 0.0
        plain_total = self._elapsed_ms(plain_start)

        return StatsResponse(
            dataset_name=dataset_name,
            metric="variance",
            party_count=party_count,
            strategy=strategy,
            features=result,
            performance=PerformanceMetrics(
                secure_total_ms=round(secure_total, 4),
                plain_total_ms=round(plain_total, 4),
                local_compute_total_ms=round(local_compute_total, 4),
                encryption_total_ms=round(encryption_total, 4),
                aggregation_total_ms=round(aggregation_total, 4),
                decryption_total_ms=round(decryption_total, 4),
            ),
        )

    def secure_frequency(
        self,
        dataset_name: str,
        feature: str,
        party_count: int,
        seed: int,
        strategy: str,
    ) -> FrequencyResponse:
        secure_start = time.perf_counter()
        rows = dataset_service.load_rows(dataset_name)
        if not rows:
            raise ValueError("数据集为空。")
        if feature not in rows[0]:
            raise ValueError(f"字段 {feature} 不存在于数据集 {dataset_name} 中。")

        categories = sorted({str(row[feature]) for row in rows})
        partitions = dataset_service.partition_rows(dataset_name, party_count, seed, strategy)
        local_compute_total = 0.0
        encryption_total = 0.0
        aggregation_total = 0.0
        decryption_total = 0.0
        encrypted_counts = {category: None for category in categories}
        plain_counter: Counter[str] = Counter()

        for partition in partitions:
            local_start = time.perf_counter()
            local_counter = Counter(str(row[feature]) for row in partition)
            plain_counter.update(local_counter)
            local_compute_total += self._elapsed_ms(local_start)
            for category in categories:
                encryption_start = time.perf_counter()
                encrypted_local_count = he_service.encrypt_number(local_counter.get(category, 0))
                encryption_total += self._elapsed_ms(encryption_start)

                aggregation_start = time.perf_counter()
                encrypted_counts[category] = (
                    encrypted_local_count
                    if encrypted_counts[category] is None
                    else he_service.add_ciphertexts(encrypted_counts[category], encrypted_local_count)
                )
                aggregation_total += self._elapsed_ms(aggregation_start)

        buckets = {}
        for category in categories:
            decryption_start = time.perf_counter()
            secure_count = int(round(he_service.decrypt_number(encrypted_counts[category])))
            decryption_total += self._elapsed_ms(decryption_start)
            plain_count = int(plain_counter.get(category, 0))
            buckets[category] = FrequencyBucket(
                secure_count=secure_count,
                plain_count=plain_count,
                absolute_error=abs(secure_count - plain_count),
            )

        secure_total = self._elapsed_ms(secure_start)
        plain_start = time.perf_counter()
        _ = dict(plain_counter)
        plain_total = self._elapsed_ms(plain_start)

        return FrequencyResponse(
            dataset_name=dataset_name,
            metric="frequency",
            feature=feature,
            party_count=party_count,
            strategy=strategy,
            buckets=buckets,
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
    def _elapsed_ms(start: float) -> float:
        return (time.perf_counter() - start) * 1000


stats_service = StatsService()
