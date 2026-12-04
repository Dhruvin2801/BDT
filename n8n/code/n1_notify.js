// N1 step 3 (R5): owner gets the order, shortages, supplier options and the suggested date with Confirm / Change buttons.
const it = $input.first().json;
if (!it.ok) return [{ json: it }];
const lines = [`🧾 New order ${it.so} from ${it.payload.distributor_id} (ref ${it.payload.order_ref})`,
  it.payload.items.map(i => `• ${i.sku} × ${i.qty}`).join('\n'), ''];
if (Object.keys(it.short).length) {
  lines.push('⚠️ Short: ' + Object.entries(it.short).map(([k, v]) => `${k} ${v}`).join(', '));
  for (const code of Object.keys(it.short)) {
    const opts = it.options.filter(o => o.item === code)
      .map(o => `${o.supplier}: ${o.order_qty} @ ${rs(o.price)} = ${rs(o.total)}, arrives ${nice(o.arrives)}`);
    lines.push(`  ${code}: ` + opts.join(' | '));
  }
} else lines.push('✅ All material in stock.');
lines.push('', `📅 Suggested delivery: ${nice(it.suggested)} (bottleneck: ${it.bottleneck})`, 'Nothing is promised to the distributor until you confirm.');
const keyboard = { inline_keyboard: [[{ text: `✅ Confirm ${nice(it.suggested)}`, callback_data: `n1c|${it.so}` }],
  [{ text: '✏️ Change date', callback_data: `n1x|${it.so}` }]] };
const chats = await chatsFor('Owner');
for (const c of chats) await tg('sendMessage', { chat_id: c, text: lines.join('\n'), reply_markup: keyboard });
const statusUrl = `${$env.PUBLIC_URL}/webhook/n1-status?ref=${encodeURIComponent(it.payload.order_ref)}&distributor=${encodeURIComponent(it.payload.distributor_id)}`;
return [{ json: { ...it, http_status: 202, response: { status: 'received', erp_order: it.so, owner_notified: chats.length > 0,
  message: 'Order received. The delivery date will be confirmed by the owner after the material check.', status_url: statusUrl } } }];
