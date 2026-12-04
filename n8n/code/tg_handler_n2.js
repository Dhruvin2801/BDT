// ---------- N2: owner decides on a late supplier: switch to backup (draft PO) or keep (R2, R5) ----------
if (cb && /^n2[sk]\|/.test(cb.data || '')) {
  if (role !== 'Owner') { await say('Only the owner chooses suppliers (R5).'); return [{ json: { route: 'n2-denied' } }]; }
  const [k, poName, sup] = cb.data.split('|');
  const po = await rget('Purchase Order', poName);
  await tg('editMessageReplyMarkup', { chat_id: chat, message_id: msg.message_id, reply_markup: { inline_keyboard: [] } });
  if (k === 'n2k') {
    await rcomment('Purchase Order', poName, `N2: owner ${emp.employee_name} chose to KEEP ${po.supplier} despite the late confirmation (${po.shivalik_supplier_confirmed_date}).`);
    await say(`OK, keeping ${po.supplier} for ${poName}. Check affected order dates.`);
    return [{ json: { route: 'n2-keep' } }];
  }
  const items = [];
  for (const it of po.items) {
    const o = (await rlist('Item Price', [['price_list', '=', 'Standard Buying'], ['item_code', '=', it.item_code], ['supplier', '=', sup]], ['price_list_rate', 'note']))[0];
    if (!o) continue;
    const moq = Number(((o.note || '').match(/MOQ ([\d.]+)/) || [])[1] || 0), lead = Number(((o.note || '').match(/lead (\d+)/) || [])[1] || 0);
    items.push({ item_code: it.item_code, qty: Math.max(it.stock_qty, moq), uom: it.stock_uom, conversion_factor: 1, rate: o.price_list_rate,
      schedule_date: iso(wdAdd(new Date(), lead)), warehouse: it.warehouse });
  }
  if (!items.length) { await say(`${sup} has no price on file for these items.`); return [{ json: { route: 'n2-noprice' } }]; }
  const npo = await rins('Purchase Order', { supplier: sup, company: COMPANY, transaction_date: iso(new Date()),
    schedule_date: items.map(i => i.schedule_date).sort().pop(), shivalik_need_date: po.shivalik_need_date || po.schedule_date,
    shivalik_confirmation_status: 'Not sent', items,
    shivalik_choice_reason: `Owner ${emp.employee_name} switched from ${po.supplier} (${poName}) because it confirmed ${po.shivalik_supplier_confirmed_date} against need ${po.shivalik_need_date || po.schedule_date}.` });
  await rcomment('Purchase Order', poName, `N2: owner switched to ${sup}; draft ${npo.name} created. Close this PO once ${sup} confirms.`);
  await say(`🔁 Draft ${npo.name} created for ${sup} (${items.map(i => `${i.item_code} ${i.qty}`).join(', ')}).\nSubmit it in ERPNext; its supplier link will come to you automatically.\n${ERP}/app/purchase-order/${npo.name}`);
  return [{ json: { route: 'n2-switch', new_po: npo.name } }];
}
