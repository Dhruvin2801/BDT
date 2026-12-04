// R3 lot passport: who/where/what of a timber lot, and which products were made from it. Opened by scanning the QR label.
const b = vq.b || '';
if (!vok('lot:' + b)) return denied();
let bt; try { bt = await rget('Batch', b); } catch (e) { return html(404, page('Lot not found', '<div class="card">No such lot.</div>')); }
let sup = bt.supplier || '';
if (!sup && bt.reference_doctype === 'Purchase Receipt') sup = (await rget('Purchase Receipt', bt.reference_name)).supplier;
if (!sup) sup = (b.match(/-(S\d+)-/) || [])[1] ? (b.match(/-(S\d+)-/)[1] + ' (opening stock, before the system)') : '';
const qis = await rlist('Quality Inspection', [['batch_no', '=', b], ['docstatus', '=', 1]], ['name', 'status', 'remarks']);
const wos = await rlist('Work Order', [['docstatus', '=', 1]], ['name', 'production_item', 'qty', 'sales_order', 'status']);
const used = [];
for (const w of wos) { const t = (await traceWO(w.name)).filter(x => x.batch === b); if (t.length) used.push({ ...w, qty_used: t.reduce((a, x) => a + x.qty, 0) }); }
const row = (k, v, warn) => `<tr><td class="muted">${k}</td><td class="${warn ? 'warn' : ''}">${esc(v || (warn ? 'Not recorded' : '—'))}</td></tr>`;
let h = `<div class="card"><table>${row('Lot', b)}${row('Material', bt.item)}${row('Supplier', sup)}${row('Received via', bt.reference_name || 'Opening stock')}
${row('Species', bt.shivalik_species, 1)}${row('Origin', bt.shivalik_origin_district, 1)}${row('Transit pass', bt.shivalik_transit_pass, 1)}
${row('VRIKSH / legality ref', bt.shivalik_vriksh_ref)}${row('Harvest period', bt.shivalik_harvest_period)}${row('Seasoned at', bt.shivalik_seasoning_source)}
${row('Moisture at receipt', bt.shivalik_moisture_receipt ? bt.shivalik_moisture_receipt + ' %' : '', 1)}${row('Quality inspection', qis.map(q => q.status + ' ' + q.name).join(', '))}</table></div>`;
const gaps = [bt.shivalik_species, bt.shivalik_origin_district, bt.shivalik_transit_pass].filter(x => !x).length;
h += `<div class="card"><b>${gaps ? '⚠️ Incomplete passport' : '✅ Passport complete'}</b><p class="muted">${gaps ? 'Missing origin data cannot be used for EU (EUDR) export buyers from 30 Dec 2026.' : 'Species, origin and transit pass on record – usable for export due-diligence (EUDR).'}</p></div>`;
h += `<div class="card"><h3>Products made from this lot</h3>${used.map(u => `<p><b>${esc(u.production_item)} × ${u.qty}</b> · ${u.qty_used} boards used<br><span class="muted">${esc(u.name)} · order ${esc(u.sales_order || '')} · ${esc(u.status)}</span></p>`).join('') || '<p class="muted">Not used in production yet.</p>'}</div>`;
return html(200, page('Timber lot passport', h));
