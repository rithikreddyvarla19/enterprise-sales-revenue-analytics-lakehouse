import pandas as pd


def test_vlookup_style_return_reconciliation_does_not_over_refund():
    order_items = pd.DataFrame(
        {
            "order_item_id": ["OI1", "OI2"],
            "net_sales": [100.0, 60.0],
        }
    )
    returns = pd.DataFrame(
        {
            "order_item_id": ["OI1"],
            "refund_amount": [25.0],
        }
    )

    actual = order_items.merge(returns, on="order_item_id", how="left")
    actual["refund_amount"] = actual["refund_amount"].fillna(0)
    actual["expected_net_revenue"] = actual["net_sales"] - actual["refund_amount"]

    assert actual["expected_net_revenue"].min() >= 0
    assert actual["expected_net_revenue"].sum() == 135.0
