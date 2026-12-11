import { useState } from "react";
import { money } from "../RevenueChart";
import { monthName, shortMoney } from "./ChartFrame";

export default function MonthlyHeatmap({ data }) {
  const [active, setActive] = useState(null);
  const maximum = Math.max(0, ...data.categories.flatMap(row => row.months));
  const selection = active && data.categories.find(row => row.name === active.name && row.category === active.category);
  const selectedMonth = active ? data.months.indexOf(active.month) : -1;
  const selectedValue = selection && selectedMonth >= 0 ? selection.months[selectedMonth] : null;
  return <>
    <div className="heat-scroll" role="region" aria-label="Monthly sales by category, scroll horizontally for all months" tabIndex={0}>
      <table className="sales-heatmap"><thead><tr><th scope="col">Category</th>
        {data.months.map(month => <th key={month} scope="col">{monthName(month)}</th>)}</tr></thead>
        <tbody>{data.categories.map(row => <tr key={(row.category===null?"group:":"category:")+row.name}>
          <th scope="row">{row.name}</th>
          {row.months.map((value,i) => {
            const month = data.months[i];
            const level = value < 0 ? "negative" : maximum>0 ? Math.ceil(4*value/maximum) : 0;
            return <td key={month}>{value==null ? <span className="heat-missing" aria-label="No invoice lines">—</span> :
              <button className={"heat-cell heat-"+level} aria-pressed={selection===row && selectedMonth===i}
                onClick={() => setActive({name:row.name, category:row.category, month})}
                aria-label={row.name+", "+monthName(month)+", "+money(value)} title={money(value)}>{shortMoney(value)}</button>}</td>;
          })}
        </tr>)}</tbody>
      </table>
    </div>
    <div className="heat-footer"><span className="heat-scale">Lower {[1,2,3,4].map(n=><i aria-hidden="true" key={n} className={"heat-"+n}/>)} Higher</span>
      <span aria-live="polite">{selectedValue!=null ? `${selection.name} · ${monthName(active.month)} · ${money(selectedValue)}` : "Select a cell for its exact value."}</span>
    </div>
  </>;
}
