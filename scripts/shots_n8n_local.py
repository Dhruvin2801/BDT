"""Workflow canvas screenshots from a THROWAWAY local n8n (docker shiv-shot on :5690), so the live Render n8n is never loaded.
Workflows are imported inactive; no credentials or env needed."""
import json, pathlib, requests, re
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent; IMG = ROOT / "docs" / "images" / "n8n"; IMG.mkdir(parents=True, exist_ok=True)
B = "http://localhost:5690"; EMAIL, PW = "shots@local.test", "Shots-only-123"
s = requests.Session()
r = s.post(f"{B}/rest/owner/setup", json={"email": EMAIL, "firstName": "Shot", "lastName": "Local", "password": PW})
if r.status_code >= 400: s.post(f"{B}/rest/login", json={"emailOrLdapLoginId": EMAIL, "password": PW}).raise_for_status()
files = sorted((ROOT / "n8n" / "workflows").glob("*.json")) + [ROOT / "n8n" / "shivalik_all_flows_combined.json"]
ids = []
existing = {w["name"]: w["id"] for w in s.get(f"{B}/rest/workflows").json().get("data", [])}
for f in files:
    wf = json.loads(f.read_text(encoding="utf-8"))
    if wf["name"] in existing: ids.append((f.stem, existing[wf["name"]])); continue
    body = {k: wf[k] for k in ("name", "nodes", "connections")}; body["settings"] = {"executionOrder": "v1"}
    r = s.post(f"{B}/rest/workflows", json=body); r.raise_for_status(); ids.append((f.stem, r.json()["data"]["id"]))
with sync_playwright() as p:
    br = p.chromium.launch(channel="chrome", headless=True)
    for stem, wid in ids:
        big = stem.startswith("shivalik_all")
        ctx = br.new_context(viewport={"width": 1600, "height": 3200 if big else 700}, device_scale_factor=2)
        ctx.add_cookies([{"name": c.name, "value": c.value, "url": B} for c in s.cookies])
        pg = ctx.new_page(); pg.goto(f"{B}/workflow/{wid}"); pg.wait_for_selector(".vue-flow__node", timeout=60000); pg.wait_for_timeout(2500)
        for sel in ["button:has-text('Got it')", "[aria-label='Close']", "button:has-text('Skip')"]:
            try: pg.locator(sel).first.click(timeout=600)
            except Exception: pass
        pg.mouse.click(5, 300); pg.keyboard.press("Shift+1") ; pg.keyboard.press("1"); pg.wait_for_timeout(1500)
        canvas = pg.locator(".vue-flow").first
        canvas.screenshot(path=str(IMG / f"{stem}.png")); print("saved", stem)
        ctx.close()
    br.close()
