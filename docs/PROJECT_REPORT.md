# Shivalik Woodcraft prototype – detailed project report

> Technical documentation of what was built, how it works and how it was tested (as of 5 Dec 2026).
> It is the evidence base for the group report. The graded report text must be written by the team (AI-usage cap 19%), so use this file as a source, not as copy.

## Contents
1. [The case](#1-the-case)
2. [The problem: what research says](#2-the-problem-what-research-says)
3. [Before and after](#3-before-and-after)
4. [Design rules R1–R6](#4-design-rules-r1r6)
5. [Architecture and tools](#5-architecture-and-tools)
6. [End-to-end flow](#6-end-to-end-flow)
7. [Features, one by one](#7-features-one-by-one)
8. [n8n workflows (all 22)](#8-n8n-workflows-all-22)
9. [ERPNext setup](#9-erpnext-setup)
10. [Telegram bot](#10-telegram-bot)
11. [Power Apps layer](#11-power-apps-layer)
12. [Make.com](#12-makecom)
13. [Web pages](#13-web-pages)
14. [Testing and evidence](#14-testing-and-evidence)
15. [Security and data handling](#15-security-and-data-handling)
16. [Cost](#16-cost)
17. [Known limits](#17-known-limits)
18. [What is left](#18-what-is-left)
19. [Screenshots still to add](#19-screenshots-still-to-add)

---

## 1. The case
| | |
|---|---|
| Company | Shivalik Woodcraft Works (hypothetical), Saharanpur, Uttar Pradesh – India's wood-carving cluster |
| People | 14: owner Raj Sharma, supervisor Ravi Kumar, 11 artisans, accountant Neha Jain |
| Products | 10 SKUs of wooden home décor (serving trays, key holders, hook rails, boxes, engraved nameplates) |
| Customers | Distributors and an exporter; one distributor (C01) is about 70% of revenue |
| Suppliers | S01–S06: timber traders, hardware, cartons, finishes |
| Data | Synthetic, generated with seed 20261119 (`data/BDT_Wooden_Decor_Inventory.xlsx`) |

**Demo order:** 50 TR-02 serving trays + 30 HK-01 hook rails. The material check finds shortages of 4 timber boards, 10 handles and 5 large cartons. For timber, supplier S01 quotes ₹4,750 (minimum order 5, late) and S02 quotes ₹4,400 (2 days); the owner picks S02.

## 2. The problem: what research says
Two research rounds are in `reports/`:
- *Local manufacturing digitization problems* – Indian MSME and Saharanpur-cluster evidence, problem taxonomy, lever mapping, what not to automate.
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

What the research says **not** to do at this size: RPA screen-scraping (APIs exist), computer-vision quality checks on carved pieces, ML demand forecasting before 2–3 seasons of clean data, blockchain traceability, autonomous AI agents acting on the ERP.

![Problems to features](images/diagrams/problem_map.png)

## 3. Before and after
![AS-IS vs TO-BE](images/diagrams/asis_tobe.png)

The text versions of these maps, including procure-to-produce, are in `docs/PROCESS_MAPS.md`. Editable source: `docs/diagrams/asis_tobe.drawio`.

## 4. Design rules R1–R6
| Rule | What it prevents | Where it is enforced |
|---|---|---|
| R1 No date before the material check | Promising dates that stock cannot meet | N1 keeps the order in draft; `/date` refuses dates earlier than the check allows |
| R2 Supplier dates confirmed + late alert with backup | Finding supplier delays on the due date | N2 signed form; late or short → owner gets Switch / Keep with the backup's price |
| R3 Timber lot trace | No proof of origin for buyers / EUDR | Batch = lot passport; N4 dispatch lists lots; EUDR pack per dispatch |
| R4 Artisans report, supervisor posts | Disputed or inflated piece counts | Telegram / Power Apps counts go to "Awaiting review"; time logs are posted only on Approve |
| R5 Owner decides | Software making commercial decisions | Dates, supplier switch, payment reminders all need an owner tap |
| R6 Manual two-bin | Tracking ₹2 screws in an ERP | Consumables deliberately left out of the system |

## 5. Architecture and tools
![Architecture](images/diagrams/architecture.png)

- **ERPNext v16** on Frappe Cloud (`bdt-grp-project.m.frappe.cloud`) with India Compliance installed: the single source of truth.
- **n8n 2.42.7** on Render's free tier (`shivalik-n8n.onrender.com`). Pinned to 2.42.7 with a 380 MB Node heap because newer versions ran out of memory on 512 MB. A keep-awake workflow pings it every 10 minutes.
- **Supabase Postgres** (schema `shivalik`) stores n8n's workflows and run history, so they survive Render restarts.
- **Telegram** bot @bdtgrp_bot: one webhook with a secret token; people are identified by their Telegram user ID stored on their Employee record, never by a typed name.
- **Power Apps / Power Automate**: phone app for artisans and office (three HTTP endpoints).
- **Make.com**: scenario 8977153 calls the owner digest at 09:00 IST.
- **Only n8n talks to ERPNext.** API keys live in n8n environment variables, never in workflow files or this repo.

## 6. End-to-end flow
![Order flow](images/diagrams/order_flow.png)

1. Distributor posts an order → draft Sales Order, no date (N1).
2. n8n explodes the BOMs, checks stock and workstation load, and suggests the earliest safe date (R1).
3. Owner gets a Telegram message with Confirm / Change (R5). The distributor's status link shows the date only after confirmation.
4. Shortages become Purchase Orders; each supplier gets a signed phone link to confirm a date (N2, R2).
5. If late or short, the owner sees backup options and taps Switch (a draft PO for the backup is created) or Keep.
6. Timber arrives with a moisture check (Quality Inspection) and becomes a batch with a lot passport (R3).
7. Work orders create job cards per operation. Artisans report cumulative counts; the supervisor approves (R4).
8. Dispatch: delivery note → notice to the distributor with timber lots → EUDR pack for export buyers.
9. Invoice → day-15 and day-45 reminders proposed to the owner, with MSMED interest, then payment.
10. Every morning at 09:00 the owner gets a digest; the dashboard is live all day.

## 7. Features, one by one
| ID | Feature | Problem it solves | Status |
|---|---|---|---|
| N1 | Order intake API: validation, duplicate / conflict handling, draft order, material + capacity check, suggested date, owner confirm on Telegram, distributor status link | Dates promised from memory (#6) | Live, 6/6 tests |
| N2 | Supplier confirmation: signed no-login phone form every new PO, late/short alert with backup supplier, Switch creates draft PO | Supplier delays found too late | Live, tested once (PUR-ORD-17 → 18) |
| N3 | Artisan progress on Telegram (Hindi + English buttons, cumulative counts, photo proof, `/problem`), supervisor Approve / Reject posts job-card time logs | Invisible WIP, count disputes | Built; full live run pending |
| N4 | Dispatch notice for the distributor with timber lots and invoice | Buyer asks what was sent and from which timber | Built; needs a delivery note to run |
| N5 | Owner morning digest at 09:00 via Make.com | Owner is the bottleneck (#3) | Live, tested |
| DASH | Owner dashboard: orders on track / at risk / late, shop floor per operation, bottleneck workstation, supplier reliability, money to collect, who uses the system | Owner has no single view | Live |
| R3 | Timber lot passport page (QR scan) + printable QR labels | Origin unknown (#5) | Live |
| P1a | Receivables: daily check, owner approves day-15 / day-45 reminder, buyer statement page with MSMED s.16 interest and 43B(h) note, `/dues` | Late payment (#1) | Live; reminder Telegram run pending |
| P1b | Cost alert (purchase rate > 10% over costing basis) + profit-per-order page (BOM estimate vs actual), `/cost` | Margin leakage (#2) | Live |
| P2a | EUDR due-diligence pack per dispatch: species, country, plot GPS, harvest period, transit pass, moisture at 3 points; CSV + GeoJSON + print | EU traceability (#5) | Built; needs a delivery note |
| P2b | Adoption watch: anyone with work waiting and no update for 48 h → champion + owner; usage table on dashboard, `/usage` | Systems fade after go-live (#8) | Live |
| HOLD | `/hold`, `/resume`, `/cancelorder` with reason, supervisor told | Buyer changes plans | Built, untested |
| PA1–3 | Power Apps endpoints: my jobs, submit progress, office view | Course needs Power Platform | Endpoints live and tested; app being built |
| DEMO | `/as owner | supervisor | artisan`: one phone can play every role in the presentation | Live demo with one phone | Live; switch off for real use |

## 8. n8n workflows (all 22)
All 22 on one canvas (`n8n/shivalik_all_flows_combined.json`), shown in four parts:

![All flows, part 1](images/n8n/hub_part1.png)
![All flows, part 2](images/n8n/hub_part2.png)
![All flows, part 3](images/n8n/hub_part3.png)
![All flows, part 4](images/n8n/hub_part4.png)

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
| PA1 Mobile jobs | POST `/webhook/mobile-jobs` | ![](images/n8n/shivPA1mobileJobs.png) |
| PA2 Mobile progress | POST `/webhook/mobile-progress` | ![](images/n8n/shivPA2mobileProgress.png) |
| PA3 Mobile office | POST `/webhook/mobile-office` | ![](images/n8n/shivPA3mobileOffice.png) |
| Keep awake | every 10 min | ![](images/n8n/shivKeepAwake.png) |

**Why the canvases look short:** most logic sits in Code nodes (JavaScript in `n8n/code/`). One Code node calling the ERPNext REST API replaces 10–20 visual nodes, keeps the 512 MB server stable, and lets the same helpers (`common.js`, `money_common.js`) be shared and version-controlled. The trade-off is that the canvas shows less detail, so this report and the code comments carry it.

How a workflow is built and deployed: `n8n/code/*.js` → `python n8n/build_workflows.py` writes the JSON (no secrets) → `python n8n/deploy_render.py` updates the live server through the n8n API and activates each workflow.

## 9. ERPNext setup
Loaded by `scripts/load_masters.py` (idempotent) and checked by `scripts/verify_masters.py` against the Excel:
- Company Shivalik Woodcraft Works (abbreviation S), warehouses Raw Material / WIP / Finished Goods / Rejected.
- 10 finished items, raw materials (timber WD-01..03, plywood PL-01, hardware, cartons, finish), buying and selling prices.
- BOMs with operations (cut and shape, sand, assemble, stain and finish, dry–cure as waiting time, inspect, pack) on workstations.
- Opening stock with timber batches; 14 employees.
- Custom fields (`scripts/setup_custom.py`):
  - Sales Order: promise status, suggested date, check summary, owner note, distributor ref, hold reason
  - Purchase Order: supplier confirmation status, confirmed date, need date, reason for supplier choice
  - Batch (lot passport): species, origin, transit pass, VRIKSH ref, harvest period, seasoning source, plot latitude / longitude, country, moisture at receipt / after seasoning / before dispatch
  - Employee: Telegram user ID, bot role, workstation, system champion
  - Job Card: reported quantity, reported by, supervisor review, problem
  - Sales Invoice: reminder stage, reminder log
- Quality Inspection templates: timber moisture 8–12% at receipt (required for timber items), finished goods check.

## 10. Telegram bot
| Role | Commands |
|---|---|
| Owner | `/dashboard`, `/orders`, `/date <order> <date>`, `/link`, `/labels`, `/pending`, `/dues`, `/cost`, `/eudr`, `/usage`, `/hold`, `/resume`, `/cancelorder`, `/menu` |
| Supervisor | `/pending` (approve / reject), `/jobs` (shop-floor overview), `/dashboard`, `/labels` |
| Artisan | `/jobs` or `/kaam` (my jobs, tap a count), photo after a report, `/problem <job> <text>` |
| Accountant | `/dues` |
| Anyone | `/start` shows your Telegram ID so the supervisor can register you |

## 11. Power Apps layer
- Design: `docs/powerapps_mockup.html` (8 screens with build notes). Builder guide: `docs/POWERAPPS_BUILD_GUIDE.md`.
- Flows: PA1 get jobs, PA2 submit progress, PA3 office view – each is Power Automate → HTTP → n8n → ERPNext.
- Licence: free Power Apps Developer Plan (Premium HTTP connector allowed for development).

![App design](images/app_mockup.png)

## 12. Make.com
Scenario 8977153 "Shivalik N5 – Owner morning digest (09:00)": schedule → HTTP GET `/webhook/n5-digest?send=1` with the API key → owner receives the digest on Telegram. It uses about 30 of the free plan's 1,000 operations a month.

## 13. Web pages
All pages are served by n8n and opened through signed links (HMAC), so no login is needed but links cannot be guessed.

| Page | Screenshot |
|---|---|
| Owner dashboard | ![](images/pages/dashboard.png) |
| Profit per order | ![](images/pages/profit_per_order.png) |
| Buyer statement (MSMED interest) | ![](images/pages/buyer_statement.png) |
| Timber lot passport | ![](images/pages/lot_passport.png) |
| QR labels for timber lots | ![](images/pages/lot_qr_labels.png) |
| Supplier confirmation form | ![](images/pages/supplier_form.png) |

## 14. Testing and evidence
| Test | Result | Evidence |
|---|---|---|
| ERPNext masters vs Excel | 6/6 pass | `scripts/verify_masters.py` |
| Full demo order end to end from a clean reset (9 steps) | 23/23 pass | `data/last_spine_run.txt` |
| N1 intake: wrong key, bad data, valid, repeat, changed repeat, status | 6/6 as designed | `docs/TEST_LOG.md` |
| Owner confirmed a real order on Telegram | Pass | SAL-ORD-2026-00004 |
| N2 late supplier → switch | Pass | PUR-ORD-2026-00017 → 00018 |
| N5 digest via Make.com | Pass | Make run history, 4 Dec |
| Dashboard, costing, statement pages on the live server | Pass | screenshots above |
| PA1 and PA3 endpoints | Pass | 5 Dec run: 1 job for Mohan Lal; office view with ₹10,040 dues |

## 15. Security and data handling
- No secrets in the repository or its history (checked before making it public). `.env` is git-ignored; `.env.example` lists names only.
- Every inbound endpoint is protected: API key header (N1, PA1–3, N5), secret token (Telegram), HMAC-signed links (supplier form, all web pages).
- Identity comes from Telegram user ID / Microsoft email mapped to an Employee, never from a typed name.
- Machine outputs never auto-post money or stock: reports wait for the supervisor, reminders for the owner, supplier switches create drafts.
- All people and companies are fictional.

## 16. Cost
| Item | Demo | Small real deployment (estimate) |
|---|---|---|
| ERPNext on Frappe Cloud | Trial | Per-site plan; not per user |
| n8n | Render free + Supabase free | Small paid instance for reliability |
| Telegram, Make.com (this volume) | Free | Free |
| Power Apps | Developer Plan (free, non-production) | Premium licence per user |

## 17. Known limits
- ERPNext forces a delivery date on draft orders, so intake stores a hidden placeholder (+60 days) until the owner confirms.
- The demo company is GST-unregistered: no GST on invoices; e-invoice / e-way bill not shown.
- Render free tier sleeps without traffic and can restart under memory pressure; first request may take about a minute.
- Workstation hour rates are not set, so labour shows ₹0 in profit per order.
- Timber origin and plot coordinates are synthetic.
- Cancelled demo documents stay as an audit trail after a reset.

## 18. What is left
1. Live run of N3 (artisan → supervisor approval) and N4 / EUDR (needs a delivery note).
2. Power Apps app build by the team, with screenshots.
3. Rehearsal: reset the demo, run the script, record a backup video; set `DEMO_ROLE_SWITCH=off`.

## 19. Screenshots still to add
ERPNext and Make.com do not allow automated logins, so these need a manual screenshot (save with exactly these names and they appear in this report):

| File | What to capture |
|---|---|
| `images/erpnext/sales_order.png` | SAL-ORD-2026-00004 with the Promise status / suggested date fields |
| `images/erpnext/purchase_order.png` | PUR-ORD-2026-00018 with Supplier confirmation fields |
| `images/erpnext/batch_passport.png` | Batch WD01-S02-261204 lot passport section |
| `images/erpnext/job_card.png` | PO-JOB00010 with Telegram progress section and time logs |
| `images/erpnext/bom.png` | BOM for TR-02 showing operations |
| `images/erpnext/employee.png` | HR-EMP-00005 with Telegram ID, role, workstation |
| `images/erpnext/sales_invoice.png` | SINV-26-00004 with reminder stage |
| `images/make/scenario.png` | Make.com scenario 8977153 canvas and run history |
| `images/telegram/*.png` | Phone screenshots: owner confirm, supplier alert, artisan report, approval, reminder |

Placeholders:

![ERPNext Sales Order](images/erpnext/sales_order.png)
![ERPNext Purchase Order](images/erpnext/purchase_order.png)
![ERPNext lot passport](images/erpnext/batch_passport.png)
![ERPNext Job Card](images/erpnext/job_card.png)
![Make.com scenario](images/make/scenario.png)
