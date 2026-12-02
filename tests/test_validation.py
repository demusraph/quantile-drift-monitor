import unittest
from datetime import datetime
from pydantic import ValidationError
from src.quantile_drift_monitor.models import DataPoint, DriftRecord, DistributionSummary
from src.quantile_drift_monitor.web import MetricInput
from src.quantile_drift_monitor.core import TDigestEstimator

class TestValidation(unittest.TestCase):
    """Exhaustive validation suite for Quantile Drift Monitor schemas and core logic."""

    def test_datapoint_valid_input(self):
        """Test successful instantiation of DataPoint with valid fields."""
        data = DataPoint(metric_name="latency", value=10.5)
        self.assertEqual(data.metric_name, "latency")
        self.assertEqual(data.value, 10.5)
        self.assertIsInstance(data.timestamp, datetime)

    def test_datapoint_empty_name_fails(self):
        """Test that DataPoint rejects empty metric names."""
        with self.assertRaises(ValidationError):
            DataPoint(metric_name="", value=1.0)

    def test_datapoint_long_name_fails(self):
        """Test that DataPoint rejects names exceeding 64 characters."""
        with self.assertRaises(ValidationError):
            DataPoint(metric_name="a" * 65, value=1.0)

    def test_datapoint_invalid_value_type(self):
        """Test that DataPoint rejects non-numeric values."""
        with self.assertRaises(ValidationError):
            DataPoint(metric_name="test", value="not_a_float")

    def test_drift_record_generation(self):
        """Test DriftRecord auto-generation of UUID and timestamp."""
        record = DriftRecord(
            metric_name="accuracy",
            drift_score=0.05,
            threshold=0.1,
            is_drift=False
        )
        self.assertIsNotNone(record.id)
        self.assertIsInstance(record.created_at, datetime)
        self.assertEqual(record.metric_name, "accuracy")

    def test_distribution_summary_schema(self):
        """Test DistributionSummary field enforcement."""
        summary = DistributionSummary(
            metric_name="cpu", count=100, min=0.0, max=1.0, p50=0.5, p95=0.9, p99=0.99
        )
        self.assertEqual(summary.count, 100)
        self.assertEqual(summary.p50, 0.5)

    def test_metric_input_web_schema(self):
        """Test MetricInput validation for the web API."""
        metric = MetricInput(feature="throughput", value=500.0, score=0.01)
        self.assertEqual(metric.feature, "throughput")
        self.assertEqual(metric.score, 0.01)

    def test_tdigest_empty_quantiles(self):
        """Test TDigestEstimator behavior with no data."""
        estimator = TDigestEstimator()
        import numpy as np
        q = np.array([0.1, 0.5, 0.9])
        result = estimator.get_quantiles(q)
        np.testing.assert_array_equal(result, np.zeros(3))

    def test_tdigest_centroid_bounding(self):
        """Test that TDigestEstimator respects max_centroids constraint."""
        estimator = TDigestEstimator(max_centroids=5)
        for i in range(20):
            estimator.add(float(i))
        self.assertLessEqual(len(estimator.centroids), 5)

    def test_drift_calculation_range(self):
        """Test that drift calculation returns non-negative values."""
        from src.quantile_drift_monitor.core import calculate_drift
        base = TDigestEstimator()
        prod = TDigestEstimator()
        for i in range(10):
            base.add(float(i))
            prod.add(float(i + 1))
        
        score = calculate_drift(base, prod)
        self.assertGreaterEqual(score, 0.0)
        self.assertIsInstance(score, float)

if __name__ == "__main__":
    unittest.main()