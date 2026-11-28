"""Load the trained model artifact if configured, otherwise train a small one at startup."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from fraud.adapters.strategies.fraud_model import FraudModelStrategy
from fraud.ml.model import FraudModel
from fraud.ml.train import train


@lru_cache(maxsize=1)
def build_strategy() -> FraudModelStrategy:
    artifact = os.environ.get("ML_MODEL_PATH")
    if artifact:
        return FraudModelStrategy(FraudModel.load(Path(artifact)))
    return FraudModelStrategy(train(n=8_000))
