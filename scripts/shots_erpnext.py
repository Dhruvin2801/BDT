"""Full-screen (1440x900 at 2x = 2880x1800) ERPNext screenshots for the report. Logs in with ERP_LOGIN_EMAIL / ERP_LOGIN_PASSWORD from .env.
Usage: python scripts/shots_erpnext.py  -> docs/images/erpnext/*.png  (each doc: top of form + the named section, if given)
"""
import pathlib, time
from dotenv import dotenv_values
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
E = dotenv_values(ROOT / ".env")
URL = E["ERP_URL"].rstrip("/")
OUT = ROOT / "docs/images/erpnext"; OUT.mkdir(parents=True, exist_ok=True)

# (file name, path, section heading/label to scroll to or None)
SHOTS = [
    ("erp_01_workspace", "/app/manufacturing", None),
    ("erp_02_sales_order", "/app/sales-order/SAL-ORD-2026-00004", "Items"),
    ("erp_03_sales_order_list", "/app/sales-order", None),
    ("erp_04_bom_tr02", "/app/bom/BOM-TR-02-001", "Operations"),
    ("erp_05_batch_passport", "/app/batch/WD01-S02-261204", "Plot latitude"),
    ("erp_06_job_card", "/app/job-card/PO-JOB00010", "tab:Time logs"),
    ("erp_07_job_card_list", "/app/job-card", None),
    ("erp_08_purchase_order", "/app/purchase-order/PUR-ORD-2026-00018", "Supplier confirmation"),
    ("erp_09_purchase_order_list", "/app/purchase-order", None),
    ("erp_10_workstation", "/app/workstation/Assembly", "tab:Operating Costs"),
    ("erp_11_employee", "/app/employee/HR-EMP-00005", "Telegram user ID"),
    ("erp_12_sales_invoice", "/app/sales-invoice/SINV-26-00004", "Reminder stage"),
    ("erp_13_stock_projected", "/app/query-report/Stock Projected Qty", None),
    ("erp_14_work_order_list", "/app/work-order", None),
    ("erp_15_work_order", "/app/work-order/MFG-WO-2026-00009", "tab:Operations"),
    ("erp_16_quality_inspection", "/app/quality-inspection/MAT-QA-2026-00001", "Readings"),
    ("erp_17_purchase_receipt", "/app/purchase-receipt/PR-26-00013", "Items"),
    ("erp_18_material_issue", "/app/stock-entry/MAT-STE-00017", "wheel:550"),
    ("erp_19_item_tr02", "/app/item/TR-02", None),
    ("erp_20_sales_order_activity", "/app/sales-order/SAL-ORD-2026-00004", "wheel:6000"),
    ("erp_21_supplier_list", "/app/supplier", None),
    ("erp_22_delivery_note", "/app/delivery-note/DN-26-00003", "Items"),
    ("erp_23_sales_invoice_paid", "/app/sales-invoice/SINV-26-00005", None),
    ("erp_24_payment_entry", "/app/payment-entry/ACC-PAY-2026-00003", None),
    ("erp_25_work_orders_done", "/app/work-order", None),
]


def settle(pg, extra=1.5):
    try:
        pg.wait_for_load_state("networkidle", timeout=20000)
    except Exception:
        pass
    time.sleep(extra)
    pg.keyboard.press("Escape")  # close tours / "what's new" dialogs
    time.sleep(0.3)


def main():
    with sync_playwright() as p:
        br = p.chromium.launch(channel="chrome")
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=2, color_scheme="light", locale="en-IN")
        pg = ctx.new_page()
        r = ctx.request.post(URL + "/api/method/login", form={"usr": E["ERP_LOGIN_EMAIL"], "pwd": E["ERP_LOGIN_PASSWORD"]})
        print("login:", r.status, r.json().get("message"))  # session cookie is now in the browser context
        if not r.ok:
            raise SystemExit("ERPNext login failed - check ERP_LOGIN_EMAIL / ERP_LOGIN_PASSWORD in .env")
        import sys
        only = sys.argv[1:]
        for name, path, section in [x for x in SHOTS if not only or any(o in x[0] for o in only)]:
            try:
                pg.goto(URL + path)
                settle(pg, 3 if "query-report" in path else 1.5)
                pg.screenshot(path=str(OUT / f"{name}.png"))
                msg = "top"
                if section:
                    if section.startswith("wheel:"):  # plain scroll by N pixels
                        pg.mouse.move(700, 450); pg.mouse.wheel(0, int(section[6:])); time.sleep(1.5)
                        pg.screenshot(path=str(OUT / f"{name}_section.png")); print(name, msg + " + scrolled"); continue
                    if section.startswith("tab:"):  # section lives on a form tab: click it
                        loc = pg.locator(".form-tabs .nav-link", has_text=section[4:]).first
                        if loc.count():
                            loc.click(); time.sleep(1.2)
                            pg.screenshot(path=str(OUT / f"{name}_section.png")); msg += " + tab"
                        print(name, msg); continue
                    loc = pg.locator(f"text={section}").first
                    if loc.count():
                        loc.scroll_into_view_if_needed()
                        pg.mouse.wheel(0, -120); time.sleep(0.8)
                        pg.screenshot(path=str(OUT / f"{name}_section.png")); msg += " + section"
                    else:
                        msg += f" (section '{section}' not found)"
                print(name, msg)
            except Exception as e:
                print(name, "FAILED", str(e)[:120])
        br.close()


if __name__ == "__main__":
    main()
