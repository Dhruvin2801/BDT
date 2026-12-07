"""Class demo: act as the distributor and send a new order to n8n (module 1). The owner gets it on Telegram with Confirm / Change.
Usage: python scripts/demo_order.py            -> 50 TR-02 + 30 HK-01 from C01, ref DEMO-<time>
       python scripts/demo_order.py TR-02=20    -> custom items
Prints n8n's reply (order number, shortages, suggested date) and the distributor's status link.
"""
import pathlib, sys, time, requests
from dotenv import dotenv_values

E = dotenv_values(pathlib.Path(__file__).resolve().parents[1] / ".env")
B = E["RENDER_URL"].rstrip("/")
items = [{"sku": a.split("=")[0], "qty": int(a.split("=")[1])} for a in sys.argv[1:]] or [{"sku": "TR-02", "qty": 50}, {"sku": "HK-01", "qty": 30}]
ref = "DEMO-" + time.strftime("%d%H%M")
print("waking n8n…"); requests.get(B + "/healthz", timeout=120)
r = requests.post(B + "/webhook/n1-order", headers={"x-api-key": E["N1_API_KEY"]},
                  json={"distributor_id": "C01", "order_ref": ref, "items": items}, timeout=180)
print(r.status_code)
print(r.text[:1500])
print(f"\nStatus link for the distributor: {B}/webhook/n1-status?distributor_id=C01&order_ref={ref}")
