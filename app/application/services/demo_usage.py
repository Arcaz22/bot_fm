from datetime import date

from app.domain.membership.rules import resolve_usage_period
from app.domain.membership.ports import MembershipRepoPort


DEMO_TRACKED_FEATURES = (
    "ai_parse_transaction",
    "receipt_scan",
    "subscription_email_scan",
)


async def record_demo_usage(
    membership_repo: MembershipRepoPort,
    user_id: int,
    feature_key: str,
) -> None:
    if feature_key not in DEMO_TRACKED_FEATURES:
        return

    period_start, period_end = resolve_usage_period("lifetime", date.today())
    await membership_repo.increment_usage(user_id, feature_key, period_start, period_end)
