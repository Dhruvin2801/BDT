# Lovable fallback – Shivalik Karigar App (web version of the Power Apps app)

Use this only if Power Apps cannot be used. It builds the same 8 screens as `docs/powerapps_mockup.html`, calling the same live endpoints.

## How to use it (free plan = 5 credits a day, so do it in this order)
1. lovable.dev → sign in → **Create**. Paste the **Master prompt** below in one go (1 credit). Wait for it to finish.
2. Open the preview. Go to **Settings** in the app, paste the API key from Disha, choose employee HR-EMP-00005. Check My jobs loads (first call can take up to 60 s).
3. Fix only what is wrong, one follow-up prompt at a time (section "Follow-up prompts"). Each costs a credit; never ask for several unrelated changes in one message.
4. Publish (top right) → copy the `*.lovable.app` link → open it on a phone → *Add to Home screen*.
5. Before relying on it: the endpoints already allow browser calls (CORS checked 5 Dec 2026).

Note for the report: the API key sits in the browser's local storage. Acceptable for a class demo, not for real use; the Power Apps version keeps it server-side in Power Automate.

---

## Master prompt (paste everything between the lines)

---
Build a mobile-first web app called **"Shivalik Karigar"** for Shivalik Woodcraft Works, a 14-person handmade wooden home-décor workshop in Saharanpur, India. It has two parts: **artisans** report how many pieces of a job they have finished, and the **office** (owner, supervisor, accountant) sees orders, money owed and reports waiting for approval. It must feel like a calm, premium native phone app, light mode only.

### Users and language
- Artisans: low literacy, use cheap Android phones, read Hindi better than English. Every artisan label and button shows **Hindi + English** (e.g. "मेरे काम · My jobs"). Big touch targets (min 52 px), body text 16 px, numbers large.
- Office users: comfortable with English.

### Backend (no database, no auth service – do NOT add Supabase)
All data comes from three HTTPS POST endpoints. Base URL: `https://shivalik-n8n.onrender.com/webhook/`
Headers on every call: `Content-Type: application/json` and `x-api-key: <key from Settings>`.
1. `mobile-jobs` body `{"employee":"<employeeId>"}` →
   `{"status":"ok","message":"1 open job(s) for Mohan Lal","employee":"HR-EMP-00005","employee_name":"Mohan Lal","role":"Artisan","jobs":[{"job_card":"PO-JOB00010","operation":"Assemble - fit hardware","workstation":"Assembly","item":"TR-02","target_qty":50,"reported_qty":25,"review_status":"Approved","work_order":"MFG-WO-2026-00009"}]}`
   `review_status` is "" (not started), "Awaiting review" or "Approved" or "Rejected".
2. `mobile-progress` body `{"employee":"<id>","job_card":"PO-JOB00010","qty":38,"problem":""}` →
   `{"status":"ok","message":"Sent to supervisor: 38/50","job_card":"PO-JOB00010","reported_qty":38,"review_status":"Awaiting review"}`
   `qty` is the cumulative TOTAL done so far, not today's count. `qty` 0 with a non-empty `problem` sends only the problem.
3. `mobile-office` body `{"employee":"<id>"}` (roles Owner/Supervisor/Accountant only) →
   `{"status":"ok","employee_name":"Raj Sharma","role":"Owner","orders":[{"order":"SAL-ORD-2026-00004","customer":"C01","value":42100,"delivered_pct":0,"date":"2026-12-12","state":"Confirmed","note":""}],"dues":[{"invoice":"SINV-26-00004","customer":"C01","amount":3240,"days":50,"band":"45+","interest":7,"reminder":""}],"to_collect":10040,"approvals":[{"job_card":"PO-JOB00010","operation":"Assemble - fit hardware","item":"TR-02","target_qty":50,"reported_qty":38,"reported_by":"Mohan Lal"}]}`
   `state` is one of "Confirmed", "Waiting owner date", "On hold", "Late". `band` is "0-15", "15-45" or "45+".
Errors return HTTP 400/401/403/404/409 with `{"status":"error","message":"..."}` – always show `message` to the user as-is in a red toast. The server sleeps when idle: the first call can take up to 60 seconds, so use a 90-second timeout and a friendly loading state ("Waking up the workshop server… / सर्वर चालू हो रहा है"), plus a Retry button on failure.
Create one small API module (`api.ts`) with typed functions `getJobs`, `submitProgress`, `getOffice`; use TanStack Query for loading/error/refetch.

### Settings screen (first run)
- Fields: API key (password field), Employee (select with presets: "HR-EMP-00005 · Mohan Lal · Artisan", "HR-EMP-00002 · Ravi Kumar · Supervisor", "HR-EMP-00001 · Raj Sharma · Owner", plus free text). Save to localStorage. Button "Test connection" calls mobile-jobs and shows the returned name and role.
- After saving, route by role: Artisan → Home; Owner/Supervisor/Accountant → Office. A small gear icon on every screen header returns to Settings.

### Artisan screens
1. **Home** – header "मेरा काम · My work"; greeting card with initials avatar (teak circle) "Namaste, {name}" and "{workstation} · {today's date}"; three stat tiles: Open jobs (count), Pieces left (sum target−reported), Approved (sum reported where Approved, green); "Next job" card (first job) with product icon, name, operation, progress bar; primary button "Open my jobs · मेरे काम खोलें"; bottom tab bar Home / My jobs.
2. **My jobs** – segmented control "Open · n" / "Done today"; list of job cards: product icon on a soft teak square, item name (map TR-02 → "Serving tray, large", HK-01 → "Wall hook rail", other codes → the code), operation with Hindi below, status pill (Approved green / With supervisor amber / Not started grey / Rejected red), progress bar, "25 / 50 done". Note at bottom: "Jobs appear when the step before them is finished." Empty state: illustration + "अभी कोई काम नहीं · No open jobs right now". Pull-to-refresh.
3. **Job details** – back link; title = item name, subtitle = job card id; a large circular progress ring "25 / 50 approved"; details card (Step, हिंदी step, Work order, Workstation); primary "Report progress · काम दर्ज करें"; secondary "Report a problem · समस्या".
4. **Report progress** (most important) – title "How many are done?" subtitle "अब तक कुल कितने पूरे हुए?"; item card "Already approved: 25 of 50 · tap the TOTAL now"; 2×2 grid of big number buttons = 25%, 50%, 75% and 100% of target (rounded up), hiding any value ≤ already reported; label under each ("¼ of the order", "½", "¾", "All · सब"); selected button gets a green border and soft green fill; optional textarea "Problem? (optional)"; optional "Add photo" (file input with camera capture, preview thumbnail; photo is not uploaded – just show "Photo will be sent on Telegram" hint); sticky bottom primary button "Send 38 / 50 to supervisor · सुपरवाइज़र को भेजें", disabled until a number is picked or a problem typed; confirm sheet before sending.
5. **Sent** – big green check in a soft green circle, "38 / 50", item + operation; "What happens next" vertical timeline: ✓ You reported 38 (green) → 2 Ravi Kumar checks it, supervisor approves on Telegram (amber) → 3 Saved in ERPNext, you get a message (grey); button "Done · back to my jobs" (refetch jobs).

### Office screens (bottom tabs: Orders · Money · Approvals)
6. **Orders** – header "Orders" with "{name} · {role}"; tiles Open / Need date (amber) / Late (red if >0); order cards with a 3 px left stripe coloured by state, order id, customer, value in rupees, progress bar "made %", due date, state pill.
7. **Money to collect** – big total "₹10,040"; stacked ageing bar (0-15 green, 15-45 amber, 45+ red) with legend amounts; invoice cards sorted by days desc: invoice id, customer, amount, "50 days" pill (red if band 45+), "MSMED interest so far +₹7" in red when interest > 0; footnote "Buyers must pay within 45 days under the MSMED Act. Reminders are approved by the owner on Telegram."
8. **Approvals** – cards: initials avatar, reporter name, "operation · item", amber progress bar, "Reports 38 / 50", pill Waiting; empty state "Nothing waiting"; primary button "Approve on Telegram" linking to https://t.me/bdtgrp_bot. No approve button inside the app (approval happens on Telegram on purpose).

### Visual design (follow exactly)
- Light mode only. Background `#F7F5F2` (warm paper), cards white with 1 px border `#E7E3DC`, radius 16, no heavy shadows (max `0 1px 2px rgba(0,0,0,.04)`).
- Colours: primary green `#1F6F4A` (buttons, approved, progress), soft green `#E6F2EC`; teak `#9A5B2E` (brand, avatars) with soft `#F6EDE4`; amber `#B7680C` / `#FCF1E2` (waiting); red `#B43A2E` / `#FBE9E6` (late, 45+ days); text `#1C1B19`, muted `#6F6B64`.
- Fonts: Inter for Latin, Noto Sans Devanagari for Hindi (Google Fonts). Large titles 26 px semibold with tight letter-spacing; tabular numbers for all figures.
- Product icons: simple flat SVGs of a wooden tray and a hook rail in teak tones (draw them inline).
- Layout max-width 430 px centred, iOS-style large title headers, sticky bottom tab bar with icons (lucide), safe-area padding.
- Rupee format Indian style (₹42,100; ₹1,25,000). Dates like "Sat 12 Dec".
- Micro-interactions: 150 ms press scale on cards/buttons, skeleton loaders while fetching, toast for success/error. Respect reduced motion.

### Must NOT
- No login/auth, no database, no Supabase, no mock data at runtime (only use the API; you may show skeletons while loading).
- Never let the user edit prices, approve reports or change dates.
- Do not show the API key anywhere after saving (mask it).
---

## Follow-up prompts (one per message, only if needed)
1. "The first API call times out. Make the timeout 90 seconds and show the 'Waking up the workshop server' message with a Retry button."
2. "On Report progress, hide number buttons that are less than or equal to reported_qty, and keep the Send button disabled until a number is chosen or a problem is typed."
3. "Use exactly the colours and fonts in the design section; remove any dark mode and any gradients."
4. "When the API returns status 'error', show the message field in a red toast and keep the user on the same screen."
5. "Add an app icon and manifest so 'Add to Home screen' shows 'Shivalik Karigar' with a teak tray icon."
6. "Make every artisan label bilingual Hindi · English as in the original prompt."

## Test checklist (same as the Power Apps one)
- Settings → Test connection shows Mohan Lal · Artisan.
- My jobs shows PO-JOB00010; send a higher number → "Sent to supervisor"; the supervisor's Telegram receives Approve / Reject.
- Same number again → red toast "Already reported…".
- Switch employee to HR-EMP-00001 → Office shows SAL-ORD-2026-00004 and ₹10,040 with the 50-day invoice in red.
