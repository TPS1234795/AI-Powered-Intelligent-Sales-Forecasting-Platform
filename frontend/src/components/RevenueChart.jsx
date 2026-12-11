import { useState } from "react";
import { axis, shortMoney, usePlotWidth } from "./charts/ChartFrame";

const currencyFormat = new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR",minimumFractionDigits:0,maximumFractionDigits:2});
export const money = v => v == null ? "Unavailable" : currencyFormat.format(v);
export const compact = v => new Intl.NumberFormat("en-IN",{notation:"compact",maximumFractionDigits:1}).format(v);
export const pct = v => v == null ? "—" : (100*v).toFixed(1)+"%";
export const day = v => v ? new Date(v.slice(0,10)+"T12:00:00").toLocaleDateString("en-IN",{day:"numeric",month:"short",year:"numeric"}) : "—";

export default function RevenueChart({history,points=[],metric="revenue"}) {
  if (!history.length && !points.length)
    return <p className="sg-empty">Import historical sales to plot actual results.</p>;
  return <RevenuePlot history={history} points={points} metric={metric}/>;
}

function RevenuePlot({history,points,metric}) {
  const [ref,width]=usePlotWidth();
  const [cursor,setCursor]=useState(null);
  const data=[...history,...points];
  const cash=["revenue","profit"].includes(metric);
  const fmt=cash?money:n=>Number(n).toLocaleString("en-IN");
  const selected=Math.min(cursor??Math.max(0,history.length-1),data.length-1);
  const scale=axis(data.map(d=>d.value));
  const left=59,right=width-10,bottom=168;
  const x=i=>left+(right-left)*i/Math.max(1,data.length-1);
  const y=v=>bottom-140*(v-scale.low)/(scale.high-scale.low);
  const line=(rows,offset)=>rows.map((d,i)=>(i?"L":"M")+x(i+offset)+","+y(d.value)).join(" ");
  const last=history.length-1;
  return <div ref={ref} className="sg-chart"><div className="sg-chart-detail">{data[selected].week} <b>{fmt(data[selected].value)}</b> · {selected>last?"Forecast":"Actual"}</div>
  <svg role="img" aria-label={metric+" over time. Use the period slider for individual values."} viewBox={"0 0 "+width+" 198"}>
    {scale.ticks.map(t=><g key={t}><line x1={left} x2={right} y1={y(t)} y2={y(t)} className="sg-gridline"/><text x={left-7} y={y(t)+4} textAnchor="end">{cash?shortMoney(t):compact(t)}</text></g>)}
    {history.length>0&&<><path className="sg-area" d={line(history,0)+" L"+x(last)+","+y(0)+" L"+left+","+y(0)+" Z"}/><path className="sg-actual" d={line(history,0)}/></>}
    {points.length>0&&<>{last>=0&&<line x1={x(last)} x2={x(last)} y1="12" y2={bottom} className="sg-boundary"/>}<path className="sg-future" d={last>=0?line([history[last],...points],last):line(points,0)}/></>}
    <circle cx={x(selected)} cy={y(data[selected].value)} r="5" className="sg-dot"/>
    <text x={left} y="190">{data[0].week}</text>{data.length>1&&<text x={right} y="190" textAnchor="end">{data.at(-1).week}</text>}
  </svg><label className="sg-range">Inspect period<input type="range" min="0" max={data.length-1} value={selected} onChange={e=>setCursor(Number(e.target.value))}/></label></div>;
}
