// N1 step 1: authenticate and validate the distributor's order; handle repeats (idempotency on distributor + order_ref).
const req = $input.first().json;
const body = req.body || {};
const bad = (code, error, extra = {}) => [{ json: { ok: false, http_status: code, response: { status: 'rejected', error, ...extra } } }];

if ((req.headers || {})['x-api-key'] !== $env.N1_API_KEY) return bad(401, 'Invalid or missing x-api-key header');
const { distributor_id, order_ref, items } = body;
if (!distributor_id || !order_ref) return bad(400, 'distributor_id and order_ref are required');
if (!Array.isArray(items) || !items.length) return bad(400, 'items must be a non-empty list of {sku, qty}');
try { await rget('Customer', distributor_id); } catch (e) { return bad(400, `Unknown distributor_id ${distributor_id}`); }

const errors = [], clean = [];
items.forEach((x, i) => {
  const q = Number(x.qty);
  if (!x.sku) errors.push(`items[${i}]: sku missing`);
  else if (!(Number.isInteger(q) && q > 0)) errors.push(`items[${i}] ${x.sku}: qty must be a positive whole number`);
  else clean.push({ sku: String(x.sku).trim().toUpperCase(), qty: q });
});
const skus = [...new Set(clean.map(c => c.sku))];
if (skus.length) {
  const found = new Set((await rlist('Item', [['name', 'in', skus], ['is_sales_item', '=', 1], ['disabled', '=', 0]])).map(x => x.name));
  skus.filter(s => !found.has(s)).forEach(s => errors.push(`Unknown SKU ${s}`));
}
if (errors.length) return bad(400, 'Validation failed - no order created', { details: errors });

// Same distributor + same order_ref = a repeat. Same items -> return the original; different items -> conflict for review.
const prior = await rlist('Sales Order', [['customer', '=', distributor_id], ['shivalik_external_ref', '=', order_ref], ['docstatus', '!=', 2]]);
if (prior.length) {
  const d = await rget('Sales Order', prior[0].name);
  const sig = a => JSON.stringify(a.sort());
  const same = sig(d.items.map(i => `${i.item_code}:${i.qty}`)) === sig(clean.map(c => `${c.sku}:${c.qty}`));
  if (same) return [{ json: { ok: false, http_status: 200, response: { status: 'duplicate', erp_order: d.name,
    promise_status: d.shivalik_promise_status, note: 'Same order already received; original reference returned, nothing new created.' } } }];
  await rcomment('Sales Order', d.name, `N1: a second request reused order_ref ${order_ref} with different items. Sent for manual review.`);
  return bad(409, 'order_ref already used with different items - sent for manual review, nothing created', { erp_order: d.name });
}
return [{ json: { ok: true, payload: { distributor_id, order_ref, items: clean } } }];
