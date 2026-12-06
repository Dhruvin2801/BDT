"""Copy env values from the local .env to the Render n8n service and redeploy (values are never printed).
Usage: python scripts/render_env.py GEMINI_API_KEY [GEMINI_MODEL ...]   (add --no-deploy to skip the redeploy)
Render only applies env changes after a new deploy; n8n restarts in ~2-3 minutes.
"""
import pathlib, sys, requests

ROOT = pathlib.Path(__file__).resolve().parents[1]
env = dict(l.split("=", 1) for l in (ROOT / ".env").read_text().splitlines() if "=" in l and not l.startswith("#"))
API, SID = "https://api.render.com/v1", env["RENDER_SERVICE_ID"]
H = {"Authorization": f"Bearer {env['RENDER_API_KEY']}", "Accept": "application/json"}

keys = [k for k in sys.argv[1:] if not k.startswith("--")]
for k in keys:
    if not env.get(k):
        sys.exit(f"{k} is missing in .env")
    r = requests.put(f"{API}/services/{SID}/env-vars/{k}", headers=H, json={"value": env[k].strip()}, timeout=30)
    print(k, "set on Render:", r.status_code)
    r.raise_for_status()
if keys and "--no-deploy" not in sys.argv:
    r = requests.post(f"{API}/services/{SID}/deploys", headers=H, json={}, timeout=30)
    print("redeploy started:", r.status_code, r.json().get("id"))
