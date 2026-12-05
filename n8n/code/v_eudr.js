// P2a EUDR export pack for one dispatch: every timber lot in the goods with the data an EU importer's due-diligence statement needs
// (species, country, plot geolocation, harvest period, legality docs, quantity). Downloads: CSV + GeoJSON (plot points) + this printable page.
const dn = vq.dn || '';
if (!vok('eudr:' + dn)) return denied();
const d = await rget('Delivery Note', dn);
const lots = [];
for (const it of d.items) {
  const so = it.against_sales_order;
  const ws = so ? await rlist('Work Order', [['sales_order', '=', so], ['production_item', '=', it.item_code], ['docstatus', '=', 1]], ['name']) : [];
  for (const w of ws) for (const t of await traceWO(w.name)) {
    const b = await rget('Batch', t.batch);
    lots.push({ product: it.item_code, product_qty: it.qty, lot: t.batch, material: t.item, qty_used: t.qty, species: b.shivalik_species || '',
      country: b.shivalik_harvest_country || '', district: b.shivalik_origin_district || '', lat: b.shivalik_plot_lat || '', lon: b.shivalik_plot_lon || '',
      harvest: b.shivalik_harvest_period || '', transit_pass: b.shivalik_transit_pass || '', legality_ref: b.shivalik_vriksh_ref || '',
      moisture: [b.shivalik_moisture_receipt, b.shivalik_moisture_seasoned, b.shivalik_moisture_dispatch].map(x => x || '–').join(' / ') });
  }
}
const need = ['species', 'country', 'lat', 'lon', 'harvest', 'transit_pass'];
const missing = l => need.filter(k => !l[k]);
const ready = lots.length && lots.every(l => !missing(l).length);
const cols = ['product', 'product_qty', 'lot', 'material', 'qty_used', 'species', 'country', 'district', 'lat', 'lon', 'harvest', 'transit_pass', 'legality_ref', 'moisture'];
const csv = [cols.join(',')].concat(lots.map(l => cols.map(k => `"${String(l[k]).replace(/"/g, '""')}"`).join(','))).join('\n');
const geo = JSON.stringify({ type: 'FeatureCollection', features: lots.filter(l => l.lat && l.lon).map(l => ({ type: 'Feature',
  geometry: { type: 'Point', coordinates: [Number(l.lon), Number(l.lat)] }, properties: { lot: l.lot, species: l.species, harvest: l.harvest, product: l.product } })) });
const dl = (data, type, name, label) => `<a download="${name}" href="data:${type};charset=utf-8,${encodeURIComponent(data)}">${label}</a>`;
let h = `<div class="card"><table><tr><td class="muted">Dispatch</td><td><b>${esc(dn)}</b> · ${nice(d.posting_date)}</td></tr><tr><td class="muted">Buyer</td><td>${esc(d.customer)}</td></tr>
<tr><td class="muted">HS chapter</td><td>4420 (wooden ornaments / boxes) – in EUDR Annex I</td></tr><tr><td class="muted">Status</td><td class="${ready ? '' : 'warn'}">${ready ? '✅ Complete – ready for the importer' : '⚠️ Incomplete – fill the missing lot fields in ERPNext (Batch)'}</td></tr></table>
<p>${dl(csv, 'text/csv', `EUDR_${dn}.csv`, '⬇ Download CSV')} &nbsp; ${dl(geo, 'application/geo+json', `EUDR_${dn}.geojson`, '⬇ Download GeoJSON (plots)')} &nbsp; <a href="javascript:print()">🖨 Print / PDF</a></p></div>`;
h += lots.map(l => `<div class="card"><b>${esc(l.lot)}</b> → ${esc(l.product)} <span class="muted">(${l.qty_used} ${esc(l.material)})</span><table>
${['species', 'country', 'district', 'harvest', 'transit_pass', 'legality_ref'].map(k => `<tr><td class="muted">${k.replace('_', ' ')}</td><td class="${!l[k] && need.includes(k) ? 'warn' : ''}">${esc(l[k] || (need.includes(k) ? 'MISSING' : '—'))}</td></tr>`).join('')}
<tr><td class="muted">plot</td><td class="${l.lat ? '' : 'warn'}">${l.lat ? `${l.lat}, ${l.lon}` : 'MISSING'}</td></tr><tr><td class="muted">moisture % (receipt / seasoned / dispatch)</td><td>${esc(l.moisture)}</td></tr></table>
<a href="${vlink('lot', 'lot:' + l.lot, { b: l.lot })}">Lot passport →</a></div>`).join('') || '<div class="card">No timber lots traced to this dispatch.</div>';
h += `<div class="card"><p class="muted">Regulation (EU) 2023/1115 as amended by 2025/2650: large/medium EU operators from 30 Dec 2026, micro/small from 30 Jun 2027. Shivalik is not the EU operator; this pack gives the exporter/importer the per-lot data (Art. 9: geolocation, country, species, quantity, harvest period, legality evidence). Demo data is synthetic.</p></div>`;
return html(200, page('EUDR due-diligence pack', h));
