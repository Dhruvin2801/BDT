# Shivalik Woodcraft – digitizing a small manufacturer with a cloud ERP

**Course:** Building Digital Transformation (MBA BA, NMIMS), Topic 11: *Digitizing Local Manufacturing through Cloud ERP Integration*.
**What this is:** a working prototype for a hypothetical 14-person wooden home-décor workshop in Saharanpur, Uttar Pradesh. The company and all its data are synthetic (seed 20261119).

![Architecture](docs/images/diagrams/architecture.png)

## What we are building
Small makers lose money in predictable places: they promise dates from memory, find timber shortages at the cutting table, discover supplier delays on the due date, argue over piece counts, cannot prove where their timber came from, and wait 60+ days to be paid. Our research ranks **late payment** and **rising input costs** as the two biggest problems for small manufacturers worldwide (see [reports/](reports/)).

The prototype puts the workshop's orders, stock, production and money into **ERPNext** (cloud ERP). **n8n** automates the hand-offs between people. Everyone uses tools they already have: **Telegram** on their phone, simple web links, and a **Power Apps** phone app. Six design rules keep people in charge:

| Rule | Meaning |
|---|---|
| R1 | No delivery date is promised before the material and capacity check |
| R2 | Supplier dates are confirmed in writing; a late supplier triggers an alert with a backup |
| R3 | Every timber lot is traceable from receipt to dispatch (lot passport, EU EUDR pack) |
| R4 | Artisans report work; the supervisor approves before anything is posted |
| R5 | The system suggests; the owner decides (dates, suppliers, reminders) |
| R6 | Cheap consumables stay on a manual two-bin system, not in the ERP |

Power Apps builder: [docs/POWERAPPS_BUILD_GUIDE.md](docs/POWERAPPS_BUILD_GUIDE.md) · Lovable fallback: [docs/LOVABLE_PROMPT.md](docs/LOVABLE_PROMPT.md)

Full description, every feature and screenshots: **[docs/PROJECT_REPORT.md](docs/PROJECT_REPORT.md)**.

## Tools and why
| Tool | Role | Why this one |
|---|---|---|
| **ERPNext v16** (Frappe Cloud) | System of record: orders, stock, BOMs, job cards, invoices | Open source, priced per site not per user, full manufacturing module, India GST app |
| **n8n 2.42.7** (Render, free tier) | Automation: 22 workflows between people and ERPNext | Visual workflows plus code, self-hostable, no per-run fees |
| **Supabase Postgres** | n8n's own database | Free, persistent across Render restarts |
| **Telegram bot** @bdtgrp_bot | Phone interface for owner, supervisor, artisans | Free, no app to install, buttons work for low-literacy users, Hindi + English |
| **Power Apps + Power Automate** | Artisan and office phone app (Microsoft low-code layer) | Course requires the Power Platform; free Developer Plan |
| **Make.com** | Daily 09:00 trigger for the owner's digest | Shows a second integration platform; free tier is enough |
| **Python** | Data loading, tests, deploy and screenshot scripts | Repeatable setup and evidence |
| **draw.io** | Architecture and process diagrams | Free, editable source files in `docs/diagrams/` |

## Repository map
| Path | What it contains |
|---|---|
| `README.md` | This page |
| `docs/PROJECT_REPORT.md` | **Detailed project report**: problem, design, every feature, workflows, screenshots, tests, limits |
| `docs/TEAM_HANDOVER.md` | Links and logins (no passwords), who uses what |
| `docs/POWERAPPS_BUILD_GUIDE.md` | Step-by-step guide for the Power Apps builder (flows, formulas, every screen, tests) |
| `docs/LOVABLE_PROMPT.md` | Fallback: one-shot Lovable prompt for a web version of the same app |
| `docs/powerapps_mockup.html` | App design: every screen with build notes (open in a browser) |
| `docs/LCNC_SETUP.md` | Power Automate flows, Power Apps formulas, Make.com setup |
| `docs/PROCESS_MAPS.md` | AS-IS and TO-BE process maps (text) |
| `docs/TRACE_MATRIX.md` | Root cause → rule → feature → test → KPI |
| `docs/TEST_LOG.md` | Test results (23/23 end-to-end, 6/6 order intake) |
| `docs/diagrams/*.drawio` | Editable diagrams (open at app.diagrams.net) |
| `docs/images/` | Diagram PNGs, n8n workflow screenshots, live page screenshots |
| `reports/` | Research: problems of local manufacturers (India) and global round 2 |
| `research_notes/` | Source notes behind the research reports |
| `scripts/` | Python: `erp.py` (API helper), `load_masters.py`, `verify_masters.py`, `setup_custom.py`, `test_spine.py`, `reset_demo.py`, `demo_money.py`, screenshot and diagram scripts |
| `n8n/code/*.js` | Source of every n8n Code node |
| `n8n/workflows/*.json` | The 22 workflows, importable into n8n (no secrets) |
| `n8n/shivalik_all_flows_combined.json` | All workflows on one canvas (view only) |
| `n8n/build_workflows.py`, `deploy_render.py` | Build the JSON from code; deploy to Render |
| `analytics/` | KPI baseline, bottleneck and forecast analysis |
| `data/` | Case inventory Excel, last test run log |
| `docker-compose.yml` | Local n8n for development |
| `.env.example` | Names of the settings; real values are never committed |

## Run it yourself
1. Copy `.env.example` to `.env` and fill in your ERPNext site and keys.
2. `cd scripts && python load_masters.py && python setup_custom.py` loads the company, items, BOMs, stock and custom fields.
3. `python test_spine.py` runs the full demo order end to end (expects 23/23 PASS).
4. `python n8n/build_workflows.py && python n8n/deploy_render.py --telegram` deploys the workflows.

## Status (5 Dec 2026)
Live and tested: order intake (N1), supplier confirmation (N2), dashboards, lot passport, receivables, costing, Power Apps endpoints. Built, awaiting a full live run: artisan progress via Telegram (N3), dispatch notice (N4), EUDR pack. GST e-invoice is a placeholder (demo company has no GSTIN).
