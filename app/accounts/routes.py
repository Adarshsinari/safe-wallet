from typing import Annotated

from fastapi import APIRouter, Header, Path, status

from app.accounts import repository
from app.accounts.schemas import Account, DepositRequest

router = APIRouter(tags=["accounts"])


@router.post("/accounts", response_model=Account, status_code=status.HTTP_201_CREATED)
def create_account(
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=255)],
) -> Account:
    return repository.create_account(idempotency_key)


@router.post("/accounts/{account_id}/deposits", response_model=Account)
def deposit(
    request: DepositRequest,
    account_id: int = Path(gt=0, le=9_223_372_036_854_775_807),
    *,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=255)],
) -> Account:
    return repository.deposit(account_id, request.amount, idempotency_key)


@router.get("/accounts/{account_id}/balance")
def read_balance(account_id: int = Path(gt=0, le=9_223_372_036_854_775_807)) -> dict[str, int]:
    return repository.read_balance(account_id)
