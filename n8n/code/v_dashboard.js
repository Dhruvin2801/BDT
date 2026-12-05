// Owner dashboard (live from ERPNext): orders RAG, shop floor, supplier reliability, receivables ageing, workstation load.
if (!vok('dashboard')) return denied();
const today = iso(new Date()), soon = iso(wdAdd(new Date(), 3));
const sos = await rlist('Sales Order', [['docstatus', '!=', 2], ['status', 'not in', ['Completed', 'Closed']]], ['name', 'customer', 'delivery_date', 'docstatus', 'shivalik_promise_status', 'per_delivered', 'grand_total']);
const jcs = await rlist('Job Card', [['docstatus', '!=', 2]], ['name', 'work_order', 'operation', 'workstation', 'for_quantity', 'total_completed_qty', 'docstatus', 'shivalik_review_status', 'shivalik_problem', 'time_required', 'sequence_id', 'production_item'], { order_by: 'work_order asc, sequence_id asc' });
const wos = await rlist('Work Order', [['docstatus', '=', 1]], ['name', 'sales_order', 'production_item', 'qty', 'status']);
const pos = await rlist('Purchase Order', [['docstatus', '=', 1]], ['name', 'supplier', 'shivalik_confirmation_status', 'per_received', 'status']);
const inv = await rlist('Sales Invoice', [['docstatus', '=', 1], ['outstanding_amount', '>', 0]], ['name', 'customer', 'posting_date', 'outstanding_amount']);
const prog = so => { const w = wos.filter(x => x.sales_order === so).map(x => x.name); const j = jcs.filter(x => w.includes(x.work_order));
  return j.length ? j.reduce((a, x) => a + Math.min(1, (x.total_completed_qty || 0) / x.for_quantity), 0) / j.length : 0; };
const rag = s => s.docstatus === 0 ? ['#888', 'Waiting owner date'] : s.delivery_date < today ? ['#c0392b', 'LATE'] :
  (s.delivery_date <= soon && prog(s.name) < 0.9) ? ['#d68910', 'At risk'] : ['#2f8a46', 'On track'];
const age = d => Math.floor((new Date(today) - new Date(d)) / 864e5);
const buckets = { '0–15 days': 0, '15–45 days': 0, '45+ days (MSMED interest)': 0 };
inv.forEach(i => { const a = age(i.posting_date); buckets[a > 45 ? '45+ days (MSMED interest)' : a > 15 ? '15–45 days' : '0–15 days'] += i.outstanding_amount; });
const recv = inv.reduce((a, i) => a + i.outstanding_amount, 0);
const sup = {}; pos.forEach(p => { const s = sup[p.supplier] = sup[p.supplier] || { on: 0, late: 0, open: 0 };
  const c = p.shivalik_confirmation_status || ''; if (c === 'Confirmed on time') s.on++; else if (/late|Changed/.test(c)) s.late++; else s.open++; });
const load = {}; jcs.filter(j => j.docstatus === 0 && !/Dry/.test(j.operation)).forEach(j => { load[j.workstation] = (load[j.workstation] || 0) + (j.time_required || 0) * (1 - (j.total_completed_qty || 0) / j.for_quantity); });
const maxLoad = Math.max(1, ...Object.values(load));
const tile = (n, l, c) => `<div class="card" style="flex:1;min-width:130px;margin:6px"><div style="font-size:28px;font-weight:700;color:${c || 'inherit'}">${n}</div><div class="muted">${l}</div></div>`;
const late = sos.filter(s => rag(s)[1] === 'LATE').length, risk = sos.filter(s => rag(s)[1] === 'At risk').length;
const waitApp = jcs.filter(j => j.docstatus === 0 && j.shivalik_review_status === 'Awaiting review').length;
const probs = jcs.filter(j => j.docstatus === 0 && j.shivalik_problem);
let h = `<p class="muted">Live from ERPNext · ${new Date().toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })} · refresh to update</p>
<div style="display:flex;flex-wrap:wrap;margin:0 -6px">${tile(sos.length, 'Open orders')}${tile(late, 'Late', late ? '#c0392b' : '')}${tile(risk, 'At risk', risk ? '#d68910' : '')}
${tile(waitApp, 'Reports to approve')}${tile(rs(recv), 'To collect')}${tile(pos.filter(p => !/Confirmed on time/.test(p.shivalik_confirmation_status || '') && p.per_received < 100).length, 'POs not confirmed')}</div>`;
h += `<div class="card"><h3>Orders</h3><table>${sos.map(s => { const [c, t] = rag(s), p = Math.round(prog(s.name) * 100);
  return `<tr><td><b>${esc(s.name)}</b><br><span class="muted">${esc(s.customer)} · ${s.docstatus === 0 ? 'no date yet (R1)' : 'promised ' + nice(s.delivery_date)}</span>${bar(p, 100, c)}<span class="muted">${p}% made · ${Math.round(s.per_delivered || 0)}% delivered</span></td><td style="text-align:right;color:${c};font-weight:700">${t}</td></tr>`; }).join('') || '<tr><td>No open orders</td></tr>'}</table></div>`;
h += `<div class="card"><h3>Shop floor</h3>${[...new Set(jcs.map(j => j.work_order))].map(w => { const js = jcs.filter(j => j.work_order === w);
  return `<p><b>${esc(js[0].production_item)} × ${js[0].for_quantity}</b> <span class="muted">${esc(w)}</span></p>` + js.map(j => {
    const d = j.total_completed_qty || 0, c = j.docstatus === 1 ? '#2f8a46' : j.shivalik_problem ? '#c0392b' : j.shivalik_review_status === 'Awaiting review' ? '#d68910' : 'var(--accent)';
    return `<div style="margin:6px 0"><span>${j.docstatus === 1 ? '✅' : j.shivalik_problem ? '⚠️' : j.shivalik_review_status === 'Awaiting review' ? '🕒' : d ? '🔨' : '⬜'} ${esc(j.operation)}</span> <span class="muted">${d}/${j.for_quantity}</span>${bar(d, j.for_quantity, c)}</div>`; }).join(''); }).join('') || 'No work orders yet.'}</div>`;
if (probs.length) h += `<div class="card"><h3 class="warn">⚠️ Problems reported</h3>${probs.map(j => `<p><b>${esc(j.operation)} · ${esc(j.production_item)}</b><br>${esc(j.shivalik_problem)}</p>`).join('')}</div>`;
h += `<div class="card"><h3>Bottleneck: work left per workstation (minutes)</h3>${Object.entries(load).sort((a, b) => b[1] - a[1]).map(([w, m], i) => `<div style="margin:6px 0">${esc(w)} <span class="muted">${Math.round(m)} min${i === 0 ? ' · bottleneck' : ''}</span>${bar(m, maxLoad, i === 0 ? '#c0392b' : '')}</div>`).join('') || 'Nothing open.'}</div>`;
h += `<div class="card"><h3>Supplier reliability (R2)</h3><table><tr><td class="muted">Supplier</td><td class="muted">On time</td><td class="muted">Late / changed</td><td class="muted">Waiting</td></tr>${Object.entries(sup).map(([s, v]) => `<tr><td><b>${esc(s)}</b></td><td>${v.on}</td><td style="color:${v.late ? '#c0392b' : 'inherit'}">${v.late}</td><td>${v.open}</td></tr>`).join('')}</table></div>`;
h += `<div class="card"><h3>Money to collect: ${rs(recv)}</h3>${Object.entries(buckets).map(([k, v]) => `<div style="margin:6px 0">${k} <span class="muted">${rs(v)}</span>${bar(v, Math.max(1, recv), /45\+/.test(k) ? '#c0392b' : '')}</div>`).join('')}<p class="muted">MSMED Act: buyers must pay within 45 days or owe interest.</p></div>`;
h += `<div class="card"><h3>Timber lots</h3><a href="${vlink('lot-qr', 'qr', {})}">Open QR labels for all lots →</a></div>`;
const ppl = await usage();
const cf = await cashForecast();
h += `<div class="card"><h3>Cash, next 13 weeks</h3><p>Lowest point <b style="color:${cf.low.bal < 0 ? '#c0392b' : '#2f8a46'}">${rs(Math.round(cf.low.bal))}</b> in week ${cf.low.week} (${nice(cf.low.start)})${cf.firstNeg ? ` · <span class="warn">runs out in week ${cf.firstNeg}</span>` : ''}</p><a href="${vlink('cash-forecast', 'cash', {})}">Open cash forecast →</a> · <a href="${vlink('wages', 'wages', {})}">Piece-rate wages →</a> · <a href="${vlink('scorecard', 'score', {})}">Before / after scorecard →</a></div>`;
h += `<div class="card"><h3>Profit per order</h3><a href="${vlink('job-cost', 'cost', {})}">Estimated vs actual cost and margin for every order →</a></div>`;
h += `<div class="card"><h3>Who is using the system (last 14 days)</h3><table><tr><td class="muted">Person</td><td class="muted">Actions</td><td class="muted">Last</td></tr>${ppl.map(p => `<tr><td>${esc(p.employee_name)} <span class="muted">${esc(p.shivalik_bot_role)}${p.shivalik_champion ? ' · champion' : ''}</span></td><td>${p.actions_14d}</td><td style="color:${p.idle_h === null || p.idle_h > 48 ? '#c0392b' : 'inherit'}">${p.last ? p.last.slice(5, 16) : 'never'}</td></tr>`).join('')}</table></div>`;
return html(200, wide(page('Shivalik owner dashboard', h)));
