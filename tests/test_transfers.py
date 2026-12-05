from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_database(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "wallet.sqlite3")
    database.initialize_database()
    yield


def create_account() -> int:
    response = client.post("/accounts", headers={"Idempotency-Key": str(uuid4())})
    assert response.status_code == 201
    return response.json()["id"]


def get_balance(account_id: int) -> int:
    response = client.get(f"/accounts/{account_id}/balance")
    assert response.status_code == 200
    return response.json()["balance"]


def test_transfer_succeeds_and_updates_both_balances():
    sender_id = create_account()
    recipient_id = create_account()
    deposit_response = client.post(
        f"/accounts/{sender_id}/deposits",
        json={"amount": 1000},
        headers={"Idempotency-Key": "fund-sender"},
    )
    assert deposit_response.status_code == 200

    request_body = {"from_account": sender_id, "to_account": recipient_id, "amount": 400}
    headers = {"Idempotency-Key": "transfer-works"}
    response = client.post(
        "/transfers",
        json=request_body,
        headers=headers,
    )
    retry_response = client.post("/transfers", json=request_body, headers=headers)
    conflicting_retry = client.post(
        "/transfers",
        json={**request_body, "amount": 500},
        headers=headers,
    )

    assert response.status_code == 201
    assert retry_response.status_code == 201
    assert retry_response.json() == response.json()
    assert conflicting_retry.status_code == 409
    assert response.json() == {
        "id": 1,
        "from_account": sender_id,
        "to_account": recipient_id,
        "amount": 400,
    }
    assert get_balance(sender_id) == 600
    assert get_balance(recipient_id) == 400


def test_transfer_is_refused_when_it_would_overdraw_sender():
    sender_id = create_account()
    recipient_id = create_account()
    client.post(
        f"/accounts/{sender_id}/deposits",
        json={"amount": 300},
        headers={"Idempotency-Key": "fund-sender"},
    )

    response = client.post(
        "/transfers",
        json={"from_account": sender_id, "to_account": recipient_id, "amount": 301},
        headers={"Idempotency-Key": "transfer-refused"},
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Insufficient funds"
    assert get_balance(sender_id) == 300
    assert get_balance(recipient_id) == 0
    import sqlite3

    connection = sqlite3.connect(database.DB_PATH)
    try:
        assert connection.execute("SELECT COUNT(*) FROM transfers").fetchone()[0] == 0
    finally:
        connection.close()
