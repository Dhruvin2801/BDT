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
        for name, path, section in SHOTS:
            try:
                pg.goto(URL + path)
                settle(pg, 3 if "query-report" in path else 1.5)
                pg.screenshot(path=str(OUT / f"{name}.png"))
                msg = "top"
                if section:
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
