from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
LANDING_DIR = PROJECT_ROOT / "sample_data" / "generated" / "landing"


def require_columns(df: pd.DataFrame, table_name: str, columns: set[str]) -> None:
    missing = columns - set(df.columns)
    if missing:
        raise AssertionError(f"{table_name} missing columns: {sorted(missing)}")


def reconcile_frames(
    orders: pd.DataFrame, items: pd.DataFrame, returns: pd.DataFrame
) -> dict[str, float | int]:
    """Validate source relationships and calculate post-return margin metrics."""
    require_columns(
        orders, "sales_orders", {"order_id", "order_status", "customer_id", "order_date"}
    )
    require_columns(
        items, "sales_order_items", {"order_item_id", "order_id", "quantity", "net_sales", "cogs"}
    )
    require_columns(
        returns, "returns", {"return_id", "order_item_id", "refund_amount", "approval_status"}
    )
    if items["order_item_id"].duplicated().any():
        raise AssertionError("order_item_id is not unique")
    orphan_items = items.loc[~items["order_id"].isin(set(orders["order_id"]))]
    if not orphan_items.empty:
        raise AssertionError(f"found {len(orphan_items)} order items without orders")
    completed_order_ids = set(orders.loc[orders["order_status"] == "Completed", "order_id"])
    active_items = items.loc[items["order_id"].isin(completed_order_ids)]
    approved_returns = returns.loc[returns["approval_status"] == "Approved"]
    return_by_item = approved_returns.groupby("order_item_id", as_index=False)[
        "refund_amount"
    ].sum()
    reconciled = active_items.merge(
        return_by_item, on="order_item_id", how="left", validate="one_to_one"
    )
    reconciled["refund_amount"] = reconciled["refund_amount"].fillna(0)
    reconciled["expected_net_revenue"] = reconciled["net_sales"] - reconciled["refund_amount"]
    over_refunded = reconciled.loc[reconciled["expected_net_revenue"] < -0.01]
    if not over_refunded.empty:
        raise AssertionError(
            f"returns exceed item net sales: {over_refunded['order_item_id'].head(5).tolist()}"
        )
    revenue = float(reconciled["expected_net_revenue"].sum())
    if revenue <= 0:
        raise AssertionError("completed-order net revenue must be positive")
    margin = (revenue - float(reconciled["cogs"].sum())) / revenue
    if margin < 0.05:
        raise AssertionError(f"gross margin pct looks too low: {margin:.2%}")
    return {
        "completed_orders": len(completed_order_ids),
        "active_items": len(active_items),
        "approved_refunds": float(approved_returns["refund_amount"].sum()),
        "gross_margin_pct": margin,
    }


def run_reconciliation() -> None:
    orders = pd.read_csv(LANDING_DIR / "sales_orders.csv", parse_dates=["order_date"])
    items = pd.read_csv(LANDING_DIR / "sales_order_items.csv")
    returns = pd.read_csv(LANDING_DIR / "returns.csv", parse_dates=["return_date"])

    metrics = reconcile_frames(orders, items, returns)

    print("data-quality checks passed")
    print(f"completed orders: {metrics['completed_orders']:,}")
    print(f"active item rows: {metrics['active_items']:,}")
    print(f"approved refund amount: ${metrics['approved_refunds']:,.2f}")
    print(f"gross margin pct after returns: {metrics['gross_margin_pct']:.2%}")


if __name__ == "__main__":
    run_reconciliation()
