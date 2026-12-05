// P2b Adoption watch: once a day, anyone registered on the bot with no recorded action for 48 h while they have work waiting
// is flagged to the system champion and the owner (World Bank RCT: use fell 80% -> 35% without a named owner of the system).
const st = $getWorkflowStaticData('global');
const today = iso(new Date());
const force = ($input.first().json.query || {}).force === '1';
if (!force && st.lastRun === today) return [{ json: { skipped: 'already ran today' } }];
st.lastRun = today;
const ppl = await usage();
const openJobs = await rlist('Job Card', [['docstatus', '=', 0], ['status', '!=', 'Completed']], ['workstation']);
const toReview = (await rlist('Job Card', [['docstatus', '=', 0], ['shivalik_review_status', '=', 'Awaiting review']], ['name'])).length;
const hasWork = p => p.shivalik_bot_role === 'Artisan' ? openJobs.some(j => !p.shivalik_workstation || j.workstation === p.shivalik_workstation)
  : p.shivalik_bot_role === 'Supervisor' ? toReview > 0 : false;
const idle = ppl.filter(p => p.shivalik_telegram_id && hasWork(p) && (p.idle_h === null || p.idle_h > 48));
if (idle.length) {
  const text = `📉 System use check: ${idle.length} ${idle.length === 1 ? 'person has' : 'people have'} work waiting but no update in 48 h:\n` +
    idle.map(p => `• ${p.employee_name} (${p.shivalik_bot_role}${p.shivalik_workstation ? ', ' + p.shivalik_workstation : ''}) – last action ${p.last ? p.last.slice(0, 16) : 'never'}`).join('\n') +
    `\n\nPlease check with them today (is the phone working, is the job really stopped?).`;
  const champs = ppl.filter(p => p.shivalik_champion && p.shivalik_telegram_id).map(p => p.shivalik_telegram_id);
  for (const c of [...new Set([...champs, ...await chatsFor('Owner')])]) await tg('sendMessage', { chat_id: c, text });
}
return [{ json: { people: ppl.length, idle: idle.map(p => p.employee_name) } }];
