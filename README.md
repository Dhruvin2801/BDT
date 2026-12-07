# Shivalik Woodcraft – digitizing a small manufacturer with a cloud ERP

**Course:** Building Digital Transformation (MBA BA, NMIMS), Topic 11: *Digitizing Local Manufacturing through Cloud ERP Integration*.
**What this is:** a working prototype for a hypothetical 14-person wooden home-décor workshop in Saharanpur, Uttar Pradesh (about ₹1.8 crore turnover). The company and all its data are synthetic (seed 20261119).

![Architecture](docs/images/diagrams/architecture.png)

## Final deliverables

| File | What it is |
|---|---|
| [Shivalik_BDT_Final_Report.pdf](Shivalik_BDT_Final_Report.pdf) | Final group report (submission version) |
| [Shivalik_BDT_Presentation.pptx](Shivalik_BDT_Presentation.pptx) | Class presentation: 13 main slides + linked annex, with speaker notes |
| [Shivalik_BDT_Presentation.pdf](Shivalik_BDT_Presentation.pdf) | The same presentation as a PDF |


## Repository map (start here)

```text
BDT/
├── README.md                  ← this page: what we built, links, tools, how to run
├── Shivalik_BDT_Final_Report.pdf      ← final report
├── Shivalik_BDT_Presentation.pptx/.pdf ← class presentation
├── reports/                   ← finished outputs to read
│   ├── Shivalik_BDT_Report.docx          group report in Word (59 pp, screenshots, cost-benefit)
│   ├── Local manufacturing digitization problems.md   research round 1 (India / Saharanpur)
│   └── Global small manufacturer pains.md             research round 2 (global, gap analysis)
├── docs/                      ← documentation for the team
│   ├── PROJECT_REPORT.md      everything about the prototype, with screenshots
│   ├── COST_BENEFIT.md        cost-benefit: inputs, formulas, scenarios, NPV, sensitivity
│   ├── TEAM_HANDOVER.md       links, who uses what, what each workflow does
│   ├── POWERAPPS_BUILD_GUIDE.md   step-by-step Power Apps + Power Automate build
│   ├── LOVABLE_PROMPT.md      fallback web app prompt
│   ├── powerapps_mockup.html  app design (open in a browser)
│   ├── LCNC_SETUP.md          low-code setup (Power Automate, Make.com)
│   ├── PROCESS_MAPS.md        AS-IS / TO-BE processes
│   ├── TRACE_MATRIX.md        problem → rule → feature → test → KPI
│   ├── TEST_LOG.md            test results
│   ├── AI_USAGE_LOG.md        what AI did (for the AI declaration)
│   ├── diagrams/              editable draw.io files (architecture, flows, problem map)
│   └── images/                all pictures used in the docs
│       ├── diagrams/  charts/          rendered diagrams and cost-benefit charts
│       ├── n8n_full/                   full-screen screenshots of all 25 n8n workflows
│       ├── n8n/                        workflow canvases (close-up)
│       ├── pages/                      live web pages (dashboard, cash, wages, …)
│       └── erpnext/ make/ telegram/    folders for manual screenshots
├── n8n/                       ← the automation layer
│   ├── code/                  JavaScript of every n8n step (common.js, money_common.js = shared)
│   ├── workflows/             25 importable workflow files (no secrets)
│   ├── shivalik_all_flows_combined.json   all workflows on one canvas (view only)
│   ├── build_workflows.py     builds the JSON from code/
│   └── deploy_render.py       pushes the workflows to the live server
├── scripts/                   ← Python for ERPNext setup, tests and outputs
│   ├── erp.py                 ERPNext API helper
│   ├── load_masters.py  verify_masters.py  setup_custom.py   load and check master data, custom fields, rates
│   ├── test_spine.py  reset_demo.py  demo_money.py           end-to-end test, reset, demo data
│   ├── cost_benefit.py        builds data/cost_benefit.xlsx and docs/COST_BENEFIT.md
│   └── make_diagrams.py  shots_pages.py  shots_n8n_local.py  diagrams and screenshots
├── report_build/              ← generates the Word report (make_data.py, build_report.js, word_finalize.ps1)
├── analytics/                 ← KPI baseline, bottleneck and forecast analysis (220 orders)
├── data/                      ← case inventory Excel, cost-benefit Excel, test-run log
├── research_notes/            ← source notes behind the two research reports
├── docker-compose.yml         ← run n8n locally for development
└── .env.example               ← names of the settings (real values are never committed)
```

## What we are building
Small makers lose money in predictable places: they promise dates from memory, find timber shortages at the cutting table, discover supplier delays on the due date, argue over piece counts, cannot prove where their timber came from, and wait 60+ days to be paid. Our research ranks **late payment** and **rising input costs** as the two biggest problems for small manufacturers worldwide (see [reports/](reports/)).

The prototype puts the workshop's orders, stock, production and money into **ERPNext** (cloud ERP). **n8n** automates the hand-offs between people (25 workflows). Everyone uses tools they already have: **Telegram** on their phone, simple web links, and a **Power Apps** phone app. Six design rules keep people in charge:

| Rule | Meaning |
|---|---|
| R1 | No delivery date is promised before the material and capacity check |
| R2 | Supplier dates are confirmed in writing; a late supplier triggers an alert with a backup |
| R3 | Every timber lot is traceable from receipt to dispatch (lot passport, EU EUDR pack) |
| R4 | Artisans report work; the supervisor approves before anything is posted (and only approved work is paid) |
| R5 | The system suggests; the owner decides (dates, suppliers, reminders) |
| R6 | Cheap consumables stay on a manual two-bin system, not in the ERP |

### Features
| Area | What it does |
|---|---|
| Orders (N1) | Distributor order → material + capacity check → suggested date → owner confirms on Telegram |
| Suppliers (N2) | Signed phone form to confirm dates; late → owner gets backup supplier, Switch / Keep |
| Shop floor (N3, Power Apps) | Artisans report cumulative counts in Hindi/English; supervisor approves |
| Dispatch & traceability (N4, R3, P2a) | Dispatch notice with timber lots; lot passport + QR labels; EUDR pack (CSV + GeoJSON) |
| Money (P1a, P1b) | Day-15/45 payment reminders with MSMED interest; cost-rise alert; profit per order |
| **Cash (P3a)** | **13-week cash forecast with a "biggest customer pays late" stress test** |
| **Wages (P3b)** | **Piece-rate wage sheet from supervisor-approved counts** |
| **Scorecard (P3c)** | **Before/after KPIs measured live from ERPNext** |
| Owner (N5, dashboard) | 09:00 digest via Make.com; live dashboard; adoption watch (P2b) |
| **AI assistant (N6)** | **Type a question in Hindi/English or send a voice note on Telegram; Gemini reads live ERPNext data through role-filtered, read-only tools and answers in seconds; artisans' spoken counts become an approve-able button (R4)** |

### Business case
Base case: **payback in about 4 months, 3-year NPV ₹11.1 lakh**; conservative case does not pay back in 3 years if running costs are high. Full model with every assumption: [docs/COST_BENEFIT.md](docs/COST_BENEFIT.md), editable workbook `data/cost_benefit.xlsx`.

Full description, every feature, screenshots and tests: **[docs/PROJECT_REPORT.md](docs/PROJECT_REPORT.md)**.
Power Apps builder: [docs/POWERAPPS_BUILD_GUIDE.md](docs/POWERAPPS_BUILD_GUIDE.md) · Lovable fallback: [docs/LOVABLE_PROMPT.md](docs/LOVABLE_PROMPT.md)

## Live links and logins
| What | Link | Username | Password |
|---|---|---|---|
| ERPNext (cloud ERP) | https://bdt-grp-project.m.frappe.cloud/login | your own email (Disha creates the user) | temporary password from Disha – steps in `docs/TEAM_HANDOVER.md` |
| n8n (25 automations) | https://shivalik-n8n.onrender.com | owner@shivalik-demo.in | shared privately ¹ |
| Make.com (09:00 digest, scenario 8977153) | https://www.make.com | Disha's account | Disha's account |
| Telegram bot | https://t.me/bdtgrp_bot | – | none: press Start, send `/start`, give Disha your ID |
| Power Apps / Power Automate | https://make.powerapps.com · https://make.powerautomate.com | your NMIMS Microsoft account | your own |
| GitHub repository | https://github.com/Dhruvin2801/BDT | – | – |
| Claude: Power Apps app design (mockup) | https://claude.ai/artifact/HWHdTrN6U9H4H1y1ske2R1 | – | open link |
| Claude: research report, round 1 (doc) | https://claude.ai/artifact/HRMDcpuy5V3sosgcs6YFsA | – | open link (owner must share) |
| Group report (Word) | `reports/Shivalik_BDT_Report.docx` | – | – |

**Live pages** (opened from the bot with signed links, no login): owner dashboard (`/dashboard`), cash forecast (`/cash`), piece-rate wages (`/wages`), scorecard (`/score`), profit per order (`/cost`), buyer statement (`/dues`), timber lot labels and passports (`/labels`), supplier form (`/link`), EUDR pack (`/eudr`).

¹ Passwords and API keys are deliberately **not** in this public repository: with the n8n password anyone could read the ERPNext keys and the Telegram bot token. They are in `CREDENTIALS_PRIVATE.md` on Disha's laptop (git-ignored) and are shared in a private chat. The first n8n page load can take about a minute (free hosting wakes up).

## Tools and why
| Tool | Role | Why this one |
|---|---|---|
| **ERPNext v16** (Frappe Cloud) | System of record: orders, stock, BOMs, job cards, invoices | Open source, priced per site not per user, full manufacturing module, India GST app |
| **n8n 2.42.7** (Render) | Automation: 25 workflows between people and ERPNext | Visual workflows plus code, self-hostable, no per-run fees |
| **Supabase Postgres** | n8n's own database | Free, persistent across Render restarts |
| **Telegram bot** @bdtgrp_bot | Phone interface for owner, supervisor, artisans | Free, no app to install, buttons for low-literacy users, Hindi + English |
| **Power Apps + Power Automate** | Artisan and office phone app (Microsoft low-code) | Course requires the Power Platform; free Developer Plan |
| **Make.com** | Daily 09:00 trigger for the owner digest | Shows a second integration platform; free tier is enough |
| **Google Gemini** (gemini-3.6-flash; back-ups 3.5 / 3.7) | AI assistant in the bot (N6): function calling over ERPNext, Hindi voice notes | Agentic automation (course session 14); understands Hindi audio; free tier for the prototype (use a paid key in production: DPDP Act) |
| **Python** | Data loading, tests, deploy, cost model, screenshots | Repeatable setup and evidence |
| **draw.io** | Architecture and process diagrams | Free, editable sources in `docs/diagrams/` |

## File-by-file details
| Path | What it contains |
|---|---|
| `README.md` | This page |
| `reports/Shivalik_BDT_Report.docx` | **Group report in Word** (59 pages: analysis, solution, cost-benefit with full calculations, roadmap, strategy, outcomes, references; Appendix A = full-screen screenshots of all 25 n8n workflows; dashed boxes mark ERPNext / Power Automate / Make / Telegram screenshots to paste in) |
| `report_build/` | Scripts that generate the Word report and its charts (`make_data.py`, `build_report.js`, `word_finalize.ps1`) |
| `docs/PROJECT_REPORT.md` | **Detailed project report**: problem, design, every feature, workflows, cost-benefit, scorecard, roadmap, tests, limits |
| `docs/COST_BENEFIT.md` | Cost-benefit analysis: inputs with sources, formulas, 3 scenarios, NPV, payback, sensitivity |
| `docs/TEAM_HANDOVER.md` | Links and logins (no passwords), who uses what |
| `docs/POWERAPPS_BUILD_GUIDE.md` | Step-by-step guide for the Power Apps builder (flows, formulas, every screen, tests) |
| `docs/LOVABLE_PROMPT.md` | Fallback: one-shot Lovable prompt for a web version of the same app |
| `docs/powerapps_mockup.html` | App design: every screen with build notes (open in a browser) |
| `docs/LCNC_SETUP.md` | Power Automate flows, Power Apps formulas, Make.com setup |
| `docs/PROCESS_MAPS.md` | AS-IS and TO-BE process maps (text) |
| `docs/TRACE_MATRIX.md` | Root cause → rule → feature → test → KPI, with status |
| `docs/TEST_LOG.md` | Test results (23/23 end-to-end, 6/6 order intake, live page tests) |
| `docs/AI_USAGE_LOG.md` | What generative AI did in this project, for the AI-usage declaration |
| `docs/diagrams/*.drawio` | Editable diagrams (open at app.diagrams.net) |
| `docs/images/` | Diagram PNGs, charts, full-screen n8n screenshots (`n8n_full/`), n8n workflow screenshots, live page screenshots, app mockup; folders for ERPNext / Make / Telegram / Power Apps screenshots |
| `reports/` | Research: problems of local manufacturers (India) and global round 2 |
| `research_notes/` | Source notes behind the research reports |
| `scripts/` | `erp.py` (API helper), `load_masters.py`, `verify_masters.py`, `setup_custom.py`, `test_spine.py`, `reset_demo.py`, `demo_money.py`, `cost_benefit.py`, `make_diagrams.py`, `shots_pages.py`, `shots_n8n_local.py` |
| `n8n/code/*.js` | Source of every n8n Code node (`common.js`, `money_common.js` = shared helpers) |
| `n8n/workflows/*.json` | The 25 workflows, importable into n8n (no secrets) |
| `n8n/shivalik_all_flows_combined.json` | All workflows on one canvas (view only) |
| `n8n/build_workflows.py`, `deploy_render.py` | Build the JSON from code; deploy to Render |
| `analytics/` | KPI baseline (220 orders), bottleneck and forecast analysis |
| `data/` | Case inventory Excel, cost-benefit workbook, last test run log |
| `docker-compose.yml` | Local n8n for development |
| `.env.example` | Names of the settings; real values are never committed |

## Run it yourself
1. Copy `.env.example` to `.env` and fill in your ERPNext site and keys.
2. `cd scripts && python load_masters.py && python setup_custom.py` loads the company, items, BOMs, stock, custom fields and workstation rates.
3. `python test_spine.py` runs the full demo order end to end (expects 23/23 PASS); `python demo_money.py` adds demo receivables and lot origin data.
4. `python n8n/build_workflows.py && python n8n/deploy_render.py --telegram` deploys the workflows.
5. `python scripts/cost_benefit.py` regenerates the cost-benefit workbook and summary.
6. `python report_build/make_data.py && node report_build/build_report.js` regenerates the Word report (then open it in Word and update the table of contents, or run `report_build/word_finalize.ps1`).

## Status (6 Dec 2026)
**Submission report (7 Dec):** `reports/Shivalik_BDT_Group_Report.docx` / `.pdf` – short version that follows the professor's guidelines (15-page body + appendices, spaces left for Power Apps / Telegram / Make screenshots). Built from `report_build/final_content.js` with `python report_build/make_final.py`. The 64-page `reports/Shivalik_BDT_Report.docx` is the detailed reference version.

6 Dec: AI assistant N6 live (`n8n/code/tg_handler_z_ai.js`; key set on Render with `scripts/render_env.py`); ERPNext full-screen screenshots taken by `scripts/shots_erpnext.py` and placed in the Word report; ~4-minute narrated demo video built by `video_build/make_video.py` → `reports/Shivalik_Demo_Video.mp4`.

Live and tested: order intake (N1), supplier confirmation (N2), dashboards, lot passport, receivables, costing, cash forecast, piece-rate wages, scorecard, Power Apps endpoints. Built, awaiting a full live rehearsal: artisan progress via Telegram (N3), dispatch notice (N4), EUDR pack. GST e-invoice is a placeholder (demo company has no GSTIN).
