// ---- shared helpers (prepended to every Code node by build_workflows.py) ----
// Secrets come from n8n environment variables, never from the workflow file.
const ERP = $env.ERP_URL, AUTH = $env.ERP_AUTH, TG = $env.TELEGRAM_BOT_TOKEN;
const COMPANY = 'Shivalik Woodcraft Works', RM = 'Raw Material - S', FG = 'Finished Goods - S';
const H = this.helpers;
const erp = (method, path, body, qs) => H.httpRequest({
  method, url: ERP + path, body, qs, json: true,
  headers: { Authorization: AUTH, Accept: 'application/json', 'Content-Type': 'application/json' } });
const enc = encodeURIComponent;
const rget = async (dt, name) => (await erp('GET', `/api/resource/${enc(dt)}/${enc(name)}`)).data;
const rlist = async (dt, filters, fields = ['name'], extra = {}) => (await erp('GET', `/api/resource/${enc(dt)}`, undefined,
  { filters: JSON.stringify(filters || []), fields: JSON.stringify(fields), limit_page_length: 500, ...extra })).data;
const rins = async (dt, doc) => (await erp('POST', `/api/resource/${enc(dt)}`, doc)).data;
const rupd = async (dt, name, doc) => (await erp('PUT', `/api/resource/${enc(dt)}/${enc(name)}`, doc)).data;
const rsubmit = async (dt, name) => (await erp('POST', '/api/method/frappe.client.submit', { doc: await rget(dt, name) })).message;
const rcomment = (dt, name, text) => rins('Comment', { comment_type: 'Comment', reference_doctype: dt, reference_name: name, content: text });
const tg = (method, body) => H.httpRequest({ method: 'POST', url: `https://api.telegram.org/bot${TG}/${method}`, body, json: true });
const iso = d => { d = new Date(d); return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10); };
const wdAdd = (d, n) => { d = new Date(d); while (n > 0) { d.setDate(d.getDate() + 1); if (d.getDay() !== 0) n--; } return d; }; // Mon-Sat
const nice = d => new Date(d).toLocaleDateString('en-IN', { weekday: 'short', day: 'numeric', month: 'short' });
const rs = n => (Number(n) < 0 ? '−₹' : '₹') + Math.abs(Number(n)).toLocaleString('en-IN');
const chatsFor = async role => {
  const e = await rlist('Employee', [['shivalik_bot_role', '=', role], ['status', '=', 'Active']], ['employee_name', 'shivalik_telegram_id']);
  const ids = e.map(x => x.shivalik_telegram_id).filter(Boolean);
  const fallback = role === 'Owner' ? $env.OWNER_CHAT_ID : role === 'Supervisor' ? $env.SUPERVISOR_CHAT_ID : '';
  if (ids.length) return ids;
  if (fallback) return [fallback];
  if ($env.DEMO_ROLE_SWITCH === 'on' && role !== 'Owner') return chatsFor('Owner'); // demo: owner's phone plays the role
  return [];
};
// A job is ready only when every earlier operation of its work order is finished (ERPNext enforces this order).
const readyJobs = async jobs => {
  const wos = [...new Set(jobs.map(j => j.work_order))];
  const all = wos.length ? await rlist('Job Card', [['work_order', 'in', wos], ['docstatus', '!=', 2]], ['name', 'work_order', 'sequence_id', 'docstatus']) : [];
  return jobs.filter(j => all.filter(x => x.work_order === j.work_order && x.sequence_id < j.sequence_id).every(x => x.docstatus === 1));
};
const erpMsg = e => String(((e.response || {}).body || {}).exception || e.message || e).replace(/<[^>]+>/g, '').split(':').slice(-1)[0].trim().slice(0, 300);
// ---- end shared helpers ----
