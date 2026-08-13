import pandas as pd

from data_quality.revenue_quality_checks import reconcile_frames


def test_return_reconciliation_does_not_over_refund():
    orders = pd.DataFrame(
        {
            "order_id": ["O1", "O2"],
            "order_status": ["Completed", "Completed"],
            "customer_id": ["C1", "C2"],
            "order_date": ["2026-01-01", "2026-01-02"],
        }
    )
    order_items = pd.DataFrame(
        {
            "order_item_id": ["OI1", "OI2"],
            "order_id": ["O1", "O2"],
            "quantity": [1, 1],
            "net_sales": [100.0, 60.0],
            "cogs": [50.0, 30.0],
        }
    )
    returns = pd.DataFrame(
        {
            "return_id": ["R1"],
            "order_item_id": ["OI1"],
            "refund_amount": [25.0],
            "approval_status": ["Approved"],
        }
    )

    metrics = reconcile_frames(orders, order_items, returns)
    assert metrics["approved_refunds"] == 25.0
    assert metrics["gross_margin_pct"] > 0.05
