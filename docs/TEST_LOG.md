# Test log

| Date | Test | Result | Evidence |
|---|---|---|---|
| 2026-12-04 | `scripts/verify_masters.py`: ERPNext masters vs Excel (counts, opening stock, timber batch, demo shortages from ERPNext BOMs) | 6/6 PASS | console output; shortages WD-01 4, HW-01 10, PK-02 5 |
| 2026-12-04 | `scripts/reset_demo.py` then `scripts/test_spine.py`: demo order end to end from a clean reset | 23/23 PASS | `data/last_spine_run.txt` |

## What the spine proves
- **R1** order stays draft with a provisional placeholder date until the material check runs; shortages equal the case table.
- **R5** owner confirms the suggested date (12 Dec 2026 on a 4 Dec run) and the supplier; the reason is stored on the PO.
- **R2** RFQ to S01 and S02; S01 Rs 4,750 (MOQ 5) arrives late, S02 Rs 4,400 meets the need date; each PO records the supplier-confirmed date.
- **R3** S02 timber gets its own batch with a lot passport (species, origin, transit-pass note, moisture 10.5% via Quality Inspection); delivered trays trace to both lots (6 boards from the pre-system S01 lot with unknown origin, 4 from the S02 lot).
- **R4** 14 job cards (drying as waiting time) completed with a note that artisans report and the supervisor posts; 1 tray rejected at QC and moved to the Rejected warehouse.
- Partial dispatch: 49 trays + 30 key holders delivered, 1 tray left open; invoice raised the same day; payment received.

## Known limits found while testing
- ERPNext requires a delivery date even on a draft Sales Order, so intake uses a provisional placeholder (+60 days) that is never sent to the customer.
- Cancelled demo documents that link to each other cannot be deleted, so reset leaves them cancelled (audit trail). Stock returns exactly to the opening snapshot.
- Company is GST Unregistered, so invoices carry no GST.
- Postings use the run date; job-card times are logged sequentially from 09:00.
| 2026-12-04 | N1 order intake via public webhook (ngrok): wrong key, bad SKU + negative qty, valid order, exact repeat, same ref with changed items, status lookup | 6/6 as designed | 401; 400 with details, nothing created; 202 draft SAL-ORD-2026-00004 "Date suggested"; 200 duplicate with original ref; 409 conflict + comment on the order; status shows no date until owner confirms |
| 2026-12-05 | Live pages on Render: owner dashboard, profit per order, buyer statement, lot passport, QR labels, supplier form | 6/6 HTTP 200, correct figures | `docs/images/pages/` |
| 2026-12-05 | PA1 `mobile-jobs` (HR-EMP-00005) and PA3 `mobile-office` (HR-EMP-00001) | 2/2 | 1 open job for Mohan Lal; office view with SAL-ORD-2026-00004 and ₹10,040 dues |
| 2026-12-05 | CORS preflight from a browser origin (Lovable fallback) | Pass | 204 with allow-origin, x-api-key allowed |
| 2026-12-05 | P3a cash forecast, P3a stress test (C01 +30 days), P3b wages, P3c scorecard, N5 digest with cash line | 5/5 | cash runs out week 8 on booked business; wages ₹394 for Mohan Lal; scorecard: 8 of 9 measurable KPIs on target (invoice-after-dispatch waits for a dispatch) |
| 2026-12-05 | Profit per order after workstation rates (₹35–55/h) | Pass | est ₹25,002 (materials + planned labour) vs actual ₹23,655 so far, within ±10% |
| 2026-12-05 | Cost-benefit workbook formulas vs Python model | Match | NPV −1.70 / 11.06 / 23.51 ₹ lakh in both |

## 6 Dec: AI assistant (N6)
Local harness ran the real router code against live ERPNext + Gemini (Telegram calls printed, not sent):
| Who | Question | Tools the AI chose | Answer (checked against ERPNext) |
|---|---|---|---|
| Owner | Which orders are late and what is stuck on the shop floor? | get_open_orders, get_shop_floor | No late order; SO-4 due 12 Dec; both work orders at Stain & Finish ✔ |
| Owner | C01 kitna paisa dena hai? aur interest? | get_receivables | ₹10,040 (₹6,800 + ₹3,240), MSMED interest ₹9, in Hinglish ✔ |
| Owner | What if C01 pays 30 days late, when does cash run out? | get_cash_forecast | Week 7 (−₹7,885), low −₹1,71,870 in week 12 ✔ |
| Supervisor (/as) | Mohan Lal ki is hafte ki kamai? | get_wages | ₹787.50 for 50 approved pieces ✔ |
| Artisan (/as) | aaj 50 tray ka assembly pura ho gaya | get_my_jobs | Correctly said no open assembly job (PO-JOB00010 already 50/50 approved) ✔ |
Findings: the free Gemini key hits a per-minute limit after a few questions (429) → bot now tries gemini-3.6-flash → 3.5-flash → 3.7-flash; 3.7/3.8 take 30–40 s per step, so they are back-ups only. Answers were in Hinglish for an English question after a Hinglish one → prompt now says "language of the LATEST message" (fix not yet re-tested with a mixed-language chat). Live check: question sent to the Render webhook returned 200. Voice notes not yet tested live — send one on Telegram.

## 7 Dec: live checks through Telegram Web
- Artisan → supervisor flow on the live bot (real screenshots `docs/images/telegram/tg_06…09`): Mohan Lal (demo artisan, temporarily moved to Finishing) reported 25/50 on PO-JOB00011 → supervisor approved → ERPNext time log 25 posted against HR-EMP-00005 ✔. Workstation restored to Assembly.
- **AI assistant FAILS on the live server**: Google returns `400 User location is not supported for the API use` for requests from the Render server (Singapore region; its shared outbound address is apparently geolocated to an unsupported location). The same code works from India (laptop). Fix options: a small relay in a supported region (e.g. Vercel, US), or a paid Gemini key / other AI provider. **Fixed 7 Dec 11:32:** relay `https://shivalik-ai-relay.vercel.app/api/gemini` (Vercel project shivalik-ai-relay, US region, stores no keys; env GEMINI_RELAY_URL on Render). Live answer: no late orders; C01 owes ₹10,040 (SINV-26-00003 ₹6,800 + SINV-26-00004 ₹3,240) ✔.

## Data fixes on 5 Dec
- Workstation hour rates were ₹0 (ERPNext v16 sums operating components): set Labour + Power and tools per workstation (`setup_custom.py workstation_rates`).
- PUR-ORD-2026-00017 (S01, late) closed after the switch to S02 (PUR-ORD-2026-00018), with a comment; it no longer counts as cash out.
- PO-JOB00010 time log linked to Mohan Lal (HR-EMP-00005) so piece-rate pay is attributed; new approvals record the artisan automatically.
