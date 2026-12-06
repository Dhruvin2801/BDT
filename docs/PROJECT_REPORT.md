# Shivalik Woodcraft prototype – detailed project report

> Word version of the full group report: `reports/Shivalik_BDT_Report.docx` (with full-screen workflow screenshots and the complete cost-benefit calculations).
> Technical documentation of what was built, how it works, what it is worth and how it was tested (as of 5 Dec 2026).
> It is the evidence base for the group report. The graded report text must be written by the team (AI-usage cap 19%), so use this file as a source, not as copy. What AI did is logged in `docs/AI_USAGE_LOG.md`.

## Contents
1. [The case](#1-the-case)
2. [The problem: what research says](#2-the-problem-what-research-says)
3. [Before and after](#3-before-and-after)
4. [Design rules R1–R6](#4-design-rules-r1r6)
5. [Architecture and tools](#5-architecture-and-tools)
6. [End-to-end flow](#6-end-to-end-flow)
7. [Features, one by one](#7-features-one-by-one)
8. [n8n workflows (all 25)](#8-n8n-workflows-all-25)
9. [ERPNext setup](#9-erpnext-setup)
10. [Telegram bot](#10-telegram-bot)
11. [Power Apps layer](#11-power-apps-layer)
12. [Make.com](#12-makecom)
13. [Web pages](#13-web-pages)
14. [Business case: cost-benefit](#14-business-case-cost-benefit)
15. [Measuring success: before/after scorecard](#15-measuring-success-beforeafter-scorecard)
16. [Implementation roadmap for a real workshop](#16-implementation-roadmap-for-a-real-workshop)
17. [Testing and evidence](#17-testing-and-evidence)
18. [Security and data handling](#18-security-and-data-handling)
19. [Known limits](#19-known-limits)
20. [What is left](#20-what-is-left)
21. [Screenshots still to add](#21-screenshots-still-to-add)

---

## 1. The case
| | |
|---|---|
| Company | Shivalik Woodcraft Works (hypothetical), Saharanpur, Uttar Pradesh – India's wood-carving cluster |
| Size | About ₹1.8 crore turnover (micro enterprise), 14 people: owner Raj Sharma, supervisor Ravi Kumar, 11 artisans, accountant Neha Jain |
| Products | 10 SKUs of wooden home décor (serving trays, key holders, hook rails, boxes, engraved nameplates) |
| Customers | Distributors and an exporter; distributor C01 is about 70% of revenue |
| Suppliers | S01–S06: timber traders, hardware, cartons, finishes |
| Data | Synthetic, seed 20261119 (`data/BDT_Wooden_Decor_Inventory.xlsx`); 220 historical orders for baselines |

**Demo order:** 50 TR-02 serving trays + 30 HK-01 hook rails. The material check finds shortages of 4 timber boards, 10 handles and 5 large cartons. For timber, supplier S01 quotes ₹4,750 (minimum 5, late) and S02 ₹4,400 (2 days); the owner picks S02.

## 2. The problem: what research says
Two research rounds are in `reports/`:
- *Local manufacturing digitization problems* – Indian MSME and Saharanpur evidence, problem taxonomy, lever mapping, what not to automate.
- *Global small manufacturer pains* – cross-country, cross-industry ranking and gap analysis.

Ranked pains for small make-to-order manufacturers (global round):
1. Late payment and a long cash cycle (Indian micro firms: about 127-day cash cycle)
2. Input-cost inflation eating margins (stale quotes)
3. Labour shortage and owner time
4. Trade and export shocks
5. Buyers demanding traceability (EU EUDR for wood)
6. Late delivery from overloaded schedules
7. Paperwork
8. People stop using new systems (World Bank RCT: 80% → 35% use in 18 months without a champion)

What research says **not** to do at this size: RPA screen-scraping (APIs exist), computer-vision checks on carved pieces, ML forecasting before 2–3 seasons of clean data, blockchain traceability, autonomous AI agents acting on the ERP.

![Problems to features](images/diagrams/problem_map.png)

## 3. Before and after
![AS-IS vs TO-BE](images/diagrams/asis_tobe.png)

Text versions, including procure-to-produce, are in `docs/PROCESS_MAPS.md`. Editable source: `docs/diagrams/asis_tobe.drawio`.

## 4. Design rules R1–R6
| Rule | What it prevents | Where it is enforced |
|---|---|---|
| R1 No date before the material check | Promising dates that stock cannot meet | N1 keeps the order in draft; `/date` refuses dates earlier than the check allows |
| R2 Supplier dates confirmed + late alert with backup | Finding supplier delays on the due date | N2 signed form; late or short → owner gets Switch / Keep with the backup's price |
| R3 Timber lot trace | No proof of origin for buyers / EUDR | Batch = lot passport; N4 dispatch lists lots; EUDR pack per dispatch |
| R4 Artisans report, supervisor posts | Disputed or inflated piece counts | Counts wait in "Awaiting review"; time logs (with the artisan's name) post only on Approve; wages paid only on approved counts |
| R5 Owner decides | Software making commercial decisions | Dates, supplier switch, payment reminders, holds all need an owner tap |
| R6 Manual two-bin | Tracking ₹2 screws in an ERP | Consumables deliberately left out |

## 5. Architecture and tools
![Architecture](images/diagrams/architecture.png)

| Tool | Role | Why this one |
|---|---|---|
| ERPNext v16 on Frappe Cloud + India Compliance | Single source of truth: orders, stock, BOMs, job cards, invoices | Open source, priced per site not per user, full manufacturing module, GST app |
| n8n 2.42.7 on Render (free) | 25 workflows between people and ERPNext | Visual + code, self-hostable, no per-run fee. Pinned to 2.42.7 with a 380 MB heap: newer versions ran out of memory on 512 MB |
| Supabase Postgres (schema `shivalik`) | n8n's own data | Survives Render restarts |
| Telegram bot @bdtgrp_bot | Phone interface for every role | Free, no install, buttons for low-literacy users, Hindi + English |
| Power Apps + Power Automate | Artisan and office phone app | Course requires the Power Platform; free Developer Plan |
| Make.com | 09:00 trigger for the owner digest | Second integration platform; free tier is enough |
| Python | Loading, tests, deploy, cost model, screenshots | Repeatable setup and evidence |
| draw.io | Diagrams | Free, editable sources in `docs/diagrams/` |

Only n8n talks to ERPNext. API keys live in n8n environment variables, never in workflow files or this repo. A keep-awake workflow pings the server every 10 minutes.

## 6. End-to-end flow
![Order flow](images/diagrams/order_flow.png)

1. Distributor posts an order → draft Sales Order, no date (N1).
2. n8n explodes the BOMs, checks stock and workstation load, and suggests the earliest safe date (R1).
3. Owner gets Confirm / Change on Telegram (R5). The distributor's status link shows the date only after confirmation.
4. Shortages become Purchase Orders; each supplier gets a signed phone link to confirm a date (N2, R2).
5. Late or short → owner sees backup options and taps Switch (draft PO for the backup) or Keep.
6. Timber arrives with a moisture check (Quality Inspection) and becomes a batch with a lot passport (R3).
7. Work orders create job cards per operation. Artisans report cumulative counts; the supervisor approves (R4); the artisan earns piece-rate pay on approved counts.
8. Dispatch: delivery note → notice to the distributor with timber lots → EUDR pack for export buyers.
9. Invoice → day-15 and day-45 reminders proposed to the owner, with MSMED interest → payment.
10. Every morning at 09:00 the owner gets a digest (orders, suppliers, approvals, money to collect, cash low point); the dashboard, cash forecast and scorecard are live all day.

## 7. Features, one by one
| ID | Feature | Problem it solves | Status |
|---|---|---|---|
| N1 | Order intake API: validation, duplicate/conflict handling, draft order, material + capacity check, suggested date, owner confirm on Telegram, distributor status link | Dates from memory (#6) | Live, 6/6 tests |
| N2 | Supplier confirmation: signed no-login phone form per PO, late/short alert with backup, Switch creates draft PO | Supplier delays found too late | Live, tested (PO-17 → PO-18) |
| N3 | Artisan progress on Telegram (Hindi + English buttons, cumulative counts, photo proof, `/problem`); supervisor Approve/Reject posts job-card time logs with the artisan's name | Invisible WIP, count disputes | Live; full rehearsal pending |
| N4 | Dispatch notice for the distributor with timber lots and invoice | What was sent, from which timber | Built; needs a delivery note |
| N5 | Owner digest at 09:00 via Make.com, incl. cash low point | Owner bottleneck (#3) | Live |
| DASH | Owner dashboard: orders, shop floor, bottleneck, supplier reliability, money to collect, cash low point, who uses the system | No single view | Live |
| R3 | Timber lot passport page (QR scan) + printable QR labels | Origin unknown (#5) | Live |
| P1a | Receivables: daily check, owner approves day-15/45 reminder, buyer statement with MSMED s.16 interest and 43B(h) note, `/dues` | Late payment (#1) | Live |
| P1b | Cost alert (purchase rate >10% over costing basis) + profit per order (BOM materials + planned labour vs actual), `/cost` | Margin leakage (#2) | Live |
| P2a | EUDR pack per dispatch: species, country, plot GPS, harvest period, transit pass, moisture at 3 points; CSV + GeoJSON + print | EU traceability (#5) | Built; needs a delivery note |
| P2b | Adoption watch: idle 48 h with work waiting → champion + owner; usage table, `/usage` | Systems fade (#8) | Live |
| **P3a** | **13-week cash forecast**: invoices (overdue ones 14 days after reminder) and confirmed orders (delivery + 45 days) in; supplier bills, open POs (+15 days), weekly wages and overhead out; week-by-week closing cash, low point, week cash runs out; stress test "biggest customer pays 30 days late"; `/cash` | Cash runs out unseen (#1) | Live |
| **P3b** | **Piece-rate wage sheet**: approved quantities × standard minutes per piece (BOM) × ₹35/hour; per artisan, per job, CSV for payroll; `/wages` | Count disputes, artisan retention (W2/W3) | Live |
| **P3c** | **Before/after scorecard**: case-brief baseline vs target vs value measured live from ERPNext for 11 KPIs; `/score` | Proving the change works | Live |
| HOLD | `/hold`, `/resume`, `/cancelorder` with reason; supervisor told | Buyer changes plans | Built |
| PA1–3 | Power Apps endpoints: my jobs, submit progress, office view | Power Platform layer | Endpoints live and tested; app being built |
| DEMO | `/as owner | supervisor | artisan`: one phone plays every role | Live demo | Live; switch off for real use |

### How the three newest features calculate
**P3a cash forecast.** Opening cash = ERPNext cash ledger, or the assumed `CASH_OPENING` (₹2.5 lakh) when no ledger exists. Wages per week = 6 days × (11 artisans × ₹270 + supervisor ₹600 + accountant ₹500) = ₹24,420, from the craft-wage study in the case brief. Overhead ₹45,000/month. Every assumption is an n8n setting, shown on the page. It counts only business booked in ERPNext; with the demo's single order it shows cash running out in week 8, which is the point of the tool: how many weeks booked work covers fixed costs.

**P3b piece rates.** Rate per piece = standard minutes for that operation on that product (from the BOM) × ₹35/hour ÷ 60. Example: TR-02 assembly 27 min → ₹15.75 a piece. A standard-pace artisan therefore earns the brief's ₹35/hour; faster artisans earn more. Only supervisor-approved quantities count (R4), and each line traces to a job card and an approval comment.

**P3c scorecard.** "Before" values come from the case brief and the 220-order synthetic history (`analytics/out/kpi_baseline.csv`); "now" values are read live (e.g. time from order to owner confirmation from ERPNext version history; report-to-approval time from job-card comments).

## 8. n8n workflows (all 25)
All 25 on one canvas (`n8n/shivalik_all_flows_combined.json`), in five parts:

![All flows, part 1](images/n8n/hub_part1.png)
![All flows, part 2](images/n8n/hub_part2.png)
![All flows, part 3](images/n8n/hub_part3.png)
![All flows, part 4](images/n8n/hub_part4.png)
![All flows, part 5](images/n8n/hub_part5.png)

Each workflow on its own:

| Workflow | Trigger | Screenshot |
|---|---|---|
| N1 Distributor order intake | POST `/webhook/n1-order` | ![](images/n8n/shivN1orderIntake.png) |
| N1 Order status | GET `/webhook/n1-status` | ![](images/n8n/shivN1orderStatus.png) |
| Telegram router | POST `/webhook/tg` | ![](images/n8n/shivTelegramRouter.png) |
| N2 Supplier links | every 5 min | ![](images/n8n/shivN2supplierLinks.png) |
| N2 Supplier page | GET `/webhook/n2-supplier` | ![](images/n8n/shivN2supplierPage.png) |
| N2 Supplier submit | POST `/webhook/n2-supplier` | ![](images/n8n/shivN2supplierSubmit.png) |
| N4 Dispatch links | every 5 min | ![](images/n8n/shivN4dispatchLinks.png) |
| N4 Dispatch page | GET `/webhook/n4-dispatch` | ![](images/n8n/shivN4dispatchPage.png) |
| N5 Owner digest | GET `/webhook/n5-digest` (Make.com) | ![](images/n8n/shivN5ownerDigest.png) |
| Owner dashboard | GET `/webhook/owner-dash` | ![](images/n8n/shivOwnerDashboard.png) |
| Lot passport | GET `/webhook/lot` | ![](images/n8n/shivLotPassport.png) |
| Lot QR labels | GET `/webhook/lot-qr` | ![](images/n8n/shivLotLabels.png) |
| P1a Receivables | hourly, runs once a day | ![](images/n8n/shivP1receivables.png) |
| P1a Buyer statement | GET `/webhook/statement` | ![](images/n8n/shivP1statement.png) |
| P1b Cost alert | hourly | ![](images/n8n/shivP1priceAlert.png) |
| P1b Profit per order | GET `/webhook/job-cost` | ![](images/n8n/shivP1costing.png) |
| P2a EUDR pack | GET `/webhook/eudr` | ![](images/n8n/shivP2eudr.png) |
| P2b Adoption watch | hourly, runs once a day | ![](images/n8n/shivP2usage.png) |
| P3a Cash forecast | GET `/webhook/cash-forecast` | ![](images/n8n/shivP3cash.png) |
| P3b Piece-rate wages | GET `/webhook/wages` | ![](images/n8n/shivP3wages.png) |
| P3c Scorecard | GET `/webhook/scorecard` | ![](images/n8n/shivP3scorecard.png) |
| PA1 Mobile jobs | POST `/webhook/mobile-jobs` | ![](images/n8n/shivPA1mobileJobs.png) |
| PA2 Mobile progress | POST `/webhook/mobile-progress` | ![](images/n8n/shivPA2mobileProgress.png) |
| PA3 Mobile office | POST `/webhook/mobile-office` | ![](images/n8n/shivPA3mobileOffice.png) |
| Keep awake | every 10 min | ![](images/n8n/shivKeepAwake.png) |

**Why the canvases look short:** most logic sits in Code nodes (`n8n/code/`). One Code node calling the ERPNext REST API replaces 10–20 visual nodes, keeps the 512 MB server stable, and lets shared helpers (`common.js`, `money_common.js`) be version-controlled. The trade-off is less detail on the canvas, so this report and the code comments carry it.

Build and deploy: `n8n/code/*.js` → `python n8n/build_workflows.py` (JSON, no secrets) → `python n8n/deploy_render.py` (updates and activates through the n8n API).

## 9. ERPNext setup
Loaded by `scripts/load_masters.py` (idempotent), checked by `scripts/verify_masters.py`:
- Company Shivalik Woodcraft Works (abbreviation S); warehouses Raw Material / WIP / Finished Goods / Rejected.
- 10 finished items, raw materials (timber WD-01..03, plywood PL-01, hardware, cartons, finish), buying and selling prices.
- BOMs with operations (cut and shape, sand, assemble, stain and finish, dry–cure as waiting time, inspect, pack) on workstations.
- **Workstation hourly costs** (`setup_custom.py workstation_rates`): labour ₹35/h (brief: ~₹270/day) + power and tools ₹5–20/h → Cutting ₹55, Sanding ₹45, Assembly ₹40, Finishing ₹45, Carving ₹50, QC ₹40, Packing ₹35, Drying ₹0.
- Opening stock with timber batches; 14 employees.
- Custom fields (`scripts/setup_custom.py`):
  - Sales Order: promise status, suggested date, check summary, owner note, distributor ref, hold reason
  - Purchase Order: supplier confirmation status, confirmed date, need date, reason for supplier choice
  - Batch (lot passport): species, origin, transit pass, VRIKSH ref, harvest period, seasoning source, plot latitude/longitude, country, moisture at receipt / after seasoning / before dispatch
  - Employee: Telegram user ID, bot role, workstation, system champion
  - Job Card: reported quantity, reported by, supervisor review, problem (time logs carry the artisan)
  - Sales Invoice: reminder stage, reminder log
- Quality Inspection templates: timber moisture 8–12% at receipt (required for timber), finished goods check.

## 10. Telegram bot
| Role | Commands |
|---|---|
| Owner | `/dashboard`, `/orders`, `/date <order> <date>`, `/link`, `/labels`, `/pending`, `/dues`, `/cost`, `/eudr`, `/usage`, `/cash`, `/wages`, `/score`, `/hold`, `/resume`, `/cancelorder`, `/menu` |
| Supervisor | `/pending` (approve/reject), `/jobs` (shop-floor overview), `/wages`, `/dashboard`, `/labels` |
| Artisan | `/jobs` or `/kaam`, photo after a report, `/problem <job> <text>` |
| Accountant | `/dues`, `/cash`, `/wages` |
| Anyone | `/start` shows your Telegram ID for registration |
| Anyone registered | **AI assistant (N6):** type any question, `/ask <question>`, or send a voice note (Hindi / Hinglish / English) |

### AI assistant (N6, added 6 Dec)
Google Gemini (`gemini-3.6-flash`; back-ups `gemini-3.5-flash`, `gemini-3.7-flash` when the free per-minute limit is hit) runs an agent loop of up to 6 steps: it chooses read-only tools, n8n runs them against ERPNext, and Gemini answers in the language of the person's latest message. Tools by role: owner – orders, shop floor, stock, purchase orders, receivables, cash forecast (with "customer pays N days late"), profit per order, wages, scorecard; supervisor – orders, shop floor, stock, purchase orders, wages; accountant – orders, purchase orders, receivables, cash, wages; artisan – own jobs only, plus `propose_progress_report`, which shows a button that sends the count to the supervisor (R4 unchanged). Code: `n8n/code/tg_handler_z_ai.js`. Test results: `TEST_LOG.md` (6 Dec).

## 11. Power Apps layer
- Design: `docs/powerapps_mockup.html` (8 screens). Builder guide: `docs/POWERAPPS_BUILD_GUIDE.md` (flows action by action, formulas per screen, tests, troubleshooting). Fallback: `docs/LOVABLE_PROMPT.md`.
- Flows: PA1 get jobs, PA2 submit progress, PA3 office view – Power Automate → HTTP → n8n → ERPNext. Identity comes from the signed-in Microsoft account, not typed.
- Licence: free Developer Plan for the demo; in real use Premium (≈₹1,870/user/month) – see the cost model.

![App design](images/app_mockup.png)

## 12. Make.com
Scenario 8977153 "Shivalik N5 – Owner morning digest (09:00)": schedule → HTTP GET `/webhook/n5-digest?send=1` with the API key → owner receives the digest on Telegram. About 30 of the free plan's 1,000 operations a month.

## 13. Web pages
All pages are served by n8n through signed (HMAC) links: no login, but links cannot be guessed.

| Page | Screenshot |
|---|---|
| Owner dashboard | ![](images/pages/dashboard.png) |
| 13-week cash forecast | ![](images/pages/cash_forecast.png) |
| Piece-rate wages | ![](images/pages/wages.png) |
| Before/after scorecard | ![](images/pages/scorecard.png) |
| Profit per order | ![](images/pages/profit_per_order.png) |
| Buyer statement (MSMED interest) | ![](images/pages/buyer_statement.png) |
| Timber lot passport | ![](images/pages/lot_passport.png) |
| QR labels for timber lots | ![](images/pages/lot_qr_labels.png) |
| Supplier confirmation form | ![](images/pages/supplier_form.png) |

## 14. Business case: cost-benefit
Full model: **`docs/COST_BENEFIT.md`** and the editable workbook **`data/cost_benefit.xlsx`** (yellow inputs, live formulas, three scenarios, sensitivity). Generated by `scripts/cost_benefit.py`; workbook formulas were checked against the Python model (same NPVs).

**Method.** Start from the case brief's numbers (₹1.8 crore turnover, 70% distributor, 16% margin, 60 debtor days) and measured values (OTIF 57.7% on 220 orders; materials 49.6% of order value). One formula per benefit, each tied to a feature and a KPI. The largest uncertain benefit (keeping the distributor's volume) is risk-weighted by a probability. Benefits ramp up (year 1 = 40/60/80%) because adoption takes time. Released working capital is shown as cash, not profit.

| ₹ lakh | Conservative | Base | Optimistic |
|---|---|---|---|
| Annual benefit at full run-rate | 4.14 | 7.29 | 11.42 |
| One-time cost | 2.11 | 1.28 | 0.74 |
| Running cost per year | 2.39 | 0.83 | 0.47 |
| 3-year NPV at 12% | −1.70 | **11.06** | 23.51 |
| Payback | > 36 months | **4.3 months** | 1.0 month |
| Cash released from receivables (one-time) | 3.95 | 7.40 | 9.86 |

Largest benefit lines (base): owner time ₹1.50 lakh, distributor volume kept (risk-weighted 25%) ₹1.51 lakh, fewer late-delivery deductions ₹1.03 lakh, less timber wastage ₹0.95 lakh, re-quoting after cost rises ₹0.90 lakh, faster collection ₹0.89 lakh.

**What it says.** The base case pays back in about 4 months. The conservative case does **not** pay back in 3 years, because slow adoption, a ₹1 lakh/year support contract, top-tier hosting and three Power Apps licences eat the benefit: running cost and adoption, not the software, decide the outcome. The sensitivity table ranks "probability the system keeps the distributor", year-1 adoption and timber wastage as the inputs that matter most. Not counted: EU market access (EUDR), lender readiness (clean invoices for cash-flow lending / TReDS), MSMED interest actually charged, artisan retention.

## 15. Measuring success: before/after scorecard
Live page `/webhook/scorecard` (owner: `/score`).

| KPI | Before | Target | Now (5 Dec, demo) |
|---|---|---|---|
| Time to confirm a delivery date | 1–2 days | same day | 1 min (1 order) ✓ |
| Orders promised only after a material check | 0%; 31% of orders delayed by shortages | 100% | 100% ✓ |
| Supplier dates confirmed in writing | 0% | 100% | 100% (5/5) ✓ |
| Supplier delays known before the due date | found on due date (S01 late 37%) | alert at confirmation | 3 flagged early ✓ |
| Artisan report → supervisor approval | end of day, verbal | under 4 h | 17 min avg ✓ |
| Timber lots traceable | 0% | 100% | 100% (5/5) ✓ |
| Invoice raised after dispatch | 3–5 days | same day | waits for a dispatch |
| Invoices tracked with reminders | none; ~60 debtor days | all; 45 days | 2 tracked, 1 over 45 days ✓ |
| Registered people active in 7 days | n/a | ≥ 80% | 100% (1/1 registered) ✓ |
| Owner hours on calls and paperwork | 12 h/week | 4 h | measure by diary after go-live |
| Stock accuracy | ~70% | 95% | measure by cycle count |

Demo values are from one order, so they prove the measurement works, not the impact. In a real rollout the same page tracks the KPIs month by month.

## 16. Implementation roadmap for a real workshop
| Phase | Weeks | What | Exit test |
|---|---|---|---|
| 0 Rules first | 1–2 | R1–R6 agreed; two-bin for consumables; name the champion (supervisor) | Owner and supervisor sign off the rules |
| 1 Records | 3–6 | ERPNext items, BOMs with yields (2-week yield study), suppliers, opening stock, lot passports, workstation rates | Stock count matches ERPNext ≥ 90% |
| 2 Orders and buying | 7–9 | N1 order intake, N2 supplier confirmations, owner on Telegram | All new orders dated only after the check |
| 3 Shop floor | 10–13 | N3 Telegram progress + supervisor approval; piece-rate sheet; dashboard | 80% of artisans report daily for 2 weeks |
| 4 Money | 14–16 | Invoices from delivery notes, reminders, cash forecast, cost alerts, profit per order | Debtor days trending to 45 |
| 5 Export readiness | 17–20 | EUDR pack, dispatch notices, GST e-invoice when registered | Exporter accepts the pack |
| 6 Sustain | ongoing | Monthly scorecard review; adoption watch; refresh prices and yields each season | Scorecard targets held for 3 months |

## 17. Testing and evidence
| Test | Result | Evidence |
|---|---|---|
| ERPNext masters vs Excel | 6/6 | `scripts/verify_masters.py` |
| Full demo order end to end from a clean reset (9 steps) | 23/23 | `data/last_spine_run.txt` |
| N1 intake: wrong key, bad data, valid, repeat, changed repeat, status | 6/6 | `docs/TEST_LOG.md` |
| Owner confirmed a real order on Telegram | Pass | SAL-ORD-2026-00004 |
| N2 late supplier → switch | Pass | PUR-ORD-17 → 18 (17 closed) |
| N5 digest via Make.com (with cash line) | Pass | Make run history; digest JSON |
| Live pages (dashboard, costing, statement, passport, labels, supplier form, cash, wages, scorecard) | 9/9 | screenshots in section 13 |
| PA1 / PA3 endpoints; browser CORS | Pass | `docs/TEST_LOG.md` |
| Cost-benefit workbook vs Python | Match | NPV −1.70 / 11.06 / 23.51 |

## 18. Security and data handling
- No secrets in the repository or its history (checked before making it public). `.env` is git-ignored; `.env.example` lists names only.
- Every inbound endpoint is protected: API key header (N1, PA1–3, N5), secret token (Telegram), HMAC-signed links (supplier form, all web pages).
- Identity from Telegram user ID / Microsoft sign-in mapped to an Employee, never a typed name.
- Machine outputs never auto-post money or stock: reports wait for the supervisor, reminders for the owner, supplier switches create drafts.
- AI assistant (N6) is read-only and role-filtered; it can only propose an artisan count, which the supervisor must still approve. Questions and voice notes go to Google Gemini: on the free plan Google may use them to improve its products, which conflicts with the DPDP Act 2023 for employee data – production needs a paid key and written notice to employees.
- All people and companies are fictional.

## 19. Known limits
- ERPNext forces a delivery date on draft orders, so intake stores a hidden placeholder (+60 days) until the owner confirms.
- Demo company is GST-unregistered: no GST on invoices; e-invoice / e-way bill not shown.
- Render free tier sleeps and can restart under memory pressure; first request may take about a minute. Opening the n8n editor on the live server can trigger a restart, so screenshots were taken from a local copy.
- Cash forecast counts only booked business and uses an assumed opening balance until bank/cash entries are recorded.
- Piece rates use BOM standard minutes; they must be agreed with artisans before real use. Approvals before 5 Dec are not linked to an artisan.
- Timber origin and plot coordinates are synthetic.
- Cancelled demo documents stay as an audit trail after a reset.

## 20. What is left
1. Live rehearsal of N3 (artisan → supervisor approval) and N4 / EUDR (needs a delivery note).
2. Power Apps app build by the team, with screenshots.
3. Group report (team), PPT, AI-usage and plagiarism reports, demo video.
4. 14–15 Dec: reset the demo, rehearse, record a backup video; set `DEMO_ROLE_SWITCH=off`.

## 21. Screenshots
ERPNext screenshots are now taken automatically after login by `scripts/shots_erpnext.py` (1440 × 900 at 2×) into `images/erpnext/` and are already in the Word report (sales order, BOM, batch passport, job card time logs, purchase order, workstation costs, employee, sales invoice, Stock Projected Qty, lists).

Still manual (need the team's own logins or phones): Make.com scenario + history, Power Automate PA1/PA2, Power Apps on a phone, Telegram phone screenshots, and the demo video link/QR in the report.
