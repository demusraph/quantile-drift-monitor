# ARCHITECTURE.md: Quantile Drift Monitor

## 1. High-Level System Topology

The system operates as a sidecar-capable observer. It ingests telemetry via a REST API, processes data through a T-Digest reservoir to maintain memory-efficient quantile approximations, and persists state to a local SQLite instance.

```mermaid
graph TD
    subgraph Ingest
        API[FastAPI Endpoint] --> Validator[Pydantic v2 Schema]
    end
    subgraph Processing
        Validator --> Buffer[In-Memory Sliding Window]
        Buffer --> TDigest[T-Digest Estimator]
        TDigest --> EMD[Wasserstein Distance Engine]
    end
    subgraph Storage
        EMD --> SQLite[(SQLite / drift.db)]
    end
    subgraph Presentation
        SQLite --> Dashboard[Tailwind/HTMX Frontend]
    end
```

## 2. Tech Stack Rationale

*   **Python 3.11+**: Utilizes `TaskGroup` for structured concurrency and `Self` type hints for fluent API design.
*   **Pydantic v2**: Core validation layer. Leverages Rust-based parsing for high-throughput schema enforcement.
*   **T-Digest**: Chosen over histogram binning for superior accuracy in tail-quantile estimation (P99+) without storing raw data.
*   **FastAPI**: Asynchronous I/O bound performance; native OpenAPI generation for external integration.
*   **SQLite (with `aiosqlite`)**: ACID-compliant local persistence. Sufficient for drift metadata; avoids the operational overhead of Postgres/Redis for a "lightweight" requirement.
*   **Tailwind CSS + HTMX**: Eliminates heavy JS frameworks (React/Vue). Provides reactive dashboard updates via server-side partials, reducing client-side complexity.

## 3. Module & Directory Layout

```text
/src
├── api/                # FastAPI routers and dependency injection
├── core/
│   ├── digest.py       # T-Digest implementation/wrapper
│   ├── metrics.py      # Wasserstein distance calculation logic
│   └── window.py       # Sliding window state management
├── db/
│   ├── models.py       # Pydantic/SQLAlchemy schemas
│   └── repository.py   # Async SQLite CRUD operations
├── web/
│   ├── templates/      # Jinja2 templates
│   └── static/         # Tailwind CSS assets
└── main.py             # Application entry point
```

## 4. Data Flow & Component Interaction Pipeline

1.  **Ingestion**: Incoming data points are validated against a `MetricSchema`. If valid, they are pushed to an `AsyncQueue`.
2.  **Reservoir Update**: A background worker consumes the queue, updating the `TDigest` object. The `TDigest` maintains a compressed representation of the distribution (centroids).
3.  **Drift Calculation**:
    *   The system maintains two `TDigest` instances: `Baseline` (static) and `Production` (sliding window).
    *   On a configurable interval, the `EMD` engine computes the Wasserstein distance between the two distributions.
    *   Formula: $\int |F_p(x) - F_b(x)| dx$ (approximated via T-Digest centroids).
4.  **Persistence**: The resulting drift score, timestamp, and metadata are committed to SQLite.
5.  **Visualization**: The Dashboard polls the SQLite store, rendering the drift trend line using Tailwind-styled SVG charts.

## 5. Security & Boundary Isolation

*   **Input Sanitization**: Pydantic v2 `Field` constraints strictly enforce data types and ranges to prevent injection of malformed numeric data.
*   **Memory Safety**: The sliding window is bounded by `max_samples`. Once exceeded, the oldest samples are evicted, preventing OOM (Out-of-Memory) attacks.
*   **Boundary Isolation**:
    *   **API Layer**: Stateless, no direct access to the filesystem.
    *   **Storage Layer**: Abstracted via `Repository` pattern; no raw SQL execution allowed outside `db/repository.py`.
    *   **Concurrency**: All I/O operations are wrapped in `asyncio` locks to prevent race conditions during T-Digest state updates.
*   **Dependency Pinning**: All dependencies are strictly pinned in `pyproject.toml` with hash verification to ensure supply-chain integrity.