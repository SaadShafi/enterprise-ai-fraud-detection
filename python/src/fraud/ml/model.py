"""Gradient-boosted fraud model with evaluation, explanations and checksummed artifacts."""

from __future__ import annotations

import hashlib
import io
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import joblib
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score, precision_recall_curve, roc_auc_score
from sklearn.model_selection import train_test_split

from fraud.ml.features import FEATURES

MODEL_VERSION = "hgb-1.0.0"


def _logit(p: np.ndarray) -> np.ndarray:
    """Log-odds: explanations stay informative even when the score is saturated."""
    clipped = np.clip(p, 1e-9, 1 - 1e-9)
    return np.asarray(np.log(clipped / (1 - clipped)), dtype=float)


@dataclass
class Metrics:
    pr_auc: float
    roc_auc: float
    recall_at_90_precision: float
    threshold: float
    fraud_rate: float
    n_validation: int

    def as_dict(self) -> dict[str, float]:
        return {k: round(float(v), 4) for k, v in self.__dict__.items()}


@dataclass
class FraudModel:
    """Champion model. ``reference`` holds feature medians used for explanations."""

    classifier: Any = None
    reference: np.ndarray = field(default_factory=lambda: np.zeros(len(FEATURES)))
    metrics: Metrics | None = None
    version: str = MODEL_VERSION

    @classmethod
    def train(cls, x: np.ndarray, y: np.ndarray, seed: int = 7) -> FraudModel:
        x_train, x_val, y_train, y_val = train_test_split(
            x, y, test_size=0.25, stratify=y, random_state=seed
        )
        clf = HistGradientBoostingClassifier(
            max_iter=200, learning_rate=0.08, class_weight="balanced", random_state=seed
        )
        clf.fit(x_train, y_train)
        model = cls(classifier=clf, reference=np.median(x_train, axis=0))
        model.metrics = model.evaluate(x_val, y_val)
        return model

    def predict_proba(self, x: np.ndarray) -> np.ndarray:
        if self.classifier is None:
            raise RuntimeError("model is not trained")
        return np.asarray(self.classifier.predict_proba(x)[:, 1], dtype=float)

    def evaluate(self, x: np.ndarray, y: np.ndarray) -> Metrics:
        scores = self.predict_proba(x)
        precision, recall, thresholds = precision_recall_curve(y, scores)
        ok = precision[:-1] >= 0.9
        recall_90 = float(recall[:-1][ok].max()) if ok.any() else 0.0
        threshold = float(thresholds[ok][np.argmax(recall[:-1][ok])]) if ok.any() else 0.5
        return Metrics(
            pr_auc=float(average_precision_score(y, scores)),
            roc_auc=float(roc_auc_score(y, scores)),
            recall_at_90_precision=recall_90,
            threshold=threshold,
            fraud_rate=float(np.mean(y)),
            n_validation=len(y),
        )

    def explain(self, row: np.ndarray, top_k: int = 3) -> list[str]:
        """Occlusion: replace each feature with its median and measure the score change."""
        base = _logit(self.predict_proba(row.reshape(1, -1)))[0]
        variants = np.repeat(row.reshape(1, -1), len(FEATURES), axis=0)
        variants[np.arange(len(FEATURES)), np.arange(len(FEATURES))] = self.reference
        deltas = base - _logit(self.predict_proba(variants))
        order = np.argsort(-deltas)
        return [FEATURES[i] for i in order[:top_k] if deltas[i] > 0.05]

    # ---- persistence with integrity check -------------------------------------------
    def save(self, path: Path) -> str:
        buffer = io.BytesIO()
        joblib.dump(
            {
                "classifier": self.classifier,
                "reference": self.reference,
                "metrics": self.metrics,
                "version": self.version,
            },
            buffer,
        )
        payload = buffer.getvalue()
        digest = hashlib.sha256(payload).hexdigest()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
        path.with_suffix(path.suffix + ".sha256").write_text(digest)
        return digest

    @classmethod
    def load(cls, path: Path) -> FraudModel:
        payload = path.read_bytes()
        expected = path.with_suffix(path.suffix + ".sha256").read_text().strip()
        if hashlib.sha256(payload).hexdigest() != expected:
            raise ValueError("model artifact checksum mismatch: refusing to load")
        data = joblib.load(io.BytesIO(payload))
        return cls(**data)
