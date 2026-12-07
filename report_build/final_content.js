// ===== Final (short) group report content – follows the professor's section list and the course rubric =====
// Assembled by make_final.py: helpers from build_report.js + this file + document export.
const body = [];
const add = (...x) => x.flat().forEach(y => {
  if (y && y.__tcap) { let i = body.length - 1; while (i >= 0 && !(body[i] instanceof Table)) i--; body.splice(i < 0 ? body.length : i, 0, y.__tcap); }
  else body.push(y);
});
const S1 = t => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)], spacing: { before: 360, after: 160 } }); // no forced page break
const S1P = t => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)], pageBreakBefore: true });
const bcr = s => pvB(s) / pvC(s);
const TB = T[1], TC = T[0], TO = T[2];
const L = n => `₹${f2(n)} lakh`;

// ---------- cover ----------
const coverBand = (text, size, color, fill, bold = true, after = 0) => new Paragraph({ alignment: AlignmentType.LEFT, shading: { type: ShadingType.CLEAR, color: 'auto', fill }, spacing: { after }, indent: { left: 200, right: 200 }, children: [new TextRun({ text, size, color, bold, font: FONT })] });
add(new Paragraph({ spacing: { before: 1200, after: 0 }, children: [] }),
  coverBand(' ', 20, 'FFFFFF', C.wood), coverBand('BUILDING DIGITAL TRANSFORMATION · GROUP REPORT · TOPIC 11', 20, 'F6EDE4', C.wood),
  coverBand('Digitizing Local Manufacturing through Cloud ERP Integration', 44, 'FFFFFF', C.wood),
  coverBand('Shivalik Woodcraft Works, Saharanpur', 26, 'F6EDE4', C.wood, false),
  coverBand(' ', 20, 'FFFFFF', C.wood, false, 500),
  P('MBA (Business Analytics), Trimester V · NMIMS · Faculty: Prof. Sumant Devasthali · December 2026', { align: AlignmentType.LEFT, after: 300 }),
  ...table(['Division / Group', 'Member', 'Roll no.', 'Role'], [
    ['Div __ / Group __', '', '', 'Project lead, ERPNext'], ['', '', '', 'Automation (n8n, Make.com)'], ['', '', '', 'Power Apps, SharePoint, Power Automate'],
    ['', '', '', 'Research and current-state analysis'], ['', '', '', 'Cost-benefit and roadmap'], ['', '', '', 'Demo video, presentation, documentation']], [2, 3, 1.5, 3.5]),
  P('_Hypothetical company with synthetic data (seed 20261119). Industry facts are from the cited sources. The prototype is live on cloud services._', { align: AlignmentType.LEFT, run: { size: 18, color: C.muted } }),
  PB(),
  new Paragraph({ children: [new TextRun({ text: 'Contents', bold: true, size: 32, color: C.wood })], spacing: { after: 200 } }),
  new TableOfContents('Contents', { hyperlink: true, headingStyleRange: '1-2' }));

// ---------- 1 Executive summary ----------
add(S1P('1. Executive summary'),
  P('**Shivalik Woodcraft Works** is a 14-person wooden home-décor workshop in Saharanpur (≈₹1.8 crore turnover). One distributor brings ~70% of revenue. Orders, stock and supplier promises live in notebooks and phone calls, so only **57.7%** of orders ship on time and in full, **31%** are delayed by material shortages nobody saw coming, and buyers take **~60 days** to pay.'),
  P('We built a **working cloud prototype**: **ERPNext** is the single record; **n8n** connects people to it; staff use a **Telegram** bot (Hindi/English, with an AI assistant) or a **Power Apps** app; **Make.com** sends the owner a 09:00 digest. Six design rules keep people in charge: the system checks and suggests, the owner and supervisor decide.'),
  ...table(['Result', 'Value (base case)'], [
    ['Annual benefit at full adoption', L(TB.B)], ['One-time cost / running cost per year', `${L(TB.O)} / ${L(TB.R)}`],
    ['3-year NPV at 12% · payback', `${L(TB.npv)} · ${TB.pay} months`], ['Cash released by faster collection (once)', L(TB.freed)],
    ['Prototype tests', '23/23 end-to-end checks pass; all automations live'], ['Demo video', '3 min 50 s (section 4.8)']], [3, 3]),
  tcap('Project at a glance'));

// ---------- 2 Introduction ----------
add(S1('2. Introduction'),
  H2('2.1 Background'),
  P('Saharanpur is India\'s best-known wood-carving cluster; wood is about a quarter of India\'s handicraft exports (₹8,525 crore of ₹33,123 crore in FY 2024-25) [1]. Three pressures now push its small units to digitize: **buyers** want reliable dates and proof of timber origin (EU Deforestation Regulation) [8]; **cash** is tight (delayed payments to MSMEs ≈ ₹7.34 lakh crore [4]; micro firms run ~127-day cash cycles [3]); and **costs** rose 20–30% in 2026 [12].'),
  H2('2.2 Objectives'),
  N('Audit the current order-to-cash process and quantify what it costs.'),
  N('Design a solution that fixes root causes and suits a 14-person firm.'),
  N('Build and test a working prototype on cloud tools.'),
  N('Justify it with a cost-benefit analysis and a phased roadmap.'),
  H2('2.3 Our research'),
  P('We did two rounds of desk research before designing anything (full reports in the project repository [17]):'),
  ...table(['Round', 'Context and sources', 'What we learned'], [
    ['1 · India and Saharanpur (2 Dec)', 'Indian MSME surveys (MoSPI, NITI Aayog, D&B), craft-economy studies, Saharanpur cluster studies and news, ERP-in-SME research', 'Units are informal and owner-run; middlemen control orders and timber [11]; few know about certification [10]; ERP projects fail when processes are not fixed first [6]'],
    ['2 · Global small manufacturers (5 Dec)', 'Make-to-order firms in Germany, Japan, China, Vietnam, Italy, US and India; World Bank, OECD, MIT and Gartner studies', 'Top pains: late payment, input inflation, owner overload, traceability demands. New systems fade without a champion (use fell 80% → 35% in a World Bank trial) [5]'],
    ['What NOT to automate', 'Failed or low-return technology at this size', 'RPA where APIs exist, blockchain traceability, ML forecasts without clean history, autonomous AI agents – so our AI only reads data and people decide']], [1.4, 2.4, 3]),
  tcap('Research done before the design'));

// ---------- 3 Current state ----------
add(S1('3. Current state analysis'),
  H2('3.1 Process audit (AS-IS)'),
  P('We mapped the order-to-cash process using BPM process-audit concepts [9]. Each step hands a problem to the next: a date promised from memory → a shortage at cutting → a rush purchase or late delivery → a deduction by the distributor → a late payment.'),
  ...fig('docs/images/diagrams/asis_tobe.png', 'Order to cash before (AS-IS) and after (TO-BE)'),
  ...table(['Pain point', 'Evidence (220 synthetic orders + case brief)', 'Root cause'], [
    ['Dates promised blindly', '31% of orders delayed by shortages; on-time in-full 57.7%', 'No material check; stock counted by eye'],
    ['Supplier delays found on the due date', 'Timber trader S01 late on 37% of orders (S02: 11%)', 'Dates agreed by phone, never recorded'],
    ['Owner is the bottleneck', '~12 hours a week on calls and paperwork', 'Every decision held in one head'],
    ['Disputed piece counts', 'Verbal counts; artisans earn ~₹270/day [2]', 'No record of approved work'],
    ['No proof of timber origin', '0% of lots traceable', 'No batch records'],
    ['Slow payment, tight cash', '~60 debtor days', 'No ageing, no reminders']], [1.8, 2.6, 2]),
  tcap('Pain points and root causes'),
  P('The case brief puts the cost of this way of working at about **₹13.1 lakh a year** (>7% of turnover).'),
  H2('3.2 Institutional voids'),
  P('Many problems are not the firm\'s fault: the institutions a large firm relies on are missing or weak for a micro unit. The solution has to fill these gaps itself.'),
  ...table(['Institutional void', 'Effect on Shivalik', 'How our solution fills it'], [
    ['No enforceable supplier commitments (informal traders, verbal dates)', 'Late timber discovered too late', 'Supplier confirms date on a signed link; reliability tracked per supplier (R2)'],
    ['Weak payment enforcement; buyer power; slow MSME dispute redress', '60 debtor days, cash gaps', 'Reminders at day 15/45; statements with MSMED Act interest [7]'],
    ['No affordable origin-certification for small units', 'Cannot prove legal timber to EU buyers', 'Lot passport per timber batch, QR labels, EUDR data pack (R3)'],
    ['Middlemen hold market information [11]', 'Weak bargaining, re-quoting on old prices', 'Status link for the distributor; cost-rise alert and profit per order'],
    ['No formal records of labour; low digital literacy', 'Pay disputes, artisans leave', 'Approved counts → piece-rate sheet; Hindi buttons, voice notes'],
    ['No IT staff or support market for micro firms', 'Systems fade after training', 'Cloud tools, no servers on site; a named champion; adoption watch']], [2.2, 1.8, 2.8]),
  tcap('Institutional voids and our response'));

// ---------- 4 Proposed solution ----------
add(S1('4. Proposed solution'),
  H2('4.1 Design rules'),
  ...table(['Rule', 'Meaning', 'Enforced by'], [
    ['R1', 'No delivery date before a material and capacity check', 'Orders stay draft until checked; earlier dates are refused'],
    ['R2', 'Supplier dates confirmed in writing; late → backup offered', 'Signed supplier form; Switch / Keep buttons'],
    ['R3', 'Every timber lot traceable', 'Batch = lot passport; dispatch lists lots'],
    ['R4', 'Artisans report; supervisor approves before posting', 'Counts wait for Approve; wages only on approved work'],
    ['R5', 'The system suggests; the owner decides', 'Dates, switches, reminders need an owner tap'],
    ['R6', 'Cheap consumables stay on a manual two-bin system', 'Deliberately not in the ERP']], [0.6, 3, 3]),
  tcap('Design rules'),
  H2('4.2 Architecture'),
  ...fig('docs/images/diagrams/architecture.png', 'Architecture: people, channels, automation and system of record'),
  P('ERPNext is the only record. Only n8n talks to ERPNext, so every rule is enforced in one place. Each user gets the channel that suits them: an API and status link for the distributor, a no-login link for suppliers, Telegram or Power Apps for staff, a dashboard and digest for the owner.'),
  H2('4.3 Tools and technologies'),
  ...table(['Layer', 'Chosen tool', 'Why (alternatives scored)'], [
    ['System of record', 'ERPNext v16 (Frappe Cloud)', 'Open source, priced per site not per user, full manufacturing module. Score 4.60 vs Odoo 3.85, SAP B1 2.90, Tally 3.05'],
    ['Integration', 'n8n (self-hosted, Render)', 'Code inside flows, no per-run fee. Score 4.70 vs Power Automate 3.15, Make 3.55, Zapier 2.85'],
    ['Staff channel', 'Telegram bot @bdtgrp_bot', 'Free, no install, buttons in Hindi. Score 4.60 vs WhatsApp API 3.25'],
    ['Microsoft channel', 'Power Apps + Power Automate + SharePoint', 'Low-code app with Microsoft sign-in (trusted identity); SharePoint holds staff mapping and audit log'],
    ['Scheduler', 'Make.com', 'Second integration platform for the 09:00 digest; free tier'],
    ['AI assistant', 'Google Gemini (in n8n, via a small Vercel relay)', 'Answers questions and voice notes in Hindi/English from live ERPNext data; read-only. Relay needed because Google blocks the server’s region'],
    ['Not used', 'RPA (UiPath), blockchain', 'All our systems have APIs, so RPA adds cost without value; blockchain adds no trust a lot passport cannot']], [1.3, 1.9, 3.6]),
  tcap('Tools and justification (weighted scores: cost 30%, fit 25%, integration 20%, ease 15%, scale 10%) [18]'),
  H2('4.4 What the system does'),
  P('The automation runs as **6 modules**. In n8n these are 25 small workflows, because each web page or scheduled check is its own workflow (most have only 2–3 steps); the full list is in Appendix A.'),
  ...table(['Module', 'What it does', 'Rule'], [
    ['1 Order promise', 'Order → material + capacity check → suggested date → owner confirms', 'R1, R5'],
    ['2 Supplier confirmation', 'Phone link per purchase order; late → backup supplier offered', 'R2'],
    ['3 Shop floor', 'Artisans report counts (Telegram / Power Apps); supervisor approves', 'R4'],
    ['4 Traceability', 'Lot passport, QR labels, dispatch notice, EUDR pack', 'R3'],
    ['5 Money', 'Reminders, MSMED statements, cost alert, profit per order, cash forecast, wages', 'R5'],
    ['6 Owner view + AI', 'Dashboard, 09:00 digest, scorecard, adoption watch, AI assistant', 'R5']], [1.6, 4.3, 0.7]),
  tcap('The six modules'),
  ...fig('docs/images/n8n_full/_workflow_list.png', 'n8n: the live workflows', 6.27, 3.4),
  H2('4.5 One order, start to finish'),
  P('The story below follows one real order through the live prototype: distributor C01 orders **50 trays (TR-02) and 30 key holders (HK-01)** worth ₹42,100.'),
  H3('Step 1 · The order arrives and gets an honest date (Module 1, R1, R5)'),
  P('The distributor\'s order reaches n8n, which creates a **draft** order in ERPNext and checks every material. Boards, handles and cartons are short, so the earliest safe date is 12 December. The owner gets this on Telegram and confirms with one tap; only then does the distributor see a date.'),
  ...fig('docs/images/report_crops/shivN1orderIntake.png', 'n8n: order intake (receive → validate → draft order + material check → ask owner → reply)', 6.27, 2),
  ...fig('docs/images/erpnext/erp_02_sales_order.png', 'ERPNext: the sales order with promise status, material check result, suggested date and owner\'s decision', 6.27, 3.9),
  H3('Step 2 · Shortages are bought, and suppliers confirm in writing (Module 2, R2)'),
  P('Each purchase order gets a signed phone link. Timber trader S01 confirmed a date **after** the need date, so n8n alerted the owner with backup supplier S02 (₹4,400, two days). The owner tapped “Switch”; the new purchase order records why.'),
  ...fig('docs/images/report_crops/shivN2supplierSubmit.png', 'n8n: supplier confirms → late or short? → owner alert with backup', 4.8, 1.5),
  ...fig('docs/images/erpnext/erp_08_purchase_order.png', 'ERPNext: purchase order to S02 with confirmation status, need date and the owner\'s reason', 6.27, 3.9),
  H3('Step 3 · Timber arrives with a passport (Module 4, R3)'),
  P('At receipt the timber is checked for moisture (8–12%) and becomes a batch with a **lot passport**: species, origin, transit pass, harvest plot GPS and moisture at three points. This is the data EU buyers will ask for under the EUDR.'),
  ...fig('docs/images/erpnext/erp_16_quality_inspection_section.png', 'ERPNext: moisture inspection on receipt (10.5% – accepted)', 6.27, 3.6),
  ...fig('docs/images/erpnext/erp_05_batch_passport_section.png', 'ERPNext: timber batch with its lot passport', 6.27, 3.9),
  H3('Step 4 · The shop floor reports, the supervisor approves (Module 3, R4)'),
  P('ERPNext turns the order into work orders with one job card per step. Artisans open their jobs on Telegram (or Power Apps) and tap how many pieces are done **in total**. The supervisor gets Approve / Reject; only on Approve is the time log posted, against the artisan, which also drives piece-rate pay.'),
  ...fig('docs/images/erpnext/erp_15_work_order.png', 'ERPNext: work order for 50 trays, linked to the sales order', 6.27, 3.9),
  ...fig('docs/images/report_crops/tg_artisan_supervisor.png', 'Telegram (real screenshots): the artisan sees the Finishing jobs and taps a total; the supervisor approves and ERPNext posts 25/50', 5.2, 5.4),
  ...fig('docs/images/erpnext/erp_06_job_card_section.png', 'ERPNext: job card time logs, posted only after approval and linked to the artisan', 6.27, 3.9),
  P('Office staff and artisans with Microsoft accounts can do the same in the **Shivalik Karigar App** (Power Apps). They sign in with Microsoft; a **SharePoint** list maps each account to an ERPNext employee and a second list logs every submission; **Power Automate** calls n8n, and the supervisor still approves on Telegram [16].'),
  ...fig('docs/images/report_crops/shivPA2mobileProgress.png', 'n8n: the Power Apps bridge (Power Automate → n8n → ERPNext + Telegram)', 4.8, 1.5),
  ...placeholder('Power Apps on a phone: Home, My jobs, Report progress, Office view', 'Phone screenshots of the published app, 3–4 side by side', 3.4),
  ...placeholder('SharePoint lists (ShivStaff mapping, ShivProgressLog) and Power Automate flow “PA2 Submit progress” with a successful run', 'Full-screen screenshots', 3.2),
  H3('Step 5 · The owner sees everything without phone calls (Module 6)'),
  P('At 09:00 Make.com triggers a digest on Telegram. The owner\'s dashboard shows every order, the shop floor, the bottleneck and money to collect. The owner can also simply **ask** the bot in Hindi or English; the AI assistant reads live ERPNext data and answers, but cannot change anything.'),
  ...fig('docs/images/report_crops/shivN5ownerDigest.png', 'n8n: owner digest, triggered by Make.com at 09:00', 4.2, 1.4),
  ...fig('docs/images/report_crops/dashboard_top.png', 'Owner dashboard (live web page)', 4.2, 4.2),
  ...fig('docs/images/report_crops/tg_ai.png', 'Telegram (real screenshot): the AI assistant answers from live ERPNext data', 3.2, 3.2),
  H3('Step 6 · Getting paid and planning cash (Module 5)'),
  P('After dispatch the invoice is tracked: reminders go out at day 15 and day 45 (after owner approval), and the buyer\'s statement shows interest owed under the MSMED Act. The 13-week cash forecast warns that, on booked business alone, cash runs short in about two months.'),
  ...fig('docs/images/report_crops/tg_owner_money.png', 'Telegram (real screenshots): owner menu, money to collect, 13-week cash forecast', 5.2, 5.4),
  ...fig('docs/images/report_crops/shivP1receivables.png', 'n8n: daily check of invoices at day 15 / 45 → owner approves the reminder', 4.2, 1.4),
  H2('4.6 Cost-benefit analysis'),
  P('Benefits are taken from the pain points, risk-weighted and ramped up over three years (60% / 90% / 100% in the base case). Costs include an implementation partner, devices, hosting and support. All figures in ₹ lakh.'),
  ...table(['Benefit per year at full adoption', 'Conservative', 'Base', 'Optimistic'],
    [...E.ben.map(b => [b.label, ...b.vals.map(f2)]), ['**Total**', ...[0, 1, 2].map(s => `**${f2(T[s].B)}**`)]], [3.2, 1, 1, 1], { right: [1, 2, 3], boldRows: [E.ben.length] }),
  tcap('Annual benefits by scenario (₹ lakh)'),
  ...table(['Cost', 'Conservative', 'Base', 'Optimistic'], [
    ...E.one.map(c => [`One-time: ${c.label}`, ...c.vals.map(f2)]), ['**One-time total**', ...[0, 1, 2].map(s => `**${f2(T[s].O)}**`)],
    ...E.run.map(c => [`Yearly: ${c.label}`, ...c.vals.map(f2)]), ['**Yearly total**', ...[0, 1, 2].map(s => `**${f2(T[s].R)}**`)]], [3.2, 1, 1, 1],
    { right: [1, 2, 3], boldRows: [E.one.length, E.one.length + E.run.length + 1] }),
  tcap('Costs by scenario (₹ lakh)'),
  ...table(['Result (3 years, 12% discount)', 'Conservative', 'Base', 'Optimistic'], [
    ['NPV (₹ lakh)', ...[0, 1, 2].map(s => f2(T[s].npv))], ['Payback', ...[0, 1, 2].map(s => !T[s].pay || T[s].pay > 36 ? '> 36 months' : `${T[s].pay} months`)],
    ['Benefit-cost ratio', ...[0, 1, 2].map(s => f2(bcr(s)))], ['Cash released once (₹ lakh)', ...[0, 1, 2].map(s => f2(T[s].freed))]], [3.2, 1, 1, 1], { right: [1, 2, 3] }),
  tcap('Investment results'),
  ...fig('docs/images/charts/cumulative.png', 'Cumulative net benefit over 3 years', 6.27, 3.2),
  P(`**Reading:** the base case pays back in ${TB.pay} months. The conservative case loses money (NPV ${L(TC.npv)}) only when adoption is slow **and** running costs are high – so adoption, not software, decides the return.`),
  H2('4.7 Implementation roadmap'),
  ...fig('docs/images/charts/roadmap.png', 'Phased rollout over about 20 weeks', 6.27, 3),
  ...table(['Phase', 'Weeks', 'Deliverables', 'Exit test'], [
    ['0 Rules', '1–2', 'R1–R6 agreed, champion named', 'Owner and supervisor sign off'],
    ['1 Records', '3–6', 'Items, BOMs (yield study), suppliers, opening stock, lot passports', 'Stock count matches ≥ 90%'],
    ['2 Orders and buying', '7–9', 'Modules 1–2; owner on Telegram', 'Every order dated after the check'],
    ['3 Shop floor', '10–13', 'Module 3, dashboard, Power Apps', '80% of artisans report daily'],
    ['4 Money', '14–16', 'Module 5', 'Debtor days falling towards 45'],
    ['5 Export', '17–20', 'EUDR pack, dispatch notices, GST e-invoice once registered', 'Exporter accepts the pack'],
    ['6 Sustain', 'ongoing', 'Monthly scorecard review, adoption watch', 'Targets held 3 months']], [1.2, 0.7, 3, 1.8]),
  tcap('Roadmap'),
  H2('4.8 Demonstration'),
  P('The 3 min 50 s video follows one order from intake to payment on the live system: order check → owner confirms on Telegram → late supplier switched → artisan reports, supervisor approves → dashboard, cash forecast, statement → lot passport → AI assistant → results.'),
  ...table(['Demo video', 'Link'], [['Shivalik_Demo_Video.mp4 (3:50, 1080p)', 'YouTube / Drive link: ____________________']], [3, 3.6]),
  ...table(['Test', 'Result'], [
    ['Full demo order end to end from a clean reset (9 steps)', '23/23 pass'], ['Order intake: wrong key, bad data, valid, repeat, changed repeat, status', '6/6 as designed'],
    ['Owner confirmed a real order on Telegram; late supplier switched to backup', 'Pass'], ['Owner digest via Make.com at 09:00', 'Pass'],
    ['Live web pages (dashboard, cash, wages, statement, passport, labels, scorecard, supplier form, costing)', '9/9 pass'],
    ['AI assistant: 5 questions by owner, supervisor, artisan (development copy + live bot)', 'All answers match ERPNext']], [4.6, 2]),
  tcap('Tests performed'));

// ---------- 5 Implementation strategy ----------
add(S1('5. Implementation strategy'),
  H2('5.1 Deployment and integration steps'),
  N('Agree the six rules with owner and supervisor; name the supervisor as champion.', 'num2'),
  N('Set up ERPNext: company, items, BOMs after a two-week yield study, suppliers, opening stock count on a weekend.', 'num2'),
  N('Connect n8n to ERPNext with an API key; register staff on Telegram (Telegram ID stored on the employee).', 'num2'),
  N('Switch on modules in roadmap order; run paper and system side by side for two weeks only.', 'num2'),
  N('Add the Power Apps channel for office staff; map Microsoft accounts in SharePoint.', 'num2'),
  N('Move n8n to a paid server (≈₹600/month) and review the scorecard monthly.', 'num2'),
  H2('5.2 Overcoming hurdles for every stakeholder'),
  ...table(['Stakeholder', 'Hurdle', 'How the solution overcomes it'], [
    ['Owner', 'No time; distrusts systems that decide for him', 'One tap on Telegram; the system only suggests (R5); 09:00 digest and dashboard'],
    ['Supervisor', 'Extra work; blamed for wrong counts', 'Approve/Reject buttons; named champion with adoption alerts'],
    ['Artisans', 'Low literacy; fear of surveillance; pay disputes', 'Hindi buttons and voice notes; no time tracking; approved counts = transparent pay'],
    ['Accountant', 'Retyping; chasing payments', 'Invoice from dispatch; reminders and statements ready to send'],
    ['Suppliers', 'Will not install apps or log in', 'One signed phone link, no login'],
    ['Distributor', 'Unreliable dates', 'Dates only after a check; status link'],
    ['EU buyer / exporter', 'Needs legal-origin proof', 'Lot passport and EUDR data pack'],
    ['Technical', 'Unreliable internet, free-tier limits, no IT staff', 'Cloud tools, phone hotspot and paper fallback, small paid server, documented setup']], [1.3, 2.3, 3.2]),
  tcap('Stakeholder hurdles'),
  H2('5.3 Evolving regulatory requirements'),
  ...table(['Regulation', 'Requirement', 'How it is changing', 'Our response'], [
    ['EU Deforestation Regulation (EU 2023/1115, amended 2025/2650) [8]', 'Proof of legal, deforestation-free wood with plot GPS', 'Postponed twice; large operators from 30 Dec 2026, small from 30 Jun 2027', 'Lot passport with plot GPS; EUDR pack (CSV + GeoJSON) per dispatch'],
    ['MSMED Act 2006 s.15–16; Income Tax s.43B(h) [7]', 'Buyers must pay within 45 days or owe interest', 'Since FY 2023-24 late payments are not tax-deductible for the buyer', 'Day-15/45 reminders; statements show interest owed'],
    ['GST and e-invoicing [13]', 'E-invoice above ₹5 crore turnover', 'Threshold keeps falling', 'India Compliance app installed; switch on when needed'],
    ['DPDP Act 2023 and Rules 2025 [14]', 'Consent and purpose limits for personal data', 'Rules phased in over 18 months from Nov 2025', 'Minimal staff data; AI on a paid key in production; written notice to staff'],
    ['Code on Wages 2019 [15]', 'Piece rates may not fall below minimum wage', 'In force since Nov 2025', 'Piece-rate sheet shows earnings for checking'],
    ['UP timber transit rules', 'Transit pass or exemption per lot', 'Paper-based today', 'Pass number stored on each lot']], [1.7, 1.6, 1.6, 1.9], { size: 16 }),
  tcap('Regulatory requirements'),
  H2('5.4 Main risks'),
  ...table(['Risk', 'Mitigation'], [
    ['Use fades after the first month', 'Champion, adoption watch, pay tied to approved reports, monthly scorecard'],
    ['Wrong BOM yields → wrong dates and costs', 'Yield study; profit-per-order flags gaps over 10%'],
    ['Free hosting sleeps or runs out of memory', 'Paid server before go-live'],
    ['AI gives a wrong answer', 'AI is read-only; every number links back to ERPNext; decisions stay with people']], [2.4, 4.2]),
  tcap('Risks'));

// ---------- 6 Expected outcomes ----------
add(S1('6. Expected outcomes'),
  ...table(['KPI', 'Before', 'Target', 'Prototype (Dec 2026)'], [
    ['Time to confirm a delivery date', '1–2 days', 'Same day', '1 minute'], ['Orders promised after a material check', '0%', '100%', '100%'],
    ['Supplier dates confirmed in writing', '0%', '100%', '100%'], ['Artisan report → approval', 'End of day, verbal', '< 4 hours', '17 minutes'],
    ['Timber lots traceable', '0%', '100%', '100%'], ['Debtor days', '60', '45', 'Reminders live'],
    ['On-time in-full dispatch', '57.7%', '85%', 'After go-live'], ['Owner hours on calls/paperwork', '12 h/week', '4 h/week', 'After go-live']], [2.6, 1.4, 1.2, 1.6]),
  tcap('Before / target / prototype (measured live on the scorecard page)'),
  B('**Business:** fewer deductions and a safer distributor relationship; ₹7.4 lakh cash released once; margins protected when input costs rise.'),
  B('**People:** artisans paid transparently for approved work; owner freed from routine calls.'),
  B('**Market:** timber-origin records keep EU-bound orders possible after the EUDR deadlines.'));

// ---------- 7 Conclusion ----------
add(S1('7. Conclusion and recommendations'),
  P('A 14-person workshop does not need a big ERP project. It needs a few clear rules, one record of truth, and automation only where hand-offs keep failing. Our prototype does this with ERPNext, n8n, Telegram, Power Platform and Make.com for under ₹1 lakh a year in running costs, while every decision stays with a person. The return depends on adoption, not software.'),
  N('Roll out in roadmap order: rules → records → automation.', 'num4'),
  N('Make the supervisor the champion and review the scorecard monthly for six months.', 'num4'),
  N('Keep artisans on Telegram; use Power Apps where Microsoft 365 is already paid for.', 'num4'),
  N('Prepare EUDR lot data with the exporter now.', 'num4'),
  N('Move to paid hosting and a paid AI key before real use.', 'num4'));

// ---------- 8 References ----------
const REFS = [
  'EPCH (2025). Handicraft export data FY 2024-25 (via TenNews). https://tennews.in/?p=540968',
  'IHD and Crafts Council of India (2026). Economics of Indian craft. https://garlandmag.com/indias-craft-economy-gets-its-first-credible-data/',
  'D&B / UGRO Capital (2026). MSME Sampark Report, 4th edition. https://www.dnb.co.in/files/reports/MSME-Sampark-Report-4-2026.pdf',
  'Storyboard18 / GAME–FISME–C2FO (2024). Delayed payments to MSMEs fall to ₹7.34 lakh crore. https://www.storyboard18.com',
  'World Bank (2023). Challenges with digital technology adoption by SMEs – a case study. https://blogs.worldbank.org/en/allaboutfinance/challenges-with-digital-technology-adoption-by-smes--a-case-stud',
  'Christofi, M. et al. (2013). Process review before ERP. Journal of Systems and Information Technology. https://dx.doi.org/10.1108/JSIT-06-2013-0021',
  'Government of India. MSMED Act 2006, sections 15–16; Income Tax Act section 43B(h).',
  'European Union. Regulation (EU) 2023/1115 on deforestation-free products, as amended by Regulation (EU) 2025/2650. https://eur-lex.europa.eu/eli/reg/2025/2650/oj/eng',
  'Kelkar, S.A. (2021). Business Process Management: A Concise Study. PHI Learning (course textbook).',
  'Mishra et al. (2022). Awareness of certification among Saharanpur wood-craft units. Indian Forester. https://indianforester.co.in/index.php/indianforester/article/view/166559',
  'Bansal, S. (2014). Middlemen in the Saharanpur wood-carving industry. Journal of Commerce and Trade, 9(1).',
  'ETV Bharat (2026). Saharanpur\'s wood-carving industry battles falling exports and rising costs. https://www.etvbharat.com',
  'CBIC / GST Council. E-invoicing applicability notifications. https://einvoice1.gst.gov.in',
  'Government of India. Digital Personal Data Protection Act 2023 and DPDP Rules 2025. https://www.meity.gov.in',
  'Government of India. Code on Wages 2019. https://labour.gov.in',
  'Johannessen, C. and Davenport, T. When low-code/no-code development works – and when it doesn\'t. Harvard Business Review (course reading).',
  'Project repository: code, workflows, tests, research reports and demo video. https://github.com/Dhruvin2801/BDT',
  'Frappe ERPNext documentation; n8n documentation; Microsoft Power Apps documentation; Telegram Bot API; Google Gemini API documentation.'];
add(S1('8. References'), ...REFS.map(r => new Paragraph({ numbering: { reference: 'refs', level: 0 }, spacing: { after: 60, line: 260 }, children: [new TextRun({ text: r, size: 18 })] })));

// ---------- Appendices ----------
const WFS = [
  ['1 Order promise', 'N1 Distributor order intake', 'Webhook (POST)'], ['', 'N1 Order status', 'Webhook (GET)'],
  ['2 Supplier confirmation', 'N2 Send supplier links', 'Every 5 min'], ['', 'N2 Supplier page', 'Signed link'], ['', 'N2 Supplier submit', 'Form post'],
  ['3 Shop floor', 'Telegram bot router (N3 progress + approvals, N6 AI assistant)', 'Telegram'], ['', 'PA1 Mobile: my jobs', 'Power Automate'], ['', 'PA2 Mobile: submit progress', 'Power Automate'], ['', 'PA3 Mobile: office view', 'Power Automate'],
  ['4 Traceability and dispatch', 'N4 Dispatch links', 'Every 5 min'], ['', 'N4 Dispatch notice page', 'Signed link'], ['', 'R3 Lot passport', 'Signed link / QR'], ['', 'R3 Lot QR labels', 'Signed link'], ['', 'P2a EUDR data pack', 'Signed link'],
  ['5 Money', 'P1a Receivables reminders', 'Daily'], ['', 'P1a Buyer statement (MSMED)', 'Signed link'], ['', 'P1b Cost-rise alert', 'Hourly'], ['', 'P1b Profit per order', 'Signed link'], ['', 'P3a 13-week cash forecast', 'Signed link'], ['', 'P3b Piece-rate wages', 'Signed link'],
  ['6 Owner visibility', 'N5 Owner morning digest', 'Make.com 09:00'], ['', 'Owner dashboard', 'Signed link'], ['', 'P3c Before/after scorecard', 'Signed link'], ['', 'P2b Adoption watch', 'Daily'],
  ['Technical', 'Keep server awake', 'Every 10 min']];
add(S1P('Appendix A. n8n workflows by module'),
  ...table(['Module', 'Workflow', 'Trigger'], WFS, [1.8, 3.4, 1.4], { size: 16 }),
  tcap('All 25 n8n workflows'),
  ...fig('docs/images/report_crops/shivTelegramRouter.png', 'Telegram bot router: one webhook handles every role, approvals and the AI assistant', 3.6, 1.2),
  ...fig('docs/images/n8n_full/_code_node_open.png', 'Inside a code step: shared helpers call the ERPNext REST API', 6.27, 3.6));
add(S1P('Appendix B. ERPNext screens'),
  ...fig('docs/images/erpnext/erp_19_item_tr02.png', 'Item TR-02 (large handled tray)', 6.27, 3.9),
  ...fig('docs/images/erpnext/erp_04_bom_tr02.png', 'Bill of materials TR-02 with seven operations on workstations', 6.27, 3.9),
  ...fig('docs/images/erpnext/erp_08_purchase_order.png', 'Purchase order to backup supplier S02 with confirmation fields and the owner\'s reason', 6.27, 3.9),
  ...fig('docs/images/erpnext/erp_17_purchase_receipt.png', 'Purchase receipt from S02 (timber received into a batch)', 6.27, 3.9),
  ...fig('docs/images/erpnext/erp_21_supplier_list.png', 'Suppliers S01–S06', 6.27, 3.9),
  ...fig('docs/images/erpnext/erp_10_workstation_section.png', 'Workstation Assembly: labour ₹35 + power and tools ₹5 = ₹40 an hour', 6.27, 3.9),
  ...fig('docs/images/erpnext/erp_11_employee_section.png', 'Employee with Telegram ID, bot role and workstation (trusted identity)', 6.27, 3.9),
  ...fig('docs/images/erpnext/erp_12_sales_invoice_section.png', 'Overdue sales invoice with reminder stage', 6.27, 3.9),
  ...fig('docs/images/erpnext/erp_13_stock_projected.png', 'Stock Projected Qty report', 6.27, 3.9));
add(S1P('Appendix C. Web pages'),
  ...fig('docs/images/pages/supplier_form.png', 'Supplier confirmation form (signed link, no login)', 3.2, 5.5),
  ...fig('docs/images/pages/buyer_statement.png', 'Buyer statement with MSMED Act interest', 3.2, 5.5),
  ...fig('docs/images/pages/lot_qr_labels.png', 'Printable QR labels for timber lots', 6.27, 4.5),
  ...fig('docs/images/pages/scorecard.png', 'Live before/after scorecard', 3.2, 6),
  ...fig('docs/images/pages/wages.png', 'Piece-rate wage sheet (approved work only)', 3.2, 6));
add(S1P('Appendix D. Power Platform and Make.com screens'),
  ...placeholder('SharePoint site “Shivalik Workshop”: groups and permissions', 'Full-screen screenshot', 2.6),
  ...placeholder('SharePoint list ShivStaff (Microsoft account → ERPNext employee mapping)', 'Full-screen screenshot', 2.6),
  ...placeholder('SharePoint list ShivProgressLog with rows', 'Full-screen screenshot', 2.6),
  ...placeholder('Power Automate PA1 “Get my jobs” – designer view', 'Full-screen screenshot', 2.6),
  ...placeholder('Power Automate PA2 “Submit progress” – successful run', 'Full-screen screenshot', 2.6),
  ...placeholder('Power Automate PA3 “Office view” – designer view', 'Full-screen screenshot', 2.6),
  ...placeholder('Power Apps Studio – tree view and the “Report progress” screen', 'Full-screen screenshot', 2.6),
  ...placeholder('Power Apps on a phone – office screens (orders, money, approvals)', 'Phone screenshots side by side', 2.6),
  ...placeholder('Make.com scenario “Owner morning digest (09:00)” with run history', 'make.com → Scenarios → Shivalik N5', 2.6));
add(S1P('Appendix E. AI usage declaration'),
  P('_To be completed by the team: tools used (e.g. ChatGPT, Claude, Gemini), what each was used for, how outputs were checked, and the share of AI-generated text (limit 19%). The project log in the repository (docs/AI_USAGE_LOG.md) lists the AI-assisted technical work._'),
  P('The AI assistant inside the prototype (Google Gemini) is part of the solution, not of the report writing.'));
