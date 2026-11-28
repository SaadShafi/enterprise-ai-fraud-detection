"""Train the fraud model.

python -m fraud.ml.train                                  # synthetic data
python -m fraud.ml.train --source kaggle --download --data data/raw
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from fraud.ml.data import Transaction, generate
from fraud.ml.features import FEATURES, featurize, to_matrix
from fraud.ml.model import FraudModel

BALANCE_FEATURES = {"balance_error_orig", "dest_balance_error", "drains_account"}


def _matrix(rows: list[Transaction], balance_features: bool) -> object:
    feats = [featurize(r) for r in rows]
    if not balance_features:
        feats = [{k: (0.0 if k in BALANCE_FEATURES else v) for k, v in f.items()} for f in feats]
    return to_matrix(feats)


def train(n: int = 20_000, seed: int = 7) -> FraudModel:
    rows, labels = generate(n=n, seed=seed)
    return FraudModel.train(to_matrix([featurize(r) for r in rows]), labels, seed=seed)


def train_on_paysim(
    csv: Path, rows: int, balance_features: bool = True, seed: int = 7
) -> FraudModel:
    from fraud.ml.paysim import load_paysim

    data, labels = load_paysim(csv, max_rows=rows, seed=seed)
    return FraudModel.train(_matrix(data, balance_features), labels, seed=seed)  # type: ignore[arg-type]


def main(argv: list[str] | None = None) -> dict[str, object]:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=["synthetic", "kaggle"], default="synthetic")
    parser.add_argument("--data", type=Path, default=Path("data/raw"))
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--rows", type=int, default=50_000)
    parser.add_argument("--no-balance-features", action="store_true")
    parser.add_argument("--out", type=Path, default=Path("models/fraud.joblib"))
    parser.add_argument("--metrics", type=Path, default=None)
    args = parser.parse_args(argv)
    if args.source == "kaggle":
        from fraud.ml.paysim import find_csv

        if args.download:  # pragma: no cover - network
            from fraud.data_sources.kaggle import download

            download("ealaxi/paysim1", args.data)
        model = train_on_paysim(find_csv(args.data), args.rows, not args.no_balance_features)
    else:
        model = train(n=args.rows)
    digest = model.save(args.out)
    result: dict[str, object] = {
        "source": args.source,
        "features": list(FEATURES),
        "metrics": model.metrics.as_dict() if model.metrics else {},
        "sha256": digest,
    }
    text = json.dumps(result, indent=2)
    if args.metrics:
        args.metrics.write_text(text)
    print(text)
    return result


if __name__ == "__main__":
    main()
