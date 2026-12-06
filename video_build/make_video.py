"""Builds the ~4-minute demo video (V1): live pages + ERPNext screen recording, Telegram replays, Gemini TTS narration, captions.
Usage:  python video_build/make_video.py            (all scenes)      ->  reports/Shivalik_Demo_Video.mp4
        python video_build/make_video.py s03 s07     (re-record only these scenes, then re-join)
Needs .env: GEMINI_API_KEY, ERP_URL, ERP_LOGIN_EMAIL, ERP_LOGIN_PASSWORD, RENDER_URL, SUPPLIER_LINK_SECRET.  pip install imageio-ffmpeg playwright
Frames come from Chrome's screencast (sharp 1920x1080), not Playwright's low-bitrate video.
"""
import asyncio, base64, re, hashlib, hmac, io, json, pathlib, subprocess, sys, time, wave
import requests, imageio_ffmpeg
from dotenv import dotenv_values
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
E = dotenv_values(ROOT / ".env")
OUT = ROOT / "video_build" / "out"; OUT.mkdir(parents=True, exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()
B, ERP = E["RENDER_URL"].rstrip("/"), E["ERP_URL"].rstrip("/")
vt = lambda k: hmac.new(E["SUPPLIER_LINK_SECRET"].encode(), ("view:" + k).encode(), hashlib.sha256).hexdigest()[:20]
pt = lambda po: hmac.new(E["SUPPLIER_LINK_SECRET"].encode(), po.encode(), hashlib.sha256).hexdigest()[:20]
IMG = (ROOT / "docs" / "images").as_uri()
TTS_MODEL, VOICE = "gemini-3.8-flash-tts", "Kore"

# ---------------------------------------------------------------- Telegram replays (texts are the bot's real message formats)
BTN = lambda *rows: {"btn": [list(r) for r in rows]}
TG_ORDER = [
    ("bot", "🧾 New order SAL-ORD-2026-00004 from C01\n• TR-02 × 50\n• HK-01 × 30\n\n⚠️ Short: WD-01 4, HW-01 10, PK-02 5\n  WD-01: S01: 5 = ₹4,750, arrives in 6 days | S02: 4 = ₹4,400, arrives in 2 days\n\n📅 Suggested delivery: Sat, 12 Dec (bottleneck: Assembly)\nNothing is promised to the distributor until you confirm.", BTN(["✅ Confirm Sat, 12 Dec"], ["✏️ Change date"])),
    ("tap", "✅ Confirm Sat, 12 Dec"),
    ("bot", "✅ SAL-ORD-2026-00004 confirmed for Sat, 12 Dec.\nThe distributor's status link now shows this date.", None),
    ("bot", "🚨 S01 confirmed PUR-ORD-2026-00017 LATE\ndate Wed, 9 Dec is after need Tue, 8 Dec\n\nBackup options:\n• S02: WD-01 4 = ₹4,400, arrives Tue, 8 Dec ✅ meets need\n\nYou decide (R5):", BTN(["🔁 Switch to S02"], ["⏳ Keep S01"])),
    ("tap", "🔁 Switch to S02"),
    ("bot", "✅ Switched: new purchase order PUR-ORD-2026-00018 to S02 (draft). The reason is saved on the order.", None),
]
TG_SHOP = [
    ("me", "/kaam"),
    ("bot", "Your jobs / आपके काम (Assembly):", BTN(["Assemble - fit hardware · TR-02 (0/50)"])),
    ("tap", "Assemble - fit hardware · TR-02 (0/50)"),
    ("bot", "Assemble - fit hardware · TR-02 (0/50)\nHow many are done IN TOTAL so far?\nअब तक कुल कितने पूरे हुए?", BTN(["13", "25", "38", "✅ All 50 / सब"], ["⚠️ Problem / समस्या"])),
    ("tap", "25"),
    ("bot", "Sent to supervisor ✅ 25/50\nसुपरवाइज़र को भेजा गया।", None),
    ("sep", "Supervisor Ravi Kumar's phone"),
    ("bot", "👷 Mohan Lal reports 25/50 done\nAssemble - fit hardware · TR-02 · MFG-WO-2026-00009\nNothing is posted until you approve (R4).", BTN(["✅ Approve", "❌ Reject"])),
    ("tap", "✅ Approve"),
    ("bot", "✅ Posted 25/50 on PO-JOB00010.", None),
]
TG_AI = [  # answers are the assistant's real replies from the 6 Dec 2026 tests
    ("me", "what if C01 pays 30 days late, when does cash run out?"),
    ("bot", "🤖 If C01 pays 30 days late, cash runs out in Week 7 (starting 11 Jan 2027).\n\nWeek 7 closing balance: −₹7,885\nMaximum cash deficit: −₹1,71,870 in Week 12\nWeekly outflows: ₹34,805 (wages ₹24,420 + overheads ₹10,385)\n\nType /cash to view the full 13-week cash forecast.", None),
    ("me", "C01 kitna paisa dena hai? aur interest?"),
    ("bot", "🤖 C01 ke kul ₹10,040 baaki hain.\n1. SINV-26-00003: ₹6,800 (21 din purana, 0 interest)\n2. SINV-26-00004: ₹3,240 (51 din purana)\nMSMED Act Section 16 ke tehat 45 din se upar wale bill par ₹9 ka interest bana hai.\nStatement bhejne ke liye /dues use karein.", None),
    ("sep", "Supervisor asks"),
    ("me", "mohan lal ki is hafte ki kamai kitni hai?"),
    ("bot", "🤖 Mohan Lal ki is hafte (30 Nov – 6 Dec) ki approved kamai ₹787.50 hai.\nUnhone 50 pieces ka kaam pura kiya hai (1,350 minute).", None),
]

# ---------------------------------------------------------------- scenes: (id, chip, narration, kind, target)
S = [
    ("s01", "Shivalik Woodcraft Works · the problem", "This is Shivalik Woodcraft Works, a fourteen-person workshop in Saharanpur that makes wooden trays, key holders and boxes. One distributor brings seventy percent of its revenue. Today only fifty-eight percent of orders ship complete and on time, and almost a third of the delays come from material shortages that nobody saw coming.", "slide", "title"),
    ("s02", "Architecture · six tools, one record", "We built a cloud system with ERPNext as the single record. n8n runs twenty-five automations. Telegram is how the owner, supervisor and artisans work. Make dot com schedules the morning digest, and Power Apps gives the office a mobile view. Six business rules drive the design. For example, no delivery date is promised before materials and capacity are checked.", "image", "diagrams/architecture.png"),
    ("s03", "N1 · Order intake with material check (R1)", "When the distributor sends an order, n8n creates a draft sales order and checks every material against stock. This order is short of boards, handles and cartons. The system works out the earliest honest date, the twelfth of December, and writes the result onto the order in ERPNext.", "erp", "/app/sales-order/SAL-ORD-2026-00004"),
    ("s04", "Telegram · owner decides (R5) — replay", "The owner gets the order on Telegram with the shortages, supplier options and the suggested date. One tap confirms it, and the distributor sees the date. Later, supplier S01 confirmed late. The owner was alerted with a backup from S02 and switched with one tap.", "tg", "order"),
    ("s05", "N2 · Supplier confirms on a phone link (R2)", "Suppliers confirm their date and quantity on a simple signed link, with no login. The owner's decision and the reason are saved on the new purchase order in ERPNext.", "page2", (f"/webhook/n2-supplier?po=PUR-ORD-2026-00018&t={pt('PUR-ORD-2026-00018')}", "/app/purchase-order/PUR-ORD-2026-00018")),
    ("s06", "N3 · Shop floor by Telegram (R4) — replay", "On the shop floor, artisans see only the jobs at their workstation, in Hindi or English, and report the total pieces done with one tap. A photo can be added as proof. Nothing is posted until the supervisor approves.", "tg", "shop"),
    ("s07", "ERPNext · job card time logs", "After approval, the time log is posted on the job card in ERPNext, against the artisan, so piece-rate wages are calculated automatically from approved work only.", "erptab", ("/app/job-card/PO-JOB00010", "Time logs")),
    ("s08", "Owner dashboard (live)", "The owner's live dashboard shows each order's status, the shop floor, the bottleneck at finishing, supplier reliability, money to collect, and the lowest cash point in the next thirteen weeks.", "page", f"/webhook/owner-dash?t={vt('dashboard')}"),
    ("s09", "Money · receivables and 13-week cash", "Money was the owner's biggest blind spot. Overdue invoices get reminders at day fifteen and day forty-five, and the buyer statement shows the interest owed under the MSMED Act. The thirteen-week cash forecast shows that, on booked business alone, cash runs short in week eight.", "page2", (f"/webhook/statement?c=C01&t={vt('stmt:C01')}", f"/webhook/cash-forecast?t={vt('cash')}")),
    ("s10", "R3 · Timber lot passport and QR labels", "Every timber lot carries a passport: species, origin, transit pass, harvest plot and moisture readings. It prints as QR labels, and supports the European deforestation regulation for export buyers.", "page2", (f"/webhook/lot?b=WD01-S02-261204&t={vt('lot:WD01-S02-261204')}", f"/webhook/lot-qr?t={vt('qr')}")),
    ("s11", "N6 · AI assistant (Gemini) — replay", "New this week is an AI assistant. Anyone can ask in Hindi or English, or send a voice note. Gemini picks the right live data and answers in seconds, seeing only what that person's role allows. It can only read. The owner and the supervisor still decide.", "tg", "ai"),
    ("s12", "n8n · 25 workflows behind the scenes", "Behind all of this are twenty-five n8n workflows, mostly JavaScript calling the ERPNext API, with every line version-controlled on GitHub.", "image", "n8n_full/_workflow_list.png"),
    ("s13", "Results · scorecard and cost-benefit", "We track eleven KPIs before and after. In the base case the system costs about one point three lakh rupees to set up, pays back in about four months, and gives a three-year net present value of about eleven lakh rupees.", "page2", (f"/webhook/scorecard?t={vt('score')}", "@charts/cumulative.png")),
    ("s14", "Thank you", "Shivalik shows that a small workshop can go digital with open-source ERP, low-code automation and the phones people already carry. Thank you.", "slide", "end"),
]

CSS = """:root{--paper:#faf7f2;--ink:#1c1b19;--muted:#6b665d;--teak:#8a5a2b;--green:#2f7d4f;--line:#e7e0d4}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font-family:'Segoe UI',Arial,sans-serif}"""


# ---------------------------------------------------------------- narration
def tts(sid, text):
    f = OUT / f"{sid}.wav"
    if f.exists():
        return f
    # free plan: 10 clips a day per TTS model -> fall through to the next model (same voice) on 429
    for attempt, model in enumerate([TTS_MODEL, TTS_MODEL, "gemini-3.1-flash-tts-preview", "gemini-3.1-flash-tts-preview", "gemini-3.8-flash-lite-tts", "gemini-3.8-flash-lite-tts"]):
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", headers={"x-goog-api-key": E["GEMINI_API_KEY"]},
                          json={"contents": [{"parts": [{"text": text}]}], "generationConfig": {"responseModalities": ["AUDIO"],
                                "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}}}}, timeout=180)
        if r.ok:
            break
        print("  tts", sid, model, r.status_code, "- trying again / next model")
        if r.status_code != 429 or attempt % 2 == 0: time.sleep(20)
    r.raise_for_status()
    data = base64.b64decode(r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
    if data[:4] != b"RIFF":  # raw 24 kHz 16-bit mono PCM -> wrap
        bio = io.BytesIO()
        with wave.open(bio, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(data)
        data = bio.getvalue()
    f.write_bytes(data)
    return f


def wav_len(f):
    with wave.open(str(f)) as w:
        return w.getnframes() / w.getframerate()


# ---------------------------------------------------------------- local HTML for slides / images / Telegram replays
def slide_html(kind):
    if kind == "title":
        tiles = [("57.7%", "orders on time and complete"), ("31%", "of delays from material shortages"), ("70%", "revenue from one distributor"), ("60 days", "to get paid")]
        body = f"""<div class=wrap><div class=kicker>NMIMS · Building Digital Transformation · Group project</div>
<h1>Digitising a 14-person woodcraft workshop<br>with cloud ERP</h1><p class=sub>Shivalik Woodcraft Works, Saharanpur (Uttar Pradesh) · ₹1.8 crore turnover · hypothetical case, synthetic data</p>
<div class=tiles>{''.join(f'<div class=tile><b>{a}</b><span>{b}</span></div>' for a, b in tiles)}</div></div>"""
    else:
        body = """<div class=wrap><div class=kicker>Shivalik Woodcraft Works</div><h1>Thank you</h1>
<p class=sub>ERPNext · n8n · Telegram · Gemini AI · Make.com · Power Apps</p>
<div class=tiles><div class=tile><b>4.3 months</b><span>payback (base case)</span></div><div class=tile><b>₹11 lakh</b><span>3-year NPV at 12%</span></div><div class=tile><b>25</b><span>live automations</span></div></div>
<p class=sub style="margin-top:46px">github.com/Dhruvin2801/BDT · @bdtgrp_bot</p></div>"""
    return f"""<!doctype html><meta charset=utf-8><style>{CSS}
.wrap{{padding:120px 140px}}.kicker{{color:var(--teak);font-weight:600;letter-spacing:.08em;text-transform:uppercase;font-size:22px}}
h1{{font-size:68px;line-height:1.1;margin:24px 0 18px;font-weight:700}}.sub{{font-size:26px;color:var(--muted)}}
.tiles{{display:flex;gap:28px;margin-top:70px}}.tile{{flex:1;background:#fff;border:1px solid var(--line);border-top:6px solid var(--teak);border-radius:14px;padding:30px}}
.tile b{{display:block;font-size:54px;color:var(--teak)}}.tile span{{font-size:22px;color:var(--muted)}}
.tile{{opacity:0;transform:translateY(20px);animation:in .7s forwards}}.tile:nth-child(2){{animation-delay:.6s}}.tile:nth-child(3){{animation-delay:1.2s}}.tile:nth-child(4){{animation-delay:1.8s}}
@keyframes in{{to{{opacity:1;transform:none}}}}</style>{body}"""


def image_html(src):
    return f"""<!doctype html><meta charset=utf-8><style>{CSS}body{{display:flex;align-items:center;justify-content:center;height:100vh;overflow:hidden;background:#fff}}
img{{max-width:96vw;max-height:92vh;animation:z var(--d) ease-in-out forwards}}@keyframes z{{from{{transform:scale(1)}}to{{transform:scale(1.12)}}}}</style><img src="{src}">"""


def tg_html(name):
    msgs = {"order": TG_ORDER, "shop": TG_SHOP, "ai": TG_AI}[name]
    side = {"order": ("Owner decides on Telegram", ["Order arrives with shortages, supplier options and a suggested date", "One tap confirms; the distributor's status link updates", "Late supplier → alert with a backup → switch in one tap"]),
            "shop": ("Artisans report, supervisor approves", ["Each artisan sees only their workstation's jobs", "Hindi + English buttons, cumulative counts", "Nothing is posted to ERPNext until approved (R4)"]),
            "ai": ("Ask anything, in any language", ["Gemini chooses which live ERPNext data to read", "Role-filtered: artisans never see money", "Read-only: people still decide (R4, R5)"])}[name]
    return f"""<!doctype html><meta charset=utf-8><style>{CSS}
body{{display:flex;gap:80px;align-items:center;justify-content:center;height:100vh;overflow:hidden}}
.phone{{width:400px;height:668px;margin-top:-70px;background:#111;border-radius:46px;padding:12px;box-shadow:0 30px 60px #0002}}
.scr{{background:#dfe7d8;height:100%;border-radius:36px;overflow:hidden;display:flex;flex-direction:column}}
.top{{background:#fff;padding:16px 18px 10px;display:flex;gap:12px;align-items:center;border-bottom:1px solid #ddd}}
.av{{width:46px;height:46px;border-radius:50%;background:var(--teak);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700}}
.top b{{display:block;font-size:18px}}.top span{{font-size:14px;color:#5a8}}
.chat{{flex:1;padding:16px 14px;display:flex;flex-direction:column;justify-content:flex-end;gap:8px;overflow:hidden}}
.m{{max-width:88%;padding:8px 11px;border-radius:14px;font-size:13.5px;line-height:1.34;white-space:pre-wrap;box-shadow:0 1px 1px #0001;animation:pop .25s}}
.bot{{background:#fff;align-self:flex-start;border-bottom-left-radius:4px}}.me{{background:#e2f7cb;align-self:flex-end;border-bottom-right-radius:4px}}
.btns{{align-self:flex-start;width:86%;display:flex;flex-direction:column;gap:5px;margin-top:-3px;animation:pop .25s}}.row{{display:flex;gap:5px}}
.b{{flex:1;background:#0003;color:#fff;text-align:center;padding:7px 5px;border-radius:9px;font-size:13px;font-weight:600;transition:.2s}}.b.hit{{background:var(--green);transform:scale(.97)}}
.sep{{align-self:center;background:#0004;color:#fff;font-size:13px;padding:4px 12px;border-radius:12px}}
@keyframes pop{{from{{opacity:0;transform:translateY(8px)}}}}
.side{{width:560px;margin-top:-70px}}.side .k{{color:var(--teak);font-weight:600;letter-spacing:.06em;text-transform:uppercase;font-size:18px}}
.side h2{{font-size:44px;margin:12px 0 26px;line-height:1.15}}.side li{{font-size:24px;margin:0 0 16px;color:#333}}
.note{{margin-top:34px;font-size:16px;color:var(--muted);border-left:4px solid var(--line);padding-left:12px}}</style>
<div class=phone><div class=scr><div class=top><div class=av>S</div><div><b>Shivalik Bot</b><span>@bdtgrp_bot</span></div></div><div class=chat id=chat></div></div></div>
<div class=side><div class=k>Telegram</div><h2>{side[0]}</h2><ul>{''.join(f'<li>{x}</li>' for x in side[1])}</ul>
<div class=note>Replay of the bot's real message formats and replies (tests on 6 Dec 2026), rebuilt for a clear recording.</div></div>
<script>const M={json.dumps(msgs, ensure_ascii=False)};
window.play=function(total){{const chat=document.getElementById('chat');let t=400;const step=(total-1200)/M.length;
M.forEach(m=>{{setTimeout(()=>{{
 if(m[0]==='tap'){{const bs=[...chat.querySelectorAll('.b')].filter(b=>b.textContent===m[1]);const b=bs[bs.length-1];if(b)b.classList.add('hit');return;}}
 if(m[0]==='sep'){{const d=document.createElement('div');d.className='sep';d.textContent=m[1];chat.appendChild(d);return;}}
 const d=document.createElement('div');d.className='m '+(m[0]==='me'?'me':'bot');d.textContent=m[1];chat.appendChild(d);
 if(m[2]&&m[2].btn){{const w=document.createElement('div');w.className='btns';m[2].btn.forEach(r=>{{const row=document.createElement('div');row.className='row';r.forEach(x=>{{const b=document.createElement('div');b.className='b';b.textContent=x;row.appendChild(b)}});w.appendChild(row)}});chat.appendChild(w);}}
 while(chat.scrollHeight>chat.clientHeight+2&&chat.children.length>1)chat.removeChild(chat.firstChild);
}},t);t+=step;}});}}</script>"""


OVERLAY = """(o)=>{const s=document.createElement('style');s.textContent=`
#vchip{position:fixed;top:14px;left:50%;transform:translateX(-50%);z-index:2147483647;background:#8a5a2b;color:#fff;font:600 19px 'Segoe UI',Arial;padding:9px 16px;border-radius:10px;box-shadow:0 4px 14px #0003}
#vsub{position:fixed;left:50%;bottom:34px;transform:translateX(-50%);z-index:2147483647;max-width:1500px;background:#1c1b19e6;color:#fff;font:500 21px/1.35 'Segoe UI',Arial;padding:10px 20px;border-radius:12px;text-align:center}`;
document.head.appendChild(s);const c=document.createElement('div');c.id='vchip';c.textContent=o.chip;document.body.appendChild(c);
const b=document.createElement('div');b.id='vsub';document.body.appendChild(b);
const parts=o.text.match(/[^.!?]+[.!?]+/g)||[o.text];const total=parts.join('').length;let t=0;
const off=o.off||0;parts.forEach((p,i)=>{const st=t*o.ms/total-off;t+=p.length;const en=t*o.ms/total-off;
if(en<=0)return;setTimeout(()=>{b.textContent=p.trim()},Math.max(0,st));});}"""

SCROLL = """(o)=>{const el=document.scrollingElement;const max=el.scrollHeight-innerHeight;if(max<=0)return;const t0=performance.now()+o.wait;
function f(n){const k=Math.min(1,Math.max(0,(n-t0)/o.ms));const e=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;el.scrollTop=max*e*o.frac;if(k<1)requestAnimationFrame(f)}requestAnimationFrame(f)}"""


async def wheel(pg, ms, wait=0, frac=0.85):
    """Smooth mouse-wheel scroll over ms milliseconds (ease in-out)."""
    await pg.mouse.move(760, 430)
    if wait: await pg.wait_for_timeout(wait)
    dist = await pg.evaluate("Math.max(document.scrollingElement.scrollHeight, document.body.scrollHeight) - innerHeight")
    dist = (dist if dist > 20 else 380) * frac  # ERPNext reports no document scroll height: small fixed scroll keeps key fields visible
    t0, done = time.time(), 0
    while True:
        k = min(1, (time.time() - t0) * 1000 / ms); e = 2 * k * k if k < .5 else 1 - (-2 * k + 2) ** 2 / 2
        step = dist * e - done
        if step >= 1: await pg.mouse.wheel(0, step); done += step
        if k >= 1: break
        await pg.wait_for_timeout(40)


async def capture(pg, ms, act=None):
    """Chrome screencast frames for ms milliseconds while act() runs. Returns [(jpeg bytes, t)]."""
    cdp = await pg.context.new_cdp_session(pg)
    frames = []

    def on_frame(p):
        frames.append((base64.b64decode(p["data"]), p["metadata"]["timestamp"]))
        asyncio.ensure_future(cdp.send("Page.screencastFrameAck", {"sessionId": p["sessionId"]}))
    cdp.on("Page.screencastFrame", on_frame)
    await cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "maxWidth": 1920, "maxHeight": 1080, "everyNthFrame": 1})
    t0 = time.time()
    if act:
        await act()
    rest = ms / 1000 - (time.time() - t0)
    if rest > 0:
        await asyncio.sleep(rest)
    await cdp.send("Page.stopScreencast")
    await asyncio.sleep(0.2)
    return frames, t0


def frames_to_mp4(frames, t0, dur, wav, out):
    d = OUT / (out.stem + "_frames"); d.mkdir(exist_ok=True)
    for f in d.glob("*.jpg"): f.unlink()
    lst = []
    frames = [f for f in frames if f[1] >= t0 - 0.5] or frames
    for i, (data, ts) in enumerate(frames):
        p = d / f"{i:05d}.jpg"; p.write_bytes(data)
        nxt = frames[i + 1][1] if i + 1 < len(frames) else t0 + dur
        lst.append(f"file '{p.as_posix()}'\nduration {max(0.001, nxt - max(ts, t0) if i == 0 else nxt - ts):.4f}")
    lst.append(f"file '{(d / f'{len(frames) - 1:05d}.jpg').as_posix()}'")
    (d / "list.txt").write_text("\n".join(lst), encoding="utf-8")
    subprocess.run([FF, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(d / "list.txt"), "-i", str(wav),
                    "-filter_complex", f"[0:v]scale=1920:1080:force_original_aspect_ratio=decrease:flags=lanczos,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=white,fps=30,format=yuv420p[v];[1:a]adelay=400|400,apad,aresample=48000[a]",
                    "-map", "[v]", "-map", "[a]", "-t", f"{dur:.2f}", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-ac", "2", str(out)], check=True)


async def scene(ctx, sc):
    sid, chip, text, kind, target = sc
    wav = tts(sid, text)
    dur = wav_len(wav) + 1.4
    ms = int(dur * 1000)
    pg = await ctx.new_page()
    ov = {"chip": chip, "text": text, "ms": ms - 600}

    async def goto(url, zoom=None):
        await pg.goto(url, wait_until="networkidle", timeout=180000)
        await pg.wait_for_timeout(1200)
        await pg.keyboard.press("Escape")
        if zoom:
            await pg.evaluate(f"document.body.style.zoom='{zoom}'")

    act = None
    if kind == "slide":
        f = OUT / f"{sid}.html"; f.write_text(slide_html(target), encoding="utf-8"); await goto(f.as_uri())
    elif kind == "image":
        f = OUT / f"{sid}.html"; f.write_text(image_html(f"{IMG}/{target}").replace("var(--d)", f"{dur}s"), encoding="utf-8"); await goto(f.as_uri())
    elif kind == "tg":
        f = OUT / f"{sid}.html"; f.write_text(tg_html(target), encoding="utf-8"); await goto(f.as_uri())
        act = lambda: pg.evaluate(f"window.play({ms - 900})")
    elif kind in ("erp", "page"):
        await goto((ERP if kind == "erp" else B) + target, None if kind == "erp" else "1.35")
        act = lambda: wheel(pg, ms - 3000, 1200, 0.85)
    elif kind == "erptab":
        await goto(ERP + target[0])
        async def act():
            await pg.wait_for_timeout(1800)
            await pg.locator(".form-tabs .nav-link", has_text=target[1]).first.click()
            await pg.wait_for_timeout(1500)
            await pg.mouse.move(700, 450); await pg.mouse.wheel(0, 260)  # bring the Time Logs table into view, then hold
    elif kind == "page2":  # page A then page B, recorded separately; split at the sentence nearest the middle
        a, b = target
        def url(x):
            if x.startswith("@"):  # image on a white page, not Chrome's dark image viewer
                f = OUT / f"{sid}_img.html"; f.write_text(image_html(f"{IMG}/{x[1:]}").replace("var(--d)", f"{dur}s"), encoding="utf-8"); return f.as_uri()
            return ERP + x if x.startswith("/app") else B + x
        zoom = lambda x: None if x.startswith(("/app", "@")) else "1.35"
        sents = re.findall(r"[^.!?]+[.!?]+", text) or [text]
        cum = [sum(len(x) for x in sents[:k + 1]) for k in range(len(sents))]
        cut = min(cum[:-1] or cum, key=lambda c: abs(c - len("".join(sents)) / 2))
        msA = int((ms - 600) * cut / len("".join(sents))) + 300
        await goto(url(a), zoom(a)); await pg.evaluate(OVERLAY, ov)
        fA, t0 = await capture(pg, msA, lambda: wheel(pg, msA - 1400, 500, 0.8))
        await goto(url(b), zoom(b)); await pg.evaluate(OVERLAY, {**ov, "off": msA})
        fB, t0B = await capture(pg, ms - msA, None if b.startswith("@") else (lambda: wheel(pg, ms - msA - 2200, 500, 0.85)))
        frames = fA + [(d, ts - t0B + t0 + msA / 1000) for d, ts in fB]
    if kind != "page2":
        await pg.evaluate(OVERLAY, ov)
        frames, t0 = await capture(pg, ms, act)
    out = OUT / f"{sid}.mp4"
    frames_to_mp4(frames, t0, dur, wav, out)
    await pg.close()
    print(f"{sid} {dur:5.1f}s  {len(frames)} frames  {chip}")


async def main(only):
    async with async_playwright() as p:
        br = await p.chromium.launch(channel="chrome")
        ctx = await br.new_context(viewport={"width": 1440, "height": 810}, device_scale_factor=4 / 3, color_scheme="light", locale="en-IN")
        r = await ctx.request.post(ERP + "/api/method/login", form={"usr": E["ERP_LOGIN_EMAIL"], "pwd": E["ERP_LOGIN_PASSWORD"]})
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
    final = ROOT / "reports" / "Shivalik_Demo_Video.mp4"
    subprocess.run([FF, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(OUT / "all.txt"), "-c", "copy", "-movflags", "+faststart", str(final)], check=True)
    total = sum(wav_len(OUT / f"{sc[0]}.wav") + 1.4 for sc in S)
    print(f"wrote {final} ({final.stat().st_size / 1e6:.1f} MB, {total / 60:.1f} min)")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:]))
