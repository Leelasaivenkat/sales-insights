"""Optional static analytical figure from generated SQL extracts (requires matplotlib)."""
import csv,json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
def read(name):
    with (ROOT/"outputs"/name).open() as f:
        return list(csv.DictReader(f))

def main():
    m=read("monthly_kpis.csv"); c=read("channel_kpis.csv")
    a=json.loads((ROOT/"outputs/audit.json").read_text())["summary"]
    bg="#f2f6f5"; ink="#163a3a"; muted="#526866"; teal="#168578"; orange="#ba7044"
    plt.rcParams.update({"font.family":"DejaVu Sans","axes.labelcolor":muted,
        "xtick.color":muted,"ytick.color":muted,"text.color":ink,"font.size":11})
    fig=plt.figure(figsize=(13.2,7.8),facecolor=bg)
    fig.text(.065,.938,"MARGIN ATLAS   /   2025 RETAIL CASE",fontsize=13,color=teal,weight="bold")
    fig.text(.065,.866,"Revenue growth ≠ profitable growth",fontsize=27,weight="bold")
    fig.text(.065,.824,"Synthetic ecommerce case • SQL-derived metrics • INR • Returns through Jan 2026",fontsize=12,color=muted)
    for i,(title,value) in enumerate([
        ("NET SALES",f"₹{a['net_sales_paise']/1e7:.2f} lakh"),
        ("CONTRIBUTION",f"₹{a['contribution_paise']/1e7:.2f} lakh"),
        ("CONTRIBUTION MARGIN",f"{a['contribution_margin_pct']:.2f}%"),
        ("UNIT RETURN RATE",f"{a['return_rate_pct']:.2f}%")]):
        x=.065+i*.235
        fig.text(x,.74,title,fontsize=10,color=muted,weight="bold")
        fig.text(x,.679,value,fontsize=23,weight="bold",color=ink)
    ax=fig.add_axes([.07,.21,.55,.39],facecolor="white")
    ca=fig.add_axes([.70,.21,.27,.39],facecolor="white")
    for axes in [ax,ca]:
        axes.spines[["top","right","left","bottom"]].set_visible(False)
        axes.tick_params(axis="both",length=0)
        axes.set_axisbelow(True)
    labels=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    revenue=[float(r["net_sales_paise"])/1e7 for r in m]
    contribution=[float(r["contribution_paise"])/1e7 for r in m]
    x=list(range(len(m)))
    peak=max(x,key=revenue.__getitem__)
    ax.bar(x,revenue,color=["#93bdb8" if i!=peak else orange for i in x],width=.66,label="Net sales")
    ax.plot(x,contribution,color=teal,marker="o",linewidth=2,label="Contribution")
    ax.set_xticks(x,labels,fontsize=9)
    ax.set_ylim(0,max(revenue)*1.16)
    ax.set_ylabel("INR lakh")
    ax.grid(axis="y",color="#e5ecea")
    ax.set_title("Monthly sales and contribution",loc="left",fontweight="bold",pad=12)
    ax.legend(loc="upper left",frameon=False,ncol=2,fontsize=9)
    ax.annotate(f"{revenue[peak]:.2f} lakh",xy=(peak,revenue[peak]),xytext=(peak,revenue[peak]*1.08),ha="center",fontsize=10,weight="bold",color=orange)
    names=[r["channel"] for r in c]
    margins=[float(r["margin_pct"]) for r in c]
    ca.barh(names,margins,color=[teal if n=="Website" else orange if n=="Marketplace" else "#93bdb8" for n in names],height=.52)
    ca.invert_yaxis()
    ca.set_xlim(0,39)
    ca.set_xticks([0,10,20,30],["0%","10%","20%","30%"],fontsize=10)
    ca.grid(axis="x",color="#e5ecea")
    for i,v in enumerate(margins): ca.text(v+.5,i,f"{v:.1f}%",va="center",fontsize=10,weight="bold")
    ca.set_title("Channel contribution margin",loc="left",fontweight="bold",pad=12)
    gap=dict(zip(names,margins))
    observation=f"Key observation: Website margin exceeds Marketplace margin by {gap['Website']-gap['Marketplace']:.1f} points." if gap.get("Website",0)>=gap.get("Marketplace",0) and {"Website","Marketplace"}<=gap.keys() else "Key observation: compare the profitability of each sales channel."
    fig.text(.065,.112,observation,weight="bold",fontsize=13)
    fig.text(.065,.073,"Interpretation: review unit economics, fees and promotions before expanding channel volume.",color=muted,fontsize=11)
    fig.savefig(ROOT/"docs"/"results-preview.png",dpi=130,facecolor=bg)
    plt.close(fig)

if __name__=="__main__": main()
