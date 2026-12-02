from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import uuid

class DataPoint(BaseModel):
    metric_name: str = Field(..., min_length=1, max_length=64)
    value: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class DriftRecord(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    metric_name: str
    drift_score: float
    threshold: float
    is_drift: bool
    created_at: datetime = Field(default_factory=datetime.utcnow)

class DistributionSummary(BaseModel):
    metric_name: str
    count: int
    min: float
    max: float
    p50: float
    p95: float
    p99: float