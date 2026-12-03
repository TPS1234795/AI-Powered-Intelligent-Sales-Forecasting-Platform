import { useEffect, useState } from "react";
import { api } from "../api";
import { Icon } from "../components/ui";
import { parseCsv } from "../services/csv";
import { dateLabel, Modal, Notice, useResource } from "./WorkspaceUI";

const providers = {
  hubspot: { name: "HubSpot", mark: "H", detail: "Contact sync and CRM exports" },
  salesforce: { name: "Salesforce", mark: "sf", detail: "Import a contact export" },
  zoho: { name: "Zoho CRM", mark: "Z", detail: "Connector planned" },
};
const fields = ["external_id","company_name","contact_name","contact_title","email","phone","industry","website","notes","lead_status"];
const aliases = {
  external_id:["record id","contact id","id"], company_name:["company name","company","account name"],
  contact_name:["contact name","full name","name"], contact_title:["job title","title"],
};

function normalizeExport(text, stages) {
  const rows = parseCsv(text.replace(/^\uFEFF/,""));
  if (!rows.length) throw new Error("The CSV contains no contacts.");
  const ids = new Set();
  return rows.map((row,i)=>{
    const result = {};
    for (const field of fields) {
      const header = [field,...(aliases[field] || [])].find(k=>row[k]);
      if (header) result[field]=row[header];
    }
    if (!result.contact_name) {
      const name = [row["first name"],row["last name"]].filter(Boolean).join(" ");
      if (name) result.contact_name=name;
    }
    if (!result.external_id || !result.company_name) throw new Error(`Row ${i+2} needs an external ID and company name.`);
    if (ids.has(result.external_id)) throw new Error(`Row ${i+2} repeats a contact ID.`);
    ids.add(result.external_id);
    if (result.lead_status && !stages.includes(result.lead_status)) throw new Error(`Row ${i+2} has an unknown sales stage.`);
    return result;
  });
}

function SyncDialog({ platform, contact, configured, stages, onClose, onCommit }) {
  const [records, setRecords] = useState(null);
  const [next,setNext] = useState(null);
  const [skipped,setSkipped] = useState(0);
  const [busy,setBusy] = useState("");
  const [error,setError] = useState("");
  const [receipt,setReceipt] = useState(null);
  const [source,setSource] = useState("");
  const hubspot = platform==="hubspot";

  async function fetchPage(cursor) {
    setError(""); setBusy("Reading HubSpot contacts…");
    try {
      const params = contact ? {external_id:contact.external_id} : cursor ? {after:cursor} : {};
      const data=await api.hubspotContacts(params);
      setRecords(data.records);setSkipped(data.skipped);setNext(data.next);setReceipt(null);setSource("HubSpot");
    } catch(e) { setError(e.message); } finally {setBusy("");}
  }

  async function readExport(file) {
    if (!file) return;
    setError("");setRecords(null);setReceipt(null);setNext(null);setSkipped(0);
    setBusy("Reading export…");
    try {
      if (file.size>4*1024*1024) throw new Error("Choose a CSV smaller than 4 MiB.");
      const imported=normalizeExport(await file.text(),stages);
      if (contact && (imported.length!==1 || imported[0].external_id!==contact.external_id))
        throw new Error("To sync this lead, choose a single row with its matching CRM ID.");
      setRecords(imported);setSource(file.name);
    } catch(e) {setError(e.message);} finally {setBusy("");}
  }

  async function commit() {
    setBusy("Syncing contacts…");setError("");
    try {
      const result=await api.syncContacts(platform,records);
      setReceipt(result);setRecords(null);onCommit();
    } catch(e) {setError(e.message);} finally {setBusy("");}
  }

  return <Modal title={`${providers[platform]?.name || platform} contact sync`} busy={Boolean(busy)} onClose={onClose}>
    {receipt ? <div className="m3-receipt" role="status"><Icon name="check"/><h3>Sync complete</h3>
      <p>{receipt.records_created} created · {receipt.records_updated} updated</p></div> : <>
      {hubspot && !records && <div className="m3-connect">
        <h3>HubSpot connection</h3>
        <p>{configured?"Read contacts from the configured workspace account.":"Your administrator can enable contact access with a server-side HubSpot private app token. You can also sync a CSV export."}</p>
        {configured && <button className="m3-btn" disabled={Boolean(busy)} onClick={()=>fetchPage(null)}><Icon name="plug" size={16}/>Connect and preview</button>}
      </div>}
      {!records && <label className="m3-file"><Icon name="upload"/>Choose a CRM export
        <small>CSV · required columns: external_id and company_name</small>
        <input type="file" disabled={Boolean(busy)} accept=".csv,text/csv" onChange={e=>readExport(e.target.files[0])}/></label>}
      {records && <div><h3>Review {records.length} contacts</h3><p className="m3-help">{source}{skipped>0 && ` · ${skipped} skipped without a company name`}</p>
        <ul className="m3-review">{records.slice(0,6).map(r=><li key={r.external_id}><b>{r.company_name}</b><span>{r.contact_name || r.email || r.external_id}</span></li>)}</ul>
        {records.length>6 && <p className="m3-help">Showing 6 of {records.length} contacts.</p>}
        <p className="m3-help">Matching CRM IDs or email addresses update existing leads. New contacts create leads.</p>
      </div>}
    </>}
    {error && <Notice>{error}</Notice>}
    {busy && <p className="m3-busy" role="status">{busy}</p>}
    <div className="m3-form-end"><button className="m3-btn" disabled={Boolean(busy)} onClick={onClose}>{receipt?"Done":"Cancel"}</button>
      {records?.length>0 && <button className="m3-btn primary" disabled={Boolean(busy)} onClick={commit}><Icon name="sync" size={16}/>Sync {records.length} {records.length===1?"contact":"contacts"}</button>}
      {next && (receipt || records?.length===0) && <button className="m3-btn primary" disabled={Boolean(busy)} onClick={()=>fetchPage(next)}>Preview next page</button>}
    </div>
  </Modal>;
}

export default function Integrations({ onRefresh, stages, requested, clearRequest }) {
  const logs=useResource(api.crmLogs), capabilities=useResource(api.capabilities);
  const [dialog,setDialog]=useState(requested || null);
  const [filter,setFilter]=useState("");
  const rows=(logs.data || []).filter(l=>!filter || l.crm_platform===filter);
  useEffect(()=>{if (requested) clearRequest();},[requested,clearRequest]);
  const latest=logs.data?.[0];
  return <section className="m3 m3-page"><div className="m3-heading"><div><h1>CRM integrations</h1>
    <p>Bring account contacts into your lead workspace.</p></div></div>
    <div className="m3-cover m3-crm-cover"><div className="m3-routing-art" aria-hidden="true">
      <i/><i/><i/><span><Icon name="plug" size={36}/></span></div>
      <div className="m3-cover-copy"><span className="m3-cap"><Icon name="sync" size={16}/>Contact synchronization</span><h2>Connection center</h2>
      <p>{latest ? `Last sync · ${providers[latest.crm_platform]?.name || latest.crm_platform} · ${dateLabel(latest.created_at)}` : "Review contact changes before they reach your pipeline."}</p></div></div>
    {capabilities.error && <Notice retry={capabilities.reload}>Connection settings are unavailable. {capabilities.error}</Notice>}
    <div className="m3-providers">{Object.entries(providers).map(([key,p])=><article className="m3-panel m3-provider" key={key}>
      <div className="m3-split"><span aria-hidden="true" className={`m3-provider-mark ${key}`}>{p.mark}</span>
        <span className="m3-tag">{key==="zoho"?"Planned":key==="salesforce"?"File import":capabilities.data?.hubspot_configured?"Configured":"File import"}</span></div>
      <h2>{p.name}</h2><p>{p.detail}</p>
      {key!=="zoho" && <button className="m3-btn" onClick={()=>setDialog({platform:key})}><Icon name="sync" size={16}/>Sync contacts</button>}
    </article>)}</div>
    <section className="m3-panel"><div className="m3-split"><h2>Sync history</h2><select aria-label="Filter sync history" value={filter} onChange={e=>setFilter(e.target.value)}>
      <option value="">All sources</option><option value="hubspot">HubSpot</option><option value="salesforce">Salesforce</option><option value="generic">Generic</option></select></div>
      {logs.error && <Notice retry={logs.reload}>Sync history is unavailable. {logs.error}</Notice>}
      {rows.length ? <ul className="m3-log">{rows.map(l=><li key={l.sync_id}><span className="m3-tile"><Icon name="sync" size={16}/></span><div><b>{providers[l.crm_platform]?.name || l.crm_platform}</b><small>{dateLabel(l.created_at)}</small></div>
        <span>{l.records_created} created · {l.records_updated} updated</span><span className="m3-tag">{l.status}</span></li>)}</ul> :
        !logs.error && <p className="m3-help">{logs.loading?"Loading sync history…":"No syncs to show for this view."}</p>}
    </section>
    {dialog && <SyncDialog platform={dialog.platform} contact={dialog.contact} configured={capabilities.data?.hubspot_configured} stages={stages}
      onClose={()=>setDialog(null)} onCommit={()=>{logs.reload();onRefresh();}}/>}
  </section>;
}

