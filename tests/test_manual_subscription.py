from types import SimpleNamespace

import pytest

from app.application.services.subscription_service import SubscriptionService


class FakeSubscriptionRepo:
    def __init__(self, wallet_owned=True, category_owned=True):
        self.wallet_owned = wallet_owned
        self.category_owned = category_owned
        self.added = None

    async def owns_active_wallet(self, user_id, wallet_id):
        return self.wallet_owned

    async def owns_active_expense_category(self, user_id, category_id):
        return self.category_owned

    async def add(self, model):
        self.added = model
        return model


def make_service(repo):
    return SubscriptionService(
        repo=repo,
        membership_repo=SimpleNamespace(),
        gmail_client=SimpleNamespace(),
    )


@pytest.mark.asyncio
async def test_create_manual_subscription_saves_web_input_as_manual():
    repo = FakeSubscriptionRepo()
    service = make_service(repo)

    result = await service.create_manual_subscription(
        user_id=42,
        merchant_name="  Spotify  ",
        amount=54900,
        billing_period="monthly",
        wallet_id=4,
        category_id=7,
    )

    assert result is repo.added
    assert result.owner_telegram_user_id == 42
    assert result.merchant_name == "Spotify"
    assert result.wallet_id == 4
    assert result.category_id == 7
    assert result.source == "manual"
    assert result.status == "active"


@pytest.mark.asyncio
async def test_create_manual_subscription_rejects_wallet_from_another_user():
    service = make_service(FakeSubscriptionRepo(wallet_owned=False))

    with pytest.raises(ValueError, match="Wallet tidak ditemukan"):
        await service.create_manual_subscription(
            user_id=42,
            merchant_name="Spotify",
            amount=54900,
            wallet_id=4,
        )


@pytest.mark.asyncio
async def test_create_manual_subscription_rejects_category_from_another_user():
    service = make_service(FakeSubscriptionRepo(category_owned=False))

    with pytest.raises(ValueError, match="Kategori pengeluaran"):
        await service.create_manual_subscription(
            user_id=42,
            merchant_name="Spotify",
            amount=54900,
            category_id=7,
        )


@pytest.mark.asyncio
async def test_create_manual_subscription_rejects_blank_merchant_name():
    service = make_service(FakeSubscriptionRepo())

    with pytest.raises(ValueError, match="Nama layanan wajib diisi"):
        await service.create_manual_subscription(
            user_id=42,
            merchant_name="   ",
            amount=54900,
        )
