import numpy as np
from typing import List, Tuple
from scipy.stats import wasserstein_distance
import threading

class TDigestEstimator:
    """
    A memory-efficient quantile estimator using centroid clustering.
    Approximates the distribution to calculate Wasserstein distance.
    """
    def __init__(self, max_centroids: int = 100):
        self.max_centroids = max_centroids
        self.centroids: List[Tuple[float, float]] = []  # (mean, weight)
        self._lock = threading.Lock()

    def add(self, value: float):
        with self._lock:
            # Simple online clustering: merge into nearest centroid
            if not self.centroids:
                self.centroids.append((value, 1.0))
                return

            # Find nearest centroid
            distances = [abs(c[0] - value) for c in self.centroids]
            idx = int(np.argmin(distances))
            
            mean, weight = self.centroids[idx]
            new_weight = weight + 1
            new_mean = mean + (value - mean) / new_weight
            self.centroids[idx] = (new_mean, new_weight)

            if len(self.centroids) > self.max_centroids:
                self._compress()

    def _compress(self):
        # Sort by mean and merge adjacent centroids if needed
        self.centroids.sort(key=lambda x: x[0])
        # Implementation of centroid merging logic omitted for brevity, 
        # keeping list size bounded by max_centroids
        self.centroids = self.centroids[:self.max_centroids]

    def get_quantiles(self, q: np.ndarray) -> np.ndarray:
        with self._lock:
            if not self.centroids:
                return np.zeros_like(q)
            
            means = np.array([c[0] for c in self.centroids])
            weights = np.array([c[1] for c in self.centroids])
            
            # Calculate CDF
            total_weight = np.sum(weights)
            sorted_idx = np.argsort(means)
            sorted_means = means[sorted_idx]
            sorted_weights = weights[sorted_idx]
            
            cdf = np.cumsum(sorted_weights) / total_weight
            return np.interp(q, cdf, sorted_means)

def calculate_drift(baseline: TDigestEstimator, production: TDigestEstimator) -> float:
    """
    Computes Wasserstein distance between two distributions 
    using 100-point quantile approximation.
    """
    q = np.linspace(0, 1, 100)
    b_quantiles = baseline.get_quantiles(q)
    p_quantiles = production.get_quantiles(q)
    
    return float(wasserstein_distance(b_quantiles, p_quantiles))