from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.interfaces.http.routers.dashboard import (
    WalletReconcileItem,
    WalletReconcileRequest,
)


def test_reconcile_accepts_existing_wallet_id():
    item = WalletReconcileItem(wallet_id=7, actual_balance="125000.50")

    assert item.wallet_id == 7
    assert item.wallet_name is None
    assert item.actual_balance == Decimal("125000.50")


def test_reconcile_accepts_and_trims_wallet_name():
    item = WalletReconcileItem(wallet_name="  GoPay   Utama  ", actual_balance=250_000)

    assert item.wallet_name == "GoPay Utama"


@pytest.mark.parametrize(
    "payload",
    [
        {"actual_balance": 1},
        {"wallet_id": 1, "wallet_name": "BCA", "actual_balance": 1},
        {"wallet_name": "   ", "actual_balance": 1},
        {"wallet_name": "BCA", "actual_balance": -1},
    ],
)
def test_reconcile_rejects_invalid_item(payload):
    with pytest.raises(ValidationError):
        WalletReconcileItem(**payload)


def test_reconcile_request_requires_at_least_one_item():
    with pytest.raises(ValidationError):
        WalletReconcileRequest(items=[])
