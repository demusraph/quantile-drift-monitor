# PRD: Quantile Drift Monitor (QDM)

## 1. Executive Summary & Problem-Solution Fit
**Quantile Drift Monitor (QDM)** is a high-performance observability engine designed to detect statistical distribution shifts in production ML pipelines. Unlike parametric drift detectors (e.g., KS-test, PSI) that assume normality or focus on central tendency, QDM utilizes **T-Digest** data structures to maintain high-fidelity quantile summaries of streaming data. By calculating the **1st Wasserstein Distance** between baseline and production distributions, QDM identifies subtle tail-risk shifts and multimodal divergence that traditional monitoring tools overlook.

## 2. Target Personas & Core User Stories
*   **ML Engineer:** "As an MLE, I want to detect drift in model output distributions without storing raw production logs, so that I can maintain compliance and model performance within memory-constrained environments."
*   **Data Scientist:** "As a DS, I want to quantify the magnitude of distribution shift using Wasserstein distance, so that I can differentiate between transient noise and actionable model degradation."
*   **SRE/DevOps:** "As an SRE, I want a lightweight, low-latency monitoring sidecar, so that I can trigger automated retraining pipelines without introducing significant overhead to the inference path."

## 3. MoSCoW Feature Matrix

| Priority | Feature | Description |
| :--- | :--- | :--- |
| **P0** | T-Digest Integration | Memory-efficient quantile estimation using `tdigest` C-extensions. |
| **P0** | Wasserstein Metric | Implementation of 1st Wasserstein distance for non-parametric comparison. |
| **P0** | Sliding Window | Time-decaying or fixed-size windowing for production stream buffers. |
| **P1** | Bootstrap Thresholding | Automated drift detection using bootstrap-derived confidence intervals. |
| **P1** | FastAPI Dashboard | Real-time visualization of drift scores and distribution overlap. |
| **P1** | Alerting Hooks | Webhook/Slack integration for threshold violation notifications. |
| **P2** | Multi-feature Support | Parallel processing of high-dimensional feature vectors. |
| **P2** | Schema Registry | Integration with Confluent/Avro for automated feature schema validation. |

## 4. Non-Functional Requirements
*   **Latency (p95):** Drift calculation must complete in < 50ms per batch for a 10k sample window.
*   **Memory Footprint:** Constant memory complexity $O(k \log k)$ where $k$ is the number of centroids in the T-Digest; max memory usage < 128MB per instance.
*   **Offline-Readiness:** The core engine must be decoupled from the API layer, allowing for batch-mode execution in offline CI/CD pipelines or Airflow DAGs.
*   **Concurrency:** Thread-safe implementation for multi-worker inference environments (Gunicorn/Uvicorn).
*   **Language:** Python 3.11+ with strict `mypy` type hinting and `numpy`/`scipy` vectorized operations.

## 5. Quantitative Success Metrics & KPIs
*   **Drift Detection Sensitivity (F1-Score):** Achieve > 0.90 F1-score on synthetic datasets with injected tail-drift (e.g., 5% shift in 99th percentile).
*   **Computational Overhead:** CPU utilization impact on inference service < 2% under load.
*   **Memory Stability:** Zero memory growth over a 72-hour continuous stream (verified via Valgrind/Memray).
*   **Mean Time to Detect (MTTD):** Detection of significant distribution shift within 3 batches of production data.

## 6. Technical Constraints
*   **Data Structures:** No raw data persistence. All state must be encapsulated in serialized T-Digest objects.
*   **Serialization:** Protobuf or Msgpack for state persistence to ensure cross-process compatibility.
*   **Dependencies:** Minimal dependency graph; strictly `numpy`, `scipy`, `tdigest`, `fastapi`, `pydantic`.