"""Long walkthrough video (captions only, no voice): the full Shivalik flow - ERPNext, n8n (2 key workflows), Telegram (real
screenshots), the demo app (live), dashboards and pages.  Reuses the recording engine in make_video.py.
Usage: python video_build/make_video_long.py [scene ids]   -> reports/Shivalik_Full_Walkthrough.mp4
The app scene submits ONE real progress report (Ajay Gupta, HK-01 finishing) which then waits for supervisor approval.
"""
import asyncio, json, pathlib, subprocess, sys, time, wave
import make_video as M

ROOT = M.ROOT
OUT = ROOT / "video_build" / "out_long"; OUT.mkdir(parents=True, exist_ok=True)
M.OUT = OUT
IMG, B, ERP = M.IMG, M.B, M.ERP
TG = (ROOT / "docs" / "images" / "telegram").as_uri()
APP = (ROOT / "docs" / "demo_app" / "index.html").as_uri()
KEY = M.E.get("N1_API_KEY") or M.E.get("MOBILE_API_KEY")


def secs(text):  # reading time for captions
    return max(7.0, len(text.split()) / 2.3 + 3)


def silent(sid, dur):
    f = OUT / f"{sid}.wav"
    with wave.open(str(f), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(b"\0\0" * int(24000 * dur))
    return f


def chapter_html(num, title, sub):
    return f"""<!doctype html><meta charset=utf-8><style>{M.CSS}body{{display:flex;align-items:center;justify-content:center;height:100vh}}
.c{{text-align:center}}.n{{font-size:120px;font-weight:800;color:#8a5a2b;opacity:.25}}h1{{font-size:64px;margin:0}}p{{font-size:28px;color:#6b665d}}</style>
<div class=c><div class=n>{num}</div><h1>{title}</h1><p>{sub}</p></div>"""


def rules_html():
    rows = [("R1", "No delivery date before a material and capacity check"), ("R2", "Supplier dates confirmed in writing; late → backup offered"),
            ("R3", "Every timber lot traceable (lot passport)"), ("R4", "Artisans report; supervisor approves before anything is posted"),
            ("R5", "The system suggests; the owner decides"), ("R6", "Cheap consumables stay on a manual two-bin system")]
    return f"""<!doctype html><meta charset=utf-8><style>{M.CSS}.w{{padding:50px 140px}}h1{{font-size:46px;margin:0 0 20px}}
.r{{display:flex;gap:24px;align-items:center;background:#fff;border:1px solid #e7e0d4;border-radius:14px;padding:12px 24px;margin-bottom:10px;font-size:24px;opacity:0;animation:in .6s forwards}}
.r b{{color:#fff;background:#8a5a2b;border-radius:10px;padding:6px 14px}}@keyframes in{{to{{opacity:1}}}}
{''.join(f'.r:nth-child({i + 2}){{animation-delay:{i * 0.8}s}}' for i in range(6))}</style>
<div class=w><h1>Six design rules</h1>{''.join(f'<div class=r><b>{a}</b>{b}</div>' for a, b in rows)}</div>"""


def phones_html(files, title, bullets, ms):
    step = int(ms / len(files))
    return f"""<!doctype html><meta charset=utf-8><style>{M.CSS}body{{display:flex;gap:80px;align-items:center;justify-content:center;height:100vh;overflow:hidden}}
.ph{{width:370px;height:700px;margin-top:-60px;background:#111;border-radius:44px;padding:11px;box-shadow:0 30px 60px #0002;position:relative}}
.ph img{{position:absolute;inset:11px;width:348px;height:678px;object-fit:cover;object-position:bottom;border-radius:34px;opacity:0;transition:opacity .5s}}
.ph img.on{{opacity:1}}.s{{width:600px;margin-top:-60px}}.k{{color:#8a5a2b;font-weight:600;letter-spacing:.06em;text-transform:uppercase;font-size:18px}}
h2{{font-size:42px;margin:12px 0 24px;line-height:1.15}}li{{font-size:23px;margin:0 0 14px;color:#333}}.real{{margin-top:26px;font-size:16px;color:#2f7d4f;font-weight:600}}</style>
<div class=ph>{''.join(f'<img src="{TG}/{f}" class="{"on" if i == 0 else ""}">' for i, f in enumerate(files))}</div>
<div class=s><div class=k>Telegram · @bdtgrp_bot</div><h2>{title}</h2><ul>{''.join(f'<li>{b}</li>' for b in bullets)}</ul><div class=real>Real screenshots of the live bot, 7 Dec 2026</div></div>
<script>const im=[...document.querySelectorAll('.ph img')];let i=0;setInterval(()=>{{if(i<im.length-1){{im[i].classList.remove('on');im[++i].classList.add('on')}}}},{step});</script>"""


# (id, chip, caption, kind, target)
S = [
    ("L01", "Shivalik Woodcraft Works · full walkthrough", "This walkthrough shows our complete digital-transformation prototype for Shivalik Woodcraft Works, a 14-person wooden home-décor workshop in Saharanpur. Today only 58% of orders ship on time and in full, a third of delays come from material shortages nobody saw coming, and buyers take about 60 days to pay.", "slide", "title"),
    ("L02", "Architecture", "ERPNext is the single record for orders, stock, production and invoices. n8n connects people to it. Staff use a Telegram bot or a phone app, suppliers get a no-login link, and the owner gets a live dashboard and a 09:00 digest from Make.com.", "image", "diagrams/architecture.png"),
    ("L03", "Design rules", "Six rules come before any software. The system checks and suggests; the owner and the supervisor decide. Watch for these rules in every step that follows.", "html", rules_html()),
    ("L04", "Step 1 · Order arrives", "Step 1: the distributor's order arrives and gets an honest date.", "html", chapter_html(1, "The order arrives", "Material check before any promise (R1, R5)")),
    ("L05", "n8n · order intake workflow", "This is the most important n8n workflow. The distributor's order comes in through a webhook, is validated, becomes a draft sales order in ERPNext, every material is checked against stock and workstation load, and the owner is asked on Telegram.", "image", "report_crops/shivN1orderIntake.png"),
    ("L06", "n8n · inside a code step", "Most logic lives in code steps like this one, calling the ERPNext REST API. Keys come from server settings, never from the workflow file.", "image", "n8n_full/_code_node_open.png"),
    ("L07", "ERPNext · sales order", "In ERPNext the order shows the result: promise status, the material check (boards, handles and cartons short), the suggested date of 12 December and the owner's decision.", "erp", "/app/sales-order/SAL-ORD-2026-00004"),
    ("L08", "Telegram · owner decides (replay)", "The owner gets the order on Telegram with the shortages, supplier options and suggested date, and confirms with one tap. The supplier-late alert works the same way: switch to the backup supplier with one tap.", "tg", "order"),
    ("L09", "Step 2 · Suppliers", "Step 2: shortages are bought, and suppliers confirm their dates in writing.", "html", chapter_html(2, "Suppliers confirm in writing", "Late supplier → backup offered (R2)")),
    ("L10", "Supplier link → ERPNext purchase order", "Each purchase order gets a signed phone link; the supplier confirms the date and quantity without logging in. S01 confirmed late, so the owner switched to S02. The new purchase order in ERPNext records the confirmation and the owner's reason.", "page2", (f"/webhook/n2-supplier?po=PUR-ORD-2026-00018&t={M.pt('PUR-ORD-2026-00018')}", "/app/purchase-order/PUR-ORD-2026-00018")),
    ("L11", "Step 3 · Timber", "Step 3: timber arrives with a moisture check and a lot passport.", "html", chapter_html(3, "Timber arrives with a passport", "Traceable from tree to dispatch (R3)")),
    ("L12", "ERPNext · moisture check → batch passport", "At receipt the timber is inspected for moisture (10.5%, accepted) and becomes a batch with a lot passport: species, origin, transit pass, harvest-plot GPS and moisture at three points.", "page2", ("/app/quality-inspection/MAT-QA-2026-00001", "/app/batch/WD01-S02-261204")),
    ("L13", "Lot passport page + QR labels", "Anyone can scan a QR label on the timber stack to open its passport. This is the data European buyers will need under the EU Deforestation Regulation.", "page2", (f"/webhook/lot?b=WD01-S02-261204&t={M.vt('lot:WD01-S02-261204')}", f"/webhook/lot-qr?t={M.vt('qr')}")),
    ("L14", "Step 4 · Shop floor", "Step 4: the shop floor reports progress and the supervisor approves.", "html", chapter_html(4, "The shop floor reports", "Supervisor approves before posting (R4)")),
    ("L15", "ERPNext · work order and job cards", "ERPNext turns the order into work orders, with one job card for each production step: cutting, sanding, assembly, finishing, drying, inspection and packing.", "page2", ("/app/work-order/MFG-WO-2026-00009", "/app/job-card")),
    ("L16", "Telegram · artisan → supervisor", "On Telegram, the artisan sees only the jobs at their own workstation, in Hindi and English, and taps how many pieces are done in total. The supervisor gets Approve or Reject. Only after Approve is anything posted to ERPNext.", "phones", (["tg_06_artisan_qty.png", "tg_07_artisan_sent.png", "tg_08_supervisor_pending.png", "tg_09_supervisor_approved.png"], "Artisan reports, supervisor approves", ["Only the artisan's own jobs", "Hindi + English buttons", "Cumulative counts", "Approve → time log in ERPNext"])),
    ("L17", "n8n · Telegram bot router", "The second key n8n workflow: one webhook receives every Telegram message, identifies the person from their Telegram ID, checks their role, and handles orders, approvals, money commands and the AI assistant.", "image", "report_crops/shivTelegramRouter.png"),
    ("L18", "ERPNext · job card time log", "After approval the time log is posted on the job card, linked to the artisan. Piece-rate wages are calculated only from approved work, so pay disputes disappear.", "erptab", ("/app/job-card/PO-JOB00011", "Time logs")),
    ("L19", "Shivalik Karigar App (demo app)", "The same flow works in the phone app, which stands in for our Power Apps app and uses the same n8n endpoints. Ajay, an artisan in finishing, opens his jobs with live data from ERPNext, picks the key holders, taps 15 of 30 and sends it. The report goes straight to the supervisor on Telegram for approval.", "app", "artisan"),
    ("L20", "App · office view", "The owner and accountant use the office view: orders with their status, money to collect with MSMED interest, and the reports waiting for approval, including the one Ajay just sent.", "app", "office"),
    ("L20a", "Step 5 · Dispatch", "Step 5: production finishes, the goods are dispatched, invoiced the same day and paid.", "html", chapter_html(5, "Finished and dispatched", "Delivery, EU export pack, invoice, payment")),
    ("L20b", "ERPNext · work orders done → delivery note", "All fourteen job cards are complete and both work orders are finished: 49 good trays (one rejected at quality check for a finish crack) and 30 key holders. The delivery note sends them to distributor C01.", "page2", ("/app/work-order", "/app/delivery-note/DN-26-00003")),
    ("L20c", "Dispatch notice → EUDR pack", "n8n sends the owner a dispatch notice listing the timber lots inside the goods. For EU-bound orders, the EUDR pack is ready at once: species, country, harvest plot GPS, transit pass and moisture for every lot, downloadable as CSV and GeoJSON.", "page2", (f"/webhook/n4-dispatch?dn=DN-26-00003&t={M.vt('dn:DN-26-00003')}", f"/webhook/eudr?dn=DN-26-00003&t={M.vt('eudr:DN-26-00003')}")),
    ("L20d", "ERPNext · invoice paid → payment", "The invoice is raised the same day as dispatch (before: three to five days later) and the payment of 41,420 rupees is recorded against it.", "page2", ("/app/sales-invoice/SINV-26-00005", "/app/payment-entry/ACC-PAY-2026-00003")),
    ("L21", "Step 6 · Owner's view", "Step 6: the owner sees everything without making phone calls.", "html", chapter_html(6, "The owner's view", "Dashboard, digest and AI assistant")),
    ("L22", "Owner dashboard (live)", "The live dashboard shows open orders, reports to approve, money to collect, each order's progress, the shop floor step by step, supplier reliability and the cash low point.", "page", f"/webhook/owner-dash?t={M.vt('dashboard')}"),
    ("L23", "Telegram · owner menu and AI assistant", "On Telegram the owner has a menu for everything. Or they can simply ask a question in Hindi or English: the AI assistant reads live ERPNext data and answers. It can only read; people still decide.", "phones", (["tg_01_owner_menu.png", "tg_10_ai.png"], "Ask in any language", ["Role menus: owner, supervisor, artisan, accountant", "AI reads live ERPNext data", "Read-only: decisions stay with people"])),
    ("L24", "Step 7 · Money", "Step 7: getting paid and planning cash.", "html", chapter_html(7, "Getting paid", "Reminders, MSMED interest, 13-week cash")),
    ("L25", "Telegram · money to collect", "Unpaid invoices are tracked. At day 15 and day 45 the owner approves a reminder, and the buyer's statement shows the interest owed under the MSMED Act.", "phones", (["tg_04_dues.png", "tg_05_cash.png"], "Money on the phone", ["Dues by age band", "Statement link per customer", "13-week cash warning"])),
    ("L26", "Buyer statement → 13-week cash forecast", "The statement shows each invoice and the MSMED interest. The 13-week cash forecast adds expected receipts, supplier payments, wages and overheads, and warns when cash will run short.", "page2", (f"/webhook/statement?c=C01&t={M.vt('stmt:C01')}", f"/webhook/cash-forecast?t={M.vt('cash')}")),
    ("L27", "Piece-rate wages → before/after scorecard", "Wages are calculated from approved pieces at standard minutes. The scorecard compares eleven KPIs before, target and now, measured live from ERPNext.", "page2", (f"/webhook/wages?from=2026-11-01&t={M.vt('wages')}", f"/webhook/scorecard?t={M.vt('score')}")),
    ("L27a", "Step 8 · Telegram feature tour", "Step 8: a tour of every Telegram feature, by role. All screens are real replies from the live bot.", "html", chapter_html(8, "Every Telegram feature", "Real replies from the live bot")),
    ("L27b", "Owner tools", "The owner can open the live dashboard, see orders waiting for a date decision, resend a supplier's confirmation link, and print QR labels for timber lots, all from the chat.", "phones", (["tg_t01_dashboard.png", "tg_t02_orders.png", "tg_t03_link.png", "tg_t04_labels.png"], "Owner tools", ["/dashboard – live dashboard link", "/orders – orders waiting for a date", "/link – supplier confirmation link", "/labels – QR labels for timber lots"])),
    ("L27c", "Shop floor overview", "The shop-floor overview shows every step of every order: done, in progress, waiting for approval, or with a problem. Pending shows reports to approve, like Ajay's 15 of 30 from the app. An artisan can report a problem; the supervisor and owner are alerted at once.", "phones", (["tg_t05_jobs.png", "tg_t06_pending.png", "tg_t16_problem.png"], "Shop floor", ["/jobs – every step of every order", "/pending – Approve / Reject", "/problem – instant alert to supervisor and owner"])),
    ("L27d", "Profit, wages and the morning digest", "The owner checks profit per order (estimated versus actual cost), the piece-rate wage sheet, and every morning at 09:00 gets a digest of orders, purchases, approvals, money and the cash low point.", "phones", (["tg_t07_cost.png", "tg_t11_wages.png", "tg_t15_digest.png"], "Profit, wages, digest", ["/cost – profit per order", "/wages – piece-rate wages", "09:00 digest via Make.com"])),
    ("L27e", "Traceability, adoption and scorecard", "The EU export pack is one command away once an order is dispatched. The usage report shows who is actually using the system, so the champion can help anyone who goes quiet. The scorecard compares results before and after.", "phones", (["tg_t08_eudr.png", "tg_t09_usage.png", "tg_t10_score.png"], "Export, adoption, results", ["/eudr – EU deforestation data pack", "/usage – who is using the system", "/score – before / after KPIs"])),
    ("L27f", "Hold an order + AI in Hindi", "If a buyer asks to wait, the owner puts the order on hold and resumes it later, with the reason recorded in ERPNext. And anyone can ask the AI assistant in Hindi: here it lists C01's unpaid invoices and the one over 45 days with MSMED interest.", "phones", (["tg_t12_hold.png", "tg_t13_resume.png", "tg_t14_ai_hindi.png"], "Hold, resume, ask in Hindi", ["/hold and /resume with a reason", "AI understands Hindi and Hinglish", "Answers from live ERPNext data"])),
    ("L27g", "Profit per order (live page)", "The profit page compares each order's estimated cost (bill of materials plus planned labour) with the actual cost so far (materials issued plus approved labour).", "page", f"/webhook/job-cost?t={M.vt('cost')}"),
    ("L28", "n8n · all automations", "Behind all of this are 25 small n8n workflows in six modules: order promise, suppliers, shop floor, traceability, money and the owner's view.", "image", "n8n_full/_workflow_list.png"),
    ("L29", "Business case", "In the base case the system costs about 1.3 lakh rupees to set up, pays back in about 4 months, and gives a three-year net present value of about 11 lakh rupees. Adoption, not software, decides the return.", "image", "charts/cumulative.png"),
    ("L30", "Thank you", "Shivalik shows that a small workshop can go digital with open-source ERP, low-code automation and the phones people already carry. Thank you.", "slide", "end"),
]


def app_wrap(which):
    side = {"artisan": ("Artisan reports from the app", ["Signs in (Microsoft in the Power Apps version)", "Sees live jobs from ERPNext", "Taps the total done", "Report goes to the supervisor on Telegram"]),
            "office": ("Office view", ["Orders and their status", "Money to collect + MSMED interest", "Reports waiting for approval"])}[which]
    return f"""<!doctype html><meta charset=utf-8><style>{M.CSS}body{{display:flex;gap:80px;align-items:center;justify-content:center;height:100vh;overflow:hidden}}
.ph{{width:400px;height:700px;margin-top:-60px;background:#111;border-radius:44px;padding:11px;box-shadow:0 30px 60px #0002}}
iframe{{width:378px;height:678px;border:0;border-radius:34px;background:#faf7f2}}.s{{width:560px;margin-top:-60px}}
.k{{color:#8a5a2b;font-weight:600;letter-spacing:.06em;text-transform:uppercase;font-size:18px}}h2{{font-size:42px;margin:12px 0 24px}}li{{font-size:23px;margin:0 0 14px}}
.n{{margin-top:26px;font-size:16px;color:#6b665d}}</style><div class=ph><iframe src="{APP}#key={KEY}"></iframe></div>
<div class=s><div class=k>Shivalik Karigar App · demo</div><h2>{side[0]}</h2><ul>{''.join(f'<li>{b}</li>' for b in side[1])}</ul>
<div class=n>Demo web app with live data; uses the same n8n endpoints as the Power Apps app.</div></div>"""


async def app_scene(pg, which, ms):
    f = OUT / f"app_{which}.html"; f.write_text(app_wrap(which), encoding="utf-8")
    await pg.goto(f.as_uri()); await pg.wait_for_timeout(1500)
    pg = pg.frame_locator("iframe")
    if which == "artisan":
        async def act():
            await asyncio.sleep(1.5); await pg.locator("text=Ajay Gupta").click(); await asyncio.sleep(2.5)
            await pg.locator("text=My jobs").first.click(); await pg.locator("text=open ·").wait_for(timeout=90000); await asyncio.sleep(3.5)
            await pg.locator(".card", has_text="HK-01").first.click(); await asyncio.sleep(3.5)
            await pg.locator(".qty button", has_text="15").first.click(); await asyncio.sleep(2.5)
            await pg.locator("#go").click(); await pg.locator("text=Back to my jobs").wait_for(timeout=90000)
        return act
    # load the office data BEFORE recording (it is cached in the app), then go back to the home screen
    await pg.locator("text=Raj Sharma").click(); await pg.locator(".tile", has_text="Orders").click()
    await pg.locator("text=SAL-ORD").first.wait_for(timeout=180000); await pg.locator("header .back").click(); await asyncio.sleep(1)
    async def act():
        await asyncio.sleep(2); await pg.locator(".tile", has_text="Orders").click(); await asyncio.sleep(5)
        await pg.locator("button", has_text="Money").click(); await asyncio.sleep(5)
        await pg.locator("button", has_text="Approvals").click(); await asyncio.sleep(4)
    return act


async def scene(ctx, phone_ctx, sc):
    sid, chip, text, kind, target = sc
    dur = secs(text) + (8 if kind == "app" else 0); ms = int(dur * 1000)
    wav = silent(sid, dur)
    ov = {"chip": chip, "text": text, "ms": ms - 600}
    if kind == "app":  # phone-size page, centred later by ffmpeg pad
        pg = await ctx.new_page(); act = await app_scene(pg, target, ms)
        await pg.evaluate(M.OVERLAY, ov)
        frames, t0 = await M.capture(pg, ms, act)
    else:
        pg = await ctx.new_page(); act = None
        if kind in ("html", "phones"):
            f = OUT / f"{sid}.html"
            f.write_text(target if kind == "html" else phones_html(target[0], target[1], target[2], ms - 1500), encoding="utf-8")
            await pg.goto(f.as_uri()); await pg.wait_for_timeout(600)
        elif kind == "slide":
            f = OUT / f"{sid}.html"; f.write_text(M.slide_html(target), encoding="utf-8"); await pg.goto(f.as_uri())
        elif kind == "image":
            f = OUT / f"{sid}.html"; f.write_text(M.image_html(f"{IMG}/{target}").replace("var(--d)", f"{dur}s"), encoding="utf-8"); await pg.goto(f.as_uri())
        elif kind == "tg":
            f = OUT / f"{sid}.html"; f.write_text(M.tg_html(target), encoding="utf-8"); await pg.goto(f.as_uri())
            act = lambda: pg.evaluate(f"window.play({ms - 900})")
        elif kind in ("erp", "page"):
            await pg.goto((ERP if kind == "erp" else B) + target, wait_until="networkidle", timeout=180000); await pg.wait_for_timeout(1200)
            await pg.keyboard.press("Escape")
            if kind == "page": await pg.evaluate("document.body.style.zoom='1.35'")
            act = lambda: M.wheel(pg, ms - 3000, 1200, 0.85)
        elif kind == "erptab":
            await pg.goto(ERP + target[0], wait_until="networkidle", timeout=180000); await pg.wait_for_timeout(1200)
            async def act():
                await pg.wait_for_timeout(1800); await pg.locator(".form-tabs .nav-link", has_text=target[1]).first.click()
                await pg.wait_for_timeout(1500); await pg.mouse.move(700, 450); await pg.mouse.wheel(0, 260)
        if kind == "page2":
            a, b = target
            url = lambda x: ERP + x if x.startswith("/app") else B + x
            msA = ms // 2
            async def go(x):
                await pg.goto(url(x), wait_until="networkidle", timeout=180000); await pg.wait_for_timeout(1000); await pg.keyboard.press("Escape")
                if not x.startswith("/app"): await pg.evaluate("document.body.style.zoom='1.35'")
            await go(a); await pg.evaluate(M.OVERLAY, ov)
            fA, t0 = await M.capture(pg, msA, lambda: M.wheel(pg, msA - 1400, 500, 0.6))
            await go(b); await pg.evaluate(M.OVERLAY, {**ov, "off": msA})
            fB, t0B = await M.capture(pg, ms - msA, lambda: M.wheel(pg, ms - msA - 2200, 500, 0.7))
            frames = fA + [(d, ts - t0B + t0 + msA / 1000) for d, ts in fB]
        else:
            await pg.evaluate(M.OVERLAY, ov)
            frames, t0 = await M.capture(pg, ms, act)
    out = OUT / f"{sid}.mp4"
    M.frames_to_mp4(frames, t0, dur, wav, out)
    await pg.close()
    print(f"{sid} {dur:5.1f}s {len(frames):4d} frames  {chip}", flush=True)


async def main(only):
    async with M.async_playwright() as p:
        br = await p.chromium.launch(channel="chrome")
        ctx = await br.new_context(viewport={"width": 1440, "height": 810}, device_scale_factor=4 / 3, color_scheme="light", locale="en-IN")
        r = await ctx.request.post(ERP + "/api/method/login", form={"usr": M.E["ERP_LOGIN_EMAIL"], "pwd": M.E["ERP_LOGIN_PASSWORD"]})
        print("ERPNext login", r.status, flush=True)
        phone_ctx = await br.new_context(viewport={"width": 400, "height": 810}, device_scale_factor=4 / 3, color_scheme="light")
        await (await ctx.new_page()).goto(B + "/healthz", timeout=180000)
        for sc in S:
            if not only or sc[0] in only:
                await scene(ctx, phone_ctx, sc)
        await br.close()
    parts = [OUT / f"{sc[0]}.mp4" for sc in S]
    if not all(x.exists() for x in parts):
        print("not all scenes recorded yet"); return
    (OUT / "all.txt").write_text("\n".join(f"file '{x.as_posix()}'" for x in parts), encoding="utf-8")
    final = ROOT / "reports" / "Shivalik_Full_Walkthrough.mp4"
    subprocess.run([M.FF, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(OUT / "all.txt"), "-c", "copy", "-movflags", "+faststart", str(final)], check=True)
    print(f"wrote {final} ({final.stat().st_size / 1e6:.1f} MB, {sum(secs(s[2]) + (8 if s[3] == 'app' else 0) for s in S) / 60:.1f} min)")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:]))
