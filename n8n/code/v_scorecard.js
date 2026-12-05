// P3c Before / after scorecard: case-brief baseline, target, and the value measured live from ERPNext now.
if (!vok('score')) return denied();
const s = await scorecard();
const mark = ok => ok === null ? '<span class="muted">to measure</span>' : ok ? '<span style="color:#2f8a46;font-weight:600">✓ on target</span>' : '<span class="warn">not yet</span>';
let h = `<div class="card"><p class="muted">Before = case brief and the synthetic 2025-26 order history (220 orders). Now = measured live from ERPNext. Targets from the project roadmap.</p></div>`;
h += s.map(k => `<div class="card"><b>${esc(k.kpi)}</b><table><tr><td class="muted">Before</td><td>${esc(k.before)}</td></tr><tr><td class="muted">Target</td><td>${esc(k.target)}</td></tr><tr><td class="muted">Now</td><td><b>${esc(k.now)}</b></td></tr><tr><td></td><td>${mark(k.ok)}</td></tr></table></div>`).join('');
return html(200, page('Before / after scorecard', h));
