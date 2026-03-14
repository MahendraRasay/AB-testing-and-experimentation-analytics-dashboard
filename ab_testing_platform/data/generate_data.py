import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

from ab_testing_platform.database.mongodb_connection import load_dataframe_to_mongodb


COUNTRIES = ["USA", "India", "UK", "Germany", "Canada", "Other"]
COUNTRY_WEIGHTS = [0.30, 0.25, 0.15, 0.10, 0.10, 0.10]

DEVICES = ["Mobile", "Desktop", "Tablet"]
DEVICE_WEIGHTS = [0.60, 0.35, 0.05]

USER_TYPES = ["New", "Returning"]
USER_TYPE_WEIGHTS = [0.70, 0.30]

VARIANTS = ["A", "B"]
VARIANT_WEIGHTS = [0.5, 0.5]

BASE_CONVERSION = {"A": 0.05, "B": 0.07}

DEVICE_FACTOR = {"Mobile": 1.05, "Desktop": 1.0, "Tablet": 0.95}
COUNTRY_FACTOR = {
    "USA": 1.10,
    "India": 0.95,
    "UK": 1.02,
    "Germany": 0.98,
    "Canada": 1.03,
    "Other": 0.92,
}
USER_TYPE_FACTOR = {"New": 0.92, "Returning": 1.25}


def _simulate_users(num_users: int, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    user_ids = np.arange(1, num_users + 1)
    variants = rng.choice(VARIANTS, p=VARIANT_WEIGHTS, size=num_users)
    countries = rng.choice(COUNTRIES, p=COUNTRY_WEIGHTS, size=num_users)
    devices = rng.choice(DEVICES, p=DEVICE_WEIGHTS, size=num_users)
    user_types = rng.choice(USER_TYPES, p=USER_TYPE_WEIGHTS, size=num_users)

    probabilities = []
    for variant, country, device, user_type in zip(variants, countries, devices, user_types):
        p = BASE_CONVERSION[variant]
        p *= COUNTRY_FACTOR[country]
        p *= DEVICE_FACTOR[device]
        p *= USER_TYPE_FACTOR[user_type]
        probabilities.append(min(max(p, 0.001), 0.95))

    converted = rng.binomial(1, probabilities)

    users_df = pd.DataFrame(
        {
            "user_id": user_ids,
            "variant": variants,
            "country": countries,
            "device": devices,
            "user_type": user_types,
            "converted": converted,
        }
    )
    return users_df


def _generate_event_sequence(converted: int, event_count: int, rng: np.random.Generator) -> List[str]:
    if converted == 1:
        event_count = max(4, event_count)
        base = ["page_view", "product_view", "add_to_cart", "purchase"]
        extras_needed = event_count - len(base)
        extras = list(rng.choice(["page_view", "product_view"], size=extras_needed, replace=True))
        sequence = base[:-1] + extras + [base[-1]]
        return sequence[:5]

    terminal_event = rng.choice(["page_view", "product_view", "add_to_cart"], p=[0.45, 0.35, 0.20])
    base_funnel = ["page_view", "product_view", "add_to_cart"]
    terminal_idx = base_funnel.index(terminal_event)
    sequence = base_funnel[: terminal_idx + 1]

    while len(sequence) < event_count:
        sequence.append(rng.choice(["page_view", "product_view", terminal_event], p=[0.2, 0.4, 0.4]))

    return sequence[:5]


def _simulate_events(users_df: pd.DataFrame, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed + 1)
    start_date = datetime(2026, 1, 1)

    records: List[Dict] = []
    event_count_choices = np.array([1, 2, 3, 4, 5])
    event_count_weights = np.array([0.05, 0.15, 0.35, 0.30, 0.15])

    for row in users_df.itertuples(index=False):
        user_start = start_date + timedelta(days=int(rng.integers(0, 60)), minutes=int(rng.integers(0, 1440)))
        event_count = int(rng.choice(event_count_choices, p=event_count_weights))
        events = _generate_event_sequence(row.converted, event_count, rng)

        for step, event_type in enumerate(events):
            event_time = user_start + timedelta(minutes=step * int(rng.integers(2, 25)))
            records.append(
                {
                    "user_id": int(row.user_id),
                    "variant": row.variant,
                    "country": row.country,
                    "device": row.device,
                    "user_type": row.user_type,
                    "event_type": event_type,
                    "timestamp": event_time,
                    "converted": int(row.converted),
                }
            )

    events_df = pd.DataFrame(records)
    events_df["timestamp"] = pd.to_datetime(events_df["timestamp"])
    events_df.sort_values(["user_id", "timestamp"], inplace=True)
    events_df.reset_index(drop=True, inplace=True)
    return events_df


def generate_experiment_data(num_users: int = 5_000, seed: int = 42) -> Tuple[pd.DataFrame, pd.DataFrame]:
    users_df = _simulate_users(num_users=num_users, seed=seed)
    events_df = _simulate_events(users_df=users_df, seed=seed)
    return users_df, events_df


def save_dataframes(users_df: pd.DataFrame, events_df: pd.DataFrame, output_dir: Path) -> Tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    users_path = output_dir / "users.csv"
    events_path = output_dir / "experiment_events.csv"

    users_df.to_csv(users_path, index=False)
    events_df.to_csv(events_path, index=False)

    return users_path, events_path


def load_generated_data_to_mongodb(users_df: pd.DataFrame, events_df: pd.DataFrame) -> None:
    experiments_df = pd.DataFrame(
        [
            {
                "experiment_id": "exp_checkout_button_color",
                "name": "Checkout Button Color Test",
                "description": "Change checkout button color from blue (A) to green (B)",
                "variant_a": "blue",
                "variant_b": "green",
                "status": "completed",
                "created_at": datetime.now(timezone.utc),
            }
        ]
    )

    summary_df = pd.DataFrame(
        [
            {
                "experiment_id": "exp_checkout_button_color",
                "generated_at": datetime.now(timezone.utc),
                "users": int(users_df["user_id"].nunique()),
                "events": int(len(events_df)),
            }
        ]
    )

    load_dataframe_to_mongodb(collection_name="experiments", dataframe=experiments_df, clear_existing=True)
    load_dataframe_to_mongodb(collection_name="users", dataframe=users_df, clear_existing=True)
    load_dataframe_to_mongodb(collection_name="events", dataframe=events_df, clear_existing=True)
    load_dataframe_to_mongodb(collection_name="experiment_results", dataframe=summary_df, clear_existing=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic A/B testing event data.")
    parser.add_argument("--num-users", type=int, default=5_000, help="Number of users to simulate.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed.")
    parser.add_argument(
        "--output-dir",
        type=str,
        default=str(Path(__file__).resolve().parent),
        help="Directory where CSV files will be saved.",
    )
    parser.add_argument(
        "--skip-mongodb",
        action="store_true",
        help="If set, do not load generated data to MongoDB.",
    )
    args = parser.parse_args()

    users_df, events_df = generate_experiment_data(num_users=args.num_users, seed=args.seed)
    users_path, events_path = save_dataframes(users_df=users_df, events_df=events_df, output_dir=Path(args.output_dir))

    print(f"Saved users data to: {users_path}")
    print(f"Saved event data to: {events_path}")
    print(f"Total users: {users_df['user_id'].nunique():,}")
    print(f"Total events: {len(events_df):,}")

    if not args.skip_mongodb:
        try:
            load_generated_data_to_mongodb(users_df=users_df, events_df=events_df)
            print("Loaded generated data into MongoDB collections: experiments, users, events, experiment_results")
        except Exception as exc:
            print(f"MongoDB load skipped due to error: {exc}")


if __name__ == "__main__":
    main()
