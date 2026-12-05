from fastapi import HTTPException, status

from app import database
from app.idempotency import get_cached_response, save_response
from app.transfers.schemas import Transfer

MAX_SQLITE_INT = 9_223_372_036_854_775_807


def create_transfer(request: dict[str, int], idempotency_key: str) -> Transfer:
    payload = {
        "from_account": request["from_account"],
        "to_account": request["to_account"],
        "amount": request["amount"],
    }
    with database.transaction() as connection:
        cached = get_cached_response(connection, "create_transfer", idempotency_key, payload)
        if cached is not None:
            return Transfer(**cached)

        sender = connection.execute(
            "SELECT id, balance FROM accounts WHERE id = ?", (payload["from_account"],)
        ).fetchone()
        recipient = connection.execute(
            "SELECT id, balance FROM accounts WHERE id = ?", (payload["to_account"],)
        ).fetchone()
        if sender is None or recipient is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
        if sender["id"] == recipient["id"]:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot transfer to the same account")
        if sender["balance"] < payload["amount"]:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Insufficient funds")
        if recipient["balance"] + payload["amount"] > MAX_SQLITE_INT:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Balance exceeds the supported maximum")

        connection.execute(
            "UPDATE accounts SET balance = balance - ? WHERE id = ? AND balance >= ?",
            (payload["amount"], sender["id"], payload["amount"]),
        )
        connection.execute(
            "UPDATE accounts SET balance = balance + ? WHERE id = ?",
            (payload["amount"], recipient["id"]),
        )
        cursor = connection.execute(
            "INSERT INTO transfers (from_account, to_account, amount) VALUES (?, ?, ?)",
            (sender["id"], recipient["id"], payload["amount"]),
        )
        transfer = Transfer(
            id=cursor.lastrowid,
            from_account=sender["id"],
            to_account=recipient["id"],
            amount=payload["amount"],
        )
        save_response(connection, "create_transfer", idempotency_key, payload, transfer.model_dump())
        return transfer
