from typing import Dict, Tuple

import numpy as np
from scipy.stats import norm


def two_proportion_z_test(
    conversions_a: int,
    visitors_a: int,
    conversions_b: int,
    visitors_b: int,
) -> Tuple[float, float]:
    if visitors_a == 0 or visitors_b == 0:
        return 0.0, 1.0

    p1 = conversions_a / visitors_a
    p2 = conversions_b / visitors_b
    pooled_p = (conversions_a + conversions_b) / (visitors_a + visitors_b)

    standard_error = np.sqrt(pooled_p * (1 - pooled_p) * ((1 / visitors_a) + (1 / visitors_b)))
    if standard_error == 0:
        return 0.0, 1.0

    z_score = (p2 - p1) / standard_error
    p_value = 2 * (1 - norm.cdf(abs(z_score)))
    return float(z_score), float(p_value)


def confidence_interval_difference(
    conversions_a: int,
    visitors_a: int,
    conversions_b: int,
    visitors_b: int,
    confidence_level: float = 0.95,
) -> Tuple[float, float]:
    if visitors_a == 0 or visitors_b == 0:
        return 0.0, 0.0

    p1 = conversions_a / visitors_a
    p2 = conversions_b / visitors_b
    diff = p2 - p1

    z_critical = norm.ppf(1 - (1 - confidence_level) / 2)
    se = np.sqrt((p1 * (1 - p1) / visitors_a) + (p2 * (1 - p2) / visitors_b))

    lower = diff - z_critical * se
    upper = diff + z_critical * se
    return float(lower), float(upper)


def evaluate_experiment_significance(
    conversions_a: int,
    visitors_a: int,
    conversions_b: int,
    visitors_b: int,
    alpha: float = 0.05,
) -> Dict[str, float]:
    z_score, p_value = two_proportion_z_test(
        conversions_a=conversions_a,
        visitors_a=visitors_a,
        conversions_b=conversions_b,
        visitors_b=visitors_b,
    )
    ci_lower, ci_upper = confidence_interval_difference(
        conversions_a=conversions_a,
        visitors_a=visitors_a,
        conversions_b=conversions_b,
        visitors_b=visitors_b,
    )

    is_significant = p_value < alpha
    return {
        "z_score": z_score,
        "p_value": p_value,
        "ci_lower": ci_lower,
        "ci_upper": ci_upper,
        "alpha": alpha,
        "confidence_level": 1 - alpha,
        "is_significant": is_significant,
    }
