import unittest
import numpy as np
from src.quantile_drift_monitor.core import TDigestEstimator, calculate_drift

class TestBoundaries(unittest.TestCase):
    """Exhaustive boundary testing for TDigestEstimator and drift calculation."""

    def setUp(self):
        self.estimator = TDigestEstimator(max_centroids=10)

    def test_single_element_distribution(self):
        """Test behavior when only one unique value is ingested."""
        self.estimator.add(5.0)
        self.estimator.add(5.0)
        q = np.array([0.1, 0.5, 0.9])
        result = self.estimator.get_quantiles(q)
        np.testing.assert_array_almost_equal(result, [5.0, 5.0, 5.0])

    def test_identical_distributions_drift(self):
        """Drift between identical distributions should be zero."""
        b = TDigestEstimator()
        p = TDigestEstimator()
        for i in range(100):
            b.add(1.0)
            p.add(1.0)
        self.assertEqual(calculate_drift(b, p), 0.0)

    def test_zero_value_handling(self):
        """Ensure zero values are processed correctly without division errors."""
        self.estimator.add(0.0)
        self.estimator.add(0.0)
        q = np.array([0.5])
        self.assertEqual(self.estimator.get_quantiles(q)[0], 0.0)

    def test_negative_value_handling(self):
        """Ensure negative values are processed correctly."""
        self.estimator.add(-10.0)
        self.estimator.add(-20.0)
        q = np.array([0.0, 1.0])
        res = self.estimator.get_quantiles(q)
        self.assertTrue(res[0] <= res[1])
        self.assertLessEqual(res[0], -10.0)

    def test_max_centroid_boundary(self):
        """Ensure estimator respects max_centroids constraint."""
        for i in range(50):
            self.estimator.add(float(i))
        self.assertLessEqual(len(self.estimator.centroids), 10)

    def test_empty_estimator_quantiles(self):
        """Ensure empty estimator returns zeros for quantiles."""
        q = np.array([0.1, 0.5, 0.9])
        result = self.estimator.get_quantiles(q)
        np.testing.assert_array_equal(result, np.zeros(3))

    def test_extreme_outlier_drift(self):
        """Test drift sensitivity to extreme outliers."""
        b = TDigestEstimator()
        p = TDigestEstimator()
        for i in range(10):
            b.add(1.0)
            p.add(1.0)
        p.add(1000.0)
        drift = calculate_drift(b, p)
        self.assertGreater(drift, 0.0)

    def test_monotonicity_of_quantiles(self):
        """Quantiles must be non-decreasing."""
        for i in range(20):
            self.estimator.add(float(i))
        q = np.linspace(0, 1, 10)
        res = self.estimator.get_quantiles(q)
        diffs = np.diff(res)
        self.assertTrue(np.all(diffs >= 0))

    def test_large_value_stability(self):
        """Test stability with very large floating point values."""
        self.estimator.add(1e15)
        self.estimator.add(1e15 + 1)
        q = np.array([0.5])
        res = self.estimator.get_quantiles(q)
        self.assertAlmostEqual(res[0], 1e15, delta=1.0)

    def test_drift_symmetry(self):
        """Wasserstein distance should be symmetric."""
        b = TDigestEstimator()
        p = TDigestEstimator()
        for i in range(10):
            b.add(float(i))
            p.add(float(i + 5))
        d1 = calculate_drift(b, p)
        d2 = calculate_drift(p, b)
        self.assertAlmostEqual(d1, d2, places=5)

if __name__ == "__main__":
    unittest.main()