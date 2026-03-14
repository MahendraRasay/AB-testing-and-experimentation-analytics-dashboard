from typing import Optional

import pandas as pd
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from ab_testing_platform.analytics.metrics import (
    calculate_conversion_trend,
    calculate_segment_metrics,
    calculate_variant_metrics,
)
from ab_testing_platform.analytics.statistical_tests import evaluate_experiment_significance
from ab_testing_platform.backend.assignment_service import assign_variant, build_experiment_payload
from ab_testing_platform.database.mongodb_connection import get_database


router = APIRouter(prefix="/experiments", tags=["experiments"])


class ExperimentCreateRequest(BaseModel):
    experiment_id: str = Field(..., description="Unique experiment id")
    name: str
    description: str
    split_ratio_a: float = 0.5
    split_ratio_b: float = 0.5


class AssignmentRequest(BaseModel):
    user_id: int


def _load_events_df() -> pd.DataFrame:
    db = get_database()
    records = list(db["events"].find({}, {"_id": 0}))
    if not records:
        raise HTTPException(status_code=404, detail="No events found. Generate and load data first.")
    df = pd.DataFrame(records)
    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df


@router.post("/create")
def create_experiment(payload: ExperimentCreateRequest):
    if abs((payload.split_ratio_a + payload.split_ratio_b) - 1.0) > 1e-9:
        raise HTTPException(status_code=400, detail="Split ratios must sum to 1.0")

    db = get_database()
    if db["experiments"].find_one({"experiment_id": payload.experiment_id}):
        raise HTTPException(status_code=409, detail="Experiment already exists")

    experiment_doc = build_experiment_payload(
        experiment_id=payload.experiment_id,
        name=payload.name,
        description=payload.description,
        split_ratio_a=payload.split_ratio_a,
        split_ratio_b=payload.split_ratio_b,
    )
    db["experiments"].insert_one(experiment_doc)
    return {"message": "Experiment created", "experiment": {k: v for k, v in experiment_doc.items() if k != "_id"}}


@router.get("")
def list_experiments(status: Optional[str] = None):
    db = get_database()
    query = {"status": status} if status else {}
    records = list(db["experiments"].find(query, {"_id": 0}))
    return {"experiments": records, "count": len(records)}


@router.post("/{experiment_id}/assign")
def assign_user(experiment_id: str, payload: AssignmentRequest):
    db = get_database()
    experiment = db["experiments"].find_one({"experiment_id": experiment_id}, {"_id": 0})
    if not experiment:
        raise HTTPException(status_code=404, detail="Experiment not found")

    split_ratio_b = float(experiment.get("split_ratio_b", 0.5))
    variant = assign_variant(user_id=payload.user_id, experiment_id=experiment_id, split_ratio_b=split_ratio_b)
    return {"user_id": payload.user_id, "experiment_id": experiment_id, "variant": variant}


@router.get("/{experiment_id}/metrics")
def get_experiment_metrics(experiment_id: str):
    events_df = _load_events_df()
    metrics = calculate_variant_metrics(events_df)
    stats = evaluate_experiment_significance(
        conversions_a=metrics["A"]["conversions"],
        visitors_a=metrics["A"]["visitors"],
        conversions_b=metrics["B"]["conversions"],
        visitors_b=metrics["B"]["visitors"],
    )

    return {
        "experiment_id": experiment_id,
        "metrics": metrics,
        "statistical_test": stats,
        "decision": "Variant B significantly outperforms Variant A"
        if stats["is_significant"] and metrics["summary"]["conversion_rate_b"] > metrics["summary"]["conversion_rate_a"]
        else "No statistically significant improvement for Variant B",
    }


@router.get("/{experiment_id}/segments")
def get_segment_analysis(
    experiment_id: str,
    segment_by: str = Query("device", pattern="^(country|device|user_type)$"),
):
    events_df = _load_events_df()
    segment_df = calculate_segment_metrics(events_df, segment_col=segment_by)
    return {"experiment_id": experiment_id, "segment_by": segment_by, "rows": segment_df.to_dict(orient="records")}


@router.get("/{experiment_id}/timeline")
def get_timeline(experiment_id: str):
    events_df = _load_events_df()
    trend_df = calculate_conversion_trend(events_df)
    return {"experiment_id": experiment_id, "trend": trend_df.to_dict(orient="records")}
