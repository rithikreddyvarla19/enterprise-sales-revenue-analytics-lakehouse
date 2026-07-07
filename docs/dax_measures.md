# Power BI DAX Measures

Semantic model grain:

- `Fact Sales`: one row per completed order item after approved returns
- `Dim Customer`: one row per customer
- `Dim Product`: one row per product
- `Dim Date`: generated in Power BI with a standard calendar table

Relationships:

- `Fact Sales[customer_id]` many-to-one `Dim Customer[customer_id]`
- `Fact Sales[product_id]` many-to-one `Dim Product[product_id]`
- `Fact Sales[order_date]` many-to-one `Dim Date[Date]`

```DAX
Gross Sales :=
SUM ( 'Fact Sales'[gross_sales] )

Net Sales Before Returns :=
SUM ( 'Fact Sales'[net_sales] )

Refund Amount :=
SUM ( 'Fact Sales'[approved_refund_amount] )

Net Revenue :=
SUM ( 'Fact Sales'[net_revenue] )

COGS :=
SUM ( 'Fact Sales'[cogs] )

Gross Margin :=
[Net Revenue] - [COGS]

Gross Margin % :=
DIVIDE ( [Gross Margin], [Net Revenue] )

Return Rate Amount :=
DIVIDE ( [Refund Amount], [Net Sales Before Returns] )

Average Order Value :=
DIVIDE ( [Net Revenue], DISTINCTCOUNT ( 'Fact Sales'[order_id] ) )

Revenue Per Customer :=
DIVIDE ( [Net Revenue], DISTINCTCOUNT ( 'Fact Sales'[customer_id] ) )

Repeat Customer Count :=
COUNTROWS (
    FILTER (
        VALUES ( 'Fact Sales'[customer_id] ),
        CALCULATE ( DISTINCTCOUNT ( 'Fact Sales'[order_id] ) ) >= 2
    )
)

Repeat Purchase Rate :=
DIVIDE ( [Repeat Customer Count], DISTINCTCOUNT ( 'Fact Sales'[customer_id] ) )

Inventory Below Reorder SKUs :=
SUM ( 'Fact Inventory Weekly'[sku_region_below_reorder_point] )

Regional Revenue Rank :=
RANKX (
    ALLSELECTED ( 'Fact Sales'[region] ),
    [Net Revenue],
    ,
    DESC
)
```

Debugging note: if Finance reports a different net revenue value, confirm whether their extract nets returns by `return_date` while this model defaults to `order_date`.
