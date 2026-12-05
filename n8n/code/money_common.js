// ---- shared: receivables ageing + MSMED interest, costing, usage (prepended where needed) ----
// MSMED Act 2006 s.15/16: pay within the agreed date (max 45 days) or 15 days if none; after that compound interest
// with monthly rests at 3x the RBI bank rate. Bank rate is an env value (RBI_BANK_RATE, %) so it can be updated.
const BANK = Number($env.RBI_BANK_RATE || 5.5);
const MSMED_RATE = 3 * BANK / 100;
const dayDiff = (a, b) => Math.floor((new Date(a) - new Date(b)) / 864e5);
const appointedDay = inv => {
  const cap = iso(new Date(new Date(inv.posting_date).getTime() + 45 * 864e5));
  const d = inv.due_date && inv.due_date > inv.posting_date ? inv.due_date : iso(new Date(new Date(inv.posting_date).getTime() + 15 * 864e5));
  return d > cap ? cap : d;
};
const msmedInterest = (inv, today) => {
  const late = dayDiff(today, appointedDay(inv));
  if (late <= 0) return 0;
  return Math.round(inv.outstanding_amount * (Math.pow(1 + MSMED_RATE / 12, late / 30.4) - 1));
};
const ageing = async () => {
  const today = iso(new Date());
  const inv = await rlist('Sales Invoice', [['docstatus', '=', 1], ['outstanding_amount', '>', 0]],
    ['name', 'customer', 'posting_date', 'due_date', 'outstanding_amount', 'grand_total', 'shivalik_reminder_stage']);
  return inv.map(i => ({ ...i, age: dayDiff(today, i.posting_date), interest: msmedInterest(i, today), appointed: appointedDay(i),
    band: dayDiff(today, i.posting_date) > 45 ? '45+' : dayDiff(today, i.posting_date) > 15 ? '15-45' : '0-15' }));
};
// Costing: estimate = default BOM cost x qty; actual = materials issued to the order's work orders + approved labour (job card time x hour rate)
const orderCost = async soName => {
  const so = await rget('Sales Order', soName);
  let est = 0;
  for (const it of so.items) {
    const bom = (await rlist('BOM', [['item', '=', it.item_code], ['is_default', '=', 1], ['docstatus', '=', 1]], ['name', 'raw_material_cost', 'quantity']))[0];
    if (bom) est += bom.raw_material_cost / (bom.quantity || 1) * it.stock_qty; // materials; planned labour added below
  }
  const wos = await rlist('Work Order', [['sales_order', '=', soName], ['docstatus', '=', 1]], ['name', 'qty', 'produced_qty']);
  let mat = 0, lab = 0, planned = 0, wsRate = null;
  for (const w of wos) {
    const ses = await rlist('Stock Entry', [['work_order', '=', w.name], ['docstatus', '=', 1], ['purpose', '=', 'Material Transfer for Manufacture']], ['name']);
    for (const s of ses) mat += (await rget('Stock Entry', s.name)).items.reduce((a, i) => a + (i.basic_amount || i.amount || 0), 0);
    const jcs = await rlist('Job Card', [['work_order', '=', w.name], ['docstatus', '!=', 2]], ['name', 'hour_rate', 'workstation', 'total_time_in_mins', 'time_required']);
    wsRate = wsRate || Object.fromEntries((await rlist('Workstation', [], ['name', 'hour_rate'])).map(x => [x.name, x.hour_rate || 0]));
    for (const j of jcs) { const hr = j.hour_rate || wsRate[j.workstation] || 0; lab += hr * (j.total_time_in_mins || 0) / 60; planned += hr * (j.time_required || 0) / 60; }
  }
  est += planned; // estimate = BOM materials + planned labour (job-card time required x workstation rate)
  const revenue = so.net_total || so.grand_total;
  const actual = mat + lab;
  return { so: soName, customer: so.customer, status: so.status, revenue, est: Math.round(est), mat: Math.round(mat), lab: Math.round(lab),
    actual: Math.round(actual), est_margin: revenue ? Math.round((revenue - est) / revenue * 100) : 0,
    act_margin: revenue && actual ? Math.round((revenue - actual) / revenue * 100) : null,
    variance: est && actual ? Math.round((actual - est) / est * 100) : null, wos: wos.length };
};
// Adoption: last activity per registered person = newest ERPNext comment that names them (every bot action writes one)
const usage = async () => {
  const people = await rlist('Employee', [['status', '=', 'Active'], ['shivalik_bot_role', 'is', 'set']],
    ['name', 'employee_name', 'shivalik_bot_role', 'shivalik_telegram_id', 'shivalik_champion', 'shivalik_workstation']);
  const since = iso(new Date(Date.now() - 14 * 864e5));
  const cs = await rlist('Comment', [['comment_type', '=', 'Comment'], ['creation', '>=', since]], ['content', 'creation'], { order_by: 'creation desc' });
  return people.map(p => {
    const mine = cs.filter(c => (c.content || '').includes(p.employee_name));
    const last = mine[0] ? mine[0].creation : null;
    return { ...p, actions_14d: mine.length, last, idle_h: last ? Math.round((Date.now() - new Date(last.replace(' ', 'T') + '+05:30')) / 36e5) : null };
  });
};
// ---- end money/usage helpers ----
// ---- P3 helpers: 13-week cash forecast, piece-rate wages, before/after scorecard ----
// All assumptions are env values with defaults taken from the case brief, so they can be changed without code edits.
const NUM = (k, d) => Number($env[k] || d);
const CF = { opening: NUM('CASH_OPENING', 250000), custTerms: NUM('CUSTOMER_TERMS_DAYS', 45), supTerms: NUM('SUPPLIER_TERMS_DAYS', 15),
  overdueLag: NUM('OVERDUE_LAG_DAYS', 14), artisanDay: NUM('ARTISAN_DAY_WAGE', 270), supDay: NUM('SUPERVISOR_DAY_WAGE', 600),
  officeDay: NUM('OFFICE_DAY_WAGE', 500), overheadMonth: NUM('MONTHLY_OVERHEAD', 45000), pieceHour: NUM('PIECE_WAGE_HOUR', 35) };
const addDays = (d, n) => iso(new Date(new Date(d).getTime() + n * 864e5));
const mondayOf = d => { d = new Date(d); const k = (d.getDay() + 6) % 7; return iso(new Date(d.getTime() - k * 864e5)); };
const cashForecast = async (opt = {}) => {
  const t0 = iso(new Date()), w0 = mondayOf(t0), delayC = opt.delayCustomer || '', delayDays = Number(opt.delayDays || 0);
  const weeks = [...Array(13)].map((_, i) => ({ start: addDays(w0, 7 * i), in: [], out: [] }));
  const put = (date, side, label, amt, kind) => {
    if (!(amt > 0)) return; date = date < t0 ? t0 : date;
    const i = Math.floor((new Date(date) - new Date(w0)) / (7 * 864e5)); if (i < 0 || i > 12) return;
    weeks[i][side].push({ label, amt: Math.round(amt), kind });
  };
  const late = c => c === delayC ? delayDays : 0;
  for (const s of await rlist('Sales Invoice', [['docstatus', '=', 1], ['outstanding_amount', '>', 0]], ['name', 'customer', 'due_date', 'outstanding_amount']))
    put(addDays(s.due_date < t0 ? addDays(t0, CF.overdueLag) : s.due_date, late(s.customer)), 'in', `${s.name} · ${s.customer}${s.due_date < t0 ? ' (overdue)' : ''}`, s.outstanding_amount, 'invoice');
  for (const s of await rlist('Sales Order', [['docstatus', '=', 1], ['status', 'not in', ['Completed', 'Closed', 'On Hold']], ['per_billed', '<', 100]], ['name', 'customer', 'delivery_date', 'grand_total', 'per_billed']))
    put(addDays(s.delivery_date, CF.custTerms + late(s.customer)), 'in', `${s.name} · ${s.customer} (to invoice)`, s.grand_total * (1 - (s.per_billed || 0) / 100), 'order');
  for (const p of await rlist('Purchase Invoice', [['docstatus', '=', 1], ['outstanding_amount', '>', 0]], ['name', 'supplier', 'due_date', 'outstanding_amount']))
    put(p.due_date, 'out', `${p.name} · ${p.supplier}`, p.outstanding_amount, 'bill');
  for (const p of await rlist('Purchase Order', [['docstatus', '=', 1], ['status', 'not in', ['Completed', 'Closed', 'On Hold']], ['per_billed', '<', 100]], ['name', 'supplier', 'schedule_date', 'grand_total', 'per_billed']))
    put(addDays(p.schedule_date, CF.supTerms), 'out', `${p.name} · ${p.supplier}`, p.grand_total * (1 - (p.per_billed || 0) / 100), 'po');
  const staff = await rlist('Employee', [['status', '=', 'Active']], ['shivalik_bot_role']);
  const n = r => staff.filter(e => e.shivalik_bot_role === r).length;
  const payroll = 6 * (n('Artisan') * CF.artisanDay + n('Supervisor') * CF.supDay + n('Accountant') * CF.officeDay);
  const overhead = CF.overheadMonth * 12 / 52;
  weeks.forEach(w => { w.out.push({ label: 'Weekly wages (piece-rate estimate)', amt: Math.round(payroll), kind: 'wages' }, { label: 'Rent, power, phone (overhead)', amt: Math.round(overhead), kind: 'overhead' }); });
  const gl = await rlist('GL Entry', [['account', 'in', ['Cash - S']], ['is_cancelled', '=', 0]], ['debit', 'credit']).catch(() => []);
  const glBal = gl.reduce((a, g) => a + g.debit - g.credit, 0);
  let bal = glBal || CF.opening; const openingSource = glBal ? 'ERPNext cash ledger' : 'assumed, set CASH_OPENING';
  let low = { bal: Infinity };
  weeks.forEach((w, i) => { w.tin = w.in.reduce((a, x) => a + x.amt, 0); w.tout = w.out.reduce((a, x) => a + x.amt, 0);
    w.open = bal; bal += w.tin - w.tout; w.close = bal; if (bal < low.bal) low = { bal, week: i + 1, start: w.start }; });
  const firstNeg = weeks.findIndex(w => w.close < 0);
  const drafts = await rlist('Sales Order', [['docstatus', '=', 0], ['shivalik_promise_status', '=', 'Date suggested']], ['name', 'grand_total']);
  return { weeks, opening: glBal || CF.opening, openingSource, low, firstNeg: firstNeg < 0 ? null : firstNeg + 1, payroll, overhead, cf: CF,
    possible: drafts.reduce((a, d) => a + d.grand_total, 0), possibleCount: drafts.length, delayC, delayDays };
};
// Piece-rate: rate per piece = standard minutes per piece (default BOM) x hourly wage / 60. Quantities = supervisor-approved time-log qty.
const wagesFor = async (from, to) => {
  const jcs = await rlist('Job Card', [['docstatus', '!=', 2], ['modified', '>=', from]], ['name', 'operation', 'production_item', 'bom_no', 'work_order']);
  const bomCache = {}, rows = {}, unattributed = { pieces: 0, amt: 0 };
  const emps = await rlist('Employee', [['status', '=', 'Active']], ['name', 'employee_name', 'shivalik_bot_role', 'shivalik_workstation']);
  for (const j of jcs) {
    const jc = await rget('Job Card', j.name);
    let bom = j.bom_no || (await rget('Work Order', j.work_order)).bom_no;
    if (!bomCache[bom]) bomCache[bom] = await rget('BOM', bom);
    const op = (bomCache[bom].operations || []).find(o => o.operation === j.operation);
    if (!op || /Dry/.test(j.operation)) continue;
    const minsPer = op.time_in_mins / (bomCache[bom].quantity || 1), rate = Math.round(minsPer * CF.pieceHour / 60 * 100) / 100;
    for (const t of jc.time_logs || []) {
      const d = (t.from_time || '').slice(0, 10); if (d < from || d > to || !(t.completed_qty > 0)) continue;
      const amt = t.completed_qty * rate;
      if (!t.employee) { unattributed.pieces += t.completed_qty; unattributed.amt += amt; continue; }
      const r = rows[t.employee] = rows[t.employee] || { employee: t.employee, name: (emps.find(e => e.name === t.employee) || {}).employee_name || t.employee, pieces: 0, mins: 0, amt: 0, lines: [] };
      r.pieces += t.completed_qty; r.mins += t.completed_qty * minsPer; r.amt += amt;
      r.lines.push({ date: d, job: j.name, item: j.production_item, op: j.operation, qty: t.completed_qty, rate, amt });
    }
  }
  return { from, to, rows: Object.values(rows).sort((a, b) => b.amt - a.amt), unattributed, pieceHour: CF.pieceHour };
};
// Before / after scorecard: baselines from the case brief and the synthetic 2025-26 history (analytics/out/kpi_baseline.csv); "now" measured live.
const scorecard = async () => {
  const hrs = (a, b) => (new Date(b.replace(' ', 'T')) - new Date(a.replace(' ', 'T'))) / 36e5;
  const out = [];
  const sos = await rlist('Sales Order', [['docstatus', '=', 1]], ['name', 'creation', 'shivalik_promise_status', 'delivery_date']);
  const conf = [];
  for (const s of sos) { const v = (await rlist('Version', [['ref_doctype', '=', 'Sales Order'], ['docname', '=', s.name], ['data', 'like', '%Confirmed by owner%']], ['creation'], { order_by: 'creation asc' }))[0]; if (v) conf.push(hrs(s.creation, v.creation)); }
  const avgH = conf.length ? conf.reduce((a, b) => a + b, 0) / conf.length : 0;
  out.push({ kpi: 'Time to confirm a delivery date', before: '1–2 days', target: 'same day', now: conf.length ? `${avgH < 1 ? Math.max(1, Math.round(avgH * 60)) + ' min' : avgH.toFixed(1) + ' h'} avg (${conf.length} order${conf.length > 1 ? 's' : ''})` : 'no confirmed order yet', ok: conf.length && conf.every(h => h < 24) });
  const checked = sos.filter(s => s.shivalik_promise_status === 'Confirmed by owner').length;
  out.push({ kpi: 'Orders promised only after a material check (R1)', before: '0% (dates from memory); 31% of orders delayed by shortages', target: '100%', now: sos.length ? `${Math.round(checked / sos.length * 100)}% (${checked}/${sos.length})` : '–', ok: checked === sos.length && sos.length > 0 });
  const pos = await rlist('Purchase Order', [['docstatus', '=', 1]], ['name', 'shivalik_confirmation_status']);
  const pc = pos.filter(p => /Confirmed|Changed/.test(p.shivalik_confirmation_status || '')).length;
  out.push({ kpi: 'Supplier dates confirmed in writing (R2)', before: '0% (phone)', target: '100%', now: pos.length ? `${Math.round(pc / pos.length * 100)}% (${pc}/${pos.length})` : '–', ok: pos.length && pc / pos.length >= 0.8 });
  const lateAlerts = pos.filter(p => /late|Changed/i.test(p.shivalik_confirmation_status || '')).length;
  out.push({ kpi: 'Supplier delays known before the due date', before: 'found on the due date (S01 late on 37% of POs)', target: 'alert at confirmation', now: `${lateAlerts} late/changed PO flagged early`, ok: true });
  const rep = await rlist('Comment', [['reference_doctype', '=', 'Job Card'], ['content', 'like', '%reported%done (cumulative)%']], ['reference_name', 'creation']);
  const apr = await rlist('Comment', [['reference_doctype', '=', 'Job Card'], ['content', 'like', '%approved%posted%']], ['reference_name', 'creation']);
  const gaps = apr.map(a => { const r = rep.filter(x => x.reference_name === a.reference_name && x.creation <= a.creation).pop(); return r ? hrs(r.creation, a.creation) : null; }).filter(x => x !== null);
  out.push({ kpi: 'Artisan report → supervisor approval', before: 'end of day, verbal, disputed', target: 'under 4 h, recorded', now: gaps.length ? `${(gaps.reduce((a, b) => a + b, 0) / gaps.length * 60).toFixed(0)} min avg (${gaps.length} reports)` : 'no approvals yet', ok: gaps.length && gaps.every(h => h < 4) });
  const bt = await rlist('Batch', [], ['name', 'shivalik_species', 'shivalik_origin_district', 'shivalik_transit_pass']);
  const full = bt.filter(b => b.shivalik_species && b.shivalik_origin_district && b.shivalik_transit_pass).length;
  out.push({ kpi: 'Timber lots traceable (R3)', before: '0%', target: '100%', now: bt.length ? `${Math.round(full / bt.length * 100)}% (${full}/${bt.length} lots)` : '–', ok: full === bt.length && bt.length > 0 });
  const dns = await rlist('Delivery Note', [['docstatus', '=', 1]], ['name', 'posting_date']);
  const lagD = [];
  for (const d of dns) { const si = (await rlist('Sales Invoice Item', [['delivery_note', '=', d.name], ['docstatus', '=', 1]], ['parent']).catch(() => []))[0]; if (si) { const s = await rget('Sales Invoice', si.parent); lagD.push(dayDiff(s.posting_date, d.posting_date)); } }
  out.push({ kpi: 'Invoice raised after dispatch', before: '3–5 days', target: 'same day', now: lagD.length ? `${(lagD.reduce((a, b) => a + b, 0) / lagD.length).toFixed(1)} days` : 'no dispatch yet', ok: lagD.length && lagD.every(x => x <= 0) });
  const inv = await ageing();
  const over45 = inv.filter(i => i.band === '45+');
  out.push({ kpi: 'Invoices tracked with day-15/45 reminders', before: 'none; debtor days ~60', target: 'every invoice; debtor days 45', now: `${inv.length} open invoices tracked · ${over45.length} over 45 days`, ok: true });
  const ppl = await usage();
  const reg = ppl.filter(p => p.shivalik_telegram_id), active = reg.filter(p => p.idle_h !== null && p.idle_h <= 168);
  out.push({ kpi: 'Registered people active in the last 7 days', before: 'n/a (no system)', target: '≥ 80%', now: reg.length ? `${Math.round(active.length / reg.length * 100)}% (${active.length}/${reg.length})` : 'nobody registered yet', ok: reg.length && active.length / reg.length >= 0.8 });
  out.push({ kpi: 'Owner hours a week on calls and paperwork', before: '12 h', target: '4 h', now: 'measure by owner diary for 2 weeks after go-live', ok: null });
  out.push({ kpi: 'Stock accuracy vs physical count', before: '~70%', target: '95%', now: 'measure by monthly cycle count', ok: null });
  return out;
};
// ---- end P3 helpers ----
