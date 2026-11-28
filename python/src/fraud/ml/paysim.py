"""Loader for the PaySim dataset (Kaggle: ealaxi/paysim1)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from fraud.ml.data import Transaction

COLUMNS = [
    "step",
    "type",
    "amount",
    "nameOrig",
    "oldbalanceOrg",
    "newbalanceOrig",
    "oldbalanceDest",
    "newbalanceDest",
    "isFraud",
]


def find_csv(folder: Path) -> Path:
    candidates = sorted(folder.rglob("*.csv"), key=lambda p: p.stat().st_size, reverse=True)
    if not candidates:
        raise FileNotFoundError(f"no CSV file found under {folder}")
    return candidates[0]


def load_paysim(
    csv: Path, max_rows: int = 500_000, seed: int = 7
) -> tuple[list[Transaction], np.ndarray]:
    """Keep every fraud row, sample legitimate rows up to ``max_rows`` (0 = all)."""
    df = pd.read_csv(csv, usecols=COLUMNS)
    df["tx_count_1h"] = df.groupby(["nameOrig", "step"])["step"].transform("count")
    if max_rows and len(df) > max_rows:
        fraud = df[df["isFraud"] == 1]
        legit = df[df["isFraud"] == 0].sample(n=max(max_rows - len(fraud), 1), random_state=seed)
        df = pd.concat([fraud, legit]).sample(frac=1.0, random_state=seed)
    rows = [
        Transaction(
            tx_type=str(r.type).replace("-", "_"),
            amount=float(r.amount),
            old_balance_orig=float(r.oldbalanceOrg),
            new_balance_orig=float(r.newbalanceOrig),
            old_balance_dest=float(r.oldbalanceDest),
            new_balance_dest=float(r.newbalanceDest),
            hour=int(r.step) % 24,
            tx_count_1h=int(r.tx_count_1h),
            new_device=False,
        )
        for r in df.itertuples(index=False)
    ]
    return rows, df["isFraud"].to_numpy(dtype=int)
