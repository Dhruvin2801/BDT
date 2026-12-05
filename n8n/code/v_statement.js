// P1a Buyer statement page (owner forwards the signed link): outstanding invoices, days, MSMED interest, how to pay.
const c = vq.c || '';
if (!vok('stmt:' + c)) return denied();
const today = iso(new Date());
const inv = (await ageing()).filter(i => i.customer === c).sort((a, b) => b.age - a.age);
const tot = inv.reduce((a, i) => a + i.outstanding_amount, 0), intr = inv.reduce((a, i) => a + i.interest, 0);
let h = `<div class="card"><table><tr><td class="muted">To</td><td><b>${esc(c)}</b></td></tr><tr><td class="muted">As of</td><td>${nice(today)}</td></tr>
<tr><td class="muted">Outstanding</td><td><b>${rs(tot)}</b></td></tr>${intr ? `<tr><td class="muted">MSMED interest accrued</td><td class="warn">${rs(intr)}</td></tr>` : ''}</table></div>`;
h += `<div class="card"><h3>Invoices</h3><table>${inv.map(i => `<tr><td><b>${esc(i.name)}</b><br><span class="muted">${nice(i.posting_date)} · ${i.age} days · due by ${nice(i.appointed)}</span></td><td style="text-align:right">${rs(i.outstanding_amount)}${i.interest ? `<br><span class="warn">+${rs(i.interest)}</span>` : ''}</td></tr>`).join('') || '<tr><td>Nothing outstanding – thank you!</td></tr>'}</table></div>`;
h += `<div class="card"><p class="muted">Under the MSMED Act 2006 (s.15–16) a buyer must pay a registered micro/small supplier within the agreed period (max 45 days, 15 days if none agreed). After that, compound interest with monthly rests at three times the RBI bank rate (${(MSMED_RATE * 100).toFixed(2)}% p.a. used here) is payable. From FY 2023-24, sums owed beyond these limits are also not deductible for the buyer until paid (Income Tax s.43B(h)).</p>
<p class="muted">Please pay by bank transfer quoting the invoice number. Questions: reply to the person who sent you this link.</p></div>`;
return html(200, page('Statement of account', h));
