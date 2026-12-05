// ---------- P1/P2 owner tools: receivables reminders, profit per order, EUDR pack, usage, order hold/cancel ----------
const ownerOnly = async what => { if (role === 'Owner') return false; await say(`Only the owner can ${what} (R5).`); return true; };
if (cb && (cb.data || '').startsWith('rcv|')) {
  if (await ownerOnly('approve payment reminders')) return [{ json: { route: 'rcv-denied' } }];
  const [, k, invName, stage] = cb.data.split('|');
  await tg('editMessageReplyMarkup', { chat_id: chat, message_id: msg.message_id, reply_markup: { inline_keyboard: [] } });
  if (k === 's') { await say(`⏸ Not sent. ${invName} will be proposed again tomorrow.`); return [{ json: { route: 'rcv-skip' } }]; }
  const inv = await rget('Sales Invoice', invName);
  const st = stage === '45' ? 'Day 45 sent' : 'Day 15 sent';
  await rupd('Sales Invoice', invName, { shivalik_reminder_stage: st,
    shivalik_reminder_log: `${inv.shivalik_reminder_log || ''}\n${iso(new Date())}: ${st}, approved by ${emp.employee_name}`.trim() });
  await rcomment('Sales Invoice', invName, `P1: ${st} reminder approved by ${emp.employee_name} via Telegram.`);
  const url = vlinkB('statement', 'stmt:' + inv.customer, { c: inv.customer });
  await say(`✅ Reminder approved. Forward this to ${inv.customer}:\n\n` +
    `Namaste, a gentle reminder that ${rs(inv.outstanding_amount)} on invoice ${invName} is ${stage === '45' ? 'now past the 45-day MSMED limit' : 'due'}. ` +
    `Your statement: ${url}\nThank you – Shivalik Woodcraft Works`, { disable_web_page_preview: true });
  return [{ json: { route: 'rcv-approve', inv: invName, stage } }];
}
if (text === '/dues' || (cb && cb.data === 'menu|dues')) {
  if (role !== 'Owner' && role !== 'Accountant') { await say('Only the owner and accountant see receivables.'); return [{ json: { route: 'dues-denied' } }]; }
  const inv = await ageing();
  const sum = b => inv.filter(i => i.band === b).reduce((a, i) => a + i.outstanding_amount, 0);
  const byC = {}; inv.forEach(i => { byC[i.customer] = (byC[i.customer] || 0) + i.outstanding_amount; });
  const tot = inv.reduce((a, i) => a + i.outstanding_amount, 0);
  await say(`💰 To collect: ${rs(tot)}\n0–15 days: ${rs(sum('0-15'))}\n15–45 days: ${rs(sum('15-45'))}\nover 45 days: ${rs(sum('45+'))} · MSMED interest accrued ${rs(inv.reduce((a, i) => a + i.interest, 0))}\n\n` +
    Object.entries(byC).sort((a, b) => b[1] - a[1]).map(([c, v]) => `• ${c}: ${rs(v)} (${tot ? Math.round(v / tot * 100) : 0}% of dues)`).join('\n'),
    { reply_markup: { inline_keyboard: Object.keys(byC).slice(0, 6).map(c => [{ text: `📄 Statement for ${c}`, callback_data: `stm|${c}`.slice(0, 64) }]) } });
  return [{ json: { route: 'dues' } }];
}
if (cb && (cb.data || '').startsWith('stm|')) {
  if (role !== 'Owner' && role !== 'Accountant') return [{ json: { route: 'stm-denied' } }];
  const c = cb.data.slice(4);
  await say(`📄 Statement for ${c} (forward it):\n${vlinkB('statement', 'stmt:' + c, { c })}`, { disable_web_page_preview: true });
  return [{ json: { route: 'stm' } }];
}
if (text.startsWith('/cost') || (cb && cb.data === 'menu|cost')) {
  if (await ownerOnly('see costing')) return [{ json: { route: 'cost-denied' } }];
  const so = text.split(/\s+/)[1];
  if (so) { const r = await orderCost(so);
    await say(`🧮 ${r.so} · ${r.customer}\nValue ${rs(r.revenue)}\nEstimated cost ${rs(r.est)} (margin ${r.est_margin}%)\nActual so far ${rs(r.actual)} = material ${rs(r.mat)} + labour ${rs(r.lab)}` +
      (r.variance === null ? '\nProduction not started yet.' : `\nVariance vs estimate: ${r.variance > 0 ? '+' : ''}${r.variance}%${Math.abs(r.variance) > 10 ? ' ⚠️ re-check the costing basis' : ''}`)); }
  await say(`🧮 Profit per order (all orders):\n${vlinkB('job-cost', 'cost', {})}`, { disable_web_page_preview: true });
  return [{ json: { route: 'cost' } }];
}
if (text.startsWith('/eudr')) {
  if (role !== 'Owner' && role !== 'Supervisor') { await say('Only owner/supervisor share export packs.'); return [{ json: { route: 'eudr-denied' } }]; }
  let dn = text.split(/\s+/)[1];
  if (!dn) dn = ((await rlist('Delivery Note', [['docstatus', '=', 1]], ['name'], { order_by: 'creation desc', limit_page_length: 1 }))[0] || {}).name;
  if (!dn) { await say('No dispatches yet. Format: /eudr MAT-DN-2026-00001'); return [{ json: { route: 'eudr-none' } }]; }
  await say(`🌳 EUDR due-diligence pack for ${dn} (forward to the exporter):\n${vlinkB('eudr', 'eudr:' + dn, { dn })}`, { disable_web_page_preview: true });
  return [{ json: { route: 'eudr' } }];
}
if (text === '/usage' || (cb && cb.data === 'menu|usage')) {
  if (await ownerOnly('see system usage')) return [{ json: { route: 'usage-denied' } }];
  const ppl = await usage();
  await say('📈 System use, last 14 days:\n' + ppl.map(p => `${p.idle_h === null || p.idle_h > 48 ? '🔴' : '🟢'} ${p.employee_name} (${p.shivalik_bot_role}${p.shivalik_champion ? ', champion' : ''}): ${p.actions_14d} actions, last ${p.last ? p.last.slice(5, 16) : 'never'}`).join('\n') +
    '\n\nThe champion gets a daily alert when someone with work waiting goes quiet for 48 h.');
  return [{ json: { route: 'usage' } }];
}
if (text.startsWith('/cash') || (cb && cb.data === 'menu|cash')) {
  if (role !== 'Owner' && role !== 'Accountant') { await say('Only the owner and accountant see the cash forecast.'); return [{ json: { route: 'cash-denied' } }]; }
  const f = await cashForecast();
  await say(`💵 Cash, next 13 weeks\nOpening ${rs(f.opening)} (${f.openingSource})\nLowest ${rs(Math.round(f.low.bal))} in week ${f.low.week} (${nice(f.low.start)})${f.firstNeg ? `\n⚠️ Runs out in week ${f.firstNeg} unless new orders are booked or dues collected` : ''}\n\n${vlinkB('cash-forecast', 'cash', {})}`, { disable_web_page_preview: true });
  return [{ json: { route: 'cash' } }];
}
if (text.startsWith('/wages')) {
  if (role !== 'Owner' && role !== 'Supervisor' && role !== 'Accountant') { await say('Wages are for owner, supervisor and accountant.'); return [{ json: { route: 'wages-denied' } }]; }
  await say(`🧾 Piece-rate wages this month (approved work only):\n${vlinkB('wages', 'wages', {})}`, { disable_web_page_preview: true });
  return [{ json: { route: 'wages' } }];
}
if (text.startsWith('/score')) {
  if (await ownerOnly('see the scorecard')) return [{ json: { route: 'score-denied' } }];
  await say(`📏 Before / after scorecard (live):\n${vlinkB('scorecard', 'score', {})}`, { disable_web_page_preview: true });
  return [{ json: { route: 'score' } }];
}
if (/^\/(hold|resume|cancelorder)\b/.test(text)) {
  if (await ownerOnly('hold or cancel orders')) return [{ json: { route: 'hold-denied' } }];
  const [cmd, soName, ...why] = text.split(/\s+/);
  if (!soName) { await say('Format: /hold SAL-ORD-2026-00004 buyer asked to wait\n/resume SAL-ORD-2026-00004\n/cancelorder SAL-ORD-2026-00004 reason'); return [{ json: { route: 'hold-format' } }]; }
  const so = await rget('Sales Order', soName).catch(() => null);
  if (!so) { await say(`${soName} not found.`); return [{ json: { route: 'hold-bad' } }]; }
  const reason = why.join(' ') || 'no reason given';
  try {
    if (cmd === '/cancelorder') {
      if (so.docstatus === 1) await erp('POST', '/api/method/frappe.client.cancel', { doctype: 'Sales Order', name: soName });
      else { await say(`${soName} is a draft – use /hold instead.`); return [{ json: { route: 'cancel-draft' } }]; }
    } else {
      if (so.docstatus !== 1) { await say(`${soName} is not confirmed yet – nothing to hold.`); return [{ json: { route: 'hold-draft' } }]; }
      await erp('POST', '/api/method/erpnext.selling.doctype.sales_order.sales_order.update_status', { status: cmd === '/hold' ? 'On Hold' : 'Draft', name: soName });
    }
  } catch (e) { await say(`❌ ERPNext refused: ${erpMsg(e)}`); return [{ json: { route: 'hold-refused', err: erpMsg(e) } }]; }
  const what = cmd === '/hold' ? 'put ON HOLD' : cmd === '/resume' ? 'resumed' : 'CANCELLED';
  if (cmd !== '/cancelorder') await rupd('Sales Order', soName, { shivalik_hold_reason: `${iso(new Date())} ${what} by ${emp.employee_name}: ${reason}` });
  await rcomment('Sales Order', soName, `Order ${what} by ${emp.employee_name} via Telegram: ${reason}`);
  await say(`✅ ${soName} ${what}.${cmd === '/cancelorder' ? ' Its work orders stay as they are – stop them in ERPNext if production started.' : ''}`);
  for (const c of await chatsFor('Supervisor')) if (String(c) !== String(chat)) await tg('sendMessage', { chat_id: c, text: `📌 ${soName} (${so.customer}) ${what} by the owner: ${reason}` });
  return [{ json: { route: 'hold', cmd } }];
}
