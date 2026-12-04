// N2b: the supplier opens the signed link and sees a phone-friendly form for the PO (no login, no ERP access).
const q = $input.first().json.query || {};
if (!q.po || q.t !== tok(q.po)) return [{ json: { http_status: 403, html: page('Link not valid', '<div class="card">This link is invalid. Please ask Shivalik for a new one.</div>') } }];
let po;
try { po = await rget('Purchase Order', q.po); } catch (e) { return [{ json: { http_status: 404, html: page('Order not found', '<div class="card">This order no longer exists.</div>') } }]; }
if (po.docstatus !== 1) return [{ json: { http_status: 410, html: page('Order closed', '<div class="card">This order was cancelled.</div>') } }];
const lines = po.items.map((it, i) => `<tr><td>${esc(it.item_code)}<br><span class="muted">${esc((it.description || '').slice(0, 60))}</span></td>
<td><label>Qty you will supply (${esc(it.stock_uom)})<input type="number" name="qty_${i}" min="0" max="${it.stock_qty}" step="any" value="${it.stock_qty}" required></label></td></tr>`).join('');
const prev = po.shivalik_supplier_confirmed_date ? `<p class="muted">Previously confirmed: ${esc(po.shivalik_supplier_confirmed_date)} (${esc(po.shivalik_confirmation_status)})</p>` : '';
const body = `<div class="card"><b>${esc(po.name)}</b> · ${esc(po.supplier)}<br>Needed by <b>${esc(po.shivalik_need_date || po.schedule_date)}</b>${prev}</div>
<form method="POST" action="${$env.PUBLIC_URL}/webhook/n2-supplier" class="card">
<input type="hidden" name="po" value="${esc(po.name)}"><input type="hidden" name="t" value="${esc(q.t)}">
<table>${lines}</table>
<label>Date you will deliver<input type="date" name="date" value="${esc(po.schedule_date)}" min="${iso(new Date())}" required></label>
<label>Note (optional)<textarea name="note" rows="2" placeholder="e.g. truck leaves Dehradun at 6 am"></textarea></label>
<button type="submit">Confirm</button></form>`;
return [{ json: { http_status: 200, html: page('Confirm your delivery', body) } }];
