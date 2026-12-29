# Margin Atlas | Retail Sales & Profitability

**Actual workflow video:** [Watch the captioned terminal walkthrough (MP4)](docs/project-walkthrough.mp4) — Actual retail analysis pipeline, contribution margin comparison and reconciliation. Recorded local interaction with synthetic data; no narration.

**Independent portfolio project · Business analytics · SQL · Python · BI**

## Overview

Margin Atlas is a reproducible business analytics case for a fictional Indian ecommerce retailer. It studies 2,720 orders, 3,842 order lines and 358 return events during 2025, accounting for returns through 31 January 2026.

## Business problem

A retailer may celebrate sales growth while product discounts, delivery expenses, marketplace fees and refunds erode profitability. Management needs to identify the profitable products, markets and channels before investing in more volume.

## Solution

The pipeline generates synthetic transactions, validates a normalized SQLite schema, calculates a reconciled sales fact and builds an offline interactive dashboard. A second export prepares a Power BI-ready dimensional model and DAX measures. The dashboard supports region, channel, category and month filters, a gross-to-contribution bridge, returns and loss diagnostics, and a Marketplace fee sensitivity slider.

```text
Reproducible CSV source data
       ↓
SQLite normalized tables + pre-aggregated return joins
       ↓
Audited sales fact • Python reconciliation
       ├── Interactive HTML dashboard
       ├── Financial KPI extracts and scenario analysis
       └── Power BI import tables, Power Query, DAX and report plan
```

## Stack

| Layer | Technology |
|---|---|
| Source generation | Python standard library, CSV |
| Data model and KPIs | SQLite, SQL, integer INR paise |
| Validation | Python unittest, independent reconciliation |
| Visualization | HTML, CSS, JavaScript; optional Matplotlib figures |
| Power BI implementation pack | Typed Power Query M queries, model-ready CSVs, DAX definitions, theme and page specification |

**Power BI status:** the native Power BI Desktop runtime was not available in this Linux/Mac workflow. No PBIX/PBIP is supplied or claimed. The [Power BI pack](powerbi/README.md) contains real, verified input data and step-by-step reconstruction materials; DAX execution and native report rendering remain unverified.

## Visual previews

![Executive retail analytics results from SQL extracts](docs/results-preview.png)

![Channel contribution and fee sensitivity](docs/channel-economics-preview.png)

*Both high-resolution figures are generated from actual SQL calculations, not screenshots of a native Power BI report. The interactive report itself is included as a self-contained HTML file.*

## Findings and recommendations

| Metric | 2025 calculated result |
|---|---:|
| Completed orders | 2,595 |
| Gross sales before discounts and refunds | ₹67,18,836.00 |
| Net sales | ₹56,27,835.50 |
| Gross profit | ₹24,53,175.50 |
| Contribution after fees and logistics | ₹14,62,189.24 |
| Contribution margin | 25.98% |
| Unit return rate | 8.56% |

1. **Channel profitability.** Website contribution margin is 32.15%; Marketplace is 15.94%, a 16.21 percentage-point difference. Gross margin is 44.81% vs 41.24%; channel fees consume 2.39% vs 13.86% of net sales; fulfillment and handling consume 10.27% vs 11.44%. These explain the margin difference. Examine commercial terms and promotion economics by SKU before expanding Marketplace traffic.
2. **Promotion discipline.** October generated ₹7.37 lakh net sales (the peak month), but contribution margin was 23.44% compared with March's 27.78%. Evaluate promotion success using incremental contribution, not sales alone.
3. **Return risk.** Apparel's 16.01% unit return rate exceeds the overall 8.56%. Examine sizing guidance, product details and fulfillment quality, then measure the return rate after changes.
4. **Loss concentration.** Marketplace has 164 negative-contribution lines with a combined loss of ₹86,664.10 versus 142 and ₹51,776.60 on Website. Prioritize these lines for investigation; their loss is already included in contribution, not an extra expense.
5. **Scenario analysis.** At unchanged volume and other costs, a 10% relative reduction in Marketplace fees raises its margin from 15.94% to 17.33%, with ₹27,274.25 estimated fee savings. This arithmetic sensitivity test is not a guaranteed commercial outcome.

All findings arise from synthetic inputs and are demonstration results, not actual company performance. See the [computed channel metrics](outputs/channel_financials.csv), [category metrics](outputs/category_financials.csv), [channel/category detail](outputs/segment_financials.csv) and [fee sensitivity](outputs/fee_sensitivity.csv).

## Installation and working demo

1. Clone or download the repository.
2. Open [outputs/index.html](outputs/index.html) locally in Chrome, Safari or another modern browser. On macOS:

```bash
open outputs/index.html
```

Opening the HTML from a downloaded copy (not GitHub's source preview) runs the interactive dashboard offline, with no external API or service. Try the Marketplace fee slider at 0%, 10% and 20%; compare March and October and filter Apparel.

Regenerate the seeded source data and rebuild the complete pipeline:

```bash
python3 src/build.py --regenerate
```

Omit `--regenerate` to use edited source CSVs. Python standard library is sufficient; Node.js is optional for dashboard logic tests. For optional charts, install Matplotlib, then:

```bash
python3 src/plot_results.py
python3 src/plot_economics.py
```

For Windows Power BI Desktop, follow [the model and report build guide](powerbi/README.md), using the six [generated import tables](outputs/powerbi/).

## Testing and verification

```bash
python3 -m unittest discover -s tests -v
node tests/test_dashboard.js
```

- Eight Python tests passed, including complete data generation, cancellation behavior, invalid return dates, repeated partial returns, over-return rejection, model dimension relationships/keys, SQL totals and fee scenario.
- 26+ JavaScript assertions passed, including filtering, distinct order counts, undefined ratios, CSV and scenario calculations.
- All seven [audit checks](outputs/audit.json) returned zero errors. Independent Python reconstruction reconciles all additive monetary measures and counts with SQL.
- Native Power BI report rendering and DAX runtime are not verified. The browser engine executable was absent from the build host; tests execute the HTML's JavaScript logic and inspect the generated data, not a captured browser screenshot.

## Modeling decisions

- Integer paise preserves precision. The sales fact has one completed line per record; the separate return fact is one row per event. Pre-aggregate returns before joining to avoid multiplying sales and costs.
- 358 baseline return events map to 358 distinct returned lines. A dedicated test fixture covers two partial returns on the same line, including a damaged unit.
- Exclude 125 cancelled orders, but keep them in source data for reconciliation. Keep unknown channels and regions visible.
- Calculate aggregated ratios from aggregate monetary values (not an average of row percentages). Date dimensions use purchase-cohort dates.

See [schema](sql/schema.sql), [KPI logic](sql/metrics.sql), [data dictionary](docs/data-dictionary.md), [interview walkthrough](docs/interview-walkthrough.md) and [Power BI mapping](docs/power-bi-mapping.md).

## Contribution and AI assistance

This is new independent portfolio work commissioned by Leela Sai Venkat for business/data analyst practice. AI assistance was used to design, generate and test the initial project and this upgrade. No previous paid work, professional employer engagement or personal authorship of generated code is claimed. The portfolio demonstrates a reproducible approach and gives the owner materials to review, run, modify and explain independently.

## Limitations and future work

- The dataset is synthetic; no actual employer or customer data. Cost structures, discounts and returns were intentionally modeled.
- Contribution excludes fixed overhead, taxes, customer acquisition spend and inventory write-downs. It is not net or operating profit.
- Returns are attributed to the purchase cohort. A financial close would also require event-date cash/refund reporting.
- Next steps: validate a native PBIX on Windows; source data against a real accounting/refund ledger with permissions; add inventory and reorder patterns, acquisition costs, year-over-year history and monitored incremental refresh. Do not assume these features already exist.
