from datetime import date
from decimal import Decimal
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator


class FinanceWalletOption(BaseModel):
    id: int
    name: str
    balance: Decimal


class FinanceCategoryOption(BaseModel):
    id: int
    name: str
    type: Literal["income", "expense"]


class FinanceInputOptionsResponse(BaseModel):
    wallets: list[FinanceWalletOption]
    categories: list[FinanceCategoryOption]


class FinanceTransactionCreateRequest(BaseModel):
    type: Literal["income", "expense"]
    amount: Decimal = Field(gt=0, max_digits=18, decimal_places=2)
    wallet_id: int = Field(ge=1)
    category_id: Optional[int] = Field(default=None, ge=1)
    description: Optional[str] = Field(default=None, max_length=255)
    trx_date: date = Field(default_factory=date.today)

    @field_validator("description")
    @classmethod
    def clean_description(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        return " ".join(value.split()) or None


class FinanceTransactionResponse(BaseModel):
    id: int
    type: str
    amount: Decimal
    wallet_id: int
    category_id: Optional[int]
    description: Optional[str]
    trx_date: date


class FinanceWalletCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    initial_balance: Decimal = Field(default=Decimal("0"), ge=0, max_digits=18, decimal_places=2)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        return " ".join(value.split())


class FinanceWalletResponse(BaseModel):
    id: int
    name: str
    initial_balance: Decimal
