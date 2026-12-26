# Interview walkthrough

## Two-minute explanation

This is a newly built independent portfolio case that explores contribution margin for a fictional ecommerce retailer. The source is generated reproducibly to include discount campaigns, missing dimensions, partial returns, channel fees and variable shipping costs. The model uses four normalized tables, transforms them into one fact row per completed order line, and produces a dashboard with month, channel, region and category filters. The key control is an independent Python reconstruction of SQL totals. The generated 358 events attach to distinct lines; a dedicated unit-test fixture covers two return events on the same line.

## Show the project

1. Open `outputs/index.html` locally. Start with ₹56.28 lakh of net sales and 25.98% contribution margin, then explain why gross revenue is not the same as profit.
2. Filter to Website, then Marketplace. Compare their contribution margins (32.15% versus 15.94%) and discuss discount, fee and return assumptions before recommending action.
3. Compare October with March and explain why a promotion month can have high revenue and lower margin.
4. Switch categories, check return reasons, and export a filtered CSV. Explain why the number of unique orders changes rather than simply summing SKU-level orders.
5. Open the SQL view and identify the pre-aggregated return join. Explain a concrete failure case: two return events attached directly to one order line would repeat sales and discounts.
6. Show `outputs/audit.json` and run the Python tests. Describe how a failed data quality check prevents exporting fresh results.

## Questions to prepare for

| Question | Discussion point |
|---|---|
| Why not average the margin for each product? | The correct aggregate ratio weights each row by net sales; simple averaging overweights low-revenue products. |
| What if a customer returns an item in the next month? | The model attributes it back to the purchase cohort; an accounting view would instead recognize the event on its own date. |
| Why integer paise? | Additive accounting fields can reconcile exactly without binary floating-point artifacts. |
| Why use synthetic data? | It avoids personal and employer records and allows a reproducible scenario; results aren't generalized as actual business findings. |
| What would improve this in production? | Add data provenance, freshness and duplicate checks, net marketplace fee settlements, acquisition/overhead costs, source refund ledger, and a real inventory reconciliation. |
| Is this Power BI? | No. SQL and a portable HTML dashboard demonstrate BI skills; the companion DAX mapping describes a possible Power BI implementation. |

## Honest presentation

Describe this as a new portfolio project, not previous paid experience. Use the included tests and documentation to reproduce it and practice explaining the tradeoffs in your own words before using it in interviews.
