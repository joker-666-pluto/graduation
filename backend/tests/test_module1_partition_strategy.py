import unittest

from app.services.dataset_service import dataset_service
from app.services.stats_service import stats_service


class Module1PartitionStrategyTestCase(unittest.TestCase):
    def test_partition_preview_supports_iid_strategy(self) -> None:
        response = dataset_service.partition_preview(
            dataset_name="breast_cancer",
            party_count=4,
            seed=42,
            strategy="iid",
        )

        self.assertEqual(response.strategy, "iid")
        self.assertEqual(response.label_field, "target")
        self.assertEqual(response.total_rows, 569)
        self.assertEqual(sum(party.sample_count for party in response.parties), 569)

    def test_partition_preview_supports_non_iid_strategy(self) -> None:
        response = dataset_service.partition_preview(
            dataset_name="breast_cancer",
            party_count=4,
            seed=42,
            strategy="non_iid",
        )

        self.assertEqual(response.strategy, "non_iid")
        self.assertTrue(any(party.label_min == party.label_max for party in response.parties))

    def test_secure_mean_supports_non_iid_strategy(self) -> None:
        response = stats_service.secure_mean(
            dataset_name="diabetes",
            features=["bmi", "bp"],
            party_count=3,
            seed=7,
            strategy="non_iid",
        )

        self.assertEqual(response.strategy, "non_iid")
        self.assertLessEqual(response.features["bmi"].absolute_error, 1e-6)
        self.assertLessEqual(response.features["bp"].absolute_error, 1e-6)


if __name__ == "__main__":
    unittest.main()
