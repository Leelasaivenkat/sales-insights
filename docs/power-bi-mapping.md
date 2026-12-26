# Power BI migration notes

The repository contains an offline HTML dashboard, **not** a tested native Power BI .pbix. The [implementation pack](../powerbi/README.md) contains actual generated facts and dimensions, typed Power Query M, DAX and report layouts. This note summarizes key measures.

Use one row per completed order line as the SalesFact table. Import calendar, product, channel and region dimensions with one-to-many relationships where useful. Use the purchase date as the active calendar relationship. All fact monetary values are integer paise; convert only in measures.

```dax
Net Sales = DIVIDE(SUM(SalesFact[net_sales_paise]), 100)
Gross Profit = DIVIDE(SUM(SalesFact[gross_profit_paise]), 100)
Contribution = DIVIDE(SUM(SalesFact[contribution_paise]), 100)
Contribution Margin = DIVIDE([Contribution], [Net Sales])
Orders = DISTINCTCOUNT(SalesFact[order_id])
AOV = DIVIDE([Net Sales], [Orders])
Return Rate = DIVIDE(SUM(SalesFact[returned_units]), SUM(SalesFact[units]))
```

Format the two ratios as percentages and monetary measures as INR. Suggested visuals: KPI cards, monthly combo chart or clustered columns, channel margin bar chart, product table and region/category slicers. If a return-reason detail table is imported, use line_id to link it at the correct grain without re-adding sales values from the return rows.

Compare the unfiltered report with `outputs/audit.json` and the monthly/channel extracts before calling it verified.
