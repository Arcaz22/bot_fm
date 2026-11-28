from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.interfaces.http.routers.dashboard import (
    create_finance_transaction,
    create_finance_wallet,
)
from app.presentation.schemas.finance_input import (
    FinanceTransactionCreateRequest,
    FinanceWalletCreateRequest,
)


class QueryResult:
    def __init__(self, value=None):
        self.value = value

    def scalar_one_or_none(self):
        return self.value


class FakeSession:
    def __init__(self, results):
        self.results = iter(results)
        self.added = []

    async def execute(self, _statement):
        return next(self.results)

    def add(self, instance):
        self.added.append(instance)

    async def commit(self):
        pass

    async def rollback(self):
        pass

    async def refresh(self, instance):
        instance.id = 91


@pytest.mark.asyncio
async def test_create_transaction_uses_authenticated_owner_and_selected_fields():
    wallet = SimpleNamespace(id=4)
    session = FakeSession([QueryResult(wallet)])
    user = SimpleNamespace(id=123)
    payload = FinanceTransactionCreateRequest(
        type="expense",
        amount=Decimal("12500"),
        wallet_id=4,
        description="  Makan   siang ",
        trx_date=date(2026, 11, 28),
    )

    result = await create_finance_transaction(payload, user, session)

    transaction = session.added[0]
    assert result.id == 91
    assert transaction.owner_telegram_user_id == 123
    assert transaction.type == "expense"
    assert transaction.amount == Decimal("12500")
    assert transaction.description == "Makan siang"


@pytest.mark.asyncio
async def test_create_transaction_rejects_wallet_not_owned_by_current_user():
    session = FakeSession([QueryResult()])
    payload = FinanceTransactionCreateRequest(type="income", amount=100, wallet_id=4)

    with pytest.raises(HTTPException) as exc_info:
        await create_finance_transaction(payload, SimpleNamespace(id=123), session)

    assert exc_info.value.status_code == 404
    assert session.added == []


@pytest.mark.asyncio
async def test_create_transaction_rejects_category_of_other_type_or_owner():
    session = FakeSession([QueryResult(SimpleNamespace(id=4)), QueryResult()])
    payload = FinanceTransactionCreateRequest(
        type="income", amount=100, wallet_id=4, category_id=8
    )

    with pytest.raises(HTTPException) as exc_info:
        await create_finance_transaction(payload, SimpleNamespace(id=123), session)

    assert exc_info.value.status_code == 400
    assert session.added == []


@pytest.mark.asyncio
async def test_create_wallet_rejects_duplicate_name():
    session = FakeSession([QueryResult(7)])
    payload = FinanceWalletCreateRequest(name="Cash")

    with pytest.raises(HTTPException) as exc_info:
        await create_finance_wallet(payload, SimpleNamespace(id=123), session)

    assert exc_info.value.status_code == 409
    assert session.added == []


@pytest.mark.asyncio
async def test_create_wallet_sets_owner_and_initial_balance():
    session = FakeSession([QueryResult()])
    payload = FinanceWalletCreateRequest(name="  Dompet   Cash ", initial_balance=25000)

    result = await create_finance_wallet(payload, SimpleNamespace(id=123), session)

    wallet = session.added[0]
    assert result.id == 91
    assert wallet.owner_telegram_user_id == 123
    assert wallet.name == "Dompet Cash"
    assert wallet.initial_balance == Decimal("25000")
