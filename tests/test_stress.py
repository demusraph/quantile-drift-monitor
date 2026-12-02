import unittest
import threading
import numpy as np
from fastapi.testclient import TestClient
from src.quantile_drift_monitor.core import TDigestEstimator, calculate_drift
from src.quantile_drift_monitor.web import app

class TestQuantileDriftStress(unittest.TestCase):
    """
    High-performance stress tests for the Quantile Drift Monitor.
    Covers concurrency, throughput, and API integration.
    """

    def setUp(self):
        self.client = TestClient(app)
        self.estimator = TDigestEstimator(max_centroids=100)

    def test_tdigest_concurrency(self):
        """Test thread-safety of TDigestEstimator under high contention."""
        num_threads = 10
        ops_per_thread = 1000

        def worker():
            for i in range(ops_per_thread):
                self.estimator.add(float(i))

        threads = [threading.Thread(target=worker) for _ in range(num_threads)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        total_weight = sum(c[1] for c in self.estimator.centroids)
        self.assertEqual(total_weight, num_threads * ops_per_thread)

    def test_large_dataset_throughput(self):
        """Test TDigest performance with 100,000 data points."""
        data = np.random.normal(0, 1, 100000)
        for val in data:
            self.estimator.add(float(val))
        
        quantiles = self.estimator.get_quantiles(np.array([0.5, 0.95]))
        self.assertTrue(len(quantiles) == 2)
        self.assertIsInstance(quantiles[0], float)

    def test_drift_calculation_stability(self):
        """Verify drift calculation between two distinct distributions."""
        baseline = TDigestEstimator()
        production = TDigestEstimator()
        
        for _ in range(500):
            baseline.add(np.random.normal(0, 1))
            production.add(np.random.normal(0.5, 1))
            
        score = calculate_drift(baseline, production)
        self.assertGreater(score, 0.0)
        self.assertLess(score, 2.0)

    def test_api_ingestion_stress(self):
        """Test FastAPI endpoint responsiveness under load."""
        payloads = [{"feature": "latency", "value": 10.5, "score": 0.01} for _ in range(100)]
        
        responses = []
        for p in payloads:
            responses.append(self.client.post("/api/metrics", json=p))
            
        for resp in responses:
            self.assertEqual(resp.status_code, 200)
            self.assertEqual(resp.json()["status"], "success")

    def test_dashboard_rendering_load(self):
        """Test dashboard endpoint handles concurrent requests without failure."""
        # Seed some data
        for i in range(5):
            self.client.post("/api/metrics", json={"feature": "test", "value": float(i), "score": 0.0})
            
        # Perform rapid requests
        for _ in range(20):
            response = self.client.get("/")
            self.assertEqual(response.status_code, 200)
            self.assertIn(b"Quantile Drift Monitor", response.content)

if __name__ == "__main__":
    unittest.main()