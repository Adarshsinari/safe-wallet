from pydantic import BaseModel, Field, StrictInt


class Account(BaseModel):
    id: int = Field(gt=0, le=9_223_372_036_854_775_807)
    balance: int = Field(ge=0, le=9_223_372_036_854_775_807)


class DepositRequest(BaseModel):
    amount: StrictInt = Field(gt=0, le=9_223_372_036_854_775_807)
