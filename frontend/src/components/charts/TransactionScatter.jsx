import { useState } from "react";
import { money, day } from "../RevenueChart";
import { axis, shortMoney, usePlotWidth } from "./ChartFrame";

export default function TransactionScatter({ data }) {
  const [ref, width] = usePlotWidth();
  const [id, setId] = useState(null);
  const points = data.points;
  const selected = points.find(p => p.id === id) || points.at(-1);
  const xAxis = axis(points.map(p => p.revenue), width < 380 ? 3 : 4);
  const yAxis = axis(points.map(p => p.profit), 3);
  const left = 55, right = width - 32, top = 22, bottom = 170;
  const x = value => left+(value-xAxis.low)/(xAxis.high-xAxis.low)*(right-left);
  const y = value => bottom-(value-yAxis.low)/(yAxis.high-yAxis.low)*(bottom-top);
  return <div ref={ref} className="scatter-body">
    {selected ? <>
      <div className="scatter-y">Gross profit (₹)</div>
      <svg viewBox={`0 0 ${width} 200`} role="img" aria-label="Gross profit against net sales. Use the invoice selector to inspect every plotted point.">
        {yAxis.ticks.map(tick => <g key={tick}>
          <line x1={left} x2={right} y1={y(tick)} y2={y(tick)} className="plot-grid"/>
          <text x={left-8} y={y(tick)+4} textAnchor="end">{shortMoney(tick)}</text>
        </g>)}
        {xAxis.ticks.map(tick => <g key={tick}>
          <line x1={x(tick)} x2={x(tick)} y1={top} y2={bottom} className="plot-grid"/>
          <text x={x(tick)} y={bottom+21} textAnchor="middle">{shortMoney(tick)}</text>
        </g>)}
        <line className="plot-zero" x1={left} x2={right} y1={y(0)} y2={y(0)}/>
        <line className="plot-zero" x1={x(0)} x2={x(0)} y1={top} y2={bottom}/>
        {points.map(point => <circle key={point.id} className="scatter-point" cx={x(point.revenue)} cy={y(point.profit)} r="4.5"
          onClick={() => setId(point.id)}>
          <title>{point.reference} · {money(point.revenue)} sales · {money(point.profit)} profit</title>
        </circle>)}
        <circle className="scatter-selected" cx={x(selected.revenue)} cy={y(selected.profit)} r="7"/>
      </svg>
      <div className="scatter-x">Net sales (₹)</div>
      <label className="point-picker">Inspect invoice line
        <select value={selected.id} onChange={e => setId(Number(e.target.value))}>
          {points.map(p => <option key={p.id} value={p.id}>{p.reference} · {p.product}</option>)}
        </select>
      </label>
      <div className="point-readout" aria-live="polite"><b>{money(selected.revenue)}</b> sales · <b>{money(selected.profit)}</b> profit · {day(selected.date)}</div>
    </> : <p className="sg-empty">Add transaction costs to compare sales and gross profit.</p>}
    {(data.costed_lines > points.length || data.missing_cost_lines > 0) && <p className="figure-note">
      {data.costed_lines > points.length && `${points.length} of ${data.costed_lines} costed lines sampled across the sales range. `}
      {data.missing_cost_lines > 0 && `${data.missing_cost_lines} ${data.missing_cost_lines===1?"line lacks":"lines lack"} a recorded cost.`}
    </p>}
  </div>;
}
