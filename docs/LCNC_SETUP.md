# Low-code / no-code layer: Power Apps, Power Automate, Make.com

Start with `docs/POWERAPPS_BUILD_GUIDE.md` (what to build, mockup link, test users).

All three call **n8n on Render**, which is the only thing that talks to ERPNext (credentials stay in n8n env vars).

```
Power Apps (APP1) -> Power Automate (PA1/PA2) -> n8n /webhook/mobile-jobs | mobile-progress -> ERPNext Job Card
Make.com (daily 09:00) -> n8n /webhook/n5-digest?send=1 -> ERPNext counts -> Telegram to owner
```
Header on every call: `x-api-key: <N1_API_KEY from .env>` (ask Disha; never commit it).

## Endpoints (live, tested 4 Dec 2026)
| Route | Body | Reply |
|---|---|---|
| POST /webhook/mobile-jobs | `{"email":"<user email>"}` or `{"employee":"HR-EMP-00005"}` | `{status,message,employee,employee_name,role,jobs:[{job_card,operation,workstation,item,target_qty,reported_qty,review_status,work_order}]}` |
| POST /webhook/mobile-progress | `{"email":..., "job_card":"PO-JOB-…", "qty":25, "problem":""}` | `{status,message,job_card,reported_qty,review_status}`; supervisor gets Approve/Reject on Telegram (R4) |
| POST /webhook/mobile-office | `{"email":...}` (owner/supervisor/accountant) | `{orders[], dues[], to_collect, approvals[]}` (PA3, added 5 Dec) |
| GET /webhook/n5-digest?send=1 | – | digest counts + `text`; sends to owner when send=1 |

Errors: 401 bad key, 403 user not mapped / wrong workstation, 404 job card, 409 closed or repeat count, 400 bad qty.

## Why Power Platform was dropped first (and how it is back)
The "HTTP" action in Power Automate and calling a flow with a custom JSON response are **Premium** connectors (Power Apps Premium ~US$20/user/month). The college M365 licence normally covers only standard connectors. The free **Power Apps Developer Plan** unlocks Premium connectors in a personal developer environment, which is enough for a demo.

## Steps: Power Automate + Power Apps (≈60 min)
1. Go to https://www.microsoft.com/en-us/power-platform/products/power-apps/free → **Existing user? Add a dev environment** → sign in with your NMIMS Microsoft account. If it says your organisation blocks sign-up, use a free Microsoft 365 Developer tenant or a personal outlook.com account on the Developer Plan.
2. In ERPNext set **Company Email** on your demo Employee (e.g. Mohan Lal HR-EMP-00005) = the Microsoft email you signed in with.
3. make.powerapps.com → pick the *Developer* environment → **Solutions → New solution** "Shivalik Mobile".
4. **PA1 flow**: in the solution, New → Automation → Cloud flow → Instant → trigger **"When Power Apps calls a flow (V2)"**, input text `email`.
   - Action **HTTP**: Method POST, URI `https://shivalik-n8n.onrender.com/webhook/mobile-jobs`, Headers `x-api-key` = key, `Content-Type` = `application/json`, Body `{"email":"@{triggerBody()['text']}"}`.
   - Action **Parse JSON**: Content = HTTP Body; schema "Generate from sample" using the mobile-jobs reply above.
   - Action **Respond to a PowerApp or flow**: add text outputs `status`, `message`, and text output `jobs` = `string(body('Parse_JSON')?['jobs'])`.
   - Save as **PA1 Get assigned jobs**.
5. **PA2 flow**: same trigger with inputs `email`, `job_card`, `qty` (number), `problem`; HTTP POST to `/webhook/mobile-progress` with body `{"email":"…","job_card":"…","qty":…,"problem":"…"}`; respond with `status`, `message`. Save as **PA2 Submit progress**. Under HTTP → Settings set timeout PT2M (Render can be slow).
6. **APP1 canvas app** (New → App → Canvas, Phone):
   - Power Automate pane → add both flows.
   - Screen **Assigned Jobs**: `OnVisible`:
     `Set(r, PA1Getassignedjobs.Run(User().Email)); ClearCollect(colJobs, ForAll(Table(ParseJSON(r.jobs)), {job_card:Text(ThisRecord.Value.job_card), operation:Text(ThisRecord.Value.operation), item:Text(ThisRecord.Value.item), target:Value(ThisRecord.Value.target_qty), done:Value(ThisRecord.Value.reported_qty), review:Text(ThisRecord.Value.review_status)}))`
     Gallery Items = `colJobs`; label shows `ThisItem.operation & " · " & ThisItem.item & " (" & ThisItem.done & "/" & ThisItem.target & ")"`; OnSelect `Set(selJob, ThisItem); Navigate(scrDetails)`.
   - Screen **Job Details**: labels from `selJob`; button "Update progress" → `Navigate(scrUpdate)`.
   - Screen **Progress Update**: Slider `sldQty` (Min `selJob.done+1`, Max `selJob.target`), Text input `txtProblem`, Submit button:
     `Set(res, PA2Submitprogress.Run(User().Email, selJob.job_card, sldQty.Value, txtProblem.Text)); Notify(res.message, If(res.status="ok", NotificationType.Success, NotificationType.Error)); Navigate(scrJobs)`
   - Save, Publish, open on phone with the **Power Apps** mobile app.
7. Test: run spine steps 1–7 without finishing job cards (see below), open app → jobs listed → submit qty → supervisor phone gets Approve → ERPNext job card shows time log.
8. Export the solution (Solutions → Export → Unmanaged) and commit the zip to `powerplatform/`.

## Make.com — DONE: scenario 8977153 active, test run succeeded 4 Dec, next run 09:00 IST daily
1. make.com → Scenarios → **"Shivalik N5 - Owner morning digest (09:00)"** (id 8977153, team "My Team").
2. Open the HTTP module → header `x-api-key` → replace `PASTE_N1_API_KEY_HERE` with the key. Save.
3. Check timezone: Profile → Time zone = **Asia/Kolkata** (else 09:00 is UTC).
4. **Run once** → owner's Telegram receives the digest. Then switch scheduling **ON**.
5. Free plan = 1,000 ops/month; this uses ~30.
