# Class demo runbook – Shivalik Woodcraft (10–15 min)

Passwords, the API key and the signed page links are in `CREDENTIALS_PRIVATE.md` on Disha's laptop (not on GitHub).

## Links
| What | Link |
|---|---|
| ERPNext | https://bdt-grp-project.m.frappe.cloud/app (login: Disha's account) |
| n8n (workflows) | https://shivalik-n8n.onrender.com (login owner@shivalik-demo.in) |
| n8n health check | https://shivalik-n8n.onrender.com/healthz |
| Telegram bot | https://t.me/bdtgrp_bot |
| Make.com digest | https://www.make.com → Scenarios → "Shivalik N5 – Owner morning digest (09:00)" |
| AI relay (Vercel, Dhruvin's account) | https://shivalik-ai-relay.vercel.app/api/gemini (do not delete) |
| Demo app | https://shivalik-demo-app.vercel.app (API key once) · local copy `docs/demo_app/index.html` |
| Dashboard, cash, wages, statement, scorecard, profit, labels, passport | signed links in `CREDENTIALS_PRIVATE.md`, or send `/dashboard`, `/cash`, `/wages`, `/score`, `/dues`, `/cost`, `/labels` to the bot |
| Backup videos | `reports/Shivalik_Demo_Video.mp4` (3:50) · `reports/Shivalik_Full_Walkthrough.mp4` (10:54) |

## Using any laptop (no scripts, nothing installed)
- **Demo app online:** https://shivalik-demo-app.vercel.app (first time: type the API key from `CREDENTIALS_PRIVATE.md`). Includes **Distributor C01 → Send order** (replaces `demo_order.py`).
- **Reset & prepare online:** https://github.com/Dhruvin2801/BDT/actions → "Prepare class demo" → **Run workflow** (5–10 min on GitHub's servers; laptop can be off). One-time setup by Dhruvin: add repo secrets ERP_URL, ERP_API_KEY, ERP_API_SECRET (values in `CREDENTIALS_PRIVATE.md`).
- Everything else is already online: ERPNext, n8n, Telegram, Make, AI relay. Dispatch finale: show walkthrough video chapter 5 (the script needs a laptop with the repo).
- Bring `CREDENTIALS_PRIVATE.md` privately (e.g. WhatsApp to yourself), never to GitHub.

## Day before (15 min)
1. `cd C:\Users\Disha Dungrani\shivalik-erp` → `python scripts/demo_prep.py` (reset, dues, order in production with open job cards, Mohan Lal on Cutting). Wait for `READY`.
2. Open https://shivalik-n8n.onrender.com/healthz – must say ok (wakes the free server).
3. On the phone send `/menu` to @bdtgrp_bot – owner menu must appear. Ask one AI question ("which orders are late?").
4. Keep `DEMO_ROLE_SWITCH=on` if one phone plays all roles (needed for `/as`). Switch off only if every role has its own registered phone.
5. Test the demo app once (Amit Singh → My jobs shows Cutting jobs).

## 30 min before class
- Laptop on the projector, phone mirrored (scrcpy / AirPlay / Telegram Desktop logged in).
- Tabs open in this order: (1) slides, (2) n8n workflow list, (3) ERPNext Sales Order list, (4) Purchase Order list, (5) Job Card list, (6) dashboard link, (7) demo app, (8) Telegram.
- Open /healthz again; send `/menu` once.
- Backup video ready in case the internet fails.

## Live sequence (≈12 min)
| # | Min | Say / show | Do |
|---|---|---|---|
| 1 | 1 | Problem and six rules (slides) | – |
| 2 | 1 | Architecture: ERPNext record, n8n glue, Telegram + app for people | Slide |
| 3 | 2 | **Order arrives (R1, R5)** | Demo app → **Distributor C01** → Send order (or terminal `python scripts/demo_order.py`) → reply shows shortages + suggested date. Phone gets "🧾 New order…" → tap **Confirm**. Show the new Sales Order in ERPNext (promise status, material check). Show n8n tab: "N1 Distributor order intake" workflow |
| 4 | 1.5 | **Suppliers (R2)** | Phone `/link` → tap a PO → open the supplier link → set a date **after** the need date → Confirm. Phone gets "🚨 … LATE" with backup → tap **Switch to S02**. Show the new draft PO in ERPNext |
| 5 | 1 | **Timber passport (R3)** | `/labels` → open a QR passport; ERPNext Batch WD01-S02-261204 |
| 6 | 2 | **Shop floor (R4)** | `/as artisan` → `/kaam` → tap the Cutting job → tap a count → "Sent to supervisor". `/as supervisor` → tap **Approve** → "Posted". Show Job Card time log in ERPNext. Then the **demo app**: Amit Singh → My jobs → report a count → office view (Raj Sharma) → Approvals |
| 7 | 1.5 | **Owner view** | `/as owner` → `/dashboard` (open link), `/cash`, `/dues` → statement, `/cost`. Type an AI question: "C01 kitna paisa dena hai?" |
| 8 | 1 | **Dispatch (optional live finale)** | Terminal: `python scripts/test_spine.py step7 step8 step9` (~2 min, completes production, delivery note, invoice, payment). Within 5 min the phone gets the dispatch notice → open it → EUDR pack. Or show this part from the walkthrough video (chapter 5) |
| 9 | 1 | Results: scorecard (`/score`), cost-benefit (NPV ₹11 lakh, payback 4.3 months) | Slide |

## If something fails
| Problem | Fix |
|---|---|
| Bot silent | Open /healthz, wait 1 min (server waking), resend |
| "AI limit used up" | Wait 1 minute; free plan has a per-minute limit |
| AI "location not supported" | Check the Vercel relay project still exists |
| `/kaam` shows no jobs | Mohan Lal's workstation must match a ready job (demo_prep sets Cutting) |
| Internet down | Play the walkthrough video |

## After the course
Rotate the n8n password and API key; delete the Vercel relay if not needed; end the "Chrome" session in Telegram → Settings → Devices.
