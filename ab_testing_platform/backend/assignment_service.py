import hashlib
from datetime import datetime
from typing import Dict


def assign_variant(user_id: int, experiment_id: str, split_ratio_b: float = 0.5) -> str:
    key = f"{experiment_id}:{user_id}".encode("utf-8")
    digest = hashlib.sha256(key).hexdigest()
    bucket = int(digest[:8], 16) / 0xFFFFFFFF
    return "B" if bucket < split_ratio_b else "A"


def build_experiment_payload(
    experiment_id: str,
    name: str,
    description: str,
    split_ratio_a: float = 0.5,
    split_ratio_b: float = 0.5,
) -> Dict:
    return {
        "experiment_id": experiment_id,
        "name": name,
        "description": description,
        "split_ratio_a": split_ratio_a,
        "split_ratio_b": split_ratio_b,
        "status": "active",
        "created_at": datetime.utcnow(),
    }
