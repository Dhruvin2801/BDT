"""V3 demo video (~5.5 min), same order of telling as a classic problem -> solution -> live system -> results video,
in the deck's teal/orange theme. Reuses make_video.py (TTS, Chrome screencast capture, encoding).
Usage:  python video_build/make_video_v3.py            (all scenes)  ->  reports/Shivalik_Demo_Video_v3.mp4
        python video_build/make_video_v3.py V05 V09     (re-record only these scenes, then re-join)
"""
import asyncio, json, pathlib, subprocess, sys
import make_video as M
from playwright.async_api import async_playwright

ROOT = M.ROOT
OUT = ROOT / "video_build" / "out_v3"; OUT.mkdir(parents=True, exist_ok=True)
M.OUT = OUT
TEAL, DARK, ORANGE, MINT, PALE, INK = "#124A4D", "#0B2E30", "#D9822B", "#E3ECEA", "#F2F6F5", "#1B2B2C"
M.CSS = f""":root{{--paper:{PALE};--ink:{INK};--muted:#5F7273;--teak:{TEAL};--green:{ORANGE};--line:#CFDDDA}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font-family:Calibri,'Segoe UI',Arial,sans-serif}}"""
OVERLAY = M.OVERLAY.replace("background:#8a5a2b", f"background:{TEAL};border-bottom:3px solid {ORANGE}").replace("background:#1c1b19e6", "background:#0B2E30eb")
B, vt = M.B, M.vt

# ---------------------------------------------------------------- themed slides
def slide_html(kind):
    base = f"""<!doctype html><meta charset=utf-8><style>{M.CSS}
.top{{background:{DARK};color:#fff;padding:54px 110px 46px}}.k{{color:{ORANGE};font-weight:700;letter-spacing:.14em;text-transform:uppercase;font-size:20px}}
h1{{font-size:60px;line-height:1.08;margin:16px 0 0;font-weight:700}}.wrap{{padding:46px 110px}}
.in{{opacity:0;transform:translateY(18px);animation:in .7s forwards}}@keyframes in{{to{{opacity:1;transform:none}}}}
.d1{{animation-delay:.5s}}.d2{{animation-delay:1.1s}}.d3{{animation-delay:1.7s}}.d4{{animation-delay:2.3s}}.d5{{animation-delay:2.9s}}.d6{{animation-delay:3.5s}}
.chain{{display:flex;gap:14px;align-items:stretch}}.step{{flex:1;background:#fff;border:1px solid var(--line);border-top:6px solid {TEAL};border-radius:12px;padding:20px 18px}}
.step b{{display:block;font-size:24px;color:{TEAL}}}.step span{{font-size:19px;color:var(--muted)}}.arr{{align-self:center;color:{ORANGE};font-size:34px;font-weight:700}}
.cards{{display:flex;gap:22px;margin-top:34px}}.card{{flex:1;background:{TEAL};color:#fff;border-radius:14px;padding:26px 26px}}
.card b{{display:block;font-size:50px;color:#fff}}.card b i{{font-style:normal;color:{ORANGE}}}.card span{{font-size:20px;color:{MINT}}}
.big{{background:{ORANGE};color:#fff}}.big span{{color:#fff}}.foot{{margin-top:26px;font-size:17px;color:var(--muted)}}</style>"""
    if kind == "problem":
        steps = [("Date promised", "from memory, no stock check"), ("Shortage found", "at the cutting bench"), ("Supplier late", "found on the day"),
                 ("Late delivery", "distributor deducts 3%"), ("Payment late", "about 60 days")]
        cards = [("57.7%", "orders on time and in full"), ("31%", "of delays from shortages"), ("60 days", "to get paid"), ("₹13.1 L", "lost every year")]
        return base + f"""<div class=top><div class=k>The problem · Shivalik Woodcraft Works, Saharanpur</div>
<h1>A 14-person workshop that runs on memory</h1></div><div class=wrap>
<div class=chain>{''.join(f'<div class="step in d{min(i+1,5)}"><b>{a}</b><span>{b}</span></div>' + ('<div class="arr in d%d">→</div>' % min(i+1,5) if i < 4 else '') for i, (a, b) in enumerate(steps))}</div>
<div class=cards>{''.join(f'<div class="card in d{i+2}{" big" if i == 3 else ""}"><b>{a}</b><span>{b}</span></div>' for i, (a, b) in enumerate(cards))}</div>
<div class=foot>₹1.8 crore turnover · 70% of revenue from one distributor (C01) · notebooks, WhatsApp and the owner's phone hold the business together</div></div>"""
    if kind == "solution":
        steps = [("Distributor", "order API + status link"), ("n8n", "25 workflows enforce 6 rules"), ("ERPNext", "the one record"),
                 ("People", "Telegram · Power Apps · phone links"), ("Owner", "dashboard · 09:00 digest · AI")]
        cards = [("1–2 days <i>→</i> 1 min", "to confirm a delivery date"), ("End of day <i>→</i> 17 min", "from report to approval"),
                 ("0% <i>→</i> 100%", "timber lots traceable"), ("₹11.06 L", "3-year NPV · payback 4.3 months")]
        return base + f"""<div class=top><div class=k>The solution · rules and one record, not a big ERP project</div>
<h1>Every hand-off is checked, every decision stays with a person</h1></div><div class=wrap>
<div class=chain>{''.join(f'<div class="step in d{min(i+1,5)}"><b>{a}</b><span>{b}</span></div>' + ('<div class="arr in d%d">→</div>' % min(i+1,5) if i < 4 else '') for i, (a, b) in enumerate(steps))}</div>
<div class=cards>{''.join(f'<div class="card in d{i+2}{" big" if i == 3 else ""}"><b>{a}</b><span>{b}</span></div>' for i, (a, b) in enumerate(cards))}</div>
<div class=foot>Running cost under ₹1 lakh a year · ERPNext v16 (Frappe Cloud) · n8n on Render · Telegram + Gemini · Power Apps + SharePoint · Make.com</div></div>"""
    return base + f"""<div class=top style="padding:150px 110px 120px"><div class=k>Shivalik Woodcraft Works · Building Digital Transformation</div>
<h1 style="font-size:76px">Start with the rules.<br>Name a champion.</h1></div><div class=wrap>
<div class=cards style="margin-top:10px"><div class="card in d1"><b>4.3 months</b><span>payback, base case</span></div><div class="card in d2"><b>25</b><span>live n8n automations</span></div>
<div class="card in d3 big"><b>₹11.06 L</b><span>3-year NPV at 12%</span></div></div>
<div class="foot in d4" style="font-size:22px;margin-top:40px">Try it: Telegram @bdtgrp_bot · github.com/Dhruvin2801/BDT · Thank you</div></div>"""


def imgs_html(files, ms):
    tags = ''.join(f'<img src="{M.IMG}/{f}">' for f in files)
    return f"""<!doctype html><meta charset=utf-8><style>{M.CSS}body{{height:100vh;overflow:hidden;background:#fff}}
img{{position:absolute;inset:0;margin:auto;max-width:94vw;max-height:84vh;opacity:0;transition:opacity .6s,transform 12s linear;transform:scale(1)}}
img.on{{opacity:1;transform:scale(1.06)}}</style>{tags}
<script>window.play=function(total){{const im=[...document.images];const each=total/im.length;
im.forEach((x,i)=>setTimeout(()=>{{im.forEach(y=>y.classList.remove('on'));x.classList.add('on')}},i*each));}}</script>"""


TG_ORDER = M.TG_ORDER
TG_SHOP = M.TG_SHOP
TG_AI = M.TG_AI

# ---------------------------------------------------------------- scenes: (id, chip, narration, kind, target)
S = [
    ("V01", "The problem", "Shivalik Woodcraft Works is a fourteen-person wood workshop in Saharanpur, with one point eight crore rupees of turnover. It runs on memory. Dates are promised without checking stock, shortages are found at the cutting bench, and buyers take about sixty days to pay. Only fifty-eight percent of orders ship on time and in full, and that costs about thirteen lakh rupees a year.", "slide", "problem"),
    ("V02", "The solution", "Our answer is not a big ERP project. It is six rules and one record. ERPNext holds every order, item, job and invoice. Twenty-five n8n workflows enforce the rules. And each person works in a channel they already know: Telegram, a Power Apps app, a phone link, or a morning digest.", "slide", "solution"),
    ("V03", "Architecture · who uses what", "Here is the architecture. The distributor, suppliers, artisans, supervisor, office staff and owner each get their own channel. Only n8n talks to ERPNext, so every rule is applied in one place. Let's follow one real order from start to finish.", "image", "diagrams/architecture.png"),
    ("V04", "Step 1 · Order arrives · n8n N1 → ERPNext (R1)", "Step one. The distributor's order arrives through an API. The n8n intake workflow validates it, creates a draft sales order in ERPNext, and checks every material against stock and workstation load. Boards, handles and cartons are short, so it works out the earliest honest date.", "imgs", ["n8n_full/shivN1orderIntake.png", "erpnext/erp_02_sales_order_section.png"]),
    ("V05", "Telegram · the owner decides (R5)", "The owner gets the order on Telegram, with the shortages, supplier options and the suggested date. One tap confirms it, and the distributor's status link updates. When a supplier confirms late, the owner gets a backup and switches with one tap.", "tg", "order"),
    ("V06", "Step 2 · Suppliers confirm in writing (R2)", "Step two. Each purchase order gets a signed phone link. The supplier confirms the date and quantity without logging in. The owner's switch to supplier S02, and the reason, are saved on the purchase order in ERPNext.", "imgs", ["pages/supplier_form.png", "erpnext/erp_08_purchase_order_section.png"]),
    ("V07", "Step 3 · Timber arrives with a passport (R3)", "Step three. When timber arrives, its moisture is checked: ten point five percent, accepted. It becomes a batch with a lot passport: species, origin, transit pass and harvest plot. QR labels on the stack open that passport, which is what EU buyers need under the deforestation regulation.", "imgs", ["erpnext/erp_16_quality_inspection_section.png", "erpnext/erp_05_batch_passport_section.png", "pages/lot_qr_labels.png"]),
    ("V08", "Step 4 · Shop floor on Telegram (R4)", "Step four. ERPNext turns the order into work orders, with a job card for every step. On Telegram, artisans see only their own workstation's jobs, in Hindi and English, and tap the total done. The supervisor approves or rejects. Nothing is posted before that.", "tg", "shop"),
    ("V08b", "ERPNext · the approved count, posted (live)", "In ERPNext, the approved twenty-five is now a time log on the job card, against the artisan. Piece-rate wages are calculated only from approved work, so pay disputes disappear.", "erptab", ("/app/job-card/PO-JOB00008", "Time logs")),
    ("V09", "Power Apps · Shivalik Karigar App", "Staff with a Microsoft account can use the Shivalik Karigar app, built in Power Apps. Nishant, an artisan in finishing, opens his job, reports fifteen of thirty, and it waits for review. The owner sees orders, money to collect, and every recent report.", "imgs", ["powerapps/fig14.png", "powerapps/fig15.png", "powerapps/fig46.png"]),
    ("V11", "Step 5 · Dispatch, EU pack, invoice, payment", "Step five. Both work orders finish: forty-nine good trays, one rejected at inspection, and thirty key holders. n8n sends a dispatch notice listing the timber lots inside, the EU export pack is ready at once, and the invoice is raised the same day and paid.", "imgs", ["erpnext/erp_25_work_orders_done.png", "pages/dispatch_notice.png", "pages/eudr_pack.png", "erpnext/erp_23_sales_invoice_paid.png"]),
    ("V12", "Step 6 · Owner dashboard (live)", "Step six: the owner sees everything without a phone call. The live dashboard shows each order's progress, the shop floor step by step, the bottleneck, supplier reliability, money to collect and the cash low point.", "page", f"/webhook/owner-dash?t={vt('dashboard')}"),
    ("V13", "Make.com · 09:00 morning digest", "Every morning at nine, a Make dot com schedule calls n8n, and the owner gets a digest on Telegram: open orders, purchases, reports to approve, money to collect, and when cash runs short.", "image", "powerapps/fig47.png"),
    ("V14", "Telegram · AI assistant (Gemini)", "Anyone can also just ask, in Hindi or English, or by voice note. The Gemini assistant picks the right live ERPNext data and answers in seconds, showing only what that person's role allows. It can only read. People still decide.", "tg", "ai"),
    ("V15", "Money · statement and 13-week cash (live)", "Getting paid was the owner's biggest blind spot. Reminders go out at day fifteen and day forty-five, after the owner approves, and the buyer statement shows interest owed under the MSMED Act. The thirteen-week cash forecast warns when cash will run short.", "page2", (f"/webhook/statement?c=C01&t={vt('stmt:C01')}", f"/webhook/cash-forecast?t={vt('cash')}")),
    ("V16", "Wages and before/after scorecard (live)", "Wages are calculated from approved pieces only. The scorecard tracks eleven measures before and after, live from ERPNext: dates confirmed in one minute instead of two days, and every timber lot traceable.", "page2", (f"/webhook/wages?from=2026-11-01&t={vt('wages')}", f"/webhook/scorecard?t={vt('score')}")),
    ("V17", "Business case · 25 workflows", "All of this runs on twenty-five small n8n workflows, version-controlled on GitHub, for under one lakh rupees a year. In the base case it pays back in about four months, with a three-year net present value of about eleven lakh rupees.", "imgs", ["n8n_full/_workflow_list.png", "charts/cumulative.png"]),
    ("V18", "Thank you", "Start with the rules, and name a champion. A small workshop can go digital with open-source ERP, low-code automation, and the phones people already carry. Thank you.", "slide", "end"),
]


# story narration pitched to the owner (overrides the scene texts above)
PITCH = json.loads((ROOT / "video_build" / "pitch.json").read_text(encoding="utf-8"))
S = [(sid, chip, PITCH.get(sid, text), kind, target) for sid, chip, text, kind, target in S]
def _pitch_tts(sid, text):  # Microsoft neural Indian-English voice (no daily quota), saved as 24 kHz mono wav
    f = OUT / f"{sid}.wav"
    if f.exists(): return f
    import edge_tts
    mp3 = OUT / f"{sid}.mp3"
    asyncio.run(edge_tts.Communicate(text, "en-IN-NeerjaNeural", rate="+4%").save(str(mp3))) if not _in_loop() else _thread_tts(text, mp3)
    subprocess.run([M.FF, "-y", "-loglevel", "error", "-i", str(mp3), "-ac", "1", "-ar", "24000", str(f)], check=True)
    return f
def _in_loop():
    try: asyncio.get_running_loop(); return True
    except RuntimeError: return False
def _thread_tts(text, mp3):
    import threading, edge_tts
    t = threading.Thread(target=lambda: asyncio.run(edge_tts.Communicate(text, "en-IN-NeerjaNeural", rate="+4%").save(str(mp3)))); t.start(); t.join()
M.tts = _pitch_tts


async def scene(ctx, sc):
    sid, chip, text, kind, target = sc
    wav = M.tts(sid, text)
    dur = M.wav_len(wav) + 1.4
    ms = int(dur * 1000)
    pg = await ctx.new_page()
    ov = {"chip": chip, "text": text, "ms": ms - 600}

    async def goto(url, zoom=None):
        await pg.goto(url, wait_until="networkidle", timeout=180000)
        await pg.wait_for_timeout(1200)
        if zoom: await pg.evaluate(f"document.body.style.zoom='{zoom}'")

    act = None
    if kind in ("slide", "image", "tg", "imgs"):
        f = OUT / f"{sid}.html"
        html = {"slide": lambda: slide_html(target), "image": lambda: M.image_html(f"{M.IMG}/{target}").replace("var(--d)", f"{dur}s"),
                "tg": lambda: M.tg_html(target), "imgs": lambda: imgs_html(target, ms)}[kind]()
        f.write_text(html, encoding="utf-8")
        await pg.goto(f.as_uri(), wait_until="load")
        await pg.wait_for_timeout(300)
        if kind == "tg": act = lambda: pg.evaluate(f"window.play({ms - 900})")
        if kind == "imgs":
            await pg.wait_for_function("[...document.images].every(i=>i.complete)", timeout=60000)
            act = lambda: pg.evaluate(f"window.play({ms - 300})")
    elif kind == "erptab":
        await goto(M.ERP + target[0])
        async def act():
            await pg.wait_for_timeout(1800)
            await pg.locator(".form-tabs .nav-link", has_text=target[1]).first.click()
            await pg.wait_for_timeout(1500)
            await pg.mouse.move(700, 450); await pg.mouse.wheel(0, 260)
    elif kind == "page":
        await goto(B + target, "1.35")
        act = lambda: M.wheel(pg, ms - 3000, 1200, 0.85)
    elif kind == "page2":
        a, b = target
        import re
        sents = re.findall(r"[^.!?]+[.!?]+", text) or [text]
        cum = [sum(len(x) for x in sents[:k + 1]) for k in range(len(sents))]
        cut = min(cum[:-1] or cum, key=lambda c: abs(c - len("".join(sents)) / 2))
        msA = int((ms - 600) * cut / len("".join(sents))) + 300
        await goto(B + a, "1.35"); await pg.evaluate(OVERLAY, ov)
        fA, t0 = await M.capture(pg, msA, lambda: M.wheel(pg, msA - 1400, 500, 0.8))
        await goto(B + b, "1.35"); await pg.evaluate(OVERLAY, {**ov, "off": msA})
        fB, t0B = await M.capture(pg, ms - msA, lambda: M.wheel(pg, ms - msA - 2200, 500, 0.85))
        frames = fA + [(d, ts - t0B + t0 + msA / 1000) for d, ts in fB]
    if kind != "page2":
        await pg.evaluate(OVERLAY, ov)
        frames, t0 = await M.capture(pg, ms, act)
    out = OUT / f"{sid}.mp4"
    M.frames_to_mp4(frames, t0, dur, wav, out)
    await pg.close()
    print(f"{sid} {dur:5.1f}s {len(frames):4d} frames  {chip}", flush=True)


async def main(only):
    async with async_playwright() as p:
        br = await p.chromium.launch(channel="chrome")
        ctx = await br.new_context(viewport={"width": 1440, "height": 810}, device_scale_factor=4 / 3, color_scheme="light", locale="en-IN")
        r = await ctx.request.post(M.ERP + "/api/method/login", form={"usr": M.E["ERP_LOGIN_EMAIL"], "pwd": M.E["ERP_LOGIN_PASSWORD"]})
        print("ERPNext login", r.status)
        await (await ctx.new_page()).goto(B + "/healthz", timeout=180000)  # wake the free server first
        for sc in S:
            if not only or sc[0] in only:
                await scene(ctx, sc)
        await br.close()
    parts = [OUT / f"{sc[0]}.mp4" for sc in S]
    if not all(x.exists() for x in parts):
        print("not all scenes recorded yet - skipping the final join"); return
    (OUT / "all.txt").write_text("\n".join(f"file '{x.as_posix()}'" for x in parts), encoding="utf-8")
    final = ROOT / "reports" / "Shivalik_Demo_Video_v3.mp4"
    subprocess.run([M.FF, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(OUT / "all.txt"), "-c", "copy", "-movflags", "+faststart", str(final)], check=True)
    total = sum(M.wav_len(OUT / f"{sc[0]}.wav") + 1.4 for sc in S)
    print(f"wrote {final} ({final.stat().st_size / 1e6:.1f} MB, {total / 60:.1f} min)")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:]))
