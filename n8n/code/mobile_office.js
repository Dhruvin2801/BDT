// PA3: office screen for Power Apps (owner / supervisor / accountant): orders with status, money to collect, jobs waiting approval.
if (!mauth) return out(401, { status: 'error', message: 'Invalid or missing x-api-key header' });
const emp = await findEmp(mbody);
if (!emp) return out(403, { status: 'error', message: 'This user is not mapped to an active Employee in ERPNext' });
if (!['Owner', 'Supervisor', 'Accountant'].includes(emp.shivalik_bot_role)) return out(403, { status: 'error', message: 'Office screen is for owner, supervisor and accountant' });
const today = iso(new Date());
const sos = await rlist('Sales Order', [['docstatus', '!=', 2], ['status', 'not in', ['Completed', 'Closed']]],
  ['name', 'customer', 'delivery_date', 'docstatus', 'status', 'shivalik_promise_status', 'shivalik_suggested_date', 'grand_total', 'per_delivered', 'shivalik_hold_reason'], { order_by: 'creation desc' });
const orders = sos.map(s => ({ order: s.name, customer: s.customer, value: s.grand_total, delivered_pct: s.per_delivered || 0,
  date: s.docstatus === 1 ? s.delivery_date : s.shivalik_suggested_date || '',
  state: s.docstatus === 0 ? 'Waiting owner date' : s.status === 'On Hold' ? 'On hold' : s.delivery_date < today ? 'Late' : 'Confirmed',
  note: s.shivalik_hold_reason || '' }));
const inv = await ageing();
const dues = inv.map(i => ({ invoice: i.name, customer: i.customer, amount: i.outstanding_amount, days: i.age, band: i.band, interest: i.interest, reminder: i.shivalik_reminder_stage || '' }));
const waiting = await rlist('Job Card', [['docstatus', '=', 0], ['shivalik_review_status', '=', 'Awaiting review']], ['name', 'operation', 'production_item', 'for_quantity', 'shivalik_reported_qty', 'shivalik_reported_by']);
return out(200, { status: 'ok', message: `Office view for ${emp.employee_name}`, employee_name: emp.employee_name, role: emp.shivalik_bot_role,
  orders, dues, to_collect: inv.reduce((a, i) => a + i.outstanding_amount, 0),
  approvals: waiting.map(j => ({ job_card: j.name, operation: j.operation, item: j.production_item, target_qty: j.for_quantity, reported_qty: j.shivalik_reported_qty, reported_by: (j.shivalik_reported_by || '').replace(/\s*\(.*\)$/, '') })) });
