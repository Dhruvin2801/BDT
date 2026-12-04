// Printable QR labels: one per timber lot; scanning opens the lot passport.
if (!vok('qr')) return denied();
const bs = await rlist('Batch', [['item', 'like', 'WD-%']], ['name', 'item', 'batch_qty', 'shivalik_species'], { order_by: 'creation asc' });
const cards = bs.map((b, i) => `<div class="card" style="text-align:center;display:inline-block;width:200px;margin:6px;vertical-align:top"><div id="q${i}" style="display:inline-block"></div><p><b>${esc(b.name)}</b><br><span class="muted">${esc(b.item)} · ${b.batch_qty} left · ${esc(b.shivalik_species || 'species ?')}</span></p><a href="${vlink('lot', 'lot:' + b.name, { b: b.name })}">open passport</a></div>`).join('');
const js = `<script src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js"></script><script>${JSON.stringify(bs.map(b => vlink('lot', 'lot:' + b.name, { b: b.name })))}.forEach((u,i)=>new QRCode(document.getElementById('q'+i),{text:u,width:150,height:150}));</script>`;
return html(200, wide(page('Timber lot QR labels', `<p class="muted">Print and stick on each timber stack. Scan with any phone camera.</p>${cards}${js}`)));
