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

## n8n workflows (files in `n8n/workflows/`; one-canvas view in `n8n/shivalik_all_flows_combined.json`)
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
| Keep Awake | every 10 min | Stops Render from sleeping | – |

## ERPNext contents
- Company: Shivalik Woodcraft Works (abbr S), 14 employees HR-EMP-00001..14.
- Items, BOMs with operations, suppliers S01–S06, customers, opening stock, batch-tracked timber.
- Custom fields: promise status on Sales Order, confirmation status on Purchase Order, lot passport on Batch, Telegram ID and role on Employee, reported qty and review status on Job Card.

## For the Power Apps team
- Setup steps: `docs/LCNC_SETUP.md`.
- Use the PA1/PA2 endpoints above (key from Disha). Employee login is by company email or employee ID.
- Suggested screens: artisan "my jobs + report qty"; office "order status: confirmed / on hold / cancelled" (priority P3 in the round 2 report).

## For the report team
- Evidence: `docs/TEST_LOG.md`, `data/last_spine_run.txt` (23/23 end-to-end pass).
- Problem research: both research reports above (the round 2 report has the ranked pain list and the gap analysis).
- Rules R1–R6 and flows N1–N5 are in the roadmap docx.
- The report prose must be written by the team (AI cap 19%).

## Next build items (from the round 2 gap analysis)
1. Receivables ageing + reminders (day 15 / day 45, MSMED interest), owner approves.
2. Job costing per order: estimated vs actual, purchase-price alert above 10%.
3. EUDR export pack from the lot passport (PDF + CSV + GeoJSON).
4. Usage tracking: alert the champion if no updates for 48 hours.
