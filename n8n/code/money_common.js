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
    const bom = (await rlist('BOM', [['item', '=', it.item_code], ['is_default', '=', 1], ['docstatus', '=', 1]], ['name', 'total_cost', 'quantity']))[0];
    if (bom) est += bom.total_cost / (bom.quantity || 1) * it.stock_qty;
  }
  const wos = await rlist('Work Order', [['sales_order', '=', soName], ['docstatus', '=', 1]], ['name', 'qty', 'produced_qty']);
  let mat = 0, lab = 0, planned = 0;
  for (const w of wos) {
    const ses = await rlist('Stock Entry', [['work_order', '=', w.name], ['docstatus', '=', 1], ['purpose', '=', 'Material Transfer for Manufacture']], ['name']);
    for (const s of ses) mat += (await rget('Stock Entry', s.name)).items.reduce((a, i) => a + (i.basic_amount || i.amount || 0), 0);
    const jcs = await rlist('Job Card', [['work_order', '=', w.name], ['docstatus', '!=', 2]], ['name', 'hour_rate', 'total_time_in_mins', 'time_required']);
    for (const j of jcs) { lab += (j.hour_rate || 0) * (j.total_time_in_mins || 0) / 60; planned += (j.hour_rate || 0) * (j.time_required || 0) / 60; }
  }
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
