from fastapi import FastAPI, BackgroundTasks
from .models import DataPoint
from .core import TDigestEstimator, calculate_drift
import sqlite3

app = FastAPI(title="Quantile Drift Monitor")
baseline_store = TDigestEstimator()
prod_store = TDigestEstimator()

@app.on_event("startup")
def init_db():
    with sqlite3.connect("drift.db") as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS drift_logs (
                id TEXT PRIMARY KEY,
                metric_name TEXT,
                score REAL,
                is_drift INTEGER,
                ts DATETIME
            )
        """)

@app.post("/ingest")
async def ingest(data: DataPoint, background_tasks: BackgroundTasks):
    background_tasks.add_task(prod_store.add, data.value)
    return {"status": "accepted"}

@app.get("/health")
async def health():
    return {"status": "operational", "samples": sum(c[1] for c in prod_store.centroids)}