"""Demo data for the P1/P2 features (synthetic, idempotent):
- two older unpaid invoices for the distributor (20 and 50 days old) so receivables ageing, reminders and MSMED interest show
- timber lot passport fields incl. EUDR plot geolocation and moisture at 3 points
- supervisor E02 named system champion
Usage: python scripts/demo_money.py
"""
import datetime as dt
from erp import *

today = dt.date.today()
so = lst("Sales Order", [["docstatus", "=", 1]], ["name", "customer"])
cust = so[0]["customer"] if so else lst("Customer", [], ["name"])[0]["name"]

for days, item, qty in [(20, "TR-02", 10), (50, "HK-01", 12)]:
    tag = f"DEMO-AGE-{days}"
    if lst("Sales Invoice", [["remarks", "like", f"%{tag}%"], ["docstatus", "=", 1]]):
        print("= invoice", tag); continue
    d = (today - dt.timedelta(days=days)).isoformat()
    rate = (lst("Item Price", [["item_code", "=", item], ["price_list", "=", "Standard Selling"]], ["price_list_rate"]) or [{"price_list_rate": 500}])[0]["price_list_rate"]
    si = insert("Sales Invoice", {"customer": cust, "company": "Shivalik Woodcraft Works", "set_posting_time": 1, "posting_date": d,
                                  "due_date": (today - dt.timedelta(days=days - 15)).isoformat(), "remarks": f"{tag} earlier order (demo receivable)",
                                  "items": [{"item_code": item, "qty": qty, "rate": rate}]})
    submit("Sales Invoice", si["name"]); print("+ invoice", si["name"], d, tag)

LOTS = {  # synthetic but plausible Saharanpur-region sources
    "WD-01": ("Mangifera indica (mango)", "Saharanpur, Uttar Pradesh", 29.9640, 77.5460, "Oct-Nov 2026"),
    "WD-02": ("Acacia nilotica (babul)", "Muzaffarnagar, Uttar Pradesh", 29.4727, 77.7085, "Sep-Oct 2026"),
    "WD-03": ("Mangifera indica (mango)", "Yamunanagar, Haryana", 30.1290, 77.2674, "Oct 2026"),
    "PL-01": ("Populus deltoides (poplar) plywood", "Yamunanagar, Haryana", 30.1290, 77.2674, "2026"),
}
for b in lst("Batch", [], ["name", "item"]):
    if b["item"] not in LOTS: continue
    sp, dist, lat, lon, hv = LOTS[b["item"]]
    n = sum(map(ord, b["name"])) % 7
    update("Batch", b["name"], {"shivalik_species": sp, "shivalik_origin_district": dist, "shivalik_harvest_country": "India",
                                "shivalik_plot_lat": round(lat + n * 0.003, 4), "shivalik_plot_lon": round(lon + n * 0.003, 4),
                                "shivalik_harvest_period": hv, "shivalik_transit_pass": f"UP-TP-{b['name'][-6:]} (demo)",
                                "shivalik_moisture_receipt": 14 + n % 3, "shivalik_moisture_seasoned": 10 + n % 2, "shivalik_moisture_dispatch": 9 + n % 2})
    print("= lot passport", b["name"])

e02 = lst("Employee", [["employee_number", "=", "E02"]])[0]["name"]
update("Employee", e02, {"shivalik_champion": 1}); print("= champion", e02)
