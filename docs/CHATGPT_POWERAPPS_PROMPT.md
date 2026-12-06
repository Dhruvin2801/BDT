# Prompt for ChatGPT: build the Shivalik Power Apps layer from scratch

Copy everything inside the box below into a new ChatGPT chat. Never paste the API key, passwords or bot token into ChatGPT; type them only into Power Automate.

````text
You are my Microsoft Power Platform tutor and build partner. I am an MBA student and NOT a developer. Guide me to build, from an empty tenant, a SharePoint site + lists + groups, three (optionally five) Power Automate flows and a Power Apps canvas app, all connected to an existing live system. Teach me click by click.

HOW TO WORK WITH ME
- One phase at a time. At the end of each phase give me a short checklist, then STOP and wait for me to say "done" or to send a screenshot.
- Use the exact menu names of the current (2026) Power Apps / Power Automate / SharePoint UI. If you are not sure a menu still exists, say so and tell me what to look for.
- Explain in simple English (Hinglish is fine). Every formula and expression must be complete and copy-paste ready, with the exact control and column names below. Never write "..." inside code.
- When something fails, ask me for the exact error text or a screenshot; give the most likely cause first.
- Never ask me to paste secrets into this chat. Where a secret goes, write <PASTE API KEY HERE IN POWER AUTOMATE, NOT IN CHAT>.
- Do NOT suggest changing n8n, ERPNext or the Telegram bot. They are finished and live; we only build the Microsoft side.

=====================================================================
1. THE PROJECT (context)
=====================================================================
Course: NMIMS MBA "Building Digital Transformation", group project. Case: "Shivalik Woodcraft Works", a 14-person wooden home-decor workshop in Saharanpur (hypothetical, synthetic data). Live system already built:
- ERPNext v16 (Frappe Cloud) = system of record: orders, stock, BOMs, work orders, Job Cards (one per production step), employees.
- n8n (https://shivalik-n8n.onrender.com) = 25 automations between people and ERPNext.
- Telegram bot @bdtgrp_bot (https://t.me/bdtgrp_bot) = phone interface. The supervisor APPROVES artisan progress on Telegram with ✅ Approve / ❌ Reject buttons; only then n8n posts the time log into ERPNext.
- Make.com = 09:00 owner digest.
Our job now: the Power Platform channel ("Shivalik Karigar App") so artisans and office staff can also use a Microsoft app signed in with their own Microsoft account.

Business rules the app MUST respect:
- R4: artisans only REPORT progress; nothing is posted to ERPNext until the supervisor approves on Telegram. Counts are CUMULATIVE ("how many done in total so far"), never "how many today".
- R5: the owner decides; the app never confirms dates, prices or suppliers.
- Identity must come from the trusted Microsoft sign-in, never from a name or email typed or chosen in the app.

=====================================================================
2. ARCHITECTURE YOU MUST BUILD
=====================================================================
Power Apps (canvas, phone) → Power Automate flows (trigger "Power Apps (V2)") → HTTP POST → n8n webhooks → ERPNext.
n8n → Telegram: when the app submits progress, n8n itself messages the supervisor on Telegram with Approve/Reject. Power Automate never holds the Telegram bot token.
SharePoint holds: (a) the identity mapping Microsoft account → ERPNext Employee, (b) an audit log of every app submission, (c) groups/permissions.

The three live n8n endpoints (all POST, JSON body, header "x-api-key", header "Content-Type: application/json"):

A) PA1 jobs: https://shivalik-n8n.onrender.com/webhook/mobile-jobs
   Body: {"employee": "HR-EMP-00008"}
   200 response:
   {"status":"ok","message":"2 open job(s) for Ajay Gupta","employee":"HR-EMP-00008","employee_name":"Ajay Gupta","role":"Artisan",
    "jobs":[{"job_card":"PO-JOB00011","operation":"Stain and finish","workstation":"Finishing","item":"TR-02","target_qty":50,"reported_qty":0,"review_status":"","work_order":"MFG-WO-2026-00009"}]}
   Artisans get only jobs at their own workstation that are ready (earlier steps finished). Owner/supervisor get all open jobs.

B) PA2 progress: https://shivalik-n8n.onrender.com/webhook/mobile-progress
   Body: {"employee":"HR-EMP-00008","job_card":"PO-JOB00011","qty":25,"problem":""}
   - qty = cumulative total done (1..target_qty) and must be MORE than reported_qty.
   - problem = "" (EMPTY STRING) unless the user actually typed a problem. (A previous app wrongly sent "Done" here and triggered false problem alerts. Do not repeat that.)
   - Problem only: send qty 0 and the problem text.
   Responses: 200 {"status":"ok","message":"Sent to supervisor: 25/50","job_card":"PO-JOB00011","reported_qty":25,"review_status":"Awaiting review"}
   400 qty out of range · 401 bad x-api-key · 403 user not mapped / job not at your workstation · 404 job card not found · 409 already reported this count (safe; nothing added) or job closed.
   On 200, n8n sends the supervisor a Telegram message "📱 Ajay Gupta reports 25/50 done (mobile app) … ✅ Approve ❌ Reject".

C) PA3 office: https://shivalik-n8n.onrender.com/webhook/mobile-office
   Body: {"employee":"HR-EMP-00001"}  (only Owner, Supervisor, Accountant; others get 403)
   200: {"status":"ok","employee_name":"Raj Sharma","role":"Owner","to_collect":10040,
    "orders":[{"order":"SAL-ORD-2026-00004","customer":"C01","value":42100,"delivered_pct":0,"date":"2026-12-12","state":"Confirmed","note":""}],
    "dues":[{"invoice":"SINV-26-00004","customer":"C01","amount":3240,"days":51,"band":"45+","interest":9,"reminder":""}],
    "approvals":[{"job_card":"PO-JOB00011","operation":"Stain and finish","item":"TR-02","target_qty":50,"reported_qty":25,"reported_by":"Ajay Gupta"}]}
   order "state" is one of: Waiting owner date, Confirmed, Late, On hold.

Important behaviour: the n8n server is on a free plan and can take up to 60 seconds to wake up. The first call may be slow. Flows must use a 2-minute timeout and a retry policy. Retrying PA2 is safe because counts are cumulative (a repeat returns 409 "already reported").

ERPNext employees (ID · name · role · workstation) for the mapping list:
HR-EMP-00001 Raj Sharma · Owner · –
HR-EMP-00002 Ravi Kumar · Supervisor · QC
HR-EMP-00003 Amit Singh · Artisan · Cutting
HR-EMP-00004 Sunil Yadav · Artisan · Cutting
HR-EMP-00005 Mohan Lal · Artisan · Assembly
HR-EMP-00006 Ramesh Patel · Artisan · Assembly
HR-EMP-00007 Vijay Verma · Artisan · Assembly
HR-EMP-00008 Ajay Gupta · Artisan · Finishing   ← use for testing: Finishing has ready jobs PO-JOB00004 (HK-01 ×30) and PO-JOB00011 (TR-02 ×50)
HR-EMP-00009 Raju Das · Artisan · Finishing
HR-EMP-00010 Sonu Khan · Artisan · Carving and Engraving
HR-EMP-00011 Manoj Joshi · Artisan · Sanding
HR-EMP-00012 Anil Mehta · Artisan · Sanding
HR-EMP-00013 Priya Rani · Artisan · Packing
HR-EMP-00014 Neha Jain · Accountant · –
We are 6 students with Microsoft accounts. In the demo each of us "plays" one employee: our real Microsoft email is mapped to an employee ID in the SharePoint Staff list. Map at least: one student → HR-EMP-00008 (artisan), one → HR-EMP-00002 (supervisor), one → HR-EMP-00001 (owner), one → HR-EMP-00014 (accountant).

=====================================================================
3. PHASES (guide me through each, in order)
=====================================================================
PHASE 0 – Environment
- Microsoft 365 account that has SharePoint + Power Apps. If our college tenant blocks it, guide me to the free Power Apps Developer Plan and tell me honestly whether SharePoint is included there or whether I need a Microsoft 365 Developer / trial tenant.
- Create an environment "Shivalik Dev" if allowed, and a SOLUTION "Shivalik Mobile" (publisher prefix "shiv"). Everything (app, flows, environment variables, connection references) must be created INSIDE this solution.
- Tell me which connectors are premium (HTTP is premium) and confirm the Developer Plan covers them.

PHASE 1 – SharePoint site and groups
- Create a Team site "Shivalik Workshop" (this also creates the Microsoft 365 group "Shivalik Workshop"). Add my 5 teammates as members.
- Inside the site create SharePoint groups: "Shivalik Office" (Edit) for owner/supervisor/accountant players and "Shivalik Artisans" (Read) for artisan players. Show me where Site permissions → Advanced permission settings is.
- Explain why artisans need no direct write access: the flows write to SharePoint with the flow owner's connection.

PHASE 2 – SharePoint lists (exact internal names; create columns with these names first, rename display names later if wanted)
List 1 "ShivStaff" (identity mapping):
  Title (single line) = full name · StaffEmail (single line, lower-case Microsoft email, indexed, enforce unique) · StaffUser (Person) · ERPEmployeeID (single line, e.g. HR-EMP-00008, required) · AppRole (Choice: Owner, Supervisor, Artisan, Accountant) · Workstation (Choice: Cutting, Sanding, Assembly, Finishing, Carving and Engraving, QC, Packing, Drying and Curing, None) · TelegramUserID (single line, optional) · Language (Choice: Hindi, English; default Hindi) · IsActive (Yes/No, default Yes).
  Permissions: break inheritance; Shivalik Office = Edit, Shivalik Artisans = no access.
List 2 "ShivProgressLog" (audit of every app submission):
  Title (single line) = job card · EntryType (Choice: Progress, Problem) · ERPEmployeeID · EmployeeName · SubmittedBy (Person) · QtyCumulative (Number, 0 decimals) · ProblemText (multiple lines, plain) · Result (Choice: Sending, Sent to supervisor, Refused, Error) · HttpStatus (Number) · ResponseMessage (multiple lines) · SubmittedAt (Date and time).
  Permissions: Shivalik Office = Read; Artisans = no access (flow writes).
List 3 "ShivAppSettings" (optional; only if you recommend it over environment variables) – otherwise skip.
Then fill ShivStaff with our real Microsoft emails mapped to the employee IDs above.

PHASE 3 – Solution environment variables + connection references
- Environment variables: shiv_BaseUrl (Text) = https://shivalik-n8n.onrender.com ; shiv_ApiKey (Text, value typed by me, never exported with value) ; shiv_SiteUrl (Text) = the SharePoint site URL ; shiv_TelegramBotUrl (Text) = https://t.me/bdtgrp_bot.
- Connection references for SharePoint and Office 365 Users.

PHASE 4 – Flows (each: trigger "Power Apps (V2)"; Run-only users → connections "provided by the flow owner")
Common first steps in every flow (write them out fully for me):
  1. Compose "UserEmail" = toLower(triggerOutputs()?['headers']?['x-ms-user-email'])   ← trusted identity
  2. SharePoint "Get items" from ShivStaff, Filter Query: StaffEmail eq '@{outputs('UserEmail')}' and IsActive eq 1 , Top Count 1
  3. Condition: length(body('Get_items')?['value']) is 0 → "Respond to a Power App or flow" with status "error", message "You are not registered. Ask the office to add you to ShivStaff." and STOP.
  4. Compose "EmpId" = first(body('Get_items')?['value'])?['ERPEmployeeID']
  5. HTTP POST to concat(parameters('shiv_BaseUrl'), '/webhook/<endpoint>') with headers x-api-key = shiv_ApiKey, Content-Type = application/json; Settings: timeout PT2M, retry policy exponential, count 2, interval PT10S. Configure "Configure run after" so error responses (4xx) still reach the respond step instead of failing the flow.
  6. Respond to Power Apps with TEXT outputs (Power Apps will ParseJSON them).
Flows:
- "PA1 Get my jobs": no inputs → POST mobile-jobs {"employee": EmpId} → outputs: status, message, employee_name, role, workstation (from ShivStaff), language (from ShivStaff), jobs_json (= string(body('HTTP')?['jobs'])).
- "PA2 Submit progress": inputs job_card (Text), qty (Number), problem (Text, optional, default empty) → create ShivProgressLog item (Result = Sending) → POST mobile-progress {"employee":EmpId,"job_card":..,"qty":..,"problem":..} → update the log item with Result (200 → Sent to supervisor; 400/403/404/409 → Refused; anything else → Error), HttpStatus, ResponseMessage → outputs: status, message, http_status.
- "PA3 Office view": no inputs → if AppRole not Owner/Supervisor/Accountant respond error → POST mobile-office → outputs: status, message, role, to_collect, orders_json, dues_json, approvals_json.
- (Optional) "PA4 Welcome new staff": SharePoint trigger "When an item is created" in ShivStaff → Outlook "Send an email (V2)" to StaffEmail with: link to the Power App, link https://t.me/bdtgrp_bot, and steps: open the bot, press Start, send the number it shows (Telegram user ID) to the office; office types it into ShivStaff.TelegramUserID AND into ERPNext Employee field "Telegram user ID" (ERPNext is updated by the office by hand; Power Automate does not write to ERPNext).
- (Optional) "PA5 Daily app usage summary": scheduled 18:00 → count today's ShivProgressLog rows by Result → email the owner.
For each flow give me: the full action list with names, every expression, a test with sample input and what success looks like in run history.

PHASE 5 – Power Apps canvas app "Shivalik Karigar App" (phone layout, inside the solution)
Data: add flows PA1, PA2, PA3, and the SharePoint list ShivProgressLog (office screen only), Office365Users (photo/name).
Theme: light, warm paper background #FAF7F2, primary teak #8A5A2B, success green #2F7D4F, danger #B3261E, big touch targets (min height 56), font size ≥ 16; every artisan label in Hindi + English ("मेरे काम / My jobs").
App.OnStart: call PA1 once (show a "Connecting… पहली बार 1 मिनट लग सकता है" spinner), store varMe (role, name, workstation, language) and collection colJobs using ParseJSON + ForAll with typed columns (Text(), Value()).
Screens (give full control tree + every property formula):
 1 scrHome – greeting with name and role; tiles depending on role: Artisan → My jobs, Report problem; Office roles → Orders, Money to collect, Approvals, Recent app reports. Tile "Telegram" → Launch(shiv_TelegramBotUrl).
 2 scrJobs – gallery of colJobs: item, operation, progress bar reported_qty/target_qty, status chip (Awaiting review = amber). Pull-to-refresh button re-calls PA1.
 3 scrJob – job details, buttons "Report progress / प्रगति बताएं" and "Problem / समस्या".
 4 scrUpdate – THE KEY SCREEN: question "अब तक कुल कितने पूरे हुए? / How many done IN TOTAL so far?"; quick buttons for 25%, 50%, 75%, 100% of target (rounded, only values > reported_qty) plus a number input; validation (must be > reported_qty and ≤ target); optional problem toggle + text; Submit calls PA2.Run(job_card, qty, If(tglProblem.Value, Trim(txtProblem.Text), "")) – problem must be "" when the toggle is off; disable the button while sending (avoid double taps).
 5 scrSent – big tick, message from the flow, "Supervisor will approve on Telegram / सुपरवाइज़र टेलीग्राम पर मंज़ूर करेंगे", back to jobs (re-call PA1).
 6 scrProblem – job picker + text → PA2.Run(job_card, 0, text).
 7 scrOrders (office) – from PA3 orders_json; colour by state (Late red, Waiting owner date amber, Confirmed green, On hold grey).
 8 scrMoney (office) – dues_json: invoice, customer, ₹ amount (Indian format), days, band chip, MSMED interest; total to_collect on top.
 9 scrApprovals (office) – approvals_json list + button "Approve in Telegram" → Launch(shiv_TelegramBotUrl). Explain on screen: approval is deliberately on Telegram (R4 audit trail).
10 scrLog (office) – recent ShivProgressLog items (sorted newest first, delegation-safe filter) showing Result and ResponseMessage.
Error handling: every flow call wrapped in IfError(...) with a friendly Notify; if status = "error" show the flow's message.

PHASE 6 – Share and secure
- Share the app with the Shivalik Workshop M365 group; flows: add run-only users; explain connections. Explain what a teammate sees on first launch (consent dialog).
- Data loss prevention: put HTTP, SharePoint, Office 365 Users in the same (Business) group if the environment has a DLP policy.

PHASE 7 – End-to-end test with Telegram (write this as a test table I fill in)
 T1 Unmapped Microsoft user opens app → "not registered" message, no crash.
 T2 Artisan (mapped to HR-EMP-00008) sees only Finishing jobs PO-JOB00004 and PO-JOB00011.
 T3 Artisan reports 25 on PO-JOB00011 → app shows "Sent to supervisor: 25/50"; ShivProgressLog row Result = Sent to supervisor; supervisor's Telegram (@bdtgrp_bot) receives "📱 Ajay Gupta reports 25/50 done (mobile app)" with Approve/Reject.
 T4 Report 25 again → 409 "Already reported 25", log row Result = Refused, nothing added.
 T5 Report 60 → blocked in app (or 400 from server).
 T6 Problem only ("no stain left") → supervisor gets ⚠️ Problem message on Telegram; problem text is NOT "Done".
 T7 Office user (owner) opens Approvals → PO-JOB00011 25/50 by Ajay Gupta is listed.
 T8 Supervisor taps ✅ Approve on Telegram → ERPNext Job Card PO-JOB00011 gets a time log of 25; app Approvals list no longer shows it after refresh.
 T9 Artisan opens app with n8n asleep → spinner, then jobs within ~60 s.
 T10 Accountant opens Money → total ₹10,040 and the two C01 invoices.
(Note for the demo: if nobody is mapped as supervisor in Telegram, n8n sends the supervisor message to the owner's Telegram.)

PHASE 8 – Evidence for the report
Tell me exactly which full-screen screenshots to take (no cropping): SharePoint site + groups page, ShivStaff list, ShivProgressLog with rows, each flow in the designer (full screen), one successful run of each flow (expanded), the solution with all components, the app in Studio (tree view + scrUpdate), the app on a phone (Home, My jobs, Report progress, Sent, Office screens), the Telegram approval on the supervisor's phone, the ERPNext job card time log after approval.
Then give me a 150-word plain explanation of "why SharePoint + Power Automate + n8n + Telegram" that I will rewrite in my own words for the report (our report has an AI-content limit).

Start with PHASE 0 now. First ask me: (1) do I have a college Microsoft 365 account or only a personal one, (2) can I open https://make.powerapps.com and https://<tenant>.sharepoint.com.
````

## Notes for the team (not for ChatGPT)
- The API key value is in `CREDENTIALS_PRIVATE.md` on Disha's laptop (row "API key for order + mobile endpoints"). Type it only into the Power Automate environment variable.
- The Telegram approval step needs whoever holds the owner/supervisor Telegram account (Disha's phone is the owner, E01). With `DEMO_ROLE_SWITCH=on`, send `/as supervisor` in the bot to act as the supervisor.
- After testing, reset demo data if needed: `python scripts/reset_demo.py` (ask Disha).
- Older, more detailed formula reference: `docs/POWERAPPS_BUILD_GUIDE.md`.
