"""Phone-size screenshots of the real @bdtgrp_bot chat via Telegram Web (logged-in Chrome profile from a one-time QR scan).
Usage: python scripts/shots_telegram.py <profile dir> [step ...]     -> docs/images/telegram/tg_*.png
Steps send REAL messages to the bot. The artisan step temporarily moves demo artisan Mohan Lal (E05) to Finishing so /kaam has a job,
reports 25 on that job, then approves it as supervisor (posts a real time log) and restores his workstation.
"""
import pathlib, sys, time, requests
from dotenv import dotenv_values
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
E = dotenv_values(ROOT / ".env")
OUT = ROOT / "docs/images/telegram"; OUT.mkdir(parents=True, exist_ok=True)
H = {"Authorization": f"token {E['ERP_API_KEY']}:{E['ERP_API_SECRET']}"}
PROFILE, STEPS = sys.argv[1], sys.argv[2:]


def erp_set_ws(emp, ws):
    requests.put(f"{E['ERP_URL']}/api/resource/Employee/{emp}", headers=H, json={"shivalik_workstation": ws}, timeout=30).raise_for_status()


with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(PROFILE, channel="chrome", headless=False, viewport={"width": 430, "height": 900},
                                               device_scale_factor=2, color_scheme="light")
    pg = ctx.pages[0] if ctx.pages else ctx.new_page()
    requests.get(E["RENDER_URL"].rstrip("/") + "/healthz", timeout=120)  # wake n8n
    pg.goto("https://web.telegram.org/a/#?tgaddr=tg%3A%2F%2Fresolve%3Fdomain%3Dbdtgrp_bot")
    pg.wait_for_selector("#editable-message-text", timeout=60000)
    time.sleep(3)

    def bubbles():
        return pg.locator(".Message").count()

    def send(text, wait_text=None, timeout=90, settle=3):
        n = bubbles()
        box = pg.locator("#editable-message-text"); box.click(); box.fill(text); pg.keyboard.press("Enter")
        wait(n, wait_text, timeout, settle)

    def wait(n, wait_text=None, timeout=90, settle=3):
        t0 = time.time()
        while time.time() - t0 < timeout:
            if bubbles() > n + 1 and (not wait_text or pg.locator(".Message").last.inner_text().find(wait_text) >= 0
                                      or pg.locator(f".Message:has-text('{wait_text}')").count()):
                break
            time.sleep(1.5)
        time.sleep(settle)

    def tap(label, wait_text=None, timeout=60):
        n = bubbles()
        import re as _re
        btn = pg.get_by_role("button", name=_re.compile(_re.escape(label)))
        if not btn.count(): btn = pg.locator("button", has_text=label)
        btn.last.click()
        wait(n - 1, wait_text, timeout)

    def shot(name):
        pg.mouse.move(200, 300); pg.mouse.wheel(0, 5000); time.sleep(1.2)
        pg.screenshot(path=str(OUT / f"{name}.png")); print("saved", name, flush=True)

    def history(name, needle, max_scrolls=80):
        for _ in range(max_scrolls):
            loc = pg.locator(f".Message:has-text('{needle}')")
            if loc.count():
                loc.first.scroll_into_view_if_needed(); pg.mouse.wheel(0, 250); time.sleep(1.5)
                pg.screenshot(path=str(OUT / f"{name}.png")); print("saved", name, "(history)", flush=True); return True
            pg.mouse.move(200, 300); pg.mouse.wheel(0, -2500); time.sleep(1.2)
        print("not found in history:", needle, flush=True); return False

    run = lambda s: not STEPS or s in STEPS
    if run("menu"):
        send("/as owner", settle=2); send("/menu"); shot("tg_01_owner_menu")
    if run("ai"):
        send("Which orders are late, and how much does C01 owe us?", wait_text="🤖", timeout=150); shot("tg_02_ai_english")
        time.sleep(20)
        send("is hafte cash ki kya situation hai?", wait_text="🤖", timeout=150); shot("tg_03_ai_hinglish")
    if run("dues"):
        send("/dues", wait_text="SINV", timeout=60); shot("tg_04_dues")
    if run("cash"):
        send("/cash", wait_text="week", timeout=60); shot("tg_05_cash")
    if run("shop"):
        try:
            erp_set_ws("HR-EMP-00005", "Finishing")
            send("/as artisan", settle=3); send("/kaam", timeout=60, settle=6)
            try:
                tap("TR-02", wait_text="IN TOTAL")
            except Exception:
                shot("debug_kaam"); raise
            shot("tg_06_artisan_qty")
            tap("25", wait_text="Sent to supervisor"); shot("tg_07_artisan_sent")
            send("/as supervisor", wait_text="reports", timeout=60); shot("tg_08_supervisor_pending")
            tap("Approve", wait_text="Posted"); shot("tg_09_supervisor_approved")
        finally:
            erp_set_ws("HR-EMP-00005", "Assembly")
            send("/as owner", settle=2)
    if run("tour"):  # one real screenshot per bot feature (owner unless noted); hold is resumed and the problem flag cleared after
        send("/as owner", settle=2)
        for name, cmd, w, t in [("t01_dashboard", "/dashboard", "dashboard", 60), ("t02_orders", "/orders", "", 40), ("t03_link", "/link", "", 60),
                                ("t04_labels", "/labels", "", 60), ("t05_jobs", "/jobs", "Shop floor", 60), ("t06_pending", "/pending", "", 60),
                                ("t07_cost", "/cost SAL-ORD-2026-00004", "", 90), ("t08_eudr", "/eudr", "", 60), ("t09_usage", "/usage", "", 60),
                                ("t10_score", "/score", "", 90), ("t11_wages", "/wages", "", 90),
                                ("t12_hold", "/hold SAL-ORD-2026-00004 buyer asked to wait (demo)", "", 60), ("t13_resume", "/resume SAL-ORD-2026-00004", "", 60),
                                ("t14_ai_hindi", "C01 ka kitna paisa baaki hai aur kaunsa bill 45 din se upar hai?", "", 150)]:
            send(cmd, wait_text=w or None, timeout=t, settle=4); shot("tg_" + name); time.sleep(3)
        requests.get(E["RENDER_URL"].rstrip("/") + "/webhook/n5-digest?send=1", headers={"x-api-key": E["N1_API_KEY"]}, timeout=120)
        time.sleep(10); shot("tg_t15_digest")
        send("/as artisan", settle=3)
        send("/problem PO-JOB00004 stain tin almost empty", timeout=60, settle=4); shot("tg_t16_problem")
        requests.put(f"{E['ERP_URL']}/api/resource/Job Card/PO-JOB00004", headers=H, json={"shivalik_problem": ""}, timeout=30)
        send("/as owner", settle=2)
    if run("history"):
        pg.reload(); pg.wait_for_selector("#editable-message-text", timeout=60000); time.sleep(3)
        history("tg_10_owner_confirmed_history", "confirmed for")
        history("tg_11_new_order_history", "New order SAL-ORD-2026-00004")
        history("tg_12_supplier_late_history", "LATE or SHORT")
    ctx.close()
