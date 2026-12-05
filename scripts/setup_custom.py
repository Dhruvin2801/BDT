"""Custom fields and quality setup that enforce the design rules. Idempotent."""
from erp import *

FIELDS = [
    # R1 / R5: order is received without a date; owner confirms the date after the material check
    ("Sales Order", "shivalik_promise_status", "Promise status (R1)", "Select",
     "Awaiting material check\nDate suggested\nConfirmed by owner", "customer", "Awaiting material check"),
    ("Sales Order", "shivalik_suggested_date", "Suggested delivery date", "Date", None, "shivalik_promise_status", None),
    ("Sales Order", "shivalik_check_summary", "Material check result", "Small Text", None, "shivalik_suggested_date", None),
    ("Sales Order", "shivalik_owner_note", "Owner decision note (R5)", "Small Text", None, "shivalik_check_summary", None),
    ("Sales Order", "shivalik_external_ref", "Distributor order ref (N1)", "Data", None, "po_no", None),
    # R2 / R5: supplier confirmation and the owner's reason for supplier choice
    ("Purchase Order", "shivalik_confirmation_status", "Supplier confirmation (R2)", "Select",
     "Not sent\nAwaiting supplier\nConfirmed on time\nConfirmed late\nChanged by supplier", "supplier", "Not sent"),
    ("Purchase Order", "shivalik_supplier_confirmed_date", "Supplier confirmed date", "Date", None,
     "shivalik_confirmation_status", None),
    ("Purchase Order", "shivalik_need_date", "Material need date", "Date", None, "shivalik_supplier_confirmed_date", None),
    ("Purchase Order", "shivalik_choice_reason", "Why this supplier (owner, R5)", "Small Text", None, "shivalik_need_date", None),
    # R3: timber lot passport
    ("Batch", "shivalik_lot_section", "Timber lot passport (R3)", "Section Break", None, "description", None),
    ("Batch", "shivalik_species", "Species (botanical)", "Data", None, "shivalik_lot_section", None),
    ("Batch", "shivalik_origin_district", "Origin district / state", "Data", None, "shivalik_species", None),
    ("Batch", "shivalik_transit_pass", "Transit pass no. or exemption basis", "Data", None, "shivalik_origin_district", None),
    ("Batch", "shivalik_lot_col", None, "Column Break", None, "shivalik_transit_pass", None),
    ("Batch", "shivalik_vriksh_ref", "VRIKSH / legality ref (if any)", "Data", None, "shivalik_lot_col", None),
    ("Batch", "shivalik_harvest_period", "Harvest period", "Data", None, "shivalik_vriksh_ref", None),
    ("Batch", "shivalik_seasoning_source", "Seasoned / treated at", "Select", "\nOwn\nCFC Saharanpur\nTrader", "shivalik_harvest_period", None),
    ("Batch", "shivalik_moisture_receipt", "Moisture at receipt (%)", "Float", None, "shivalik_seasoning_source", None),
    # EUDR export pack: harvest plot geolocation (Art. 9) + moisture at 3 points (receipt above, after seasoning, before dispatch)
    ("Batch", "shivalik_plot_lat", "Harvest plot latitude", "Float", None, "shivalik_moisture_receipt", None),
    ("Batch", "shivalik_plot_lon", "Harvest plot longitude", "Float", None, "shivalik_plot_lat", None),
    ("Batch", "shivalik_harvest_country", "Country of harvest", "Data", None, "shivalik_plot_lon", None),
    ("Batch", "shivalik_moisture_seasoned", "Moisture after seasoning (%)", "Float", None, "shivalik_harvest_country", None),
    ("Batch", "shivalik_moisture_dispatch", "Moisture before dispatch (%)", "Float", None, "shivalik_moisture_seasoned", None),
    # P1a receivables: reminder trail on the invoice (owner approves every reminder, R5)
    ("Sales Invoice", "shivalik_reminder_stage", "Reminder stage", "Select", "\nNone\nDay 15 sent\nDay 45 sent", "due_date", None),
    ("Sales Invoice", "shivalik_reminder_log", "Reminder log", "Small Text", None, "shivalik_reminder_stage", None),
    # P1b costing: owner's quoted unit cost basis per order (estimate) vs actual from ERPNext
    ("Sales Order", "shivalik_hold_reason", "Hold / cancel reason (owner)", "Small Text", None, "shivalik_owner_note", None),
    # P2b adoption: named system champion (World Bank: use decays without one)
    ("Employee", "shivalik_champion", "System champion", "Check", None, "shivalik_workstation", None),
    # R4: who is who on Telegram (identity by Telegram user ID, never a typed name)
    ("Employee", "shivalik_telegram_id", "Telegram user ID (bot identity)", "Data", None, "employee_name", None),
    ("Employee", "shivalik_bot_role", "Bot role", "Select", "\nOwner\nSupervisor\nArtisan\nAccountant", "shivalik_telegram_id", None),
    ("Employee", "shivalik_workstation", "Main workstation", "Link", "Workstation", "shivalik_bot_role", None),
    # R4: artisan reports cumulative progress; supervisor reviews before anything is posted
    ("Job Card", "shivalik_progress_section", "Telegram progress (R4)", "Section Break", None, "remarks", None),
    ("Job Card", "shivalik_reported_qty", "Reported done (cumulative)", "Float", None, "shivalik_progress_section", None),
    ("Job Card", "shivalik_reported_by", "Reported by", "Data", None, "shivalik_reported_qty", None),
    ("Job Card", "shivalik_review_status", "Supervisor review", "Select", "\nAwaiting review\nApproved\nRejected", "shivalik_reported_by", None),
    ("Job Card", "shivalik_problem", "Problem reported", "Small Text", None, "shivalik_review_status", None),
]


def custom_fields():
    for dt, fn, label, ftype, options, after, default in FIELDS:
        name = f"{dt}-{fn}"
        found = lst("Custom Field", [["dt", "=", dt], ["fieldname", "in", [fn, "custom_" + fn]]])
        if found:
            print(f"= Custom Field {dt}.{fn}"); continue
        d = {"dt": dt, "fieldname": fn, "fieldtype": ftype, "insert_after": after}
        if label: d["label"] = label
        if options: d["options"] = options
        if default: d["default"] = default
        if ftype in ("Select", "Date", "Data", "Float") and dt != "Batch":
            d["allow_on_submit"] = 1
        if dt == "Batch":
            d["allow_on_submit"] = 1
        insert("Custom Field", d); print(f"+ Custom Field {dt}.{fn}")


def quality():
    ensure("Quality Inspection Parameter", "Moisture content (%)",
           {"parameter": "Moisture content (%)", "description": "Pin meter reading; export target 8-12%"})
    ensure("Quality Inspection Parameter", "Finish and workmanship",
           {"parameter": "Finish and workmanship", "description": "Supervisor visual check: cracks, finish, fit"})
    _, c = ensure("Quality Inspection Template", "Timber receipt",
                  {"quality_inspection_template_name": "Timber receipt",
                   "item_quality_inspection_parameter": [
                       {"specification": "Moisture content (%)", "numeric": 1, "min_value": 8, "max_value": 12}]})
    print(("+ " if c else "= ") + "QI template Timber receipt (moisture 8-12%)")
    _, c = ensure("Quality Inspection Template", "Finished goods check",
                  {"quality_inspection_template_name": "Finished goods check",
                   "item_quality_inspection_parameter": [
                       {"specification": "Finish and workmanship", "numeric": 0, "value": "OK"}]})
    print(("+ " if c else "= ") + "QI template Finished goods check")
    for code in ["WD-01", "WD-02", "WD-03"]:
        update("Item", code, {"inspection_required_before_purchase": 1, "quality_inspection_template": "Timber receipt"})
    print("= timber items require a moisture inspection at receipt")


def workstation_rates():
    """Hourly cost per workstation = labour Rs 35/h (case brief: ~Rs 270/day artisan earning) + power/tools by machine use.
    Used by job-card costing (P1b) and the profit-per-order page. ERPNext v16 sums Workstation Operating Components."""
    for c in ["Labour", "Power and tools"]:
        ensure("Workstation Operating Component", c, {"component_name": c})
    R = {"Cutting": (35, 20), "Sanding": (35, 10), "Assembly": (35, 5), "Finishing": (35, 10), "Carving and Engraving": (40, 10),
         "QC": (35, 5), "Packing": (30, 5), "Drying and Curing": (0, 0)}
    for ws, (lab, pw) in R.items():
        rows = [{"operating_component": "Labour", "operating_cost": lab}, {"operating_component": "Power and tools", "operating_cost": pw}] if lab else []
        update("Workstation", ws, {"workstation_costs": rows})
        print(f"= workstation {ws}: Rs {lab + pw}/h")


if __name__ == "__main__":
    custom_fields()
    workstation_rates()
    quality()
