// N1 step 2 (R1): create the order as a DRAFT with no promised date, run the material + capacity check, suggest a date.
const it = $input.first().json;
if (!it.ok) return [{ json: it }];
const p = it.payload;
const today = new Date();
const provisional = iso(new Date(today.getTime() + 60 * 864e5)); // ERPNext needs a date on save; never promised

const sp = await rlist('Item Price', [['price_list', '=', 'Standard Selling'], ['item_code', 'in', p.items.map(i => i.sku)]], ['item_code', 'price_list_rate']);
const rate = Object.fromEntries(sp.map(x => [x.item_code, x.price_list_rate]));
const so = await rins('Sales Order', {
  customer: p.distributor_id, company: COMPANY, transaction_date: iso(today), po_no: p.order_ref, shivalik_external_ref: p.order_ref,
  delivery_date: provisional, set_warehouse: FG, selling_price_list: 'Standard Selling', order_type: 'Sales',
  shivalik_promise_status: 'Awaiting material check', shivalik_check_summary: 'Provisional placeholder date only - NOT promised (R1).',
  items: p.items.map(i => ({ item_code: i.sku, qty: i.qty, rate: rate[i.sku], warehouse: FG, delivery_date: provisional })) });

// --- material need from default BOMs, workstation load from BOM routing ---
const need = {}, load = {}; let waitH = 0;
for (const i of p.items) {
  const b = (await rlist('BOM', [['item', '=', i.sku], ['is_default', '=', 1], ['docstatus', '=', 1]]))[0];
  const bom = await rget('BOM', b.name);
  for (const c of bom.items) need[c.item_code] = (need[c.item_code] || 0) + c.stock_qty / bom.quantity * i.qty;
  for (const o of bom.operations) {
    if ((o.description || '').includes('Waiting')) { waitH = Math.max(waitH, o.time_in_mins / 60); continue; }
    load[o.workstation] = (load[o.workstation] || 0) + o.time_in_mins * i.qty / bom.quantity;
  }
}
const have = Object.fromEntries((await rlist('Bin', [['warehouse', '=', RM]], ['item_code', 'actual_qty'])).map(b => [b.item_code, b.actual_qty]));
const short = {};
for (const [k, v] of Object.entries(need)) { const s = Math.round((v - (have[k] || 0)) * 1000) / 1000; if (s > 1e-6) short[k] = s; }

// --- supplier options for each shortage (price, MOQ, lead from Item Price notes) ---
const options = [];
let matReady = today;
if (Object.keys(short).length) {
  const offers = await rlist('Item Price', [['price_list', '=', 'Standard Buying'], ['item_code', 'in', Object.keys(short)]], ['item_code', 'supplier', 'price_list_rate', 'note']);
  for (const [code, qty] of Object.entries(short)) {
    let best = null;
    for (const o of offers.filter(x => x.item_code === code)) {
      const moq = Number(((o.note || '').match(/MOQ ([\d.]+)/) || [])[1] || 0), lead = Number(((o.note || '').match(/lead (\d+)/) || [])[1] || 0);
      const oq = Math.max(qty, moq), arrives = wdAdd(today, lead);
      const opt = { item: code, supplier: o.supplier, order_qty: oq, price: o.price_list_rate, total: oq * o.price_list_rate, lead_wd: lead, arrives: iso(arrives) };
      options.push(opt);
      if (!best || lead < best.lead_wd) best = opt;
    }
    if (best && new Date(best.arrives) > matReady) matReady = new Date(best.arrives);
  }
}
const caps = Object.fromEntries((await rlist('Workstation', [], ['name', 'production_capacity'])).map(w => [w.name, (w.production_capacity || 1) * 8 * 60 * 0.85]));
let bott = ['none', 0];
for (const [w, m] of Object.entries(load)) { const days = m / (caps[w] || 408); if (days > bott[1]) bott = [w, days]; }
const prodDays = Math.ceil(bott[1]) + Math.ceil(waitH / 24) + 1;
const suggested = wdAdd(matReady, prodDays);
const summary = (Object.keys(short).length ? 'Shortages: ' + Object.entries(short).map(([k, v]) => `${k} ${v}`).join(', ') : 'No shortages')
  + `. Materials ready ${iso(matReady)} (fastest suppliers). Bottleneck ${bott[0]} ${bott[1].toFixed(1)} days + drying ${waitH} h + 1 day pack = ${prodDays} working days. Suggested ${iso(suggested)}.`;

await rupd('Sales Order', so.name, { shivalik_promise_status: 'Date suggested', shivalik_suggested_date: iso(suggested), shivalik_check_summary: summary });
return [{ json: { ok: true, so: so.name, payload: p, short, options, suggested: iso(suggested), summary, bottleneck: bott[0] } }];
