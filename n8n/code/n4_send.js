// N4 (every 5 min): each new submitted Delivery Note -> signed dispatch-notice link to the owner to forward to the distributor.
const dns = await rlist('Delivery Note', [['docstatus', '=', 1], ['creation', '>', iso(new Date(Date.now() - 14 * 864e5))]], ['name', 'customer', 'grand_total', 'posting_date']);
const owners = await chatsFor('Owner'); const sent = [];
for (const dn of dns) {
  const done = await rlist('Comment', [['reference_doctype', '=', 'Delivery Note'], ['reference_name', '=', dn.name], ['content', 'like', 'N4:%']], ['name']);
  if (done.length) continue;
  const l = vlink('n4-dispatch', 'dn:' + dn.name, { dn: dn.name });
  await rcomment('Delivery Note', dn.name, `N4: dispatch notice link created: ${l}`);
  for (const c of owners) await tg('sendMessage', { chat_id: c, disable_web_page_preview: true,
    text: `🚚 Dispatched ${dn.name} to ${dn.customer} (${rs(dn.grand_total)}).\nForward this notice to the distributor (goods, timber lots, invoice, due date):\n${l}` });
  sent.push(dn.name);
}
return [{ json: { sent } }];
