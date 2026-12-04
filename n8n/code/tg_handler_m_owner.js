// ---------- owner tools: dashboard link, QR labels, resend supplier link; artisan photo proof ----------
const vlinkB = (path, key, params) => `${$env.PUBLIC_URL}/webhook/${path}?` + Object.entries({ ...params, t: crypto.createHmac('sha256', $env.SUPPLIER_LINK_SECRET).update('view:' + key).digest('hex').slice(0, 20) }).map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(v)}`).join('&');
if (text === '/dashboard' || (cb && cb.data === 'menu|dash')) {
  if (role !== 'Owner' && role !== 'Supervisor') { await say('The dashboard is for the owner and supervisor.'); return [{ json: { route: 'dash-denied' } }]; }
  await say(`📊 Live owner dashboard (orders, shop floor, suppliers, money):\n${vlinkB('owner-dash', 'dashboard', {})}`, { disable_web_page_preview: true });
  return [{ json: { route: 'dash' } }];
}
if (text === '/labels' || (cb && cb.data === 'menu|labels')) {
  if (role !== 'Owner' && role !== 'Supervisor') { await say('Only owner/supervisor print lot labels.'); return [{ json: { route: 'labels-denied' } }]; }
  await say(`🏷️ QR labels for every timber lot (print, stick on the stack, scan to see its passport):\n${vlinkB('lot-qr', 'qr', {})}`, { disable_web_page_preview: true });
  return [{ json: { route: 'labels' } }];
}
if (text.startsWith('/link')) {
  if (role !== 'Owner') { await say('Only the owner sends supplier links.'); return [{ json: { route: 'link-denied' } }]; }
  const po = text.split(/\s+/)[1];
  if (!po) {
    const open = await rlist('Purchase Order', [['docstatus', '=', 1], ['per_received', '<', 100], ['status', 'not in', ['Closed', 'Completed']]], ['name', 'supplier', 'shivalik_confirmation_status']);
    await say(open.length ? 'Tap an order to get its supplier link:' : 'No open purchase orders.', { reply_markup: { inline_keyboard: open.slice(0, 10).map(p => [{ text: `${p.name} · ${p.supplier} · ${p.shivalik_confirmation_status || ''}`, callback_data: `lnk|${p.name}` }]) } });
    return [{ json: { route: 'link-list' } }];
  }
}
if (text.startsWith('/link ') || (cb && (cb.data || '').startsWith('lnk|'))) {
  if (role !== 'Owner') { await say('Only the owner sends supplier links.'); return [{ json: { route: 'link-denied' } }]; }
  const po = cb && cb.data.startsWith('lnk|') ? cb.data.slice(4) : text.split(/\s+/)[1];
  const p = await rget('Purchase Order', po).catch(() => null);
  if (!p || p.docstatus !== 1) { await say(`${po} is not a submitted purchase order.`); return [{ json: { route: 'link-bad' } }]; }
  await say(`📨 Forward to ${p.supplier} for ${p.name}:\n${link(p.name)}`, { disable_web_page_preview: true });
  return [{ json: { route: 'link' } }];
}
// artisan photo proof: a photo sent after a report is attached to that job card in ERPNext
if (u.message && u.message.photo) {
  const jcName = (store.lastJob || {})[from.id];
  if (role !== 'Artisan' || !jcName) { await say('To attach a photo: first report a job with /jobs, then send the photo. / पहले काम दर्ज करें, फिर फोटो भेजें।'); return [{ json: { route: 'photo-nojob' } }]; }
  const ph = u.message.photo[u.message.photo.length - 1];
  const f = (await tg('getFile', { file_id: ph.file_id })).result;
  const buf = await H.httpRequest({ url: `https://api.telegram.org/file/bot${TG}/${f.file_path}`, encoding: 'arraybuffer', json: false });
  const fname = `${jcName}-${Date.now()}.jpg`;
  await rins('File', { file_name: fname, attached_to_doctype: 'Job Card', attached_to_name: jcName, is_private: 1, content: Buffer.from(buf).toString('base64'), decode: 1 });
  await rcomment('Job Card', jcName, `N3: photo proof from ${emp.employee_name} attached (${fname}).`);
  await say(`📷 Photo saved on ${jcName}. / फोटो सेव हो गई।`);
  return [{ json: { route: 'photo', jc: jcName } }];
}
