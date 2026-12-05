# Safe Wallet API

Safe Wallet is a backend-only wallet service built with FastAPI and SQLite. It stores all balances and transaction amounts as integer paise.

## Requirements

- Python 3.10 or newer
- PowerShell on Windows, or a POSIX shell on macOS/Linux

## Start the project

Run the launcher from the project folder. It creates a local `.venv` if needed, installs the dependencies from `requirements.txt`, and starts the API server.

### Windows

Open PowerShell in this folder and run:

```powershell
.\run.ps1
```

### macOS or Linux

Open a terminal in this folder and run:

```sh
./run.sh
```

The first run may take a little longer while dependencies install. When the server starts, open <http://127.0.0.1:8000/docs> for the interactive API page. Check <http://127.0.0.1:8000/health> to confirm the service is running; it should return `{"status":"ok"}`.

Stop the server with `Ctrl+C` in the terminal.

## Database

The app creates `wallet.db` in the project folder automatically. To store it elsewhere, set `WALLET_DB_PATH` before starting the app.

PowerShell:

```powershell
$env:WALLET_DB_PATH = "C:\data\wallet.db"
.\run.ps1
```

macOS or Linux:

```sh
WALLET_DB_PATH="$HOME/wallet.db" ./run.sh
```

## API endpoints

- `GET /health` — check service status
- `POST /accounts` — create an account; requires an `Idempotency-Key` header
- `POST /accounts/{account_id}/deposits` — deposit paise; requires an `Idempotency-Key` header
- `GET /accounts/{account_id}/balance` — read an account balance
- `POST /transfers` — transfer paise between accounts; requires an `Idempotency-Key` header

## Tests

To install development dependencies and run the test suite:

```sh
python -m pip install -r requirements-dev.txt
python -m pytest
```
