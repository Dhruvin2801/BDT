"""Remove all demo transactions, keep masters and the opening stock. Safe to re-run.
Cancels submitted documents newest-first, then deletes them. Usage: python reset_demo.py
"""
from erp import *

ORDER = ["Payment Entry", "Sales Invoice", "Delivery Note", "Stock Entry", "Job Card",
         "Work Order", "Purchase Invoice", "Purchase Receipt", "Quality Inspection", "Purchase Order", "Supplier Quotation",
         "Request for Quotation", "Material Request", "Production Plan", "Sales Order"]
KEEP_BATCHES = {"WD01-S01-261110"}


def wipe(doctype):
    n = kept = 0
    for d in lst(doctype, [["docstatus", "!=", 2]], fields=("name", "docstatus"), order_by="creation desc"):
        try:
            if d["docstatus"] == 1:
                cancel(doctype, d["name"])
            n += 1
            try:
                delete(doctype, d["name"])
            except ERPError:
                kept += 1  # cancelled documents linked to other cancelled ones stay as audit trail
        except ERPError as e:
            print(f"   ! {doctype} {d['name']}: {str(e)[:200]}")
    if n:
        print(f"- {doctype}: {n} cancelled" + (f" ({kept} kept as cancelled audit trail)" if kept else ""))


if __name__ == "__main__":
    for _ in range(2):  # second pass clears documents that were linked to each other
        for dt_ in ORDER:
            wipe(dt_)
    for b in lst("Batch"):
        if b["name"] not in KEEP_BATCHES and not b["name"].endswith("-261110"):
            try:
                delete("Batch", b["name"]); print(f"- Batch {b['name']}")
            except ERPError as e:
                print(f"   = Batch {b['name']} kept (has stock history; harmless, reused next run)")
    f = ROOT / "data" / "demo_state.json"
    if f.exists():
        f.unlink()
    import verify_masters  # noqa: re-checks stock equals the opening snapshot
