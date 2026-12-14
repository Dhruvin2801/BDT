"""Add extra open shop-floor tasks for a live demo (no reset, nothing deleted).
Creates small work orders (not tied to a sales order), finishes the earlier steps where needed so the wanted step is READY,
and leaves one cutting report 'Awaiting review' so /pending (Telegram) and Approvals (Power Apps) have something to show.
Usage: python scripts/add_demo_jobs.py
Ready steps are matched to the demo people: Cutting = Mohan Lal (Telegram /as artisan, Satbir) and Amit Singh (Shagnik);
Finishing = Ajay Gupta (Nishant) and Raju Das.
"""
import datetime as dt
import test_spine as T
from erp import insert, submit, get, lst, update, call

TODAY = dt.date.today()
JOBS = [("TR-01", 20, 0), ("BX-01", 12, 0), ("SH-01", 10, 3), ("TR-02", 20, 3)]  # (item, qty, finish steps up to this sequence)

T.CLOCK["t"] = dt.datetime.combine(TODAY - dt.timedelta(days=1), dt.time(9, 0))  # finished steps go on yesterday: today is blocked by the planned schedule
made = []
for item, qty, upto in JOBS:
    bom = get("BOM", T.default_bom(item))
    ops = [{"operation": o["operation"], "workstation": o["workstation"], "sequence_id": i + 1,
            "time_in_mins": o["time_in_mins"] * qty / bom["quantity"], "description": o.get("description") or "",
            "bom": bom["name"], "status": "Pending"} for i, o in enumerate(bom["operations"])]
    d = insert("Work Order", {"production_item": item, "bom_no": bom["name"], "qty": qty, "company": T.COMPANY,
                              "wip_warehouse": T.WIP, "fg_warehouse": T.FG, "source_warehouse": T.RM,
                              "planned_start_date": f"{TODAY + dt.timedelta(days=1)} 09:00:00", "operations": ops})
    wo = submit("Work Order", d["name"])["name"]
    if upto:
        T.job_cards_complete(wo, qty, upto_seq=upto)
    nxt = lst("Job Card", [["work_order", "=", wo], ["docstatus", "=", 0]], ("name", "operation", "workstation", "sequence_id"), order_by="sequence_id asc")[0]
    made.append((wo, item, qty, nxt))
    print(f"{wo}  {item} x{qty}  ready: {nxt['name']} {nxt['operation']} @ {nxt['workstation']}")

# one report waiting for the supervisor (first new cutting task, 10 done)
wo, item, qty, jc = next(m for m in made if m[3]["workstation"] == "Cutting")
update("Job Card", jc["name"], {"shivalik_reported_qty": 10, "shivalik_reported_by": "Amit Singh (demo setup)", "shivalik_review_status": "Awaiting review"})
print(f"awaiting review: {jc['name']} 10/{qty} ({item}, Cutting) - approve it with /pending or in Power Apps > Approvals")
