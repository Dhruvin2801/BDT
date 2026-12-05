# Power Apps build guide (for the teammate building the app)

## 1. What you receive
| What | Where | Why |
|---|---|---|
| This guide | `docs/POWERAPPS_BUILD_GUIDE.md` | What to build, in order |
| Step-by-step clicks + formulas | `docs/LCNC_SETUP.md` | Flows PA1/PA2 and the 3 artisan screens |
| Clickable mockup (how it should look) | https://claude.ai/artifact/HWHdTrN6U9H4H1y1ske2R1 (also `docs/powerapps_mockup.html`, open in a browser) | Every screen + build notes per screen |
| API key | private message from Disha (`N1_API_KEY`) | Header `x-api-key` on every HTTP call |
| Test users | below | To log in as an artisan / office user |

You do **not** need ERPNext, n8n or GitHub access to build the app. The app only talks to 3 web addresses.

## 2. The three endpoints (all live, tested 5 Dec 2026)
Base: `https://shivalik-n8n.onrender.com/webhook/` · Method POST · Headers `x-api-key: <key>`, `Content-Type: application/json`
(First call after idle can take ~60 s: set the HTTP action timeout to PT2M.)

| Flow | Path | Body | Reply (main fields) |
|---|---|---|---|
| PA1 Get assigned jobs | `mobile-jobs` | `{"email":"<user email>"}` or `{"employee":"HR-EMP-00005"}` | `status, message, employee_name, role, jobs[] {job_card, operation, workstation, item, target_qty, reported_qty, review_status, work_order}` |
| PA2 Submit progress | `mobile-progress` | `{"email":…, "job_card":"PO-JOB00010", "qty":38, "problem":""}` | `status, message, reported_qty, review_status` |
| PA3 Office view | `mobile-office` | `{"email":…}` (owner / supervisor / accountant only) | `orders[] {order, customer, value, date, state, note}`, `dues[] {invoice, customer, amount, days, band, interest, reminder}`, `to_collect`, `approvals[] {job_card, operation, item, target_qty, reported_qty, reported_by}` |

Errors come back as `status:"error"` + `message` (401 key, 403 user not mapped / wrong workstation, 404 job, 409 repeat or closed, 400 bad qty). Show `message` to the user as it is.

## 3. Test users
Until your Microsoft email is put on an Employee in ERPNext, test with the employee ID instead of the email (body `{"employee":"…"}`):
- Artisan: **HR-EMP-00005 Mohan Lal** (Assembly) → has open job PO-JOB00010
- Owner (office screen): **HR-EMP-00001 Raj Sharma**
Send Disha your Microsoft sign-in email; she sets it as *Company Email* on HR-EMP-00005 (or 00001) so `User().Email` works.

## 4. Build order (≈ 2–3 hours)
1. Sign up for the free **Power Apps Developer Plan** with your NMIMS Microsoft account (LCNC_SETUP step 1). A personal Gmail will not work.
2. Create solution **Shivalik Mobile**.
3. Build flows **PA1** and **PA2** exactly as in LCNC_SETUP steps 4–5. Test each with "Test → Manually" using `{"employee":"HR-EMP-00005"}` before touching the app.
4. Build **PA3** the same way as PA1: trigger input `email`; HTTP POST to `mobile-office`; Parse JSON (generate the schema from the sample reply in section 2); Respond with text outputs `orders`, `dues`, `approvals` = `string(body('Parse_JSON')?['orders'])` etc. and `to_collect`.
5. Canvas app (Phone). Screens, matching the mockup:
   - Artisan: `scrHome` → `scrJobs` → `scrJob` → `scrUpdate` → `scrSent`
   - Office: `scrOffice` with 3 tabs (Orders / Money / Approvals), visible only if `r.role` is Owner, Supervisor or Accountant.
   The mockup's right-hand panel lists the controls and formulas for each screen.
6. Style: header #6B3F22, buttons #2F6B3A, amber #B86A12 (waiting), red #B3362B (late / 45+ days); buttons ≥ 48 px; Hindi + English labels for the artisan screens.
7. Publish → open in the **Power Apps** phone app → run the test below.
8. Export the solution (Unmanaged zip) and send it to Disha to commit to `powerplatform/`. Take screenshots of each screen and of the flow run history for the report.

## 5. Acceptance test (record this for the demo)
1. Artisan opens app → sees PO-JOB00010 with its count.
2. Taps it → Report progress → taps a higher number → Send.
3. App shows "Sent to supervisor: N/50".
4. Supervisor's Telegram gets Approve / Reject. Approve → ERPNext job card gets a time log.
5. Office tab (as owner) shows order SAL-ORD-2026-00004 and ₹10,040 to collect, with the 50-day invoice in red.
6. Try sending the same number again → app shows "Already reported…" (no double count).

## 6. Rules the app must keep (from the project design)
- R4: artisans report, the supervisor approves. The app never posts directly to ERPNext time logs.
- Counts are cumulative ("total done so far").
- The app shows only jobs at the artisan's own workstation and only when the earlier step is finished (the flow does this).
- No prices or payments are edited from the app (owner decides, R5).

## 7. If Power Apps sign-up is blocked: Lovable / any web builder
Paste this into lovable.dev (free tier). It builds a web version of the same app that calls the same endpoints:

```
Build a mobile-first web app called "Shivalik Karigar App" for a 14-person wooden handicraft workshop in Saharanpur, India.
Users: artisans (low literacy, Hindi + English labels on every button) and office staff (owner, supervisor, accountant).

Backend: no database. All data comes from 3 HTTP POST endpoints at https://shivalik-n8n.onrender.com/webhook/
with headers x-api-key (ask the user for it in a settings screen, store in localStorage) and Content-Type application/json.
- POST mobile-jobs {"employee":"HR-EMP-00005"} -> {status,message,employee_name,role,jobs:[{job_card,operation,workstation,item,target_qty,reported_qty,review_status,work_order}]}
- POST mobile-progress {"employee":..., "job_card":..., "qty":number, "problem":string} -> {status,message,reported_qty,review_status}
- POST mobile-office {"employee":"HR-EMP-00001"} -> {orders:[{order,customer,value,date,state,note}], dues:[{invoice,customer,amount,days,band,interest,reminder}], to_collect, approvals:[...]}
Requests can take 60 seconds on first call: show a friendly loading state. Show the "message" field on any error.

Login screen: pick an employee ID (default HR-EMP-00005 artisan, HR-EMP-00001 owner).
Artisan screens: Home (greeting "नमस्ते <name>", open job count, big "My jobs / मेरे काम" button) -> My jobs (cards with operation, item,
progress bar done/target, status pill: Approved green, Waiting supervisor amber, Not started grey) -> Job details -> Report progress
(4 big buttons for 25%, 50%, 75%, All of target, hidden if not above the current count; counts are cumulative TOTAL done; optional
problem text; Send button) -> Confirmation "Sent to supervisor: N/target. सुपरवाइज़र को भेजा गया". Nothing is approved in the app.
Office screen (role Owner/Supervisor/Accountant): tabs Orders (state pill: Confirmed green, Waiting owner date amber, On hold/Late red),
Money to collect (total, invoices with days; 45+ days in red with MSMED interest), Approvals (read-only list; "Approve on Telegram @bdtgrp_bot").
Style: header wood brown #6B3F22, primary green #2F6B3A, amber #B86A12, red #B3362B, warm off-white background, font Hind,
buttons at least 48px high, text 16px+, works in dark mode. Indian rupee formatting (₹42,100).
```
Note in the report that the Lovable version is a fallback; the course asks for the Power Platform layer, so try Power Apps first.
