import unittest

from app.schemas.analysis import ExperimentRunRequest
from app.services.experiment_service import experiment_service
from app.services.regression_service import regression_service


class Module1Phase2TestCase(unittest.TestCase):
    def test_secure_linear_regression_matches_plain_result(self) -> None:
        response = regression_service.secure_linear_regression(
            dataset_name="diabetes",
            features=["bmi", "bp", "s5"],
            target_field="disease_progression",
            party_count=3,
            seed=11,
            strategy="non_iid",
            ridge_alpha=1e-6,
        )

        self.assertEqual(response.target_field, "disease_progression")
        self.assertLessEqual(response.intercept.absolute_error, 1e-3)
        self.assertLessEqual(response.coefficients["bmi"].absolute_error, 1e-3)
        self.assertLessEqual(response.metrics["r2"].absolute_error, 1e-4)
        self.assertGreater(response.performance.secure_total_ms, 0.0)

    def test_secure_logistic_regression_matches_plain_result(self) -> None:
        response = regression_service.secure_logistic_regression(
            dataset_name="breast_cancer",
            features=["mean_radius", "mean_texture", "mean_perimeter"],
            target_field="target",
            party_count=4,
            seed=7,
            strategy="iid",
            learning_rate=0.3,
            epochs=80,
            l2_lambda=0.001,
        )

        self.assertEqual(response.target_field, "target")
        self.assertLessEqual(response.metrics["accuracy"].absolute_error, 1e-4)
        self.assertLessEqual(response.metrics["log_loss"].absolute_error, 1e-4)
        self.assertGreaterEqual(response.metrics["accuracy"].secure_value, 0.85)
        self.assertGreater(response.performance.encryption_total_ms, 0.0)

    def test_experiment_service_stores_record(self) -> None:
        run_response = experiment_service.run(
            ExperimentRunRequest(
                task_type="linear_regression",
                dataset_name="diabetes",
                features=["bmi", "bp"],
                target_field="disease_progression",
                party_count=3,
                seed=5,
                strategy="iid",
                ridge_alpha=1e-6,
            )
        )

        self.assertTrue(run_response.experiment_id.startswith("exp_"))
        record_list = experiment_service.list_records()
        self.assertGreaterEqual(record_list.total, 1)
        fetched_record = experiment_service.get_record(run_response.experiment_id)
        self.assertEqual(fetched_record.experiment_id, run_response.experiment_id)
        self.assertEqual(fetched_record.task_type, "linear_regression")


if __name__ == "__main__":
    unittest.main()
