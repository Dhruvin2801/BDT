// P3a 13-week cash forecast: booked money in (invoices, confirmed orders) vs money out (supplier bills, POs, wages, overhead).
// ?delay=30&c=C01 runs a stress test: what if that customer pays 30 days late.
if (!vok('cash')) return denied();
const f = await cashForecast({ delayCustomer: vq.c || '', delayDays: vq.delay || 0 });
const max = Math.max(...f.weeks.map(w => Math.max(w.tin, w.tout, Math.abs(w.close))), 1);
const col = v => v < 0 ? '#c0392b' : v < f.payroll * 2 ? '#d68910' : '#2f8a46';
const top = (f.weeks.reduce((a, w) => a.concat(w.in.filter(x => x.kind !== 'wages')), []).reduce((m, x) => { const c = x.label.split(' · ')[1] || x.label; m[c] = (m[c] || 0) + x.amt; return m; }, {}));
const totIn = f.weeks.reduce((a, w) => a + w.tin, 0), totOut = f.weeks.reduce((a, w) => a + w.tout, 0);
let h = `<div class="card"><table><tr><td class="muted">Opening cash</td><td style="text-align:right"><b>${rs(f.opening)}</b> <span class="muted">(${f.openingSource})</span></td></tr>
<tr><td class="muted">Money in, 13 weeks</td><td style="text-align:right">${rs(totIn)}</td></tr><tr><td class="muted">Money out, 13 weeks</td><td style="text-align:right">${rs(totOut)}</td></tr>
<tr><td class="muted">Lowest point</td><td style="text-align:right;color:${col(f.low.bal)}"><b>${rs(Math.round(f.low.bal))}</b> in week ${f.low.week} (${nice(f.low.start)})</td></tr>
${f.firstNeg ? `<tr><td class="muted">Cash runs out</td><td style="text-align:right" class="warn">week ${f.firstNeg}</td></tr>` : ''}
${f.possibleCount ? `<tr><td class="muted">Not counted: orders waiting for your date</td><td style="text-align:right">${f.possibleCount} · ${rs(f.possible)}</td></tr>` : ''}</table>
${f.delayC ? `<p class="warn">Stress test: ${esc(f.delayC)} pays ${f.delayDays} days late.</p>` : ''}</div>`;
h += `<div class="card"><h3>Week by week</h3><table><tr><td class="muted">Week of</td><td class="muted">In</td><td class="muted">Out</td><td class="muted">Closing</td></tr>${f.weeks.map((w, i) => `<tr><td>${i + 1} · ${nice(w.start)}</td><td style="color:#2f8a46">${w.tin ? rs(w.tin) : '–'}</td><td>${rs(w.tout)}</td><td style="color:${col(w.close)}"><b>${rs(Math.round(w.close))}</b>${bar(Math.abs(w.close), max, col(w.close))}</td></tr>`).join('')}</table></div>`;
h += `<div class="card"><h3>Where the money comes from</h3>${Object.entries(top).sort((a, b) => b[1] - a[1]).map(([c, v]) => `<div style="margin:6px 0">${esc(c)} <span class="muted">${rs(v)} · ${totIn ? Math.round(v / totIn * 100) : 0}%</span>${bar(v, totIn, '')}</div>`).join('') || '<p class="muted">No booked receipts in the next 13 weeks.</p>'}
${Object.keys(top).length ? `<p><a href="${vlink('cash-forecast', 'cash', { c: Object.entries(top).sort((a, b) => b[1] - a[1])[0][0], delay: 30 })}">Stress test: biggest customer pays 30 days late →</a> · <a href="${vlink('cash-forecast', 'cash', {})}">normal view</a></p>` : ''}</div>`;
h += `<div class="card"><h3>Assumptions (change in n8n settings)</h3><table>
<tr><td class="muted">Customers pay</td><td>${f.cf.custTerms} days after delivery (MSMED limit); overdue invoices ${f.cf.overdueLag} days after reminder</td></tr>
<tr><td class="muted">Suppliers paid</td><td>${f.cf.supTerms} days after delivery date</td></tr>
<tr><td class="muted">Wages / week</td><td>${rs(Math.round(f.payroll))} = 6 days × (artisans ₹${f.cf.artisanDay}, supervisor ₹${f.cf.supDay}, accountant ₹${f.cf.officeDay})</td></tr>
<tr><td class="muted">Overhead / week</td><td>${rs(Math.round(f.overhead))} (₹${f.cf.overheadMonth.toLocaleString('en-IN')}/month)</td></tr></table>
<p class="muted">Counts only business already booked in ERPNext. A real workshop at ₹1.8 crore a year books new orders every week; the demo company has one order, so the curve falls. Use it to see how many weeks booked work covers fixed costs.</p></div>`;
return html(200, wide(page('13-week cash forecast', h)));
