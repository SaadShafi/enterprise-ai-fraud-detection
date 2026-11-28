"""ModelStrategy adapter that serves the trained fraud model."""

from __future__ import annotations

from fraud.domain.models import AnalysisRequest, Prediction
from fraud.ml.features import to_matrix
from fraud.ml.model import FraudModel


class FraudModelStrategy:
    def __init__(self, model: FraudModel) -> None:
        self._model = model

    @property
    def version(self) -> str:
        return self._model.version

    @property
    def model(self) -> FraudModel:
        return self._model

    def predict(self, request: AnalysisRequest) -> Prediction:
        row = to_matrix([request.features])
        score = float(self._model.predict_proba(row)[0])
        return Prediction(
            score=min(max(score, 0.0), 1.0),
            reasons=tuple(self._model.explain(row[0])),
            model_version=self.version,
        )
