import { useEffect, useState } from "react";
import { Icon, ThemeToggle, useTheme } from "./ui";
import { refreshSession, request, signIn, signOut } from "../session";
import App from "../App";
import SalesGenieLogo from "./SalesGenieLogo";
import MotionHero from "./MotionHero";

export function AccountSettings({user}) {
  const [message,setMessage]=useState("");
  const [busy,setBusy]=useState(false);
  async function update(e) {
    e.preventDefault(); setBusy(true); setMessage("");
    try {
      const fields=Object.fromEntries(new FormData(e.currentTarget));
      await request("/auth/password",{method:"POST",body:JSON.stringify(fields)});
      await signOut();
    } catch(err) {setMessage(err.message);} finally {setBusy(false);}
  }
  return <section className="sg-panel"><h2>Account</h2><p>{user.name} · {user.email} · {user.role}</p><button className="sg-text" onClick={()=>signOut().catch(e=>setMessage(e.message))}>Sign out of this workspace</button>
    <form onSubmit={update} className="sg-form"><label>Current password<input type="password" name="current_password" autoComplete="current-password" required/></label>
    <label>New password<input type="password" name="new_password" minLength={10} maxLength={128} autoComplete="new-password" required/></label>
    <button className="button secondary" disabled={busy}>Change password and sign out</button></form>
    {message && <p role="alert">{message}</p>}</section>;
}

function speakGreeting(message) {
  if (!window.speechSynthesis || !window.SpeechSynthesisUtterance) return;
  window.speechSynthesis.cancel();
  const speech = new SpeechSynthesisUtterance(message);
  speech.lang = document.documentElement.lang || "en";
  window.speechSynthesis.speak(speech);
}

export default function Account() {
  const [greeting,setGreeting]=useState("");
  const [voice,setVoice]=useState(()=>localStorage.getItem("sg-greeting-voice")!=="off");
  function changeVoice(enabled) {
    setVoice(enabled);
    localStorage.setItem("sg-greeting-voice", enabled ? "on" : "off");
    if (!enabled) window.speechSynthesis?.cancel();
  }
  function dismissGreeting() {setGreeting("");window.speechSynthesis?.cancel();}
  useEffect(()=>{
    if (!greeting) return;
    const timer=setTimeout(()=>setGreeting(""),12000);
    return ()=>clearTimeout(timer);
  },[greeting]);
  const [user,setUser]=useState(null);
  const [loading,setLoading]=useState(!!localStorage.getItem("sg-signed-in"));
  const [theme,setTheme]=useTheme();
  const [create,setCreate]=useState(false);
  const [visible,setVisible]=useState(false);
  const [error,setError]=useState("");
  const [busy,setBusy]=useState(false);
  useEffect(()=>{
    let live=true;
    const ended=()=>{dismissGreeting();setUser(null);setLoading(false);};
    window.addEventListener("sg-signout",ended);
    if(localStorage.getItem("sg-signed-in")) refreshSession().then(u=>{if(live && u){setUser(u);setTheme(u.theme);}})
      .catch(err=>live&&setError(err.message)).finally(()=>live&&setLoading(false));
    return ()=>{live=false;window.removeEventListener("sg-signout",ended);};
  },[]);
  async function submit(e) {
    e.preventDefault(); setBusy(true);setError("");
    const fields=Object.fromEntries(new FormData(e.currentTarget));
    try{
      if(create) await request("/auth/register",{method:"POST",body:JSON.stringify(fields)});
      const u=await signIn(fields.email,fields.password);
      const hour=new Date().getHours();
      const message="Good "+(hour<12?"morning":hour<18?"afternoon":"evening")+", "+u.name+".";
      setGreeting(message);
      if(voice) speakGreeting(message);
      setTheme(u.theme);setUser(u);
    }catch(err){setError(err.message);}finally{setBusy(false);}
  }
  if(loading) return <main className="sg-loading" role="status">Opening your workspace…</main>;
  if(user) return <><App key={user.id} user={user} theme={theme} voice={voice} onVoiceChange={changeVoice}
    onProfileChange={updated=>{
      setUser(current=>current?.id===updated.id ? {...current,name:updated.name} : current);
      dismissGreeting();
    }} setTheme={v=>{setTheme(v);request("/auth/preferences",{method:"PUT",body:JSON.stringify({theme:v})}).catch(err=>setError(err.message));}}/>
    {greeting && <aside className="welcome-toast"><div role="status"><strong>{greeting}</strong><small>Welcome to SalesGenie. <a href="/profile">My profile</a></small></div>
      {window.speechSynthesis && <button onClick={()=>speakGreeting(greeting)}>Listen</button>}
      <button onClick={dismissGreeting} aria-label="Dismiss greeting">×</button></aside>}</>;
  return <main className="sg-login">
    <MotionHero as="section" className="sg-cover"><div className="sg-wordmark"><SalesGenieLogo/></div>
      <div className="sg-cover-copy"><span className="sg-kicker">Sales intelligence</span>
      <h1 className="welcome-title">
        <span className="reveal-mask"><span className="reveal-line">Your sales</span></span>{" "}
        <span className="reveal-mask"><span className="reveal-line"><span className="painted-title">command center.<span aria-hidden="true" className="paint-layer paint-mint">command center.</span><span aria-hidden="true" className="paint-layer paint-olive">command center.</span></span></span></span>
      </h1>
      <p className="reveal-mask"><span className="reveal-line">Follow revenue, forecast demand and prepare your next customer conversation.</span></p></div>
    </MotionHero>
    <section className="sg-signin"><div className="sg-login-theme"><ThemeToggle theme={theme} onChange={setTheme}/></div>
    <div className="sg-auth-card"><span className="sg-brand-icon"><Icon name="radar" size={26}/></span><h2>{create?"Create your workspace":"Welcome back"}</h2>
    <p>{create?"Start with your own private sales workspace.":"Sign in to your SalesGenie workspace."}</p>
    <form className="sg-form" onSubmit={submit}>
      {create && <label>Full name<input name="name" autoComplete="name" maxLength={100} required/></label>}
      <label>Email address<input type="email" name="email" autoComplete="username" placeholder="you@company.com" required maxLength={254}/></label>
      <label>Password<span className="sg-password"><input name="password" type={visible?"text":"password"} minLength={create?10:1} maxLength={128} autoComplete={create?"new-password":"current-password"} placeholder={create?"At least 10 characters":"Enter your password"} required/>
      <button type="button" aria-label={visible?"Hide password":"Show password"} onClick={()=>setVisible(!visible)}>{visible?"Hide":"Show"}</button></span></label>
      {window.speechSynthesis && <label className="voice-choice"><input type="checkbox" checked={voice} onChange={e=>changeVoice(e.target.checked)}/> Speak my welcome greeting</label>}
      {error && <p className="sg-error" role="alert">{error}</p>}
      <button className="button primary welcome-submit" disabled={busy}><span>{busy?"Please wait…":create?"Create workspace":"Sign in"}</span> <Icon name="arrow" size={16}/></button>
    </form><button className="sg-text" onClick={()=>{setCreate(!create);setError("");}}>{create?"Already have an account? Sign in":"Create an account"}</button></div></section>
  </main>;
}
