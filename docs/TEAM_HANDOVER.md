# Shivalik Woodcraft prototype – team handover

## Logins (passwords are shared privately, not in this file)
| System | Link | Login |
|---|---|---|
| ERPNext (cloud ERP) | https://bdt-grp-project.m.frappe.cloud | ask Disha for a user account (ERPNext → User → New) |
| n8n (automations) | https://shivalik-n8n.onrender.com | owner@shivalik-demo.in / password from Disha |
| Telegram bot | @bdtgrp_bot | press Start; Disha links your Telegram ID to an Employee |
| Make.com | scenario 8977153 "N5 owner digest 09:00" | Disha's account |
| Code | https://github.com/Dhruvin2801/BDT | GitHub invite from Dhruvin |
| Research (round 1) | https://claude.ai/artifact/HRMDcpuy5V3sosgcs6YFsA | – |
| Research (round 2, global) | `reports/Global small manufacturer pains.md` in the repo | – |

n8n is on Render's free plan, so the first page load can take about 1 minute.

## n8n workflows – 25 live (files in `n8n/workflows/`; one-canvas view in `n8n/shivalik_all_flows_combined.json`)
| Workflow | Trigger | What it does | Rule |
|---|---|---|---|
| N1 Order Intake | POST /webhook/n1-order | Distributor order → draft Sales Order → material + capacity check → suggested date → owner confirms on Telegram | R1, R5 |
| N1 Order Status | GET /webhook/n1-status | Distributor sees the order status and the confirmed date | R1 |
| N2 Supplier Links | every 5 min | Signed confirmation link per new Purchase Order | R2 |
| N2 Supplier Page / Submit | /webhook/n2-supplier | Supplier confirms the date on a phone form; late or short → owner alert with backup supplier (Switch/Keep) | R2, R5 |
| Telegram Router | /webhook/tg | Role menus; artisan reports progress (Hindi/English); supervisor approves; /problem; /dashboard; /labels | R4 |
| N4 Dispatch Links / Page | every 5 min, /webhook/n4-dispatch | Dispatch notice with timber batch numbers and the invoice | R3 |
| N5 Owner Digest | /webhook/n5-digest (Make.com, 09:00 daily) | Owner's morning summary on Telegram | R5 |
| Owner Dashboard | /webhook/owner-dash | Live orders, shop floor, suppliers, money | R5 |
| Lot Passport / Lot Labels | /webhook/lot, /webhook/lot-qr | Timber lot record + printable QR labels | R3 |
| PA1 Mobile Jobs / PA2 Mobile Progress | /webhook/mobile-jobs, /webhook/mobile-progress | API for the Power Apps screens (header x-api-key) | R4 |
| P1a Receivables | daily | Invoices at day 15 / 45 → owner approves reminder on Telegram → statement link to forward | R5 |
| P1a Buyer statement | /webhook/statement | Outstanding invoices + MSMED s.16 interest + 43B(h) note | – |
| P1b Cost alert | hourly | Purchase price >10% above costing basis → owner alert with extra cost | R5 |
| P1b Profit per order | /webhook/job-cost | BOM estimate vs actual (material + approved labour), margin, variance flag | – |
| P2a EUDR pack | /webhook/eudr | Per dispatch: lots → species, country, plot GPS, harvest, legality; CSV + GeoJSON + print | R3 |
| P2b Adoption watch | daily | Anyone idle 48 h with work waiting → champion (Ravi Kumar) + owner | – |
| P3a Cash forecast | /webhook/cash-forecast | 13 weeks of money in/out, low point, week cash runs out, late-customer stress test | R5 |
| P3b Piece-rate wages | /webhook/wages | Approved counts × standard minutes × ₹35/h per artisan; CSV for payroll | R4 |
| P3c Scorecard | /webhook/scorecard | Before / target / now for 11 KPIs, measured live | – |
| PA3 Mobile office | /webhook/mobile-office | Orders, dues, approvals for the Power Apps office screen | R5 |
| Keep Awake | every 10 min | Stops Render from sleeping | – |

## ERPNext contents
- Company: Shivalik Woodcraft Works (abbr S), 14 employees HR-EMP-00001..14.
- Items, BOMs with operations, suppliers S01–S06, customers, opening stock, batch-tracked timber.
- Custom fields: promise status on Sales Order, confirmation status on Purchase Order, lot passport on Batch, Telegram ID and role on Employee, reported qty and review status on Job Card.

## For the Power Apps team
- **Start here:** `docs/POWERAPPS_BUILD_GUIDE.md` + clickable mockup https://claude.ai/artifact/HWHdTrN6U9H4H1y1ske2R1 (or open `docs/powerapps_mockup.html`).
- New endpoint PA3 `/webhook/mobile-office` for the office screen (orders, dues, approvals).
- Setup steps: `docs/LCNC_SETUP.md`.
- Use the PA1/PA2 endpoints above (key from Disha). Employee login is by company email or employee ID.
- Suggested screens: artisan "my jobs + report qty"; office "order status: confirmed / on hold / cancelled" (priority P3 in the round 2 report).

## New on 6 Dec
- **AI assistant:** on @bdtgrp_bot just type a question ("which orders are late?", "C01 kitna dena hai?") or send a voice note. Uses Google Gemini; free plan has a per-minute limit, so wait a minute if it says the limit is used up.
- **ERPNext screenshots** (full screen): `docs/images/erpnext/` – already placed in the Word report.
- **Demo video** (~4 min, narrated): `reports/Shivalik_Demo_Video.mp4`. The Telegram parts are replays of the bot's real messages; you can replace them with a phone screen recording. The narration is AI-generated – re-record it in your own voice if the AI cap needs it.

## For the report team
- **Start with `docs/PROJECT_REPORT.md`** (everything, with screenshots) and `docs/COST_BENEFIT.md` (the cost-benefit section the guidelines require; the Excel is `data/cost_benefit.xlsx`).
- Implementation roadmap table: PROJECT_REPORT section 16. KPIs / expected outcomes: section 15.
- AI declaration input: `docs/AI_USAGE_LOG.md`.
- Evidence: `docs/TEST_LOG.md`, `data/last_spine_run.txt` (23/23 end-to-end pass).
- Problem research: both research reports above (the round 2 report has the ranked pain list and the gap analysis).
- Rules R1–R6 and flows N1–N5 are in the roadmap docx.
- The report prose must be written by the team (AI cap 19%).

## Owner bot commands added (P1–P3)
/dues · /cost [order] · /eudr [dispatch] · /usage · /cash · /wages · /score · /hold, /resume, /cancelorder <order> <reason>

## Built from the round 2 gap analysis (5 Dec)
1. ✅ Receivables ageing + reminders (day 15 / day 45, MSMED interest), owner approves.
2. ✅ Job costing per order: estimated vs actual, purchase-price alert above 10%.
3. ✅ EUDR export pack from the lot passport (PDF + CSV + GeoJSON).
4. ✅ Usage tracking: alert the champion if no updates for 48 hours.
5. ✅ 13-week cash forecast with stress test (P3a).
6. ✅ Piece-rate wage sheet from approved counts (P3b).
7. ✅ Before/after scorecard (P3c).
8. ✅ Cost-benefit model: `docs/COST_BENEFIT.md` + `data/cost_benefit.xlsx` (base payback ~4 months, NPV ₹11.1 lakh).

Demo data for these: `python scripts/demo_money.py` (two older invoices, lot origin + plot GPS, champion).
Still placeholder: GST e-invoice / e-way bill (India Compliance app, needs GSTIN).

## How teammates log into ERPNext
Welcome emails from the site often do not arrive: Frappe Cloud sends from frappe.cloud without our own mail account, so Gmail may reject them (DMARC) or put them in Spam. So the admin sets passwords directly:
1. Admin (Disha): ERPNext → search **User** → open the teammate's email.
2. **Roles & permissions** tab → tick the roles they need (for the demo: Sales User, Purchase User, Stock User, Manufacturing User, Accounts User; avoid System Manager unless needed) → Save.
3. **Settings** tab → **Change Password** → type a temporary password in **Set New Password** → Save.
4. Send the email + temporary password in a private chat.
5. Teammate opens https://bdt-grp-project.m.frappe.cloud/login, signs in, then top-right avatar → **My Settings** → Change Password.
If they prefer email: check Spam/Promotions for "Welcome to …", or click **Forgot Password?** on the login page (may also land in Spam).
