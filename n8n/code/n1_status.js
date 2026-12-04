// N1 status: the distributor checks its order. A date is shown only once the owner has confirmed it (R1/R5).
const req = $input.first().json;
const q = req.query || {};
if ((req.headers || {})['x-api-key'] !== $env.N1_API_KEY) return [{ json: { http_status: 401, response: { error: 'Invalid or missing x-api-key header' } } }];
const so = (await rlist('Sales Order', [['customer', '=', q.distributor || ''], ['shivalik_external_ref', '=', q.ref || ''], ['docstatus', '!=', 2]],
  ['name', 'shivalik_promise_status', 'delivery_date', 'per_delivered', 'status']))[0];
if (!so) return [{ json: { http_status: 404, response: { error: 'No order with that ref for that distributor' } } }];
const confirmed = so.shivalik_promise_status === 'Confirmed by owner';
return [{ json: { http_status: 200, response: { erp_order: so.name, order_ref: q.ref, promise_status: so.shivalik_promise_status,
  confirmed_delivery_date: confirmed ? so.delivery_date : null, delivered_percent: so.per_delivered, erp_status: so.status } } }];
