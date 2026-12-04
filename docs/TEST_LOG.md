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
