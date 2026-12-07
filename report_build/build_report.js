// Builds the Shivalik digital-transformation report as a Word document.
// Data: econ.json + sizes.json (from make_data.py). Images: ../docs/images. Output: ../reports/Shivalik_BDT_Report.docx
const fs = require('fs'), path = require('path');
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, Table, TableRow, TableCell, WidthType, ShadingType,
  BorderStyle, ImageRun, Header, Footer, PageNumber, TableOfContents, LevelFormat, PageBreak, VerticalAlign, TableLayoutType,
} = require('docx');

const ROOT = path.resolve(__dirname, '..');
const E = JSON.parse(fs.readFileSync(path.join(__dirname, 'econ.json'), 'utf8'));
const SIZES = JSON.parse(fs.readFileSync(path.join(__dirname, 'sizes.json'), 'utf8'));
const C = { wood: '5A321A', teak: '9A5B2E', teakSoft: 'F6EDE4', green: '1F6F4A', greenSoft: 'E6F2EC', amber: 'B7680C', amberSoft: 'FCF1E2',
  red: 'B43A2E', redSoft: 'FBE9E6', ink: '1C1B19', muted: '6F6B64', line: 'D9D3C9', paper: 'F7F5F2', blue: '2F6DB5', blueSoft: 'EAF2FB' };
const FONT = 'Calibri', CW = 9026; // content width in DXA (A4, 1" margins)
const f2 = x => (Math.round(x * 100) / 100).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const pct = x => `${Math.round(x * 1000) / 10}%`;

// ---------- text helpers: **bold** and _italic_ inside strings ----------
function runs(text, opt = {}) {
  const out = []; const re = /(\*\*[^*]+\*\*|_[^_]+_)/g; let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), ...opt }));
    const t = m[0]; out.push(new TextRun({ text: t.startsWith('**') ? t.slice(2, -2) : t.slice(1, -1), bold: t.startsWith('**') || opt.bold, italics: t.startsWith('_') || opt.italics, ...opt.color ? { color: opt.color } : {}, size: opt.size }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), ...opt }));
  return out;
}
const P = (text, o = {}) => new Paragraph({ children: runs(text, o.run || {}), alignment: o.align || AlignmentType.JUSTIFIED, spacing: { after: o.after ?? 120, line: 288 }, ...(o.keepNext ? { keepNext: true } : {}) });
const H1 = t => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)], pageBreakBefore: true });
const H2 = t => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const H3 = t => new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun(t)] });
const B = (t, lvl = 0) => new Paragraph({ numbering: { reference: 'bul', level: lvl }, children: runs(t), spacing: { after: 60, line: 276 } });
const N = (t, ref = 'num') => new Paragraph({ numbering: { reference: ref, level: 0 }, children: runs(t), spacing: { after: 60, line: 276 } });
const PB = () => new Paragraph({ children: [new PageBreak()] });
const spacer = (after = 120) => new Paragraph({ children: [], spacing: { after } });

// ---------- tables ----------
const border = { style: BorderStyle.SINGLE, size: 4, color: C.line };
const borders = { top: border, bottom: border, left: border, right: border };
function table(headers, rows, widths, o = {}) {
  const total = widths.reduce((a, b) => a + b, 0); const w = widths.map(x => Math.round(x / total * CW));
  w[w.length - 1] += CW - w.reduce((a, b) => a + b, 0);
  const cell = (t, i, head, shade, bold) => new TableCell({
    width: { size: w[i], type: WidthType.DXA }, borders, verticalAlign: VerticalAlign.CENTER,
    shading: { type: ShadingType.CLEAR, color: 'auto', fill: head ? (o.headFill || C.green) : shade || 'FFFFFF' },
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    children: String(t).split('\n').map(line => new Paragraph({ alignment: (o.right || []).includes(i) && !head ? AlignmentType.RIGHT : AlignmentType.LEFT, spacing: { after: 0, line: 252 },
      children: runs(line, { size: o.size || 18, bold: head || bold, color: head ? 'FFFFFF' : undefined }) })),
  });
  const trs = [new TableRow({ tableHeader: true, cantSplit: true, children: headers.map((h, i) => cell(h, i, true)) })];
  rows.forEach((r, ri) => {
    const bold = o.boldRows && o.boldRows.includes(ri);
    const shade = (o.rowFill && o.rowFill(r, ri)) || (bold ? C.teakSoft : ri % 2 ? C.paper : null);
    trs.push(new TableRow({ cantSplit: true, children: r.map((t, i) => cell(t, i, false, shade, bold)) }));
  });
  return [new Table({ width: { size: CW, type: WidthType.DXA }, columnWidths: w, layout: TableLayoutType.FIXED, rows: trs }), spacer(160)];
}
function callout(title, lines, kind = 'green') {
  const fill = { green: C.greenSoft, amber: C.amberSoft, teak: C.teakSoft, blue: C.blueSoft, red: C.redSoft }[kind];
  const bar = { green: C.green, amber: C.amber, teak: C.teak, blue: C.blue, red: C.red }[kind];
  return [new Table({ width: { size: CW, type: WidthType.DXA }, columnWidths: [CW], rows: [new TableRow({ cantSplit: true, children: [new TableCell({
    width: { size: CW, type: WidthType.DXA }, shading: { type: ShadingType.CLEAR, color: 'auto', fill },
    borders: { top: { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' }, bottom: { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' }, right: { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' }, left: { style: BorderStyle.SINGLE, size: 24, color: bar } },
    margins: { top: 120, bottom: 120, left: 200, right: 200 },
    children: [new Paragraph({ spacing: { after: 80 }, children: [new TextRun({ text: title, bold: true, color: bar, size: 22 })] }),
      ...lines.map(l => new Paragraph({ spacing: { after: 60, line: 276 }, children: runs(l, { size: 20 }) }))] })] })] }), spacer(160)];
}
// ---------- figures ----------
let figNo = 0, tabNo = 0;
const cap = t => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 60, after: 200 }, children: [new TextRun({ text: `Figure ${++figNo}. `, bold: true, size: 18, color: C.teak }), new TextRun({ text: t, size: 18, color: C.muted, italics: true })] });
const tcap = t => ({ __tcap: new Paragraph({ keepNext: true, spacing: { before: 120, after: 80 }, children: [new TextRun({ text: `Table ${++tabNo}. `, bold: true, size: 18, color: C.teak }), new TextRun({ text: t, size: 18, color: C.muted, italics: true })] }) });
function fig(rel, caption, maxW = 6.27, maxH = 8.4) {
  const p = path.join(ROOT, rel); const [pw, ph] = SIZES[rel] || [1600, 900];
  let w = maxW, h = w * ph / pw; if (h > maxH) { h = maxH; w = h * pw / ph; }
  return [new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 0 },
    children: [new ImageRun({ type: 'png', data: fs.readFileSync(p), transformation: { width: Math.round(w * 96), height: Math.round(h * 96) },
      altText: { title: caption, description: caption, name: path.basename(rel) } })] }), cap(caption)];
}
function placeholder(caption, how, h = 2.6) {
  return [new Table({ width: { size: CW, type: WidthType.DXA }, columnWidths: [CW], rows: [new TableRow({ height: { value: Math.round(h * 1440), rule: 'atLeast' }, cantSplit: true, children: [new TableCell({
    width: { size: CW, type: WidthType.DXA }, verticalAlign: VerticalAlign.CENTER, shading: { type: ShadingType.CLEAR, color: 'auto', fill: C.paper },
    borders: { top: { style: BorderStyle.DASHED, size: 8, color: C.teak }, bottom: { style: BorderStyle.DASHED, size: 8, color: C.teak }, left: { style: BorderStyle.DASHED, size: 8, color: C.teak }, right: { style: BorderStyle.DASHED, size: 8, color: C.teak } },
    children: [new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 80 }, children: [new TextRun({ text: 'SCREENSHOT TO INSERT', bold: true, color: C.teak, size: 22 })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 }, children: [new TextRun({ text: how, size: 18, color: C.muted })] })] })] })] }), cap(caption)];
}

// weighted score row computed from the score rows above it (placeholder replaced in matrix())
const wrow = (w, n) => ({ __w: w, n });
function matrix(headers, rows, widths, o) {
  const score = rows.filter(r => Array.isArray(r)); const wr = rows.find(r => !Array.isArray(r));
  const tot = [...Array(wr.n)].map((_, j) => score.reduce((a, r, i) => a + Number(r[j + 1]) * wr.__w[i] / 100, 0));
  return table(headers, [...score, ['**Weighted score**', ...tot.map(x => `**${x.toFixed(2)}**`)]], widths, o);
}
// ---------- economics helpers ----------
const T = E.tot, IN = Object.fromEntries(E.inputs.map(i => [i.key, i]));
const bv = k => IN[k].vals[1];
const fmtIn = k => { const i = IN[k], v = i.vals[1]; return i.unit.startsWith('%') || i.unit === 'share of timber' ? pct(v) : v.toLocaleString('en-IN'); };
const expr = f => f.replace(/[a-z_][a-z0-9_]*/gi, k => IN[k] ? fmtIn(k) : k).replace(/\*/g, ' × ').replace(/\//g, ' ÷ ').replace(/-/g, ' − ');
const df = [1, 1 / 1.12, 1 / 1.12 ** 2, 1 / 1.12 ** 3];
const pvB = s => T[s].B * T[s].ramp.reduce((a, r, i) => a + r * df[i + 1], 0);
const pvC = s => T[s].O + T[s].R * (df[1] + df[2] + df[3]);

// =====================================================================================
const body = [];
const add = (...x) => x.flat().forEach(y => {
  if (y && y.__tcap) { let i = body.length - 1; while (i >= 0 && !(body[i] instanceof Table)) i--; body.splice(i < 0 ? body.length : i, 0, y.__tcap); }
  else body.push(y);
});

// ---------- cover ----------
const coverBand = (text, size, color, fill, bold = true, after = 0) => new Paragraph({ alignment: AlignmentType.LEFT, shading: { type: ShadingType.CLEAR, color: 'auto', fill }, spacing: { after }, indent: { left: 200, right: 200 }, children: [new TextRun({ text, size, color, bold, font: FONT })] });
add(new Paragraph({ spacing: { before: 1400, after: 0 }, children: [] }),
  coverBand(' ', 20, 'FFFFFF', C.wood), coverBand('BUILDING DIGITAL TRANSFORMATION · TOPIC 11', 20, 'F6EDE4', C.wood),
  coverBand('Digitizing Local Manufacturing through Cloud ERP Integration', 44, 'FFFFFF', C.wood),
  coverBand('Shivalik Woodcraft Works, Saharanpur – ERPNext + n8n + Telegram + Power Platform', 24, 'F6EDE4', C.wood, false),
  coverBand(' ', 20, 'FFFFFF', C.wood, false, 600),
  new Paragraph({ spacing: { after: 120 }, children: [new TextRun({ text: 'Group report', size: 28, bold: true, color: C.teak })] }),
  P('MBA (Business Analytics), Trimester V · NMIMS · Faculty: Prof. Sumant Devasthali', { align: AlignmentType.LEFT }),
  P('Submission: December 2026 · Prototype live and tested end to end (updated 7 December 2026)', { align: AlignmentType.LEFT, after: 300 }),
  ...table(['Division / Group', 'Member', 'Roll no.', 'Role in the project'], [
    ['Div __ / Group __', '', '', 'Project lead / ERP'], ['', '', '', 'Integration (n8n, Make)'], ['', '', '', 'Power Platform (Power Apps, Power Automate)'],
    ['', '', '', 'Research and current-state analysis'], ['', '', '', 'Cost-benefit and roadmap'], ['', '', '', 'Demo, presentation, documentation']], [2, 3, 1.5, 3.5]),
  P('_The company, people and figures in the case are synthetic (seed 20261119). Industry statistics are from cited public sources._', { align: AlignmentType.LEFT, run: { size: 18, color: C.muted } }),
  PB());
// ---------- TOC ----------
add(new Paragraph({ children: [new TextRun({ text: 'Contents', bold: true, size: 32, color: C.wood })], spacing: { after: 200 } }),
  new TableOfContents('Contents', { hyperlink: true, headingStyleRange: '1-2' }),
  P('_Right-click the table and choose “Update field” if page numbers are missing._', { run: { size: 16, color: C.muted } }));

// ---------- 1 Executive summary ----------
add(H1('1. Executive summary'),
  P(`Shivalik Woodcraft Works is a 14-person maker of handcrafted wooden home décor in Saharanpur, Uttar Pradesh, with a turnover of about ₹1.8 crore. Its orders, stock and supplier promises live in notebooks and phone calls. As a result, delivery dates are promised from memory, timber shortages are discovered at the cutting table, supplier delays surface on the due date, piece counts are disputed, timber origin cannot be proven, and buyers take about 60 days to pay. Its main distributor (about 70% of revenue) now demands on-time delivery and timber traceability.`),
  P(`We designed and built a **working cloud-ERP prototype** that addresses these problems end to end. **ERPNext** on Frappe Cloud is the single record for orders, stock, bills of materials, production and invoices. **n8n** runs 25 automations between people and the ERP. People use the tools they already have: a **Telegram** bot in Hindi and English, signed web links that need no login, and a **Power Apps** phone app built on the Microsoft Power Platform. **Make.com** triggers the owner's 09:00 digest.`),
  ...callout('What the prototype does', [
    '**Orders:** no date is promised until the system has checked material and workshop capacity; the owner confirms on Telegram (rules R1, R5).',
    '**Suppliers:** each purchase order gets a phone link to confirm its date; a late supplier triggers an alert with a backup supplier and price (R2).',
    '**Shop floor:** artisans report cumulative counts by tapping buttons; nothing is posted until the supervisor approves, and only approved work is paid at piece rates (R4).',
    '**Traceability:** every timber lot has a passport and QR label; dispatches list their lots and produce an EU deforestation-regulation (EUDR) data pack (R3).',
    '**Money:** day-15 and day-45 payment reminders with MSMED Act interest, a cost-rise alert, profit per order and a 13-week cash forecast (R5).',
    '**Sustainability of use:** a named champion, an adoption watch and a live before/after scorecard.']),
  ...callout('Business case (base case)', [
    `Annual benefit at full adoption **₹${f2(T[1].B)} lakh**; one-time cost **₹${f2(T[1].O)} lakh**; running cost **₹${f2(T[1].R)} lakh a year**.`,
    `3-year NPV at 12% **₹${f2(T[1].npv)} lakh**; payback **${T[1].pay} months**; one-time cash released from faster collection **₹${f2(T[1].freed)} lakh**.`,
    `The conservative case (NPV ₹${f2(T[0].npv)} lakh) shows that slow adoption and high running costs, not the software, decide whether the investment pays.`], 'teak'),
  P('The prototype was tested end to end (23 of 23 checks on the demo order) and every automation is live. The report covers the current state, the solution and its tools, the cost-benefit analysis, a phased roadmap, the implementation strategy and expected outcomes.'));

// ---------- 2 Introduction ----------
add(H1('2. Introduction'),
  H2('2.1 Background'),
  P('Wood is about a quarter of India\'s handicraft exports: ₹8,524.74 crore of ₹33,123 crore in FY 2024-25, of which ₹2,591 crore went to the European Union (EPCH). Saharanpur is India\'s best-known wood-carving cluster. The sector runs on small family units with few formal records: the IHD–Crafts Council survey of 4,659 craft units found average earnings of about ₹270 a day, and most units depend on intermediaries for orders and raw material.'),
  P('Three forces now push these units to digitize. **Buyers** want reliable dates and proof of where the timber came from: the EU Deforestation Regulation applies to large EU operators from 30 December 2026 and to micro and small ones from 30 June 2027. **Cash** is tight: Indian micro firms run cash cycles of about 127 days and delayed payments to MSMEs were estimated at ₹7.34 lakh crore in March 2024. **Costs** are rising: Saharanpur tool and material costs rose 20–30% and packaging about 50% in 2026.'),
  H2('2.2 Objectives'),
  N('Analyse the current state of a typical Saharanpur wood-décor workshop and quantify what the present way of working costs.'),
  N('Design a digital-transformation solution that fixes root causes, keeps people in charge of decisions and suits a 14-person firm.'),
  N('Build and test a working prototype on cloud tools (ERPNext, n8n, Telegram, Power Platform, Make.com).'),
  N('Evaluate the economics with a defensible cost-benefit model and propose a phased rollout.'),
  H2('2.3 Scope and method'),
  P('**In scope:** orders, purchasing, supplier confirmation, production tracking, quality at receipt, timber traceability, dispatch, invoicing, receivables, costing, cash planning, piece-rate wages, adoption monitoring. **Out of scope:** payroll accounting, GST e-filing (the demo company is not GST-registered), e-commerce.'),
  P('**Method:** (1) desk research in two rounds – Indian MSME and Saharanpur evidence, then a global cross-industry review of small-manufacturer problems; (2) AS-IS process mapping and a baseline from 220 synthetic historical orders; (3) design rules derived from root causes; (4) iterative build and testing on the live cloud stack; (5) a cost-benefit model with three scenarios and sensitivity analysis.'));

// ---------- 3 Current state ----------
add(H1('3. Current state analysis'),
  H2('3.1 The workshop today'),
  ...table(['Aspect', 'Current state'], [
    ['Company', 'Shivalik Woodcraft Works (hypothetical), Saharanpur; micro enterprise, about ₹1.8 crore turnover'],
    ['People', '14: owner Raj Sharma, supervisor Ravi Kumar, 11 artisans, accountant Neha Jain'],
    ['Products', '10 SKUs of wooden décor (trays, key holders, hook rails, boxes, engraved nameplates); make-to-order'],
    ['Customers', 'Distributors and an exporter; distributor C01 ≈ 70% of revenue'],
    ['Suppliers', 'S01–S06: two timber traders, hardware, frame components, packaging, finishes'],
    ['Systems', 'Notebooks, WhatsApp and phone calls; invoices typed by the accountant days after dispatch'],
    ['Workstations', 'Cutting, sanding, assembly, carving, finishing, drying (waiting time), QC, packing']], [1.3, 4.5]),
  tcap('Case profile'),
  H2('3.2 AS-IS order-to-cash process'),
  ...fig('docs/images/diagrams/asis_tobe.png', 'Order to cash before (AS-IS) and after (TO-BE)'),
  P('The left lane shows today\'s process. Each step hands a problem to the next one: a date promised from memory becomes a shortage at cutting, which becomes a rush purchase or a late delivery, which becomes a deduction by the distributor and a late payment.'),
  H2('3.3 Pain points and root causes'),
  ...table(['Pain point', 'Evidence', 'Root cause'], [
    ['Dates promised without a material check', '31% of 220 historical orders delayed by material shortage; on-time in-full only 57.7%', 'No bill-of-materials explosion; stock counted by eye'],
    ['Supplier delays found on the due date', 'Primary timber trader S01 late on 37% of POs vs 11% for S02', 'Dates agreed by phone, never recorded'],
    ['Owner is the bottleneck', 'About 12 hours a week on calls and paperwork', 'All decisions held in one head'],
    ['Disputed piece counts, artisans leaving', 'Craft earnings ≈ ₹270/day; verbal counts', 'No record of approved work'],
    ['No proof of timber origin', '0% of lots traceable; EU buyers need lot data from 30 Dec 2026', 'No batch records'],
    ['Late payment, tight cash', 'About 60 debtor days; micro-firm cash cycle ≈ 127 days', 'No ageing or reminders; buyer power'],
    ['Margins eaten by input inflation', 'Tools and materials +20–30%, packaging +50% in 2026', 'Quotes built on stale prices'],
    ['New systems fade after training', 'World Bank RCT: use fell from 80% to 35% in 18 months', 'No named owner of the system']], [2, 2.6, 2]),
  tcap('Pain points, evidence and root causes'),
  H2('3.4 Baseline KPIs'),
  ...table(['KPI', 'Baseline', 'Source'], [
    ['On-time, in-full dispatch', '57.7% (all orders); 53.1% for distributor C01', 'Measured on 220 synthetic orders'],
    ['Orders delayed by material shortage', '31.4%', 'Measured'], ['Time to confirm a delivery date', '1–2 days', 'Case brief'],
    ['Stock accuracy vs physical count', 'About 70%', 'Case brief'], ['Owner hours a week on calls and paperwork', '12', 'Case brief'],
    ['Invoice raised after dispatch', '3–5 days', 'Case brief'], ['Debtor days', '60', 'Case brief'], ['Timber lots traceable', '0%', 'Case brief']], [2.4, 2.2, 2]),
  tcap('Baseline KPIs'),
  H2('3.5 What the problem costs'),
  P('The case brief estimates the current way of working costs about **₹13.1 lakh a year**, more than 7% of turnover: margin at risk if the distributor moves 30% of its volume (₹6.05 lakh), owner time (₹2.00 lakh), timber wastage (₹1.89 lakh), late-delivery deductions (₹1.70 lakh), interest on cash locked in receivables (₹0.89 lakh), emergency buying (₹0.29 lakh) and idle artisans (₹0.28 lakh). We treat this as an upper bound; section 7 risk-weights it.'),
  H2('3.6 What research says matters most'),
  P('Our global review of small make-to-order manufacturers (Germany, Japan, China, Vietnam, Italy, the US and India) ranks the pains as: (1) late payment and long cash cycles, (2) input-cost inflation eating margins, (3) labour shortage and owner time, (4) trade and export shocks, (5) buyer traceability demands, (6) late delivery, (7) paperwork and (8) systems that people stop using. It also shows what **not** to automate at this size: screen-scraping robots where APIs exist, computer vision on carved pieces, machine-learning forecasts before there is clean history, blockchain traceability (TradeLens shut down in 2023; about 3% of blockchain supply-chain pilots reached scale), and autonomous AI agents (MIT found about 95% of generative-AI pilots showed no profit impact).'),
  ...fig('docs/images/diagrams/problem_map.png', 'Research problems mapped to the features we built and the design rule each enforces', 6.27));

// ---------- 4 Proposed solution ----------
add(H1('4. Proposed solution'),
  H2('4.1 Design rules'),
  P('Before choosing software we agreed six rules. Each rule answers a root cause and is enforced in the system, not left to discipline.'),
  ...table(['Rule', 'What it means', 'How the system enforces it'], [
    ['R1', 'No delivery date before the material and capacity check', 'Orders stay in draft; the owner\'s /date command refuses dates earlier than the check allows'],
    ['R2', 'Supplier dates confirmed in writing; late → alert with backup', 'Signed supplier form; Switch / Keep buttons with the backup supplier\'s price'],
    ['R3', 'Every timber lot traceable from receipt to dispatch', 'Batch = lot passport with origin, transit pass, moisture; dispatch lists lots; EUDR pack'],
    ['R4', 'Artisans report, supervisor approves before posting', 'Counts wait in "Awaiting review"; time logs post only on Approve; wages only on approved work'],
    ['R5', 'The system suggests, the owner decides', 'Dates, supplier switches, payment reminders and holds need an owner tap'],
    ['R6', 'Cheap consumables stay on a manual two-bin system', 'Screws and sandpaper deliberately left out of the ERP']], [0.6, 2.6, 3.2]),
  tcap('Design rules'),
  H2('4.2 Architecture'),
  ...fig('docs/images/diagrams/architecture.png', 'Architecture: people, channels, automation layer and system of record'),
  P('ERPNext is the only system of record. n8n is the only component that talks to ERPNext, using an API token held in its environment variables; workflow files and the code repository contain no secrets. Each channel is matched to its user: the distributor uses an API and a status link, suppliers a signed no-login form, staff a Telegram bot or the Power Apps app, and the owner a dashboard and a daily digest triggered by Make.com.'),
  H2('4.3 Tools and technologies'),
  P('Each layer was chosen with a weighted scoring matrix (team judgement, 1 = poor, 5 = best). Weights reflect what matters most to a micro enterprise: cost first, then fit and integration.'),
  ...matrix(['Criterion (weight)', 'ERPNext', 'Odoo Community', 'Tally Prime', 'Excel + WhatsApp', 'SAP Business One'], [
    ['Cost (30%)', '5', '4', '4', '5', '1'], ['Fit for make-to-order manufacturing (25%)', '5', '4', '2', '1', '4'],
    ['Integration / API (20%)', '5', '4', '2', '1', '4'], ['Ease of use (15%)', '3', '3', '5', '4', '2'], ['Scalability (10%)', '4', '4', '2', '1', '5'],
    wrow([30,25,20,15,10], 5)], [2.6, 1, 1.1, 1, 1.1, 1.1], { boldRows: [5], right: [1, 2, 3, 4, 5] }),
  tcap('ERP selection matrix'),
  ...matrix(['Criterion (weight)', 'n8n', 'Make.com', 'Zapier', 'Power Automate'], [
    ['Cost at our volume (30%)', '5', '4', '2', '3'], ['Flexibility – code inside flows (25%)', '5', '3', '2', '3'], ['ERPNext connectivity (20%)', '5', '4', '4', '3'],
    ['Ease for non-programmers (15%)', '3', '4', '5', '4'], ['Hosting control / data residency (10%)', '5', '2', '2', '3'],
    wrow([30,25,20,15,10], 4)], [2.8, 1, 1, 1, 1.2], { boldRows: [5], right: [1, 2, 3, 4] }),
  tcap('Integration platform selection matrix (Make.com and Power Automate are still used for the roles they fit best)'),
  ...matrix(['Criterion (weight)', 'Telegram bot', 'WhatsApp Business API', 'Power Apps', 'ERPNext mobile web'], [
    ['Cost per user (30%)', '5', '3', '2', '5'], ['Usable by low-literacy artisans (25%)', '5', '5', '3', '1'], ['Set-up effort (20%)', '5', '2', '3', '4'],
    ['Buttons and rich interaction (15%)', '5', '4', '5', '3'], ['Fits the course\'s Power Platform requirement (10%)', '1', '1', '5', '1'],
    wrow([30,25,20,15,10], 4)], [2.8, 1, 1.3, 1, 1.2], { boldRows: [5], right: [1, 2, 3, 4] }),
  tcap('Front-end selection matrix'),
  ...table(['Tool', 'Role', 'Why'], [
    ['ERPNext v16 + India Compliance (Frappe Cloud)', 'Orders, stock, BOMs, job cards, quality, invoices', 'Open source, priced per site not per user, full manufacturing module, GST app'],
    ['n8n 2.42.7 (Render) + Supabase Postgres', '25 workflows; n8n\'s own data in Postgres', 'Visual + code, self-hostable, no per-run fee; pinned version fits a 512 MB server'],
    ['Telegram bot @bdtgrp_bot', 'Phone interface for every role', 'Free, no install, inline buttons, Hindi + English'],
    ['Power Apps + Power Automate', 'Artisan and office phone app', 'Microsoft low-code layer; free Developer Plan for the prototype'],
    ['Make.com', '09:00 trigger for the owner digest', 'Second integration platform; free tier covers ≈30 runs a month'],
    ['Python, draw.io', 'Data loading, tests, cost model; diagrams', 'Repeatable, documented, version-controlled']], [2.2, 2.2, 2.6]),
  tcap('Tools used and why'),
  H2('4.4 TO-BE process'),
  ...fig('docs/images/diagrams/order_flow.png', 'TO-BE order-to-cash flow across people and systems (swimlanes)'),
  N('The distributor posts an order; it becomes a draft sales order with no date (N1).', 'num2'),
  N('n8n explodes the BOMs, checks stock and workstation load and suggests the earliest safe date (R1).', 'num2'),
  N('The owner confirms or changes the date on Telegram; the distributor\'s status link shows it only then (R5).', 'num2'),
  N('Shortages become purchase orders; suppliers confirm dates on a signed phone form (N2, R2).', 'num2'),
  N('A late or short supplier triggers an owner alert with the backup supplier; Switch creates a draft purchase order.', 'num2'),
  N('Timber arrives with a moisture inspection and becomes a batch with a lot passport (R3).', 'num2'),
  N('Work orders create job cards; artisans report cumulative counts; the supervisor approves; piece-rate pay follows approved work (R4).', 'num2'),
  N('Dispatch creates a notice listing the timber lots and an EUDR pack for export buyers.', 'num2'),
  N('The invoice is raised the same day; day-15 and day-45 reminders are proposed to the owner with MSMED interest.', 'num2'),
  N('Every morning the owner gets a digest; the dashboard, cash forecast and scorecard are live all day.', 'num2'));

// 4.5 features
add(H2('4.5 Features in detail'),
  ...table(['ID', 'Feature', 'Problem solved', 'Status'], [
    ['N1', 'Order intake API: validation, duplicate and conflict handling, draft order, material + capacity check, suggested date, owner confirmation, status link', 'Dates from memory', 'Live; 6/6 tests'],
    ['N2', 'Supplier confirmation form; late/short alert with backup; Switch creates draft PO', 'Late supplier found too late', 'Live; tested'],
    ['N3', 'Artisan progress on Telegram (Hindi/English, cumulative counts, photo proof, problems); supervisor approval posts time logs with the artisan', 'Invisible WIP, disputed counts', 'Live'],
    ['N4', 'Dispatch notice with timber lots and invoice', 'What was sent, from which timber', 'Built'],
    ['N5', 'Owner digest at 09:00 (via Make.com) incl. cash low point', 'Owner bottleneck', 'Live'],
    ['DASH', 'Owner dashboard: orders, shop floor, bottleneck, supplier reliability, money, cash, usage', 'No single view', 'Live'],
    ['R3', 'Timber lot passport (QR) and printable QR labels', 'Origin unknown', 'Live'],
    ['P1a', 'Receivables: day-15/45 reminders approved by the owner; buyer statement with MSMED s.16 interest', 'Late payment', 'Live'],
    ['P1b', 'Cost alert (>10% over costing basis); profit per order (BOM + planned labour vs actual)', 'Margin leakage', 'Live'],
    ['P2a', 'EUDR pack per dispatch (species, country, plot GPS, harvest, transit pass, moisture; CSV + GeoJSON)', 'EU traceability', 'Built'],
    ['P2b', 'Adoption watch: idle 48 h with work waiting → champion and owner', 'Systems fade', 'Live'],
    ['P3a', '13-week cash forecast with "biggest customer pays late" stress test', 'Cash runs out unseen', 'Live'],
    ['P3b', 'Piece-rate wage sheet from approved counts (CSV for payroll)', 'Pay disputes, retention', 'Live'],
    ['P3c', 'Before/after scorecard measured live from ERPNext', 'Proving the change works', 'Live'],
    ['PA1–3', 'Power Apps endpoints: my jobs, submit progress, office view', 'Power Platform layer', 'Live; app being built']], [0.6, 3.6, 1.6, 1]),
  tcap('Feature list'),
  H3('How the money features calculate'),
  B('**Cash forecast (P3a).** Opening cash comes from the ERPNext cash ledger or an assumed ₹2.5 lakh. Money in: open invoices at their due date (overdue ones 14 days after a reminder) and confirmed orders 45 days after delivery (the MSMED limit). Money out: supplier bills, open purchase orders 15 days after delivery, weekly wages of ₹24,420 (6 days × 11 artisans × ₹270 + supervisor ₹600 + accountant ₹500) and overhead of ₹45,000 a month. Every assumption is a setting shown on the page.'),
  B('**Piece-rate wages (P3b).** Rate per piece = standard minutes for the operation in the BOM × ₹35 an hour ÷ 60. Assembly of a TR-02 tray takes 27 minutes, so it pays ₹15.75 a piece; a standard-pace artisan earns ₹35 an hour and a faster one more. Only supervisor-approved quantities count.'),
  B('**Profit per order (P1b).** Estimate = BOM materials at standard buying prices + planned labour (standard time × workstation rate of ₹35–55 an hour). Actual = materials issued + approved labour. For order SAL-ORD-2026-00004 (₹42,100): estimate ₹25,002, actual so far ₹23,655 (within ±10%).'),
  B('**Payment reminders (P1a).** Under the MSMED Act 2006 (s.15–16) a buyer must pay within the agreed period, at most 45 days; after that compound interest at three times the RBI bank rate is due, and from FY 2023-24 such dues are not tax-deductible for the buyer until paid (Income Tax s.43B(h)).'),
  H3('Live pages (screens the owner and buyers see)'),
  ...fig('docs/images/pages/cash_forecast.png', '13-week cash forecast (live page)', 6.27, 8.2),
  ...fig('docs/images/pages/profit_per_order.png', 'Profit per order: estimate vs actual (live page)', 3.6, 5),
  ...fig('docs/images/pages/buyer_statement.png', 'Buyer statement with MSMED interest (live page)', 3.6, 7),
  ...fig('docs/images/pages/wages.png', 'Piece-rate wage sheet (live page)', 3.6, 7),
  ...fig('docs/images/pages/lot_passport.png', 'Timber lot passport opened from a QR label (live page)', 3.6, 8),
  ...fig('docs/images/pages/supplier_form.png', 'Supplier confirmation form, no login needed (live page)', 3.6, 8));

// 4.6 n8n
const WF = [
  ['shivN1orderIntake', 'N1 Distributor order intake', 'POST /webhook/n1-order', 'Validates the order, handles repeats, creates a draft sales order, checks material and capacity, asks the owner'],
  ['shivN1orderStatus', 'N1 Order status', 'GET /webhook/n1-status', 'Shows the distributor the status; the date only after the owner confirms'],
  ['shivTelegramRouter', 'Telegram bot router', 'POST /webhook/tg', 'Identifies the person by Telegram ID and handles every command and button for all roles'],
  ['shivN2supplierLinks', 'N2 Supplier links', 'Every 5 minutes', 'Creates a signed confirmation link for each new purchase order'],
  ['shivN2supplierPage', 'N2 Supplier page', 'GET /webhook/n2-supplier', 'Phone form for the supplier, no login'],
  ['shivN2supplierSubmit', 'N2 Supplier submit', 'POST /webhook/n2-supplier', 'Records the confirmation; late or short → owner alert with backup'],
  ['shivN4dispatchLinks', 'N4 Dispatch links', 'Every 5 minutes', 'Sends the owner a notice link for each new delivery note'],
  ['shivN4dispatchPage', 'N4 Dispatch page', 'GET /webhook/n4-dispatch', 'Dispatch notice with timber lots and invoice'],
  ['shivN5ownerDigest', 'N5 Owner digest', 'GET /webhook/n5-digest (Make.com, 09:00)', 'Counts orders, purchases, approvals, money and cash; sends the digest'],
  ['shivOwnerDashboard', 'Owner dashboard', 'GET /webhook/owner-dash', 'Live dashboard page'],
  ['shivLotPassport', 'R3 Lot passport', 'GET /webhook/lot', 'Lot passport page opened by QR'],
  ['shivLotLabels', 'R3 QR labels', 'GET /webhook/lot-qr', 'Printable QR labels for all lots'],
  ['shivP1receivables', 'P1a Receivables', 'Hourly, once a day', 'Proposes day-15/45 reminders to the owner'],
  ['shivP1statement', 'P1a Buyer statement', 'GET /webhook/statement', 'Statement with MSMED interest'],
  ['shivP1priceAlert', 'P1b Cost alert', 'Hourly', 'Purchase rate >10% over costing basis → owner'],
  ['shivP1costing', 'P1b Profit per order', 'GET /webhook/job-cost', 'Estimate vs actual per order'],
  ['shivP2eudr', 'P2a EUDR pack', 'GET /webhook/eudr', 'Lot data for EU due diligence, CSV + GeoJSON'],
  ['shivP2usage', 'P2b Adoption watch', 'Hourly, once a day', 'Idle people with work waiting → champion'],
  ['shivP3cash', 'P3a Cash forecast', 'GET /webhook/cash-forecast', '13-week cash forecast and stress test'],
  ['shivP3wages', 'P3b Piece-rate wages', 'GET /webhook/wages', 'Wage sheet from approved counts'],
  ['shivP3scorecard', 'P3c Scorecard', 'GET /webhook/scorecard', 'Before / target / now KPIs'],
  ['shivPA1mobileJobs', 'PA1 Mobile jobs', 'POST /webhook/mobile-jobs', 'Power Automate → open jobs for the signed-in user'],
  ['shivPA2mobileProgress', 'PA2 Mobile progress', 'POST /webhook/mobile-progress', 'Power Automate → cumulative progress for approval'],
  ['shivPA3mobileOffice', 'PA3 Mobile office', 'POST /webhook/mobile-office', 'Power Automate → orders, dues, approvals'],
  ['shivKeepAwake', 'Keep awake', 'Every 10 minutes', 'Keeps the free server from sleeping']];
add(H2('4.6 Automation layer: n8n'),
  P('n8n holds 25 active workflows. Most logic sits in JavaScript Code nodes that call the ERPNext REST API: one Code node replaces 10–20 visual nodes, keeps the 512 MB server stable and lets shared helpers be version-controlled in the repository. Full-screen screenshots of every workflow are in Appendix A.'),
  ...table(['Workflow', 'Trigger', 'What it does'], WF.map(w => [w[1], w[2], w[3]]), [2, 2.2, 3.4], { size: 16 }),
  tcap('The 25 n8n workflows'),
  H2('4.7 System of record: ERPNext'),
  P('ERPNext holds the company, warehouses (raw material, work in progress, finished goods, rejected), 10 finished items and their raw materials, buying and selling prices, BOMs with operations on workstations, opening stock with timber batches and 14 employees. Custom fields carry the design rules: promise status on sales orders, supplier confirmation on purchase orders, the lot passport on batches (species, origin, transit pass, harvest period, plot coordinates, moisture at three points), Telegram identity and role on employees, review status on job cards and reminder stage on invoices. Workstation costs are labour ₹35 an hour plus power and tools (₹35–55 an hour in total).'),
  ...fig('docs/images/erpnext/erp_02_sales_order.png', 'ERPNext – sales order SAL-ORD-2026-00004: promise status (R1), material check result, suggested date and owner decision note (R5)'),
  ...fig('docs/images/erpnext/erp_04_bom_tr02.png', 'ERPNext – bill of materials BOM-TR-02-001 with its seven operations on workstations and raw materials'),
  ...fig('docs/images/erpnext/erp_05_batch_passport_section.png', 'ERPNext – timber batch WD01-S02-261204: lot passport (species, origin, transit pass, plot GPS, moisture at three points) for R3 and EUDR'),
  ...fig('docs/images/erpnext/erp_06_job_card_section.png', 'ERPNext – job card PO-JOB00010 (completed): time logs posted only after supervisor approval, each linked to the artisan for piece-rate wages'),
  ...fig('docs/images/erpnext/erp_07_job_card_list.png', 'ERPNext – job card list: every production step of the demo order with its status'),
  H2('4.8 Low-code layer: Power Platform and Make.com'),
  P('The Power Apps app has two parts: artisans see their own jobs and report "how many in total so far"; the office sees orders, money owed and reports waiting for approval. Three Power Automate flows (PA1–PA3) call n8n over HTTP; the signed-in Microsoft account identifies the user, so nobody can type someone else\'s name. Make.com runs one scenario that triggers the owner\'s 09:00 digest.'),
  ...fig('docs/images/app_mockup.png', 'Power Apps design: artisan and office screens', 6.27, 8.6),
  ...placeholder('Power Automate – flow PA1 "Get my jobs" (designer view, full screen)', 'make.powerautomate.com → Solutions → Shivalik Mobile → PA1 → Edit'),
  ...placeholder('Power Automate – successful run history of PA2 "Submit progress"', 'Flow PA2 → 28-day run history → open a successful run'),
  ...placeholder('Power Apps – the published app on a phone (My jobs, Report progress, Office)', 'Phone screenshots from the Power Apps mobile app'),
  ...placeholder('Make.com – scenario 8977153 "Owner morning digest (09:00)" with run history', 'make.com → Scenarios → Shivalik N5 → full-screen editor and History tab'),
  H2('4.9 Telegram bot'),
  ...table(['Role', 'Commands'], [
    ['Owner', '/dashboard, /orders, /date, /link, /labels, /pending, /dues, /cost, /eudr, /usage, /cash, /wages, /score, /hold, /resume, /cancelorder'],
    ['Supervisor', '/pending (approve or reject), /jobs (shop floor), /wages, /dashboard, /labels'],
    ['Artisan', '/jobs or /kaam (tap a count), photo proof, /problem, or a voice note ("20 tray ho gaye")'], ['Accountant', '/dues, /cash, /wages'], ['Anyone', '/start shows the Telegram ID for registration; any typed question, /ask or a voice note goes to the AI assistant']], [1.2, 5]),
  tcap('Bot commands by role'),
  H3('AI assistant (N6, agentic automation)'),
  P('Anyone registered can type a question in Hindi, Hinglish or English, or send a voice note. Google Gemini (model gemini-3.6-flash, with gemini-3.5-flash and gemini-3.7-flash as back-ups when the free per-minute limit is reached) decides which live ERPNext data it needs, calls read-only tools for it (open orders, shop floor, stock, purchase orders, receivables with MSMED interest, 13-week cash forecast with a late-payment stress test, profit per order, piece-rate wages, scorecard) and answers in the person’s language, usually within 3–10 seconds (up to 2 minutes when it must fall back to the slower back-up model). Tools are filtered by role: an artisan sees only their own jobs; money is visible only to the owner and accountant.'),
  P('The assistant cannot change ERPNext. Its only action is to propose an artisan’s progress report as a button ("✅ Assembly · TR-02 → 50/50 – send"); the artisan taps it and the supervisor still approves before anything is posted, so rules R4 and R5 are unchanged. Tested on 6 Dec 2026: "What if C01 pays 30 days late?" → cash runs out in week 7 (−₹7,885); "Mohan Lal ki is hafte ki kamai?" → ₹787.50 for 50 approved pieces.'),
  P('Regulatory note: questions and voice notes are sent to Google. On the free Gemini plan Google may use them to improve its products, which conflicts with the Digital Personal Data Protection Act 2023 for employee voice data. For real use the key should be on a paid plan (Google does not use paid-plan data for training; cost is well under ₹1 per question at current Flash prices - check before go-live) and employees told in writing what is processed.'),
  ...fig('docs/images/tg_pairs/p05_supervisor.png', 'Telegram (real): supervisor approves an artisan’s count; every bot feature is shown in Appendix G', 5.2, 5.4));

// ---------- 5 Cost-benefit ----------
const benRows = E.ben.map(b => [b.label, expr(b.formula), ...b.vals.map(f2)]);
add(H1('5. Cost-benefit analysis'),
  H2('5.1 Method'),
  P('The model is built so that every number can be checked and changed. It lives in an Excel workbook (data/cost_benefit.xlsx, yellow input cells, live formulas) generated by a script that also produced every table in this chapter; the workbook formulas and the script agree to the rupee.'),
  N('**Start from the case\'s own numbers** – turnover ₹180 lakh, 70% distributor share, 16% gross margin, 60 debtor days – and from values we measured: on-time in-full 57.7% on 220 orders and materials at 49.6% of order value in ERPNext.', 'num3'),
  N('**One formula per benefit**, each tied to the feature that produces it and the KPI that will verify it after go-live.', 'num3'),
  N('**Risk-weight the largest uncertain benefit.** Keeping the distributor\'s threatened volume is multiplied by a probability (10% / 25% / 50%) instead of being counted in full.', 'num3'),
  N('**Ramp benefits up.** Year 1 realises 40% / 60% / 80% of the full benefit, because the World Bank trial showed system use falls without a champion.', 'num3'),
  N('**Separate cash from profit.** Faster collection releases working capital once; only the interest saved on it is counted as a yearly benefit.', 'num3'),
  N('**Three scenarios and a sensitivity analysis** show which assumptions drive the result.', 'num3'),
  H2('5.2 Key inputs'),
  ...table(['Input', 'Cons.', 'Base', 'Opt.', 'Source / logic'], E.inputs.filter(i => !['cons_rate', 'pa_price', 'staff_setup', 'train', 'devices', 'cons', 'champ', 'y3', 'emerg', 'idle'].includes(i.key)).map(i => {
    const f = v => i.unit.startsWith('%') || i.unit === 'share of timber' ? pct(v) : v.toLocaleString('en-IN');
    return [`${i.label} (${i.unit})`, f(i.vals[0]), f(i.vals[1]), f(i.vals[2]), i.src];
  }), [2.4, 0.7, 0.7, 0.7, 3], { size: 15, right: [1, 2, 3] }),
  tcap('Main model inputs (full list in the workbook)'),
  H2('5.3 Benefits'),
  ...table(['Benefit', 'Base-case calculation (₹ lakh)', 'Cons.', 'Base', 'Opt.'], [...benRows, ['**Total at full adoption**', '', ...T.map(t => `**${f2(t.B)}**`)]], [2.2, 3, 0.7, 0.7, 0.7], { size: 15, right: [2, 3, 4], boldRows: [benRows.length] }),
  tcap('Annual benefits at full adoption, ₹ lakh (inputs shown at their base values)'),
  ...fig('docs/images/charts/benefits_base.png', 'Annual benefit by line, base case'),
  P(`**Reading the largest lines.** Owner time: ${bv('hrs')} hours a week × 50 weeks × ₹${bv('hv')} = ₹${f2(E.ben[3].vals[1])} lakh. Distributor volume: ₹180 lakh × 70% × 30% threatened × 16% margin = ₹6.05 lakh of margin at risk, × 25% probability that reliable delivery keeps it = ₹${f2(E.ben[2].vals[1])} lakh. Late-delivery deductions: ₹126 lakh × (on-time rising from 57.7% to 85%) × 3% deduction = ₹${f2(E.ben[1].vals[1])} lakh. Faster collection: ₹180 lakh × 15 days ÷ 365 = ₹${f2(T[1].freed)} lakh released once, × 12% cost of capital = ₹${f2(E.ben[0].vals[1])} lakh a year.`),
  H2('5.4 Costs'),
  ...table(['Cost item', 'Cons.', 'Base', 'Opt.'], [
    ...E.one.map(o => ['One-time: ' + o.label, ...o.vals.map(f2)]), ['**One-time total**', ...T.map(t => `**${f2(t.O)}**`)],
    ...E.run.map(o => ['Per year: ' + o.label, ...o.vals.map(f2)]), ['**Running total per year**', ...T.map(t => `**${f2(t.R)}**`)]],
    [4, 1, 1, 1], { right: [1, 2, 3], boldRows: [E.one.length, E.one.length + E.run.length + 1] }),
  tcap('One-time and running costs, ₹ lakh'),
  P(`The base case assumes 10 implementation-partner days at ₹8,000 (the automations already exist and are reusable), ERPNext hosting at ₹1,500 a month, n8n hosting at ₹600 a month and support of half a partner-day a month. Running cost is **₹${f2(T[1].R)} lakh a year – about ${(T[1].R / 180 * 100).toFixed(2)}% of turnover**, or ₹${Math.round(T[1].R * 100000 / 14).toLocaleString('en-IN')} per employee a year. Power Apps Premium licences (≈₹1,870 per user per month) are excluded from the base case because Telegram and web pages deliver the same functions free; the conservative case includes three office licences (₹0.67 lakh a year).`),
  H2('5.5 Cash flows, NPV and payback'),
  ...table(['Year', 'Cash flow (₹ lakh)', 'Discount factor @12%', 'Present value'], E.dcf_base.map(d => [String(d.year), f2(d.cf), d.df.toFixed(4), f2(d.pv)]).concat([['**NPV**', '', '', `**${f2(T[1].npv)}**`]]), [1, 2, 2, 2], { right: [1, 2, 3], boldRows: [4] }),
  tcap('Base-case discounted cash flow (year cash flow = benefit × adoption ramp − running cost)'),
  ...table(['Measure', 'Conservative', 'Base', 'Optimistic'], [
    ['Net benefit year 1', ...T.map(t => f2(t.yrs[0]))], ['Net benefit year 2', ...T.map(t => f2(t.yrs[1]))], ['Net benefit year 3', ...T.map(t => f2(t.yrs[2]))],
    ['**3-year NPV @ 12%**', ...T.map(t => `**${f2(t.npv)}**`)], ['Payback (one-time cost ÷ monthly year-1 net benefit)', ...T.map(t => t.pay ? `${t.pay} months` : '> 36 months')],
    ['3-year ROI (net gain ÷ total cost)', ...T.map(t => `${Math.round(t.roi * 100)}%`)], ['Benefit-cost ratio (PV benefits ÷ PV costs)', ...[0, 1, 2].map(s => (pvB(s) / pvC(s)).toFixed(2))],
    ['Working capital released once (not profit)', ...T.map(t => f2(t.freed))]], [3.2, 1.2, 1.2, 1.2], { right: [1, 2, 3], boldRows: [3] }),
  tcap('Scenario results, ₹ lakh'),
  ...fig('docs/images/charts/cumulative.png', 'Cumulative net benefit over 36 months by scenario'),
  H2('5.6 Sensitivity and break-even'),
  ...fig('docs/images/charts/tornado.png', 'Sensitivity: each input moved alone to its conservative and optimistic value'),
  P(`The result is most sensitive to whether reliable delivery keeps the distributor\'s volume, to year-1 adoption and to timber wastage. Running costs matter as much as most benefits: support contracts and Power Apps licences each swing the NPV by more than ₹1.5 lakh. **Break-even:** with conservative costs and adoption, the system needs an annual benefit of about **₹${f2(E.breakeven_cons_benefit)} lakh** to break even over three years, against ₹${f2(T[0].B)} lakh estimated – a gap closed by keeping running costs at base-case levels or by reaching base-case adoption.`),
  ...callout('What the economics say', [
    `Base case: payback in about **${T[1].pay} months**, NPV **₹${f2(T[1].npv)} lakh**, benefit-cost ratio **${(pvB(1) / pvC(1)).toFixed(1)}**.`,
    'Most value is **cash and margin** (collection, deductions, re-pricing, keeping the distributor), not labour saving.',
    'The conservative case loses money: **adoption and running cost decide the outcome**, so the rollout names a champion and keeps licences and support lean.',
    'Not counted: EU market access (EUDR), lender readiness from clean invoices (cash-flow lending, TReDS), MSMED interest actually charged, artisan retention.'], 'teak'),
  H2('5.7 Cost of doing nothing and alternatives'),
  ...table(['Option', 'Cost', 'Fixes root causes?', 'Verdict'], [
    ['A. Process redesign only (rules, two-bin, paper batch tags)', '≈ ₹0', 'Partly; no shared data or traceability record', 'Necessary, not enough'],
    ['B. Excel + WhatsApp, structured', '≈ ₹0', 'Partly; no BOM explosion; error-prone', 'Stepping stone'],
    ['**C. Rules + ERPNext + selective automation (this project)**', `₹${f2(T[1].O)} lakh once + ₹${f2(T[1].R)} lakh/yr`, 'Yes', '**Recommended**'],
    ['D. Large ERP (e.g. SAP Business One) with partner', '₹10+ lakh', 'Yes, but over-sized', 'Too costly for 14 people'],
    ['Do nothing', '≈ ₹13.1 lakh/yr of losses (case brief)', 'No', 'Distributor volume at risk']], [2.8, 1.6, 2, 1.4]),
  tcap('Options compared'));

// ---------- 6 Roadmap ----------
add(H1('6. Implementation roadmap'),
  P('The rollout is phased so that each phase pays for itself before the next starts and the workshop never runs two systems for long. Rules come before software, records before automation.'),
  ...fig('docs/images/charts/roadmap.png', 'Phased rollout over about 20 weeks, then continuous improvement'),
  ...table(['Phase', 'Weeks', 'Deliverables', 'Exit test'], [
    ['0 Rules first', '1–2', 'R1–R6 agreed; two-bin for consumables; champion named (supervisor)', 'Owner and supervisor sign off'],
    ['1 Records', '3–6', 'Items, BOMs with a 2-week yield study, suppliers, opening stock, lot passports, workstation rates', 'Stock count matches ERPNext ≥ 90%'],
    ['2 Orders and buying', '7–9', 'N1 order intake, N2 supplier confirmations, owner on Telegram', 'All new orders dated only after the check'],
    ['3 Shop floor', '10–13', 'N3 progress + approvals; piece-rate sheet; dashboard', '80% of artisans report daily for 2 weeks'],
    ['4 Money', '14–16', 'Invoices from delivery notes; reminders; cash forecast; cost alerts; profit per order', 'Debtor days trending to 45'],
    ['5 Export readiness', '17–20', 'EUDR pack; dispatch notices; GST e-invoice once registered', 'Exporter accepts the pack'],
    ['6 Sustain', 'ongoing', 'Monthly scorecard review; adoption watch; refresh prices and yields each season', 'Targets held for 3 months']], [1.3, 0.7, 3.2, 1.8]),
  tcap('Roadmap phases, deliverables and exit tests'));

// ---------- 7 Implementation strategy ----------
add(H1('7. Implementation strategy'),
  H2('7.1 People and change'),
  B('**Named champion.** The supervisor (Ravi Kumar) owns the system day to day, with the accountant as backup; the adoption watch alerts them when anyone with work waiting goes quiet for 48 hours.'),
  B('**Benefits people can feel.** Artisans see their approved counts and piece-rate pay; the owner gets fewer calls; suppliers and buyers get clear links instead of phone chases.'),
  B('**Training.** Two half-day sessions for all 14 staff, built around their own buttons: artisans practise reporting a count and a problem; the supervisor practises approving; the owner practises confirming a date, approving a reminder and reading the cash forecast.'),
  B('**Language and literacy.** Hindi and English on every artisan button; numbers as large buttons; optional photo proof instead of typing.'),
  H2('7.2 Data and cut-over'),
  B('Two-week yield study on the top five SKUs before BOMs are trusted; physical stock count on the cut-over weekend; open orders and dues entered on day one.'),
  B('Paper fallback: a printed job list each morning; if the internet is down, counts are written and entered by the supervisor later.'),
  H2('7.3 Governance and security'),
  B('A 15-minute weekly review of the dashboard and a monthly review of the scorecard by owner and supervisor.'),
  B('Secrets only in server settings; every inbound link signed or key-protected; identity from Telegram ID or Microsoft sign-in; machine outputs never post money or stock without a person approving.'),
  H2('7.4 Risks and mitigations'),
  ...table(['Risk', 'Likelihood', 'Impact', 'Mitigation'], [
    ['Use fades after the first month', 'High', 'High', 'Champion, adoption watch, piece-rate pay tied to reporting, monthly scorecard'],
    ['Wrong BOM yields make dates and costs wrong', 'Medium', 'High', 'Yield study; profit-per-order variance flags >10% gaps'],
    ['Internet or power cuts', 'Medium', 'Medium', 'Phone hotspot; paper fallback; cloud data is not lost'],
    ['Free hosting limits (sleep, memory)', 'Medium', 'Medium', 'Move n8n to a ₹600/month plan before go-live'],
    ['Supplier will not use the link', 'Medium', 'Low', 'Owner records the phone confirmation in ERPNext; reliability still tracked'],
    ['Distributor still moves volume', 'Low–Medium', 'High', 'Dispatch notices with lots, on-time scorecard shared with the buyer'],
    ['Key-person dependency (owner/supervisor)', 'Medium', 'High', 'Backup champion; documented runbooks; role menus'],
    ['Data protection (DPDP Act)', 'Low', 'Medium', 'Minimal personal data; no per-minute tracking of artisans']], [2.4, 0.9, 0.8, 3.2]),
  tcap('Risk register'));

// ---------- 8 Demonstration ----------
add(H1('8. Demonstration'),
  P('The video walks through one order from intake to payment on the live system. A single phone can play every role in the demo with the /as command.'),
  ...table(['Time', 'What is shown', 'Where'], [
    ['0:00–0:30', 'The problem and the six rules', 'Slides'],
    ['0:30–1:10', 'Distributor order → material check → owner confirms the date on Telegram', 'n8n N1, Telegram, ERPNext'],
    ['1:10–1:50', 'Supplier confirms late → owner switches to the backup supplier', 'Supplier form, Telegram'],
    ['1:50–2:40', 'Artisan reports a count in Hindi → supervisor approves → job card updated → wages', 'Telegram / Power Apps, ERPNext'],
    ['2:40–3:20', 'Owner dashboard, cash forecast with stress test, profit per order', 'Web pages'],
    ['3:20–4:00', 'Payment reminder approved → buyer statement; lot passport and EUDR pack', 'Telegram, web pages']], [1, 3.6, 2]),
  tcap('Four-minute demo script'),
  ...table(['Video', 'Link'], [['Short demo (3:50, voice-over) – reports/Shivalik_Demo_Video.mp4', 'YouTube / Drive link: __________'], ['Full walkthrough (10:54, captions) – reports/Shivalik_Full_Walkthrough.mp4', 'YouTube / Drive link: __________']], [3.6, 3]),
  H2('8.1 Test evidence'),
  ...table(['Test', 'Result'], [
    ['ERPNext master data vs the case workbook', '6/6 pass'], ['Full demo order end to end from a clean reset (9 steps)', '23/23 pass'],
    ['Order intake: wrong key, bad data, valid order, repeat, changed repeat, status', '6/6 as designed'], ['Owner confirmed a real order on Telegram', 'Pass (SAL-ORD-2026-00004)'],
    ['Late supplier → switch to backup', 'Pass (PUR-ORD-17 → 18)'], ['Owner digest via Make.com', 'Pass'],
    ['Nine live web pages', '9/9 pass'], ['Power Apps endpoints PA1 and PA3; browser CORS', 'Pass'], ['Cost-benefit workbook vs script', 'Match (NPV −1.70 / 11.06 / 23.51)'], ['7 Dec: production → dispatch → invoice → payment → trace', '8/8 pass'], ['7 Dec: every Telegram feature, demo app, live AI', 'Pass (Appendices G, H, K)']], [4.6, 2]),
  tcap('Tests performed'));

// ---------- 9 Expected outcomes ----------
add(H1('9. Expected outcomes'),
  P('Outcomes are measured on a live scorecard that compares the baseline, the target and the value read from ERPNext now. On the demo data it confirms that every measurement works; in a real rollout the same page tracks progress month by month.'),
  ...fig('docs/images/charts/kpi.png', 'Key KPIs: baseline vs target'),
  ...table(['KPI', 'Before', 'Target', 'Now (demo, 5 Dec 2026)'], [
    ['Time to confirm a delivery date', '1–2 days', 'Same day', '1 minute ✓'], ['Orders promised only after a material check', '0%', '100%', '100% ✓'],
    ['Supplier dates confirmed in writing', '0%', '100%', '100% (5/5) ✓'], ['Supplier delays known before the due date', 'On the due date', 'At confirmation', '3 flagged early ✓'],
    ['Artisan report → supervisor approval', 'End of day, verbal', '< 4 hours', '17 minutes ✓'], ['Timber lots traceable', '0%', '100%', '100% (5/5) ✓'],
    ['Invoice raised after dispatch', '3–5 days', 'Same day', 'Awaits a dispatch'], ['Invoices tracked with reminders', 'None; 60 debtor days', 'All; 45 days', '2 tracked ✓'],
    ['On-time in-full dispatch', '57.7%', '85%', 'Measured after go-live'], ['Owner hours on calls and paperwork', '12 h/week', '4 h/week', 'Owner diary after go-live'],
    ['Stock accuracy', '≈70%', '95%', 'Monthly cycle count']], [2.6, 1.4, 1.2, 1.8]),
  tcap('Before / target / now'),
  P('**Business outcomes expected:** fewer late-delivery deductions and a stronger position with the distributor; ₹7.4 lakh of cash released by collecting 15 days sooner; margins protected when input prices rise; artisans paid transparently for approved work; and a record of timber origin that keeps EU-bound business open.'));

// ---------- 10 Conclusion ----------
add(H1('10. Conclusion and recommendations'),
  P('A 14-person workshop does not need a large ERP project to digitize. It needs a few clear rules, one record of truth and automation only where a hand-off between people keeps failing. The prototype shows that ERPNext, n8n, Telegram and the Power Platform can deliver this at a running cost of under ₹1 lakh a year, with every decision still taken by the owner or supervisor.'),
  P('The economics are attractive in the base case and unattractive if adoption is slow and running costs are high. The decisive factors are therefore organisational: a named champion, artisans who see a benefit (approved counts and fair pay), and an owner who uses the dashboard and the cash forecast.'),
  H2('Recommendations'),
  N('Adopt option C: rules first, then ERPNext records, then the automations in the order of the roadmap.', 'num4'),
  N('Name the supervisor as champion and review the scorecard monthly for the first six months.', 'num4'),
  N('Keep the artisan channel on Telegram; use Power Apps only where the Microsoft ecosystem is already paid for.', 'num4'),
  N('Run the two-week yield study before trusting dates and costs; refresh prices and yields every season.', 'num4'),
  N('Prepare the EUDR lot data now with the exporter, before EU buyers make it a condition.', 'num4'),
  N('Move n8n to a small paid server and switch off the demo role switch before real use.', 'num4'));

// ---------- 11 References ----------
const REFS = [
  'EPCH – Export Promotion Council for Handicrafts (2025). Handicraft export data FY 2024-25 (via TenNews). https://tennews.in/?p=540968',
  'IHD and Crafts Council of India (2026). Economics of Indian craft (via DT Next / Garland). https://garlandmag.com/indias-craft-economy-gets-its-first-credible-data/',
  'MoSPI (2025). Annual Survey of Unincorporated Sector Enterprises 2025, press note. https://www.mospi.gov.in',
  'D&B / UGRO Capital (2026). MSME Sampark Report, 4th edition. https://www.dnb.co.in/files/reports/MSME-Sampark-Report-4-2026.pdf',
  'NITI Aayog (2025). Enhancing Competitiveness of MSMEs in India. https://www.niti.gov.in/sites/default/files/2025-05/Enhancing_Competitiveness_of_MSMEs_in_India.pdf',
  'RBI (2019). Report of the Expert Committee on MSMEs. https://rbi.org.in/scripts/PublicationReportDetails.aspx?ID=924',
  'Storyboard18 / GAME–FISME–C2FO (2024). Delayed payments to MSMEs fall to ₹7.34 lakh crore. https://www.storyboard18.com',
  'Government of India. Micro, Small and Medium Enterprises Development Act 2006, sections 15–16; Income Tax Act section 43B(h).',
  'MSME Samadhaan dashboard. https://samadhaan.msme.gov.in',
  'World Bank (2023). Challenges with digital technology adoption by SMEs – a case study (RCT, n=605). https://blogs.worldbank.org/en/allaboutfinance/challenges-with-digital-technology-adoption-by-smes--a-case-stud',
  'Bloom, N., McKenzie, D. et al. Long-term follow-up of management practices in Indian textile firms (World Bank / NBER).',
  'OECD (2025). Generative AI and the SME workforce. https://www.oecd.org/en/publications/generative-ai-and-the-sme-workforce_2d08b99d-en.html',
  'European Union. Regulation (EU) 2023/1115 on deforestation-free products, as amended by Regulation (EU) 2025/2650. https://eur-lex.europa.eu/eli/reg/2025/2650/oj/eng',
  'European Commission (2026). Commission updates product scope and tools to support EUDR, 13 July 2026. https://environment.ec.europa.eu',
  'Kale, P.T., Banwait, S.S. and Laroiya, S.C. (2010). Performance evaluation of ERP implementation in Indian SMEs. Journal of Manufacturing Technology Management, 21(6).',
  'Panwar, A. et al. (2019). Lean practices and operational performance in Indian SMEs. Industrial Management & Data Systems. https://doi.org/10.1108/IMDS-02-2018-0088',
  'Christofi, M. et al. (2013). Process review before ERP. Journal of Systems and Information Technology. https://dx.doi.org/10.1108/JSIT-06-2013-0021',
  'Mishra et al. (2022). Awareness of certification among Saharanpur wood-craft units. Indian Forester. https://indianforester.co.in/index.php/indianforester/article/view/166559',
  'Bansal, S. (2014). Middlemen in the Saharanpur wood-carving industry. Journal of Commerce and Trade, 9(1).',
  'ETV Bharat (2026). Saharanpur\'s wood-carving industry battles falling exports and rising costs. https://www.etvbharat.com',
  'UP MSME (2024). Model project report – wooden furniture unit. https://msme1connect.up.gov.in',
  'Frappe Technologies. ERPNext documentation and Frappe Cloud pricing. https://frappe.io/cloud/pricing ; https://docs.frappe.io/erpnext',
  'n8n GmbH. n8n documentation and pricing. https://n8n.io/pricing',
  'Microsoft. Power Apps Developer Plan; Power Apps licensing. https://learn.microsoft.com/power-platform/developer/plan',
  'Telegram. Bot API documentation. https://core.telegram.org/bots/api',
  'MIT NANDA (2025). The GenAI divide: state of AI in business 2025.',
  'Gartner (2025). Over 40% of agentic AI projects will be cancelled by end of 2027 (press release, June 2025).',
  'Kolassa, S. Commentary on the M5 forecasting competition. https://eprints.lancs.ac.uk/214016/1/Kolassainpress.pdf',
  'Fang, Y. et al. (2021). Accurate and automated detection of surface knots on sawn timber. BioResources 16(3).',
  'Project repository: Shivalik Woodcraft prototype – code, workflows, tests and research notes. https://github.com/Dhruvin2801/BDT'];
add(H1('11. References'), ...REFS.map(r => new Paragraph({ numbering: { reference: 'refs', level: 0 }, spacing: { after: 80, line: 264 }, children: [new TextRun({ text: r, size: 19 })] })));

// ---------- Appendices ----------
add(H1('Appendix A. n8n workflows (full-screen screenshots)'),
  P('Screenshots of the n8n editor at full screen (1920 × 1080). The same workflows run on the live server; these were taken from an identical local copy so the live server was not loaded.'),
  ...fig('docs/images/n8n_full/_workflow_list.png', 'n8n workflow list: all automations'),
  ...fig('docs/images/n8n_full/shivalik_all_flows_combined.png', 'All 25 workflows on one canvas (full screen; each workflow follows at full size)'),
  ...fig('docs/images/n8n_full/_code_node_open.png', 'Inside a Code node: shared helpers call the ERPNext REST API with credentials from server settings'),
  ...WF.flatMap(w => fig(`docs/images/n8n_full/${w[0]}.png`, `${w[1]} – ${w[2]}: ${w[3]}`)),
  H1('Appendix B. ERPNext screenshots'),
  P('Full-screen captures of the live ERPNext site bdt-grp-project.m.frappe.cloud (1440 × 900 at 2× resolution), taken by scripts/shots_erpnext.py after logging in.'),
  ...fig('docs/images/erpnext/erp_01_workspace.png', 'ERPNext – Manufacturing workspace'),
  ...fig('docs/images/erpnext/erp_03_sales_order_list.png', 'ERPNext – sales order list (cancelled rows are earlier demo runs kept as an audit trail)'),
  ...fig('docs/images/erpnext/erp_08_purchase_order.png', 'ERPNext – purchase order PUR-ORD-2026-00018 (backup supplier S02): supplier confirmation status, confirmed date, need date and the owner’s reason for switching'),
  ...fig('docs/images/erpnext/erp_09_purchase_order_list.png', 'ERPNext – purchase order list'),
  ...fig('docs/images/erpnext/erp_10_workstation_section.png', 'ERPNext – workstation Assembly: operating costs labour ₹35 + power and tools ₹5 = ₹40 an hour'),
  ...fig('docs/images/erpnext/erp_11_employee_section.png', 'ERPNext – employee HR-EMP-00005 Mohan Lal: Telegram user ID (bot identity), bot role, main workstation, system champion flag'),
  ...fig('docs/images/erpnext/erp_12_sales_invoice_section.png', 'ERPNext – sales invoice SINV-26-00004 (overdue) with the reminder stage used by the day-15/45 reminders'),
  ...fig('docs/images/erpnext/erp_13_stock_projected.png', 'ERPNext – Stock Projected Qty report: actual, planned, ordered and reserved quantity per item and warehouse'),
  ...fig('docs/images/erpnext/erp_14_work_order_list.png', 'ERPNext – work order list'),
  H1('Appendix C. Owner dashboard and other pages'),
  ...fig('docs/images/pages/dashboard.png', 'Owner dashboard (live page)', 6.27, 9),
  ...fig('docs/images/pages/scorecard.png', 'Live before/after scorecard page', 6.27, 9),
  ...fig('docs/images/pages/lot_qr_labels.png', 'Printable QR labels for timber lots (live page)', 6.27, 8),
  H1('Appendix D. Glossary'),
  ...table(['Term', 'Meaning'], [
    ['BOM', 'Bill of materials: the materials and operations needed to make one product'], ['Job card', 'ERPNext record of one operation of a work order at a workstation'],
    ['OTIF', 'On-time, in-full delivery'], ['DSO / debtor days', 'Average days customers take to pay'], ['MSMED Act', 'Micro, Small and Medium Enterprises Development Act 2006: 45-day payment limit and interest on delays'],
    ['43B(h)', 'Income-tax rule: buyers cannot deduct MSE dues unpaid beyond the MSMED limit'], ['EUDR', 'EU Deforestation Regulation: lot-level origin and legality data for wood products'],
    ['NPV', 'Net present value: future net benefits discounted at the cost of capital, minus the investment'], ['Webhook', 'A web address that starts a workflow when called'],
    ['Champion', 'The named person who owns day-to-day use of the system']], [1.4, 5]),
  H1('Appendix E. Use of AI tools'),
  P('Generative AI (Claude) was used for code generation, data analysis, literature search and summarisation, diagram generation and technical documentation; the details are logged in docs/AI_USAGE_LOG.md in the repository. The team reviewed all assumptions and is responsible for the analysis and conclusions.'));

// =====================================================================================
// ===== Appendices F–L (added 7 Dec 2026): full walkthrough, every Telegram feature, demo app, dispatch, analysis, operations =====
const TP = n => `docs/images/tg_pairs/${n}.png`;
add(H1('Appendix F. One order, start to finish (live walkthrough)'),
  P(`This appendix follows the demo order SAL-ORD-2026-00004 (50 × TR-02 trays + 30 × HK-01 key holders, ₹42,100, distributor C01) through every step on the live system, from order to payment. On 7 December 2026 the order was completed end to end: 14 job cards, 49 good trays and 1 rejected at quality check, 30 key holders, delivery note DN-26-00003, invoice SINV-26-00005 raised the same day and paid (₹41,420). All screenshots are real.`),
  H2('F.1 Order intake and the honest date (R1, R5)'),
  P(`n8n receives the distributor's order (webhook with API key), validates it and refuses duplicates, creates a draft sales order, explodes the BOMs, checks stock and workstation load, and suggests the earliest safe date. The owner confirms on Telegram; only then does the distributor's status link show a date.`),
  ...fig('docs/images/report_crops/shivN1orderIntake.png', 'n8n order-intake workflow: receive → validate → draft order + material check → ask owner → reply', 6.27, 2),
  ...fig('docs/images/erpnext/erp_02_sales_order.png', 'ERPNext sales order with promise status, material check result, suggested date and owner decision', 6.27, 3.9),
  ...fig('docs/images/erpnext/erp_02_sales_order_section.png', 'ERPNext sales order items: 50 TR-02 at ₹680 and 30 HK-01 at ₹270', 6.27, 3.9),
  H2('F.2 Buying and supplier confirmation (R2)'),
  P(`Shortages become purchase orders. Each supplier gets a signed, no-login link to confirm date and quantity. Timber trader S01 confirmed 9 December against a need date of 8 December, so n8n alerted the owner with backup supplier S02 (₹4,400, two days); the owner switched with one tap and the reason was stored on PUR-ORD-2026-00018.`),
  ...fig('docs/images/report_crops/shivN2supplierSubmit.png', 'n8n supplier-confirmation workflow: record → late or short? → owner alert with backup', 4.8, 1.5),
  ...fig('docs/images/pages/supplier_form.png', 'Supplier confirmation form (signed link, no login)', 3.2, 5.5),
  ...fig('docs/images/erpnext/erp_08_purchase_order_section.png', 'Purchase order to S02 with confirmation status, confirmed date and the owner’s reason', 6.27, 3.9),
  ...fig('docs/images/erpnext/erp_09_purchase_order_list.png', 'Purchase order list (cancelled rows are earlier demo runs)', 6.27, 3.9),
  H2('F.3 Receipt, moisture check and lot passport (R3)'),
  ...fig('docs/images/erpnext/erp_17_purchase_receipt_section.png', 'Purchase receipt PR-26-00013: 4 boards from S02 accepted into batch WD01-S02-261204', 6.27, 3.9),
  ...fig('docs/images/erpnext/erp_16_quality_inspection_section.png', 'Quality inspection on receipt: moisture 10.5% (8–12% accepted)', 6.27, 3.9),
  ...fig('docs/images/erpnext/erp_05_batch_passport_section.png', 'Timber batch with lot passport: species, origin, transit pass, plot GPS, moisture at receipt / seasoned / dispatch', 6.27, 3.9),
  ...fig('docs/images/pages/lot_passport.png', 'Public lot passport page opened from the QR label', 3.2, 5.5),
  H2('F.4 Production and shop floor (R4)'),
  P(`ERPNext creates one work order per product and one job card per operation (cut, sand, assemble, stain and finish, dry, inspect, pack). Material issue moves the timber batches into work in progress, so each finished tray can be traced to its lots. Artisans report cumulative counts on Telegram or the app; the supervisor approves; the time log is posted against the artisan.`),
  ...fig('docs/images/erpnext/erp_15_work_order.png', 'Work order MFG-WO-2026-00009 for 50 trays, linked to the sales order', 6.27, 3.9),
  ...fig('docs/images/erpnext/erp_18_material_issue.png', 'Material transfer for manufacture: boards (with batch numbers), hardware and finishes moved to work in progress', 6.27, 3.9),
  ...fig(TP('p04_artisan'), 'Telegram (real): artisan opens jobs at their workstation, taps the cumulative total, report sent', 5.2, 5.4),
  ...fig(TP('p05_supervisor'), 'Telegram (real): supervisor gets Approve / Reject; approval posts 25/50 and the artisan is told “मंज़ूर हो गया”', 5.2, 5.4),
  ...fig('docs/images/erpnext/erp_06_job_card_section.png', 'Job card time logs posted only after approval, each linked to the artisan', 6.27, 3.9),
  ...fig('docs/images/erpnext/erp_07_job_card_list.png', 'Job card list: every operation of both work orders', 6.27, 3.9),
  H2('F.5 Completion, dispatch, EUDR pack, invoice and payment'),
  P(`When all job cards are complete the work orders produce finished goods after a quality check (1 tray rejected for a finish crack and moved to the Rejected warehouse). The delivery note dispatches 49 trays and 30 key holders. n8n sends the owner a dispatch notice listing the timber lots, and the EUDR due-diligence pack is ready for EU-bound orders. The invoice is raised from the delivery note the same day and the payment is recorded.`),
  ...fig('docs/images/erpnext/erp_25_work_orders_done.png', 'Work orders completed', 6.27, 3.9),
  ...fig('docs/images/erpnext/erp_22_delivery_note.png', 'Delivery note DN-26-00003: 49 TR-02 + 30 HK-01 to C01 (completed)', 6.27, 3.9),
  ...fig('docs/images/pages/dispatch_notice.png', 'Dispatch notice (signed link): goods, vehicle, invoice and the timber lots inside', 3.2, 6),
  ...fig('docs/images/pages/eudr_pack.png', 'EUDR due-diligence pack: complete – ready for the importer; species, country, plot GPS, harvest, transit pass, moisture per lot; CSV and GeoJSON downloads', 6.27, 7),
  ...fig('docs/images/erpnext/erp_23_sales_invoice_paid.png', 'Sales invoice SINV-26-00005 raised the same day as dispatch – Paid', 6.27, 3.9),
  ...fig('docs/images/erpnext/erp_24_payment_entry.png', 'Payment entry ACC-PAY-2026-00003: ₹41,420 received (NEFT)', 6.27, 3.9),
  ...fig('docs/images/pages/dashboard_done.png', 'Owner dashboard after dispatch: order 100% made, 99% delivered (1 tray still open)', 6.27, 7),
  ...table(['Trace (R3)', 'Result'], [['TR-02 on DN-26-00003 ← MFG-WO-2026-00009 ← MAT-STE-00017', 'lot WD01-S01-261110 (6 boards, S01 opening lot, moisture 16%, transit UP-TP-261110)'],
    ['TR-02 on DN-26-00003 ← MFG-WO-2026-00009 ← MAT-STE-00017', 'lot WD01-S02-261204 (4 boards, S02 via PR-26-00013, moisture 14%, transit UP-TP-261204)']], [3, 3.6], { size: 16 }),
  tcap('Dispatch traced back to timber lots (test_spine step 9)'));

add(H1('Appendix G. Telegram bot – every feature (real screenshots)'),
  P(`All screenshots were taken from the live bot @bdtgrp_bot through Telegram Web on 7 December 2026. One phone plays every role in the demo with /as owner, /as supervisor and /as artisan; in real use each person has their own phone and the role comes from their Telegram ID stored on their ERPNext employee record.`),
  ...table(['Role', 'Command / trigger', 'What happens', 'Rule'], [
    ['Anyone', '/start', 'Shows the Telegram ID to register', '–'], ['Owner', '/dashboard', 'Signed link to the live dashboard', 'R5'], ['Owner', '/orders, Confirm / Change, /date', 'Orders waiting for a date; earlier dates refused', 'R1, R5'],
    ['Owner', '/link', 'Resend a supplier confirmation link', 'R2'], ['Owner', 'Late-supplier alert: Switch / Keep', 'Draft PO to the backup supplier with the reason', 'R2, R5'], ['Owner, supervisor', '/labels', 'QR labels for timber lots', 'R3'],
    ['Owner, supervisor', '/jobs', 'Shop-floor overview, every step of every order', 'R4'], ['Supervisor', '/pending, Approve / Reject', 'Post or reject artisan counts', 'R4'],
    ['Artisan', '/jobs or /kaam, count buttons, photo', 'Report cumulative progress with optional photo proof', 'R4'], ['Artisan', '/problem', 'Instant alert to supervisor and owner', 'R4'],
    ['Owner, accountant', '/dues, reminder buttons, statement', 'Day-15/45 reminders, MSMED interest statement', 'R5'], ['Owner', '/cost', 'Profit per order: estimate vs actual', 'R5'],
    ['Owner, accountant', '/cash', '13-week cash forecast with stress test', 'R5'], ['Owner, supervisor, accountant', '/wages', 'Piece-rate wages from approved work', 'R4'],
    ['Owner', '/eudr', 'EU deforestation data pack per dispatch', 'R3'], ['Owner', '/usage', 'Who is using the system (adoption)', '–'], ['Owner', '/score', 'Before / after scorecard', '–'],
    ['Owner', '/hold, /resume, /cancelorder', 'Pause, resume or cancel an order with a reason', 'R5'], ['Owner', '09:00 digest (Make.com)', 'Orders, purchases, approvals, money, cash low point', 'R5'],
    ['Everyone', 'Any question, /ask, voice note', 'AI assistant reads live ERPNext data (read-only, role-filtered)', 'R4, R5']], [1.3, 1.9, 2.8, 0.6], { size: 16 }),
  tcap('Every bot feature by role'),
  ...fig(TP('p01_menu_dashboard'), 'Owner menu and /dashboard', 5.2, 5.4), ...fig(TP('p02_orders_link'), '/orders and /link (supplier confirmation link)', 5.2, 5.4),
  ...fig(TP('p03_labels_jobs'), '/labels (QR labels) and /jobs (shop floor overview)', 5.2, 5.4), ...fig(TP('p06_pending_problem'), '/pending (Ajay’s 15/30 from the app) and an artisan /problem alert', 5.2, 5.4),
  ...fig(TP('p07_cost_wages'), '/cost (profit per order) and /wages (piece-rate)', 5.2, 5.4), ...fig(TP('p08_dues_cash'), '/dues (money to collect) and /cash (13-week forecast)', 5.2, 5.4),
  ...fig(TP('p09_digest_score'), '09:00 morning digest and /score', 5.2, 5.4), ...fig(TP('p10_eudr_usage'), '/eudr and /usage (adoption)', 5.2, 5.4),
  ...fig(TP('p11_hold_resume'), '/hold and /resume with a reason', 5.2, 5.4), ...fig(TP('p12_ai'), 'AI assistant: English and Hindi questions answered from live ERPNext data', 5.2, 5.4),
  ...fig('docs/images/report_crops/shivTelegramRouter.png', 'n8n Telegram router: one webhook, identity from Telegram ID, role menus, all handlers', 3.6, 1.2));

add(H1('Appendix H. Shivalik Karigar App (demo app)'),
  P(`Until the Power Apps app is finished, a demo web app (docs/demo_app/index.html) shows the same channel. It calls exactly the same n8n endpoints the Power Automate flows use, so its behaviour is identical. Differences: the demo picks a user from a list (Power Apps uses the trusted Microsoft sign-in mapped to an employee in a SharePoint list), and the API key is entered on the device instead of being held in Power Automate.`),
  ...table(['Endpoint (POST, x-api-key)', 'Used by', 'Returns / does'], [
    ['/webhook/mobile-jobs {employee}', 'PA1 / My jobs', 'Open jobs at the artisan’s workstation that are ready (earlier steps done)'],
    ['/webhook/mobile-progress {employee, job_card, qty, problem}', 'PA2 / Report progress', 'Cumulative count → Awaiting review → Telegram Approve/Reject to supervisor; 400/403/404/409 refusals'],
    ['/webhook/mobile-office {employee}', 'PA3 / Office view', 'Orders with state, dues with MSMED interest, approvals waiting']], [2.6, 1.4, 2.6], { size: 16 }),
  tcap('App endpoints'),
  ...fig('docs/images/demo_app_screens.png', 'Demo app with live data: home, my jobs, report progress (cumulative), office money view', 6.27, 3.4),
  ...fig('docs/images/report_crops/shivPA2mobileProgress.png', 'n8n bridge for the app: progress → ERPNext + Telegram', 4.8, 1.5),
  P('Test on 7 Dec 2026: Ajay Gupta (HR-EMP-00008, Finishing) reported 15/30 on PO-JOB00004 from the app; the supervisor received it on Telegram (/pending) and the office view listed it under approvals.'),
  ...placeholder('Power Apps (team build): published app on a phone', 'Insert when the Power Apps app is finished', 2.6));

add(H1('Appendix I. More ERPNext screens'),
  ...fig('docs/images/erpnext/erp_01_workspace.png', 'Manufacturing workspace', 6.27, 3.9), ...fig('docs/images/erpnext/erp_19_item_tr02.png', 'Item TR-02', 6.27, 3.9),
  ...fig('docs/images/erpnext/erp_04_bom_tr02_section.png', 'BOM TR-02 operations on workstations', 6.27, 3.9), ...fig('docs/images/erpnext/erp_21_supplier_list.png', 'Suppliers S01–S06', 6.27, 3.9),
  ...fig('docs/images/erpnext/erp_14_work_order_list.png', 'Work order list', 6.27, 3.9), ...fig('docs/images/erpnext/erp_11_employee_section.png', 'Employee with Telegram ID, bot role and workstation', 6.27, 3.9),
  ...fig('docs/images/erpnext/erp_13_stock_projected.png', 'Stock Projected Qty', 6.27, 3.9));

add(H1('Appendix J. Institutional voids, stakeholders and regulation'),
  ...table(['Institutional void', 'Effect on Shivalik', 'How the solution fills it'], [
    ['No enforceable supplier commitments', 'Late timber found too late', 'Signed confirmation link; reliability per supplier (R2)'], ['Weak payment enforcement, buyer power', '60 debtor days', 'Day-15/45 reminders; MSMED interest statements'],
    ['No affordable origin certification', 'Cannot prove legal timber', 'Lot passport, QR labels, EUDR pack (R3)'], ['Middlemen hold market information', 'Weak bargaining, stale quotes', 'Status link; cost-rise alert; profit per order'],
    ['No formal labour records; low digital literacy', 'Pay disputes, attrition', 'Approved counts → piece-rate sheet; Hindi buttons, voice'], ['No IT staff for micro firms', 'Systems fade', 'Cloud tools, champion, adoption watch']], [2.2, 1.8, 2.8], { size: 16 }),
  tcap('Institutional voids'),
  ...table(['Stakeholder', 'Hurdle', 'How it is overcome'], [
    ['Owner', 'No time; distrusts systems that decide', 'One tap; system suggests (R5); digest, dashboard, AI'], ['Supervisor', 'Extra work', 'Approve/Reject buttons; champion with alerts'],
    ['Artisans', 'Literacy, surveillance fear, pay disputes', 'Hindi buttons, voice; no time tracking; transparent pay'], ['Accountant', 'Retyping, chasing payments', 'Same-day invoice; reminders and statements ready'],
    ['Suppliers', 'Will not log in', 'One signed link'], ['Distributor', 'Unreliable dates', 'Dates only after a check; status link'], ['EU buyer', 'Legal-origin proof', 'EUDR pack'],
    ['Technical', 'Internet, free tiers, region blocks', 'Cloud, paper fallback, paid server, AI relay']], [1.3, 2.3, 3.2], { size: 16 }),
  tcap('Stakeholder hurdles'),
  ...table(['Regulation', 'Requirement', 'Evolution', 'Response'], [
    ['EUDR (EU 2023/1115, amended 2025/2650)', 'Deforestation-free proof with plot GPS', 'Large operators 30 Dec 2026, small 30 Jun 2027', 'Lot passport + EUDR pack'],
    ['MSMED Act s.15–16; IT Act s.43B(h)', 'Pay MSMEs within 45 days or owe interest', 'Not tax-deductible for late buyers since FY 2023-24', 'Reminders; interest statements'],
    ['GST e-invoicing', 'Above ₹5 crore turnover', 'Threshold falling', 'India Compliance app ready'], ['DPDP Act 2023 / Rules 2025', 'Consent and purpose limits', 'Phased over 18 months', 'Minimal data; paid AI key in production'],
    ['Code on Wages 2019', 'Piece rates ≥ minimum wage', 'In force Nov 2025', 'Wage sheet for checking'], ['UP timber transit rules', 'Transit pass or exemption', 'Paper-based', 'Pass number per lot']], [1.7, 1.6, 1.6, 1.9], { size: 16 }),
  tcap('Regulatory requirements'));

add(H1('Appendix K. Operations, hosting and incidents'),
  ...table(['Component', 'Where', 'Notes'], [
    ['ERPNext v16', 'Frappe Cloud (bdt-grp-project.m.frappe.cloud)', 'System of record; API token used only by n8n'], ['n8n 2.42.7', 'Render free plan, Singapore; data in Supabase Postgres', '25 workflows; secrets in environment variables'],
    ['Telegram bot', '@bdtgrp_bot', 'Webhook with secret token'], ['Make.com', 'Scenario “Owner morning digest (09:00)”', 'Calls the digest webhook daily'],
    ['Gemini AI relay', 'Vercel project shivalik-ai-relay (US, iad1)', 'Pass-through; stores no keys'], ['Demo app', 'docs/demo_app/index.html', 'Same endpoints as Power Apps']], [1.4, 2.6, 2.6], { size: 16 }),
  tcap('Where everything runs'),
  ...table(['Date', 'Incident', 'Cause', 'Fix'], [
    ['6 Dec', 'AI answered in Hinglish to an English question', 'Previous chat turn in Hinglish', 'Reply in the language of the latest message'],
    ['7 Dec', 'AI unavailable on the live server (HTTP 400)', 'Google blocks the Render server’s location for the Gemini API', 'Requests routed through a small Vercel relay in the US'],
    ['7 Dec', 'Free AI quota exhausted after a few questions', 'Per-minute limit per model', 'Fallback chain gemini-3.6-flash → 3.5-flash → 3.7-flash'],
    ['7 Dec', 'Production completion refused (overlap, missing account)', 'Drying station capacity 1; workstation costs need an expense account in v16', 'Drying capacity 10; costs booked to Expenses Included In Valuation']], [0.7, 2, 2, 2], { size: 16 }),
  tcap('Incidents found by testing and how they were fixed'),
  ...table(['Test (7 Dec)', 'Result'], [['Production → dispatch → invoice → payment → trace (test_spine steps 7–9)', '8/8 pass'], ['Every Telegram command as owner/supervisor/artisan (16 screens)', 'Pass'],
    ['Demo app: jobs, report 15/30, office view', 'Pass'], ['AI on live bot via relay (English and Hindi)', 'Pass'], ['ERPNext screenshots via login (25+)', 'Done']], [4.6, 2]),
  tcap('Tests on 7 December'),
  ...table(['Video', 'Length', 'Content'], [['reports/Shivalik_Demo_Video.mp4', '3:50, voice-over', 'Short demo for the report link'],
    ['reports/Shivalik_Full_Walkthrough.mp4', '10:54, captions', 'Full walkthrough: 8 chapters incl. dispatch, every Telegram feature, live demo app']], [2.6, 1.2, 2.8]),
  tcap('Demonstration videos'));

const doc = new Document({
  creator: 'BDT Group', title: 'Digitizing Local Manufacturing through Cloud ERP Integration – Shivalik Woodcraft Works', description: 'Group report, Building Digital Transformation',
  styles: {
    default: { document: { run: { font: FONT, size: 21, color: C.ink } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 34, bold: true, color: C.wood }, paragraph: { spacing: { before: 0, after: 200 }, keepNext: true, outlineLevel: 0, border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: C.teak, space: 4 } } } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 26, bold: true, color: C.teak }, paragraph: { spacing: { before: 280, after: 120 }, keepNext: true, outlineLevel: 1 } },
      { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 22, bold: true, color: C.green }, paragraph: { spacing: { before: 200, after: 80 }, keepNext: true, outlineLevel: 2 } },
    ],
  },
  numbering: { config: [
    { reference: 'bul', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } }, run: { color: C.teak } } },
      { level: 1, format: LevelFormat.BULLET, text: '–', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 1080, hanging: 270 } } } }] },
    ...['num', 'num2', 'num3', 'num4', 'refs'].map(r => ({ reference: r, levels: [{ level: 0, format: LevelFormat.DECIMAL, text: r === 'refs' ? '[%1]' : '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 400 } } } }] })),
  ] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1440, bottom: 1300, left: 1440, right: 1440, header: 600, footer: 600 } }, titlePage: true },
    headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: C.line, space: 4 } }, children: [new TextRun({ text: 'Shivalik Woodcraft Works · Digitizing local manufacturing through cloud ERP', size: 16, color: C.muted })] })] }), first: new Header({ children: [new Paragraph({ children: [] })] }) },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: 'Page ', size: 16, color: C.muted }), new TextRun({ children: [PageNumber.CURRENT], size: 16, color: C.muted }), new TextRun({ text: ' of ', size: 16, color: C.muted }), new TextRun({ children: [PageNumber.TOTAL_PAGES], size: 16, color: C.muted })] })] }), first: new Footer({ children: [new Paragraph({ children: [] })] }) },
    children: body,
  }],
});
const OUT = path.join(ROOT, 'reports', 'Shivalik_BDT_Report.docx');
Packer.toBuffer(doc).then(b => { fs.writeFileSync(OUT, b); console.log('wrote', OUT, Math.round(b.length / 1024), 'KB;', figNo, 'figures,', tabNo, 'tables'); });
