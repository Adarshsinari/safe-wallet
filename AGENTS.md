# Repository Guidelines

## Project Structure

This project is a backend-only wallet service built with FastAPI. Organize code by entity: keep account routes, schemas, and database operations in `app/accounts/`, and transfer routes, schemas, and database operations in `app/transfers/`. Shared SQLite configuration and schema setup live in `app/database.py`; shared idempotency helpers live in `app/idempotency.py`. The app entry point is `app/main.py`; tests belong in `tests/`. There is no frontend in the current plan. The ASGI application is `app.main:app`; `GET /health` returns `{"status":"ok"}`.

## Wallet API

Provide endpoints to create an account (`POST /accounts`), deposit paise (`POST /accounts/{account_id}/deposits`), transfer paise (`POST /transfers`), and read a balance (`GET /accounts/{account_id}/balance`). Use integer paise throughout; do not use floating-point rupees. Reject invalid or non-positive amounts and unknown accounts. Transfers must be all-or-nothing and must never make a balance negative; reject transfers that exceed available funds. Consider rejecting transfers to the same account.

Require an `Idempotency-Key` header on account creation, deposits, and transfers. Repeating the same operation with the same key and request must return its original response without repeating the state change. Reusing a key for a different request in the same operation returns `409`.

## Storage and Configuration

Use SQLite so accounts, transfers, and idempotency records persist across restarts. The default database is `wallet.db` in the repository root; set `WALLET_DB_PATH` to choose another location. Do not commit database files, credentials, or local environment files.

## Development and Testing

Install dependencies with `python -m pip install -r requirements.txt` and run locally with `uvicorn app.main:app --reload`. Add tests for account creation, deposits, balance reads, successful transfers, and failure cases, especially that an insufficient-funds transfer leaves both balances unchanged.

## Style and Changes

Follow Python conventions (PEP 8), use descriptive `snake_case` names for functions and variables, and apply the formatter and linter selected by the project. Keep commits focused with concise, imperative subjects. Pull requests should describe the behavior change and list checks performed.
