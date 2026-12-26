"""Generate BI model-ready tables, financial diagnostics and counterfactuals."""
import csv
from datetime import date, timedelta
from pathlib import Path

def write_csv(path, rows, columns=None):
    if columns is None:
        columns=list(rows[0])
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=columns);w.writeheader();w.writerows(rows)

def row_dicts(conn, query, args=()):
    return [dict(r) for r in conn.execute(query,args)]

def export_model(conn, output):
    model=output/"powerbi"
    model.mkdir(parents=True,exist_ok=True)
    write_csv(model/"SalesFact.csv",row_dicts(conn,"SELECT * FROM sales_fact ORDER BY order_date,line_id"))
    write_csv(model/"DimProduct.csv",row_dicts(conn,"SELECT sku,product_name,category FROM products ORDER BY sku"))
    for dim in ("region","channel"):
        write_csv(model/f"Dim{dim.title()}.csv",row_dicts(conn,f"SELECT DISTINCT {dim} FROM orders ORDER BY {dim}"))
    days=[]; day=date(2025,1,1)
    while day<=date(2025,12,31):
        days.append({"date":day.isoformat(),"year":day.year,"month_number":day.month,
                     "month":day.strftime("%b"),"year_month":day.strftime("%Y-%m"),
                     "quarter":f"Q{(day.month-1)//3+1}"})
        day+=timedelta(days=1)
    write_csv(model/"DimDate.csv",days)
    # Separate return-event grain, with purchase-cohort date and dimensional foreign keys.
    write_csv(model/"ReturnFact.csv",row_dicts(conn,"""
      SELECT r.return_id,r.line_id,o.order_date,r.return_date,l.sku,o.region,o.channel,
        r.quantity AS returned_units,r.resalable,r.reason,
        r.quantity * r.handling_unit_paise AS handling_cost_paise
      FROM returns r JOIN order_lines l USING(line_id) JOIN orders o USING(order_id)
      WHERE o.status='Completed' ORDER BY r.return_id
    """),["return_id","line_id","order_date","return_date","sku","region","channel","returned_units","resalable","reason","handling_cost_paise"])

def financial_insights(conn, output):
    money=["gross_sales_paise","discount_paise","refund_paise","net_sales_paise",
        "cogs_paise","gross_profit_paise","fees_paise","fulfillment_paise","return_handling_paise","contribution_paise"]
    projection=",".join(f"sum({c}) AS {c}" for c in money)
    base=f"""count(DISTINCT order_id) AS orders,count(*) AS lines,
      sum(units) AS units,sum(returned_units) AS returned_units,{projection},
      100.0*sum(contribution_paise)/nullif(sum(net_sales_paise),0) AS margin_pct,
      100.0*sum(fees_paise)/nullif(sum(net_sales_paise),0) AS fee_share_pct,
      100.0*sum(discount_paise)/nullif(sum(gross_sales_paise),0) AS discount_rate_pct,
      100.0*sum(returned_units)/nullif(sum(units),0) AS unit_return_rate_pct,
      100.0*sum(gross_profit_paise)/nullif(sum(net_sales_paise),0) AS gross_margin_pct,
      sum(CASE WHEN contribution_paise<0 THEN 1 ELSE 0 END) AS negative_lines,
      sum(CASE WHEN contribution_paise<0 THEN -contribution_paise ELSE 0 END) AS negative_line_loss_paise
      """
    channels=row_dicts(conn,f"SELECT channel,{base} FROM sales_fact GROUP BY channel ORDER BY contribution_paise DESC")
    cats=row_dicts(conn,f"SELECT category,{base} FROM sales_fact GROUP BY category ORDER BY contribution_paise DESC")
    segments=row_dicts(conn,f"SELECT channel,category,{base} FROM sales_fact GROUP BY channel,category ORDER BY contribution_paise ASC")
    write_csv(output/"channel_financials.csv",channels)
    write_csv(output/"category_financials.csv",cats)
    write_csv(output/"segment_financials.csv",segments)
    # Pure sensitivity case: no assumed extra volume and no changes to other costs.
    market=next((r for r in channels if r["channel"]=="Marketplace"),None)
    if market and market["net_sales_paise"]:
        net=market["net_sales_paise"]; contribution=market["contribution_paise"]
        scenarios=[]
        for pct in (0,5,10,15):
            reduction=round(market["fees_paise"]*pct/100)
            scenarios.append({
                "marketplace_fee_reduction_pct":pct,
                "fee_savings_paise":reduction,
                "net_sales_paise":net,
                "marketplace_contribution_paise":contribution+reduction,
                "marketplace_contribution_margin_pct":100*(contribution+reduction)/net
            })
        write_csv(output/"fee_sensitivity.csv",scenarios)
