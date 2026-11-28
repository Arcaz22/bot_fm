from datetime import date
from types import SimpleNamespace

import pytest

from app.core.settings import settings
from app.domain.membership.rules import resolve_usage_period
from app.interfaces.http.routers.membership import get_membership_subscription


class FakeMembershipRepo:
    def __init__(self, usage=None):
        self.usage = usage or {}
        self.incremented = []

    async def get_usage(self, user_id, feature_key, period_start, period_end):
        assert (period_start, period_end) == resolve_usage_period("lifetime", date.today())
        return self.usage.get(feature_key, 0)

    async def increment_usage(self, user_id, feature_key, period_start, period_end):
        self.incremented.append((user_id, feature_key, period_start, period_end))
        self.usage[feature_key] = self.usage.get(feature_key, 0) + 1

    async def get_active_subscription(self, _user_id):
        raise AssertionError("Demo membership must not require a subscription row")


@pytest.mark.asyncio
async def test_demo_membership_returns_usage_without_database_plan(monkeypatch):
    monkeypatch.setattr(settings, "PUBLIC_DEMO_MODE", True)
    repo = FakeMembershipRepo({"receipt_scan": 3, "ai_parse_transaction": 5})

    result = await get_membership_subscription(SimpleNamespace(id=72), repo)

    usage = {feature.feature_key: feature.used for feature in result.features}
    assert result.plan_code == "free"
    assert result.price is None
    assert usage["receipt_scan"] == 3
    assert usage["ai_parse_transaction"] == 5
    assert all(feature.limit_value is None for feature in result.features)
