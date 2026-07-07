# Sample Data

This project does not include private company data. Use the generator to create repeatable synthetic extracts:

```bash
python src/generate_synthetic_data.py --customers 5000 --orders 25000 --products 1000
```

Output location:

```text
sample_data/generated/landing/
├── customers.csv
├── products.csv
├── sales_orders.csv
├── sales_order_items.csv
├── returns.csv
└── inventory_snapshots.csv
```

The generated data is intentionally a little imperfect:

- Some orders are cancelled.
- Some returns are approved weeks after the original order.
- Promo codes are sparse.
- Inventory has regional stockouts.
- Sales channels are uneven by region.

TODO: add a small static fixture under `sample_data/fixtures/` for CI tests that should not depend on randomly generated row counts.
