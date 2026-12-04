// ---- shared for web views (dashboard, lot passport, QR labels, dispatch notice) ----
const vtok = s => crypto.createHmac('sha256', $env.SUPPLIER_LINK_SECRET).update('view:' + s).digest('hex').slice(0, 20);
const qs = o => Object.entries(o).map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(v)}`).join('&');
const vlink = (path, key, params) => `${$env.PUBLIC_URL}/webhook/${path}?${qs({ ...params, t: vtok(key) })}`;
const vreq = $input.first().json, vq = vreq.query || {};
const vok = key => vq.t === vtok(key);
const html = (http_status, h) => [{ json: { http_status, html: h } }];
const denied = () => html(403, page('Link not valid', '<div class="card">This link is not valid. Ask Shivalik for a new one.</div>'));
const wide = h => h.replace('max-width:480px', 'max-width:960px');
const bar = (v, max, color) => `<div style="background:#9993;border-radius:6px;height:10px;margin-top:4px"><div style="width:${max ? Math.min(100, Math.round(v / max * 100)) : 0}%;height:10px;border-radius:6px;background:${color || 'var(--accent)'}"></div></div>`;
const traceWO = async woName => { // R3: work order -> timber batches issued (material transfer) -> lot passport
  const out = [];
  const ses = await rlist('Stock Entry', [['work_order', '=', woName], ['purpose', '=', 'Material Transfer for Manufacture'], ['docstatus', '=', 1]], ['name']);
  for (const se of ses) {
    const d = await rget('Stock Entry', se.name);
    for (const it of d.items.filter(i => /^(WD|PL)-/.test(i.item_code))) {
      let bs = [];
      if (it.serial_and_batch_bundle) bs = (await rget('Serial and Batch Bundle', it.serial_and_batch_bundle)).entries.map(e => [e.batch_no, Math.abs(e.qty)]);
      else if (it.batch_no) bs = [[it.batch_no, it.qty]];
      for (const [b, q] of bs) out.push({ batch: b, item: it.item_code, qty: q, issue: se.name });
    }
  }
  return out;
};
