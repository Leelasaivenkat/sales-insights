"""Create reproducible synthetic ecommerce orders. Values in integer INR paise."""
from pathlib import Path
import argparse
import calendar
import csv
import random
from datetime import date, timedelta

CATALOG = [
    ("AU-01","Wireless Earbuds","Electronics",249900,131000,12000),
    ("AU-02","Bluetooth Speaker","Electronics",179900,109000,14500),
    ("AU-03","USB-C Hub","Electronics",119900,62000,9000),
    ("AU-04","Charging Cable","Electronics",49900,21000,6500),
    ("HM-01","Insulated Bottle","Home & Living",74900,28000,9000),
    ("HM-02","Bed Linen Set","Home & Living",189900,94000,18000),
    ("HM-03","Storage Basket","Home & Living",64900,29000,12500),
    ("HM-04","LED Desk Lamp","Home & Living",149900,72000,12500),
    ("FA-01","Cotton T-Shirt","Apparel",79900,32000,10000),
    ("FA-02","Denim Jeans","Apparel",159900,79000,12000),
    ("FA-03","Running Shoes","Apparel",289900,158000,19500),
    ("FA-04","Everyday Backpack","Apparel",129900,61000,12500),
    ("PC-01","Skin Care Set","Personal Care",109900,48000,9000),
    ("PC-02","Travel Grooming Kit","Personal Care",149900,79000,11000),
    ("PC-03","Face Wash","Personal Care",39900,15000,6500),
    ("PC-04","Hair Dryer","Personal Care",219900,133000,15500),
]
CHANNELS={"Website":220,"Marketplace":1250,"Social":450,"Unknown":500}
REGIONS=["North","South","East","West","Unknown"]
REASONS=["Wrong size","Changed mind","Damaged","Wrong item","Other"]
FIELDS={
    "orders":["order_id","order_date","region","channel","status"],
    "order_lines":["line_id","order_id","sku","quantity","unit_price_paise","unit_discount_paise","unit_cost_paise","fulfillment_unit_paise","fee_unit_paise"],
    "returns":["return_id","line_id","return_date","quantity","reason","resalable","handling_unit_paise"],
    "products":["sku","product_name","category"],
}

def write_csv(folder,name,rows):
    with (folder / (name+".csv")).open("w",newline="",encoding="utf-8") as fh:
        w=csv.writer(fh)
        w.writerow(FIELDS[name])
        w.writerows(rows)

def generate(folder:Path,seed:int=20261226):
    rng=random.Random(seed)
    folder.mkdir(parents=True,exist_ok=True)
    orders=[]; lines=[]; returns=[]
    order_count=0; line_count=0; return_count=0
    for month,n in enumerate([170,165,185,200,190,170,190,230,250,360,330,280],1):
        for _ in range(n):
            order_count+=1
            od=date(2025,month,rng.randint(1,calendar.monthrange(2025,month)[1]))
            oid=f"O{order_count:06d}"
            region=rng.choices(REGIONS,weights=[24,34,15,25,2],k=1)[0]
            channel=rng.choices(list(CHANNELS),weights=[48,36,14,2],k=1)[0]
            status="Cancelled" if rng.random() < (0.065 if month in (10,11) else 0.043) else "Completed"
            orders.append((oid,od.isoformat(),region,channel,status))
            selected=rng.sample(CATALOG,rng.choices([1,2,3],weights=[65,29,6],k=1)[0])
            for sku,name,category,price,cost,fulfill in selected:
                line_count+=1; lid=f"L{line_count:06d}"
                qty=rng.choices([1,2,3],weights=[74,21,5],k=1)[0]
                # Festivals deliberately create a realistic growth/profitability tension.
                discount_pct=rng.choices([0,5,10,15,20,25],weights=[28,18,19,14,12,9] if month in (10,11) else [50,20,15,9,5,1],k=1)[0]
                if channel=="Marketplace":
                    discount_pct=min(discount_pct+5,30)
                discount=price*discount_pct//100
                fee=((price-discount)*CHANNELS[channel]+5000)//10000
                lines.append((lid,oid,sku,qty,price,discount,cost,fulfill,fee))
                if status=="Completed":
                    base={"Electronics":.075,"Home & Living":.065,"Apparel":.15,"Personal Care":.045}[category]
                    if channel=="Marketplace": base+=.025
                    if rng.random() < base:
                        return_count+=1
                        rqty=rng.randint(1,qty)
                        reason=rng.choices(REASONS,weights=[55,22,10,8,5] if category=="Apparel" else [5,48,24,17,6],k=1)[0]
                        returns.append((f"R{return_count:06d}",lid,(od+timedelta(days=rng.randint(2,30))).isoformat(),rqty,reason,0 if reason=="Damaged" else 1,rng.choice([6500,9000,12000])))
    write_csv(folder,"products", [x[:3] for x in CATALOG])
    write_csv(folder,"orders",orders)
    write_csv(folder,"order_lines",lines)
    write_csv(folder,"returns",returns)
    return {"orders":len(orders),"lines":len(lines),"returns":len(returns)}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,default=Path(__file__).resolve().parents[1]/"data")
    p.add_argument("--seed",type=int,default=20261226)
    a=p.parse_args()
    print(generate(a.output,a.seed))
