// N2a (every 5 min): each newly submitted PO gets a signed supplier link; the owner forwards it (WhatsApp/SMS) to the supplier.
const pos = await rlist('Purchase Order', [['docstatus', '=', 1], ['shivalik_confirmation_status', 'in', ['Not sent', '']],
  ['status', 'not in', ['Closed', 'Completed', 'Cancelled']]], ['name', 'supplier', 'schedule_date', 'shivalik_need_date', 'grand_total']);
const owners = await chatsFor('Owner');
const sent = [];
for (const po of pos) {
  const l = link(po.name);
  await rupd('Purchase Order', po.name, { shivalik_confirmation_status: 'Awaiting supplier' });
  await rcomment('Purchase Order', po.name, `N2: supplier confirmation link created: ${l}`);
  for (const c of owners) await tg('sendMessage', { chat_id: c, disable_web_page_preview: true,
    text: `📨 Forward to ${po.supplier} for ${po.name} (${rs(po.grand_total)}, needed by ${po.shivalik_need_date || po.schedule_date}):\n${l}\n\nThe supplier confirms date and quantity; you get an alert if it is late or short.` });
  sent.push(po.name);
}
return [{ json: { sent } }];
