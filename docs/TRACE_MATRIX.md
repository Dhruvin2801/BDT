# Trace matrix: root cause → rule → build item → test → KPI

Status as of 5 Dec 2026. "Live" = deployed on Render n8n and ERPNext and tested; "built" = deployed, full live run still pending.

| Root cause (research) | Rule | Build item | Test | KPI | Status |
|---|---|---|---|---|---|
| Dates promised without material/capacity check | R1 | N1 intake: draft order, BOM explosion, stock + workstation load, suggested date | test_spine steps 1–2 (shortages 4 boards / 10 handles / 5 cartons); N1 6/6 | Orders checked before promise %; OTIF % | Live |
| Owner holds all decisions, from memory | R5 | Owner Confirm / Change on Telegram; `/date` refuses dates earlier than the check | Owner confirmed SAL-ORD-2026-00004 on Telegram | Time to confirm a date | Live |
| Supplier dates agreed by phone, never recorded | R2 | N2 signed supplier form; confirmation status + date on PO | N2 run on PUR-ORD-2026-00017 | Supplier confirmation % | Live |
| Backup supplier used only after the delay hits | R2/R5 | Late/short → owner alert with backup price; Switch creates draft PO | S01 late → switched to S02 (PUR-ORD-18); PO-17 closed | Delays known before due date | Live |
| No batch record; buyers/EUDR need traceability | R3 | Batch = lot passport; QR labels; N4 dispatch lots; P2a EUDR pack (CSV + GeoJSON) | test_spine steps 4, 8; lot passport page | Lots traceable % | Live (EUDR page needs a delivery note) |
| Floor entries could corrupt stock; counts disputed | R4 | N3 Telegram / PA2 app cumulative counts; supervisor Approve posts time log with artisan | N3 approvals on PO-JOB00010 (25/50) | Report → approval time | Live (full Telegram run pending rehearsal) |
| Piece-rate pay disputes; artisans leave | R4 | P3b piece-rate wage sheet from approved counts | wages page: Mohan Lal 25 × ₹15.75 = ₹394 | Disputes per month | Live |
| Low-value items run out unnoticed | R6 | Manual two-bin, deliberately not in ERP | No auto-PO for two-bin items | — | By design |
| Owner must open many screens to know where things stand | R5 | N6 AI assistant: questions in Hindi/English/voice, role-filtered read-only ERPNext tools | TEST_LOG 6 Dec (5 questions, all answers match ERPNext) | Owner hours/week on status calls | Live |
| Accountant re-types invoices days later | — | DN → Sales Invoice same day | test_spine step 7 | Invoice-to-dispatch days | Live in spine |
| Slow collections (#1 global pain) | R5 | P1a day-15/45 reminders, MSMED statement, `/dues`, dues in N5 digest | demo invoices 20 / 50 days | Debtor days | Live |
| Cash runs out unseen | R5 | P3a 13-week cash forecast + customer-delay stress test; low point in N5 digest | cash page: runs out week 8 on booked business | Weeks of cover | Live |
| Margins eaten by input inflation (#2) | R5 | P1b cost alert (>10% over costing basis); profit per order (BOM + planned labour vs actual) | SAL-ORD-00004: est ₹25,002 vs actual ₹23,655 so far | Actual vs estimate % | Live |
| Systems fade after go-live (#8) | — | P2b adoption watch, champion (Ravi Kumar), usage table | idle check daily | Active users % | Live |
| Nobody can prove the change worked | — | P3c before/after scorecard measured live | scorecard page | All KPIs above | Live |
| Finishing bottleneck invisible | — | Bottleneck view on dashboard; analytics/phase6.py | Finishing 1,560 min open, utilisation 1.05 | Wait hours | Live |
| Material needs are guesses | R1 | TR-02 forecast vs naive baseline | analytics/phase6.py holdout MAE | Forecast MAE | Done (synthetic): MA4 17.2 vs naive 19.0, inconclusive |
