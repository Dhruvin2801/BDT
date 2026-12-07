"""Screenshots of live web pages (signed links) and ERPNext desk (API token header). Light mode. Secrets never printed."""
import pathlib, hmac, hashlib, sys
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent; IMG = ROOT / "docs" / "images"
(IMG / "pages").mkdir(parents=True, exist_ok=True); (IMG / "erpnext").mkdir(parents=True, exist_ok=True)
env = dict(l.split("=", 1) for l in (ROOT / ".env").read_text().splitlines() if "=" in l and not l.startswith("#"))
B = env["RENDER_URL"].rstrip("/"); E = env["ERP_URL"].rstrip("/")
vt = lambda k: hmac.new(env["SUPPLIER_LINK_SECRET"].encode(), ("view:" + k).encode(), hashlib.sha256).hexdigest()[:20]
pt = lambda po: hmac.new(env["SUPPLIER_LINK_SECRET"].encode(), po.encode(), hashlib.sha256).hexdigest()[:20]
PAGES = [("dashboard", f"/webhook/owner-dash?t={vt('dashboard')}", 1100), ("profit_per_order", f"/webhook/job-cost?t={vt('cost')}", 480),
         ("buyer_statement", f"/webhook/statement?c=C01&t={vt('stmt:C01')}", 480), ("lot_passport", f"/webhook/lot?b=WD01-S02-261204&t={vt('lot:WD01-S02-261204')}", 480),
         ("lot_qr_labels", f"/webhook/lot-qr?t={vt('qr')}", 1000), ("cash_forecast", f"/webhook/cash-forecast?t={vt('cash')}", 1000), ("wages", f"/webhook/wages?from=2026-11-01&t={vt('wages')}", 480), ("scorecard", f"/webhook/scorecard?t={vt('score')}", 480), ("dispatch_notice", f"/webhook/n4-dispatch?dn=DN-26-00003&t={vt('dn:DN-26-00003')}", 480), ("eudr_pack", f"/webhook/eudr?dn=DN-26-00003&t={vt('eudr:DN-26-00003')}", 1000), ("dashboard_done", f"/webhook/owner-dash?t={vt('dashboard')}", 1100), ("supplier_form", f"/webhook/n2-supplier?po=PUR-ORD-2026-00018&t={pt('PUR-ORD-2026-00018')}", 480)]
ERP = [("sales_order", "/app/sales-order/SAL-ORD-2026-00004"), ("sales_order_list", "/app/sales-order"), ("purchase_order", "/app/purchase-order/PUR-ORD-2026-00018"),
       ("work_order", "/app/work-order"), ("job_card", "/app/job-card/PO-JOB00010"), ("batch_passport", "/app/batch/WD01-S02-261204"),
       ("bom", "/app/bom"), ("employee", "/app/employee/HR-EMP-00005"), ("sales_invoice_list", "/app/sales-invoice"), ("stock_balance", "/app/query-report/Stock Balance")]
what = sys.argv[1] if len(sys.argv) > 1 else "all"
with sync_playwright() as p:
    br = p.chromium.launch(channel="chrome")
    if what in ("pages", "all"):
        for name, path, w in [x for x in PAGES if len(sys.argv) < 3 or x[0] in sys.argv[2:]]:
            pg = br.new_page(viewport={"width": w, "height": 900}, device_scale_factor=2, color_scheme="light")
            pg.goto(B + path, timeout=180000); pg.wait_for_timeout(1500)
            pg.screenshot(path=str(IMG / "pages" / f"{name}.png"), full_page=True); print("page", name); pg.close()
    if what in ("erp", "all"):
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1.5, color_scheme="light")
        ctx.route(E + "/**", lambda r: r.continue_(headers={**r.request.headers, "Authorization": f"token {env['ERP_KEY']}:{env['ERP_SECRET']}"}))
        pg = ctx.new_page()
        for name, path in ERP:
            pg.goto(E + path, timeout=120000, wait_until="domcontentloaded"); pg.wait_for_timeout(9000)
            pg.screenshot(path=str(IMG / "erpnext" / f"{name}.png")); print("erp", name, pg.url[-40:])
    br.close()
