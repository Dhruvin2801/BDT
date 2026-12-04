// ---- N2 helpers: signed supplier links, backup supplier options, mobile page shell ----
const crypto = require('crypto');
const tok = po => crypto.createHmac('sha256', $env.SUPPLIER_LINK_SECRET).update(po).digest('hex').slice(0, 20);
const link = po => `${$env.PUBLIC_URL}/webhook/n2-supplier?po=${encodeURIComponent(po)}&t=${tok(po)}`;
const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const page = (title, body) => `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${esc(title)}</title><style>
:root{--bg:#f6f4ef;--card:#fff;--ink:#1f1f1f;--muted:#666;--accent:#2f6b3a;--warn:#a1520f}
@media (prefers-color-scheme:dark){:root{--bg:#1b1b1a;--card:#262624;--ink:#eee;--muted:#aaa;--accent:#6fbf7d;--warn:#f0a35c}}
body{font-family:system-ui,-apple-system,sans-serif;max-width:480px;margin:0 auto;padding:16px;background:var(--bg);color:var(--ink)}
h1{font-size:20px;margin:8px 0}.card{background:var(--card);border-radius:12px;padding:16px;margin:12px 0;box-shadow:0 1px 3px #0003}
label{display:block;margin-top:12px;font-weight:600}input,textarea{width:100%;padding:12px;font-size:16px;margin-top:4px;border:1px solid #9995;border-radius:8px;box-sizing:border-box;background:var(--card);color:var(--ink)}
button{width:100%;padding:14px;font-size:17px;margin-top:16px;background:var(--accent);color:#fff;border:0;border-radius:10px}
.muted{color:var(--muted);font-size:14px}.warn{color:var(--warn);font-weight:600}table{width:100%;border-collapse:collapse}td{padding:6px 0;border-bottom:1px solid #9993}
</style></head><body><h1>${esc(title)}</h1>${body}<p class="muted">Shivalik Woodcraft Works · demo system (synthetic data)</p></body></html>`;
const backupOptions = async (po, today) => {
  const out = [];
  for (const it of po.items) {
    const offers = await rlist('Item Price', [['price_list', '=', 'Standard Buying'], ['item_code', '=', it.item_code], ['supplier', '!=', po.supplier]], ['supplier', 'price_list_rate', 'note']);
    for (const o of offers) {
      const moq = Number(((o.note || '').match(/MOQ ([\d.]+)/) || [])[1] || 0), lead = Number(((o.note || '').match(/lead (\d+)/) || [])[1] || 0);
      const qty = Math.max(it.stock_qty, moq), arrives = iso(wdAdd(today, lead));
      out.push({ item: it.item_code, supplier: o.supplier, qty, rate: o.price_list_rate, total: qty * o.price_list_rate, arrives,
        meets: !po.shivalik_need_date || arrives <= po.shivalik_need_date });
    }
  }
  return out;
};
// ---- end N2 helpers ----
