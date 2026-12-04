// N2c (R2): supplier submits date + quantities. On time -> recorded. Late or short -> owner alert with backup options (R5 decides).
const b = $input.first().json.body || {};
if (!b.po || b.t !== tok(b.po)) return [{ json: { http_status: 403, html: page('Link not valid', '<div class="card">This link is invalid.</div>') } }];
const po = await rget('Purchase Order', b.po);
if (po.docstatus !== 1) return [{ json: { http_status: 410, html: page('Order closed', '<div class="card">This order was cancelled.</div>') } }];
const date = String(b.date || '');
const today = new Date();
const errs = [];
if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || date < iso(today)) errs.push('Delivery date must be today or later.');
const qtys = po.items.map((it, i) => Number(b[`qty_${i}`]));
qtys.forEach((v, i) => { if (!(v >= 0 && v <= po.items[i].stock_qty)) errs.push(`${po.items[i].item_code}: quantity must be between 0 and ${po.items[i].stock_qty}.`); });
if (errs.length) return [{ json: { http_status: 400, html: page('Please check', `<div class="card warn">${errs.map(esc).join('<br>')}</div><p><a href="${link(po.name)}">Go back</a></p>`) } }];

const need = po.shivalik_need_date || po.schedule_date;
const late = date > need, shortLines = po.items.filter((it, i) => qtys[i] < it.stock_qty);
const wasConfirmed = (po.shivalik_confirmation_status || '').startsWith('Confirmed');
const status = (late || shortLines.length) ? 'Confirmed late' : (wasConfirmed ? 'Changed by supplier' : 'Confirmed on time');
await rupd('Purchase Order', po.name, { shivalik_supplier_confirmed_date: date, shivalik_confirmation_status: status });
const detail = po.items.map((it, i) => `${it.item_code} ${qtys[i]}/${it.stock_qty}`).join(', ');
await rcomment('Purchase Order', po.name, `N2: ${po.supplier} confirmed ${date} (need ${need}); qty ${detail}.${b.note ? ' Note: ' + b.note : ''}`);

if (late || shortLines.length) {
  const opts = await backupOptions(po, today);
  const why = [late ? `date ${nice(date)} is after need ${nice(need)}` : '', shortLines.length ? `short: ${detail}` : ''].filter(Boolean).join('; ');
  const text = [`🚨 ${po.supplier} confirmed ${po.name} LATE or SHORT`, why, '',
    opts.length ? 'Backup options:' : 'No backup supplier on file for these items.',
    ...opts.map(o => `• ${o.supplier}: ${o.item} ${o.qty} @ ${rs(o.rate)} = ${rs(o.total)}, arrives ${nice(o.arrives)} ${o.meets ? '✅ meets need' : '❌ also late'}`),
    '', 'You decide (R5):'].join('\n');
  const sups = [...new Set(opts.map(o => o.supplier))];
  const kb = sups.map(s => [{ text: `🔁 Switch to ${s}`, callback_data: `n2s|${po.name}|${s}` }]).concat([[{ text: `⏳ Keep ${po.supplier}`, callback_data: `n2k|${po.name}` }]]);
  for (const c of await chatsFor('Owner')) await tg('sendMessage', { chat_id: c, text, reply_markup: { inline_keyboard: kb } });
}
return [{ json: { http_status: 200, html: page('Thank you', `<div class="card">Confirmation saved for <b>${esc(po.name)}</b>: delivery ${esc(date)}.<br>${esc(detail)}</div>`) } }];
