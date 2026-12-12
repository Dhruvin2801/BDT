// Telegram bot router: one webhook for every bot update. Identifies the person by Telegram user ID (Employee record),
// then handles: /start, N1 owner date decisions. (N2 / N3 handlers are added in later sections.)
const req = $input.first().json;
if ((req.headers || {})['x-telegram-bot-api-secret-token'] !== $env.TG_WEBHOOK_SECRET) return [{ json: { route: 'ignored-bad-secret' } }];
const u = req.body || {};
const cb = u.callback_query;
const msg = u.message || (cb && cb.message) || {};
const from = (cb || u.message || {}).from || {};
const chat = (msg.chat || {}).id || from.id;
let text = ((u.message || {}).text || '').trim();
if (cb && cb.data === 'menu|links') text = '/link';
const say = (t, extra = {}) => tg('sendMessage', { chat_id: chat, text: t, ...extra });
if (cb) await tg('answerCallbackQuery', { callback_query_id: cb.id });

let emp = (await rlist('Employee', [['shivalik_telegram_id', '=', String(from.id)]], ['name', 'employee_name', 'shivalik_bot_role']))[0];
let role = emp ? emp.shivalik_bot_role : null;

// ---------- DEMO ONLY: one phone plays every role (switch off with env DEMO_ROLE_SWITCH=off) ----------
const DEMO = $env.DEMO_ROLE_SWITCH === 'on';
const store = $getWorkflowStaticData('global');
store.asRole = store.asRole || {};
const DEMO_EMP = { owner: 'E01', supervisor: 'E02', artisan: 'E05' };
// ---------- role menus: every person sees only their own commands ----------
const MENUS = {
  Owner: ['👑 Owner menu', '/dashboard – live dashboard (orders, shop floor, suppliers, money)', '/orders – orders waiting for your date decision', '/link – get a supplier confirmation link', '/labels – QR labels for timber lots', '/pending – job reports waiting for approval', '/date <order> <YYYY-MM-DD> – set a date yourself', '/dues – money to collect + statements', '/cost [order] – profit per order', '/eudr [dispatch] – EU export pack', '/usage – who is using the system', '/cash – 13-week cash forecast', '/wages – piece-rate wages', '/score – before/after scorecard', '/hold | /resume | /cancelorder <order> <reason>', '💬 Just type a question, /ask, or send a voice note 🎙️ (AI assistant)', '/menu – show this menu'],
  Supervisor: ['🧑‍🔧 Supervisor menu', '/pending – job reports to approve or reject', '/jobs – shop floor overview', '/wages – piece-rate wages', '/dashboard – live dashboard', '/labels – QR labels for timber lots', '💬 Just type a question or send a voice note 🎙️ (AI assistant)', '/menu – show this menu'],
  Artisan: ['🪚 Artisan menu / कारीगर मेनू', '/jobs (/kaam) – my jobs, report how many done / मेरे काम', '📷 after reporting, send a photo as proof / फोटो भेजें', '/problem <job> <text> – report a problem / समस्या बताएं', '🎙️ Or just send a voice note: "20 trays done" / बोलकर बताएं', '/menu – show this menu'],
  Accountant: ['🧾 Accountant menu', '/dues – money to collect + statements', '/cash – 13-week cash forecast', '/wages – piece-rate wages', '💬 Just type a question or send a voice note 🎙️ (AI assistant)', '/menu – show this menu']
};
const BTNS = {
  Owner: [[{ text: '📊 Dashboard', callback_data: 'menu|dash' }, { text: '📋 Orders to decide', callback_data: 'menu|orders' }], [{ text: '✅ Pending approvals', callback_data: 'menu|pending' }, { text: '📨 Supplier links', callback_data: 'menu|links' }], [{ text: '💰 Dues', callback_data: 'menu|dues' }, { text: '🧮 Profit/order', callback_data: 'menu|cost' }, { text: '📈 Usage', callback_data: 'menu|usage' }], [{ text: '💵 Cash 13 weeks', callback_data: 'menu|cash' }]],
  Supervisor: [[{ text: '✅ Pending approvals', callback_data: 'menu|pending' }, { text: '📋 Open jobs', callback_data: 'n3list' }]],
  Artisan: [[{ text: '📋 My jobs / मेरे काम', callback_data: 'n3list' }]],
  Accountant: []
};
const showMenu = r => say((MENUS[r] || ['Menu', '/menu']).join('\n') + (DEMO ? '\n\n🎭 Demo: /as owner | /as supervisor | /as artisan' : ''),
  { reply_markup: { inline_keyboard: BTNS[r] || [] } });
const showPending = async () => {
  const jobs = await rlist('Job Card', [['docstatus', '=', 0], ['shivalik_review_status', '=', 'Awaiting review']],
    ['name', 'operation', 'production_item', 'for_quantity', 'shivalik_reported_qty', 'shivalik_reported_by']);
  if (!jobs.length) { await say('✅ Nothing waiting for approval.'); return; }
  for (const j of jobs) await say(`👷 ${(j.shivalik_reported_by || '').replace(/\s*\(.*\)$/, '')} reports ${j.shivalik_reported_qty}/${j.for_quantity}\n${j.operation} · ${j.production_item} · ${j.name}`,
    { reply_markup: { inline_keyboard: [[{ text: '✅ Approve', callback_data: `n3a|${j.name}|${j.shivalik_reported_qty}` }, { text: '❌ Reject', callback_data: `n3r|${j.name}|${j.shivalik_reported_qty}` }]] } });
};
// Guest demo: anyone not registered (a visitor, the professor) plays the demo company. Owner by default, /as to switch.
const GUEST = DEMO && !emp;
const canSwitch = GUEST || (DEMO && emp && emp.shivalik_bot_role === 'Owner');
if (canSwitch && /^\/as(\s|$)/.test(text)) {
  const want = (text.split(/\s+/)[1] || '').toLowerCase();
  if (!DEMO_EMP[want]) { await say('Demo mode: /as owner | /as supervisor | /as artisan'); return [{ json: { route: 'demo-help' } }]; }
  store.asRole[from.id] = want === 'owner' ? undefined : want;
  const e = (await rlist('Employee', [['employee_number', '=', DEMO_EMP[want]]], ['employee_name', 'shivalik_bot_role', 'shivalik_workstation']))[0];
  await say(`🎭 Demo mode: you are now ${e.employee_name} (${e.shivalik_bot_role}${e.shivalik_workstation ? ', ' + e.shivalik_workstation : ''}).\nSend /as owner to switch back.`);
  await showMenu(e.shivalik_bot_role);
  if (e.shivalik_bot_role === 'Supervisor') await showPending();
  return [{ json: { route: 'demo-as', as: want } }];
}
if (canSwitch && (store.asRole[from.id] || GUEST)) {
  emp = (await rlist('Employee', [['employee_number', '=', DEMO_EMP[store.asRole[from.id] || 'owner']]], ['name', 'employee_name', 'shivalik_bot_role']))[0];
  role = emp.shivalik_bot_role;
}
if (GUEST && /^\/(cancelorder|hold|resume|date)\b/.test(text)) {
  await say('🎭 Guest demo: this command changes live orders, so it is off for guests. Try /dashboard, /orders, /dues, /cash or just ask a question.');
  return [{ json: { route: 'guest-blocked' } }];
}

if (text.startsWith('/start') || text === '/whoami') {
  if (GUEST) {
    await say(`Namaste! 🙏 Welcome to the Shivalik Woodcraft demo.\nYou are trying the bot as ${emp.employee_name} (${role}).\nSwitch roles any time: /as owner | /as supervisor | /as artisan`);
    await showMenu(role); return [{ json: { route: 'guest-start' } }];
  }
  await say(emp ? `Namaste ${emp.employee_name} 🙏 You are registered as ${role}.\nSend /menu to see what you can do.`
    : `Namaste! 🙏 Your Telegram ID is ${from.id}.\nAsk the supervisor to put it in your Employee record in ERPNext (field "Telegram user ID").`);
  return [{ json: { route: 'start', from: from.id } }];
}
if (!emp) { await say('You are not registered yet. Send /start to see your Telegram ID.'); return [{ json: { route: 'unregistered', from: from.id } }]; }
if (text === '/menu' || text === '/help') { await showMenu(role); return [{ json: { route: 'menu' } }]; }
if (text === '/pending' || (cb && cb.data === 'menu|pending')) {
  if (role !== 'Supervisor' && role !== 'Owner') { await say('Only the supervisor approves progress (R4).'); return [{ json: { route: 'pending-denied' } }]; }
  await showPending(); return [{ json: { route: 'pending' } }];
}
if (text === '/orders' || (cb && cb.data === 'menu|orders')) {
  if (role !== 'Owner') { await say('Only the owner decides dates (R5).'); return [{ json: { route: 'orders-denied' } }]; }
  const so = await rlist('Sales Order', [['docstatus', '=', 0], ['shivalik_promise_status', '=', 'Date suggested']], ['name', 'customer', 'shivalik_suggested_date']);
  await say(so.length ? '📋 Waiting for your decision:\n' + so.map(s => `${s.name} · ${s.customer} · suggested ${s.shivalik_suggested_date}`).join('\n') + '\n\nUse the Confirm button on the order message, or /date <order> <YYYY-MM-DD>.' : '✅ No orders waiting for a date.');
  return [{ json: { route: 'orders' } }];
}

// ---------- N1: owner confirms or changes the delivery date (R1, R5) ----------
const confirmOrder = async (soName, date, how) => {
  const d = await rget('Sales Order', soName);
  if (d.docstatus !== 0) return say(`${soName} is already ${d.shivalik_promise_status || 'submitted'} (${d.delivery_date}).`);
  d.items.forEach(i => { i.delivery_date = date; });
  await rupd('Sales Order', soName, { delivery_date: date, items: d.items, shivalik_promise_status: 'Confirmed by owner',
    shivalik_owner_note: `${how} by ${emp.employee_name} via Telegram on ${new Date().toISOString().slice(0, 16)}.` });
  await rsubmit('Sales Order', soName);
  await rcomment('Sales Order', soName, `N1: delivery date ${date} confirmed by ${emp.employee_name} (${how}). Distributor status now shows this date.`);
  return say(`✅ ${soName} confirmed for ${nice(date)}.\nThe distributor's status link now shows this date.`);
};
if (cb && /^n1[cx]\|/.test(cb.data || '')) {
  if (role !== 'Owner') { await say('Only the owner can confirm delivery dates (R5).'); return [{ json: { route: 'n1-denied' } }]; }
  const [kind, soName] = cb.data.split('|');
  const d = await rget('Sales Order', soName);
  await tg('editMessageReplyMarkup', { chat_id: chat, message_id: msg.message_id, reply_markup: { inline_keyboard: [] } });
  if (kind === 'n1c') await confirmOrder(soName, d.shivalik_suggested_date, 'Suggested date accepted');
  else await say(`Reply with:\n/date ${soName} YYYY-MM-DD\n\nThe earliest the material check allows is ${d.shivalik_suggested_date} (R1).`);
  return [{ json: { route: kind, so: soName } }];
}
if (text.startsWith('/date')) {
  if (role !== 'Owner') { await say('Only the owner can set delivery dates (R5).'); return [{ json: { route: 'n1-denied' } }]; }
  const [, soName, date] = text.split(/\s+/);
  if (!soName || !/^\d{4}-\d{2}-\d{2}$/.test(date || '')) { await say('Format: /date SAL-ORD-2026-00001 2026-12-15'); return [{ json: { route: 'n1-format' } }]; }
  const d = await rget('Sales Order', soName);
  if (date < d.shivalik_suggested_date) {
    await say(`❌ ${date} is earlier than the material check allows (${d.shivalik_suggested_date}). Pick that date or later (R1).`);
    return [{ json: { route: 'n1-too-early' } }];
  }
  await confirmOrder(soName, date, 'Date changed');
  return [{ json: { route: 'n1-date', so: soName, date } }];
}

// ---------- later sections: N2 supplier decisions, N3 artisan progress, supervisor review ----------
// @@HANDLERS@@

await showMenu(role);
return [{ json: { route: 'help' } }];
