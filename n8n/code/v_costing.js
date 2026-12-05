// P1b Profit per order: quoted price vs estimated cost (BOM) vs actual cost so far (materials issued + approved labour).
if (!vok('cost')) return denied();
const one = vq.so;
const sos = one ? [{ name: one }] : await rlist('Sales Order', [['docstatus', '=', 1]], ['name'], { order_by: 'creation desc', limit_page_length: 20 });
const rows = [];
for (const s of sos) rows.push(await orderCost(s.name));
const flag = r => r.variance === null ? ['#888', 'Not started'] : r.variance > 10 ? ['#c0392b', `Over estimate +${r.variance}%`] : r.variance < -10 ? ['#d68910', `Under estimate ${r.variance}% (check data)`] : ['#2f8a46', `Within ±10% (${r.variance}%)`];
let h = `<div class="card"><p class="muted">Estimate = BOM materials × qty (at "Standard Buying" prices) + planned labour (standard time × workstation rate). Actual = timber/hardware issued to the order's work orders + labour from approved job-card time × workstation hour rate. A gap over 10% means the costing basis is wrong – re-quote new orders.</p></div>`;
h += rows.map(r => { const [col, txt] = flag(r);
  return `<div class="card"><b>${esc(r.so)}</b> · ${esc(r.customer)} <span class="muted">(${esc(r.status)})</span>
<table><tr><td class="muted">Order value</td><td style="text-align:right">${rs(r.revenue)}</td></tr>
<tr><td class="muted">Estimated cost</td><td style="text-align:right">${rs(r.est)} · margin ${r.est_margin}%</td></tr>
<tr><td class="muted">Actual so far</td><td style="text-align:right">${rs(r.actual)} <span class="muted">(material ${rs(r.mat)} + labour ${rs(r.lab)})</span></td></tr>
<tr><td class="muted">Actual margin</td><td style="text-align:right">${r.act_margin === null ? '—' : r.act_margin + '%'}</td></tr></table>
<p style="color:${col};font-weight:600">${txt}</p></div>`; }).join('') || '<div class="card">No confirmed orders yet.</div>';
return html(200, page('Profit per order', h));
