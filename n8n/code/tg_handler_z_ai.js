// ---------- N6: AI assistant (agentic). Anyone registered can ask in Hindi/English by text or voice note. ----------
// Gemini decides which READ-ONLY ERPNext tools to call (function calling, up to 5 steps) and answers from that live data.
// Role-based: each role only gets the tools for data it may see. The AI never writes to ERPNext; the only "action" it can take
// is to PROPOSE an artisan progress report as a button, which the artisan must tap and the supervisor must still approve (R4).
const aiOn = !!$env.GEMINI_API_KEY;
const aiVoice = u.message && (u.message.voice || u.message.audio);
const aiAsk = !cb && (text.startsWith('/ask') || (text && !text.startsWith('/')) || aiVoice);
if (aiOn && aiAsk) {
  const aiModel = $env.GEMINI_MODEL || 'gemini-3.6-flash';
  const aiToday = iso(new Date());
  const aiQ = text.startsWith('/ask') ? text.replace(/^\/ask\S*\s*/, '') : text;
  if (!aiQ && !aiVoice) { await say('Ask me anything about orders, jobs, stock, suppliers or money.\nExample: /ask which orders are late?\nYou can also just type, or send a voice note 🎙️'); return [{ json: { route: 'ai-help' } }]; }
  const aiMonday = (() => { const d = new Date(); d.setDate(d.getDate() - ((d.getDay() + 6) % 7)); return iso(d); })();
  const aiCut = (o, n = 9000) => { const s = JSON.stringify(o); return s.length > n ? s.slice(0, n) + '…(cut)' : s; };
  const aiProposals = [];
  // ---- tools: [roles allowed, declaration, implementation] ----
  const AI_TOOLS = {
    get_open_orders: [['Owner', 'Supervisor', 'Accountant'], 'Open customer orders: customer, value, delivery date, promise status, % delivered, and whether late.', {},
      async () => (await rlist('Sales Order', [['docstatus', '<', 2], ['status', 'not in', ['Completed', 'Closed', 'Cancelled']]],
        ['name', 'customer', 'transaction_date', 'delivery_date', 'grand_total', 'status', 'per_delivered', 'shivalik_promise_status', 'shivalik_suggested_date', 'shivalik_hold_reason']))
        .map(s => ({ ...s, late: s.docstatus !== 0 && s.delivery_date < aiToday && (s.per_delivered || 0) < 100 }))],
    get_shop_floor: [['Owner', 'Supervisor'], 'Every job card (production step) with done/total, waiting-for-approval and problem flags.', {},
      async () => rlist('Job Card', [['docstatus', '!=', 2]], ['name', 'work_order', 'operation', 'workstation', 'production_item', 'for_quantity', 'total_completed_qty',
        'shivalik_reported_qty', 'shivalik_reported_by', 'shivalik_review_status', 'shivalik_problem', 'docstatus'], { order_by: 'work_order asc, sequence_id asc' })],
    get_stock: [['Owner', 'Supervisor'], 'Stock per item and warehouse. projected_qty < 0 means a shortage for booked orders.',
      { item_code: { type: 'STRING', description: 'optional item code, e.g. TR-02 or RM-BOARD' }, shortages_only: { type: 'BOOLEAN' } },
      async a => (await rlist('Bin', a.item_code ? [['item_code', 'like', `%${a.item_code}%`]] : [], ['item_code', 'warehouse', 'actual_qty', 'projected_qty', 'reserved_qty', 'ordered_qty']))
        .filter(b => !a.shortages_only || b.projected_qty < 0)],
    get_purchase_orders: [['Owner', 'Supervisor', 'Accountant'], 'Open purchase orders to suppliers with supplier-confirmed date and status (confirmed / late / short).', {},
      async () => rlist('Purchase Order', [['docstatus', '<', 2], ['status', 'not in', ['Completed', 'Closed', 'Cancelled']]],
        ['name', 'supplier', 'transaction_date', 'schedule_date', 'grand_total', 'status', 'per_received', 'shivalik_confirmation_status', 'shivalik_confirmed_date', 'shivalik_need_date'])],
    get_receivables: [['Owner', 'Accountant'], 'Unpaid customer invoices with age in days, band, and MSMED Act s.16 interest the buyer owes after 45 days.', {},
      async () => (await ageing()).map(i => ({ invoice: i.name, customer: i.customer, posted: i.posting_date, outstanding: i.outstanding_amount, age_days: i.age, band: i.band, msmed_interest: i.interest, reminder_stage: i.shivalik_reminder_stage }))],
    get_cash_forecast: [['Owner', 'Accountant'], '13-week cash forecast: weekly money in, out, closing balance, lowest point. Optional stress test: a customer pays late by N days.',
      { customer: { type: 'STRING', description: 'customer id for the stress test, e.g. C01' }, delay_days: { type: 'NUMBER' } },
      async a => { const f = await cashForecast({ delayCustomer: a.customer || '', delayDays: a.delay_days || 0 });
        return { opening: f.opening, opening_source: f.openingSource, lowest: f.low, first_negative_week: f.firstNeg, weekly_wages: Math.round(f.payroll), weekly_overhead: Math.round(f.overhead),
          stress: f.delayC ? `${f.delayC} pays ${f.delayDays} days late` : 'none', weeks: f.weeks.map((w, i) => ({ week: i + 1, start: w.start, money_in: w.tin, money_out: w.tout, closing: Math.round(w.close) })) }; }],
    get_order_profit: [['Owner'], 'Estimated vs actual cost and margin for one sales order (materials issued + approved labour).',
      { sales_order: { type: 'STRING', description: 'e.g. SAL-ORD-2026-00004' } },
      async a => a.sales_order ? orderCost(a.sales_order) : { error: 'give sales_order; call get_open_orders to find it' }],
    get_wages: [['Owner', 'Supervisor', 'Accountant'], 'Piece-rate wages per artisan from supervisor-approved pieces between two dates (default: this week).',
      { from: { type: 'STRING', description: 'YYYY-MM-DD' }, to: { type: 'STRING', description: 'YYYY-MM-DD' } },
      async a => { const w = await wagesFor(a.from || aiMonday, a.to || aiToday); return { from: w.from, to: w.to, per_hour: w.pieceHour, unattributed: w.unattributed, rows: w.rows.map(({ lines, ...r }) => r) }; }],
    get_scorecard: [['Owner'], 'Before/target/now scorecard of the 11 KPIs this system was built to improve.', {}, async () => scorecard()],
    get_my_jobs: [['Artisan'], "This artisan's open jobs at their workstation, with how many they already reported.", {},
      async () => { const ws = (await rget('Employee', emp.name)).shivalik_workstation; const f = [['docstatus', '=', 0], ['status', '!=', 'Completed']]; if (ws) f.push(['workstation', '=', ws]);
        return (await readyJobs(await rlist('Job Card', f, ['name', 'operation', 'production_item', 'for_quantity', 'shivalik_reported_qty', 'shivalik_review_status', 'work_order', 'sequence_id'])))
          .map(j => ({ job_card: j.name, operation: j.operation, item: j.production_item, total: j.for_quantity, already_reported: j.shivalik_reported_qty || 0, review: j.shivalik_review_status })); }],
    propose_progress_report: [['Artisan'], 'Show the artisan a confirm button to report progress. total_done is CUMULATIVE (all pieces done so far). Nothing is saved until they tap it and the supervisor approves.',
      { job_card: { type: 'STRING' }, total_done: { type: 'NUMBER' } },
      async a => { const jc = await rget('Job Card', a.job_card).catch(() => null); const q = Math.round(Number(a.total_done));
        if (!jc || jc.docstatus !== 0) return { error: 'job card not found or already closed' };
        const ws = (await rget('Employee', emp.name)).shivalik_workstation;
        if (ws && jc.workstation !== ws) return { error: `this job is at ${jc.workstation}, not your workstation ${ws}` };
        if (!(q > (jc.shivalik_reported_qty || 0)) || q > jc.for_quantity) return { error: `total_done must be more than ${jc.shivalik_reported_qty || 0} and at most ${jc.for_quantity}` };
        aiProposals.push({ jc: jc.name, q, label: `${jc.operation} · ${jc.production_item} → ${q}/${jc.for_quantity}` }); return { ok: true, shown_button: true }; }]
  };
  const aiMine = Object.entries(AI_TOOLS).filter(([, t]) => t[0].includes(role));
  const aiDecl = aiMine.map(([name, t]) => ({ name, description: t[1], ...(Object.keys(t[2]).length ? { parameters: { type: 'OBJECT', properties: t[2] } } : {}) }));
  const aiCmds = (MENUS[role] || []).slice(1).join('\n');
  const aiSys = `You are the assistant inside the Telegram bot of Shivalik Woodcraft Works, a 14-person wooden home-decor workshop in Saharanpur (trays TR-xx, hooks HK-xx, boxes; main customer C01 is a distributor).
You are talking to ${emp.employee_name}, role ${role}. Today is ${aiToday} (India).
Rules:
- Use the tools to get live ERPNext data. Never invent numbers, names or dates; if the tools do not have it, say so.
- You can only READ data. You cannot confirm orders, change dates, approve work or send messages. For those, tell the person which command to use:
${aiCmds}
- The owner decides dates and suppliers (rule R5); the supervisor approves work before it is posted (R4). Do not decide for them; you may recommend with reasons.
- Reply in the language and script of their LATEST message (English → English, Hinglish → Hinglish, Hindi → Devanagari Hindi), even if earlier messages used another language. For artisans use very simple short Hindi unless they wrote English.
- Telegram plain text: no markdown, no asterisks, no tables. At most 10 short lines. Money as ₹ with Indian commas (₹1,25,000).${role === 'Artisan' ? `
- If the artisan says they finished pieces, call get_my_jobs, pick the matching job, then call propose_progress_report with the CUMULATIVE total (already reported + new, unless they clearly said the total). If several jobs could match, ask which one. Tell them to tap the button.` : ''}
- If the message is a voice note, start your reply with one line: 🎙️ "<short transcript of what they said>".`;
  // ---- short memory per person (last 3 exchanges, 30 minutes) ----
  store.aiHist = store.aiHist || {};
  const aiH = store.aiHist[from.id] && Date.now() - store.aiHist[from.id].at < 30 * 60000 ? store.aiHist[from.id].turns : [];
  const aiUserParts = [];
  if (aiVoice) {
    const v = u.message.voice || u.message.audio;
    if ((v.duration || 0) > 120) { await say('Voice note too long. Please keep it under 2 minutes. / 2 मिनट से छोटा भेजें।'); return [{ json: { route: 'ai-voice-long' } }]; }
    const f = (await tg('getFile', { file_id: v.file_id })).result;
    const buf = await H.httpRequest({ url: `https://api.telegram.org/file/bot${TG}/${f.file_path}`, encoding: 'arraybuffer', json: false });
    aiUserParts.push({ inlineData: { mimeType: v.mime_type || 'audio/ogg', data: Buffer.from(buf).toString('base64') } }, { text: '(voice note)' });
  } else aiUserParts.push({ text: aiQ });
  const aiContents = [...aiH, { role: 'user', parts: aiUserParts }];
  await tg('sendChatAction', { chat_id: chat, action: 'typing' });
  const aiPost = async (m, body) => { // full response so Google's error message is visible (n8n hides it otherwise)
    const r = await H.httpRequest({ method: 'POST', url: $env.GEMINI_RELAY_URL ? `${$env.GEMINI_RELAY_URL}?model=${m}` : `https://generativelanguage.googleapis.com/v1beta/models/${m}:generateContent`, // relay: Google blocks the Render server's location
      headers: { 'x-goog-api-key': String($env.GEMINI_API_KEY).trim(), 'Content-Type': 'application/json' }, body: JSON.stringify(body),
      timeout: 60000, returnFullResponse: true, ignoreHttpStatusErrors: true });
    let data = r.body; if (typeof data === 'string') { try { data = JSON.parse(data); } catch (x) { } }
    if (r.statusCode >= 400) { const err = new Error(`${r.statusCode} ${((data || {}).error || {}).message || String(data).slice(0, 120)}`); err.httpCode = r.statusCode; throw err; }
    return data; };
  // free plan has a per-minute limit per model: if one model is busy (429/5xx), try the next (each model has its own allowance)
  const aiModels = [aiModel, ...($env.GEMINI_FALLBACK_MODELS || 'gemini-3.5-flash,gemini-3.7-flash').split(',').map(x => x.trim()).filter(x => x && x !== aiModel)];
  let aiModelUsed = aiModel;
  const aiCall = async body => {
    for (let i = aiModels.indexOf(aiModelUsed); ; i++) {
      try { return await aiPost(aiModelUsed, body); }
      catch (e) { const st = String(e.httpCode || (e.response || {}).status || ''); if (!/429|500|503/.test(st) || i + 1 >= aiModels.length) throw e; aiModelUsed = aiModels[i + 1]; }
    } };
  const aiUsed = [];
  let aiAnswer = '';
  try {
    for (let step = 0; step < 6 && !aiAnswer; step++) {
      const r = await aiCall({ systemInstruction: { parts: [{ text: aiSys }] }, contents: aiContents,
        ...(aiDecl.length ? { tools: [{ functionDeclarations: aiDecl }] } : {}), generationConfig: { temperature: 0.2, maxOutputTokens: 1200 } });
      const content = ((r.candidates || [])[0] || {}).content || { role: 'model', parts: [] };
      const calls = (content.parts || []).filter(p => p.functionCall);
      if (!calls.length || step === 5) { aiAnswer = (content.parts || []).filter(p => p.text && !p.thought).map(p => p.text).join('').trim(); break; }
      aiContents.push({ role: 'model', parts: content.parts });
      const resp = [];
      for (const c of calls) {
        const t = AI_TOOLS[c.functionCall.name];
        let out;
        if (!t || !t[0].includes(role)) out = { error: 'not allowed for this role' };
        else { try { out = await t[3](c.functionCall.args || {}); } catch (e) { out = { error: erpMsg(e) }; } }
        aiUsed.push(c.functionCall.name);
        const s = JSON.stringify(out === undefined ? null : out);
        resp.push({ functionResponse: { ...(c.functionCall.id ? { id: c.functionCall.id } : {}), name: c.functionCall.name, response: { result: s.length > 9000 ? aiCut(out) : JSON.parse(s) } } });
      }
      aiContents.push({ role: 'user', parts: resp });
    }
  } catch (e) {
    const code = (e.httpCode || (e.response || {}).status || (e.cause || {}).status || '') + '';
    const why = String((((e.response || {}).body || {}).error || {}).message || e.description || e.message || e).replace(/key=[^&\s]+/g, 'key=…').slice(0, 160);
    await say(/429|quota|exhausted/i.test(code + why) ? '🤖 The free AI limit is used up for now. Please try again in a minute, or use /menu.'
      : `🤖 AI assistant is not available right now (${code || 'error'}). Please use /menu.` + (role === 'Owner' ? `
(detail for the owner: ${why})` : ''));
    return [{ json: { route: 'ai-error', code, err: String(e.message || e).slice(0, 200) } }];
  }
  aiAnswer = (aiAnswer || 'Sorry, I could not find an answer. Try /menu.').replace(/\*\*?/g, '').slice(0, 3900);
  await say('🤖 ' + aiAnswer, aiProposals.length ? { reply_markup: { inline_keyboard: aiProposals.map(p => [{ text: `✅ ${p.label} – send / भेजें`, callback_data: `n3q|${p.jc}|${p.q}` }]) } } : {});
  const aiTurns = [...aiH, { role: 'user', parts: [{ text: aiVoice ? '(voice note) ' + ((aiAnswer.match(/🎙️\s*"([^"]+)"/) || [])[1] || '') : aiQ }] }, { role: 'model', parts: [{ text: aiAnswer }] }].slice(-6);
  store.aiHist[from.id] = { at: Date.now(), turns: aiTurns };
  return [{ json: { route: 'ai', model: aiModelUsed, role, voice: !!aiVoice, tools: aiUsed, proposals: aiProposals.length } }];
}
