# Margin Atlas | Retail Sales & Profitability

A new business analytics portfolio project built around a practical question: **Which products, sales channels and regions generate profitable growth after promotions, returns and fulfillment costs?**

The case uses a reproducible, fictional Indian ecommerce retailer. It contains no customer or employer data and does not represent work performed for an actual company.

![SQL-derived analytical results preview, showing monthly sales and channel contribution margin](docs/results-preview.png)

*Static results visualization from the computed extracts. Open the HTML for the interactive dashboard.*

Development note: this portfolio demonstration was built with AI-assisted tooling and verified using the reproducible checks documented below.

## Run the project

**No API keys, paid services, or Python packages needed.**

1. Download or clone this repository.
2. Open `outputs/index.html` in Chrome, Safari or another modern browser. The dashboard is self-contained and works offline. On macOS: `open outputs/index.html`.
3. To rebuild the dashboard and regenerate the seeded data:

```bash
python3 src/build.py --regenerate
```

Click month, region, channel or category filters to explore the results. The CSV export downloads the filtered summary. Run `python3 src/build.py` without the option to use edited source CSVs instead.

## What the analysis shows

2025 purchases, with returns observed through 31 January 2026:

| Metric | Calculated result |
|---|---:|
| Completed orders | 2,595 |
| Gross sales before discounts and returns | ₹67,18,836.00 |
| Net sales | ₹56,27,835.50 |
| Gross profit | ₹24,53,175.50 |
| Contribution after channel fees and logistics | ₹14,62,189.24 |
| Contribution margin | 25.98% |
| Unit return rate | 8.56% |

- **Channel economics:** Website contribution margin was 32.15%, compared with 15.94% for Marketplace. Marketplace had higher modeled fees and discounts. Review margin by SKU before increasing acquisition spend.
- **Promotion season:** October net sales reached ₹7.37 lakh, with contribution margin of 23.44%, versus March's 27.78%. Track incremental contribution rather than revenue alone when evaluating promotions.
- **Returns:** 412 of 4,814 shipped units were returned. The dashboard isolates return reasons and distinguishes resalable items from damaged items so that losses are not overstated.

These are outcomes of explicit synthetic assumptions, **not** market research or evidence of commercial impact. A manager would validate the hypotheses against real cost, refund and traffic records before acting.

## Design and data lineage

```text
Seeded Python generator
  -> 4 CSV source tables
  -> SQLite relational schema + line-level fact view
  -> independent Python reconciliation
  -> SQL KPI extracts + self-contained HTML dashboard
```

- **2,720 orders, 3,842 order lines, 358 return events.**
- Decimal money is stored as integer paise to prevent floating-point currency drift.
- Multiple partial returns are aggregated to order-line grain before being joined to sales, avoiding double counting.
- Cancelled orders are retained in the source but excluded from recognized sales.
- Margin is calculated as total contribution divided by total net sales, not an average of row percentages.

## Verification

```bash
python3 -m unittest discover -s tests -v
node tests/test_dashboard.js
```

Node.js is optional for dashboard logic tests; the application itself needs only a browser. The Python suite tests the complete build, cancellations, partial/damaged returns, cutoff-date validation and over-returns. The JavaScript suite compares dashboard calculations against independent SQL totals and tests filtering, distinct-order counts, CSV, and empty states.

The optional static figure is reproducible with `python3 src/plot_results.py` (requires Matplotlib).

The build writes seven data quality checks and reconciliation results to [outputs/audit.json](outputs/audit.json). All seven are zero in the committed example.

## Files and walkthrough

- [sql/schema.sql](sql/schema.sql) & [sql/metrics.sql](sql/metrics.sql): relational model and measures.
- [docs/data-dictionary.md](docs/data-dictionary.md): grain, definitions, edge cases.
- [docs/interview-walkthrough.md](docs/interview-walkthrough.md): how to explain decisions, demonstrate the analysis and discuss limitations.
- [docs/power-bi-mapping.md](docs/power-bi-mapping.md): mapping the fact view to Power BI DAX measures; no native PBIX is included.
- [outputs/monthly_kpis.csv](outputs/monthly_kpis.csv) and [outputs/channel_kpis.csv](outputs/channel_kpis.csv): computed SQL extracts.
- [outputs/index.html](outputs/index.html): offline dashboard; download the repository to interact with it.

## Scope and limitations

The data are synthetic and designed for demonstration. Returns follow purchase-cohort accounting rather than refund-event accounting. Fees and outbound logistics are treated as non-refundable, discounts are assigned at line level, returned units are refunded at original discounted price, and returned resalable stock restores original COGS. Taxes, marketing acquisition costs, fixed overhead, shipping revenue, and inventory write-downs are not modeled. Contribution is **not operating or net profit**. The dashboard is a browser-based BI demonstration, not a native Power BI report.
