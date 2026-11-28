from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from fraud.ml import train as train_mod
from fraud.ml.paysim import find_csv, load_paysim


def write_paysim(path: Path, n: int = 4_000, seed: int = 0) -> Path:
    """A small file with the exact PaySim schema and its fraud pattern."""
    rng = np.random.default_rng(seed)
    fraud = rng.random(n) < 0.05
    amount = np.where(fraud, rng.uniform(5_000, 50_000, n), rng.uniform(10, 2_000, n))
    old = np.where(fraud, amount, amount + rng.uniform(100, 10_000, n))
    df = pd.DataFrame(
        {
            "step": rng.integers(1, 744, n),
            "type": np.where(
                fraud,
                rng.choice(["TRANSFER", "CASH_OUT"], n),
                rng.choice(["PAYMENT", "CASH_IN", "DEBIT"], n),
            ),
            "amount": amount.round(2),
            "nameOrig": [f"C{i % 900}" for i in range(n)],
            "oldbalanceOrg": old.round(2),
            "newbalanceOrig": (old - amount).round(2),
            "nameDest": [f"M{i}" for i in range(n)],
            "oldbalanceDest": rng.uniform(0, 5_000, n).round(2),
            "newbalanceDest": rng.uniform(0, 5_000, n).round(2),
            "isFraud": fraud.astype(int),
            "isFlaggedFraud": 0,
        }
    )
    target = path / "PS_log.csv"
    df.to_csv(target, index=False)
    return target


def test_loader_keeps_all_fraud_and_samples(tmp_path: Path) -> None:
    csv = write_paysim(tmp_path)
    rows, labels = load_paysim(csv, max_rows=1_000)
    assert len(rows) == len(labels) == 1_000
    assert labels.sum() == pd.read_csv(csv)["isFraud"].sum()
    assert {r.tx_type for r in rows} >= {"TRANSFER", "CASH_OUT"}
    assert all(0 <= r.hour < 24 for r in rows)


def test_find_csv(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        find_csv(tmp_path)
    write_paysim(tmp_path, n=50)
    assert find_csv(tmp_path).name == "PS_log.csv"


def test_cli_trains_on_kaggle_schema(tmp_path: Path) -> None:
    write_paysim(tmp_path)
    metrics = tmp_path / "metrics.json"
    result = train_mod.main(
        [
            "--source",
            "kaggle",
            "--data",
            str(tmp_path),
            "--rows",
            "0",
            "--out",
            str(tmp_path / "m.joblib"),
            "--metrics",
            str(metrics),
        ]
    )
    assert metrics.exists()
    assert result["source"] == "kaggle"
    assert result["metrics"]["pr_auc"] > 0.5  # type: ignore[index]
    no_balance = train_mod.main(
        [
            "--source",
            "kaggle",
            "--data",
            str(tmp_path),
            "--rows",
            "0",
            "--no-balance-features",
            "--out",
            str(tmp_path / "n.joblib"),
        ]
    )
    assert "metrics" in no_balance


def test_cli_synthetic(tmp_path: Path) -> None:
    result = train_mod.main(["--rows", "3000", "--out", str(tmp_path / "s.joblib")])
    assert result["source"] == "synthetic"
