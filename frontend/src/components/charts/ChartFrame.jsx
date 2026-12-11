import { useEffect, useRef, useState } from "react";

const compactINR = new Intl.NumberFormat("en-IN", {
  style: "currency", currency: "INR", notation: "compact", maximumFractionDigits: 1,
});
export const shortMoney = value => compactINR.format(value);
export const monthName = month => new Date(month + "-01T12:00:00").toLocaleDateString("en-IN", {
  month: "short", year: "numeric",
});

export function ChartCard({ title, description, children, className = "" }) {
  return <section className={"sg-panel sales-figure " + className}>
    <header className="figure-heading"><h2>{title}</h2><p>{description}</p></header>
    {children}
  </section>;
}

export function usePlotWidth() {
  const ref = useRef(null);
  const [width, setWidth] = useState(480);
  useEffect(() => {
    const element = ref.current;
    if (!element) return;
    const measure = () => setWidth(Math.max(200, Math.round(element.getBoundingClientRect().width)));
    measure();
    const observer = new ResizeObserver(measure);
    observer.observe(element);
    return () => observer.disconnect();
  }, []);
  return [ref, width];
}

export function axis(values, divisions = 4) {
  let low = 0, high = 0;
  for (const value of values) {
    low = Math.min(low, value);
    high = Math.max(high, value);
  }
  const raw = (high - low || 1) / divisions;
  const magnitude = 10 ** Math.floor(Math.log10(raw));
  const step = ([1, 2, 2.5, 5, 10].find(n => n >= raw / magnitude) || 10) * magnitude;
  const first = Math.floor(low / step);
  const last = Math.max(first + 1, Math.ceil(high / step));
  return { low: first * step, high: last * step, ticks: Array.from({length:last-first+1}, (_, i) => (first+i)*step) };
}
