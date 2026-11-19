# Trace matrix: root cause -> rule -> build item -> test -> KPI

Test status as of 2026-11-19: only analytics is built. "pending" = not built or not tested yet. Update this file as phases pass.

| Root cause (research brief) | Rule | Build item | Test | KPI | Status |
|---|---|---|---|---|---|
| Dates promised without material/capacity check | R1 | SO created with no date; Production Plan shortage check; date suggestion | test_spine step 1-2: shortages = 4 boards / 10 handles / 5 large cartons | Orders checked before promise %; OTIF % | pending (ERP) |
| Owner holds all decisions, from memory | R5 | Owner confirms date (script + N1 Telegram buttons); supplier choice with reason | test_spine step 2-3; N1 confirm/change test | Orders checked before promise % | pending |
| Supplier dates agreed by phone, never recorded | R2 | RFQ + quotation comparison; N2 supplier link; late alert with S02 option | test_spine step 3; N2 valid/late/invalid tests | Supplier confirmation %; S01 late % | pending |
| Backup supplier used only after delay found | R2 | Comparison: S02 4 x 1,100 = 4,400 vs S01 5 x 950 = 4,750, date fit | test_spine step 3 asserts totals and date fit | Shortage-caused delays | pending |
| No batch record; distributor/EUDR need traceability | R3 | Batch-tracked boards; receipt with batch; traceability query; N4 dispatch notice | test_spine step 4 and 8 | Batch traceability % | pending |
| Floor entries could corrupt stock; piece counts disputed | R4 | N3 Telegram progress (cumulative, user-ID); supervisor approve -> stock post | N3 repeat-submit test; approve/reject test | Stock accuracy (proxy) | pending |
| Low-value items run out unnoticed | R6 | Reorder level as reminder only; no auto-PO | Check: no PO auto-created for two-bin items | — | pending |
| Accountant re-types invoices days later | — | DN -> Sales Invoice same day | test_spine step 7 | Invoice-to-dispatch days | pending; history already shows 0 days (data issue) |
| Slow collections | — | Receivables in N5 briefing | N5 output check | Debtor days | pending |
| Finishing bottleneck invisible | — | Bottleneck view (job time vs standard, wait) | analytics/phase6.py | Utilisation, wait hours | done (synthetic): Finishing 1.05 utilisation, 8.8 h wait |
| Material needs are guesses | R1 | TR-02 forecast + WD-01 reorder suggestion | analytics/phase6.py holdout MAE | Forecast MAE | done (synthetic): MA4 17.2 vs naive 19.0, inconclusive |
