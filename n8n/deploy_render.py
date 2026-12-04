"""Deploy n8n/workflows/*.json to the Render n8n (https://shivalik-n8n.onrender.com) through its public API.
First run creates the n8n owner login and an API key (both stored in .env, never printed). Re-runs update workflows by name.
Usage: python n8n/deploy_render.py [--telegram]   (--telegram also points the bot webhook at Render)
"""
import json, pathlib, sys, requests

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENVF = ROOT / ".env"
env = dict(l.split("=", 1) for l in ENVF.read_text().splitlines() if "=" in l and not l.startswith("#"))
import os
BASE = os.environ.get("DEPLOY_BASE") or env.get("RENDER_URL", "https://shivalik-n8n.onrender.com").rstrip("/")
EMAIL = "owner@shivalik-demo.in"


def save_env(k, v):
    if f"{k}=" not in ENVF.read_text():
        with ENVF.open("a") as f:
            f.write(f"{k}={v}\n")
    env[k] = v


def wait_ready():
    import time
    for _ in range(120):
        try:
            r = requests.get(f"{BASE}/healthz/readiness", timeout=20)
            if r.ok:
                return
        except requests.RequestException:
            pass
        time.sleep(10)
    raise SystemExit("n8n on Render did not become ready")


def api_key():
    wait_ready()
    if env.get("RENDER_N8N_API_KEY"):
        return env["RENDER_N8N_API_KEY"]
    s = requests.Session()
    r = s.post(f"{BASE}/rest/owner/setup", json={"email": EMAIL, "firstName": "Shivalik", "lastName": "Admin",
                                                 "password": env["RENDER_N8N_PASSWORD"]})
    if r.status_code >= 400:  # owner exists already -> log in
        r = s.post(f"{BASE}/rest/login", json={"emailOrLdapLoginId": EMAIL, "password": env["RENDER_N8N_PASSWORD"]})
        r.raise_for_status()
    print("n8n owner login ready:", EMAIL)
    r = s.post(f"{BASE}/rest/api-keys", json={"label": "deploy", "expiresAt": None,
                                              "scopes": ["workflow:create", "workflow:read", "workflow:update", "workflow:list",
                                                         "workflow:activate", "workflow:deactivate", "workflow:delete"]})
    if r.status_code >= 400:
        print("scopes rejected, retrying with defaults:", r.text[:200])
        r = s.post(f"{BASE}/rest/api-keys", json={"label": "deploy", "expiresAt": None})
    r.raise_for_status()
    d = r.json()["data"]
    key = d.get("rawApiKey") or d.get("apiKey")
    save_env("RENDER_N8N_API_KEY", key)
    return key


def main():
    H = {"X-N8N-API-KEY": api_key(), "Content-Type": "application/json"}
    existing = {w["name"]: w["id"] for w in requests.get(f"{BASE}/api/v1/workflows?limit=250", headers=H).json()["data"]}
    for f in sorted((ROOT / "n8n" / "workflows").glob("*.json")):
        wf = json.loads(f.read_text(encoding="utf-8"))
        body = {k: wf[k] for k in ("name", "nodes", "connections")}
        body["settings"] = {"executionOrder": "v1", "saveDataSuccessExecution": "all", "saveDataErrorExecution": "all"}
        if wf["name"] in existing:
            wid = existing[wf["name"]]
            requests.post(f"{BASE}/api/v1/workflows/{wid}/deactivate", headers=H)
            r = requests.put(f"{BASE}/api/v1/workflows/{wid}", headers=H, data=json.dumps(body))
        else:
            r = requests.post(f"{BASE}/api/v1/workflows", headers=H, data=json.dumps(body))
        if r.status_code >= 400:
            print("FAIL", wf["name"], r.status_code, r.text[:300]); continue
        wid = r.json()["id"]
        a = requests.post(f"{BASE}/api/v1/workflows/{wid}/activate", headers=H)
        print(("active  " if a.ok else f"NOT ACTIVE ({a.status_code} {a.text[:200]}) ") + wf["name"])
    comb = json.loads((ROOT / "n8n" / "shivalik_all_flows_combined.json").read_text(encoding="utf-8"))
    body = {k: comb[k] for k in ("name", "nodes", "connections")}; body["settings"] = {"executionOrder": "v1"}
    r = (requests.put(f"{BASE}/api/v1/workflows/{existing[comb['name']]}", headers=H, data=json.dumps(body)) if comb["name"] in existing
         else requests.post(f"{BASE}/api/v1/workflows", headers=H, data=json.dumps(body)))
    print(("view-only " if r.ok else f"FAIL {r.status_code} {r.text[:200]} ") + comb["name"])
    if "--telegram" in sys.argv:
        r = requests.post(f"https://api.telegram.org/bot{env['TELEGRAM_BOT_TOKEN']}/setWebhook",
                          data={"url": f"{BASE}/webhook/tg", "secret_token": env["TG_WEBHOOK_SECRET"],
                                "allowed_updates": json.dumps(["message", "callback_query"])})
        print("telegram webhook ->", BASE, r.json().get("description"))


if __name__ == "__main__":
    main()
