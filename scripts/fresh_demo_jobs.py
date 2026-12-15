"""Fresh shop-floor jobs for the class demo: 2 ready jobs for each of the 3 demo artisans, each in a different trade.
  Amit Singh  (Shagnik, Power Apps)       - Cutting                : CO-01 coasters, PF-01 photo frames
  Mohan Lal   (Satbir, Telegram /as artisan) - Carving and Engraving : BX-01 boxes, WS-01 wall shelf
  Ajay Gupta  (Nishant, Power Apps)       - Finishing              : HK-01 hooks, SH-01 shelves
Earlier steps are finished (logged yesterday) so the artisan's step is READY. Sets Mohan Lal's workstation to Carving.
Run after removing old jobs (all open Work Orders cancelled). Usage: python scripts/fresh_demo_jobs.py
"""
import datetime as dt
import test_spine as T
from erp import insert, submit, get, lst, update

TODAY = dt.date.today()
JOBS = [  # (artisan, item, qty, finish steps before the artisan's step)
    ("Amit Singh", "CO-01", 25, 0), ("Amit Singh", "PF-01", 15, 0),
    ("Mohan Lal", "BX-01", 12, 2), ("Mohan Lal", "WS-01", 10, 2),
    ("Ajay Gupta", "HK-01", 30, 3), ("Ajay Gupta", "SH-01", 10, 3),
]

update("Employee", "HR-EMP-00005", {"shivalik_workstation": "Carving and Engraving"})
T.CLOCK["t"] = dt.datetime.combine(TODAY - dt.timedelta(days=1), dt.time(9, 0))
for who, item, qty, upto in JOBS:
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
    nxt = lst("Job Card", [["work_order", "=", wo], ["docstatus", "=", 0]], ("name", "operation", "workstation"), order_by="sequence_id asc")[0]
    print(f"{who:11} {wo}  {item} x{qty}  ready: {nxt['name']} {nxt['operation']} @ {nxt['workstation']}")
