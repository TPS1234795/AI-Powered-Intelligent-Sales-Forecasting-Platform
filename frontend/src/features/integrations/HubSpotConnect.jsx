import { useRef, useState } from "react";
import { ExternalLink, ShieldCheck } from "lucide-react";
import { api } from "../../api";
import { Modal, Notice } from "../../components/WorkspaceUI";

export default function HubSpotConnect({demo, onClose, onConnected}) {
  const field=useRef(null);
  const [error,setError]=useState("");
  const [busy,setBusy]=useState(false);
  const safe=window.isSecureContext;
  async function connect(event) {
    event.preventDefault();
    if (busy || !safe) return;
    const token=field.current.value.trim();
    field.current.value="";
    if(!token) { setError("Enter your HubSpot Service Key or private app token."); return; }
    setError(""); setBusy(true);
    try {
      const check=await api.connectHubspot(token);
      if (!check.connected) throw Error("HubSpot could not confirm contact access.");
      onConnected();
    } catch (e) {
      setError(e.message);
    } finally { setBusy(false); }
  }
  return <Modal title="Connect HubSpot" busy={busy} onClose={onClose}>
    <form className="sg-hub-form" onSubmit={connect} autoComplete="off">
      {demo && <p className="sg-demo-note">This demo workspace is shared. Use test contacts only. For customer data, sign in to your private SalesGenie workspace first.</p>}
      <div className="sg-hub-guide">
        <p>In HubSpot, open <strong>Settings → Integrations → Service Keys</strong>. Create a key with only <code>crm.objects.contacts.read</code> access.</p>
        <a href="https://developers.hubspot.com/blog/hubspot-service-keys-the-right-api-credential-for-data-integrations" target="_blank" rel="noreferrer">
          HubSpot setup guide <ExternalLink size={14}/>
        </a>
      </div>
      <label>HubSpot access token
        <input ref={field} type="password" required autoComplete="off" spellCheck={false} maxLength={4000}
          disabled={!safe || busy} placeholder="Service Key or existing private app token" aria-describedby="hub-purpose"/>
      </label>
      <div className="sg-hub-note" id="hub-purpose">
        <ShieldCheck size={20}/>
        <p>Verification imports nothing. The server keeps your key in memory for this login for up to 30 minutes. Disconnect or sign out to clear it earlier.</p>
      </div>
      {!safe && <Notice>Open SalesGenie over HTTPS or on localhost before connecting.</Notice>}
      {error && <Notice>{error}</Notice>}
      <div className="m3-form-end">
        <button type="button" className="m3-btn" disabled={busy} onClick={onClose}>Cancel</button>
        <button className="m3-btn primary" disabled={!safe || busy} type="submit">{busy?"Checking access…":"Verify connection"}</button>
      </div>
    </form>
  </Modal>;
}
