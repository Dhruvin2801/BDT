"""Verify ERPNext masters against the Excel: counts, stock balance, BOM cost, demo shortage."""
from load_masters import rows, RM, FG
from erp import *
ok = True
def chk(label, cond, detail=""):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + label + (f"  {detail}" if detail else ""))

items = {i["name"] for i in lst("Item")}
chk("29 items", len(items) == 29, len(items))
chk("6 suppliers / 6 customers", len(lst("Supplier")) == 6 and len(lst("Customer")) == 6)
boms = lst("BOM", [["docstatus", "=", 1], ["is_default", "=", 1]], fields=("name", "item", "quantity", "total_cost"))
chk("10 default BOMs submitted", len(boms) == 10)
bins = {(b["item_code"], b["warehouse"]): b["actual_qty"] for b in lst("Bin", fields=("item_code", "warehouse", "actual_qty"))}
bad = []
for r in rows("Opening_Stock"):
    code = r["Item / SKU"]
    if not code or code not in items: continue
    wh = FG if r["Warehouse"] == "Finished Goods" else RM
    if abs(bins.get((code, wh), 0) - float(r["Qty (stock UOM)"] or 0)) > 1e-6: bad.append(code)
chk("stock = Excel opening stock (all items)", not bad, bad)
b = lst("Batch", [["item", "=", "WD-01"]], fields=("name", "batch_qty"))
chk("timber batch WD01-S01-261110 holds 8 boards", any(x["name"] == "WD01-S01-261110" and x["batch_qty"] == 8 for x in b), b)
# demo shortage recomputed from ERPNext BOMs
need = {}
for sku, qty in [("TR-02", 50), ("HK-01", 30)]:
    bom = get("BOM", next(x["name"] for x in boms if x["item"] == sku))
    for it in bom["items"]:
        need[it["item_code"]] = need.get(it["item_code"], 0) + it["stock_qty"] / bom["quantity"] * qty
short = {k: round(v - bins.get((k, RM), 0), 3) for k, v in need.items() if v - bins.get((k, RM), 0) > 1e-6}
chk("demo shortages from ERPNext = WD-01 4, HW-01 10, PK-02 5", short == {"WD-01": 4, "HW-01": 10, "PK-02": 5}, short)
for x in sorted(boms, key=lambda x: x["item"]):
    print(f"   BOM {x['item']}: qty {x['quantity']:g}, total cost Rs {x['total_cost']:.2f}")
print("\nALL PASS" if ok else "\nSOME CHECKS FAILED")
