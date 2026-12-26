"""Unit, edge-case and full-pipeline tests, all offline."""
import csv
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from generate_data import generate,FIELDS,write_csv
from build import load,validate,build

class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.folder=Path(self.tmp.name)
    def tearDown(self):
        self.tmp.cleanup()
    def fixture(self,returns_data=None):
        write_csv(self.folder,"products",[("P","Sample","Test")])
        write_csv(self.folder,"orders",[("O1","2025-12-31","Unknown","Unknown","Completed"),("O2","2025-06-01","East","Website","Cancelled")])
        # 3 units at 100 with 10 discount, 40 unit COGS, 5 fulfillment, 2 fee.
        write_csv(self.folder,"order_lines",[("L1","O1","P",3,10000,1000,4000,500,200),("L2","O2","P",5,10000,1000,4000,500,200)])
        write_csv(self.folder,"returns",returns_data if returns_data is not None else [
            ("R1","L1","2026-01-02",1,"Wrong item",1,100),
            ("R2","L1","2026-01-08",1,"Damaged",0,100),
        ])
        conn=sqlite3.connect(":memory:");load(conn,self.folder);return conn

    def test_partial_returns_and_cancelled_orders(self):
        c=self.fixture()
        a=validate(c)["summary"]
        self.assertEqual(a["orders"],1)
        self.assertEqual(a["units"],3)
        self.assertEqual(a["returned_units"],2)
        self.assertEqual(a["cancelled_orders"],1)
        self.assertEqual(a["net_sales_paise"],9000)
        self.assertEqual(a["refund_paise"],18000)
        self.assertEqual(a["cogs_paise"],8000)
        self.assertEqual(a["gross_profit_paise"],1000)
        self.assertEqual(a["contribution_paise"],-1300)
        month=c.execute("SELECT month FROM monthly_kpis").fetchone()[0]
        self.assertEqual(month,"2025-12")
        c.close()

    def test_over_return_rejected(self):
        c=self.fixture([("R1","L1","2026-01-05",4,"Other",1,100)])
        with self.assertRaisesRegex(ValueError,"over-returned"):
            validate(c)
        c.close()
    def test_cancelled_return_rejected(self):
        c=self.fixture([("R1","L2","2025-06-02",1,"Other",1,100)])
        with self.assertRaisesRegex(ValueError,"invalid return dates"):
            validate(c)
        c.close()
    def test_earlier_return_rejected(self):
        c=self.fixture([("R1","L1","2025-12-30",1,"Other",1,100)])
        with self.assertRaisesRegex(ValueError,"invalid return dates"):
            validate(c)
        c.close()
    def test_after_asof_return_rejected(self):
        c=self.fixture([("R1","L1","2026-02-02",1,"Other",1,100)])
        with self.assertRaisesRegex(ValueError,"invalid return dates"):
            validate(c)
        c.close()
    def test_full_pipeline(self):
        source=self.folder/"data"; out=self.folder/"outputs"
        generated=generate(source)
        audit=build(source,out)
        s=audit["summary"]
        self.assertEqual(generated["orders"],2720)
        self.assertEqual(s["orders"],2595)
        self.assertEqual(s["net_sales_paise"],562783550)
        self.assertEqual(s["contribution_paise"],146218924)
        self.assertEqual(s["returned_units"],412)
        self.assertEqual(s["orders"]+s["cancelled_orders"],generated["orders"])
        self.assertTrue(all(v==0 for v in audit["checks"].values()))
        with (out/"monthly_kpis.csv").open() as f:
            m=list(csv.DictReader(f))
        self.assertEqual(sum(int(x["net_sales_paise"]) for x in m),s["net_sales_paise"])
        self.assertEqual(sum(int(x["contribution_paise"]) for x in m),s["contribution_paise"])
        html=(out/"index.html").read_text()
        self.assertNotIn("__DATA_JSON__",html)
        self.assertNotIn("/*__DASHBOARD_SCRIPT__*/",html)
        self.assertIn("Margin Atlas",html)
    def test_bi_model_integrity(self):
        source=self.folder/"data"; out=self.folder/"outputs"
        generate(source); audit=build(source,out)["summary"]
        def read(name):
            with (out/"powerbi"/(name+".csv")).open() as f:
                return list(csv.DictReader(f))
        rows=read("SalesFact"); returns=read("ReturnFact")
        self.assertEqual(len(rows),3667)
        self.assertEqual(len({r["line_id"] for r in rows}),len(rows))
        self.assertEqual(len({r["return_id"] for r in returns}),len(returns))
        self.assertEqual(sum(int(r["returned_units"]) for r in returns),audit["returned_units"])
        self.assertEqual(sum(int(r["returned_units"]) for r in rows),audit["returned_units"])
        for dim,key,fact_key in (("DimDate","date","order_date"),("DimProduct","sku","sku"),
                     ("DimChannel","channel","channel"),("DimRegion","region","region")):
            values=[d[key] for d in read(dim)]
            self.assertEqual(len(values),len(set(values)))
            for r in rows+returns:self.assertIn(r[fact_key],values)
        for field in ("net_sales_paise","contribution_paise","fees_paise","gross_profit_paise"):
            self.assertEqual(sum(int(r[field]) for r in rows),audit[field])
        with (out/"channel_financials.csv").open() as f:
            channel={r["channel"]:r for r in csv.DictReader(f)}
        self.assertGreater(float(channel["Website"]["margin_pct"])-float(channel["Marketplace"]["margin_pct"]),16.2)
        with (out/"fee_sensitivity.csv").open() as f:
            scenario=list(csv.DictReader(f))[2]
        self.assertEqual(scenario["marketplace_fee_reduction_pct"],"10")
        self.assertEqual(int(scenario["fee_savings_paise"]),2727425)
        self.assertEqual(int(scenario["marketplace_contribution_paise"]),34104643)
    def test_generation_determinism(self):
        a=self.folder/"a";b=self.folder/"b";generate(a);generate(b)
        for table in FIELDS:
            self.assertEqual((a/(table+".csv")).read_bytes(),(b/(table+".csv")).read_bytes())

if __name__=="__main__":
    unittest.main()
