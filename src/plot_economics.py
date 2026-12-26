"""Generate a second executive figure from actual verified SQL totals."""
from pathlib import Path
import csv, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
def main():
    with (ROOT/"outputs/channel_financials.csv").open() as f:
        channels={r["channel"]:r for r in csv.DictReader(f)}
    audit=json.loads((ROOT/"outputs/audit.json").read_text())["summary"]
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,"text.color":"#163a3a","xtick.color":"#526866","ytick.color":"#526866"})
    fig=plt.figure(figsize=(13.2,7.8),facecolor="#f2f6f5")
    fig.text(.06,.94,"MARGIN ATLAS  /  CHANNEL ECONOMICS",color="#168578",weight="bold",fontsize=13)
    fig.text(.06,.867,"The same sale can earn a very different margin",weight="bold",fontsize=25)
    fig.text(.06,.823,"2025 purchase cohorts • SQL-derived results • Synthetic retail case",fontsize=12,color="#526866")
    ax=fig.add_axes([.13,.31,.445,.40],facecolor="white");bx=fig.add_axes([.67,.31,.28,.40],facecolor="white")
    for v in (ax,bx):
        v.spines[["top","right","left","bottom"]].set_visible(False);v.tick_params(length=0);v.set_axisbelow(True)
    names=["Website","Marketplace"]
    details=[]
    for n in names:
        c=channels[n]
        net=int(c["net_sales_paise"])
        details.append([float(c["margin_pct"]),float(c["fee_share_pct"]),100*(int(c["fulfillment_paise"])+int(c["return_handling_paise"]))/net,100*int(c["cogs_paise"])/net])
    cols=["#168578","#BA7044","#D6B577","#B0C3C1"]
    labels=["Contribution","Channel fees","Logistics + returns","COGS"]
    left=[0,0]
    for j,label in enumerate(labels):
        vals=[d[j] for d in details]
        ax.barh(names,vals,left=left,height=.42,label=label,color=cols[j])
        for i,v in enumerate(vals):
            if v>=8:ax.text(left[i]+v/2,i,f"{v:.1f}%",ha="center",va="center",fontsize=10,color="white" if j<2 else "#163a3a",weight="bold")
        left=[left[i]+vals[i] for i in range(2)]
    ax.invert_yaxis();ax.set_xlim(0,100);ax.set_xticks([0,25,50,75,100],["0%","25%","50%","75%","100%"]);ax.grid(axis="x",color="#e5ecea")
    ax.set_title("Where each ₹100 of net sales goes",loc="left",pad=12,weight="bold")
    ax.legend(loc="upper left",bbox_to_anchor=(0,-.11),ncol=2,frameon=False,fontsize=9)
    with (ROOT/"outputs/fee_sensitivity.csv").open() as f:scenarios=list(csv.DictReader(f))
    rates=[float(r["marketplace_fee_reduction_pct"]) for r in scenarios];margins=[float(r["marketplace_contribution_margin_pct"]) for r in scenarios]
    bx.plot(rates,margins,color="#168578",marker="o",lw=3);bx.set_xticks(rates,[f"{r:.0f}%" for r in rates]);bx.set_ylim(min(margins)-.7,max(margins)+.9);bx.grid(axis="y",color="#e5ecea")
    for x,y in zip(rates,margins):bx.annotate(f"{y:.2f}%",(x,y),xytext=(0,12),textcoords="offset points",ha="center",fontsize=9,weight="bold")
    bx.set_ylabel("Contribution margin (%)");bx.set_xlabel("Relative fee cut (illustrative)");bx.set_title("Marketplace margin sensitivity",loc="left",pad=12,weight="bold")
    gap=details[0][0]-details[1][0]
    actual=scenarios[2]
    fig.text(.06,.126,f"{gap:.2f} percentage-point margin gap | 10% fee cut saves ₹{int(actual['fee_savings_paise'])/100:,.0f}",fontsize=16,weight="bold")
    fig.text(.06,.074,"Sensitivity assumes no change to sales volume, pricing, other costs or return behavior; not a forecast.",fontsize=11,color="#526866")
    fig.savefig(ROOT/"docs"/"channel-economics-preview.png",dpi=175,facecolor=fig.get_facecolor());plt.close(fig)
if __name__=="__main__":main()
