// GatePilot (piloto): interfaz local. Sin dependencias ni recursos externos (CSP estricta).
// Todo texto dinámico entra con textContent / nodos DOM: nunca innerHTML.
(() => {
  'use strict';

  /* ------------------------------------------------------------------ textos (español neutro e inglés) */
  const T = {
    es: {
      tagline: 'Aduana local para tus prompts de marketing', pilot: 'Piloto',
      plan: 'Plan de Gemini', plan_free: 'Gratuito', plan_paid: 'De pago', profile: 'Perfil',
      p_personal: 'Personal', p_equilibrado: 'Equilibrado', p_estricto: 'Estricto',
      forced: 'Efectivo: Estricto (lo fuerza el plan gratuito)', ai_local_off: 'IA local: no conectada',
      mode: 'Modo', mode_demo: 'Demostración', model: 'Modelo', model_auto: 'Automático',
      audit: 'Auditoría', theme: 'Cambiar tema', your_request: 'Tu pedido', load_example: 'Cargar un ejemplo…',
      brief: 'Brief', new_chat: 'Nueva conversación', brief_hint: 'Opcional. Completa lo que sepas y se agrega a tu pedido. No pongas datos personales.',
      brief_apply: 'Agregar al pedido', placeholder: 'Escribe aquí lo que quieres pedirle a la IA…', analyzing: 'Analizando…',
      see_sent: 'Ver lo que se enviará', send_demo: 'Enviar (demostración)', send_gemini: 'Enviar a Gemini',
      preview_title: 'Qué se enviará', preview_note: 'Este es exactamente el texto que saldría hacia el proveedor.',
      preview_empty: 'Aquí verás el texto ya protegido.', copy: 'Copiar', copied: 'Copiado',
      response_title: 'Respuesta', view_markers: 'Ver con marcadores', view_restored: 'Ver con los datos restituidos',
      demo_note: 'Respuesta de demostración: no viene de Gemini. Sirve para ver cómo se restituyen los datos.',
      ai_image: 'Imagen generada por IA', unresolved: 'Marcadores que no se pudieron restituir: ',
      status_idle: 'Esperando tu pedido', status_idle_text: 'La aduana revisa lo que escribes antes de que salga.',
      status_permitir: 'Limpio', status_avisar: 'Con avisos', status_ofuscar: 'Protegido', status_confirmar: 'Requiere tu decisión', status_bloquear: 'Bloqueado',
      no_text: 'Escribe tu pedido o carga un ejemplo para ver cómo reacciona la aduana.', no_findings: 'Sin hallazgos. Nada que proteger ni advertir.',
      g_dato: 'Datos', g_legal: 'Avisos legales', g_calidad: 'Calidad del pedido',
      a_bloquear: 'Bloquea el envío', a_ofuscar: 'Se protege', a_confirmar: 'Requiere confirmación', a_avisar: 'Aviso', a_calidad: 'Sugerencia',
      remove: 'Quitar', removed: '[dato quitado]', use_schema: 'Usar el esquema', conf: 'confianza', rows: 'filas',
      questions_title: 'Para mejorar tu pedido', questions_hint: 'Haz clic en una pregunta para agregarla al pedido.',
      disclaimer: 'GatePilot reduce riesgos pero no es infalible ni asesoramiento legal. En este piloto, los nombres se detectan con reglas simples: todavía no hay IA local.',
      confirm_title: 'Confirmar el envío', confirm_intro_demo: 'Sin IA local, cada envío pide tu confirmación. Esto es lo único que saldría (modo demostración: no sale de tu equipo):',
      confirm_intro_gemini: 'Sin IA local, cada envío pide tu confirmación. Esto es lo único que saldría hacia Gemini:',
      confirm_check: 'Revisé el texto y quiero enviarlo tal cual.', cancel: 'Cancelar', send_now: 'Enviar ahora', close: 'Cerrar',
      audit_title: 'Auditoría local', audit_hint: 'Qué salió de tu computadora y por qué. No se guardan los datos personales, solo categorías y una huella del texto.',
      audit_empty: 'Todavía no hay envíos registrados.', audit_clear: 'Borrar registro', audit_clear_q: '¿Borrar todo el registro de auditoría?',
      c_when: 'Fecha', c_mode: 'Modo', c_decision: 'Decisión', c_cats: 'Categorías', c_sent: 'Enviado', yes: 'Sí', no: 'No',
      sent_ok: 'Enviado y respuesta recibida', error_generic: 'No se pudo completar la operación.', blocked_hint: 'Hay datos que bloquean el envío: quítalos o reemplázalos.',
      no_key_hint: 'No hay clave de Gemini en este equipo (configura GEMINI_API_KEY y reinicia).', no_token: 'Falta el token de sesión. Abre la dirección completa que mostró el programa al arrancar.',
      sending: 'Enviando…', chars: 'caracteres', words: 'palabras', protected: 'protegidos', blocked: 'bloqueados',
      g_images: 'Imágenes', g_texts: 'Textos', g_brand: 'Identidad de marca',
      b_goal: 'Objetivo', b_audience: 'Audiencia', b_product: 'Producto / servicio', b_channel: 'Canal y formato', b_tone: 'Tono', b_cta: 'Llamado a la acción', b_limits: 'Restricciones', b_language: 'Idioma',
    },
    en: {
      tagline: 'Local customs for your marketing prompts', pilot: 'Pilot',
      plan: 'Gemini plan', plan_free: 'Free', plan_paid: 'Paid', profile: 'Profile',
      p_personal: 'Personal', p_equilibrado: 'Balanced', p_estricto: 'Strict',
      forced: 'Effective: Strict (forced by the free plan)', ai_local_off: 'Local AI: not connected',
      mode: 'Mode', mode_demo: 'Demo', model: 'Model', model_auto: 'Automatic',
      audit: 'Audit', theme: 'Change theme', your_request: 'Your request', load_example: 'Load an example…',
      brief: 'Brief', new_chat: 'New conversation', brief_hint: 'Optional. Fill in what you know and it is added to your request. Do not enter personal data.',
      brief_apply: 'Add to request', placeholder: 'Write here what you want to ask the AI…', analyzing: 'Analyzing…',
      see_sent: 'See what will be sent', send_demo: 'Send (demo)', send_gemini: 'Send to Gemini',
      preview_title: 'What will be sent', preview_note: 'This is exactly the text that would leave toward the provider.',
      preview_empty: 'The protected text will appear here.', copy: 'Copy', copied: 'Copied',
      response_title: 'Response', view_markers: 'View with markers', view_restored: 'View with restored data',
      demo_note: 'Demo response: it does not come from Gemini. It shows how data is restored.',
      ai_image: 'AI-generated image', unresolved: 'Markers that could not be restored: ',
      status_idle: 'Waiting for your request', status_idle_text: 'Customs checks what you write before it leaves.',
      status_permitir: 'Clean', status_avisar: 'With notices', status_ofuscar: 'Protected', status_confirmar: 'Needs your decision', status_bloquear: 'Blocked',
      no_text: 'Write your request or load an example to see how customs reacts.', no_findings: 'No findings. Nothing to protect or warn about.',
      g_dato: 'Data', g_legal: 'Legal notices', g_calidad: 'Request quality',
      a_bloquear: 'Blocks sending', a_ofuscar: 'Protected', a_confirmar: 'Needs confirmation', a_avisar: 'Notice', a_calidad: 'Suggestion',
      remove: 'Remove', removed: '[removed]', use_schema: 'Use the schema', conf: 'confidence', rows: 'rows',
      questions_title: 'To improve your request', questions_hint: 'Click a question to add it to the request.',
      disclaimer: 'GatePilot reduces risk but is not infallible nor legal advice. In this pilot, names are detected with simple rules: there is no local AI yet.',
      confirm_title: 'Confirm sending', confirm_intro_demo: 'Without local AI, every send asks for your confirmation. This is the only thing that would leave (demo mode: it never leaves your computer):',
      confirm_intro_gemini: 'Without local AI, every send asks for your confirmation. This is the only thing that would go to Gemini:',
      confirm_check: 'I reviewed the text and want to send it as is.', cancel: 'Cancel', send_now: 'Send now', close: 'Close',
      audit_title: 'Local audit', audit_hint: 'What left your computer and why. Personal data is not stored, only categories and a fingerprint of the text.',
      audit_empty: 'No sends recorded yet.', audit_clear: 'Clear log', audit_clear_q: 'Clear the whole audit log?',
      c_when: 'Date', c_mode: 'Mode', c_decision: 'Decision', c_cats: 'Categories', c_sent: 'Sent', yes: 'Yes', no: 'No',
      sent_ok: 'Sent and response received', error_generic: 'The operation could not be completed.', blocked_hint: 'Some data blocks sending: remove or replace it.',
      no_key_hint: 'There is no Gemini key on this computer (set GEMINI_API_KEY and restart).', no_token: 'The session token is missing. Open the full address shown when the program started.',
      sending: 'Sending…', chars: 'characters', words: 'words', protected: 'protected', blocked: 'blocked',
      g_images: 'Images', g_texts: 'Texts', g_brand: 'Brand identity',
      b_goal: 'Goal', b_audience: 'Audience', b_product: 'Product / service', b_channel: 'Channel and format', b_tone: 'Tone', b_cta: 'Call to action', b_limits: 'Restrictions', b_language: 'Language',
    },
  };

  /* ------------------------------------------------------------------ utilidades */
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const store = {
    get(k, session = false) { try { return (session ? sessionStorage : localStorage).getItem(k); } catch { return null; } },
    set(k, v, session = false) { try { (session ? sessionStorage : localStorage).setItem(k, v); } catch { /* sin almacenamiento */ } },
  };
  function h(tag, props = {}, ...kids) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(props)) {
      if (v === false || v == null) continue;
      if (k === 'class') e.className = v;
      else if (k === 'text') e.textContent = v;
      else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
      else e.setAttribute(k, v === true ? '' : v);
    }
    for (const kid of kids.flat()) if (kid != null) e.append(kid);
    return e;
  }
  const uid = () => 'c' + Math.random().toString(36).slice(2, 10);

  const S = {
    token: null, lang: 'es', theme: 'auto', cfg: null, examples: [], analysis: null, analysisText: '', reqId: 0,
    conv: uid(), mode: 'demo', model: '', resp: null, showMarkers: false, busy: false,
  };
  const L = () => T[S.lang];

  /* ------------------------------------------------------------------ API */
  async function api(path, { method = 'GET', body } = {}) {
    const res = await fetch(path, {
      method,
      headers: { 'x-gatepilot-token': S.token, ...(body ? { 'Content-Type': 'application/json' } : {}) },
      body: body ? JSON.stringify(body) : undefined,
    });
    let data = null;
    try { data = await res.json(); } catch { /* sin cuerpo */ }
    return { ok: res.ok, status: res.status, data };
  }

  let toastTimer;
  function toast(msg) {
    const t = $('#toast');
    t.textContent = msg; t.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { t.hidden = true; }, 3200);
  }

  /* ------------------------------------------------------------------ idioma y tema */
  function applyLang() {
    const tr = L();
    document.documentElement.lang = S.lang;
    $$('[data-i18n]').forEach((e) => { const v = tr[e.dataset.i18n]; if (v != null) e.textContent = v; });
    $$('[data-i18n-ph]').forEach((e) => { const v = tr[e.dataset.i18nPh]; if (v != null) e.placeholder = v; });
    $$('[data-i18n-aria]').forEach((e) => { const v = tr[e.dataset.i18nAria]; if (v != null) e.setAttribute('aria-label', v); });
    $$('input[data-brief]').forEach((i) => {
      const label = i.closest('label');
      if (label && label.firstChild) label.firstChild.nodeValue = tr['b_' + i.dataset.brief];
    });
    $('#btn-lang').textContent = S.lang.toUpperCase();
    $('#preview').dataset.placeholder = tr.preview_empty;
    $('#examples').setAttribute('aria-label', tr.load_example);
    buildExamples();
    renderAll();
  }
  function applyTheme() {
    const root = document.documentElement;
    if (S.theme === 'auto') root.removeAttribute('data-theme'); else root.dataset.theme = S.theme;
    $('#btn-theme').textContent = { auto: '◐', light: '☀', dark: '☾' }[S.theme];
  }

  /* ------------------------------------------------------------------ ejemplos */
  function buildExamples() {
    const sel = $('#examples');
    sel.textContent = '';
    sel.append(h('option', { value: '', text: L().load_example }));
    const groups = { imagenes: L().g_images, textos: L().g_texts, marca: L().g_brand };
    for (const [key, name] of Object.entries(groups)) {
      const og = h('optgroup', { label: name });
      for (const ex of S.examples.filter((e) => e.group === key)) {
        og.append(h('option', { value: ex.id, text: `${ex.id} · ${ex['title_' + S.lang]}` }));
      }
      sel.append(og);
    }
  }

  /* ------------------------------------------------------------------ análisis */
  let timer;
  function schedule() {
    clearTimeout(timer);
    const has = $('#prompt').value.trim().length > 0;
    $('#analyzing').hidden = !has;
    timer = setTimeout(runAnalyze, 280);
    updateCounter();
  }
  async function runAnalyze() {
    const text = $('#prompt').value;
    const id = ++S.reqId;
    if (!text.trim()) { S.analysis = null; S.analysisText = ''; $('#analyzing').hidden = true; renderAll(); return; }
    const r = await api('/api/analyze', { method: 'POST', body: { text, conversation_id: S.conv, lang: S.lang } });
    if (id !== S.reqId) return; // llegó tarde: ya hay un análisis más nuevo
    $('#analyzing').hidden = true;
    if (!r.ok) { toast(L().error_generic); return; }
    S.analysis = r.data; S.analysisText = text;
    renderAll();
  }
  // current(): análisis vigente (coincide con el texto actual). S.analysis puede estar atrasado mientras se escribe.
  const current = () => (S.analysis && S.analysisText === $('#prompt').value ? S.analysis : null);
  const isStale = () => !!S.analysis && S.analysisText !== $('#prompt').value;

  /* ------------------------------------------------------------------ dibujo */
  function updateCounter() {
    const v = $('#prompt').value;
    const words = (v.match(/\S+/g) || []).length;
    $('#counter').textContent = `${v.length} ${L().chars} · ${words} ${L().words}`;
  }

  function renderBackdrop() {
    const bd = $('#backdrop');
    const text = $('#prompt').value;
    bd.textContent = '';
    const a = current();
    if (!a) { bd.append(text + '\n'); syncScroll(); return; }
    const prio = { dato: 0, legal: 1, calidad: 2 };
    const spans = a.findings.filter((f) => f.end > f.start).sort((x, y) => x.start - y.start || prio[x.kind] - prio[y.kind]);
    let cur = 0;
    for (const f of spans) {
      if (f.start < cur) continue;
      if (f.start > cur) bd.append(text.slice(cur, f.start));
      const cls = f.kind === 'calidad' ? 'hl-calidad' : 'hl-' + f.action;
      bd.append(h('mark', { class: cls, text: text.slice(f.start, f.end), title: f.label }));
      cur = f.end;
    }
    bd.append(text.slice(cur) + '\n');
    syncScroll();
  }
  function syncScroll() { const bd = $('#backdrop'); bd.scrollTop = $('#prompt').scrollTop; }

  const ICON = { idle: '…', permitir: '✓', avisar: 'i', ofuscar: '◐', confirmar: '!', bloquear: '✕' };
  function renderStatus() {
    const a = S.analysis;
    const box = $('#status');
    const has = $('#prompt').value.trim().length > 0;
    let key = 'idle', title = L().status_idle, text = L().status_idle_text;
    if (a && has) {
      key = a.decision.action; title = L()['status_' + key];
      text = a.decision.summary;
    }
    box.className = 'status status-' + (key === 'permitir' ? 'ok' : key) + (isStale() ? ' stale' : '');
    $('#status-icon').textContent = ICON[key];
    $('#status-title').textContent = title;
    $('#status-text').textContent = text;
  }

  function mask(t) {
    if (t.includes('\n')) return `${t.split('\n').filter((x) => x.trim()).length} ${L().rows}`;
    if (t.length <= 4) return '••••';
    return t[0] + '•'.repeat(Math.min(8, t.length - 2)) + t[t.length - 1];
  }
  function replaceRange(start, end, value) {
    const ta = $('#prompt');
    if (!current()) return;
    ta.value = ta.value.slice(0, start) + value + ta.value.slice(end);
    renderBackdrop();
    schedule();
    ta.focus();
  }
  function chipFor(f) {
    if (f.kind === 'calidad') return h('span', { class: 'chip chip-calidad', text: L().a_calidad });
    const text = f.action === 'ofuscar' && f.marker ? `${L().a_ofuscar} → ${f.marker}` : L()['a_' + f.action] || f.action;
    return h('span', { class: 'chip chip-' + f.action, text });
  }
  function findingCard(f, text) {
    const raw = text.slice(f.start, f.end);
    const meta = h('div', { class: 'f-meta' });
    if (f.end > f.start) meta.append(h('span', { class: 'f-excerpt', text: f.kind === 'dato' ? mask(raw) : raw.length > 40 ? raw.slice(0, 40) + '…' : raw }));
    meta.append(h('span', { text: `${L().conf} ${Math.round(f.confidence * 100)} %` }));
    const card = h('li', { class: `finding act-${f.action} kind-${f.kind}` },
      h('div', { class: 'f-head' }, h('span', { class: 'f-label', text: f.label }), chipFor(f)),
      h('p', { class: 'f-reason', text: f.reason }), meta);
    if (f.kind === 'dato' && (f.action === 'bloquear' || f.action === 'confirmar')) {
      const actions = h('div', { class: 'f-actions' });
      if (f.suggestion) actions.append(h('button', { class: 'btn btn-secondary small', type: 'button', text: L().use_schema, onclick: () => replaceRange(f.start, f.end, f.suggestion) }));
      actions.append(h('button', { class: 'btn btn-ghost small', type: 'button', text: L().remove, onclick: () => replaceRange(f.start, f.end, L().removed) }));
      card.append(actions);
    }
    return card;
  }
  function renderFindings() {
    const root = $('#findings');
    root.textContent = '';
    const a = S.analysis;
    const has = $('#prompt').value.trim().length > 0;
    $('#findings-card').classList.toggle('stale', isStale());
    const empty = $('#findings-empty');
    if (!has) { empty.hidden = false; empty.textContent = L().no_text; }
    else if (a && !a.findings.length) { empty.hidden = false; empty.textContent = L().no_findings; }
    else empty.hidden = true;
    const qwrap = $('#questions-wrap');
    qwrap.hidden = true;
    if (!a || !has) return;
    const rank = { bloquear: 4, confirmar: 3, ofuscar: 2, avisar: 1, permitir: 0 };
    for (const kind of ['dato', 'legal', 'calidad']) {
      const items = a.findings.filter((f) => f.kind === kind).sort((x, y) => rank[y.action] - rank[x.action] || x.start - y.start);
      if (!items.length) continue;
      root.append(h('div', { class: 'group-title' }, L()['g_' + kind], h('span', { class: 'count', text: String(items.length) })));
      root.append(h('ul', { class: 'findings' }, items.map((f) => findingCard(f, S.analysisText))));
    }
    if (a.questions.length) {
      qwrap.hidden = false;
      const ul = $('#questions');
      ul.textContent = '';
      for (const q of a.questions) {
        ul.append(h('li', {}, h('button', { type: 'button', text: q.text, onclick: () => addLine(q.prefix) })));
      }
    }
  }
  function addLine(prefix) {
    const ta = $('#prompt');
    const sep = ta.value && !ta.value.endsWith('\n') ? '\n' : '';
    ta.value += sep + prefix;
    ta.focus();
    ta.setSelectionRange(ta.value.length, ta.value.length);
    renderBackdrop();
    schedule();
  }

  const MARKER_RX = /(\[(?:PERSONA|EMAIL|TELEFONO|CEDULA|RUC|CUENTA|TARJETA|IBAN|IP)_\d+\])|(\[BLOQUEADO: [^\]]+\])/g;
  function renderPreview() {
    const pre = $('#preview');
    const a = $('#prompt').value.trim() ? S.analysis : null;
    pre.textContent = '';
    pre.classList.toggle('stale', isStale());
    const hint = $('#preview-hash');
    if (!a) { pre.dataset.empty = 'true'; hint.textContent = ''; return; }
    pre.dataset.empty = 'false';
    let pos = 0, nProt = 0, nBlock = 0;
    const t = a.sanitized_text;
    for (const m of t.matchAll(MARKER_RX)) {
      if (m.index > pos) pre.append(t.slice(pos, m.index));
      if (m[1]) { pre.append(h('span', { class: 'tok-marker', text: m[1] })); nProt++; }
      else { pre.append(h('span', { class: 'tok-blocked', text: m[2] })); nBlock++; }
      pos = m.index + m[0].length;
    }
    pre.append(t.slice(pos));
    hint.textContent = nProt || nBlock ? `${nProt} ${L().protected} · ${nBlock} ${L().blocked}` : '';
  }

  function updateSend() {
    const a = current();
    const btn = $('#btn-send');
    const blocked = !a || a.decision.action === 'bloquear' || !$('#prompt').value.trim();
    btn.disabled = blocked || S.busy;
    btn.title = a && a.decision.action === 'bloquear' ? L().blocked_hint : '';
    $('#send-label').textContent = S.busy ? L().sending : S.mode === 'gemini' ? L().send_gemini : L().send_demo;
  }

  function renderResponse() {
    const card = $('#response-card');
    const r = S.resp;
    if (!r) { card.hidden = true; return; }
    card.hidden = false;
    $('#resp-meta').textContent = `${r.provider} · ${r.model}`;
    $('#resp-demo').hidden = !r.demo;
    $('#btn-markers').textContent = S.showMarkers ? L().view_restored : L().view_markers;
    const imgs = $('#resp-images');
    imgs.textContent = '';
    for (const im of r.images) {
      imgs.append(h('figure', {}, h('img', { src: `data:${im.mime};base64,${im.data_b64}`, alt: im.alt || L().ai_image }), h('figcaption', { text: L().ai_image })));
    }
    const sw = $('#resp-swatches');
    sw.textContent = '';
    const hexes = [...new Set((r.response.match(/#[0-9A-Fa-f]{6}\b/g) || []).map((x) => x.toUpperCase()))].slice(0, 8);
    for (const hx of hexes) {
      const dot = h('i');
      dot.style.backgroundColor = hx;
      sw.append(h('span', { class: 'swatch' }, dot, hx));
    }
    const box = $('#resp-text');
    box.textContent = '';
    for (const p of r.segments) {
      if (p.t === 'restored') box.append(h('span', { class: S.showMarkers ? 'marker' : 'restored', text: S.showMarkers ? p.m : p.v }));
      else if (p.t === 'marker') box.append(h('span', { class: 'marker', text: p.v }));
      else box.append(p.v);
    }
    const un = $('#resp-unresolved');
    un.hidden = !r.unresolved.length;
    un.textContent = r.unresolved.length ? L().unresolved + r.unresolved.join(', ') : '';
  }

  function renderForced() {
    const chip = $('#forced');
    const cfg = S.cfg;
    chip.hidden = !(cfg && cfg.forced_by_plan);
    chip.textContent = L().forced;
  }

  function renderAll() {
    renderBackdrop(); renderStatus(); renderFindings(); renderPreview(); updateSend(); renderResponse(); renderForced(); updateCounter();
  }

  /* ------------------------------------------------------------------ acciones */
  function openConfirm() {
    const a = current();
    if (!a || a.decision.action === 'bloquear') return;
    $('#confirm-intro').textContent = S.mode === 'gemini' ? L().confirm_intro_gemini : L().confirm_intro_demo;
    const box = $('#confirm-text');
    box.textContent = '';
    let pos = 0;
    const t = a.sanitized_text;
    for (const m of t.matchAll(MARKER_RX)) {
      if (m.index > pos) box.append(t.slice(pos, m.index));
      box.append(h('span', { class: m[1] ? 'tok-marker' : 'tok-blocked', text: m[0] }));
      pos = m.index + m[0].length;
    }
    box.append(t.slice(pos));
    $('#confirm-check').checked = false;
    $('#confirm-send').disabled = true;
    $('#dlg-confirm').showModal();
  }
  async function doSend() {
    S.busy = true; updateSend();
    const text = $('#prompt').value;
    const r = await api('/api/send', { method: 'POST', body: { text, conversation_id: S.conv, lang: S.lang, mode: S.mode, model: S.model || null, confirm: true } });
    S.busy = false;
    if (r.ok) {
      S.resp = r.data; S.showMarkers = false;
      renderAll();
      toast(L().sent_ok);
      $('#response-card').scrollIntoView({ behavior: 'smooth', block: 'start' });
    } else {
      const d = r.data || {};
      if (d.analysis) { S.analysis = d.analysis; S.analysisText = text; }
      renderAll();
      toast(d.message || L().error_generic);
    }
  }

  async function openAudit() {
    const r = await api('/api/audit?limit=100');
    if (!r.ok) { toast(L().error_generic); return; }
    const tr = L();
    const head = $('#audit-table thead'), body = $('#audit-table tbody'), tot = $('#audit-totals');
    head.textContent = ''; body.textContent = ''; tot.textContent = '';
    head.append(h('tr', {}, ['c_when', 'c_mode', 'c_decision', 'c_cats', 'c_sent'].map((k) => h('th', { text: tr[k] }))));
    for (const [cat, n] of Object.entries(r.data.totals)) tot.append(h('span', { class: 'chip chip-neutral', text: `${cat} · ${n}` }));
    for (const e of r.data.entries) {
      body.append(h('tr', {},
        h('td', { text: e.ts.replace('T', ' ').slice(0, 19) }),
        h('td', { text: `${e.mode}${e.model ? ' · ' + e.model : ''}` }),
        h('td', {}, h('span', { class: 'chip chip-' + e.decision, text: tr['status_' + e.decision] || e.decision })),
        h('td', { text: Object.entries(e.categories).map(([c, n]) => `${c} ×${n}`).join(', ') || '—' }),
        h('td', { text: e.sent ? tr.yes : tr.no })));
    }
    $('#audit-empty').hidden = r.data.entries.length > 0;
    $('#audit-table').hidden = r.data.entries.length === 0;
    $('#dlg-audit').showModal();
  }

  async function onConfig(patch) {
    const r = await api('/api/config', { method: 'POST', body: patch });
    if (r.ok) { S.cfg = r.data; renderForced(); runAnalyze(); } else toast(L().error_generic);
  }
  async function onMode() {
    const sel = $('#mode');
    if (sel.value === 'gemini') {
      if (!S.cfg.gemini_key_present) { toast(L().no_key_hint); sel.value = 'demo'; return; }
      const r = await api('/api/models');
      const msel = $('#model');
      msel.textContent = '';
      msel.append(h('option', { value: '', text: L().model_auto }));
      for (const m of (r.data && r.data.models) || []) msel.append(h('option', { value: m, text: m }));
      $('#model-wrap').hidden = false;
    } else {
      $('#model-wrap').hidden = true; S.model = '';
    }
    S.mode = sel.value;
    updateSend();
  }
  function applyBrief() {
    const lines = [];
    for (const i of $$('input[data-brief]')) {
      const v = i.value.trim();
      if (v) { lines.push(`${L()['b_' + i.dataset.brief]}: ${v}`); i.value = ''; }
    }
    if (!lines.length) return;
    const ta = $('#prompt');
    ta.value += (ta.value && !ta.value.endsWith('\n') ? '\n\n' : '') + lines.join('\n');
    renderBackdrop(); schedule();
  }
  async function newConversation() {
    await api('/api/reset', { method: 'POST', body: { conversation_id: S.conv } });
    S.conv = uid(); S.resp = null; S.analysis = null; S.analysisText = '';
    $('#prompt').value = '';
    renderAll();
    $('#prompt').focus();
  }

  /* ------------------------------------------------------------------ arranque */
  function wire() {
    const ta = $('#prompt');
    ta.addEventListener('input', () => { renderBackdrop(); renderStatus(); renderFindings(); renderPreview(); updateSend(); schedule(); });
    ta.addEventListener('scroll', syncScroll);
    ta.addEventListener('keydown', (e) => { if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') { e.preventDefault(); if (!$('#btn-send').disabled) openConfirm(); } });
    $('#btn-send').addEventListener('click', openConfirm);
    $('#btn-preview').addEventListener('click', () => $('#preview-card').scrollIntoView({ behavior: 'smooth', block: 'center' }));
    $('#btn-copy').addEventListener('click', async () => {
      const a = current();
      if (!a) return;
      try { await navigator.clipboard.writeText(a.sanitized_text); toast(L().copied); } catch { toast(L().error_generic); }
    });
    $('#btn-markers').addEventListener('click', () => { S.showMarkers = !S.showMarkers; renderResponse(); });
    $('#btn-brief').addEventListener('click', () => {
      const b = $('#brief'); b.hidden = !b.hidden; $('#btn-brief').setAttribute('aria-expanded', String(!b.hidden));
    });
    $('#btn-brief-apply').addEventListener('click', applyBrief);
    $('#btn-new').addEventListener('click', newConversation);
    $('#btn-audit').addEventListener('click', openAudit);
    $('#audit-clear').addEventListener('click', async () => {
      if (!window.confirm(L().audit_clear_q)) return;
      await api('/api/audit', { method: 'DELETE' }); openAudit();
    });
    $('#examples').addEventListener('change', (e) => {
      const ex = S.examples.find((x) => x.id === e.target.value);
      if (ex) { ta.value = ex[S.lang]; S.resp = null; renderBackdrop(); renderResponse(); schedule(); ta.focus(); }
      e.target.value = '';
    });
    $('#plan').addEventListener('change', (e) => onConfig({ plan: e.target.value }));
    $('#profile').addEventListener('change', (e) => onConfig({ profile: e.target.value }));
    $('#mode').addEventListener('change', onMode);
    $('#model').addEventListener('change', (e) => { S.model = e.target.value; });
    $('#btn-lang').addEventListener('click', () => { S.lang = S.lang === 'es' ? 'en' : 'es'; store.set('gp-lang', S.lang); applyLang(); runAnalyze(); });
    $('#btn-theme').addEventListener('click', () => {
      S.theme = { auto: 'light', light: 'dark', dark: 'auto' }[S.theme]; store.set('gp-theme', S.theme); applyTheme();
    });
    $('#confirm-check').addEventListener('change', (e) => { $('#confirm-send').disabled = !e.target.checked; });
    $('#dlg-confirm').addEventListener('close', (e) => { if (e.target.returnValue === 'ok') doSend(); e.target.returnValue = ''; });
    window.addEventListener('resize', syncScroll);
  }

  async function init() {
    const fromUrl = new URLSearchParams(location.search).get('t');
    if (fromUrl) { store.set('gp-token', fromUrl, true); history.replaceState(null, '', location.pathname); }
    S.token = fromUrl || store.get('gp-token', true);
    S.lang = store.get('gp-lang') || ((navigator.language || 'es').toLowerCase().startsWith('en') ? 'en' : 'es');
    S.theme = store.get('gp-theme') || 'auto';
    applyTheme();
    wire();
    if (!S.token) {
      const n = $('#no-token'); n.hidden = false; n.textContent = L().no_token; applyLang(); return;
    }
    const [st, ex] = await Promise.all([api('/api/state'), api('/api/examples')]);
    if (!st.ok) { const n = $('#no-token'); n.hidden = false; n.textContent = L().no_token; applyLang(); return; }
    S.cfg = st.data; S.examples = ex.data || [];
    $('#plan').value = S.cfg.plan; $('#profile').value = S.cfg.profile;
    applyLang();
  }
  init();
})();
