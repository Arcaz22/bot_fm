"""add transaction adjustment type

Revision ID: a7c91e4d2b30
Revises: 4f39a8d2c7b1
Create Date: 2026-10-21 00:00:00.000000
"""
from typing import Sequence, Union

from alembic import op


revision: str = "a7c91e4d2b30"
down_revision: Union[str, Sequence[str], None] = "4f39a8d2c7b1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint("ck_trx_type", "trs_transaction", type_="check")
    op.create_check_constraint(
        "ck_trx_type",
        "trs_transaction",
        "type IN ('income','expense','transfer','adjustment')",
    )


def downgrade() -> None:
    # Pertahankan saldo terakhir dengan memindahkan total adjustment ke saldo
    # awal sebelum tipe adjustment dihapus karena constraint versi lama.
    op.execute(
        """
        UPDATE mst_wallet AS wallet
        SET initial_balance = wallet.initial_balance + adjustments.total
        FROM (
            SELECT wallet_id, SUM(amount) AS total
            FROM trs_transaction
            WHERE type = 'adjustment'
            GROUP BY wallet_id
        ) AS adjustments
        WHERE wallet.id = adjustments.wallet_id
        """
    )
    op.execute("DELETE FROM trs_transaction WHERE type = 'adjustment'")
    op.drop_constraint("ck_trx_type", "trs_transaction", type_="check")
    op.create_check_constraint(
        "ck_trx_type",
        "trs_transaction",
        "type IN ('income','expense','transfer')",
    )
