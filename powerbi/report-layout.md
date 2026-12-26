# Native report layout specification (build in Desktop)

Newsroom-style three-page report, 1440 × 900 canvas. Header/title in dark teal, cards on light gray background; teal reflects contribution, orange highlights exceptions. Use standard visuals only. Include Purchase period · 2025 / Returns through 31 Jan 2026 / Synthetic case on each page. Sync Date, Region, Channel and Product Category slicers across pages.

## 1 — Executive overview

- Top strip: Net Sales, Contribution, Contribution Margin, Return Rate, Orders.
- Line and clustered column chart: Axis DimDate[year_month], columns Net Sales and Contribution, optionally secondary line Contribution Margin.
- Waterfall or financial bridge: Gross Sales, Discounts, Refunds, COGS, Channel Fees, Outbound Fulfillment, Return Handling, Contribution. Do not stack gross sales and net sales as additive amounts.
- Channel bars: DimChannel[channel], Contribution Margin. Use a percentage axis and positive/negative colors.
- Table: DimProduct[category], Net Sales, Contribution, Contribution Margin, Return Rate; conditional color on margin and return rate.

## 2 — Unit economics and channels

- Matrix rows: DimChannel[channel], DimProduct[category]; values Net Sales, Gross Margin, Discount Rate, Fee Share, Logistics Share, Contribution Margin, Negative Contribution Lines and Negative Line Loss.
- Scatter: SalesFact[sku] or DimProduct[product_name]; X Net Sales, Y Contribution Margin, size Orders, legend Category. Turn off inappropriate row-level aggregation.
- Bar chart: Channel Fees by DimChannel[channel].
- Scenario cards: Baseline Contribution, Scenario Contribution, Marketplace Fee Savings (10% scenario), Scenario Contribution Margin. Label “illustrative, static volume and other costs.”
- Add info note: contribution excludes fixed overhead, marketing acquisition costs and taxes.

## 3 — Returns and quality

- Return Rate, Returned Units, Refunds, Return Handling and Negative Line Loss cards.
- Horizontal bar: ReturnFact[reason] by Return Event Units. The measure uses ReturnFact; do not add Net Sales to this visual because reason is not a sales dimension.
- Category matrix: DimProduct[category], Units, Returned Units, Return Rate, Refunds, Negative Contribution Lines.
- Month trends for Return Rate using purchase date.
- Detail table: ReturnFact[return_id], order_date, return_date, returned_units, reason, resalable. Label the difference between dates.
- Add visual-level notes: no actual retailer data; unknown region/channel is preserved; cutoff date defines cohort reporting.

## Verification checklist

- All four dimension filters affect both facts using one-way relationships.
- Unfiltered DAX measures match SQL audit; event units and sales-fact returned units agree.
- Filter Website, then Marketplace: compare 32.1481% versus 15.9415% contribution margins.
- Filter October 2025: net sales ₹736,854.80, contribution ₹172,738.53.
- Filter Apparel: 16.01% unit return rate.
- Test zero denominator / no-matching selection and cross-filter behavior.
- Capture genuine Desktop screenshots after successful rendering; no mockup is a substitute for runtime verification.
