"""Phase 1: load Shivalik master data from data/BDT_Wooden_Decor_Inventory.xlsx into ERPNext.
Idempotent: re-running skips what already exists. Usage: python scripts/load_masters.py [section ...]
"""
import sys, pathlib
import openpyxl
from erp import *  # noqa

XLSX = ROOT / "data" / "BDT_Wooden_Decor_Inventory.xlsx"
wb = openpyxl.load_workbook(XLSX, data_only=True)
W = lambda n: f"{n} - {ABBR}"
RM, WIP, FG, REJ = W("Raw Material"), W("Work In Progress"), W("Finished Goods"), W("Rejected")


def rows(sheet):
    ws = wb[sheet]
    it = ws.iter_rows(values_only=True)
    hdr = [h for h in next(it)]
    out = []
    for r in it:
        if r[0] is None:
            continue
        out.append(dict(zip(hdr, r)))
    return out


LOG = []
def log(kind, name, created):
    LOG.append((kind, name, created))
    print(("+ " if created else "= ") + f"{kind}: {name}")


# ---------- basics ----------
UOMS = {"Board": 0, "Sheet": 0, "Each": 1, "Set": 1, "mL": 0, "g": 0}
CAT_GROUP = {"Timber": "Timber", "Finishing": "Finishing Materials", "Hardware": "Hardware",
             "Frame parts": "Frame Parts", "Packaging": "Packaging"}
HSN_PREFIX = {"TR": "4419", "CO": "4419", "PF": "4414", "BX": "4420", "HK": "4420", "SH": "9403", "WS": "4420",
              "WD": "4407", "PL": "4412", "FN-01": "3208", "FN-02": "3208", "FN-03": "3506", "FN-04": "6805",
              "HW-04": "7318", "HW": "8302", "FR-03": "5602", "FR": "3920", "PK": "4819"}
_hsn_cache = {}


def hsn_for(code):
    pre = next((HSN_PREFIX[k] for k in sorted(HSN_PREFIX, key=len, reverse=True) if code.startswith(k)), None)
    if not pre:
        return None
    if pre not in _hsn_cache:
        found = lst("GST HSN Code", [["name", "like", pre + "%"]], limit=50)
        names = sorted((f["name"] for f in found), key=lambda n: (len(n) < 6, len(n), n))
        _hsn_cache[pre] = next((n for n in names if len(n) >= 6), names[0] if names else None)
    return _hsn_cache[pre]


def basics():
    for u, whole in UOMS.items():
        _, c = ensure("UOM", u, {"uom_name": u, "must_be_whole_number": whole}, update_existing=True); log("UOM", u, c)
    for g in ["Finished Goods"] + list(CAT_GROUP.values()):
        parent = "Products" if g == "Finished Goods" else "Raw Material"
        _, c = ensure("Item Group", g, {"item_group_name": g, "parent_item_group": parent}); log("Item Group", g, c)
    for w in ["Raw Material", "Rejected"]:
        _, c = ensure("Warehouse", W(w), {"warehouse_name": w, "company": COMPANY, "parent_warehouse": W("All Warehouses")})
        log("Warehouse", W(w), c)
    for g in ["Distributor", "Retailer", "Online Reseller"]:
        _, c = ensure("Customer Group", g, {"customer_group_name": g, "parent_customer_group": "All Customer Groups"})
        log("Customer Group", g, c)
    for g in ["Timber", "Finishing", "Frame Components", "Packaging"]:
        _, c = ensure("Supplier Group", g, {"supplier_group_name": g, "parent_supplier_group": "All Supplier Groups"})
        log("Supplier Group", g, c)
    for days in [7, 15, 30, 45]:
        term = f"Net {days}"
        ensure("Payment Term", term, {"payment_term_name": term, "due_date_based_on": "Day(s) after invoice date",
                                      "credit_days": days, "invoice_portion": 100})
        _, c = ensure("Payment Terms Template", term, {"template_name": term,
                      "terms": [{"payment_term": term, "invoice_portion": 100, "credit_days": days,
                                 "due_date_based_on": "Day(s) after invoice date"}]})
        log("Payment Terms", term, c)
    # defaults: stock + manufacturing
    update("Stock Settings", "Stock Settings", {"default_warehouse": RM, "auto_indent": 0, "valuation_method": "FIFO",
                                             "enable_serial_and_batch_no_for_item": 1, "use_serial_batch_fields": 1,
                                             "auto_create_serial_and_batch_bundle_for_outward": 1})
    update("Manufacturing Settings", "Manufacturing Settings",
           {"default_wip_warehouse": WIP, "default_fg_warehouse": FG, "backflush_raw_materials_based_on": "BOM",
            "material_consumption": 0})
    print("= settings: stock default warehouse, auto material request OFF (R6), manufacturing defaults")


# ---------- items ----------
def items():
    sup_items = rows("Supplier_Items")
    for r in rows("Purchased_Items"):
        code = r["Item code"]
        conv = float(r["Stock units per purchase unit"] or 1)
        pref = next((s for s in sup_items if s["Item code"] == code and s["Preferred?"] == "Yes"), None)
        timber = r["Category"] == "Timber"
        data = {
            "item_code": code, "item_name": code + " " + r["Description"][:100],
            "description": r["Description"], "item_group": CAT_GROUP[r["Category"]],
            "stock_uom": r["Stock UOM"], "is_stock_item": 1, "is_purchase_item": 1, "is_sales_item": 0,
            "include_item_in_manufacturing": 0 if code == "FN-04" else 1,
            "valuation_rate": float(r["Standard price (Rs / stock UOM)"]),
            "lead_time_days": int(pref["Lead time (working days)"]) if pref else 0,
            "has_batch_no": 1 if r["Batch tracked?"] == "Yes" else 0,
            "create_new_batch": 1 if r["Batch tracked?"] == "Yes" else 0,
            "batch_number_series": (code.replace("-", "") + "-.YY.MM.-.###") if timber else None,
            "gst_hsn_code": hsn_for(code),
            "reorder_levels": [{"warehouse": RM, "warehouse_reorder_level": float(r["Reorder level (stock UOM)"]),
                                "warehouse_reorder_qty": float(r["Reorder qty (stock UOM)"]),
                                "material_request_type": "Purchase"}],
            "supplier_items": [{"supplier": s["Supplier ID"]} for s in sup_items if s["Item code"] == code],
        }
        if r["Purchase UOM"] != r["Stock UOM"]:
            ensure("UOM", r["Purchase UOM"], {"uom_name": r["Purchase UOM"], "must_be_whole_number": 1})
            data["purchase_uom"] = r["Purchase UOM"]
            data["uoms"] = [{"uom": r["Stock UOM"], "conversion_factor": 1},
                            {"uom": r["Purchase UOM"], "conversion_factor": conv}]
        data["description"] += f" | Two-bin manual control: {r['Two-bin manual control?']} (R6)"
        _, c = ensure("Item", code, data); log("Item", code, c)
    for r in rows("Finished_Items"):
        code = r["SKU"]
        data = {"item_code": code, "item_name": f"{code} {r['Product']}",
                "description": f"{r['Product']}: {r['Size / spec']}, {r['Main wood']}",
                "item_group": "Finished Goods", "stock_uom": "Set" if r["Stock unit"] == "Set" else "Each",
                "is_stock_item": 1, "is_purchase_item": 0, "is_sales_item": 1, "include_item_in_manufacturing": 1,
                "valuation_rate": round(float(r["Direct cost / unit (Rs)"]), 2),
                "standard_rate": float(r["Distributor price (Rs, ex-GST)"]),
                "gst_hsn_code": hsn_for(code)}
        _, c = ensure("Item", code, data); log("Item", code, c)


# ---------- parties ----------
def parties():
    for r in rows("Suppliers"):
        sid = r["Supplier ID"]
        grp = {"Primary timber": "Timber", "Backup timber": "Timber", "Hardware": "Hardware",
               "Frame components": "Frame Components", "Packaging": "Packaging", "Finishing": "Finishing"}[r["Role"]]
        terms = {"30 days": "Net 30", "15 days": "Net 15", "Advance / 7 days": "Net 7"}.get(r["Payment terms"], "Net 30")
        _, c = ensure("Supplier", sid, {"name": sid, "supplier_name": sid, "supplier_group": grp,
                                         "supplier_type": "Company", "country": "India", "payment_terms": terms,
                                         "supplier_details": f"{r['Name (fictional)']}, {r['City']}. Role: {r['Role']}. "
                                                             f"Quoted lead time {r['Quoted lead time (working days)']} working days. SYNTHETIC."})
        log("Supplier", sid, c)
        if c:  # make the ID the name (naming may be by supplier_name)
            pass
    for r in rows("Customers"):
        cid = r["Customer ID"]
        grp = {"Distributor": "Distributor", "Retailer": "Retailer", "Online reseller": "Online Reseller"}[r["Type"]]
        _, c = ensure("Customer", cid, {"customer_name": cid, "customer_group": grp, "customer_type": "Company",
                                         "territory": "India", "payment_terms": f"Net {int(r['Credit terms (days)'])}",
                                         "credit_limits": [{"company": COMPANY, "credit_limit": float(r["Credit limit (Rs)"])}],
                                         "customer_details": f"{r['Name (fictional)']}, {r['City']}. SYNTHETIC."})
        log("Customer", cid, c)


# ---------- prices ----------
def prices():
    have = {(p["item_code"], p["price_list"], p.get("supplier") or p.get("customer") or "")
            for p in lst("Item Price", fields=("item_code", "price_list", "supplier", "customer"))}
    for s in rows("Supplier_Items"):
        key = (s["Item code"], "Standard Buying", s["Supplier ID"])
        if key in have:
            log("Item Price", "/".join(key), False); continue
        insert("Item Price", {"item_code": s["Item code"], "price_list": "Standard Buying", "supplier": s["Supplier ID"],
                              "price_list_rate": float(s["Price (Rs / stock UOM, ex-GST)"]),
                              "note": f"MOQ {s['Minimum order qty (stock UOM)']}, lead {s['Lead time (working days)']} wd, "
                                      f"preferred={s['Preferred?']}"})
        log("Item Price", "/".join(key), True)
    for r in rows("Finished_Items"):
        key = (r["SKU"], "Standard Selling", "")
        if key in have:
            log("Item Price", "/".join(key), False); continue
        insert("Item Price", {"item_code": r["SKU"], "price_list": "Standard Selling",
                              "price_list_rate": float(r["Distributor price (Rs, ex-GST)"])})
        log("Item Price", "/".join(key), True)


# ---------- workstations, operations ----------
WS_NAME = {"Drying/curing": "Drying and Curing", "Carving & engraving": "Carving and Engraving"}


def operations():
    rate_per_person_hr = 16250.86 / 26 / 8  # skilled UP Zone II
    for r in rows("Workstations"):
        name = WS_NAME.get(r["Workstation"], r["Workstation"])
        people = float(r["People assigned"] or 0)
        _, c = ensure("Workstation", name, {"workstation_name": name, "production_capacity": max(int(people), 1),
                                             "hour_rate_labour": round(rate_per_person_hr * people, 2),
                                             "description": f"{people:g} people, capacity {r['Capacity (hours / week)']} h/week. {r['Notes'] or ''}"})
        log("Workstation", name, c)
    for op in sorted({r["Operation"] for r in rows("Routing")}):
        ws = next(WS_NAME.get(r["Workstation"], r["Workstation"]) for r in rows("Routing") if r["Operation"] == op)
        nm = op.replace("/", "-")
        _, c = ensure("Operation", nm, {"name": nm, "workstation": ws}); log("Operation", nm, c)


# ---------- BOMs ----------
def boms():
    routing = rows("Routing")
    bom_rows = rows("BOM")
    for sku in dict.fromkeys(r["Finished SKU"] for r in bom_rows):
        existing = lst("BOM", [["item", "=", sku], ["docstatus", "=", 1], ["is_default", "=", 1]])
        if existing:
            log("BOM", existing[0]["name"], False); continue
        drafts = lst("BOM", [["item", "=", sku], ["docstatus", "=", 0]])
        for d in drafts:
            delete("BOM", d["name"])
        lines = [r for r in bom_rows if r["Finished SKU"] == sku]
        qty = float(lines[0]["BOM quantity (units made)"])
        ops = []
        for r in sorted((x for x in routing if x["SKU"] == sku), key=lambda x: x["Seq"]):
            wait_h = float(r["Wait hours after (drying)"] or 0)
            mins = float(r["Setup minutes (per batch)"] or 0) + float(r["Run minutes per unit"] or 0) * qty
            if wait_h:
                mins = wait_h * 60
            ops.append({"operation": r["Operation"].replace("/", "-"),
                        "workstation": WS_NAME.get(r["Workstation"], r["Workstation"]),
                        "time_in_mins": round(mins, 2),
                        "description": "Waiting time only, no labour" if wait_h else ""})
        doc = insert("BOM", {"item": sku, "company": COMPANY, "quantity": qty, "is_active": 1, "is_default": 1,
                             "with_operations": 1, "rm_cost_as_per": "Valuation Rate", "currency": "INR",
                             "items": [{"item_code": r["Component"], "qty": float(r["Qty per BOM"])} for r in lines],
                             "operations": ops})
        submit("BOM", doc["name"]); log("BOM", doc["name"], True)


# ---------- opening stock ----------
def opening_stock():
    if lst("Stock Reconciliation", [["purpose", "=", "Opening Stock"], ["docstatus", "=", 1]]):
        log("Opening Stock", "already posted", False); return
    lines = []
    for r in rows("Opening_Stock"):
        code = r["Item / SKU"]
        if not code or code.startswith("Total") or code.startswith("Snapshot"):
            continue
        qty = float(r["Qty (stock UOM)"] or 0)
        if qty <= 0:
            continue
        wh = FG if r["Warehouse"] == "Finished Goods" else RM
        line = {"item_code": code, "warehouse": wh, "qty": qty, "valuation_rate": round(float(r["Valuation rate (Rs)"]), 4)}
        if r["Batch no."]:
            ensure("Batch", r["Batch no."], {"batch_id": r["Batch no."], "item": code,
                                             "description": "Opening lot from S01, received 10 Nov 2026 (synthetic)"})
            line.update({"use_serial_batch_fields": 1, "batch_no": r["Batch no."]})
        lines.append(line)
    doc = insert("Stock Reconciliation", {"company": COMPANY, "purpose": "Opening Stock", "set_posting_time": 1,
                                          "posting_date": "2026-11-16", "posting_time": "08:00:00",
                                          "expense_account": f"Temporary Opening - {ABBR}", "items": lines})
    submit("Stock Reconciliation", doc["name"]); log("Opening Stock", doc["name"] + f" ({len(lines)} lines)", True)


def employees():
    ROLE = {"Owner": "Owner", "Supervisor": "Supervisor", "Accountant (part-time)": "Accountant"}
    for r in rows("Employees"):
        eid = r["Emp ID"]
        if not eid or not str(eid).startswith("E"):
            continue
        desig = r["Role"].replace(" (part-time)", "").replace(" (carver)", "")
        ensure("Designation", desig, {"designation_name": desig})
        if lst("Employee", [["employee_number", "=", eid]]):
            log("Employee", eid, False); continue
        first, _, last = r["Name (fictional)"].partition(" ")
        insert("Employee", {"employee_number": eid, "first_name": first, "last_name": last, "company": COMPANY,
                            "gender": "Prefer not to say", "date_of_birth": "1990-01-01", "date_of_joining": "2020-04-01",
                            "designation": desig, "status": "Active",
                            "shivalik_bot_role": ROLE.get(r["Role"], "Artisan"),
                            "bio": f"Workstation: {r['Workstation'] or '-'}; wage category {r['Wage category']}. SYNTHETIC person."})
        log("Employee", eid, True)


SECTIONS = {"basics": basics, "items": items, "parties": parties, "prices": prices,
            "operations": operations, "boms": boms, "opening_stock": opening_stock, "employees": employees}

if __name__ == "__main__":
    for s in (sys.argv[1:] or SECTIONS):
        print(f"\n### {s}")
        SECTIONS[s]()
    made = sum(1 for _, _, c in LOG if c)
    print(f"\nDone: {made} created, {len(LOG) - made} already existed.")
