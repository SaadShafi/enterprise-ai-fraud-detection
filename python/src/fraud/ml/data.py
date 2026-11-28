"""Synthetic PaySim-style transaction generator.

Real fraud datasets (PaySim, IEEE-CIS) cannot be redistributed in this repository, so
tests and demos use a generator that reproduces their best-known fraud patterns:
TRANSFER / CASH_OUT that drain the sender's balance, unusual hours, bursts of activity
and unknown devices.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

TX_TYPES = ("PAYMENT", "TRANSFER", "CASH_OUT", "DEBIT")


@dataclass(frozen=True, slots=True)
class Transaction:
    tx_type: str
    amount: float
    old_balance_orig: float
    new_balance_orig: float
    old_balance_dest: float
    new_balance_dest: float
    hour: int
    tx_count_1h: int
    new_device: bool


def generate(
    n: int = 20_000, fraud_rate: float = 0.015, seed: int = 7
) -> tuple[list[Transaction], np.ndarray]:
    """Return ``n`` transactions and their labels (1 = fraud)."""
    if not 0.0 < fraud_rate < 0.5:
        raise ValueError("fraud_rate must be between 0 and 0.5")
    rng = np.random.default_rng(seed)
    labels = (rng.random(n) < fraud_rate).astype(int)
    rows: list[Transaction] = []
    for is_fraud in labels:
        balance = float(rng.lognormal(mean=9.0, sigma=1.2))
        dest_balance = float(rng.lognormal(mean=9.5, sigma=1.5))
        if is_fraud:
            tx_type = str(rng.choice(["TRANSFER", "CASH_OUT"]))
            drain = rng.random() < 0.85
            amount = balance if drain else float(balance * rng.uniform(0.3, 0.9))
            hour = (
                int(rng.choice([0, 1, 2, 3, 4, 23]))
                if rng.random() < 0.6
                else int(rng.integers(0, 24))
            )
            velocity = int(rng.poisson(6))
            new_device = bool(rng.random() < 0.7)
            # mule accounts often do not reflect the incoming amount
            dest_after = dest_balance if rng.random() < 0.5 else dest_balance + amount
        else:
            tx_type = str(rng.choice(TX_TYPES, p=[0.45, 0.15, 0.3, 0.1]))
            amount = float(min(balance, rng.lognormal(mean=6.5, sigma=1.1)))
            hour = int(np.clip(rng.normal(14, 4), 0, 23))
            velocity = int(rng.poisson(1))
            new_device = bool(rng.random() < 0.05)
            dest_after = dest_balance + amount
        rows.append(
            Transaction(
                tx_type=tx_type,
                amount=round(amount, 2),
                old_balance_orig=round(balance, 2),
                new_balance_orig=round(max(balance - amount, 0.0), 2),
                old_balance_dest=round(dest_balance, 2),
                new_balance_dest=round(dest_after, 2),
                hour=hour,
                tx_count_1h=velocity,
                new_device=new_device,
            )
        )
    return rows, labels
