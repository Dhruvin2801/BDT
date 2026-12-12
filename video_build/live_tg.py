"""Live Telegram Web recordings for the V3 video (replace the replay scenes V08 and V14).
Usage: python video_build/live_tg.py <chrome profile dir> [V08] [V14]
First run opens Telegram Web: scan the QR with the phone (Settings > Devices > Link Desktop Device).
Sends REAL messages to @bdtgrp_bot as the owner: /as artisan, /kaam, taps 25 on the first job, /as owner, approves it.
Idle gaps while the bot is thinking are shortened to keep the clip watchable.
"""
import asyncio, re, sys, time, requests
import make_video as M
import make_video_v3 as V
from playwright.async_api import async_playwright

PROFILE, ONLY = sys.argv[1], sys.argv[2:]
NARR = {
    "V08": ("Step 4 · Shop floor · live Telegram bot (R4)",
            "Step four, live on the real bot. ERPNext has turned the order into job cards. The artisan types kaam and sees only his own workstation's job, fifty trays to cut. He taps twenty-five, the total done so far. The supervisor gets Approve or Reject, approves, and the bot confirms it is posted in ERPNext. Nothing is posted before that."),
    "V14": ("Telegram · AI assistant (Gemini) · live",
            "Anyone can also just ask, in Hindi or English. Here the owner asks how much C01 owes. The Gemini assistant reads live ERPNext data and answers in seconds, showing only what that role allows. It can only read. People still decide."),
}


for k in NARR: NARR[k] = (NARR[k][0], V.PITCH.get(k, NARR[k][1]))


def squeeze(frames, max_gap=0.9):
    """Shorten idle stretches (no screen change) to max_gap seconds."""
    out, shift = [], 0.0
    for i, (d, ts) in enumerate(frames):
        if i:
            gap = ts - frames[i - 1][1]
            if gap > max_gap: shift += gap - max_gap
        out.append((d, ts - shift))
    return out


async def main():
    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(PROFILE, channel="chrome", headless=False, viewport={"width": 600, "height": 1000},
                                                         device_scale_factor=1.08, color_scheme="light", locale="en-IN")
        pg = ctx.pages[0] if ctx.pages else await ctx.new_page()
        requests.get(M.B + "/healthz", timeout=180)
        await pg.goto("https://web.telegram.org/a/#?tgaddr=tg%3A%2F%2Fresolve%3Fdomain%3Dbdtgrp_bot")
        print("Waiting for Telegram login (scan the QR on screen if shown)...", flush=True)
        await pg.wait_for_selector("#editable-message-text", timeout=600000)
        await pg.wait_for_timeout(4000)

        bubbles = lambda: pg.locator(".Message").count()

        async def wait(n, text=None, timeout=90):
            t0 = time.time()
            while time.time() - t0 < timeout:
                if await bubbles() > n and (not text or await pg.locator(f".Message:has-text('{text}')").count()):
                    break
                await pg.wait_for_timeout(700)
            await pg.wait_for_timeout(1500)

        async def send(t, text=None, timeout=90):
            n = await bubbles()
            box = pg.locator("#editable-message-text"); await box.click()
            await pg.keyboard.type(t, delay=70); await pg.wait_for_timeout(300); await pg.keyboard.press("Enter")
            await wait(n + 1, text, timeout)

        async def tap(label, text=None, timeout=60):
            n = await bubbles()
            import re as _re
            btn = pg.get_by_role("button", name=_re.compile(_re.escape(label))).last
            await btn.scroll_into_view_if_needed(); bb = await btn.bounding_box()
            await pg.mouse.move(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2, steps=8); await pg.wait_for_timeout(400)
            await pg.mouse.down(); await pg.wait_for_timeout(90); await pg.mouse.up()
            await wait(n, text, timeout)
            await pg.screenshot(path=str(V.OUT / f"dbg_{_re.sub(r'[^a-z0-9]', '', label.lower())[:10]}.png"))

        async def record(sid, actions):
            chip, narr = NARR[sid]
            wav = M.tts(sid, narr); need = M.wav_len(wav) + 1.4
            await pg.evaluate(V.OVERLAY, {"chip": chip, "text": narr, "ms": int(need * 1000) - 600})
            await pg.evaluate("document.getElementById('vsub')?.remove()")  # idle gaps are trimmed, so timed captions would drift
            frames, t0 = await M.capture(pg, 500, actions)
            frames = squeeze([f for f in frames if f[1] >= t0 - 0.5])
            vid = frames[-1][1] - t0 + 1.0
            dur = max(vid, need)
            M.frames_to_mp4(frames, t0, dur, wav, V.OUT / f"{sid}.mp4")
            await pg.evaluate("document.getElementById('vchip')?.remove();document.getElementById('vsub')?.remove()")
            print(f"{sid} video {vid:.1f}s narration {need:.1f}s -> {dur:.1f}s", flush=True)

        if not ONLY or "V08" in ONLY:
            async def shop():
                await send("/as artisan", "Demo mode"); await pg.wait_for_timeout(4000)  # let the bot save the role switch
                await send("/kaam", "Cut and shape")
                await tap("Cut and shape · TR-02", "IN TOTAL")
                await tap("^25$" if False else "25", "Sent to supervisor")
                await send("/as owner", "Demo mode"); await pg.wait_for_timeout(4000)
                await send("/pending", "Approve")
                await tap("Approve", "Posted")
                await pg.wait_for_timeout(2500)
            await record("V08", shop)
        if not ONLY or "V14" in ONLY:
            async def ai():
                await send("C01 kitna paisa dena hai? aur interest?", "₹", timeout=120)
                await pg.wait_for_timeout(5000)
            await record("V14", ai)
        await ctx.close()


if __name__ == "__main__":
    asyncio.run(main())
