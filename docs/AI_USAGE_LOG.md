# AI usage log

Input for the AI-usage declaration the course requires (limit 19% AI in the report). It records what generative AI (Claude, via Claude Code) did and what it did not do, so the team can state it accurately. The percentage itself is measured on the final report text by the NMIMS tool; this log does not compute it.

## Rule kept throughout
AI did **not** write the graded report prose. It built the prototype, the evidence and technical documentation that the team reads and then writes about in its own words.

## What AI did
| Date | Work | Output |
|---|---|---|
| 19 Nov 2026 | Synthetic data analysis (KPI baseline, bottleneck, forecast vs naive) | `analytics/` |
| 2–4 Dec | ERPNext setup scripts: masters, custom fields, quality templates; end-to-end test and reset scripts | `scripts/` (23/23 test pass) |
| 2 Dec | Research round 1: Indian MSME / Saharanpur problems, levers, what not to automate | `reports/Local manufacturing digitization problems.md`, `research_notes/` |
| 3–4 Dec | n8n workflows N1–N5, Telegram bot, web pages, deployment to Render | `n8n/` |
| 5 Dec | Research round 2: global small-manufacturer pains and gap analysis | `reports/Global small manufacturer pains.md` |
| 5 Dec | Money and adoption features (receivables, cost alert, profit per order, EUDR pack, usage watch), Power Apps endpoints | `n8n/code/` |
| 5 Dec | Cash forecast, piece-rate wages, scorecard; workstation cost rates | `n8n/code/`, `scripts/setup_custom.py` |
| 5 Dec | Cost-benefit model (inputs from the team's case brief; formulas, scenarios, sensitivity) | `scripts/cost_benefit.py`, `data/cost_benefit.xlsx`, `docs/COST_BENEFIT.md` |
| 5 Dec | Diagrams (draw.io), screenshots, app mockup, README, project report, build guides | `docs/` |
| 6 Dec | AI assistant N6 (code; it uses Google Gemini at run time), ERPNext screenshots, demo video (screen recording + AI voice-over from Google Gemini TTS + captions) | `n8n/code/tg_handler_z_ai.js`, `docs/images/erpnext/`, `video_build/`, `reports/Shivalik_Demo_Video.mp4` |

## What the team did / must do
- Chose the topic, the case and the design rules R1–R6 (roadmap document, research brief, inventory workbook).
- Reviews and corrects every assumption in the cost-benefit model and the research.
- Builds the Power Apps app, takes ERPNext / Make / Telegram screenshots, records the demo video.
- **Writes the report (10–15 pages), the PPT and the conclusions in its own words**, citing the research sources directly.

## How to declare it
- List Claude (Anthropic) as the tool, with the uses above: code generation, data analysis, literature search and summarisation, diagram generation, documentation.
- Quote or paraphrase from `reports/` or `docs/` only with citation, and keep such text within the 19% limit.
- Keep this file and the git history (`git log`) as evidence of what was generated when.
