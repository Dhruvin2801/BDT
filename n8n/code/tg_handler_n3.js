// ---------- N3: artisan progress by Telegram buttons; supervisor approves before anything is posted (R4) ----------
const jobLabel = j => `${j.operation} · ${j.production_item} (${j.shivalik_reported_qty || 0}/${j.for_quantity})`;
const nowStr = d => `${iso(d)} ${d.toTimeString().slice(0, 8)}`;
if (text === '/jobs' || text === '/kaam' || (cb && cb.data === 'n3list')) {
  if (role !== 'Artisan') {
    const all = await rlist('Job Card', [['docstatus', '!=', 2]], ['name', 'operation', 'production_item', 'for_quantity', 'total_completed_qty', 'shivalik_reported_qty', 'shivalik_review_status', 'shivalik_problem', 'work_order', 'docstatus', 'sequence_id'], { order_by: 'work_order asc, sequence_id asc' });
    const wos = [...new Set(all.map(j => j.work_order))];
    const icon = j => j.docstatus === 1 ? '✅' : j.shivalik_problem ? '⚠️' : j.shivalik_review_status === 'Awaiting review' ? '🕒' : (j.total_completed_qty || 0) > 0 ? '🔨' : '⬜';
    const lines = ['🏭 Shop floor now (✅ done · 🔨 in progress · 🕒 waiting your approval · ⚠️ problem · ⬜ not started)'];
    for (const w of wos) {
      const js = all.filter(j => j.work_order === w);
      lines.push('', `${js[0].production_item} × ${js[0].for_quantity} (${w})`);
      for (const j of js) lines.push(`${icon(j)} ${j.operation}: ${j.total_completed_qty || 0}/${j.for_quantity}`);
    }
    await say(lines.join('\n'), { reply_markup: { inline_keyboard: [[{ text: '✅ Pending approvals', callback_data: 'menu|pending' }]] } });
    return [{ json: { route: 'n3-overview' } }];
  }
  const ws = (await rget('Employee', emp.name)).shivalik_workstation;
  const filt = [['docstatus', '=', 0], ['status', '!=', 'Completed']];
  if (role === 'Artisan' && ws) filt.push(['workstation', '=', ws]);
  const jobs = await rlist('Job Card', filt, ['name', 'operation', 'production_item', 'for_quantity', 'shivalik_reported_qty', 'work_order', 'sequence_id'], { order_by: 'creation asc' })
    .then(readyJobs);
  if (!jobs.length) { await say('No open jobs for you right now.\nअभी आपके लिए कोई काम नहीं है।'); return [{ json: { route: 'n3-none' } }]; }
  await say(`Your jobs / आपके काम (${ws || 'all workstations'}):`,
    { reply_markup: { inline_keyboard: jobs.slice(0, 10).map(j => [{ text: jobLabel(j), callback_data: `n3j|${j.name}` }]) } });
  return [{ json: { route: 'n3-list', count: jobs.length } }];
}
if (cb && (cb.data || '').startsWith('n3j|')) {
  if (role !== 'Artisan') { await say('Only artisans report progress. Use /pending to approve.'); return [{ json: { route: 'n3-not-artisan' } }]; }
  const jc = await rget('Job Card', cb.data.split('|')[1]);
  const t = jc.for_quantity, done = jc.shivalik_reported_qty || 0;
  const steps = [...new Set([0.25, 0.5, 0.75, 1].map(f => Math.round(t * f)))].filter(q => q > done && q > 0);
  await say(`${jobLabel(jc)}\nHow many are done IN TOTAL so far?\nअब तक कुल कितने पूरे हुए?`, { reply_markup: { inline_keyboard: [
    steps.map(q => ({ text: q === t ? `✅ All ${q} / सब` : String(q), callback_data: `n3q|${jc.name}|${q}` })),
    [{ text: '⚠️ Problem / समस्या', callback_data: `n3p|${jc.name}` }]] } });
  return [{ json: { route: 'n3-job' } }];
}
if (cb && (cb.data || '').startsWith('n3q|')) {
  const [, jcName, qs] = cb.data.split('|'); const q = Number(qs);
  const jc = await rget('Job Card', jcName);
  await tg('editMessageReplyMarkup', { chat_id: chat, message_id: msg.message_id, reply_markup: { inline_keyboard: [] } });
  if (jc.docstatus !== 0) { await say('This job is already closed. / यह काम बंद हो चुका है।'); return [{ json: { route: 'n3-closed' } }]; }
  if (q <= (jc.shivalik_reported_qty || 0)) {
    await say(`Already reported ${jc.shivalik_reported_qty}. Counts are cumulative, so nothing was added.\nपहले ही दर्ज है, कुछ नहीं जोड़ा गया।`);
    return [{ json: { route: 'n3-repeat' } }];
  }
  try { await rupd('Job Card', jcName, { shivalik_reported_qty: q, shivalik_reported_by: `${emp.employee_name} (${from.id})`, shivalik_review_status: 'Awaiting review' }); }
  catch (e) { await say(`❌ Not saved / दर्ज नहीं हुआ: ${erpMsg(e)}`); return [{ json: { route: 'n3-erp-refused', err: erpMsg(e) } }]; }
  store.lastJob = store.lastJob || {}; store.lastJob[from.id] = jcName;
  await rcomment('Job Card', jcName, `N3: ${emp.employee_name} reported ${q}/${jc.for_quantity} done (cumulative) via Telegram.`);
  for (const c of await chatsFor('Supervisor'))
    if (String(c) === String(chat)) await say('🎭 Demo: the supervisor gets this on their own phone. Send /as supervisor to approve it.');
    else await tg('sendMessage', { chat_id: c, text: `👷 ${emp.employee_name} reports ${q}/${jc.for_quantity} done\n${jc.operation} · ${jc.production_item} · ${jc.work_order}\nNothing is posted until you approve (R4).`,
      reply_markup: { inline_keyboard: [[{ text: '✅ Approve', callback_data: `n3a|${jcName}|${q}` }, { text: '❌ Reject', callback_data: `n3r|${jcName}|${q}` }]] } });
  await say(`📷 Optional: send a photo of the work now as proof. / चाहें तो काम की फोटो भेजें।`);
  await say(`Sent to supervisor ✅ ${q}/${jc.for_quantity}\nसुपरवाइज़र को भेजा गया।`);
  return [{ json: { route: 'n3-report', jc: jcName, q } }];
}
if (cb && (cb.data || '').startsWith('n3p|')) {
  await say(`Type the problem like this / ऐसे लिखें:\n/problem ${cb.data.split('|')[1]} no handles left`);
  return [{ json: { route: 'n3-problem-help' } }];
}
if (text.startsWith('/problem')) {
  const [, jcName, ...rest] = text.split(/\s+/);
  if (!jcName || !rest.length) { await say('Format: /problem PO-JOB00012 what is wrong'); return [{ json: { route: 'n3-problem-format' } }]; }
  await rupd('Job Card', jcName, { shivalik_problem: `${emp.employee_name}: ${rest.join(' ')}` });
  await rcomment('Job Card', jcName, `N3 problem from ${emp.employee_name}: ${rest.join(' ')}`);
  for (const c of [...await chatsFor('Supervisor'), ...await chatsFor('Owner')])
    await tg('sendMessage', { chat_id: c, text: `⚠️ Problem on ${jcName} from ${emp.employee_name}:\n${rest.join(' ')}` });
  await say('Problem sent to supervisor and owner. / समस्या भेज दी गई।');
  return [{ json: { route: 'n3-problem' } }];
}
if (cb && /^n3[ar]\|/.test(cb.data || '')) {
  if (role !== 'Supervisor' && role !== 'Owner') { await say('Only the supervisor can approve progress (R4).'); return [{ json: { route: 'n3-denied' } }]; }
  const [k, jcName, qs] = cb.data.split('|'); const q = Number(qs);
  const jc = await rget('Job Card', jcName);
  await tg('editMessageReplyMarkup', { chat_id: chat, message_id: msg.message_id, reply_markup: { inline_keyboard: [] } });
  const reporter = ((jc.shivalik_reported_by || '').match(/\((\d+)\)$/) || [])[1];
  const logged = (jc.time_logs || []).reduce((a, t) => a + (t.completed_qty || 0), 0);
  if (k === 'n3r') {
    await rupd('Job Card', jcName, { shivalik_review_status: 'Rejected', shivalik_reported_qty: logged });
    await rcomment('Job Card', jcName, `N3: ${emp.employee_name} rejected the report of ${q}; count reset to ${logged}.`);
    await say(`❌ Rejected. ${jcName} stays at ${logged}/${jc.for_quantity}.`);
    if (reporter) await tg('sendMessage', { chat_id: reporter, text: `❌ Supervisor did not accept ${q} on ${jc.operation} · ${jc.production_item}. Please recount.\nदोबारा गिनें।` });
    return [{ json: { route: 'n3-reject' } }];
  }
  const add = q - logged;
  if (add <= 0) { await say(`Already posted up to ${logged}.`); return [{ json: { route: 'n3-already' } }]; }
  const mins = Math.max(1, Math.round((jc.time_required || jc.for_quantity) / jc.for_quantity * add));
  const end = new Date(), start = new Date(end.getTime() - mins * 60000);
  const repName = (jc.shivalik_reported_by || '').replace(/\s*\(.*\)$/, '').trim();
  const repEmp = repName ? (await rlist('Employee', [['employee_name', '=', repName]], ['name']))[0] : null; // piece-rate wages need the artisan on the time log
  const logs = (jc.time_logs || []).concat([{ from_time: nowStr(start), to_time: nowStr(end), time_in_mins: mins, completed_qty: add, ...(repEmp ? { employee: repEmp.name } : {}) }]);
  let closed = false;
  try {
    await rupd('Job Card', jcName, { time_logs: logs, shivalik_review_status: 'Approved' });
    if (q >= jc.for_quantity) { await rsubmit('Job Card', jcName); closed = true; }
  } catch (e) { await say(`❌ ERPNext did not accept the posting: ${erpMsg(e)}`); return [{ json: { route: 'n3-approve-refused', err: erpMsg(e) } }]; }
  await rcomment('Job Card', jcName, `N3: ${emp.employee_name} approved ${q}/${jc.for_quantity}; posted +${add}${closed ? ', job card completed' : ''}.`);
  await say(`✅ Posted ${q}/${jc.for_quantity} on ${jcName}${closed ? ' - job completed' : ''}.`);
  if (reporter) await tg('sendMessage', { chat_id: reporter, text: `✅ Supervisor approved ${q}/${jc.for_quantity} on ${jc.operation} · ${jc.production_item}.\nमंज़ूर हो गया।` });
  return [{ json: { route: 'n3-approve', jc: jcName, posted: add, closed } }];
}
