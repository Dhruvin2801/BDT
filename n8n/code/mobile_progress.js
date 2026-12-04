// PA2: operator submits cumulative progress (or a problem). Nothing is posted to ERP time logs until the supervisor approves (R4).
if (!mauth) return out(401, { status: 'error', message: 'Invalid or missing x-api-key header' });
const emp = await findEmp(mbody);
if (!emp) return out(403, { status: 'error', message: 'This user is not mapped to an active Employee in ERPNext' });
const jcName = String(mbody.job_card || ''), q = Number(mbody.qty), problem = String(mbody.problem || '').trim();
let jc;
try { jc = await rget('Job Card', jcName); } catch (e) { return out(404, { status: 'error', message: `Job card ${jcName} not found` }); }
if (jc.docstatus !== 0) return out(409, { status: 'error', message: 'This job is already closed' });
if (emp.shivalik_bot_role === 'Artisan' && emp.shivalik_workstation && jc.workstation !== emp.shivalik_workstation)
  return out(403, { status: 'error', message: 'This job is not at your workstation' });
const sups = await chatsFor('Supervisor');
if (problem) {
  await rupd('Job Card', jcName, { shivalik_problem: problem });
  await rcomment('Job Card', jcName, `Mobile app: ${emp.employee_name} reported a problem: ${problem}`);
  for (const c of sups) await tg('sendMessage', { chat_id: c, text: `⚠️ Problem (mobile app) from ${emp.employee_name}\n${jc.operation} · ${jc.production_item} · ${jcName}\n${problem}` });
  if (!(q > 0)) return out(200, { status: 'ok', message: 'Problem sent to supervisor' });
}
if (!(q > 0) || q > jc.for_quantity) return out(400, { status: 'error', message: `Quantity must be between 1 and ${jc.for_quantity} (cumulative total done)` });
if (q <= (jc.shivalik_reported_qty || 0)) return out(409, { status: 'error', message: `Already reported ${jc.shivalik_reported_qty}. Counts are cumulative, nothing added.` });
try { await rupd('Job Card', jcName, { shivalik_reported_qty: q, shivalik_reported_by: `${emp.employee_name} (mobile app)`, shivalik_review_status: 'Awaiting review' }); }
catch (e) { return out(409, { status: 'error', message: 'ERPNext refused: ' + erpMsg(e) }); }
await rcomment('Job Card', jcName, `PA2: ${emp.employee_name} reported ${q}/${jc.for_quantity} done (cumulative) via the Power Apps mobile app.`);
for (const c of sups)
  await tg('sendMessage', { chat_id: c, text: `📱 ${emp.employee_name} reports ${q}/${jc.for_quantity} done (mobile app)\n${jc.operation} · ${jc.production_item} · ${jc.work_order}\nNothing is posted until you approve (R4).`,
    reply_markup: { inline_keyboard: [[{ text: '✅ Approve', callback_data: `n3a|${jcName}|${q}` }, { text: '❌ Reject', callback_data: `n3r|${jcName}|${q}` }]] } });
return out(200, { status: 'ok', message: `Sent to supervisor: ${q}/${jc.for_quantity}`, job_card: jcName, reported_qty: q, review_status: 'Awaiting review' });
