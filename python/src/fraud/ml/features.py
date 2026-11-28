"""Feature engineering shared by training and serving (no training/serving skew)."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence

import numpy as np

from fraud.ml.data import Transaction

FEATURES: tuple[str, ...] = (
    "amount_log",
    "balance_error_orig",
    "drains_account",
    "dest_balance_error",
    "is_transfer",
    "is_cash_out",
    "hour_sin",
    "hour_cos",
    "night_time",
    "tx_count_1h",
    "new_device",
)


def featurize(tx: Transaction) -> dict[str, float]:
    hour_angle = 2 * math.pi * tx.hour / 24
    return {
        "amount_log": math.log1p(max(tx.amount, 0.0)),
        "balance_error_orig": tx.old_balance_orig - tx.amount - tx.new_balance_orig,
        "drains_account": float(
            tx.old_balance_orig > 0 and tx.amount >= 0.99 * tx.old_balance_orig
        ),
        "dest_balance_error": tx.old_balance_dest + tx.amount - tx.new_balance_dest,
        "is_transfer": float(tx.tx_type == "TRANSFER"),
        "is_cash_out": float(tx.tx_type == "CASH_OUT"),
        "hour_sin": math.sin(hour_angle),
        "hour_cos": math.cos(hour_angle),
        "night_time": float(tx.hour <= 5 or tx.hour >= 23),
        "tx_count_1h": float(tx.tx_count_1h),
        "new_device": float(tx.new_device),
    }


def to_matrix(rows: Sequence[Mapping[str, float]]) -> np.ndarray:
    """Order features consistently; unknown features are ignored, missing ones are 0."""
    return np.array([[float(r.get(name, 0.0)) for name in FEATURES] for r in rows], dtype=float)
