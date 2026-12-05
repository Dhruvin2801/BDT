"""Builds importable n8n workflow JSON files from n8n/code/*.js. Secrets are NOT in the output (they come from env vars).
Usage: python n8n/build_workflows.py  -> writes n8n/workflows/*.json
"""
import json, pathlib, uuid

D = pathlib.Path(__file__).resolve().parent
CODE = D / "code"
OUT = D / "workflows"; OUT.mkdir(exist_ok=True)
COMMON = (CODE / "common.js").read_text(encoding="utf-8") + "\n" + (CODE / "money_common.js").read_text(encoding="utf-8")


def js(name, extra=None, n2=False, mobile=False, views=False):
    body = (CODE / name).read_text(encoding="utf-8")
    if extra:
        body = body.replace("// @@HANDLERS@@", extra)
    n2 = n2 or views
    pre = COMMON + ("\n" + (CODE / "n2_common.js").read_text(encoding="utf-8") if n2 else "")
    if views:
        pre += "\n" + (CODE / "views_common.js").read_text(encoding="utf-8")
    if mobile:
        pre += "\n" + (CODE / "mobile_common.js").read_text(encoding="utf-8")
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
    "shivPA1mobileJobs": workflow("shivPA1mobileJobs", "PA1 Mobile app: assigned jobs (Power Automate -> n8n)", [
        webhook("Power Automate asks for jobs (POST)", "mobile-jobs", x=0),
        code("Map user -> Employee, list open job cards", js("mobile_jobs.js", mobile=True), 260),
        respond("Reply to Power Automate", 520)]),
    "shivPA2mobileProgress": workflow("shivPA2mobileProgress", "PA2 Mobile app: submit progress (R4)", [
        webhook("Power Automate sends progress (POST)", "mobile-progress", x=0),
        code("Record report, ask supervisor (R4)", js("mobile_progress.js", mobile=True), 260),
        respond("Reply to Power Automate (progress)", 520)]),
    "shivPA3mobileOffice": workflow("shivPA3mobileOffice", "PA3 Mobile app: office view (orders, dues, approvals)", [
        webhook("Power Automate asks office view (POST)", "mobile-office", x=0),
        code("Orders + dues + approvals for owner/supervisor/accountant", js("mobile_office.js", mobile=True), 260),
        respond("Reply to Power Automate (office)", 520)]),
    "shivN5ownerDigest": workflow("shivN5ownerDigest", "N5 Owner morning digest (called by Make.com at 09:00)", [
        webhook("Make.com 09:00 trigger (GET)", "n5-digest", method="GET", x=0),
        code("Count orders, POs, jobs, receivables; Telegram owner", js("n5_digest.js"), 260),
        respond("Reply to Make.com", 520)]),
    "shivOwnerDashboard": workflow("shivOwnerDashboard", "Owner dashboard page (live from ERPNext)", [
        webhook("Owner opens dashboard (GET)", "owner-dash", method="GET", x=0),
        code("Build dashboard", js("v_dashboard.js", views=True), 260),
        respond_html("Show dashboard", 520)]),
    "shivLotPassport": workflow("shivLotPassport", "R3 Timber lot passport page (QR scan)", [
        webhook("QR scanned (GET)", "lot", method="GET", x=0),
        code("Build lot passport", js("v_lot.js", views=True), 260),
        respond_html("Show passport", 520)]),
    "shivLotLabels": workflow("shivLotLabels", "R3 QR labels for timber lots", [
        webhook("Labels page (GET)", "lot-qr", method="GET", x=0),
        code("Build QR labels", js("v_lotqr.js", views=True), 260),
        respond_html("Show labels", 520)]),
    "shivN4dispatchLinks": workflow("shivN4dispatchLinks", "N4 Dispatch notice links (every 5 min)", [
        schedule("Every 5 minutes (N4)", 5),
        code("New deliveries -> notice link to owner", js("n4_send.js", views=True), 260)]),
    "shivN4dispatchPage": workflow("shivN4dispatchPage", "N4 Dispatch notice page for distributor", [
        webhook("Distributor opens notice (GET)", "n4-dispatch", method="GET", x=0),
        code("Build dispatch notice", js("v_dispatch.js", views=True), 260),
        respond_html("Show notice", 520)]),
    "shivP1receivables": workflow("shivP1receivables", "P1a Receivables ageing + owner-approved reminders (daily)", [
        schedule("Every hour (runs once a day)", 60),
        code("Invoices at day 15 / 45 -> owner approves reminder", js("p1_receivables.js"), 260)]),
    "shivP1statement": workflow("shivP1statement", "P1a Buyer statement page (MSMED interest)", [
        webhook("Buyer opens statement (GET)", "statement", method="GET", x=0),
        code("Build statement", js("v_statement.js", views=True), 260),
        respond_html("Show statement", 520)]),
    "shivP1priceAlert": workflow("shivP1priceAlert", "P1b Cost alert: purchase price above costing basis (hourly)", [
        schedule("Every hour (cost alert)", 60),
        code("PO rate vs Standard Buying > 10% -> owner", js("p1_price_alert.js"), 260)]),
    "shivP1costing": workflow("shivP1costing", "P1b Profit per order page (estimate vs actual)", [
        webhook("Owner opens costing (GET)", "job-cost", method="GET", x=0),
        code("Estimate vs actual per order", js("v_costing.js", views=True), 260),
        respond_html("Show costing", 520)]),
    "shivP2eudr": workflow("shivP2eudr", "P2a EUDR due-diligence pack per dispatch", [
        webhook("Exporter opens pack (GET)", "eudr", method="GET", x=0),
        code("Trace lots -> CSV + GeoJSON + page", js("v_eudr.js", views=True), 260),
        respond_html("Show pack", 520)]),
    "shivP2usage": workflow("shivP2usage", "P2b Adoption watch: idle 48h -> champion (daily)", [
        schedule("Every hour (usage, once a day)", 60),
        code("Find people idle 48h with work waiting", js("p2_usage.js"), 260)]),
    "shivP3cash": workflow("shivP3cash", "P3a 13-week cash forecast page", [
        webhook("Owner opens cash forecast (GET)", "cash-forecast", method="GET", x=0),
        code("Booked in/out + wages + overhead by week", js("v_cash.js", views=True), 260),
        respond_html("Show forecast", 520)]),
    "shivP3wages": workflow("shivP3wages", "P3b Piece-rate wage sheet (approved work only)", [
        webhook("Open wage sheet (GET)", "wages", method="GET", x=0),
        code("Approved qty x BOM minutes x hourly wage", js("v_wages.js", views=True), 260),
        respond_html("Show wages", 520)]),
    "shivP3scorecard": workflow("shivP3scorecard", "P3c Before / after KPI scorecard", [
        webhook("Open scorecard (GET)", "scorecard", method="GET", x=0),
        code("Baseline vs target vs measured now", js("v_scorecard.js", views=True), 260),
        respond_html("Show scorecard", 520)]),
    "shivKeepAwake": workflow("shivKeepAwake", "Keep awake (Render free tier)", [
        schedule("Every 10 minutes", 10),
        code("Ping own health URL", COMMON + "\nawait H.httpRequest({ url: $env.PUBLIC_URL + '/healthz' });\nreturn [{ json: { ok: true, at: new Date().toISOString() } }];", 260)]),
}

for wid, wf in WF.items():
    (OUT / f"{wid}.json").write_text(json.dumps(wf, indent=1), encoding="utf-8")
    print("wrote", OUT / f"{wid}.json")

# ---- one combined map (for viewing / presentation; imported INACTIVE so it never clashes with the live workflows) ----
NOTES = {
    "shivN1orderIntake": ("N1 Distributor order intake: validate, draft order with NO date, material + capacity check, owner asked on Telegram (R1, R5)", 5),
    "shivN1orderStatus": ("N1 Distributor status: date shown only after owner confirms (R1, R5)", 5),
    "shivTelegramRouter": ("Telegram router: identifies people by Telegram ID (Employee record). Owner date decisions (N1), supplier switch (N2), artisan progress + supervisor approval (N3, R4)", 4),
    "shivN2supplierLinks": ("N2 Every 5 min: new POs get a signed supplier link sent to the owner (R2)", 6),
    "shivN2supplierPage": ("N2 Supplier opens the link: phone form, no login (R2)", 6),
    "shivN2supplierSubmit": ("N2 Supplier confirms: on time recorded; late/short -> owner alert with backup supplier options (R2, R5)", 6),
    "shivPA1mobileJobs": ("PA1 Power Apps -> Power Automate -> n8n: operator's open job cards (structured reply)", 3),
    "shivPA2mobileProgress": ("PA2 Power Apps -> Power Automate -> n8n: cumulative progress; supervisor approves on Telegram before posting (R4)", 3),
    "shivN5ownerDigest": ("N5 Make.com schedules 09:00; n8n counts orders, POs, job reports, receivables ageing and sends the owner digest (R5)", 2),
    "shivP1receivables": ("P1a Daily: invoices at day 15/45 proposed to owner; Approve -> statement link with MSMED interest to forward (R5)", 3),
    "shivP1statement": ("P1a Buyer statement page: outstanding, days, MSMED s.16 interest, 43B(h) note", 3),
    "shivP1priceAlert": ("P1b Hourly: purchase rate >10% above costing basis -> owner alert with extra cost", 3),
    "shivP1costing": ("P1b Profit per order: BOM estimate vs actual material + approved labour", 3),
    "shivP2eudr": ("P2a EUDR pack per dispatch: lots -> species, country, plot geolocation, harvest, legality; CSV + GeoJSON", 4),
    "shivP2usage": ("P2b Daily adoption watch: people idle 48h with work waiting -> champion + owner", 2),
    "shivP3cash": ("P3a 13-week cash forecast: invoices + confirmed orders in; bills, POs, wages, overhead out; stress test a late customer", 3),
    "shivP3wages": ("P3b Piece-rate wages: supervisor-approved qty x standard minutes (BOM) x hourly wage; CSV for payroll", 3),
    "shivP3scorecard": ("P3c Scorecard: case-brief baseline vs target vs measured live from ERPNext", 2),
    "shivKeepAwake": ("Keep awake: pings itself every 10 min so Render's free tier never sleeps", 1),
}
nodes, conns = [], {}
for row, (wid, wf) in enumerate(WF.items()):
    y = row * 260
    text, color = NOTES.get(wid, (wf["name"], 7))
    nodes.append({"id": str(uuid.uuid5(uuid.NAMESPACE_URL, "note" + wid)), "name": f"Note {wid}", "type": "n8n-nodes-base.stickyNote",
                  "typeVersion": 1, "position": [-40, y - 60],
                  "parameters": {"content": f"## {wf['name']}\n{text}", "width": 1340, "height": 230, "color": color}})
    for n in wf["nodes"]:
        m = dict(n); m["position"] = [n["position"][0], y + 40]
        nodes.append(m)
    conns.update(wf["connections"])
ALL = {"name": "Shivalik automation hub (all flows, overview - keep INACTIVE)", "nodes": nodes, "connections": conns,
       "active": False, "settings": {"executionOrder": "v1"}, "pinData": {}, "tags": []}
(D / "shivalik_all_flows_combined.json").write_text(json.dumps(ALL, indent=1), encoding="utf-8")
print("wrote", D / "shivalik_all_flows_combined.json", f"({len(nodes)} nodes)")
