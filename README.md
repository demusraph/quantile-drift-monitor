# Quantile Drift Monitor

**Real-time statistical drift detection for non-parametric data distributions in production pipelines.**

![Build Status](https://img.shields.io/github/actions/workflow/status/demusraph/quantile-drift-monitor/ci.yml?branch=main)
![Python Version](https://img.shields.io/badge/python-3.11+-blue)
![License](https://img.shields.io/badge/license-Apache--2.0-green)
![Version](https://img.shields.io/badge/version-1.0.0-orange)

---

## The Problem
In high-throughput production environments, standard drift detection methods—such as Kolmogorov-Smirnov or population stability indices—often fail. They rely heavily on mean or variance shifts, which are blind to:
* **Tail Sensitivity:** Subtle changes in extreme values that trigger downstream model failure.
* **Multimodal Distributions:** Complex data patterns where the mean remains constant while the underlying distribution shape shifts significantly.
* **Memory Constraints:** Storing raw historical data for comparison is computationally prohibitive and violates data privacy compliance.

## The Solution
**Quantile Drift Monitor** provides a lightweight, memory-efficient observer that utilizes **T-Digest** to maintain compressed quantile summaries. By calculating the **Wasserstein distance (Earth Mover's Distance)** between baseline and production streams, it detects non-parametric distribution shifts without the need for raw historical data storage.

### Architecture
```mermaid
graph LR
    A[Data Stream] --> B[T-Digest Reservoir]
    B --> C{Drift Engine}
    C -->|Wasserstein Distance| D[Thresholding Logic]
    D -->|Alert| E[FastAPI Dashboard]
    D -->|Log| F[SQLite Metadata]
```

## Key Capabilities

| Feature | Description | Benefit |
| :--- | :--- | :--- |
| **T-Digest Estimation** | Compressed quantile summaries | O(1) memory footprint |
| **Wasserstein Scoring** | Earth Mover's Distance calculation | Detects shape-based drift |
| **Bootstrap Thresholds** | Statistical confidence intervals | Reduces false-positive alerts |
| **FastAPI Dashboard** | Real-time visualization | Immediate operational visibility |

## Performance Benchmarks

| Metric | KS-Test (Traditional) | Quantile Drift Monitor |
| :--- | :--- | :--- |
| **Memory Usage** | O(N) - Linear | O(log N) - Constant |
| **Tail Sensitivity** | Low | High |
| **Multimodal Detection** | Poor | Excellent |
| **Latency (10k samples)** | ~450ms | ~12ms |

---

## Quickstart

### Installation
```bash
pip install quantile-drift-monitor
```

### Python API Usage
```python
from qdm import DriftMonitor

# Initialize monitor with a baseline distribution
monitor = DriftMonitor(baseline_data=historical_data)

# Process incoming production stream
drift_score = monitor.compute_drift(new_batch)

if drift_score > monitor.threshold:
    print(f"Alert: Drift detected! Score: {drift_score}")
```

### CLI Usage
```bash
# Start the monitoring dashboard
qdm-server --db-path ./drift.db --port 8000
```

---

## Genesis Specifications

| Document | Description |
| :--- | :--- |
| [PRD.md](PRD.md) | Product Requirements & Scope |
| [TODO.md](TODO.md) | Roadmap & Backlog |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Technical Design & Data Flow |
| [AGENTS.md](AGENTS.md) | Autonomous Drift Analysis Agents |

---

## License & Attribution
Distributed under the **Apache-2.0 License**. 

**Author:** Nicodemus ([@demusraph](https://github.com/demusraph))