// P1b Cost alert: a purchase rate more than PRICE_ALERT_PCT (default 10%) above the costing basis (Item Price "Standard Buying",
// which the BOM cost and the order quote were built on) alerts the owner with the margin impact on open orders.
const st = $getWorkflowStaticData('global'); st.alerted = st.alerted || {};
const LIM = Number($env.PRICE_ALERT_PCT || 10);
const since = iso(new Date(Date.now() - 30 * 864e5));
const pos = await rlist('Purchase Order', [['docstatus', '=', 1], ['transaction_date', '>=', since]], ['name', 'supplier']);
const sent = [];
for (const p of pos) {
  const d = await rget('Purchase Order', p.name);
  for (const it of d.items) {
    const key = `${p.name}|${it.item_code}`;
    if (st.alerted[key]) continue;
    const base = (await rlist('Item Price', [['item_code', '=', it.item_code], ['price_list', '=', 'Standard Buying']], ['price_list_rate']))[0];
    if (!base || !base.price_list_rate) continue;
    const rate = it.rate / (it.conversion_factor || 1);
    const pct = Math.round((rate - base.price_list_rate) / base.price_list_rate * 100);
    if (pct <= LIM) continue;
    st.alerted[key] = iso(new Date());
    const extra = Math.round((rate - base.price_list_rate) * it.stock_qty);
    const text = `📈 Cost alert: ${it.item_code} bought at ${rs(Math.round(rate))} vs costing basis ${rs(base.price_list_rate)} (+${pct}%)\n${p.name} · ${p.supplier} · extra cost ${rs(extra)} on this order.\n\nQuotes built on the old price are losing margin. Options: update the price list and re-quote new orders; check /cost for each open order.`;
    for (const c of await chatsFor('Owner')) await tg('sendMessage', { chat_id: c, text });
    sent.push(key);
  }
}
return [{ json: { checked: pos.length, alerts: sent } }];
