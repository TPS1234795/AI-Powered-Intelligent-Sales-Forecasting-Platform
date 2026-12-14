import { money, pct } from "../RevenueChart";
import { axis, ChartCard, monthName, shortMoney } from "./ChartFrame";
import TransactionScatter from "./TransactionScatter";
import ChartTour from "./ChartTour";
import MonthlyHeatmap from "./MonthlyHeatmap";

const colorAt = index => `var(--sales-series-${index + 1})`;

function ProductSales({ rows, products, drill }) {
  const top = rows.slice(0, 5);
  const scale = axis(top.map(r => r.revenue));
  const position = value => 100 * (value - scale.low) / (scale.high - scale.low);
  const zero = position(0);
  const names = new Map(products.map(p => [p.sku, p.name]));
  return <ChartCard title="Sales by product" description={rows.length > 5 ? "Top five products ranked by net sales." : "Net sales for each product, highest first."}>
    <div className="product-chart" style={{"--zero":zero+"%"}}>
      <div className="product-axis" aria-hidden="true">{scale.ticks.map(tick => <span key={tick} style={{bottom:position(tick)+"%"}}>{shortMoney(tick)}</span>)}</div>
      <div className="product-columns" style={{"--count":top.length}}>
        <div className="product-guides" aria-hidden="true">{scale.ticks.map(tick => <i key={tick} style={{bottom:position(tick)+"%"}}/>)}</div>
        {top.map((row, i) => {
          const amount = Number(row.revenue);
          const name = names.get(row.name) || row.name;
          return <button className="product-column" key={row.name} onClick={() => drill("sku",row.name)}
            aria-label={name+", "+money(amount)+". View sales records."} title={name+" · "+money(amount)}>
            <span className="product-plot">
              <i style={{bottom:Math.min(zero,position(amount))+"%", height:Math.abs(position(amount)-zero)+"%", background:colorAt(i)}}/>
              <strong className={amount < 0 ? "negative-value" : ""} style={{bottom:position(amount)+"%"}}>{shortMoney(amount)}</strong>
            </span>
            <span className="product-name">{name}</span>
          </button>;
        })}
      </div>
    </div>
  </ChartCard>;
}

function CategoryShare({ rows, total, negative, drill }) {
  const drawable = total > 0 && !negative;
  let offset = 0;
  const segments = drawable ? rows.map((row, i) => {
    const start = offset;
    offset += 100 * row.revenue / total;
    return `${colorAt(i)} ${start}% ${offset}%`;
  }) : [];
  return <ChartCard title="Sales mix by category" description={drawable ? "Share of net sales across product categories." : "Category totals include returns. A percentage mix needs positive net sales and nonnegative categories."}>
    <div className={"category-layout"+(drawable ? "" : " signed-mix")}>
      {drawable && <div className="category-ring" style={{background:segments.length===1?colorAt(0):`conic-gradient(${segments.join(",")})`}} role="img" aria-label={"Category shares of "+money(total)+". Values listed alongside."}>
        <div><strong>{shortMoney(total)}</strong><span>Net sales</span></div>
      </div>}
      <ul className="category-legend">{rows.map((row,i) => <li key={(row.category===null ? "group:" : "category:")+row.name}>
        <span className="series-chip" style={{background:colorAt(i)}}/>
        <div>{row.category != null ? <button onClick={() => drill("category",row.category)}>{row.name}</button> : <span>{row.name}</span>}
          <small title={money(row.revenue)}>{money(row.revenue)}</small></div>
        {drawable && <b>{pct(row.revenue/total)}</b>}
      </li>)}</ul>
    </div>
  </ChartCard>;
}

export function RepresentativeChart({ rows, drill, demo }) {
  const top = rows.slice(0, 5);
  const {low,high} = axis(top.map(row=>row.revenue));
  const position = value => 100*(value-low)/(high-low);
  return <ChartCard title="Sales by representative" description={rows.length>5?"Top five representatives by net sales.":"Representatives ranked by net sales."}>
    {top.length ? <ol className="rep-bars">{top.map((row,i) => <li key={row.name}>
      <button onClick={() => drill("rep",row.name)} aria-label={row.name+", "+money(row.revenue)+". View sales records."}>
        <span className="rep-line"><span className="rep-person">{demo && ["Mira Shah","Asha Iyer","Dev Rao"].includes(row.name) && <i className="rep-photo" aria-hidden="true" style={{backgroundPositionX:(["Mira Shah","Asha Iyer","Dev Rao"].indexOf(row.name)*50)+"%"}}/>}{row.name}</span><strong>{money(row.revenue)}</strong></span>
        <span className="rep-track" aria-hidden="true"><i style={{left:Math.min(position(0),position(row.revenue))+"%",width:Math.abs(position(row.revenue)-position(0))+"%",background:colorAt(i)}}/></span>
        <small>{row.lines} invoice {row.lines===1?"line":"lines"} · {row.profit==null?"Cost unavailable":money(row.profit)+" gross profit"}</small>
      </button>
    </li>)}</ol> : <p className="sg-empty">No sales in this selection.</p>}
  </ChartCard>;
}

export default function SalesBreakdown({ report, products, drill, onRecords, demo, touring, setTouring }) {
  const data = report.charts;
  if (!data) return null;
  if (!report.summary.lines) return <section className="sg-panel"><h2>Sales breakdown</h2>
    <p>No sales match this selection. Review your filters or import transaction history.</p>
    <button className="sg-text" onClick={onRecords}>Open sales records →</button></section>;
  const monthCount=data.months.length;
  return <ChartTour enabled={touring} onToggle={setTouring}>
    <ProductSales rows={report.products} products={products} drill={drill}/>
    <CategoryShare rows={data.categories} total={report.summary.revenue} negative={data.negative_category} drill={drill}/>
    <RepresentativeChart rows={report.reps} drill={drill} demo={demo}/>
    <ChartCard title="Sales vs. gross profit" description="Each dot represents one invoice line with a recorded cost.">
      <TransactionScatter data={data}/>
    </ChartCard>
    <ChartCard className="heatmap-card" title="Monthly sales by category"
      description={`Net sales across ${monthCount} recorded ${monthCount===1?"month":"months"}, ${monthName(data.months[0])} – ${monthName(data.months.at(-1))}.`}>
      <MonthlyHeatmap data={data}/>
    </ChartCard>
  </ChartTour>;
}
