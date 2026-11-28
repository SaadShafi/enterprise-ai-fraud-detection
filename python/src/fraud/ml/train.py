"""Train the fraud model: ``python -m fraud.ml.train --out models/fraud.joblib``."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from fraud.ml.data import generate
from fraud.ml.features import featurize, to_matrix
from fraud.ml.model import FraudModel


def train(n: int = 20_000, seed: int = 7) -> FraudModel:
    rows, labels = generate(n=n, seed=seed)
    return FraudModel.train(to_matrix([featurize(r) for r in rows]), labels, seed=seed)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("models/fraud.joblib"))
    parser.add_argument("--rows", type=int, default=50_000)
    args = parser.parse_args()
    model = train(n=args.rows)
    digest = model.save(args.out)
    print(
        json.dumps({"metrics": model.metrics.as_dict() if model.metrics else {}, "sha256": digest})
    )


if __name__ == "__main__":
    main()
