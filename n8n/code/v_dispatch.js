// N4 dispatch notice page for the distributor: what was sent, which timber lots, invoice and due date.
const dn = vq.dn || '';
if (!vok('dn:' + dn)) return denied();
const d = await rget('Delivery Note', dn);
const sis = await rlist('Sales Invoice Item', [['delivery_note', '=', dn], ['docstatus', '=', 1]], ['parent']).catch(() => []);
let invs = [...new Set(sis.map(s => s.parent))];
if (!invs.length) { const so = (d.items.find(i => i.against_sales_order) || {}).against_sales_order;
  if (so) invs = [...new Set((await rlist('Sales Invoice Item', [['sales_order', '=', so], ['docstatus', '=', 1]], ['parent']).catch(() => [])).map(s => s.parent))]; }
const inv = [];
for (const n of invs) inv.push(await rget('Sales Invoice', n));
const lots = {};
for (const it of d.items) { const so = it.against_sales_order;
  const ws = so ? await rlist('Work Order', [['sales_order', '=', so], ['production_item', '=', it.item_code], ['docstatus', '=', 1]], ['name']) : [];
  for (const w of ws) for (const t of await traceWO(w.name)) (lots[it.item_code] = lots[it.item_code] || new Set()).add(t.batch); }
let h = `<div class="card"><table><tr><td class="muted">Dispatch</td><td><b>${esc(dn)}</b></td></tr><tr><td class="muted">To</td><td>${esc(d.customer)}</td></tr><tr><td class="muted">Date</td><td>${nice(d.posting_date)}</td></tr>
<tr><td class="muted">Vehicle / LR</td><td>${esc(d.vehicle_no || d.lr_no || 'Shared tempo')}</td></tr></table></div>`;
h += `<div class="card"><h3>Goods</h3><table>${d.items.map(it => `<tr><td><b>${esc(it.item_code)}</b> ${esc(it.item_name)}<br><span class="muted">Timber lots: ${[...(lots[it.item_code] || [])].map(b => `<a href="${vlink('lot', 'lot:' + b, { b })}">${esc(b)}</a>`).join(', ') || 'n/a (no timber)'}</span></td><td style="text-align:right">${it.qty}</td></tr>`).join('')}</table></div>`;
h += `<div class="card"><h3>Invoice</h3>${inv.map(i => `<p><b>${esc(i.name)}</b> · ${rs(i.grand_total)}<br><span class="muted">Due ${nice(i.due_date)} · outstanding ${rs(i.outstanding_amount)}</span></p>`).join('') || '<p class="muted">Invoice follows.</p>'}<p class="muted">Payment terms per MSMED Act: within 45 days.</p></div>`;
h += `<div class="card"><h3>EU export (EUDR)</h3><a href="${vlink('eudr', 'eudr:' + dn, { dn })}">Due-diligence pack for these lots (CSV, GeoJSON, print) →</a></div>`;
return html(200, page('Dispatch notice', h));
