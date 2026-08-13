import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from utils.paths import LANDING_DIR, ensure_data_dirs

REGIONS = ["Northeast", "Southeast", "Midwest", "Southwest", "West"]
CHANNELS = ["Retail", "Ecommerce", "Marketplace", "Wholesale"]
SEGMENTS = ["Consumer", "Small Business", "Enterprise", "Education"]
CATEGORIES = {
    "Electronics": ["Audio", "Computing", "Mobile", "Accessories"],
    "Home": ["Kitchen", "Furniture", "Decor", "Storage"],
    "Outdoor": ["Fitness", "Garden", "Travel", "Camping"],
    "Office": ["Supplies", "Printing", "Desks", "Chairs"],
}


def weighted_choice(
    rng: np.random.Generator, values: list[str], weights: list[float], size: int
) -> np.ndarray:
    return rng.choice(values, size=size, p=np.array(weights) / np.sum(weights))


def build_customers(rng: np.random.Generator, customer_count: int) -> pd.DataFrame:
    signup_dates = pd.date_range("2021-01-01", "2025-12-31", freq="D")
    return pd.DataFrame(
        {
            "customer_id": [f"C{idx:07d}" for idx in range(1, customer_count + 1)],
            "customer_name": [f"Customer {idx:07d}" for idx in range(1, customer_count + 1)],
            "segment": weighted_choice(rng, SEGMENTS, [0.58, 0.22, 0.12, 0.08], customer_count),
            "home_region": weighted_choice(
                rng, REGIONS, [0.24, 0.2, 0.18, 0.16, 0.22], customer_count
            ),
            "signup_date": rng.choice(signup_dates, size=customer_count),
            "is_loyalty_member": rng.choice([True, False], p=[0.44, 0.56], size=customer_count),
            "account_status": rng.choice(
                ["Active", "Dormant", "Closed"], p=[0.86, 0.11, 0.03], size=customer_count
            ),
        }
    )


def build_products(rng: np.random.Generator, product_count: int) -> pd.DataFrame:
    rows = []
    category_names = list(CATEGORIES.keys())
    for idx in range(1, product_count + 1):
        category = rng.choice(category_names)
        subcategory = rng.choice(CATEGORIES[category])
        base_cost = rng.uniform(8, 450)
        margin_multiplier = rng.uniform(1.18, 1.9)
        rows.append(
            {
                "product_id": f"P{idx:05d}",
                "sku": f"{category[:3].upper()}-{subcategory[:3].upper()}-{idx:05d}",
                "category": category,
                "subcategory": subcategory,
                "unit_cost": round(base_cost, 2),
                "list_price": round(base_cost * margin_multiplier, 2),
                "launch_date": rng.choice(pd.date_range("2020-01-01", "2025-09-30", freq="D")),
                "is_active": rng.choice([True, False], p=[0.93, 0.07]),
            }
        )
    return pd.DataFrame(rows)


def build_orders(
    rng: np.random.Generator,
    customers: pd.DataFrame,
    order_count: int,
) -> pd.DataFrame:
    order_dates = pd.date_range("2024-01-01", "2026-06-30", freq="D")
    chosen_customers = rng.choice(customers["customer_id"].to_numpy(), size=order_count)
    customer_region = customers.set_index("customer_id")["home_region"].to_dict()
    return pd.DataFrame(
        {
            "order_id": [f"O{idx:09d}" for idx in range(1, order_count + 1)],
            "customer_id": chosen_customers,
            "order_date": rng.choice(order_dates, size=order_count),
            "channel": weighted_choice(rng, CHANNELS, [0.36, 0.42, 0.14, 0.08], order_count),
            "region": [customer_region[cid] for cid in chosen_customers],
            "store_id": [f"S{rng.integers(1, 180):04d}" for _ in range(order_count)],
            "sales_rep_id": [f"R{rng.integers(1, 450):04d}" for _ in range(order_count)],
            "order_status": rng.choice(
                ["Completed", "Cancelled", "Pending"], p=[0.91, 0.04, 0.05], size=order_count
            ),
            "promo_code": rng.choice(
                ["", "WELCOME10", "BUNDLE5", "REGIONAL15", "LOYALTY20"],
                p=[0.67, 0.1, 0.12, 0.07, 0.04],
                size=order_count,
            ),
        }
    )


def build_order_items(
    rng: np.random.Generator,
    orders: pd.DataFrame,
    products: pd.DataFrame,
) -> pd.DataFrame:
    product_lookup = products.set_index("product_id")[["unit_cost", "list_price"]].to_dict("index")
    product_ids = products["product_id"].to_numpy()
    rows = []
    line_id = 1
    for order in orders.itertuples(index=False):
        item_count = int(rng.choice([1, 1, 2, 2, 3, 4, 5]))
        for _ in range(item_count):
            product_id = str(rng.choice(product_ids))
            product = product_lookup[product_id]
            quantity = int(rng.choice([1, 1, 1, 2, 2, 3, 4]))
            discount_pct = (
                0.0 if order.promo_code == "" else float(rng.choice([0.05, 0.1, 0.15, 0.2]))
            )
            unit_price = round(product["list_price"] * rng.uniform(0.96, 1.04), 2)
            gross_sales = round(unit_price * quantity, 2)
            net_sales = round(gross_sales * (1 - discount_pct), 2)
            rows.append(
                {
                    "order_item_id": f"OI{line_id:010d}",
                    "order_id": order.order_id,
                    "product_id": product_id,
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "discount_pct": discount_pct,
                    "gross_sales": gross_sales,
                    "net_sales": 0.0 if order.order_status == "Cancelled" else net_sales,
                    "unit_cost": product["unit_cost"],
                    "cogs": 0.0
                    if order.order_status == "Cancelled"
                    else round(product["unit_cost"] * quantity, 2),
                }
            )
            line_id += 1
    return pd.DataFrame(rows)


def build_returns(
    rng: np.random.Generator, order_items: pd.DataFrame, orders: pd.DataFrame
) -> pd.DataFrame:
    completed_orders = orders.loc[orders["order_status"] == "Completed", ["order_id", "order_date"]]
    candidates = order_items.merge(completed_orders, on="order_id", how="inner")
    returned = candidates.sample(frac=0.075, random_state=42).copy()
    offsets = rng.integers(3, 62, size=len(returned))
    returned["return_date"] = pd.to_datetime(returned["order_date"]) + pd.to_timedelta(
        offsets, unit="D"
    )
    returned["return_quantity"] = [int(rng.integers(1, qty + 1)) for qty in returned["quantity"]]
    returned["refund_amount"] = (
        returned["net_sales"] / returned["quantity"] * returned["return_quantity"]
    ).round(2)
    returned["return_reason"] = rng.choice(
        ["Damaged", "Wrong Size", "Late Delivery", "Changed Mind", "Warranty"],
        p=[0.16, 0.21, 0.18, 0.34, 0.11],
        size=len(returned),
    )
    returned["approval_status"] = rng.choice(
        ["Approved", "Rejected", "Pending"], p=[0.86, 0.08, 0.06], size=len(returned)
    )
    returned["return_id"] = [f"RET{idx:09d}" for idx in range(1, len(returned) + 1)]
    return returned[
        [
            "return_id",
            "order_item_id",
            "order_id",
            "product_id",
            "return_date",
            "return_quantity",
            "refund_amount",
            "return_reason",
            "approval_status",
        ]
    ]


def build_inventory_snapshots(rng: np.random.Generator, products: pd.DataFrame) -> pd.DataFrame:
    snapshot_dates = pd.date_range("2024-01-07", "2026-06-28", freq="W-SUN")
    rows = []
    active_products = products.loc[products["is_active"], "product_id"].to_numpy()
    sample_products = rng.choice(
        active_products, size=min(len(active_products), 600), replace=False
    )
    for snapshot_date in snapshot_dates:
        for product_id in sample_products:
            for region in REGIONS:
                on_hand = int(max(0, rng.normal(280, 110)))
                rows.append(
                    {
                        "snapshot_date": snapshot_date,
                        "product_id": product_id,
                        "region": region,
                        "on_hand_qty": on_hand,
                        "reserved_qty": int(min(on_hand, max(0, rng.normal(22, 16)))),
                        "reorder_point": int(rng.choice([50, 75, 100, 125, 150])),
                    }
                )
    return pd.DataFrame(rows)


def write_csv(df: pd.DataFrame, path: Path) -> None:
    df.to_csv(path, index=False)
    print(f"wrote {len(df):,} rows -> {path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate synthetic sales lakehouse source extracts."
    )
    parser.add_argument("--customers", type=int, default=5000)
    parser.add_argument("--orders", type=int, default=25000)
    parser.add_argument("--products", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=20260707)
    args = parser.parse_args()

    ensure_data_dirs()
    rng = np.random.default_rng(args.seed)

    customers = build_customers(rng, args.customers)
    products = build_products(rng, args.products)
    orders = build_orders(rng, customers, args.orders)
    order_items = build_order_items(rng, orders, products)
    returns = build_returns(rng, order_items, orders)
    inventory = build_inventory_snapshots(rng, products)

    write_csv(customers, LANDING_DIR / "customers.csv")
    write_csv(products, LANDING_DIR / "products.csv")
    write_csv(orders, LANDING_DIR / "sales_orders.csv")
    write_csv(order_items, LANDING_DIR / "sales_order_items.csv")
    write_csv(returns, LANDING_DIR / "returns.csv")
    write_csv(inventory, LANDING_DIR / "inventory_snapshots.csv")


if __name__ == "__main__":
    main()
