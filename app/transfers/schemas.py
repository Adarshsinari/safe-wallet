from pydantic import BaseModel, Field, StrictInt


class TransferRequest(BaseModel):
    from_account: StrictInt = Field(gt=0, le=9_223_372_036_854_775_807)
    to_account: StrictInt = Field(gt=0, le=9_223_372_036_854_775_807)
    amount: StrictInt = Field(gt=0, le=9_223_372_036_854_775_807)


class Transfer(BaseModel):
    id: int = Field(gt=0, le=9_223_372_036_854_775_807)
    from_account: int
    to_account: int
    amount: int
