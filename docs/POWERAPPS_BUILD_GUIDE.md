# Power Apps build guide – Shivalik Karigar App

For the teammate who builds the Microsoft Power Platform layer. Follow it top to bottom. Every click, formula and test is here.
Time needed: about 4–5 hours spread over 2 sittings. No coding experience needed. Formulas can be copied as they are.

**Design to copy:** `docs/powerapps_mockup.html` (open it in Chrome) or https://claude.ai/artifact/HWHdTrN6U9H4H1y1ske2R1. It shows all 8 screens.
**If Microsoft blocks you:** section 13 has the Lovable fallback (separate file `docs/LOVABLE_PROMPT.md`).

---

## Contents
0. [What you are building and why](#0-what-you-are-building-and-why)
1. [Before you start (checklist)](#1-before-you-start)
2. [Get the free Developer Plan](#2-get-the-free-developer-plan)
3. [Create the solution](#3-create-the-solution)
4. [The three endpoints (what the app talks to)](#4-the-three-endpoints)
5. [Flow PA1 – Get my jobs](#5-flow-pa1--get-my-jobs)
6. [Flow PA2 – Submit progress](#6-flow-pa2--submit-progress)
7. [Flow PA3 – Office view](#7-flow-pa3--office-view)
8. [The app: setup, theme, shared header](#8-the-app-setup-theme-shared-header)
9. [Artisan screens 1–5](#9-artisan-screens)
10. [Office screens 6–8](#10-office-screens)
11. [Test script (acceptance)](#11-test-script)
12. [Troubleshooting](#12-troubleshooting)
13. [Fallback: Lovable web app](#13-fallback-lovable)
14. [What to hand back (evidence for the report)](#14-what-to-hand-back)

---

## 0. What you are building and why
```
Phone (Power Apps) ──► Power Automate flow ──► n8n webhook (Render) ──► ERPNext (cloud ERP)
        ◄──────────── reply (JSON) ◄──────────────────┘
```
- **Artisans** (low literacy, Hindi first) see only their own jobs and report "how many done in total". Nothing is posted to the ERP until the **supervisor approves** on Telegram (rule R4).
- **Office** (owner, supervisor, accountant) sees orders, money owed and reports waiting for approval. Read-only; decisions stay with the owner (rule R5).
- Power Apps never talks to ERPNext directly. ERPNext keys stay inside n8n. The app only needs one API key.

## 1. Before you start
| Need | Where from | Done? |
|---|---|---|
| NMIMS Microsoft account (work/school, e.g. `name@nmims.edu.in`) | your college login | ☐ |
| Chrome or Edge on a laptop | – | ☐ |
| Power Apps mobile app on your phone (Android / iOS) | Play Store / App Store, "Power Apps" by Microsoft | ☐ |
| The API key (`N1_API_KEY`) | private message from Disha | ☐ |
| Your Microsoft email added to an Employee in ERPNext | send your email to Disha (she sets **Company Email** on HR-EMP-00005 Mohan Lal and, for the office screens, on HR-EMP-00001 Raj Sharma or HR-EMP-00002 Ravi Kumar) | ☐ |
| Telegram with @bdtgrp_bot started (to see approvals arrive) | optional, for the full demo | ☐ |

> Identity rule from the project roadmap: the app must **not** let a user type who they are. The flow takes the signed-in Microsoft email from Power Automate itself (section 5, step 4). That is why your email has to be on an Employee record.

## 2. Get the free Developer Plan
1. Open https://www.microsoft.com/en-us/power-platform/products/power-apps/free and click **Start free** / **Get started free** under *Power Apps Developer Plan*.
2. Sign in with the **NMIMS** account. Personal Gmail / Outlook accounts are not accepted for this plan.
3. Accept, choose country **India**. A developer environment named like *"<Your name>'s Environment"* is created (takes 1–3 minutes).
4. Go to https://make.powerapps.com. Top right, **Environment** → pick the developer environment. **Always work in this environment** (premium connectors such as HTTP only run here).
5. If you see *"Your organization has blocked sign-up"*: try https://make.powerapps.com directly with the same account (some tenants allow it), then ask IT, then use section 13. Do not lose more than 30 minutes here.

Limits that matter: 750 flow runs a month (plenty), environment switches off after 30 days with no activity (open it once before the demo), not licensed for real business use (say so in the report).

## 3. Create the solution
1. make.powerapps.com → **Solutions** → **+ New solution**.
2. Display name `Shivalik Mobile`, Publisher: **+ New publisher** → name `Shivalik`, prefix `shiv`. Version `1.0.0.0`. **Create**.
3. Build everything below **inside this solution** (New → …). That way one export carries the app and all flows.
4. Inside the solution: **+ New → More → Environment variable**:
   - Display name `Shivalik API key`, Data type **Text**, Current value = the key from Disha.
   - Display name `Shivalik base URL`, Data type **Text**, Current value `https://shivalik-n8n.onrender.com/webhook/`.
   (Flows read these instead of having the key pasted in three places.)

## 4. The three endpoints
All are `POST`, headers `x-api-key: <key>` and `Content-Type: application/json`. The first call after the server has been idle can take up to 60 seconds (free hosting wakes up), later calls take 1–3 s.

| Flow | URL (after base) | Request body | Reply |
|---|---|---|---|
| PA1 | `mobile-jobs` | `{"email":"<signed-in email>"}` | jobs for this person |
| PA2 | `mobile-progress` | `{"email":…, "job_card":"PO-JOB00010", "qty":38, "problem":""}` | ok / error message |
| PA3 | `mobile-office` | `{"email":…}` | orders, dues, approvals |

Sample replies (use them for "Generate from sample" in Parse JSON):

**PA1 `mobile-jobs`**
```json
{"status":"ok","message":"1 open job(s) for Mohan Lal","employee":"HR-EMP-00005","employee_name":"Mohan Lal","role":"Artisan",
 "jobs":[{"job_card":"PO-JOB00010","operation":"Assemble - fit hardware","workstation":"Assembly","item":"TR-02","target_qty":50,"reported_qty":25,"review_status":"Approved","work_order":"MFG-WO-2026-00009"}]}
```
**PA2 `mobile-progress`**
```json
{"status":"ok","message":"Sent to supervisor: 38/50","job_card":"PO-JOB00010","reported_qty":38,"review_status":"Awaiting review"}
```
**PA3 `mobile-office`**
```json
{"status":"ok","message":"Office view for Raj Sharma","employee_name":"Raj Sharma","role":"Owner",
 "orders":[{"order":"SAL-ORD-2026-00004","customer":"C01","value":42100,"delivered_pct":0,"date":"2026-12-12","state":"Confirmed","note":""}],
 "dues":[{"invoice":"SINV-26-00004","customer":"C01","amount":3240,"days":50,"band":"45+","interest":7,"reminder":""}],
 "to_collect":10040,
 "approvals":[{"job_card":"PO-JOB00010","operation":"Assemble - fit hardware","item":"TR-02","target_qty":50,"reported_qty":38,"reported_by":"Mohan Lal"}]}
```
Errors always come back as `{"status":"error","message":"…"}` with HTTP 401 (bad key), 403 (email not on an Employee / not your workstation / not office role), 404 (job not found), 409 (already reported that number, or job closed), 400 (bad quantity). **Show `message` to the user exactly as it comes.**

## 5. Flow PA1 – Get my jobs
In the solution: **+ New → Automation → Cloud flow → Instant**. Name `PA1 Get my jobs`. Trigger **When Power Apps calls a flow (V2)**. No inputs needed.

| # | Action | Settings |
|---|---|---|
| 1 | Trigger *When Power Apps calls a flow (V2)* | leave empty |
| 2 | **Initialize variable** `userEmail` (String) | Value (expression): `triggerOutputs()?['headers']?['x-ms-user-email']` |
| 3 | **HTTP** (premium) | Method `POST`; URI: `@{parameters('Shivalik base URL (shiv_ShivalikbaseURL)')}mobile-jobs` (pick it from *Dynamic content → Environment variables*); Headers: `x-api-key` = env var *Shivalik API key*, `Content-Type` = `application/json`; Body: `{"email":"@{variables('userEmail')}"}`. **Settings** (…) → Timeout `PT2M`, Retry policy *Default*. |
| 4 | **Parse JSON** | Content: *Body* of HTTP. Schema: **Generate from sample** → paste the PA1 sample reply. |
| 5 | **Respond to a PowerApp or flow** | Text outputs: `status` = `body('Parse_JSON')?['status']`; `message` = `body('Parse_JSON')?['message']`; `name` = `body('Parse_JSON')?['employee_name']`; `role` = `body('Parse_JSON')?['role']`; `jobs` = expression `string(body('Parse_JSON')?['jobs'])` |

Error path: on the **HTTP** action, n8n returns 4xx with a JSON body. Add a parallel branch after HTTP: **Respond to a PowerApp or flow** (copy of step 5 but `status` = `error`, `message` = `body('HTTP')?['message']`, `jobs` = `[]`), and set its **Configure run after** to *has failed*. Set step 4's run-after to *is successful* only.

**Test it** (top right *Test → Manually → Run flow*). Expect `status ok` and the jobs text. If it says 403 "not mapped", your email is not on the Employee yet.

## 6. Flow PA2 – Submit progress
New instant flow `PA2 Submit progress`, trigger V2 with inputs: **Text** `job_card`, **Number** `qty`, **Text** `problem` (mark `problem` optional).

| # | Action | Settings |
|---|---|---|
| 2 | Initialize variable `userEmail` | same expression as PA1 |
| 3 | **HTTP** | POST `…mobile-progress`; same headers; Body: `{"email":"@{variables('userEmail')}","job_card":"@{triggerBody()['text']}","qty":@{triggerBody()['number']},"problem":"@{coalesce(triggerBody()?['text_1'],'')}"}` (check the input names Power Automate gave your inputs – they show in the trigger) |
| 4 | Parse JSON | sample = PA2 reply |
| 5 | Respond | `status`, `message`, `reported_qty` = `string(body('Parse_JSON')?['reported_qty'])` |
| 5b | Respond on failure | `status` = `error`, `message` = `body('HTTP')?['message']` (run after: has failed) |

Test with `job_card` = PO-JOB00010 and a qty **higher** than the current count. Expect "Sent to supervisor". Sending the same number again must return 409 "Already reported…" (that is correct behaviour).

## 7. Flow PA3 – Office view
New instant flow `PA3 Office view`, no inputs. Same as PA1 but URL `…mobile-office`, sample = PA3 reply. Respond outputs:
`status`, `message`, `name`, `role`, `to_collect` = `string(body('Parse_JSON')?['to_collect'])`, `orders` = `string(body('Parse_JSON')?['orders'])`, `dues` = `string(body('Parse_JSON')?['dues'])`, `approvals` = `string(body('Parse_JSON')?['approvals'])`.

## 8. The app: setup, theme, shared header
1. In the solution: **+ New → App → Canvas app**. Name `Shivalik Karigar`, Format **Phone**. Create.
2. Left bar **Power Automate** (or *Data → Add flow*) → add `PA1 Get my jobs`, `PA2 Submit progress`, `PA3 Office view`.
3. **Settings → Display**: lock orientation Portrait. **Settings → General**: app name, upload an icon (any wood/tray icon).
4. **App → Formulas** (named formulas = theme in one place). Paste:
```
clrWood   = ColorValue("#5A321A");
clrTeak   = ColorValue("#9A5B2E");
clrTeakSoft = ColorValue("#F6EDE4");
clrGreen  = ColorValue("#1F6F4A");
clrGreenSoft = ColorValue("#E6F2EC");
clrAmber  = ColorValue("#B7680C");
clrAmberSoft = ColorValue("#FCF1E2");
clrRed    = ColorValue("#B43A2E");
clrRedSoft = ColorValue("#FBE9E6");
clrInk    = ColorValue("#1C1B19");
clrMuted  = ColorValue("#6F6B64");
clrLine   = ColorValue("#E7E3DC");
clrPaper  = ColorValue("#F7F5F2");
fntMain   = Font.'Segoe UI';
```
5. **App → OnStart**:
```
Set(varBusy, true);
Set(r, 'PA1Getmyjobs'.Run());
Set(varName, r.name); Set(varRole, r.role);
ClearCollect(colJobs,
  ForAll(ParseJSON(r.jobs), {
    job_card: Text(ThisRecord.job_card), operation: Text(ThisRecord.operation),
    workstation: Text(ThisRecord.workstation), item: Text(ThisRecord.item),
    target: Value(ThisRecord.target_qty), done: Value(ThisRecord.reported_qty),
    review: Text(ThisRecord.review_status), wo: Text(ThisRecord.work_order) }));
Set(varBusy, false);
```
6. **App → StartScreen**: `If(varRole in ["Owner","Supervisor","Accountant"], scrOffice, scrHome)`.
7. Every screen: **Fill** = `clrPaper`.
8. **Shared header (component)** – *Tree view → Components → New component* `cmpHeader`, Width `Parent.Width`, Height 120. Custom input properties: `Title` (Text), `Sub` (Text), `ShowBack` (Boolean). Inside: Rectangle Fill `clrWood` full size; Label `Self.Text = cmpHeader.Title`, Color White, Size 22, FontWeight Bold, X 20, Y 52; Label for `Sub` Size 13, Color `RGBA(255,255,255,0.8)`, Y 86; Icon `Icon.ChevronLeft` Visible = `cmpHeader.ShowBack`, OnSelect = `Back()`, Color White, X 8, Y 20. Insert `cmpHeader` at the top of every screen.
9. **Loading overlay** (put on every screen, top of the tree): Rectangle Fill `RGBA(255,255,255,0.7)` full screen, Visible `varBusy`; Spinner (Insert → Input → Spinner, or a Label "Loading… / लोड हो रहा है") centred.
10. **Card style used everywhere**: Rectangle Fill White, BorderColor `clrLine`, BorderThickness 1, RadiusTopLeft/TopRight/BottomLeft/BottomRight 16. **Primary button**: Fill `clrGreen`, Color White, Height 56, Radius 14, Font `fntMain`, Size 16, FontWeight Semibold. **Secondary button**: Fill White, BorderColor `clrLine`, Color `clrInk`.
11. **Status pill** (reuse): Button with Height 26, Radius 13, Size 11, DisplayMode `View`, Fill/Color by status:
```
Fill:  Switch(ThisItem.review, "Approved", clrGreenSoft, "Awaiting review", clrAmberSoft, clrPaper)
Color: Switch(ThisItem.review, "Approved", clrGreen, "Awaiting review", clrAmber, clrMuted)
Text:  Switch(ThisItem.review, "Approved", "Approved", "Awaiting review", "With supervisor", "Not started")
```

## 9. Artisan screens
Rename screens exactly as below (the formulas refer to these names).

### Screen 1 `scrHome` – Home
| Control | Key properties |
|---|---|
| `cmpHeader_1` | Title `"मेरा काम · My work"`, Sub `"Namaste, " & varName`, ShowBack false |
| 3 tile cards (Rectangle + 2 Labels each), side by side, Y ≈ 140 | Open jobs: `CountRows(colJobs)` · Pieces left: `Sum(colJobs, target - done)` · Approved: `Sum(Filter(colJobs, review = "Approved"), done)` (green) |
| "Next job" card | Label `First(colJobs).item & " · " & First(colJobs).operation`; progress bar (below) |
| `btnMyJobs` | Text `"Open my jobs · मेरे काम"`, OnSelect `Navigate(scrJobs, ScreenTransition.Cover)` |
| Refresh icon (top right of header) | `Icon.Reload`, OnSelect = the OnStart code (copy) |
| Bottom tab bar | 2 buttons "Home" / "My jobs", Fill White, Color `clrGreen` for the active one |

**Progress bar** (used on several screens): a grey Rectangle `Fill clrLine, Height 6, Width 260` and on top a green one `Fill clrGreen, Height 6, Width 260 * done / Max(target,1)`.

### Screen 2 `scrJobs` – My jobs
| Control | Key properties |
|---|---|
| Header | Title `"मेरे काम · My jobs"`, ShowBack true |
| `galJobs` (Blank vertical gallery) | Items `colJobs`; TemplateSize 110; TemplatePadding 8 |
| inside: card Rectangle | as card style |
| inside: product image | Image control 46×46, Image = `Switch(ThisItem.item, "TR-02", imgTray, "HK-01", imgHook, imgWood)` (upload 2–3 PNG icons under *Media*) |
| inside: labels | `ThisItem.operation` (Semibold 14); `ThisItem.item & " · " & ThisItem.wo` (12, `clrMuted`); `ThisItem.done & " / " & ThisItem.target & " done"` |
| inside: progress bar + status pill | as section 8 |
| inside: `OnSelect` of the gallery | `Set(selJob, ThisItem); Navigate(scrJob, ScreenTransition.Cover)` |
| Empty state label | Visible `IsEmpty(colJobs)`; Text `"अभी कोई काम नहीं · No open jobs right now"` |
| Hint label at the bottom | `"Jobs appear when the step before them is finished."` |

### Screen 3 `scrJob` – Job details
| Control | Key properties |
|---|---|
| Header | Title `selJob.item`, Sub `selJob.job_card`, ShowBack true |
| Big figure | Label Size 40 Bold: `selJob.done & " / " & selJob.target`; Label below "approved so far" |
| (optional ring) | Insert → Charts → **Pie chart**, Items `Table({v: selJob.done}, {v: selJob.target - selJob.done})`, colours `[clrGreen, clrLine]`, labels off; put a white Circle on top for a ring look |
| Details card | Step `selJob.operation`; Work order `selJob.wo`; Workstation `selJob.workstation` |
| `btnReport` | `"Report progress · काम दर्ज करें"`, OnSelect `Set(varQty, Blank()); Reset(txtProblem); Navigate(scrUpdate)` |
| `btnProblem` | secondary, `"Report a problem · समस्या"`, OnSelect `Set(varQty, Blank()); Navigate(scrUpdate)` |

### Screen 4 `scrUpdate` – Report progress (the key screen)
Counts are the **TOTAL done so far**, not "done today". The four buttons only show numbers higher than what is already approved.

| Control | Key properties |
|---|---|
| Header | Title `"How many are done?"`, Sub `"अब तक कुल कितने पूरे हुए?"`, ShowBack true |
| Item card | `selJob.item`, `"Already approved: " & selJob.done & " of " & selJob.target` |
| 4 buttons in a 2×2 grid, each 150×80 | Text: `RoundUp(selJob.target*0.25,0)`, `…*0.5…`, `…*0.75…`, `selJob.target` (4th Text: `"All · सब " & selJob.target`). Visible: value `> selJob.done`. OnSelect: `Set(varQty, <same value>)`. BorderColor: `If(varQty = <value>, clrGreen, clrLine)`, BorderThickness 2, Fill `If(varQty = <value>, clrGreenSoft, White)` |
| `txtProblem` | Text input, Mode Multiline, HintText `"Problem? (optional) e.g. 10 handles short"` |
| Photo (optional) | Insert → Media → **Add picture**. (Saving the photo is optional for the demo; Telegram already supports photo proof.) |
| `btnSend` | Text `If(IsBlank(varQty), "Pick a number", "Send " & varQty & " / " & selJob.target & " to supervisor")`; DisplayMode `If(IsBlank(varQty) && IsBlank(txtProblem.Text), DisplayMode.Disabled, DisplayMode.Edit)`; OnSelect below |
```
Set(varBusy, true);
Set(res, 'PA2Submitprogress'.Run(selJob.job_card, Coalesce(varQty, 0), txtProblem.Text));
Set(varBusy, false);
If(res.status = "ok",
   Navigate(scrSent, ScreenTransition.Fade),
   Notify(res.message, NotificationType.Error, 6000))
```
(Sending only a problem with no number is allowed: the flow forwards the problem to the supervisor.)

### Screen 5 `scrSent` – Confirmation
| Control | Key properties |
|---|---|
| Header | Title `"Sent"`, Sub `"सुपरवाइज़र को भेजा गया"` |
| Big green tick | Icon `Icon.CheckBadge`, Color `clrGreen`, 64×64, centred, on a `clrGreenSoft` circle |
| Label | `res.message` (e.g. "Sent to supervisor: 38/50") |
| "What happens next" card | 3 rows: ✓ "You reported " & varQty (green circle) → "Ravi Kumar checks it" (amber circle) → "Saved in ERPNext" (grey circle) |
| `btnDone` | `"Done · back to my jobs"`, OnSelect: re-run the OnStart code, then `Navigate(scrJobs)` |

## 10. Office screens
Visible to role Owner / Supervisor / Accountant only. Load data once on entering:

**`scrOffice` OnVisible**
```
Set(varBusy, true);
Set(o, 'PA3Officeview'.Run());
ClearCollect(colOrders, ForAll(ParseJSON(o.orders), {order: Text(ThisRecord.order), customer: Text(ThisRecord.customer),
  value: Value(ThisRecord.value), date: Text(ThisRecord.date), state: Text(ThisRecord.state), made: Value(ThisRecord.delivered_pct)}));
ClearCollect(colDues, ForAll(ParseJSON(o.dues), {invoice: Text(ThisRecord.invoice), customer: Text(ThisRecord.customer),
  amount: Value(ThisRecord.amount), days: Value(ThisRecord.days), band: Text(ThisRecord.band), interest: Value(ThisRecord.interest)}));
ClearCollect(colAppr, ForAll(ParseJSON(o.approvals), {job: Text(ThisRecord.job_card), op: Text(ThisRecord.operation),
  item: Text(ThisRecord.item), q: Value(ThisRecord.reported_qty), t: Value(ThisRecord.target_qty), by: Text(ThisRecord.reported_by)}));
Set(varTab, "orders"); Set(varBusy, false);
```
Bottom tab bar (3 buttons: Orders / Money / Approvals) sets `varTab`. Use **one screen** with three galleries whose Visible is `varTab = "orders"` etc. (fewer screens = simpler), or three screens if you prefer – the mockup shows them as 6, 7, 8.

### 6 Orders
- Tiles: Open `CountRows(colOrders)`; Need date `CountRows(Filter(colOrders, state = "Waiting owner date"))` (amber); Late `CountRows(Filter(colOrders, state = "Late"))` (red if > 0).
- `galOrders` Items `colOrders`. Card with a 4 px **left stripe** Rectangle: Fill `Switch(ThisItem.state, "Confirmed", clrGreen, "Waiting owner date", clrAmber, clrRed)`. Labels: order, customer, `Text(ThisItem.value, "₹#,##,##0")`, `"Due " & ThisItem.date`, status pill.

### 7 Money to collect
- Big label: `Text(Value(o.to_collect), "₹#,##,##0")`, Size 32 Bold.
- Ageing bar: 3 Rectangles side by side, widths `260 * Sum(Filter(colDues, band="0-15"), amount) / Max(1, Value(o.to_collect))` (green), same for `"15-45"` (amber) and `"45+"` (red).
- `galDues` Items `Sort(colDues, days, SortOrder.Descending)`: invoice, customer, amount; pill `ThisItem.days & " days"` red if `band = "45+"`; if `interest > 0` show `"MSMED interest +" & Text(ThisItem.interest, "₹#,##0")` in red.
- Footnote: "Buyers must pay within 45 days (MSMED Act). Reminders are approved by the owner on Telegram."

### 8 Approvals
- `galAppr` Items `colAppr`: initials circle (`Left(ThisItem.by,1)`), name, `ThisItem.op & " · " & ThisItem.item`, progress bar amber, `"Reports " & ThisItem.q & " / " & ThisItem.t`.
- Empty state: "Nothing waiting".
- Button `"Approve on Telegram"`: OnSelect `Launch("https://t.me/bdtgrp_bot")`. (Approval stays on Telegram on purpose: one tested path writes ERPNext time logs.)

## 11. Test script
Record your phone screen while doing this (it is demo evidence).

| # | Do | Expect |
|---|---|---|
| 1 | Open the app as the artisan (your email on HR-EMP-00005) | Home shows "Namaste, Mohan Lal", tiles with numbers |
| 2 | My jobs | PO-JOB00010 Serving tray with its count; only Assembly jobs |
| 3 | Tap it → Report progress → pick a higher number → Send | "Sent to supervisor: N/50" |
| 4 | Look at Telegram (owner/supervisor phone) | Approve / Reject message for the same job |
| 5 | Approve on Telegram, reopen My jobs (refresh) | Count = N, pill "Approved" |
| 6 | Send the same number again | Red message "Already reported N…" – no double count |
| 7 | Switch the Employee email to HR-EMP-00001 (owner), reopen | Office screens: SAL-ORD-2026-00004 Confirmed; ₹10,040 to collect; 50-day invoice in red |
| 8 | Turn on airplane mode, press Send | Friendly error, app does not crash |

## 12. Troubleshooting
| Symptom | Cause | Fix |
|---|---|---|
| Flow fails, 401 | key wrong / missing | check env var value, header name exactly `x-api-key` |
| 403 "not mapped to an active Employee" | your email is not on an Employee | ask Disha to set Company Email = your Microsoft email |
| 403 "not at your workstation" | job belongs to another workstation | test with Mohan Lal (Assembly) |
| 409 "Already reported" | counts are cumulative | pick a higher number |
| Flow times out first time | Render waking up | timeout PT2M; open https://shivalik-n8n.onrender.com once before the demo |
| "HTTP is a premium connector" | wrong environment | switch to the Developer environment |
| `ParseJSON` red error | output not a string | in the flow use `string(...)` for arrays |
| Gallery empty but flow ok | wrong field names | compare with the sample JSON; names are case-sensitive |
| User email blank in the flow | V2 trigger header missing | use the `userEmail` expression in section 5 exactly; or add a Text input `email` and pass `User().Email` (fallback) |
| Environment disabled | 30 days inactive | re-enable in admin; open the app once a week |

## 13. Fallback: Lovable
If Power Apps is blocked, build the same app on lovable.dev with the prompt in **`docs/LOVABLE_PROMPT.md`**. It calls the same three endpoints (CORS is open for browser apps). State clearly in the report that it is a fallback for the Power Platform layer.

## 14. What to hand back
1. Solution export: Solutions → `Shivalik Mobile` → **Export solution** → Unmanaged → zip. Send to Disha (goes to `powerplatform/` in the repo).
2. Screenshots (phone): Home, My jobs, Report progress, Sent, Orders, Money, Approvals → `docs/images/powerapps/`.
3. Screenshots (laptop): each flow's design view and one successful **run history** → same folder.
4. The screen recording of the test script (section 11).
5. One paragraph in your own words for the report: what was hard, what you would change for real use (licence cost, offline mode, Hindi voice input).
