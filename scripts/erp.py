"""Small ERPNext REST helper. Reads ERP_URL / ERP_API_KEY / ERP_API_SECRET from ../.env. Never prints secrets."""
import json, os, pathlib, urllib.parse
import requests

ROOT = pathlib.Path(__file__).resolve().parent.parent
for line in ((ROOT / ".env").read_text().splitlines() if (ROOT / ".env").exists() else []):  # GitHub Actions: env from secrets
    if "=" in line and not line.strip().startswith("#"):
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())

URL = os.environ["ERP_URL"].rstrip("/")
S = requests.Session()
S.headers.update({"Authorization": f"token {os.environ['ERP_API_KEY']}:{os.environ['ERP_API_SECRET']}",
                  "Content-Type": "application/json", "Accept": "application/json"})
COMPANY = "Shivalik Woodcraft Works"
ABBR = "S"


class ERPError(Exception):
    pass


def _check(r):
    if r.status_code >= 400:
        try:
            j = r.json()
            msg = j.get("exception") or j.get("_server_messages") or j
        except Exception:
            msg = r.text[:500]
        raise ERPError(f"{r.status_code} {r.request.method} {r.url.split('?')[0]}: {str(msg)[:600]}")
    return r.json()


def q(doctype):
    return urllib.parse.quote(doctype)


def get(doctype, name):
    r = S.get(f"{URL}/api/resource/{q(doctype)}/{q(name)}")
    if r.status_code == 404:
        return None
    return _check(r)["data"]


def exists(doctype, name):
    r = S.get(f"{URL}/api/resource/{q(doctype)}/{q(name)}", params={"fields": '["name"]'})
    return r.status_code == 200


def lst(doctype, filters=None, fields=("name",), limit=1000, order_by=None):
    p = {"fields": json.dumps(list(fields)), "limit_page_length": limit}
    if filters:
        p["filters"] = json.dumps(filters)
    if order_by:
        p["order_by"] = order_by
    return _check(S.get(f"{URL}/api/resource/{q(doctype)}", params=p))["data"]


def insert(doctype, data):
    return _check(S.post(f"{URL}/api/resource/{q(doctype)}", data=json.dumps(data)))["data"]


def update(doctype, name, data):
    return _check(S.put(f"{URL}/api/resource/{q(doctype)}/{q(name)}", data=json.dumps(data)))["data"]


def submit(doctype, name):
    doc = get(doctype, name)
    if doc["docstatus"] == 1:
        return doc
    return _check(S.post(f"{URL}/api/method/frappe.client.submit", data=json.dumps({"doc": doc})))["message"]


def cancel(doctype, name):
    return _check(S.post(f"{URL}/api/method/frappe.client.cancel",
                         data=json.dumps({"doctype": doctype, "name": name})))


def delete(doctype, name):
    return _check(S.delete(f"{URL}/api/resource/{q(doctype)}/{q(name)}"))


def call(method, **kw):
    return _check(S.post(f"{URL}/api/method/{method}", data=json.dumps(kw))).get("message")


def ensure(doctype, name, data, update_existing=False):
    """Create if missing. Returns (doc, created?)."""
    if exists(doctype, name):
        if update_existing:
            return update(doctype, name, data), False
        return get(doctype, name), False
    return insert(doctype, data), True
