// ---- mobile API helpers (Power Apps -> Power Automate -> n8n -> ERPNext) ----
const mreq = $input.first().json;
const mbody = mreq.body || {};
const mauth = (mreq.headers || {})['x-api-key'] === ($env.MOBILE_API_KEY || $env.N1_API_KEY);
const findEmp = async b => {
  const id = (b.employee || '').trim(), mail = (b.email || '').trim().toLowerCase();
  const f = ['name', 'employee_name', 'shivalik_bot_role', 'shivalik_workstation', 'company_email', 'personal_email', 'status'];
  if (id) return (await rlist('Employee', [['name', '=', id]], f))[0];
  if (!mail) return null;
  const all = await rlist('Employee', [['status', '=', 'Active']], f);
  return all.find(e => [e.company_email, e.personal_email].some(x => (x || '').toLowerCase() === mail));
};
const out = (http_status, response) => [{ json: { http_status, response } }];
