// N5: owner's morning digest. Triggered at 09:00 IST by Make.com (GET /webhook/n5-digest?send=1); returns the numbers as JSON too (R5: owner decides).
const req = $input.first().json, q = req.query || {};
if ((req.headers || {})['x-api-key'] !== ($env.MOBILE_API_KEY || $env.N1_API_KEY)) return [{ json: { http_status: 401, response: { error: 'Invalid or missing x-api-key header' } } }];
const today = iso(new Date());
const waitOwner = await rlist('Sales Order', [['docstatus', '=', 0], ['shivalik_promise_status', '=', 'Date suggested']], ['name', 'customer']);
const openSO = await rlist('Sales Order', [['docstatus', '=', 1], ['status', 'not in', ['Completed', 'Closed']]], ['name', 'customer', 'delivery_date', 'per_delivered']);
const lateSO = openSO.filter(s => s.delivery_date < today);
const dueSoon = openSO.filter(s => s.delivery_date >= today && s.delivery_date <= iso(wdAdd(new Date(), 3)));
const openPO = await rlist('Purchase Order', [['docstatus', '=', 1], ['status', 'not in', ['Completed', 'Closed']], ['per_received', '<', 100]],
  ['name', 'supplier', 'schedule_date', 'shivalik_confirmation_status']);
const unconfirmed = openPO.filter(p => (p.shivalik_confirmation_status || '') !== 'Confirmed on time');
const latePO = openPO.filter(p => p.schedule_date < today);
const review = await rlist('Job Card', [['docstatus', '=', 0], ['shivalik_review_status', '=', 'Awaiting review']], ['name']);
const problems = await rlist('Job Card', [['docstatus', '=', 0], ['shivalik_problem', 'is', 'set']], ['name']);
const inv = await rlist('Sales Invoice', [['docstatus', '=', 1], ['outstanding_amount', '>', 0]], ['name', 'customer', 'due_date', 'posting_date', 'outstanding_amount']);
const age = d => Math.floor((new Date(today) - new Date(d)) / 864e5);
const recv = inv.reduce((a, i) => a + i.outstanding_amount, 0);
const over45 = inv.filter(i => age(i.posting_date) > 45);
const over15 = inv.filter(i => age(i.posting_date) > 15 && age(i.posting_date) <= 45);
const d = { date: today, orders_waiting_owner: waitOwner.length, open_orders: openSO.length, late_orders: lateSO.length,
  due_in_3_days: dueSoon.length, open_pos: openPO.length, pos_unconfirmed: unconfirmed.length, pos_late: latePO.length,
  jobs_awaiting_review: review.length, jobs_with_problem: problems.length, receivables: recv,
  invoices_15_45_days: over15.length, invoices_over_45_days: over45.length };
const lines = [`☀️ Good morning — Shivalik digest ${nice(today)}`, '',
  `🧾 Orders: ${d.open_orders} open · ${d.late_orders} late · ${d.due_in_3_days} due in 3 days`,
  `⏳ Waiting for YOUR date decision: ${d.orders_waiting_owner}${waitOwner.length ? ' (' + waitOwner.map(s => s.name).join(', ') + ')' : ''}`,
  `🚚 Purchase orders: ${d.open_pos} open · ${d.pos_unconfirmed} not confirmed · ${d.pos_late} late`,
  `👷 Job reports to approve: ${d.jobs_awaiting_review} · problems: ${d.jobs_with_problem}`,
  `💰 To collect: ${rs(recv)} · 15–45 days: ${d.invoices_15_45_days} · over 45 days (MSMED interest risk): ${d.invoices_over_45_days}`];
const cf = await cashForecast();
d.cash_low = Math.round(cf.low.bal); d.cash_low_week = cf.low.week; d.cash_runs_out_week = cf.firstNeg;
lines.push(`💵 Cash low point next 13 weeks: ${rs(d.cash_low)} (week ${cf.low.week})${cf.firstNeg ? ' ⚠️ runs out in week ' + cf.firstNeg : ''}`);
if (lateSO.length) lines.push('', '⚠️ Late: ' + lateSO.map(s => `${s.name} (${s.customer})`).join(', '));
const text = lines.join('\n');
if (q.send === '1') for (const c of await chatsFor('Owner')) await tg('sendMessage', { chat_id: c, text });
return [{ json: { http_status: 200, response: { ...d, text, sent: q.send === '1' } } }];
