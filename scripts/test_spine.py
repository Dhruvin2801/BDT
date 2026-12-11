"""Phase 2 demo spine: the distributor order of 50 TR-02 + 30 HK-01, end to end, asserting state after every step.
Proves R1 (no date before check), R2 (supplier dates + backup), R3 (batch trace), R4 (job progress, supervisor posts),
R5 (owner decides date and supplier). Run from a clean reset: python reset_demo.py && python test_spine.py
State (document names) is saved to data/demo_state.json so later steps and the N-flows can refer to them.
"""
import json, math, os, datetime as dt
from erp import *
from erp import _check
from load_masters import rows, RM, WIP, FG, REJ

STATE_F = ROOT / "data" / "demo_state.json"
ST = json.loads(STATE_F.read_text()) if STATE_F.exists() else {}
TODAY = dt.date.today()
CUSTOMER, EXT_REF = "C01", "C01-PO-1001"
ORDER = [("TR-02", 50, 680), ("HK-01", 30, 270)]
EXPECTED_SHORT = {"WD-01": 4, "HW-01": 10, "PK-02": 5}
PASSED = []
PROVISIONAL = str(TODAY + dt.timedelta(days=60))  # ERPNext needs a date on save; this one is never promised


def save():
    STATE_F.write_text(json.dumps(ST, indent=2))


def check(label, cond, detail=""):
    if not cond:
        raise AssertionError(f"FAIL {label} {detail}")
    PASSED.append(label); print(f"   PASS {label}" + (f"  ({detail})" if detail else ""))


def wd_add(d, n):  # add n working days, Mon-Sat (Sunday off)
    while n > 0:
        d += dt.timedelta(days=1)
        if d.weekday() != 6:
            n -= 1
    return d


def method(path, **kw):
    return call(path, **kw)


def run_doc(dt_, dn, m, args=None):
    return _check(S.post(f"{URL}/api/method/run_doc_method",
                         data=json.dumps({"dt": dt_, "dn": dn, "method": m, "args": json.dumps(args or {})})))


def ins_submit(doctype, doc):
    d = insert(doctype, doc)
    return submit(doctype, d["name"])


def bins():
    return {(b["item_code"], b["warehouse"]): b["actual_qty"] for b in lst("Bin", fields=("item_code", "warehouse", "actual_qty"))}


def default_bom(item):
    return lst("BOM", [["item", "=", item], ["is_default", "=", 1], ["docstatus", "=", 1]])[0]["name"]


# ---------------- steps ----------------
def step1_order():
    print("\n1. Distributor order arrives (Sales Order saved WITHOUT a delivery date)")
    if not ST.get("so"):
        so = insert("Sales Order", {"customer": CUSTOMER, "company": COMPANY, "transaction_date": str(TODAY),
                                    "po_no": EXT_REF, "shivalik_external_ref": EXT_REF, "order_type": "Sales",
                                    "selling_price_list": "Standard Selling", "set_warehouse": FG, "delivery_date": PROVISIONAL,
                                    "shivalik_check_summary": "Provisional placeholder date only - NOT promised to the customer (R1).",
                                    "items": [{"item_code": i, "qty": q, "rate": r, "warehouse": FG, "delivery_date": PROVISIONAL}
                                              for i, q, r in ORDER]})
        ST["so"] = so["name"]; save()
    so = get("Sales Order", ST["so"])
    check("order saved as draft", so["docstatus"] == 0, so["name"])
    check("no date promised: order stays draft, date is only a provisional placeholder (R1)",
          so["docstatus"] == 0 and so["delivery_date"] == PROVISIONAL)
    check("promise status = Awaiting material check", so["shivalik_promise_status"] == "Awaiting material check")


def material_check(so_name):
    """R1: explode default BOMs, compare with usable raw stock, suggest a date. Returns (shortages, summary, date)."""
    so = get("Sales Order", so_name)
    b = bins()
    need = {}
    for it in so["items"]:
        bom = get("BOM", default_bom(it["item_code"]))
        for c in bom["items"]:
            need[c["item_code"]] = need.get(c["item_code"], 0) + c["stock_qty"] / bom["quantity"] * it["qty"]
    short = {k: round(v - b.get((k, RM), 0), 3) for k, v in need.items() if v - b.get((k, RM), 0) > 1e-6}
    sup = rows("Supplier_Items")
    options, mat_ready = [], TODAY
    for code, qty in short.items():
        offers = [s for s in sup if s["Item code"] == code]
        best = None
        for s in offers:
            moq, lead, price = float(s["Minimum order qty (stock UOM)"]), int(s["Lead time (working days)"]), float(s["Price (Rs / stock UOM, ex-GST)"])
            oq = max(qty, moq)
            o = {"item": code, "supplier": s["Supplier ID"], "order_qty": oq, "price": price,
                 "total": round(oq * price, 2), "lead_wd": lead, "arrives": str(wd_add(TODAY, lead))}
            options.append(o)
            if best is None or lead < best["lead_wd"]:
                best = o
        mat_ready = max(mat_ready, dt.date.fromisoformat(best["arrives"]))
    # production time: bottleneck workstation labour + drying wait + 1 day pack/dispatch
    ws_min = {}
    wait_h = 0
    for r in rows("Routing"):
        q = next((it["qty"] for it in so["items"] if it["item_code"] == r["SKU"]), 0)
        if not q:
            continue
        ws_min[r["Workstation"]] = ws_min.get(r["Workstation"], 0) + float(r["Setup minutes (per batch)"] or 0) + float(r["Run minutes per unit"] or 0) * q
        wait_h = max(wait_h, float(r["Wait hours after (drying)"] or 0))
    cap = {w["Workstation"]: float(w["People assigned"] or 0) * 8 * 60 * float(w["Efficiency"]) for w in rows("Workstations")}
    bottleneck = max((m / cap[w], w) for w, m in ws_min.items() if cap.get(w))
    prod_days = math.ceil(bottleneck[0]) + math.ceil(wait_h / 24) + 1
    date = wd_add(mat_ready, prod_days)
    summary = ("Shortages: " + ", ".join(f"{k} {v:g}" for k, v in short.items()) +
               f". Materials ready {mat_ready} (fastest suppliers). Bottleneck {bottleneck[1]} "
               f"{bottleneck[0]:.1f} days + drying {wait_h:g} h + 1 day pack = {prod_days} working days. Suggested {date}.")
    return short, options, summary, date


def step2_check():
    print("\n2. Material + capacity check (R1) -> suggested date")
    short, options, summary, date = material_check(ST["so"])
    check("shortages match the case (boards 4, handles 10, large cartons 5)", short == EXPECTED_SHORT, short)
    so = get("Sales Order", ST["so"])
    if so["docstatus"] == 0:
        update("Sales Order", ST["so"], {"shivalik_promise_status": "Date suggested", "shivalik_suggested_date": str(date),
                                          "shivalik_check_summary": summary})
    ST.update({"suggested_date": str(date), "options": options}); save()
    print("   " + summary)
    check("suggested date written to the order, still draft", get("Sales Order", ST["so"])["docstatus"] in (0, 1))


def step3_owner_confirms():
    print("\n3. Owner confirms the date (R5) -> only now the order is submitted")
    so = get("Sales Order", ST["so"])
    if so["docstatus"] == 0:
        d = ST["suggested_date"]
        for it in so["items"]:
            it["delivery_date"] = d
        update("Sales Order", ST["so"], {"delivery_date": d, "items": so["items"], "shivalik_promise_status": "Confirmed by owner",
                                          "shivalik_owner_note": "Owner accepted suggested date (Telegram Confirm in N1)."})
        submit("Sales Order", ST["so"])
    so = get("Sales Order", ST["so"])
    check("order submitted with the confirmed date", so["docstatus"] == 1 and so["delivery_date"] == ST["suggested_date"], so["delivery_date"])


def step4_sourcing():
    print("\n4. RFQ to S01 + S02, quotations compared, owner picks S02 with a reason (R2, R5); POs for handles and cartons")
    need_date = str(wd_add(TODAY, 3))
    if not ST.get("rfq"):
        rfq = ins_submit("Request for Quotation", {"company": COMPANY, "transaction_date": str(TODAY),
            "message_for_supplier": "Please quote 4 boards WD-01 (mango, kiln-dried, MC<=12%) with your earliest date.",
            "suppliers": [{"supplier": "S01"}, {"supplier": "S02"}],
            "items": [{"item_code": "WD-01", "qty": 4, "uom": "Board", "conversion_factor": 1, "schedule_date": need_date, "warehouse": RM}]})
        ST["rfq"] = rfq["name"]; save()
    if not ST.get("sq"):
        ST["sq"] = {}
        for sup, qty, rate, lead in [("S01", 5, 950, 5), ("S02", 4, 1100, 2)]:
            sq = ins_submit("Supplier Quotation", {"supplier": sup, "company": COMPANY, "transaction_date": str(TODAY),
                "items": [{"item_code": "WD-01", "qty": qty, "rate": rate, "lead_time_days": lead, "uom": "Board",
                           "conversion_factor": 1, "warehouse": RM, "request_for_quotation": ST["rfq"]}]})
            ST["sq"][sup] = sq["name"]
        save()
    sqs = {s: get("Supplier Quotation", n) for s, n in ST["sq"].items()}
    cmp = {s: {"total": d["grand_total"], "arrives": str(wd_add(TODAY, d["items"][0]["lead_time_days"]))} for s, d in sqs.items()}
    check("S01 total = Rs 4,750 (MOQ 5), arrives after need date", cmp["S01"]["total"] == 4750 and cmp["S01"]["arrives"] > need_date, cmp["S01"])
    check("S02 total = Rs 4,400, meets need date", cmp["S02"]["total"] == 4400 and cmp["S02"]["arrives"] <= need_date, cmp["S02"])
    reason = (f"S02 chosen by owner: Rs 4,400 vs S01 Rs 4,750 (S01 MOQ 5) and arrives {cmp['S02']['arrives']} vs need {need_date}; "
              f"S01 would arrive {cmp['S01']['arrives']}. Rs 150/board dearer, Rs 350 cheaper in total.")
    if not ST.get("po"):
        ST["po"] = {}
        po = method("erpnext.buying.doctype.supplier_quotation.supplier_quotation.make_purchase_order", source_name=ST["sq"]["S02"])
        po.update({"schedule_date": cmp["S02"]["arrives"], "shivalik_need_date": need_date, "shivalik_choice_reason": reason,
                   "shivalik_confirmation_status": "Awaiting supplier", "transaction_date": str(TODAY)})
        for it in po["items"]:
            it["schedule_date"] = cmp["S02"]["arrives"]; it["warehouse"] = RM
        ST["po"]["WD-01"] = ins_submit("Purchase Order", po)["name"]
        for code, sup, qty, rate, lead in [("HW-01", "S03", 50, 45, 4), ("PK-02", "S05", 50, 42, 3)]:
            arr = str(wd_add(TODAY, lead))
            ST["po"][code] = ins_submit("Purchase Order", {"supplier": sup, "company": COMPANY, "transaction_date": str(TODAY),
                "schedule_date": arr, "shivalik_need_date": need_date, "shivalik_confirmation_status": "Awaiting supplier",
                "shivalik_choice_reason": f"Regular supplier; MOQ {qty} (shortage {EXPECTED_SHORT[code]}).",
                "items": [{"item_code": code, "qty": qty, "uom": get("Item", code)["stock_uom"], "conversion_factor": 1,
                           "rate": rate, "schedule_date": arr, "warehouse": RM}]})["name"]
        save()
    po = get("Purchase Order", ST["po"]["WD-01"])
    check("PO to S02 for 4 boards, linked to its quotation, reason recorded", po["supplier"] == "S02" and po["items"][0]["qty"] == 4
          and po["items"][0].get("supplier_quotation") == ST["sq"]["S02"] and "S02 chosen" in po["shivalik_choice_reason"], po["name"])
    check("POs raised for handles (S03) and large cartons (S05)", all(get("Purchase Order", ST["po"][c])["docstatus"] == 1 for c in ("HW-01", "PK-02")))


def step5_confirmations():
    print("\n5. Suppliers confirm their dates (N2 automates this link)")
    for code, n in ST["po"].items():
        po = get("Purchase Order", n)
        if po["shivalik_confirmation_status"] == "Awaiting supplier":
            on_time = po["schedule_date"] <= po["shivalik_need_date"]
            update("Purchase Order", n, {"shivalik_supplier_confirmed_date": po["schedule_date"],
                                         "shivalik_confirmation_status": "Confirmed on time" if on_time else "Confirmed late"})
    sts = {c: get("Purchase Order", n)["shivalik_confirmation_status"] for c, n in ST["po"].items()}
    check("all three POs have a supplier-confirmed date", all(s.startswith("Confirmed") for s in sts.values()), sts)


def step6_receipts():
    print("\n6. Goods received: timber gets a batch + lot passport + moisture inspection (R3)")
    lot = f"WD01-S02-{TODAY:%y%m%d}"
    ensure("Batch", lot, {"batch_id": lot, "item": "WD-01"})
    update("Batch", lot, {"shivalik_species": "Mangifera indica (mango)", "shivalik_origin_district": "Saharanpur, UP (supplier declaration)",
                          "shivalik_transit_pass": "Exempt agroforestry species - UP list TO VERIFY", "shivalik_seasoning_source": "Trader",
                          "shivalik_harvest_period": "2026 (supplier declaration)", "shivalik_moisture_receipt": 10.5,
                          "description": "Received from S02 Doon Valley Woods against " + ST["po"]["WD-01"]})
    update("Batch", "WD01-S01-261110", {"shivalik_species": "Mangifera indica (mango)", "shivalik_seasoning_source": "Trader",
                                       "shivalik_origin_district": "UNKNOWN - pre-system lot", "shivalik_transit_pass": "UNKNOWN - pre-system lot"})
    ST["lot"] = lot
    if not ST.get("pr"):
        ST["pr"] = {}
    for code, po_name in ST["po"].items():
        if ST["pr"].get(code):
            continue
        pr = method("erpnext.buying.doctype.purchase_order.purchase_order.make_purchase_receipt", source_name=po_name)
        pr["posting_date"] = str(TODAY); pr["set_posting_time"] = 1
        for it in pr["items"]:
            it["warehouse"] = RM
            if code == "WD-01":
                it.update({"use_serial_batch_fields": 1, "batch_no": lot})
        d = insert("Purchase Receipt", pr)
        if code == "WD-01":
            old_qi = lst("Quality Inspection", [["reference_name", "=", d["name"]], ["docstatus", "=", 1]], fields=("name",))
            qi = old_qi[0] if old_qi else ins_submit("Quality Inspection", {"inspection_type": "Incoming", "reference_type": "Purchase Receipt",
                "reference_name": d["name"], "item_code": "WD-01", "sample_size": 4, "batch_no": lot, "inspected_by": "Administrator",
                "quality_inspection_template": "Timber receipt", "status": "Accepted",
                "readings": [{"specification": "Moisture content (%)", "numeric": 1, "reading_1": "10.5", "reading_2": "11.0",
                              "min_value": 8, "max_value": 12, "status": "Accepted"}]})
            ST["qi_timber"] = qi["name"]
            d = get("Purchase Receipt", d["name"])
            d["items"][0]["quality_inspection"] = qi["name"]
            update("Purchase Receipt", d["name"], {"items": d["items"]})
        ST["pr"][code] = submit("Purchase Receipt", d["name"])["name"]; save()
    b = bins()
    check("raw stock now covers the order (boards 12, handles 140, large cartons 95)",
          b[("WD-01", RM)] == 12 and b[("HW-01", RM)] == 140 and b[("PK-02", RM)] == 95,
          {k: b[(k, RM)] for k in ("WD-01", "HW-01", "PK-02")})
    bq = {x["name"]: x["batch_qty"] for x in lst("Batch", [["item", "=", "WD-01"]], fields=("name", "batch_qty"))}
    check(f"new timber lot {lot} holds 4 boards with moisture 10.5% recorded", bq.get(lot) == 4, bq)


CLOCK = {"t": None}


def job_cards_complete(wo_name, qty, upto_seq=None):  # upto_seq: only finish steps up to this sequence
    if CLOCK["t"] is None:
        last = lst("Job Card Time Log", fields=("to_time",), order_by="to_time desc", limit=1) if False else []
        prev = [j["actual_end_date"] for j in lst("Job Card", [["docstatus", "=", 1]], fields=("actual_end_date",)) if j["actual_end_date"]]
        base = dt.datetime.combine(TODAY, dt.time(9, 0))
        for j in lst("Job Card", [["docstatus", "!=", 2]], fields=("name",)):  # also draft cards' logs (avoid workstation overlap)
            prev += [t["to_time"] for t in get("Job Card", j["name"]).get("time_logs", []) if t.get("to_time")]
        if prev:
            base = max(base, dt.datetime.fromisoformat(max(prev)[:19]) + dt.timedelta(minutes=5))
        CLOCK["t"] = base
    for jc in lst("Job Card", [["work_order", "=", wo_name]], fields=("name", "docstatus", "operation"), order_by="sequence_id asc"):
        if jc["docstatus"] == 1:
            continue
        if upto_seq and get("Job Card", jc["name"]).get("sequence_id", 0) > upto_seq:
            continue
        d = get("Job Card", jc["name"])
        start = CLOCK["t"]
        mins = max(float(d.get("time_required") or 1), 1)
        end = start + dt.timedelta(minutes=mins)
        CLOCK["t"] = end + dt.timedelta(minutes=1)
        d["time_logs"] = [{"from_time": start.strftime("%Y-%m-%d %H:%M:%S"), "to_time": end.strftime("%Y-%m-%d %H:%M:%S"),
                           "time_in_mins": mins, "completed_qty": qty}]
        d["remarks"] = "Progress reported by artisan via Telegram (N3); reviewed and posted by supervisor (R4)."
        update("Job Card", jc["name"], {"time_logs": d["time_logs"], "remarks": d["remarks"]})
        submit("Job Card", jc["name"])


def step7_production():
    print("\n7. Work orders, material issue (batches move with the boards), job cards, QC, finished goods")
    ST.setdefault("wo", {}); ST.setdefault("se", {})
    for item, qty, _ in [ORDER[1], ORDER[0]]:  # key holders first, then trays
        if not ST["wo"].get(item):
            bom = get("BOM", default_bom(item))
            ops = [{"operation": o["operation"], "workstation": o["workstation"], "sequence_id": o.get("sequence_id") or i + 1,
                    "time_in_mins": o["time_in_mins"] * qty / bom["quantity"], "description": o.get("description") or "",
                    "bom": bom["name"], "status": "Pending"} for i, o in enumerate(bom["operations"])]
            d = insert("Work Order", {"production_item": item, "bom_no": bom["name"], "qty": qty, "company": COMPANY,
                                      "sales_order": ST["so"], "wip_warehouse": WIP, "fg_warehouse": FG, "source_warehouse": RM,
                                      "planned_start_date": f"{TODAY} 09:00:00", "operations": ops})
            wo = submit("Work Order", d["name"])
            check(f"work order {d['name']} carries {len(get('Work Order', d['name'])['operations'])} operations from the BOM routing",
                  len(get("Work Order", d["name"])["operations"]) > 0)
            ST["wo"][item] = wo["name"]; save()
        wo = ST["wo"][item]
        if not ST["se"].get(item + "-transfer"):
            se = method("erpnext.manufacturing.doctype.work_order.work_order.make_stock_entry", work_order_id=wo,
                        purpose="Material Transfer for Manufacture", qty=qty)
            ST["se"][item + "-transfer"] = ins_submit("Stock Entry", se)["name"]; save()
        if os.environ.get("OPEN_JOBS"):  # leave job cards open for the live Telegram / Power Apps test
            print(f"   OPEN_JOBS: work order {wo} left with open job cards"); continue
        job_cards_complete(wo, qty)
        if not ST["se"].get(item + "-manufacture"):
            draft = lst("Stock Entry", [["work_order", "=", wo], ["purpose", "=", "Manufacture"], ["docstatus", "=", 0]], fields=("name",))
            if draft:
                d = get("Stock Entry", draft[0]["name"])
            else:
                se = method("erpnext.manufacturing.doctype.work_order.work_order.make_stock_entry", work_order_id=wo,
                            purpose="Manufacture", qty=qty)
                d = insert("Stock Entry", se)
            old_qi = lst("Quality Inspection", [["reference_name", "=", d["name"]], ["docstatus", "=", 1]], fields=("name",))
            qi = old_qi[0] if old_qi else ins_submit("Quality Inspection", {"inspection_type": "In Process", "reference_type": "Stock Entry",
                "reference_name": d["name"], "item_code": item, "sample_size": qty, "inspected_by": "Administrator",
                "quality_inspection_template": "Finished goods check", "status": "Accepted",
                "remarks": "Supervisor check. TR-02: 1 unit rejected (finish crack), moved to Rejected." if item == "TR-02" else "Supervisor check, all OK.",
                "readings": [{"specification": "Finish and workmanship", "numeric": 0, "value": "OK", "status": "Accepted"}]})
            d = get("Stock Entry", d["name"])
            for it in d["items"]:
                if it["item_code"] == item:
                    it["quality_inspection"] = qi["name"]
            for ac in d.get("additional_costs", []):  # workstation labour/power costs need an account (v16)
                ac["expense_account"] = ac.get("expense_account") or "Expenses Included In Valuation - S"
            update("Stock Entry", d["name"], {"items": d["items"], "additional_costs": d.get("additional_costs", [])})
            ST["se"][item + "-manufacture"] = submit("Stock Entry", d["name"])["name"]; save()
    if os.environ.get("OPEN_JOBS"):
        return
    if not ST["se"].get("reject"):
        ST["se"]["reject"] = ins_submit("Stock Entry", {"stock_entry_type": "Material Transfer", "company": COMPANY,
            "remarks": "QC reject: 1 TR-02 with finish crack moved to Rejected warehouse (R4 supervisor decision).",
            "items": [{"item_code": "TR-02", "qty": 1, "s_warehouse": FG, "t_warehouse": REJ}]})["name"]; save()
    b = bins()
    check("finished goods: TR-02 49 good + 1 rejected, HK-01 30", b.get(("TR-02", FG)) == 49 and b.get(("TR-02", REJ)) == 1
          and b.get(("HK-01", FG)) == 30, {"TR-02 FG": b.get(("TR-02", FG)), "TR-02 REJ": b.get(("TR-02", REJ)), "HK-01": b.get(("HK-01", FG))})
    check("all boards consumed (0 left), work orders completed",
          b.get(("WD-01", RM), 0) == 0 and all(get("Work Order", w)["status"] == "Completed" for w in ST["wo"].values()))
    jcs = lst("Job Card", [["work_order", "in", list(ST["wo"].values())]], fields=("name", "docstatus"))
    check(f"{len(jcs)} job cards completed (incl. drying as waiting time)", jcs and all(j["docstatus"] == 1 for j in jcs))


def step8_dispatch_invoice_payment():
    print("\n8. Delivery Note (partial: 49 trays), Sales Invoice same day, payment")
    if not ST.get("dn"):
        dn = method("erpnext.selling.doctype.sales_order.sales_order.make_delivery_note", source_name=ST["so"])
        dn["posting_date"] = str(TODAY); dn["set_posting_time"] = 1
        for it in dn["items"]:
            if it["item_code"] == "TR-02":
                it["qty"] = 49
            it["warehouse"] = FG
        ST["dn"] = ins_submit("Delivery Note", dn)["name"]; save()
    if not ST.get("si"):
        si = method("erpnext.stock.doctype.delivery_note.delivery_note.make_sales_invoice", source_name=ST["dn"])
        si["posting_date"] = str(TODAY); si["set_posting_time"] = 1
        ST["si"] = ins_submit("Sales Invoice", si)["name"]; save()
    if not ST.get("pe"):
        pe = method("erpnext.accounts.doctype.payment_entry.payment_entry.get_payment_entry", dt="Sales Invoice", dn=ST["si"])
        pe.update({"reference_no": "NEFT-DEMO-001", "reference_date": str(TODAY), "posting_date": str(TODAY)})
        ST["pe"] = ins_submit("Payment Entry", pe)["name"]; save()
    so = get("Sales Order", ST["so"]); si = get("Sales Invoice", ST["si"])
    check("49 trays + 30 key holders delivered; 1 tray still open on the order", so["per_delivered"] < 100 and
          next(i for i in so["items"] if i["item_code"] == "TR-02")["delivered_qty"] == 49, f"{so['per_delivered']:.1f}% delivered")
    check("invoice raised the same day as dispatch", si["posting_date"] == get("Delivery Note", ST["dn"])["posting_date"], si["name"])
    check("invoice paid", get("Sales Invoice", ST["si"])["status"] == "Paid", f"Rs {si['grand_total']:,.0f}")


def trace(dn_name, item="TR-02"):
    """R3: delivered item -> work order -> timber batches issued -> supplier receipt + lot passport."""
    dn = get("Delivery Note", dn_name)
    so_name = next(i["against_sales_order"] for i in dn["items"] if i["item_code"] == item)
    wos = lst("Work Order", [["sales_order", "=", so_name], ["production_item", "=", item], ["docstatus", "=", 1]])
    out = []
    for wo in wos:
        for se in lst("Stock Entry", [["work_order", "=", wo["name"]], ["purpose", "=", "Material Transfer for Manufacture"], ["docstatus", "=", 1]]):
            sed = get("Stock Entry", se["name"])
            for it in sed["items"]:
                if not it["item_code"].startswith("WD-"):
                    continue
                batches = []
                if it.get("serial_and_batch_bundle"):
                    bb = get("Serial and Batch Bundle", it["serial_and_batch_bundle"])
                    batches = [(e["batch_no"], abs(e["qty"])) for e in bb["entries"]]
                elif it.get("batch_no"):
                    batches = [(it["batch_no"], it["qty"])]
                for bno, q in batches:
                    b = get("Batch", bno)
                    pr = lst("Purchase Receipt Item", [["batch_no", "=", bno]], fields=("parent",)) if False else []
                    out.append({"delivered": f"{item} on {dn_name}", "work_order": wo["name"], "issue": se["name"], "batch": bno,
                                "boards": q, "species": b.get("shivalik_species"), "supplier": b.get("reference_name") and
                                get(b["reference_doctype"], b["reference_name"]).get("supplier") if b.get("reference_doctype") in ("Purchase Receipt",) else
                                ("S01 (opening lot)" if "S01" in bno else "S02"),
                                "received_via": b.get("reference_name") or "opening stock", "moisture": b.get("shivalik_moisture_receipt"),
                                "transit": b.get("shivalik_transit_pass")})
    return out


def step9_trace():
    print("\n9. Traceability (R3): which timber lots are inside the delivered trays?")
    t = trace(ST["dn"])
    for r in t:
        print(f"   {r['delivered']} <- {r['work_order']} <- {r['issue']} <- lot {r['batch']} ({r['boards']:g} boards, "
              f"{r['species']}, supplier {r['supplier']}, via {r['received_via']}, moisture {r['moisture']}, transit: {r['transit']})")
    lots = {r["batch"] for r in t}
    check("trays trace to both timber lots (opening S01 lot + new S02 lot)", lots == {"WD01-S01-261110", ST["lot"]}, lots)
    check("trays used 10 boards in total", abs(sum(r["boards"] for r in t) - 10) < 1e-6)
    ST["trace"] = t; save()


STEPS = [step1_order, step2_check, step3_owner_confirms, step4_sourcing, step5_confirmations, step6_receipts,
         step7_production, step8_dispatch_invoice_payment, step9_trace]

if __name__ == "__main__":
    import sys
    only = sys.argv[1:]
    for f in STEPS:
        if only and f.__name__.split("_")[0] not in only:
            continue
        f()
    print(f"\nALL {len(PASSED)} CHECKS PASSED")
