import asyncio
import json
import sqlite3
import time
from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

# --- Core Infrastructure ---

class DriftMonitorDB:
    def __init__(self, db_path: str = "drift_monitor.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp REAL,
                    feature_name TEXT,
                    quantile_value REAL,
                    drift_score REAL
                )
            """)

    def log_metric(self, feature: str, value: float, score: float):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO metrics (timestamp, feature_name, quantile_value, drift_score) VALUES (?, ?, ?, ?)",
                (time.time(), feature, value, score)
            )

    def get_latest_metrics(self) -> List[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM metrics ORDER BY timestamp DESC LIMIT 20")
            return [dict(row) for row in cursor.fetchall()]

# --- FastAPI Application ---

app = FastAPI(title="Quantile Drift Monitor")
db = DriftMonitorDB()

class MetricInput(BaseModel):
    feature: str
    value: float
    score: float

@app.post("/api/metrics")
async def post_metric(metric: MetricInput):
    db.log_metric(metric.feature, metric.value, metric.score)
    return {"status": "success"}

@app.get("/", response_class=HTMLResponse)
async def dashboard():
    metrics = db.get_latest_metrics()
    metrics_json = json.dumps(metrics)
    
    return f"""
<!DOCTYPE html>
<html lang="en" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        body {{ background-color: #09090B; color: #FAFAFA; font-family: 'Inter', sans-serif; }}
        .card {{ background-color: #121214; border: 1px solid #27272A; }}
        .mono {{ font-family: 'ui-monospace', monospace; }}
    </style>
</head>
<body class="p-8">
    <div class="max-w-6xl mx-auto">
        <header class="mb-10">
            <h1 class="text-2xl font-semibold tracking-tight">Quantile Drift Monitor</h1>
            <p class="text-zinc-500 text-sm mt-1">Real-time statistical distribution tracking</p>
        </header>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <div class="card p-6 rounded-xl">
                <h3 class="text-zinc-500 text-xs uppercase tracking-wider font-bold">Active Features</h3>
                <p class="text-3xl font-mono mt-2">12</p>
            </div>
            <div class="card p-6 rounded-xl">
                <h3 class="text-zinc-500 text-xs uppercase tracking-wider font-bold">Avg Drift Score</h3>
                <p class="text-3xl font-mono mt-2">0.042</p>
            </div>
            <div class="card p-6 rounded-xl">
                <h3 class="text-zinc-500 text-xs uppercase tracking-wider font-bold">System Status</h3>
                <div class="flex items-center mt-3">
                    <span class="h-2 w-2 rounded-full bg-emerald-500 mr-2"></span>
                    <span class="text-sm">Operational</span>
                </div>
            </div>
        </div>

        <div class="card rounded-xl overflow-hidden">
            <table class="w-full text-left text-sm">
                <thead class="bg-zinc-900/50 border-b border-zinc-800">
                    <tr>
                        <th class="p-4 text-zinc-500 font-medium">Timestamp</th>
                        <th class="p-4 text-zinc-500 font-medium">Feature</th>
                        <th class="p-4 text-zinc-500 font-medium">Quantile</th>
                        <th class="p-4 text-zinc-500 font-medium">Drift Score</th>
                    </tr>
                </thead>
                <tbody id="metrics-body">
                </tbody>
            </table>
        </div>
    </div>

    <script>
        const metrics = {metrics_json};
        const tbody = document.getElementById('metrics-body');
        
        metrics.forEach(m => {{
            const row = document.createElement('tr');
            row.className = 'border-b border-zinc-800/50 hover:bg-zinc-900/30 transition-colors';
            row.innerHTML = `
                <td class="p-4 mono text-zinc-400">${{new Date(m.timestamp * 1000).toLocaleTimeString()}}</td>
                <td class="p-4 font-medium">${{m.feature_name}}</td>
                <td class="p-4 mono">${{m.quantile_value.toFixed(4)}}</td>
                <td class="p-4 mono ${{m.drift_score > 0.1 ? 'text-red-400' : 'text-emerald-400'}}">
                    ${{m.drift_score.toFixed(4)}}
                </td>
            `;
            tbody.appendChild(row);
        }});
    </script>
</body>
</html>
    """