from typing import Annotated

from fastapi import APIRouter, Header, status

from app.transfers import repository
from app.transfers.schemas import Transfer, TransferRequest

router = APIRouter(tags=["transfers"])


@router.post("/transfers", response_model=Transfer, status_code=status.HTTP_201_CREATED)
def create_transfer(
    request: TransferRequest,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=255)],
) -> Transfer:
    return repository.create_transfer(
        {
            "from_account": request.from_account,
            "to_account": request.to_account,
            "amount": request.amount,
        },
        idempotency_key,
    )
