"""Load data, validate independently, calculate KPI views and publish a static dashboard."""
import argparse, csv, json, sqlite3
from pathlib import Path
from datetime import date
from generate_data import FIELDS, generate
from bi_exports import export_model, financial_insights

ROOT = Path(__file__).resolve().parents[1]
MONEY=["gross_sales_paise","discount_paise","refund_paise","net_sales_paise","cogs_paise","gross_profit_paise","fees_paise","fulfillment_paise","return_handling_paise","contribution_paise"]
AS_OF="2026-01-31"

def load(conn, data_dir):
    conn.row_factory=sqlite3.Row
    conn.executescript((ROOT/"sql/schema.sql").read_text())
    for table in ("products","orders","order_lines","returns"):
        cols=FIELDS[table]
        with (data_dir/(table+".csv")).open(encoding="utf-8",newline="") as f:
            reader=csv.DictReader(f)
            if reader.fieldnames!=cols:
                raise ValueError(f"Unexpected CSV columns: {table}")
            conn.executemany(f"INSERT INTO {table}({','.join(cols)}) VALUES({','.join('?'*len(cols))})",([row[c] for c in cols] for row in reader))
    conn.executescript((ROOT/"sql/metrics.sql").read_text())

def validate(conn):
    checks={
        "orders with no lines":"SELECT count(*) FROM orders o WHERE NOT EXISTS(SELECT 1 FROM order_lines l WHERE l.order_id=o.order_id)",
        "invalid dates":"""SELECT count(*) FROM orders WHERE date(order_date) IS NULL OR date(order_date) != order_date OR order_date < '2025-01-01' OR order_date > '2025-12-31'""",
        "invalid return dates":f"""SELECT count(*) FROM returns r JOIN order_lines l USING(line_id) JOIN orders o USING(order_id)
        WHERE date(return_date) IS NULL OR date(return_date) != return_date OR r.return_date < o.order_date OR r.return_date > '{AS_OF}' OR o.status!='Completed'""",
        "over-returned lines":"""SELECT count(*) FROM (SELECT l.line_id FROM order_lines l JOIN returns r USING(line_id) GROUP BY l.line_id HAVING SUM(r.quantity)>l.quantity)""",
        "foreign key violations":"SELECT count(*) FROM pragma_foreign_key_check",
        "net arithmetic failures":"SELECT count(*) FROM sales_fact WHERE net_sales_paise!=gross_sales_paise-discount_paise-refund_paise OR contribution_paise!=net_sales_paise-cogs_paise-fees_paise-fulfillment_paise-return_handling_paise"
    }
    result={key:conn.execute(q).fetchone()[0] for key,q in checks.items()}
    # Independent Python reconstruction from raw tables, excluding cancelled orders.
    all_orders={r["order_id"]:dict(r) for r in conn.execute("SELECT * FROM orders")}
    return_groups={}
    for r in conn.execute("SELECT * FROM returns"):
        return_groups.setdefault(r["line_id"],[]).append(r)
    totals={k:0 for k in MONEY}
    units=returned=0
    active_orders=set()
    for l in conn.execute("SELECT * FROM order_lines"):
        if all_orders[l["order_id"]]["status"]!="Completed":continue
        qty=l["quantity"]; r=return_groups.get(l["line_id"],[]); rq=sum(x["quantity"] for x in r)
        resalable=sum(x["quantity"]*x["resalable"] for x in r)
        gross=qty*l["unit_price_paise"]; disc=qty*l["unit_discount_paise"]
        refund=rq*(l["unit_price_paise"]-l["unit_discount_paise"]); net=gross-disc-refund
        cogs=(qty-resalable)*l["unit_cost_paise"]
        fees=qty*l["fee_unit_paise"]; fulfill=qty*l["fulfillment_unit_paise"]
        handling=sum(x["quantity"]*x["handling_unit_paise"] for x in r)
        values=[gross,disc,refund,net,cogs,net-cogs,fees,fulfill,handling,net-cogs-fees-fulfill-handling]
        for k,v in zip(MONEY,values): totals[k]+=v
        units+=qty; returned+=rq; active_orders.add(l["order_id"])
    sql_totals=conn.execute("SELECT "+",".join(f"COALESCE(sum({k}),0) AS {k}" for k in MONEY)+",count(DISTINCT order_id) AS orders,coalesce(sum(units),0) AS units,coalesce(sum(returned_units),0) AS returned_units FROM sales_fact").fetchone()
    result["reconciliation mismatches"]=sum(totals[k]!=sql_totals[k] for k in MONEY)+sum([len(active_orders)!=sql_totals["orders"],units!=sql_totals["units"],returned!=sql_totals["returned_units"]])
    if any(result.values()):
        raise ValueError(f"Data quality checks failed: {result}")
    summary=dict(sql_totals)
    summary["cancelled_orders"]=sum(x["status"]=="Cancelled" for x in all_orders.values())
    summary["return_rate_pct"]=100*returned/units if units else None
    summary["contribution_margin_pct"]=100*summary["contribution_paise"]/summary["net_sales_paise"] if summary["net_sales_paise"] else None
    return {"checks":result,"summary":summary}

def export_csv(path,records):
    if records:
        with path.open("w",encoding="utf-8",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)

def build(data_dir,output_dir):
    output_dir.mkdir(parents=True,exist_ok=True)
    conn=sqlite3.connect(":memory:")
    load(conn,data_dir)
    audit=validate(conn)
    monthly=[dict(r) for r in conn.execute("SELECT * FROM monthly_kpis")]
    channels=[dict(r) for r in conn.execute("SELECT * FROM channel_kpis ORDER BY net_sales_paise DESC")]
    facts=[dict(r) for r in conn.execute("SELECT * FROM sales_fact ORDER BY order_date,line_id")]
    ret=[dict(r) for r in conn.execute("""SELECT r.quantity,r.reason,r.resalable,r.line_id FROM returns r JOIN order_lines l USING(line_id) JOIN orders o USING(order_id) WHERE o.status='Completed'""")]
    payload={"facts":facts,"returns":ret,"audit":audit,"asOf":AS_OF}
    # Safe for inline JSON even if labels are edited later.
    def safe_json(obj):return json.dumps(obj,separators=(",",":"),ensure_ascii=False).replace("<","\\u003c")
    template=(ROOT/"src/dashboard.html").read_text()
    script=(ROOT/"src/dashboard.js").read_text()
    dashboard=template.replace("/*__DASHBOARD_SCRIPT__*/",script).replace("__DATA_JSON__",safe_json(payload))
    (output_dir/"index.html").write_text(dashboard,encoding="utf-8")
    export_csv(output_dir/"monthly_kpis.csv",monthly);export_csv(output_dir/"channel_kpis.csv",channels)
    export_model(conn,output_dir)
    if facts:financial_insights(conn,output_dir)
    (output_dir/"audit.json").write_text(json.dumps(audit,indent=2)+"\n")
    conn.close()
    print(f"Built dashboard: {output_dir/'index.html'}; checks passed; {len(facts)} completed lines")
    return audit

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--data",type=Path,default=ROOT/"data")
    parser.add_argument("--output",type=Path,default=ROOT/"outputs")
    parser.add_argument("--regenerate",action="store_true",help="regenerate deterministic source CSVs")
    args=parser.parse_args()
    if args.regenerate or not (args.data/"orders.csv").exists():generate(args.data)
    build(args.data,args.output)
