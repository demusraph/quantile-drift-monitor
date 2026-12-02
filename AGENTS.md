# AGENTS.md: Quantile Drift Monitor

## 1. Project Overview & Core Mission
**Quantile Drift Monitor** is a high-performance statistical observability engine designed to detect distribution shifts in streaming data using non-parametric quantile estimation (T-Digest/KLL).

**Core Mission:** Provide sub-millisecond drift detection for production ML pipelines. Agents must prioritize memory efficiency, O(1) or O(log n) complexity for updates, and strict adherence to statistical rigor. No approximation errors are acceptable beyond the defined epsilon.

## 2. Local PowerShell Commands
All automation is orchestrated via `Invoke-Build` or direct `python -m` calls.

*   **Setup:** `python -m venv .venv && .\.venv\Scripts\Activate.ps1 && pip install -r requirements-dev.txt`
*   **Test:** `pytest tests/ --cov=src --cov-report=term-missing --durations=10`
*   **Run:** `python -m src.monitor --config configs/production.yaml --input stream://localhost:9092`
*   **Lint:** `ruff check src/ tests/ && mypy src/ --strict`
*   **Format:** `ruff format src/ tests/`

## 3. Engineering Invariants
*   **Zero-Placeholder Mandate:** Never commit `TODO` comments without an associated GitHub Issue ID. Never leave `pass` in production code; raise `NotImplementedError` if logic is deferred.
*   **Typing Strictness:** Every function/method must have full type hints. Use `Final`, `Protocol`, and `TypeVar` where applicable. `mypy --strict` must return exit code 0.
*   **Line Endings:** Enforce `LF` (`\n`) globally. Configure `.gitattributes` to prevent CRLF injection.
*   **Decoupling:** Business logic must be independent of I/O. Use Dependency Injection for data ingestion layers.
*   **Immutability:** Prefer `dataclasses(frozen=True)` for state management.

## 4. Self-Healing & Error Recovery Protocol
When an agent encounters a failure (e.g., `AssertionError`, `ValueError` in statistical processing):

1.  **Traceback Analysis:** Locate the root cause in `src/`. If the error is in the T-Digest logic, verify the mathematical bounds against the reference paper.
2.  **State Inspection:** Use `pdb` or `breakpoint()` to inspect the state of the quantile buffer.
3.  **Local Reproduction:** Create a minimal reproduction script in `tests/repro_issue_XXX.py`.
4.  **Fix & Verify:**
    *   Apply the fix.
    *   Run `pytest` on the specific reproduction script.
    *   Run the full test suite to ensure no regression in drift sensitivity.
5.  **Logging:** If the error is non-deterministic, implement a structured log capture using `structlog` to dump the offending data packet to `logs/error_dump.json`.

## 5. Definition of Done (DoD) Quality Gate
A task is only "Done" when the following conditions are met:

1.  **Functional:** All unit tests pass with 100% branch coverage for new logic.
2.  **Static Analysis:** `mypy --strict` passes; `ruff` reports zero violations.
3.  **Performance:** Benchmarks (via `pytest-benchmark`) show no degradation in throughput (ops/sec) or latency (p99).
4.  **Documentation:** Docstrings follow Google Style Guide. If a new module is added, `ARCHITECTURE.md` must be updated.
5.  **Code Review:** Peer-reviewed by at least one human or a secondary specialized agent (e.g., Security/Performance auditor).
6.  **Integration:** The feature is integrated into the CI/CD pipeline and passes the `smoke-test` stage.