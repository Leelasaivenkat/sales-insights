# Power BI Desktop implementation pack

This pack contains real model-ready data, source queries, DAX measure definitions, theme and detailed report layout. It **does not contain a native PBIX or tested PBIP**. Microsoft Power BI Desktop runs on Windows; the available environment is Linux and the owner's computer is a Mac. The model was validated in Python and SQLite, but the Power BI engine and visuals were not executed. Do not present this pack as a completed native Power BI report.

## Create the report in Power BI Desktop on Windows

1. Run `python3 src/build.py --regenerate` from the repository (or download the committed `outputs/powerbi` folder).
2. Open a blank report in Power BI Desktop. Go to **Transform data > Manage parameters > New parameter**. Name it `DataFolder`, type Text, and enter the absolute path of the repository's `outputs/powerbi` folder (e.g. `C:\portfolio\sales-insights\outputs\powerbi`).
3. Create six blank Power Query queries, naming them **SalesFact**, **ReturnFact**, **DimDate**, **DimProduct**, **DimChannel** and **DimRegion**. In each query's Advanced Editor, paste the matching code from the [queries folder](queries/). Each source fixes its schema, UTF-8 encoding, column types and ISO purchase-date parsing. Close & Apply.
4. Build the following single-direction many-to-one relationships; the dimension key must be unique and the fact is the many side. Apply them manually; do not accept unrelated auto-detected joins.

| Dimension (one) | SalesFact (many) | ReturnFact (many) |
|---|---|---|
| DimDate[date] | order_date | order_date |
| DimProduct[sku] | sku | sku |
| DimChannel[channel] | channel | channel |
| DimRegion[region] | region | region |

No relationship between fact tables. Return details use purchase cohort dates and do not join sale amounts at return event grain. Mark DimDate as date table; sort `month` by `month_number`, and show `year_month` for the monthly timeline. Hide duplicate labels in SalesFact and internal IDs from normal report browsing. 
5. Create measures in SalesFact, one at a time, from [measures.dax](measures.dax). Use currency INR for monetary measures, percentages for ratios, and whole numbers for counts. Import [MarginAtlas.theme.json](MarginAtlas.theme.json) via **View > Browse for themes**.
6. Build the report using [Report layout](report-layout.md). Verify totals against [audit](../outputs/audit.json) and [financial extracts](../outputs/channel_financials.csv) before saving to `.pbix`. Only publish after reviewing the actual native report.
7. Optional: use DAX query view and run [model-check.dax](model-check.dax) after the measures are created. The query should return one row with **5,627,835.50 net sales; 1,462,189.24 contribution; 25.981378% contribution margin; 2,595 orders; 4,814 units; 412 returns**.

## Data model

```text
DimDate       DimProduct        DimChannel       DimRegion
  |    \       |       \          |       \        |     \
  +---------- SalesFact           |        +------ ReturnFact
              line_id, order_id   |                return_id, line_id
              monetary totals     |                reason, units
              (one row/line)      |                (one row/return event)
```

The table above defines the actual relationship contract; this diagram is conceptual. `ReturnFact` permits reason breakdowns, but using its rows as a sales source would duplicate revenue when multiple returns affect a line. DAX measures aggregate sales from SalesFact only. Report event metrics can be evaluated with the shared dimension selections. The seed dataset contains one return event per returned line; multiple-event behavior is covered by the regression fixture.

Official documentation: [Power BI Desktop installation requirements](https://learn.microsoft.com/en-us/power-bi/fundamentals/desktop-get-the-desktop) and [Power BI Desktop report and semantic model projects](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview).
