from typing import Dict

import pandas as pd


def _build_user_level(events_df: pd.DataFrame) -> pd.DataFrame:
    user_df = (
        events_df.sort_values("timestamp")
        .groupby("user_id", as_index=False)
        .agg(
            {
                "variant": "first",
                "country": "first",
                "device": "first",
                "user_type": "first",
                "converted": "max",
                "timestamp": "min",
            }
        )
    )
    return user_df


def calculate_variant_metrics(events_df: pd.DataFrame) -> Dict[str, Dict[str, float]]:
    user_df = _build_user_level(events_df)

    visitors = user_df.groupby("variant")["user_id"].nunique().to_dict()
    conversions = user_df.groupby("variant")["converted"].sum().to_dict()

    metrics = {}
    for variant in ["A", "B"]:
        variant_visitors = int(visitors.get(variant, 0))
        variant_conversions = int(conversions.get(variant, 0))
        rate = (variant_conversions / variant_visitors) if variant_visitors else 0.0
        metrics[variant] = {
            "visitors": variant_visitors,
            "conversions": variant_conversions,
            "conversion_rate": rate,
        }

    rate_a = metrics["A"]["conversion_rate"]
    rate_b = metrics["B"]["conversion_rate"]
    lift = ((rate_b - rate_a) / rate_a) if rate_a > 0 else 0.0
    metrics["summary"] = {
        "conversion_rate_a": rate_a,
        "conversion_rate_b": rate_b,
        "lift": lift,
    }
    return metrics


def calculate_segment_metrics(events_df: pd.DataFrame, segment_col: str) -> pd.DataFrame:
    if segment_col not in events_df.columns:
        raise ValueError(f"Invalid segment column: {segment_col}")

    user_df = _build_user_level(events_df)
    segment_variant = (
        user_df.groupby([segment_col, "variant"], as_index=False)
        .agg(visitors=("user_id", "nunique"), conversions=("converted", "sum"))
        .copy()
    )
    segment_variant["conversion_rate"] = segment_variant["conversions"] / segment_variant["visitors"].clip(lower=1)

    pivot = segment_variant.pivot(index=segment_col, columns="variant", values="conversion_rate").fillna(0)
    for variant in ["A", "B"]:
        if variant not in pivot.columns:
            pivot[variant] = 0.0
    pivot["lift"] = (pivot["B"] - pivot["A"]) / pivot["A"].replace(0, pd.NA)
    pivot["lift"] = pivot["lift"].fillna(0.0)

    result = pivot.reset_index().rename(columns={"A": "conversion_a", "B": "conversion_b"})
    return result


def calculate_conversion_trend(events_df: pd.DataFrame) -> pd.DataFrame:
    user_df = _build_user_level(events_df)
    user_df["date"] = pd.to_datetime(user_df["timestamp"]).dt.date

    trend = (
        user_df.groupby(["date", "variant"], as_index=False)
        .agg(visitors=("user_id", "nunique"), conversions=("converted", "sum"))
        .sort_values(["date", "variant"])
    )
    trend["conversion_rate"] = trend["conversions"] / trend["visitors"].clip(lower=1)
    return trend
