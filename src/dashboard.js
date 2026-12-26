"use strict";
const moneyKeys = ["units","returned_units","gross_sales_paise","discount_paise","refund_paise","net_sales_paise","cogs_paise","gross_profit_paise","fees_paise","fulfillment_paise","return_handling_paise","contribution_paise"];
function summarize(rows) {
  const totals=Object.fromEntries(moneyKeys.map(k=>[k,0])), ids=new Set();
  for(const row of rows){ for(const k of moneyKeys)totals[k]+=row[k];ids.add(row.order_id);}
  const ratio=(a,b)=>b===0?null:a/b;
  return {...totals,orders:ids.size,margin:ratio(totals.contribution_paise,totals.net_sales_paise),returnRate:ratio(totals.returned_units,totals.units),aov:ratio(totals.net_sales_paise,ids.size)};
}
function filterFacts(rows,filters) {
  if(filters.from>filters.to) return [];
  return rows.filter(row=>row.month>=filters.from && row.month<=filters.to &&
    ["region","channel","category"].every(k=>filters[k]==="All"||row[k]===filters[k]));
}
function grouped(rows,key) {
  const map=new Map();
  for(const row of rows){if(!map.has(row[key]))map.set(row[key],[]); map.get(row[key]).push(row);}
  return Array.from(map,([name,items])=>({name,...summarize(items)}));
}
function monthlyCSV(rows) {
  const keys=["orders","units","returned_units","gross_sales_paise","net_sales_paise","contribution_paise","margin","returnRate"];
  return ["month,"+keys.join(","),...grouped(rows,"month").sort((a,b)=>a.name.localeCompare(b.name)).map(x=>[x.name,...keys.map(k=>x[k]??"")].join(","))].join("\n")+"\n";
}
function financialDetails(rows) {
  const t=summarize(rows);
  const ratio=(a,b)=>b===0?null:a/b;
  const losses=rows.filter(r=>r.contribution_paise<0);
  return {...t, grossMargin:ratio(t.gross_profit_paise,t.net_sales_paise),
    feeShare:ratio(t.fees_paise,t.net_sales_paise),
    logisticsShare:ratio(t.fulfillment_paise+t.return_handling_paise,t.net_sales_paise),
    discountRate:ratio(t.discount_paise,t.gross_sales_paise),
    negativeLines:losses.length,negativeLoss:-losses.reduce((a,r)=>a+r.contribution_paise,0)};
}
function feeScenario(rows,rate){
  const t=summarize(rows);
  const savings=Math.round(rows.filter(r=>r.channel==="Marketplace").reduce((s,r)=>s+r.fees_paise,0)*rate/100);
  return {savings,contribution:t.contribution_paise+savings,margin:t.net_sales_paise?(t.contribution_paise+savings)/t.net_sales_paise:null};
}
if(typeof module!=="undefined")module.exports={summarize,filterFacts,grouped,monthlyCSV,financialDetails,feeScenario};
if(typeof document!=="undefined"){
  const payload=JSON.parse(document.getElementById("dataset").textContent), data=payload.facts, get=id=>document.getElementById(id);
  const fmtNum=new Intl.NumberFormat("en-IN",{maximumFractionDigits:0});
  const fmtMoney=n=>n==null?"—":(n<0?"−":"")+"₹"+fmtNum.format(Math.abs(n)/100);
  const fmtPct=n=>n==null?"—":(n*100).toFixed(1)+"%";
  function set(id,value){get(id).textContent=value;}
  function unique(k){return Array.from(new Set(data.map(x=>x[k]))).sort();}
  const months=unique("month");
  function opt(id,values,initial){const el=get(id);for(const v of values){const o=document.createElement("option");o.value=v;o.textContent=v;el.append(o);}el.value=initial;}
  opt("from",months,months[0]);opt("to",months,months.at(-1));
  for(const id of ["region","channel","category"])opt(id,["All",...unique(id)],"All");
  function readFilters(){return Object.fromEntries(["from","to","region","channel","category"].map(k=>[k,get(k).value]));}
  function table(id,entries,columns){
    const body=get(id).querySelector("tbody");body.replaceChildren();
    for(const item of entries){const tr=document.createElement("tr");for(const col of columns){const td=document.createElement("td");td.textContent=col(item);tr.append(td);}body.append(tr);}
    if(!entries.length){const tr=document.createElement("tr"),td=document.createElement("td");td.colSpan=columns.length;td.textContent="No matching rows";tr.append(td);body.append(tr);}
  }
  function barList(id,entries,format,type,max){
    const el=get(id);el.replaceChildren();
    if(!entries.length){const p=document.createElement("p");p.className="empty";p.textContent="No matching data";el.append(p);return}
    for(const [label,val] of entries){
      const row=document.createElement("div"),lab=document.createElement("div"),a=document.createElement("strong"),b=document.createElement("span"),track=document.createElement("div"),fill=document.createElement("div");
      row.className="bar-row";lab.className="bar-labels";a.textContent=label;b.textContent=format(val);lab.append(a,b);track.className="bar-track";
      fill.className="bar-fill "+type;fill.style.width=(max ? Math.min(100,100*Math.abs(val)/max):0)+"%";if(val<0)fill.style.background="#b94c48";
      track.append(fill);row.append(lab,track);el.append(row);
    }
  }
  function svgEl(name,attrs,text){
    const e=document.createElementNS("http://www.w3.org/2000/svg",name);for(const k in attrs)e.setAttribute(k,attrs[k]);if(text!==undefined)e.textContent=text;return e;
  }
  function chart(rows,filters){
    const svg=get("trend");svg.replaceChildren();const monthly=new Map(grouped(rows,"month").map(x=>[x.name,x]));
    const shown=months.filter(m=>m>=filters.from&&m<=filters.to);
    if(!rows.length){svg.append(svgEl("text",{x:270,y:110,"text-anchor":"middle",fill:"#607086","font-size":12},"No matching data"));return}
    const x0=48,x1=528,y0=14,y1=190;
    const values=shown.flatMap(m=>[monthly.get(m)?.net_sales_paise??0,monthly.get(m)?.contribution_paise??0]);
    const unit=10000000; // one lakh INR in paise
    const step=Math.max(unit, Math.ceil(Math.max(...values)/4/unit)*unit);
    const hi=step*4,lo=Math.min(0,Math.floor(Math.min(...values)/step)*step);
    const sy=v=>y1-(v-lo)/(hi-lo)*(y1-y0);
    for(let v=lo;v<=hi;v+=step){const y=sy(v);svg.append(svgEl("line",{x1:x0,y1:y,x2:x1,y2:y,stroke:"#dfe6eb","stroke-dasharray":"3 4"}),svgEl("text",{x:x0-8,y:y+4,fill:"#607086","font-size":10,"text-anchor":"end"},(v/unit).toFixed(0)));}
    const gap=(x1-x0)/shown.length,bw=Math.min(20,gap*.36);
    shown.forEach((m,i)=>{
      const x=x0+gap*(i+.5),v=monthly.get(m)||{};
      for(const [key,offset,color] of [["net_sales_paise",-bw-1,"#6aa2b5"],["contribution_paise",1,"#176d5e"]]){
        const n=v[key]??0,r=svgEl("rect",{x:x+offset,y:Math.min(sy(0),sy(n)),width:bw,height:Math.abs(sy(n)-sy(0)),fill:color,rx:2});
        r.append(svgEl("title",{},m+" "+key.replace("_paise","").replaceAll("_"," ")+": "+fmtMoney(n)));svg.append(r);
      }
      svg.append(svgEl("text",{x,y:207,"text-anchor":"middle",fill:"#607086","font-size":10},new Date(m+"-02T12:00:00Z").toLocaleDateString("en-US",{month:"short",timeZone:"UTC"})));
    });
  }
  function redraw(){
    
    const filters=readFilters(), rows=filterFacts(data,filters), t=summarize(rows);
    set("status",filters.from>filters.to?"Invalid month range: select a start before the end.":fmtNum.format(rows.length)+" sales lines • "+fmtNum.format(t.orders)+" completed orders • "+filters.from+" to "+filters.to);
    set("net",fmtMoney(t.net_sales_paise));set("contribution",fmtMoney(t.contribution_paise));set("margin",fmtPct(t.margin));set("returns",fmtPct(t.returnRate));
    set("returnCount",fmtNum.format(t.returned_units)+" of "+fmtNum.format(t.units)+" units");set("orders",fmtNum.format(t.orders));set("aov",fmtMoney(t.aov));set("grossProfit",fmtMoney(t.gross_profit_paise));set("loss",fmtMoney(t.discount_paise+t.refund_paise));
    chart(rows,filters);
    let categories=grouped(rows,"category").sort((a,b)=>b.contribution_paise-a.contribution_paise);
    barList("categories",categories.map(x=>[x.name,x.contribution_paise]),fmtMoney,"",Math.max(0,...categories.map(x=>Math.abs(x.contribution_paise))));
    let ch=grouped(rows,"channel").sort((a,b)=>b.net_sales_paise-a.net_sales_paise);
    table("channels",ch,[x=>x.name,x=>fmtMoney(x.net_sales_paise),x=>fmtMoney(x.contribution_paise),x=>fmtPct(x.margin),x=>fmtPct(x.returnRate)]);
    const details=financialDetails(rows);
    const channelDetails=ch.map(x=>({name:x.name,...financialDetails(rows.filter(r=>r.channel===x.name))}));
    table("economics",channelDetails,[x=>x.name,x=>fmtPct(x.grossMargin),x=>fmtPct(x.discountRate),x=>fmtPct(x.feeShare),x=>fmtPct(x.logisticsShare),x=>fmtPct(x.margin)]);
    set("negativeLines",fmtNum.format(details.negativeLines));
    set("negativeLoss",fmtMoney(details.negativeLoss));
    const rate=Number(get("feeRate").value),scenario=feeScenario(rows,rate);
    set("feeRateLabel",rate+"%");
    set("scenarioSavings",fmtMoney(scenario.savings));
    set("scenarioContribution",fmtMoney(scenario.contribution));
    set("scenarioMargin",fmtPct(scenario.margin));
    const eligibleIds=new Set(rows.map(r=>r.line_id)),reasons=new Map();
    for(const r of payload.returns){if(eligibleIds.has(r.line_id))reasons.set(r.reason,(reasons.get(r.reason)||0)+r.quantity);}
    const causes=Array.from(reasons.entries()).sort((a,b)=>b[1]-a[1]);
    barList("reasons",causes,x=>fmtNum.format(x)+" units","return",Math.max(0,...causes.map(x=>x[1])));
    table("products",grouped(rows,"product_name").sort((a,b)=>b.contribution_paise-a.contribution_paise).slice(0,5),[x=>x.name,x=>fmtMoney(x.contribution_paise),x=>fmtPct(x.margin)]);
    const bridge=get("bridge");bridge.replaceChildren();
    for(const [label,k,sign] of [["Gross sales","gross_sales_paise",1],["Discounts","discount_paise",-1],["Refunds","refund_paise",-1],["Net sales","net_sales_paise",1],["Recognized COGS","cogs_paise",-1],["Channel fees","fees_paise",-1],["Outbound logistics","fulfillment_paise",-1],["Return handling","return_handling_paise",-1],["Contribution","contribution_paise",1]]){
      const div=document.createElement("div"),span=document.createElement("span"),strong=document.createElement("strong");span.textContent=label;strong.textContent=fmtMoney(sign*t[k]);div.append(span,strong);bridge.append(div);
    }
    if(categories.length){const highest=categories[0];const scopedMargin=ch.filter(x=>x.margin!==null).sort((a,b)=>a.margin-b.margin);
      set("insight","Focus area: "+highest.name+" contributes "+fmtMoney(highest.contribution_paise)+". "+(scopedMargin.length>1?scopedMargin[0].name+" has the lowest contribution margin ("+fmtPct(scopedMargin[0].margin)+"); review pricing, fees and returns before increasing volume.":""));
    }else set("insight","Choose a combination with completed sales to see an interpretation.");
    return rows;
  }
  for(const id of ["from","to","region","channel","category"])get(id).addEventListener("change",redraw);
  get("feeRate").addEventListener("input",redraw);
  get("reset").addEventListener("click",()=>{get("feeRate").value="10";get("from").value=months[0];get("to").value=months.at(-1);for(const id of ["region","channel","category"])get(id).value="All";redraw();});
  get("export").addEventListener("click",()=>{const csv=monthlyCSV(filterFacts(data,readFilters()));const url=URL.createObjectURL(new Blob([csv],{type:"text/csv"}));const a=document.createElement("a");a.href=url;a.download="margin_atlas_monthly.csv";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
  set("audit",Object.keys(payload.audit.checks).length+" build-time data checks passed, including independent SQL/Python reconciliation. "+payload.audit.summary.cancelled_orders+" cancelled orders excluded. Export uses integer paise and decimal ratio fields.");
  redraw();
}
