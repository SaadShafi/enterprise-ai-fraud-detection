"""Fraud-specific endpoints."""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field

from fraud.adapters.strategies.factory import build_strategy
from fraud.ml.data import Transaction
from fraud.ml.features import featurize, to_matrix


class TransactionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tx_type: Literal["PAYMENT", "TRANSFER", "CASH_OUT", "CASH_IN", "DEBIT"]
    amount: float = Field(ge=0, le=1e9)
    old_balance_orig: float = Field(ge=0, le=1e10)
    new_balance_orig: float = Field(ge=0, le=1e10)
    old_balance_dest: float = Field(ge=0, le=1e10)
    new_balance_dest: float = Field(ge=0, le=1e10)
    hour: int = Field(ge=0, le=23)
    tx_count_1h: int = Field(ge=0, le=10_000)
    new_device: bool


class ScoreOut(BaseModel):
    score: float
    flagged: bool
    threshold: float
    reasons: list[str]
    model_version: str


def build_router() -> APIRouter:
    router = APIRouter(prefix="/v1")

    @router.post("/transactions/score", response_model=ScoreOut)
    def score(tx: TransactionIn) -> ScoreOut:
        strategy = build_strategy()
        model = strategy.model
        row = to_matrix([featurize(Transaction(**tx.model_dump()))])
        value = float(model.predict_proba(row)[0])
        threshold = model.metrics.threshold if model.metrics else 0.5
        return ScoreOut(
            score=value,
            flagged=value >= threshold,
            threshold=threshold,
            reasons=model.explain(row[0]),
            model_version=model.version,
        )

    @router.get("/model/metrics")
    def metrics() -> dict[str, float]:
        model = build_strategy().model
        return model.metrics.as_dict() if model.metrics else {}

    return router
