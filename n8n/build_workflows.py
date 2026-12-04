"""Builds importable n8n workflow JSON files from n8n/code/*.js. Secrets are NOT in the output (they come from env vars).
Usage: python n8n/build_workflows.py  -> writes n8n/workflows/*.json
"""
import json, pathlib, uuid

D = pathlib.Path(__file__).resolve().parent
CODE = D / "code"
OUT = D / "workflows"; OUT.mkdir(exist_ok=True)
COMMON = (CODE / "common.js").read_text(encoding="utf-8")


def js(name, extra=None, n2=False):
    body = (CODE / name).read_text(encoding="utf-8")
    if extra:
        body = body.replace("// @@HANDLERS@@", extra)
    pre = COMMON + ("\n" + (CODE / "n2_common.js").read_text(encoding="utf-8") if n2 else "")
    return pre + "\n" + body


def webhook(name, path, method="POST", respond="responseNode", x=0):
    return {"id": str(uuid.uuid5(uuid.NAMESPACE_URL, method + path)), "name": name, "type": "n8n-nodes-base.webhook", "typeVersion": 2,
            "position": [x, 0], "webhookId": str(uuid.uuid5(uuid.NAMESPACE_DNS, method + path)),
            "parameters": {"httpMethod": method, "path": path, "responseMode": respond, "options": {}}}


def code(name, src, x):
    return {"id": str(uuid.uuid5(uuid.NAMESPACE_URL, name)), "name": name, "type": "n8n-nodes-base.code", "typeVersion": 2,
            "position": [x, 0], "parameters": {"jsCode": src}}


def respond(name, x):
    return {"id": str(uuid.uuid5(uuid.NAMESPACE_URL, name)), "name": name, "type": "n8n-nodes-base.respondToWebhook",
            "typeVersion": 1.1, "position": [x, 0],
            "parameters": {"respondWith": "json", "responseBody": "={{ JSON.stringify($json.response) }}",
                           "options": {"responseCode": "={{ $json.http_status }}"}}}


def schedule(name, minutes, x=0):
    return {"id": str(uuid.uuid5(uuid.NAMESPACE_URL, name)), "name": name, "type": "n8n-nodes-base.scheduleTrigger",
            "typeVersion": 1.2, "position": [x, 0],
            "parameters": {"rule": {"interval": [{"field": "minutes", "minutesInterval": minutes}]}}}


def respond_html(name, x):
    return {"id": str(uuid.uuid5(uuid.NAMESPACE_URL, name)), "name": name, "type": "n8n-nodes-base.respondToWebhook",
            "typeVersion": 1.1, "position": [x, 0],
            "parameters": {"respondWith": "text", "responseBody": "={{ $json.html }}",
                           "options": {"responseCode": "={{ $json.http_status }}",
                                       "responseHeaders": {"entries": [{"name": "Content-Type", "value": "text/html; charset=utf-8"}]}}}}


def chain(nodes):
    return {a["name"]: {"main": [[{"node": b["name"], "type": "main", "index": 0}]]} for a, b in zip(nodes, nodes[1:])}


def workflow(wid, name, nodes, extra_conn=None):
    conn = chain(nodes)
    return {"id": wid, "name": name, "nodes": nodes, "connections": conn, "active": False,
            "settings": {"executionOrder": "v1", "saveDataSuccessExecution": "all", "saveDataErrorExecution": "all"},
            "pinData": {}, "tags": []}


def handlers():
    parts = sorted(CODE.glob("tg_handler_*.js"))
    return "\n".join(p.read_text(encoding="utf-8") for p in parts) or "// (none yet)"


WF = {
    "shivN1orderIntake": workflow("shivN1orderIntake", "N1 Distributor order intake (R1, R5)", [
        webhook("Distributor order (POST)", "n1-order", x=0),
        code("Validate order + repeats", js("n1_validate.js"), 260),
        code("Create draft order + material check (R1)", js("n1_create_check.js"), 520),
        code("Ask owner on Telegram (R5)", js("n1_notify.js"), 780),
        respond("Reply to distributor", 1040)]),
    "shivN1orderStatus": workflow("shivN1orderStatus", "N1 Distributor order status", [
        webhook("Status request (GET)", "n1-status", method="GET", x=0),
        code("Look up order", js("n1_status.js"), 260),
        respond("Reply with status", 520)]),
    "shivTelegramRouter": workflow("shivTelegramRouter", "Telegram bot router (owner, supervisor, artisans)", [
        webhook("Telegram update", "tg", respond="onReceived", x=0),
        code("Identify person + handle", js("tg_router.js", handlers(), n2=True), 260)]),
    "shivN2supplierLinks": workflow("shivN2supplierLinks", "N2 Send supplier confirmation links (R2)", [
        schedule("Every 5 minutes", 5),
        code("New POs -> signed link to owner", js("n2_send_links.js", n2=True), 260)]),
    "shivN2supplierPage": workflow("shivN2supplierPage", "N2 Supplier confirmation page (GET)", [
        webhook("Supplier opens link (GET)", "n2-supplier", method="GET", x=0),
        code("Build form", js("n2_page.js", n2=True), 260),
        respond_html("Show page", 520)]),
    "shivN2supplierSubmit": workflow("shivN2supplierSubmit", "N2 Supplier confirmation submit + late alert (R2, R5)", [
        webhook("Supplier submits (POST)", "n2-supplier", method="POST", x=0),
        code("Record + alert owner if late/short", js("n2_submit.js", n2=True), 260),
        respond_html("Thank-you page", 520)]),
    "shivKeepAwake": workflow("shivKeepAwake", "Keep awake (Render free tier)", [
        schedule("Every 10 minutes", 10),
        code("Ping own health URL", COMMON + "\nawait H.httpRequest({ url: $env.PUBLIC_URL + '/healthz' });\nreturn [{ json: { ok: true, at: new Date().toISOString() } }];", 260)]),
}

for wid, wf in WF.items():
    (OUT / f"{wid}.json").write_text(json.dumps(wf, indent=1), encoding="utf-8")
    print("wrote", OUT / f"{wid}.json")
