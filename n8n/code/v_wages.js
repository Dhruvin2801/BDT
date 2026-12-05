// P3b Piece-rate wage sheet from supervisor-approved quantities (R4): rate = standard minutes per piece (BOM) x hourly wage / 60.
if (!vok('wages')) return denied();
const now = new Date(), from = vq.from || iso(new Date(now.getFullYear(), now.getMonth(), 1)), to = vq.to || iso(now);
const w = await wagesFor(from, to);
const tot = w.rows.reduce((a, r) => a + r.amt, 0);
let h = `<div class="card"><table><tr><td class="muted">Period</td><td>${nice(from)} – ${nice(to)}</td></tr><tr><td class="muted">Rate basis</td><td>standard minutes per piece (BOM) × ₹${w.pieceHour}/hour</td></tr>
<tr><td class="muted">Total piece-rate pay</td><td><b>${rs(Math.round(tot))}</b></td></tr></table>
<p class="muted">Only quantities the supervisor approved are paid (R4), so every rupee traces to a job card and an approval comment in ERPNext.</p></div>`;
h += w.rows.map(r => `<div class="card"><div style="display:flex;justify-content:space-between"><b>${esc(r.name)}</b><b>${rs(Math.round(r.amt))}</b></div>
<span class="muted">${r.pieces} pieces · ${(r.mins / 60).toFixed(1)} standard hours</span><table>${r.lines.map(l => `<tr><td>${nice(l.date)}</td><td>${esc(l.item)} · ${esc(l.op)}</td><td style="text-align:right">${l.qty} × ₹${l.rate}</td><td style="text-align:right">${rs(Math.round(l.amt))}</td></tr>`).join('')}</table></div>`).join('')
  || '<div class="card">No approved work with a named artisan in this period yet.</div>';
if (w.unattributed.pieces) h += `<div class="card"><b>Not linked to an artisan: ${w.unattributed.pieces} pieces (${rs(Math.round(w.unattributed.amt))})</b><p class="muted">Posted before piece-rate tracking started (test runs). From now on every approval records the artisan on the job-card time log.</p></div>`;
const csv = ['artisan,date,job_card,item,operation,qty,rate,amount'].concat(w.rows.flatMap(r => r.lines.map(l => [r.name, l.date, l.job, l.item, l.op, l.qty, l.rate, Math.round(l.amt)].join(',')))).join('\n');
h += `<div class="card"><a download="piece_rate_${from}_${to}.csv" href="data:text/csv;charset=utf-8,${encodeURIComponent(csv)}">⬇ Download for payroll (CSV)</a></div>`;
return html(200, page('Piece-rate wages', h));
