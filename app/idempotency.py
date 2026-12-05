import json
import sqlite3

from fastapi import HTTPException, status


def get_cached_response(
    connection: sqlite3.Connection,
    scope: str,
    key: str,
    payload: dict[str, int],
) -> dict[str, int] | None:
    normalized_key = key.strip()
    if not normalized_key:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Idempotency-Key cannot be blank")

    fingerprint = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    record = connection.execute(
        "SELECT fingerprint, response_json FROM idempotency_records WHERE scope = ? AND key = ?",
        (scope, normalized_key),
    ).fetchone()
    if record is None:
        return None
    if record["fingerprint"] != fingerprint:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Idempotency-Key was already used with a different request",
        )
    return json.loads(record["response_json"])


def save_response(
    connection: sqlite3.Connection,
    scope: str,
    key: str,
    payload: dict[str, int],
    response: dict[str, int],
) -> None:
    fingerprint = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    connection.execute(
        "INSERT INTO idempotency_records (scope, key, fingerprint, response_json) VALUES (?, ?, ?, ?)",
        (scope, key.strip(), fingerprint, json.dumps(response, sort_keys=True)),
    )
