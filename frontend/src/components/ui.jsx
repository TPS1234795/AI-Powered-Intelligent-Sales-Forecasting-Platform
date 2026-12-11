import { useEffect, useState } from "react";

const iconPaths = {
  phone: <><rect x="6" y="2" width="12" height="20" rx="2.6"/><path d="M11 18h2"/></>,
  wave: <path d="M2 11v2m4-6v10m4-15v20m4-17v14m4-11v8m4-5v2"/>,
  plug: <><path d="m9 7 8 8m-6-6 4-4m-1 7 4-4M8 8l-3 3a5 5 0 0 0 7 7l3-3M6 18l-3 3"/></>,
  file: <><path d="M6 3h8l4 4v14H6zM14 3v5h4M9 12h6m-6 4h6"/></>,
  stack: <><path d="m3 8 9-5 9 5-9 5zM3 12l9 5 9-5M3 16l9 5 9-5"/></>,
  sync: <><path d="M3 11a9 9 0 0 1 15-6l3 3M21 3v5h-5M21 13A9 9 0 0 1 6 19l-3-3m0 5v-5h5"/></>,
  list: <><path d="M8 6h12M8 12h12M8 18h12"/><circle cx="4" cy="6" r=".6"/><circle cx="4" cy="12" r=".6"/><circle cx="4" cy="18" r=".6"/></>,
  grid: <><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></>,
  users: <><path d="M16 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="10" cy="7" r="4"/><path d="M20 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/></>,
  mail: <><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></>,
  radar: <><circle cx="12" cy="12" r="9"/><path d="M12 3v9l6 6M8 12h4"/></>,
  chart: <><path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-5 5"/></>,
  settings: <><circle cx="12" cy="12" r="3"/><path d="m19.4 15 .1.1a1.7 1.7 0 0 1-2.4 2.4l-.1-.1a1.7 1.7 0 0 0-2.9 1.2v.2a1.7 1.7 0 0 1-3.4 0v-.2a1.7 1.7 0 0 0-2.9-1.2l-.1.1a1.7 1.7 0 0 1-2.4-2.4l.1-.1a1.7 1.7 0 0 0-1.2-2.9H4a1.7 1.7 0 0 1 0-3.4h.2a1.7 1.7 0 0 0 1.2-2.9l-.1-.1a1.7 1.7 0 0 1 2.4-2.4l.1.1a1.7 1.7 0 0 0 2.9-1.2V2a1.7 1.7 0 0 1 3.4 0v.2a1.7 1.7 0 0 0 2.9 1.2l.1-.1a1.7 1.7 0 0 1 2.4 2.4l-.1.1a1.7 1.7 0 0 0 1.2 2.9h.2a1.7 1.7 0 0 1 0 3.4h-.2a1.7 1.7 0 0 0-1.2 2.9Z"/></>,
  search: <><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></>,
  bell: <><path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9"/><path d="M10 21h4"/></>,
  plus: <><path d="M12 5v14M5 12h14"/></>,
  arrow: <><path d="M7 17 17 7M7 7h10v10"/></>,
  chevron: <path d="m9 18 6-6-6-6"/>,
  sun: <><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42M2 12h2m16 0h2M4.93 19.07l1.42-1.42m11.3-11.3 1.42-1.42"/></>,
  moon: <path d="M20.9 13A9 9 0 0 1 11 3.1 9 9 0 1 0 20.9 13Z"/>,
  monitor: <><rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8m-4-4v4"/></>,
  spark: <><path d="m12 3 1.9 5.8L20 11l-6.1 2.2L12 19l-2-5.8L4 11l6-2.2L12 3Z"/><path d="m19 14 1 2.5 2.5 1-2.5 1L19 21l-1-2.5-2.5-1 2.5-1 1-2.5Z"/></>,
  more: <><circle cx="5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/></>,
  close: <><path d="m18 6-12 12M6 6l12 12"/></>,
  check: <path d="m5 12 4 4L19 6"/>,
  clock: <><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></>,
  upload: <><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m17 8-5-5-5 5m5-5v12"/></>,
  copy: <><rect x="8" y="8" width="13" height="13" rx="2"/><path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"/></>,
};

export function Icon({ name, size = 18, ...props }) { return <svg aria-hidden="true" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" {...props}>{iconPaths[name] || iconPaths.spark}</svg>; }

export function KpiCard({ label, value, detail, icon, trend }) { return <article className="kpi-card"><div className="kpi-top"><span>{label}</span><span className="kpi-icon"><Icon name={icon} size={17}/></span></div><div className="kpi-value">{value ?? "—"}</div><div className="kpi-bottom"><span>{detail}</span>{trend && <b>{trend}</b>}</div></article>; }

export function ScoreBadge({ score, priority }) { if (score == null) return <span className="score-badge unscored">Unscored</span>; const band = priority?.toLowerCase() || (score >= 75 ? "hot" : score >= 50 ? "warm" : "cold"); return <span className={`score-badge ${band}`}><i/>{score}<small>/100</small></span>; }

export function ScoreRing({ score = 0, label = "Lead score" }) { const r=43, c=2*Math.PI*r; return <div className="score-ring"><svg viewBox="0 0 100 100" role="img" aria-label={`${label}: ${score} out of 100`}><circle cx="50" cy="50" r={r} className="ring-track"/><circle cx="50" cy="50" r={r} className="ring-value" strokeDasharray={c} strokeDashoffset={c*(1-score/100)} transform="rotate(-90 50 50)"/><text x="50" y="48" textAnchor="middle" className="ring-score">{score}</text><text x="50" y="63" textAnchor="middle" className="ring-label">OUT OF 100</text></svg></div>; }

export function ContributionChart({ drivers = [], factors = [] }) { const rows = drivers.length ? drivers.map((d) => ({ label:d.label, value:Number(d.impact), origin:"Model" })) : factors.map((f) => ({ label:f.label, value:Number(f.points), origin:"Rule" })); const max=Math.max(1,...rows.map((r)=>Math.abs(r.value))); if(!rows.length) return <EmptyState title="No score contributions yet" detail="Analyze this lead to see which factors affected its score."/>; return <div className="contribution-chart"><p className="muted">Score Contribution Analysis · {drivers.length ? "Model log-odds drivers" : "Rule-based factors"}</p>{rows.map((row,i)=><div className="contribution-row" key={`${row.label}-${i}`} title={`${row.label}: ${row.value>0?"raises":"lowers"} score (${row.value.toFixed(2)})`}><span>{row.label}</span><div className="contribution-track"><i className={row.value<0?"negative":"positive"} style={{width:`${Math.max(7,Math.abs(row.value)/max*100)}%`}}/></div><b className={row.value<0?"negative-text":"positive-text"}>{row.value>0?"+":"−"}{Math.abs(row.value).toFixed(2)}</b></div>)}</div>; }

export function EventCard({ event, onUse }) { return <article className="event-card"><div className={`event-type-icon ${event.type.toLowerCase().replace(/\s/g,"-")}`}>{event.icon}</div><div className="event-content"><div className="event-card-top"><span className="event-type-label">{event.type}</span><span className="verification-tag">Unverified</span></div><strong>{event.company}</strong><p>{event.text}</p><div className="event-metadata"><span>{event.source}</span><span>·</span><span>Undated</span><span>·</span><span>{event.priority||"Unscored"} account</span></div></div>{onUse&&<button className="event-use" onClick={()=>onUse(event)} aria-label={`Use ${event.type} signal for ${event.company} outreach`}>Use in outreach <Icon name="arrow" size={13}/></button>}</article>; }

export function EmptyState({ title, detail, action }) { return <div className="empty-state"><span className="empty-icon"><Icon name="spark"/></span><strong>{title}</strong>{detail&&<p>{detail}</p>}{action}</div>; }
export function ErrorState({ message, retry }) { return <div className="error-state" role="alert"><strong>We couldn’t load this view</strong><p>{message}</p><button className="button secondary" onClick={retry}>Try again</button></div>; }
export function Skeleton({ rows=4 }) { return <div className="skeleton-list" aria-label="Loading">{Array.from({length:rows},(_,i)=><i key={i}/>)}</div>; }

export function ThemeToggle({ theme, onChange }) { return <div className="theme-toggle" role="group" aria-label="Color theme">{[["light","sun","Light"],["dark","moon","Dark"],["system","monitor","System"]].map(([value,icon,label])=><button key={value} className={theme===value?"selected":""} onClick={()=>onChange(value)} aria-pressed={theme===value} title={`${label} theme`}><Icon name={icon} size={15}/><span>{label}</span></button>)}</div>; }

export function Toast({ toast, onClose }) { useEffect(()=>{if(!toast)return;const t=setTimeout(onClose,3600);return()=>clearTimeout(t)},[toast,onClose]); if(!toast)return null;return <div className={`toast ${toast.kind||"success"}`} role="status"><Icon name={toast.kind==="error"?"close":"check"} size={16}/>{toast.message}<button onClick={onClose} aria-label="Dismiss notification"><Icon name="close" size={14}/></button></div>; }

export function useTheme() { const [theme,setTheme]=useState(()=>localStorage.getItem("salesgenie-theme")||"system");useEffect(()=>{localStorage.setItem("salesgenie-theme",theme);const system=window.matchMedia("(prefers-color-scheme: dark)");const apply=()=>document.documentElement.dataset.theme=theme==="system"?(system.matches?"dark":"light"):theme;apply();system.addEventListener?.("change",apply);return()=>system.removeEventListener?.("change",apply)},[theme]);return [theme,setTheme]; }
