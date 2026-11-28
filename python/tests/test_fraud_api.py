from fastapi.testclient import TestClient
from pydantic import SecretStr

from fraud.adapters.api.app import create_app
from fraud.config import Settings

TOKEN = "s" * 40
HEADERS = {"X-Service-Token": TOKEN}


def client() -> TestClient:
    return TestClient(create_app(Settings(environment="test", service_token=SecretStr(TOKEN))))


def test_draining_night_transfer_is_flagged() -> None:
    body = {
        "tx_type": "TRANSFER",
        "amount": 25_000,
        "old_balance_orig": 25_000,
        "new_balance_orig": 0,
        "old_balance_dest": 1_000,
        "new_balance_dest": 1_000,
        "hour": 3,
        "tx_count_1h": 7,
        "new_device": True,
    }
    response = client().post("/v1/transactions/score", json=body, headers=HEADERS)
    assert response.status_code == 200
    payload = response.json()
    assert payload["flagged"] is True
    assert payload["reasons"]


def test_routine_payment_is_not_flagged() -> None:
    body = {
        "tx_type": "PAYMENT",
        "amount": 40,
        "old_balance_orig": 9_000,
        "new_balance_orig": 8_960,
        "old_balance_dest": 500,
        "new_balance_dest": 540,
        "hour": 14,
        "tx_count_1h": 1,
        "new_device": False,
    }
    response = client().post("/v1/transactions/score", json=body, headers=HEADERS)
    assert response.json()["flagged"] is False


def test_metrics_endpoint_requires_token() -> None:
    c = client()
    assert c.get("/v1/model/metrics").status_code == 401
    assert c.get("/v1/model/metrics", headers=HEADERS).json()["pr_auc"] > 0.8


def test_schema_rejects_negative_amount() -> None:
    body = {
        "tx_type": "PAYMENT",
        "amount": -1,
        "old_balance_orig": 0,
        "new_balance_orig": 0,
        "old_balance_dest": 0,
        "new_balance_dest": 0,
        "hour": 1,
        "tx_count_1h": 0,
        "new_device": False,
    }
    assert client().post("/v1/transactions/score", json=body, headers=HEADERS).status_code == 422
