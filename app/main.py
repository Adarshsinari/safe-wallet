from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import database
from app.accounts.routes import router as accounts_router
from app.transfers.routes import router as transfers_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    database.initialize_database()
    yield


app = FastAPI(title="Safe Wallet API", lifespan=lifespan)
app.include_router(accounts_router)
app.include_router(transfers_router)


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    """Report that the API process is running."""
    return {"status": "ok"}
