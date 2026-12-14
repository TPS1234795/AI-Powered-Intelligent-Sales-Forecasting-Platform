"""Exercise the production frontend and HTTP API on an isolated, restartable SQLite database."""
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time

import httpx
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]


def serve(port):
    import threading
    import uvicorn
    server=uvicorn.Server(uvicorn.Config("backend.main:app",host="127.0.0.1",port=int(port),
                                       log_level="info",access_log=False,timeout_graceful_shutdown=5))
    def stop_on_input():
        marker=Path(os.environ["SG_JOURNEY_STOP"])
        while not marker.exists():
            time.sleep(.1)
        server.should_exit=True
    threading.Thread(target=stop_on_input,daemon=True).start()
    server.run()


def stop(child):
    if child.poll() is None:
        child.stop_marker.touch()
    child.wait(timeout=25)


def check_profile(page, origin):
    page.get_by_role("link",name="My profile").click()
    page.get_by_role("heading",name="My profile").wait_for()
    name=page.get_by_label("Display name",exact=True)
    original=name.input_value()
    for value in ("Mira Test",original):
        name.fill(value)
        page.get_by_role("button",name="Save changes",exact=True).click()
        page.get_by_text("Your display name has been saved.").wait_for()
        page.reload()
        name.wait_for()
        assert name.input_value()==value
    page.goto(origin+"/command")
    page.locator(".sales-gallery").wait_for()


def check_charts(page, origin):
    gallery=page.locator(".sales-gallery")
    for name in ("Sales by product","Sales mix by category","Sales by representative",
                 "Sales vs. gross profit","Monthly sales by category"):
        gallery.get_by_role("heading",name=name,exact=True).wait_for()
    page.evaluate("document.fonts.ready")
    assert page.evaluate("""document.fonts.check('16px "DM Sans Variable"') &&
                          getComputedStyle(document.body).fontFamily.includes('DM Sans Variable')""")
    picker=gallery.get_by_label("Inspect invoice line")
    assert picker.locator("option").count()==182
    before=gallery.locator(".point-readout").inner_text()
    picker.select_option(index=0)
    assert gallery.locator(".point-readout").inner_text()!=before
    cell=gallery.locator(".heat-cell").first
    cell.click()
    assert cell.get_attribute("aria-pressed")=="true"
    assert "₹" in gallery.locator(".heat-footer [aria-live]").inner_text()
    if os.getenv("SG_SCREENSHOTS"):
        gallery.screenshot(path=str(Path(os.environ["SG_SCREENSHOTS"])/"sales-charts.png"),
                           style=".topbar {visibility:hidden}")
    for selector,key in ((".product-column","sku"),(".category-legend button","category"),(".rep-bars button","rep")):
        gallery.locator(selector).first.click()
        page.wait_for_url("**/records?"+key+"=*")
        page.get_by_role("heading",name="Transactions",exact=True).wait_for()
        assert page.locator(".sg-filters select").evaluate_all("els=>els.some(e=>e.value)")
        page.goto(origin+"/command")
        gallery.wait_for()


def check_motion(page, origin):
    page.add_init_script("""window.reveals=[];
        const animate=Element.prototype.animate;
        Element.prototype.animate=function(...args){
            if(this.matches('.sg-panel'))window.reveals.push(this);
            return animate.apply(this,args)
        };""")
    for motion in ("no-preference","reduce"):
        page.emulate_media(reduced_motion=motion)
        page.goto(origin+"/command")
        page.locator(".category-ring").wait_for()
        enabled=motion=="no-preference"
        assert page.locator(".sg-desk-head").evaluate("e=>getComputedStyle(e).animationName")==("sg-arrive" if enabled else "none")
        card=page.locator(".heatmap-card")
        card.scroll_into_view_if_needed()
        page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
        if enabled:
            page.wait_for_function("window.reveals.includes(document.querySelector('.heatmap-card'))")
        else:
            assert not page.evaluate("window.reveals.length")
    page.goto(origin+"/command")


def main():
    with tempfile.TemporaryDirectory(prefix="salesgenie-journey-") as temp:
        target=Path(temp)
        env=dict(os.environ,DATABASE_URL="sqlite:///"+(target/"journey.db").as_posix(),MODEL_DIR=str(target/"models"),
                 JWT_SECRET="isolated-test-signing-key-which-is-never-used-outside-this-test",LLM_PROVIDER="none")
        for name in ("SMTP_HOST","GEMINI_API_KEY","OPENAI_API_KEY","HUBSPOT_ACCESS_TOKEN","GROQ_API_KEY"):
            env[name]=""
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
        origin=f"http://127.0.0.1:{port}"
        subprocess.run([sys.executable,"-m","backend.seed"],env=env,cwd=ROOT,check=True)
        def start():
            marker=target/"stop-server"
            marker.unlink(missing_ok=True)
            env["SG_JOURNEY_STOP"]=str(marker)
            child=subprocess.Popen([sys.executable,"-m","backend.tests.browser_journey","--serve",str(port)],
                                   env=env,cwd=ROOT,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            child.stop_marker=marker
            for _ in range(240):
                try:
                    if httpx.get(origin+"/health",timeout=.5,trust_env=False).is_success:return child
                except httpx.HTTPError:pass
                if child.poll() is not None:break
                time.sleep(.2)
            stop(child);raise RuntimeError("Local server did not become ready.")
        child=start()
        try:
            with sync_playwright() as pw:
                browser=pw.chromium.launch(executable_path=os.getenv("CHROME_PATH") or None,headless=True)
                context=browser.new_context(viewport={"width":1440,"height":950},reduced_motion="reduce")
                page=context.new_page()
                errors=[]
                page.on("pageerror",lambda e:errors.append(str(e)))
                page.set_default_timeout(15000)
                page.on("response",lambda r:errors.append(f"{r.status} {r.url}") if r.status>=400 and "/api/" in r.url else None)
                page.goto(origin)
                page.keyboard.press("Tab")
                assert page.evaluate("document.activeElement.tagName")=="BUTTON"
                page.get_by_label("Email address").fill("demo@salesgenie.example")
                page.locator('input[name="password"]').fill("SalesGenie-Demo-2026")
                page.get_by_role("button",name="Sign in",exact=True).click()
                page.get_by_role("heading",name="Net sales outlook").wait_for()
                page.get_by_text("182 transaction lines.",exact=False).first.wait_for()
                check_profile(page,origin)
                if os.getenv("SG_SCREENSHOTS"):
                    out=Path(os.environ["SG_SCREENSHOTS"]);out.mkdir(parents=True,exist_ok=True)
                    page.screenshot(path=str(out/"dashboard.png"))
                check_charts(page,origin)
                check_motion(page,origin)
                page.get_by_role("button",name="Sales records",exact=True).first.click()
                page.locator('input[type=file]').set_input_files(str(ROOT/"frontend/public/templates/sales.csv"))
                page.get_by_role("button",name="Preview import").click()
                page.get_by_role("button",name="Import validated rows").click()
                page.get_by_text("Imported 1 transaction in",exact=False).wait_for()
                page.locator("summary").filter(has_text="Report filters").click()
                page.locator('.sg-filters select[aria-label="Sales representative"]').first.select_option("Example rep")
                page.get_by_text("EXAMPLE-001",exact=True).wait_for()
                with page.expect_download() as download:
                    page.get_by_role("button",name="Export sales CSV").click()
                assert "2900" in Path(download.value.path()).read_text(encoding="utf-8-sig")
                page.get_by_role("button",name="Reset filters").click()
                page.get_by_role("button",name="Sales forecasting",exact=True).first.click()
                page.get_by_role("button",name="Generate forecast").click()
                page.get_by_text("Forecast generated",exact=False).wait_for()
                page.get_by_role("heading",name="Rolling validation").wait_for()
                page.goto(origin+"/leads/1")
                page.get_by_role("button",name="Analyze lead",exact=True).first.click()
                page.get_by_text("Qualification overview").wait_for()
                page.get_by_text("Analysis updated").wait_for()
                page.get_by_role("button",name="Open Outreach Studio",exact=True).first.click()
                page.go_back()
                assert "/leads/1" in page.url
                page.reload()
                page.get_by_text("Qualification overview").wait_for()
                # Complete remaining writes using the real API and an independent session.
                with httpx.Client(base_url=origin,headers={"X-SalesGenie-Request":"1"},trust_env=False) as api:
                    credentials={"email":"demo@salesgenie.example","password":"SalesGenie-Demo-2026"}
                    login=api.post("/api/auth/login",json=credentials);login.raise_for_status()
                    api.headers["Authorization"]="Bearer "+login.json()["access_token"]
                    lead=api.get("/api/leads/1").json()
                    api.put("/api/leads/1",json=dict(lead,lead_status="Proposal")).raise_for_status()
                    api.patch("/api/workspace/deals/1?stage=Won").raise_for_status()
                    meeting=api.post("/api/conversations/summarize",json={"lead_id":1,"title":"Pilot planning","transcript":"We need a pilot plan. I will send a follow-up with the scope tomorrow."})
                    meeting.raise_for_status()
                    mid=meeting.json()["conversation_id"]
                    draft=api.post(f"/api/conversations/{mid}/draft");draft.raise_for_status()
                    stop(child);child=start()
                    assert api.get("/api/leads/1").json()["lead_status"]=="Proposal"
                    assert api.get(f"/api/conversations/{mid}").json()["title"]=="Pilot planning"
                    assert api.get("/api/workspace/report").json()["summary"]["lines"]==183
                    assert api.get("/api/workspace/forecasts").json()
                    assert api.get("/api/outreach/"+str(draft.json()["campaign_id"])).json()["campaign_status"]=="Draft"
                    api.post("/api/auth/logout").raise_for_status()
                    assert api.get("/api/leads").status_code==401
                page.goto(origin+"/command")
                page.get_by_role("heading",name="Net sales outlook").wait_for()
                page.get_by_role("button",name="Phone view",exact=True).click()
                frame=page.frame_locator('iframe[title="SalesGenie mobile workspace"]')
                frame.get_by_role("heading",name="Net sales outlook").wait_for()
                assert frame.locator("iframe").count()==0
                page.get_by_role("button",name="Close phone view").click()
                for width in (360,390,768,1280,1440):
                    page.set_viewport_size({"width":width,"height":900})
                    for theme in ("dark","light","system"):
                        page.get_by_title(theme.title()+" theme",exact=True).first.click()
                        expected=theme if theme!="system" else ("dark" if page.evaluate("matchMedia('(prefers-color-scheme:dark)').matches") else "light")
                        page.wait_for_function("t=>document.documentElement.dataset.theme===t",arg=expected)
                        for route in ("command","profile","forecast","records","performance","leads","outreach","meetings","radar","analytics","crm","settings"):
                            page.goto(origin+"/"+route)
                            page.locator(".page-content").wait_for()
                            page.wait_for_load_state("networkidle")
                            overflow=page.evaluate("Array.from(document.querySelectorAll('main *')).filter(e=>e.getBoundingClientRect().right>innerWidth+1).slice(0,8).map(e=>e.className)")
                            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(route,width,theme,overflow)
                    if os.getenv("SG_SCREENSHOTS") and width==390:
                        page.goto(origin+"/command")
                        page.get_by_role("heading",name="Net sales outlook").wait_for()
                        page.screenshot(path=str(out/"mobile.png"))
                        page.locator(".sales-gallery").evaluate("e=>scrollTo(0,e.getBoundingClientRect().top+scrollY-67)")
                        page.screenshot(path=str(out/"mobile-charts.png"))
                    print(f"Verified routes at {width}px",flush=True)
                page.goto(origin+"/unknown-route")
                page.get_by_text("Page not found",exact=True).wait_for()
                page.get_by_role("button",name="Open user menu").click()
                page.get_by_role("button",name="Sign out",exact=True).click()
                page.get_by_role("heading",name="Welcome back").wait_for()
                assert not errors,errors
                browser.close()
                print("Browser journey, restart, responsive routes and logout passed.",flush=True)
        finally:
            stop(child)


if __name__=="__main__":
    serve(sys.argv[2]) if len(sys.argv)>1 and sys.argv[1]=="--serve" else main()
