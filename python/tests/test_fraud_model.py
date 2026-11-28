from pathlib import Path

import numpy as np
import pytest

from fraud.ml.data import generate
from fraud.ml.features import FEATURES, featurize, to_matrix
from fraud.ml.model import FraudModel
from fraud.ml.train import train


@pytest.fixture(scope="module")
def model() -> FraudModel:
    return train(n=8_000)


def test_generator_is_reproducible_and_imbalanced() -> None:
    rows_a, y_a = generate(n=2_000, seed=1)
    rows_b, y_b = generate(n=2_000, seed=1)
    assert rows_a == rows_b
    assert np.array_equal(y_a, y_b)
    assert 0.005 < y_a.mean() < 0.04


def test_generator_rejects_bad_rate() -> None:
    with pytest.raises(ValueError):
        generate(n=10, fraud_rate=0.9)


def test_features_are_complete_and_ordered() -> None:
    rows, _ = generate(n=5)
    matrix = to_matrix([featurize(r) for r in rows])
    assert matrix.shape == (5, len(FEATURES))


def test_model_beats_quality_gate(model: FraudModel) -> None:
    assert model.metrics is not None
    assert model.metrics.pr_auc > 0.8
    assert model.metrics.roc_auc > 0.95


def test_explanations_name_real_features(model: FraudModel) -> None:
    rows, labels = generate(n=3_000, seed=11)
    fraud = next(r for r, y in zip(rows, labels, strict=True) if y == 1)
    reasons = model.explain(to_matrix([featurize(fraud)])[0])
    assert reasons
    assert set(reasons) <= set(FEATURES)


def test_artifact_round_trip_and_tamper_detection(model: FraudModel, tmp_path: Path) -> None:
    path = tmp_path / "fraud.joblib"
    model.save(path)
    loaded = FraudModel.load(path)
    x = to_matrix([featurize(r) for r in generate(n=20, seed=3)[0]])
    assert np.allclose(loaded.predict_proba(x), model.predict_proba(x))
    path.write_bytes(path.read_bytes() + b"tampered")
    with pytest.raises(ValueError, match="checksum"):
        FraudModel.load(path)


def test_untrained_model_refuses_to_predict() -> None:
    with pytest.raises(RuntimeError):
        FraudModel().predict_proba(np.zeros((1, len(FEATURES))))
