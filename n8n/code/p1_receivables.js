// P1a Receivables: once a day, invoices crossing day 15 or day 45 are proposed to the OWNER as a reminder (R5: owner approves,
// nothing is sent to the buyer automatically). The owner taps Approve -> gets a statement link (with MSMED interest) to forward.
const st = $getWorkflowStaticData('global');
const today = iso(new Date());
const force = ($input.first().json.query || {}).force === '1';
if (!force && st.lastRun === today) return [{ json: { skipped: 'already ran today' } }];
st.lastRun = today;
const inv = await ageing();
const due = inv.filter(i => (i.age >= 45 && i.shivalik_reminder_stage !== 'Day 45 sent') || (i.age >= 15 && i.age < 45 && !/sent/.test(i.shivalik_reminder_stage || '')));
const owners = await chatsFor('Owner');
for (const i of due) {
  const stage = i.age >= 45 ? 45 : 15;
  const text = `💰 Payment reminder due (${stage === 45 ? 'FINAL – day 45' : 'day 15'})\n${i.customer} · ${i.name}\nOutstanding ${rs(i.outstanding_amount)} · ${i.age} days since invoice` +
    (i.interest ? `\nMSMED interest accrued so far: ${rs(i.interest)} (3× RBI bank rate, compounded monthly)` : '') +
    `\n\nApprove to get a statement link you can forward to the buyer. Nothing is sent without you (R5).`;
  for (const c of owners) await tg('sendMessage', { chat_id: c, text, reply_markup: { inline_keyboard: [[
    { text: '✅ Approve reminder', callback_data: `rcv|a|${i.name}|${stage}` }, { text: '⏸ Not now', callback_data: `rcv|s|${i.name}|${stage}` }]] } });
}
return [{ json: { checked: inv.length, proposed: due.map(i => i.name) } }];
