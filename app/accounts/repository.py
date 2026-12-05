import sqlite3

from fastapi import HTTPException, status

from app import database
from app.accounts.schemas import Account
from app.idempotency import get_cached_response, save_response

MAX_SQLITE_INT = 9_223_372_036_854_775_807


def create_account(idempotency_key: str) -> Account:
    with database.transaction() as connection:
        cached = get_cached_response(connection, "create_account", idempotency_key, {})
        if cached is not None:
            return Account(**cached)

        cursor = connection.execute("INSERT INTO accounts (balance) VALUES (0)")
        account = Account(id=cursor.lastrowid, balance=0)
        save_response(connection, "create_account", idempotency_key, {}, account.model_dump())
        return account


def deposit(account_id: int, amount: int, idempotency_key: str) -> Account:
    payload = {"account_id": account_id, "amount": amount}
    with database.transaction() as connection:
        cached = get_cached_response(connection, "deposit", idempotency_key, payload)
        if cached is not None:
            return Account(**cached)

        row = connection.execute("SELECT id, balance FROM accounts WHERE id = ?", (account_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
        if row["balance"] + amount > MAX_SQLITE_INT:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Balance exceeds the supported maximum")

        balance = row["balance"] + amount
        connection.execute("UPDATE accounts SET balance = ? WHERE id = ?", (balance, account_id))
        account = Account(id=account_id, balance=balance)
        save_response(connection, "deposit", idempotency_key, payload, account.model_dump())
        return account


def read_balance(account_id: int) -> dict[str, int]:
    connection = database.connect()
    try:
        row = connection.execute("SELECT id, balance FROM accounts WHERE id = ?", (account_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
        return {"account_id": row["id"], "balance": row["balance"]}
    finally:
        connection.close()
