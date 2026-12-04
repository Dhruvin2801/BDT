// PA1: list the assigned jobs for the signed-in operator (same rule as Telegram /jobs: artisans see their workstation only).
if (!mauth) return out(401, { status: 'error', message: 'Invalid or missing x-api-key header' });
const emp = await findEmp(mbody);
if (!emp) return out(403, { status: 'error', message: 'This user is not mapped to an active Employee in ERPNext' });
const filt = [['docstatus', '=', 0], ['status', '!=', 'Completed']];
if (emp.shivalik_bot_role === 'Artisan' && emp.shivalik_workstation) filt.push(['workstation', '=', emp.shivalik_workstation]);
const jobs = await rlist('Job Card', filt, ['name', 'operation', 'workstation', 'production_item', 'for_quantity',
  'shivalik_reported_qty', 'shivalik_review_status', 'work_order', 'sequence_id'], { order_by: 'creation asc' }).then(readyJobs);
return out(200, { status: 'ok', message: `${jobs.length} open job(s) for ${emp.employee_name}`, employee: emp.name,
  employee_name: emp.employee_name, role: emp.shivalik_bot_role || '',
  jobs: jobs.map(j => ({ job_card: j.name, operation: j.operation, workstation: j.workstation, item: j.production_item,
    target_qty: j.for_quantity, reported_qty: j.shivalik_reported_qty || 0, review_status: j.shivalik_review_status || '',
    work_order: j.work_order })) });
