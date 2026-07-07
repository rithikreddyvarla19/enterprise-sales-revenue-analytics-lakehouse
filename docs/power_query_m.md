# Power Query / M Transformation Examples

These examples document the transformations I would apply in Power BI if the report connects directly to curated parquet exports or SQL views.

## Fact Sales Import

```powerquery
let
    Source = Sql.Database("analytics-sql.company.net", "gold_sales"),
    FactSales = Source{[Schema="mart_sales",Item="fct_sales"]}[Data],
    ChangedTypes = Table.TransformColumnTypes(
        FactSales,
        {
            {"order_date", type date},
            {"gross_sales", Currency.Type},
            {"net_sales", Currency.Type},
            {"approved_refund_amount", Currency.Type},
            {"net_revenue", Currency.Type},
            {"cogs", Currency.Type},
            {"gross_margin", Currency.Type}
        }
    ),
    AddedReturnFlag = Table.AddColumn(
        ChangedTypes,
        "has_return",
        each [approved_refund_amount] > 0,
        type logical
    )
in
    AddedReturnFlag
```

## VLOOKUP-Style Reconciliation Table

This mirrors the spreadsheet check used during UAT: merge return totals back onto order items and compare expected net revenue.

```powerquery
let
    OrderItems = Excel.CurrentWorkbook(){[Name="order_items_export"]}[Content],
    Returns = Excel.CurrentWorkbook(){[Name="approved_returns_export"]}[Content],
    ReturnTotals = Table.Group(
        Returns,
        {"order_item_id"},
        {{"refund_amount", each List.Sum([refund_amount]), type number}}
    ),
    Merged = Table.NestedJoin(
        OrderItems,
        {"order_item_id"},
        ReturnTotals,
        {"order_item_id"},
        "return_lookup",
        JoinKind.LeftOuter
    ),
    Expanded = Table.ExpandTableColumn(Merged, "return_lookup", {"refund_amount"}, {"refund_amount"}),
    Filled = Table.ReplaceValue(Expanded, null, 0, Replacer.ReplaceValue, {"refund_amount"}),
    AddedExpectedNetRevenue = Table.AddColumn(
        Filled,
        "expected_net_revenue",
        each [net_sales] - [refund_amount],
        Currency.Type
    )
in
    AddedExpectedNetRevenue
```

TODO: add a Power BI parameter for environment switching between local, UAT, and production endpoints.
