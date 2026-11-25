// GatePilot (piloto): interfaz local con el lenguaje visual de DataPilot.
// Sin dependencias ni recursos externos (CSP estricta). Todo texto dinámico entra con textContent / nodos DOM.
(() => {
  'use strict';

  /* ------------------------------------------------------------------ textos (español neutro e inglés) */
  const T = {
    es: {
      pilot: 'Piloto', new_chat: 'Nueva conversación', hide_sidebar: 'Ocultar barra lateral', show_sidebar: 'Mostrar barra lateral',
      sec_examples: 'Ejemplos', sec_settings: 'Ajustes', plan: 'Plan de Gemini', plan_free: 'Gratuito', plan_paid: 'De pago', profile: 'Perfil',
      p_personal: 'Personal', p_equilibrado: 'Equilibrado', p_estricto: 'Estricto', forced: 'El plan gratuito fuerza el perfil Estricto.',
      mode: 'Modo de envío', mode_demo: 'Demostración', model: 'Modelo', model_auto: 'Automático',
      english_prompt: 'Prompt de imágenes en inglés', on: 'Activado', off: 'Apagado',
      english_note: 'La IA local reescribe en inglés los pedidos de imagen o logo antes de enviarlos: los generadores los entienden mejor.',
      ai_ready: 'IA local: lista', ai_loading: 'IA local: cargando…', ai_absent: 'IA local: no encontrada', ai_error: 'IA local: con error', ai_off: 'IA local: apagada',
      audit: 'Auditoría', theme: 'Cambiar tema', brief: 'Brief', send: 'Revisar con la aduana',
      g_images: 'Imágenes', g_texts: 'Textos', g_brand: 'Identidad de marca',
      hero_p: 'Escribe tu pedido de marketing. Antes de que salga, la aduana protege los datos personales, te avisa de riesgos y te deja revisar exactamente lo que se envía. El análisis corre en esta computadora.',
      placeholder: 'Escribe tu pedido de marketing…', brief_hint: 'Opcional. Completa lo que sepas y se agrega a tu pedido. No pongas datos personales.', brief_apply: 'Agregar al pedido',
      live_idle: 'La aduana revisa lo que escribes', live_analyzing: 'Revisando…',
      note_demo: 'Modo demostración · nada sale de tu equipo', note_gemini: 'Gemini · solo sale el texto protegido',
      st_permitir: 'Limpio', st_avisar: 'Con avisos', st_ofuscar: 'Protegido', st_confirmar: 'Requiere tu decisión', st_bloquear: 'Bloqueado',
      step_title: 'Revisión de la aduana', chip_analyzing: 'Revisando…', chip_waiting: 'Esperando tu aprobación', chip_blocked: 'Bloqueado', chip_sending: 'Enviando…',
      chip_sent: 'Enviado', chip_cancel: 'Cancelado', chip_error: 'Con error',
      approve_demo: 'GatePilot quiere enviar este texto al proveedor de demostración.', approve_gemini: 'GatePilot quiere enviar este texto a Gemini.',
      approve_hint: 'Revísalo antes de aceptar.', blocked_hint: 'Quita o reemplaza los datos marcados y vuelve a revisar.',
      btn_cancel: 'Cancelar', btn_send: 'Enviar', btn_edit: 'Editar pedido', sent_ok: 'Enviado y respuesta recibida', cancelled: 'Cancelaste este envío. Nada salió de tu equipo.',
      g_dato: 'Datos', g_legal: 'Avisos legales', g_calidad: 'Calidad del pedido', questions_title: 'Para mejorar tu pedido', questions_hint: 'Elige una pregunta: se agrega a tu pedido para que lo completes.',
      a_bloquear: 'Bloquea el envío', a_ofuscar: 'Se protege', a_confirmar: 'Requiere confirmación', a_avisar: 'Aviso', a_calidad: 'Sugerencia',
      remove: 'Quitar', removed: '[dato quitado]', use_schema: 'Usar el esquema', conf: 'confianza', rows: 'filas',
      sent_title: 'Texto que se enviará', sent_label: 'texto', sent_title_es: 'Tu pedido protegido', sent_title_en: 'Texto que se enviará · prompt en inglés',
      en_by: 'preparado por la IA local', en_used: 'prompt en inglés',
      en_loading: 'La IA local está preparando el prompt en inglés…', en_waiting: 'La IA local todavía está cargando (unos segundos). Luego prepara el prompt en inglés.',
      en_unavailable: 'La IA local no está lista: se enviará tu pedido protegido tal como está.',
      en_fail: 'La IA local no logró un prompt en inglés que pase la verificación: se enviará tu pedido protegido tal como está.', copy: 'Copiar', copied: 'Copiado', protected: 'protegidos', blocked: 'bloqueados',
      view_markers: 'Ver con marcadores', view_restored: 'Ver con los datos restituidos', demo_note: 'Respuesta de demostración: no viene de Gemini. Sirve para ver cómo se restituyen los datos.',
      no_image: 'Pediste una imagen, pero el modelo respondió solo con texto. Prueba con otro modelo (los de imagen llevan «image» en el nombre) o revisa si tu plan los incluye. Modelo usado:',
      ai_image: 'Imagen generada por IA', demo_image: 'Ilustración de demostración · no es una imagen de Gemini', unresolved: 'Marcadores que no se pudieron restituir: ', restored_note: 'Los datos protegidos se restituyeron en tu equipo.',
      disclaimer: 'GatePilot reduce riesgos pero no es infalible ni asesoramiento legal. Los datos personales se detectan con reglas simples; la IA local solo reescribe pedidos de imagen.',
      audit_title: 'Auditoría local', audit_hint: 'Qué salió de tu computadora y por qué. No se guardan los datos personales, solo categorías y una huella del texto.',
      audit_empty: 'Todavía no hay envíos registrados.', audit_clear: 'Borrar registro', audit_clear_q: '¿Borrar todo el registro de auditoría?', close: 'Cerrar',
      c_when: 'Fecha', c_mode: 'Modo', c_decision: 'Decisión', c_cats: 'Categorías', c_sent: 'Enviado', yes: 'Sí', no: 'No',
      error_generic: 'No se pudo completar la operación.', no_key_hint: 'No hay clave de Gemini en este equipo (configura GEMINI_API_KEY y reinicia).', no_token: 'Falta el token de sesión. Abre la dirección completa que mostró el programa al arrancar.',
      b_goal: 'Objetivo', b_audience: 'Audiencia', b_product: 'Producto / servicio', b_channel: 'Canal y formato', b_tone: 'Tono', b_cta: 'Llamado a la acción', b_limits: 'Restricciones', b_language: 'Idioma',
      morning: 'Buenos días', afternoon: 'Buenas tardes', evening: 'Buenas noches', hero_q: '¿Qué le pedimos hoy a la IA?', chars_note: 'líneas',
    },
    en: {
      pilot: 'Pilot', new_chat: 'New conversation', hide_sidebar: 'Hide sidebar', show_sidebar: 'Show sidebar',
      sec_examples: 'Examples', sec_settings: 'Settings', plan: 'Gemini plan', plan_free: 'Free', plan_paid: 'Paid', profile: 'Profile',
      p_personal: 'Personal', p_equilibrado: 'Balanced', p_estricto: 'Strict', forced: 'The free plan forces the Strict profile.',
      mode: 'Send mode', mode_demo: 'Demo', model: 'Model', model_auto: 'Automatic',
      english_prompt: 'English image prompts', on: 'On', off: 'Off',
      english_note: 'The local AI rewrites image and logo requests in English before sending them: generators understand them better.',
      ai_ready: 'Local AI: ready', ai_loading: 'Local AI: loading…', ai_absent: 'Local AI: not found', ai_error: 'Local AI: error', ai_off: 'Local AI: off',
      audit: 'Audit', theme: 'Change theme', brief: 'Brief', send: 'Review with customs',
      g_images: 'Images', g_texts: 'Texts', g_brand: 'Brand identity',
      hero_p: 'Write your marketing request. Before it leaves, customs protects personal data, warns you about risks and lets you review exactly what is sent. The analysis runs on this computer.',
      placeholder: 'Write your marketing request…', brief_hint: 'Optional. Fill in what you know and it is added to your request. Do not enter personal data.', brief_apply: 'Add to request',
      live_idle: 'Customs checks what you write', live_analyzing: 'Checking…',
      note_demo: 'Demo mode · nothing leaves your computer', note_gemini: 'Gemini · only the protected text leaves',
      st_permitir: 'Clean', st_avisar: 'With notices', st_ofuscar: 'Protected', st_confirmar: 'Needs your decision', st_bloquear: 'Blocked',
      step_title: 'Customs review', chip_analyzing: 'Checking…', chip_waiting: 'Waiting for your approval', chip_blocked: 'Blocked', chip_sending: 'Sending…',
      chip_sent: 'Sent', chip_cancel: 'Cancelled', chip_error: 'Error',
      approve_demo: 'GatePilot wants to send this text to the demo provider.', approve_gemini: 'GatePilot wants to send this text to Gemini.',
      approve_hint: 'Review it before accepting.', blocked_hint: 'Remove or replace the flagged data and review again.',
      btn_cancel: 'Cancel', btn_send: 'Send', btn_edit: 'Edit request', sent_ok: 'Sent and response received', cancelled: 'You cancelled this send. Nothing left your computer.',
      g_dato: 'Data', g_legal: 'Legal notices', g_calidad: 'Request quality', questions_title: 'To improve your request', questions_hint: 'Pick a question: it is added to your request for you to complete.',
      a_bloquear: 'Blocks sending', a_ofuscar: 'Protected', a_confirmar: 'Needs confirmation', a_avisar: 'Notice', a_calidad: 'Suggestion',
      remove: 'Remove', removed: '[removed]', use_schema: 'Use the schema', conf: 'confidence', rows: 'rows',
      sent_title: 'Text that will be sent', sent_label: 'text', sent_title_es: 'Your protected request', sent_title_en: 'Text that will be sent · English prompt',
      en_by: 'prepared by the local AI', en_used: 'English prompt',
      en_loading: 'The local AI is preparing the English prompt…', en_waiting: 'The local AI is still loading (a few seconds). Then it prepares the English prompt.',
      en_unavailable: 'The local AI is not ready: your protected request will be sent as it is.',
      en_fail: 'The local AI could not produce an English prompt that passes verification: your protected request will be sent as it is.', copy: 'Copy', copied: 'Copied', protected: 'protected', blocked: 'blocked',
      view_markers: 'View with markers', view_restored: 'View with restored data', demo_note: 'Demo response: it does not come from Gemini. It shows how data is restored.',
      no_image: 'You asked for an image, but the model answered with text only. Try another model (image models have “image” in the name) or check whether your plan includes them. Model used:',
      ai_image: 'AI-generated image', demo_image: 'Demo illustration · not a Gemini image', unresolved: 'Markers that could not be restored: ', restored_note: 'Protected data was restored on your computer.',
      disclaimer: 'GatePilot reduces risk but is not infallible nor legal advice. Personal data is detected with simple rules; the local AI only rewrites image requests.',
      audit_title: 'Local audit', audit_hint: 'What left your computer and why. Personal data is not stored, only categories and a fingerprint of the text.',
      audit_empty: 'No sends recorded yet.', audit_clear: 'Clear log', audit_clear_q: 'Clear the whole audit log?', close: 'Close',
      c_when: 'Date', c_mode: 'Mode', c_decision: 'Decision', c_cats: 'Categories', c_sent: 'Sent', yes: 'Yes', no: 'No',
      error_generic: 'The operation could not be completed.', no_key_hint: 'There is no Gemini key on this computer (set GEMINI_API_KEY and restart).', no_token: 'The session token is missing. Open the full address shown when the program started.',
      b_goal: 'Goal', b_audience: 'Audience', b_product: 'Product / service', b_channel: 'Channel and format', b_tone: 'Tone', b_cta: 'Call to action', b_limits: 'Restrictions', b_language: 'Language',
      morning: 'Good morning', afternoon: 'Good afternoon', evening: 'Good evening', hero_q: 'What do we ask the AI today?', chars_note: 'lines',
    },
  };
  const FEATURED = ['CU-14', 'CU-10', 'CU-02', 'CU-17', 'CU-04', 'CU-13'];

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

  const ICONS = {
    shield: ['M12 3 4.5 6v5.5c0 4.6 3.2 7.6 7.5 9.5 4.3-1.9 7.5-4.9 7.5-9.5V6z'],
    shieldcheck: ['M12 3 4.5 6v5.5c0 4.6 3.2 7.6 7.5 9.5 4.3-1.9 7.5-4.9 7.5-9.5V6z', 'm8.8 12 2.4 2.4 4.2-4.8'],
    plus: ['M12 5v14M5 12h14'],
    sidebar: ['M4 5h16v14H4zM9 5v14'],
    arrowup: ['M12 19V5M6 11l6-6 6 6'],
    chev: ['m9 6 6 6-6 6'],
    image: ['M4 5h16v14H4z', 'M4 16l4.5-4.5 3.5 3.5 3-3L20 16', 'M9 9.5h.01'],
    text: ['M5 6h14M12 6v13M9 19h6'],
    palette: ['M12 3a9 9 0 1 0 0 18c1.3 0 2-.8 2-1.7 0-.5-.2-.9-.5-1.3-.3-.4-.5-.8-.5-1.3 0-1 .8-1.7 1.8-1.7H17a4 4 0 0 0 4-4c0-4.4-4-8-9-8z', 'M7.5 11h.01M10 7.5h.01M14 7.5h.01'],
    sun: ['M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8z', 'M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4'],
    moon: ['M20 14.5A8 8 0 1 1 9.5 4 6.5 6.5 0 0 0 20 14.5z'],
    list: ['M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01'],
    check: ['m5 12.5 4.5 4.5L19 7.5'],
    x: ['M6 6l12 12M18 6 6 18'],
    alert: ['M12 4 3 20h18z', 'M12 10v4.5M12 17.5h.01'],
    copy: ['M9 9h10v11H9z', 'M5 15V4h10'],
    pencil: ['M4 20h4l10.5-10.5a2.8 2.8 0 0 0-4-4L4 16z'],
    sparkle: ['M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z'],
    sliders: ['M4 7h9M17 7h3M4 12h3M11 12h9M4 17h11M19 17h1', 'M15 5v4M9 10v4M17 15v4'],
  };
  function ico(name, cls = '') {
    const ns = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(ns, 'svg');
    svg.setAttribute('viewBox', '0 0 24 24');
    svg.setAttribute('class', 'ico ' + cls);
    svg.setAttribute('aria-hidden', 'true');
    for (const d of ICONS[name] || []) {
      const p = document.createElementNS(ns, 'path');
      p.setAttribute('d', d);
      svg.append(p);
    }
    return svg;
  }
  function put(sel, ...nodes) { const e = typeof sel === 'string' ? $(sel) : sel; e.textContent = ''; e.append(...nodes); }

  const S = {
    token: null, lang: 'es', theme: 'dark', cfg: null, examples: [], turns: [], conv: uid(), mode: 'demo', model: '',
    draft: null, draftText: '', draftId: 0, english: store.get('gp-english') !== 'off',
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
  function toast(msg) {
    const box = $('#toasts');
    const t = h('div', { class: 'toast', text: msg });
    box.append(t);
    setTimeout(() => t.remove(), 3200);
  }
  function busy(on) { $('#progress').classList.toggle('on', on); }

  /* ------------------------------------------------------------------ marcado de texto */
  function markedText(text, analysis, parent) {
    if (!analysis) { parent.append(text); return; }
    const prio = { dato: 0, legal: 1, calidad: 2 };
    const spans = analysis.findings.filter((f) => f.end > f.start).sort((x, y) => x.start - y.start || prio[x.kind] - prio[y.kind]);
    let cur = 0;
    for (const f of spans) {
      if (f.start < cur) continue;
      if (f.start > cur) parent.append(text.slice(cur, f.start));
      parent.append(h('mark', { class: f.kind === 'calidad' ? 'hl-calidad' : 'hl-' + f.action, text: text.slice(f.start, f.end), title: f.label }));
      cur = f.end;
    }
    parent.append(text.slice(cur));
  }
  const MARKER_RX = /(\[(?:PERSONA|EMAIL|TELEFONO|CEDULA|RUC|CUENTA|TARJETA|IBAN|IP)_\d+\])|(\[BLOQUEADO: [^\]]+\])/g;
  function tokenized(text, parent) {
    let pos = 0, prot = 0, blk = 0;
    for (const m of text.matchAll(MARKER_RX)) {
      if (m.index > pos) parent.append(text.slice(pos, m.index));
      parent.append(h('span', { class: m[1] ? 'tok-marker' : 'tok-blocked', text: m[0] }));
      if (m[1]) prot++; else blk++;
      pos = m.index + m[0].length;
    }
    parent.append(text.slice(pos));
    return { prot, blk };
  }
  function mask(t) {
    if (t.includes('\n')) return `${t.split('\n').filter((x) => x.trim()).length} ${L().rows}`;
    if (t.length <= 4) return '••••';
    return t[0] + '•'.repeat(Math.min(8, t.length - 2)) + t[t.length - 1];
  }

  /* ------------------------------------------------------------------ markdown mínimo (seguro) */
  const RS = '', RE = '';
  function inline(parent, text) {
    const rx = /(([^]*))|(\*\*([^*]+)\*\*)|(`([^`]+)`)|(\*([^*\s][^*]*)\*)/g;
    let pos = 0;
    for (const m of text.matchAll(rx)) {
      if (m.index > pos) parent.append(text.slice(pos, m.index));
      if (m[1] !== undefined) parent.append(h('span', { class: S._markersView ? 'marker' : 'restored', text: m[2] }));
      else if (m[3] !== undefined) { const s = h('strong'); inline(s, m[4]); parent.append(s); }
      else if (m[5] !== undefined) parent.append(h('code', { text: m[6] }));
      else { const s = h('em'); inline(s, m[8]); parent.append(s); }
      pos = m.index + m[0].length;
    }
    if (pos < text.length) parent.append(text.slice(pos));
  }
  function renderMd(root, text) {
    const lines = text.split('\n');
    let i = 0, para = [];
    const flush = () => { if (para.length) { const p = h('p'); inline(p, para.join('\n')); root.append(p); para = []; } };
    while (i < lines.length) {
      const ln = lines[i];
      if (/^```/.test(ln)) {
        flush(); const buf = []; i++;
        while (i < lines.length && !/^```/.test(lines[i])) buf.push(lines[i++]);
        i++; root.append(h('pre', {}, h('code', { text: buf.join('\n').replace(/[]/g, '') })));
        continue;
      }
      const hd = /^(#{1,4})\s+(.*)$/.exec(ln);
      if (hd) { flush(); const e = h('h' + hd[1].length); inline(e, hd[2]); root.append(e); i++; continue; }
      if (/^\s*([-*]|\d+\.)\s+/.test(ln)) {
        flush(); const ordered = /^\s*\d+\./.test(ln); const list = h(ordered ? 'ol' : 'ul');
        while (i < lines.length && /^\s*([-*]|\d+\.)\s+/.test(lines[i])) { const li = h('li'); inline(li, lines[i].replace(/^\s*([-*]|\d+\.)\s+/, '')); list.append(li); i++; }
        root.append(list); continue;
      }
      if (/^>\s?/.test(ln)) { flush(); const q = h('blockquote'); inline(q, ln.replace(/^>\s?/, '')); root.append(q); i++; continue; }
      if (!ln.trim()) { flush(); i++; continue; }
      para.push(ln); i++;
    }
    flush();
  }

  /* ------------------------------------------------------------------ idioma, tema y barra lateral */
  function applyLang() {
    const tr = L();
    document.documentElement.lang = S.lang;
    $$('[data-i18n]').forEach((e) => { const v = tr[e.dataset.i18n]; if (v != null) e.textContent = v; });
    $$('[data-i18n-ph]').forEach((e) => { const v = tr[e.dataset.i18nPh]; if (v != null) e.placeholder = v; });
    $$('[data-i18n-aria]').forEach((e) => { const v = tr[e.dataset.i18nAria]; if (v != null) { e.setAttribute('aria-label', v); e.title = v; } });
    $$('input[data-brief]').forEach((i) => { const l = i.closest('label'); if (l && l.firstChild) l.firstChild.nodeValue = tr['b_' + i.dataset.brief]; });
    $('#lang-btn').textContent = S.lang.toUpperCase();
    put('#new-chat', ico('plus'), h('span', { class: 'label', text: tr.new_chat }));
    renderForcedNote(); renderSettings(); renderAi(); renderExamples(); renderHero(); renderThread(); renderLive(); renderNote();
  }
  function applyTheme() {
    document.documentElement.setAttribute('data-theme', S.theme);
    put('#theme-btn', ico(S.theme === 'dark' ? 'sun' : 'moon'));
  }
  const narrow = () => window.matchMedia('(max-width: 820px)').matches;
  function setSidebar(open) {
    const app = $('#app');
    if (narrow()) { app.classList.toggle('sb-open', open); app.classList.remove('sb-collapsed'); }
    else { app.classList.toggle('sb-collapsed', !open); app.classList.remove('sb-open'); }
  }
  const sidebarOpen = () => (narrow() ? $('#app').classList.contains('sb-open') : !$('#app').classList.contains('sb-collapsed'));

  /* ------------------------------------------------------------------ barra lateral y portada */
  function groupIcon(g) { return g === 'imagenes' ? 'image' : g === 'textos' ? 'text' : 'palette'; }
  function loadExample(ex) {
    const ta = $('#input');
    ta.value = ex[S.lang];
    autosize(); updateSend(); scheduleDraft(); ta.focus();
    if (narrow()) setSidebar(false);
  }
  function renderExamples() {
    const root = $('#examples');
    root.textContent = '';
    const groups = { imagenes: L().g_images, textos: L().g_texts, marca: L().g_brand };
    for (const [key, name] of Object.entries(groups)) {
      const items = S.examples.filter((e) => e.group === key);
      if (!items.length) continue;
      root.append(h('div', { class: 'group-label', text: name }));
      for (const ex of items) {
        root.append(h('button', { class: 'nav-item', type: 'button', onclick: () => loadExample(ex) },
          h('span', { class: 'kind-badge ' + key }, ico(groupIcon(key))),
          h('span', { class: 'label', text: ex['title_' + S.lang] }),
          h('span', { class: 'meta', text: ex.id.replace('CU-', '') })));
      }
    }
  }
  function renderHero() {
    const hero = $('#hero');
    hero.hidden = S.turns.length > 0;
    if (S.turns.length) return;
    const hr = new Date().getHours();
    const greet = hr < 12 ? L().morning : hr < 20 ? L().afternoon : L().evening;
    hero.textContent = '';
    hero.append(h('span', { class: 'mark' }, ico('shieldcheck')), h('h1', { text: `${greet}. ${L().hero_q}` }), h('p', { text: L().hero_p }));
    const grid = h('div', { class: 'suggestions' });
    for (const id of FEATURED) {
      const ex = S.examples.find((e) => e.id === id);
      if (!ex) continue;
      grid.append(h('button', { class: 'suggestion', type: 'button', onclick: () => loadExample(ex) },
        h('span', { class: 'kind-badge ' + ex.group }, ico(groupIcon(ex.group))),
        h('span', {}, h('b', { text: ex['title_' + S.lang] }), h('span', { class: 'sub', text: ex[S.lang].split('\n')[0] }))));
    }
    hero.append(grid);
  }
  function renderSettings() {
    for (const b of $$('#seg-plan button')) b.setAttribute('aria-checked', String(b.dataset.v === (S.cfg ? S.cfg.plan : 'gratuito')));
    for (const b of $$('#seg-mode button')) b.setAttribute('aria-checked', String(b.dataset.v === S.mode));
    if (S.cfg) $('#profile').value = S.cfg.profile;
    $('#model-wrap').hidden = S.mode !== 'gemini';
    for (const b of $$('#seg-english button')) b.setAttribute('aria-checked', String(b.dataset.v === (S.english ? 'on' : 'off')));
  }
  function renderAi() {
    const ai = (S.cfg && S.cfg.ai_local) || { status: 'off' };
    const map = { ready: ['ok', 'ai_ready'], loading: ['loading', 'ai_loading'], idle: ['loading', 'ai_loading'], absent: ['warn', 'ai_absent'], error: ['err', 'ai_error'], off: ['warn', 'ai_off'] };
    const [dot, key] = map[ai.status] || map.off;
    $('#ai-dot').className = 'dot ' + dot;
    $('#ai-text').textContent = L()[key] + (ai.status === 'ready' && ai.model ? ` · ${ai.model}` : '');
    $('#status-pill').title = ai.detail || '';
  }
  let aiTimer;
  function pollAi() {
    clearTimeout(aiTimer);
    if (!S.cfg || S.cfg.ai_local.status !== 'loading') return;
    aiTimer = setTimeout(async () => {
      const st = await api('/api/state');
      if (st.ok) {
        S.cfg = st.data; renderAi();
        if (S.cfg.ai_local.status !== 'loading') for (const t of S.turns) if (t.english && t.english.phase === 'waiting') fetchEnglish(t);
      }
      pollAi();
    }, 1500);
  }
  function renderForcedNote() {
    const n = $('#forced-note');
    n.hidden = !(S.cfg && S.cfg.forced_by_plan);
    n.textContent = L().forced;
  }
  function renderNote() {
    $('#model-note').textContent = S.mode === 'gemini' ? L().note_gemini : L().note_demo;
  }

  /* ------------------------------------------------------------------ vista en vivo del borrador */
  const ACT_DOT = { permitir: 'ok', avisar: 'info', ofuscar: 'warn', confirmar: 'orange', bloquear: 'err' };
  let draftTimer;
  function scheduleDraft() {
    clearTimeout(draftTimer);
    const text = $('#input').value;
    if (!text.trim()) { S.draft = null; renderLive(); return; }
    $('#live-dot').className = 'dot loading'; $('#live-text').textContent = L().live_analyzing;
    draftTimer = setTimeout(runDraft, 320);
  }
  async function runDraft() {
    const text = $('#input').value;
    const id = ++S.draftId;
    if (!text.trim()) { S.draft = null; renderLive(); return; }
    const r = await api('/api/analyze', { method: 'POST', body: { text, conversation_id: S.conv, lang: S.lang } });
    if (id !== S.draftId || !r.ok) return;
    S.draft = r.data; S.draftText = text; renderLive();
  }
  function renderLive() {
    const dot = $('#live-dot'), txt = $('#live-text'), pill = $('#live-pill');
    const a = S.draft;
    if (!a || !$('#input').value.trim()) { dot.className = 'dot'; txt.textContent = L().live_idle; pill.title = ''; return; }
    const act = a.decision.action;
    const n = a.findings.filter((f) => f.kind === 'dato' && f.action !== 'permitir').length;
    dot.className = 'dot ' + ACT_DOT[act];
    txt.textContent = L()['st_' + act] + (n ? ` · ${n}` : '');
    pill.title = a.decision.summary;
  }

  /* ------------------------------------------------------------------ turnos */
  function newTurn(text) {
    return { id: uid(), text, analysis: null, analysisText: '', phase: 'analyzing', open: true, resp: null, err: null, markers: false, fresh: true };
  }
  async function analyzeTurn(turn) {
    turn.phase = turn.phase === 'sent' ? 'sent' : 'analyzing';
    const text = turn.text;
    renderThread(); busy(true);
    const r = await api('/api/analyze', { method: 'POST', body: { text, conversation_id: S.conv, lang: S.lang } });
    busy(false);
    if (!r.ok) { turn.err = L().error_generic; turn.phase = 'error'; renderThread(); return; }
    turn.analysis = r.data; turn.analysisText = text;
    if (turn.phase !== 'sent') { turn.phase = 'review'; maybeEnglish(turn); }
    renderThread();
  }
  /* El prompt en inglés lo prepara la IA local; el servidor lo vuelve a verificar al enviar. */
  async function fetchEnglish(turn) {
    const text = turn.text;
    const ai = (S.cfg && S.cfg.ai_local) || { status: 'off' };
    if (ai.status === 'loading' || ai.status === 'idle') { turn.english = { phase: 'waiting' }; renderThread(); return; }
    if (ai.status !== 'ready') { turn.english = { phase: 'fail', note: 'unavailable' }; renderThread(); return; }
    turn.english = { phase: 'loading' }; renderThread();
    const r = await api('/api/rewrite', { method: 'POST', body: { text, conversation_id: S.conv, lang: S.lang } });
    if (turn.text !== text || !turn.english || turn.english.phase !== 'loading') return; // el pedido cambió mientras tanto
    const d = r.data || {};
    turn.english = r.ok && d.applies && d.ok ? { phase: 'ok', prompt: d.prompt, ms: d.ms } : { phase: 'fail', note: (r.ok && d.note) || 'error' };
    renderThread();
  }
  function maybeEnglish(turn) {
    turn.english = null;
    const a = turn.analysis;
    if (S.english && a && a.image_request && a.decision.action !== 'bloquear') fetchEnglish(turn);
  }
  async function submit(text) {
    const turn = newTurn(text);
    S.turns.push(turn);
    $('#input').value = ''; autosize(); S.draft = null; renderLive(); updateSend();
    renderHero(); renderThread(true);
    await analyzeTurn(turn);
    scrollEnd();
  }
  function editTurn(turn) {
    const ta = $('#input');
    ta.value = turn.text;
    S.turns = S.turns.filter((t) => t !== turn);
    renderHero(); renderThread(); autosize(); updateSend(); scheduleDraft(); ta.focus();
  }
  function replaceInTurn(turn, f, value) {
    if (turn.analysisText !== turn.text) return;
    turn.text = turn.text.slice(0, f.start) + value + turn.text.slice(f.end);
    analyzeTurn(turn);
  }
  function addQuestion(turn, q) {
    const ta = $('#input');
    ta.value = turn.text + (turn.text.endsWith('\n') ? '' : '\n') + q.prefix;
    S.turns = S.turns.filter((t) => t !== turn);
    renderHero(); renderThread(); autosize(); updateSend(); scheduleDraft(); ta.focus();
    ta.setSelectionRange(ta.value.length, ta.value.length);
  }
  async function approve(turn) {
    if (!turn.analysis || turn.analysis.decision.action === 'bloquear' || turn.phase !== 'review') return;
    if (turn.english && turn.english.phase === 'loading') return; // espera unos segundos al prompt en inglés
    const en = turn.english && turn.english.phase === 'ok' ? turn.english : null;
    turn.phase = 'sending'; turn.err = null; renderThread(); scrollEnd(); busy(true);
    const r = await api('/api/send', { method: 'POST', body: { text: turn.text, conversation_id: S.conv, lang: S.lang, mode: S.mode, model: S.model || null, confirm: true,
      use_english: !!en, english_prompt: en ? en.prompt : null } });
    busy(false);
    if (r.ok) {
      turn.resp = r.data; turn.phase = 'sent'; turn.open = false; turn.markers = false;
      if (!r.data.english.used) turn.english = r.data.english.requested ? { phase: 'fail', note: r.data.english.note } : null;
      renderThread(); scrollEnd(); toast(L().sent_ok);
    } else {
      const d = r.data || {};
      if (d.analysis) { turn.analysis = d.analysis; turn.analysisText = turn.text; }
      turn.err = d.message || L().error_generic;
      turn.phase = d.code === 'blocked' ? 'review' : 'review';
      renderThread();
    }
  }
  function cancelTurn(turn) { turn.phase = 'cancelled'; turn.open = true; renderThread(); }

  const chipFor = (f) => {
    if (f.kind === 'calidad') return h('span', { class: 'chip calidad', text: L().a_calidad });
    const t = f.action === 'ofuscar' && f.marker ? `${L().a_ofuscar} → ${f.marker}` : L()['a_' + f.action] || f.action;
    return h('span', { class: 'chip ' + f.action, text: t });
  };
  function findingRow(turn, f) {
    const raw = turn.analysisText.slice(f.start, f.end);
    const meta = h('div', { class: 'f-meta' });
    if (f.end > f.start) meta.append(h('span', { class: 'f-excerpt', text: f.kind === 'dato' ? mask(raw) : raw.length > 40 ? raw.slice(0, 40) + '…' : raw }));
    meta.append(h('span', { text: `${L().conf} ${Math.round(f.confidence * 100)} %` }));
    const row = h('div', { class: `frow act-${f.action} kind-${f.kind}` },
      h('div', { class: 'f-head' }, h('span', { class: 'f-label', text: f.label }), chipFor(f)),
      h('div', { class: 'f-reason', text: f.reason }), meta);
    if (f.kind === 'dato' && (f.action === 'bloquear' || f.action === 'confirmar') && turn.phase === 'review') {
      const acts = h('div', { class: 'f-actions' });
      if (f.suggestion) acts.append(h('button', { class: 'btn sm', type: 'button', text: L().use_schema, onclick: () => replaceInTurn(turn, f, f.suggestion) }));
      acts.append(h('button', { class: 'btn sm ghost', type: 'button', text: L().remove, onclick: () => replaceInTurn(turn, f, L().removed) }));
      row.append(acts);
    }
    return row;
  }

  function stepCard(turn) {
    const a = turn.analysis;
    const act = a ? a.decision.action : null;
    let state = 'pending', chip = null;
    if (turn.phase === 'analyzing') { chip = h('span', { class: 'chip' }, h('span', { class: 'spinner' }), L().chip_analyzing); }
    else if (turn.phase === 'sending') { chip = h('span', { class: 'chip' }, h('span', { class: 'spinner' }), L().chip_sending); }
    else if (turn.phase === 'sent') { state = 'ok'; chip = h('span', { class: 'chip' }, h('span', { class: 'dot ok' }), L().chip_sent); }
    else if (turn.phase === 'cancelled') { state = 'denied'; chip = h('span', { class: 'chip' }, h('span', { class: 'dot warn' }), L().chip_cancel); }
    else if (turn.phase === 'error') { state = 'blocked'; chip = h('span', { class: 'chip' }, L().chip_error); }
    else if (act === 'bloquear') { state = 'blocked'; chip = h('span', { class: 'chip' }, h('span', { class: 'dot err' }), L().chip_blocked); }
    else { chip = h('span', { class: 'chip' }, h('span', { class: 'dot loading' }), L().chip_waiting); }

    const sub = a && turn.phase !== 'analyzing' ? L()['st_' + act] : '';
    const head = h('button', { class: 'step-head', type: 'button', 'aria-expanded': String(turn.open), onclick: () => { turn.open = !turn.open; renderThread(); } },
      ico('chev', 'sm'), ico('shield', 'sm'), h('span', { class: 'grow' }, L().step_title, sub ? h('span', { class: 'sub', text: sub }) : null), chip);

    const pad = h('div', { class: 'pad' });
    if (a && turn.phase !== 'analyzing') {
      const demo = S.mode !== 'gemini';
      if (turn.err) pad.append(h('div', { class: 'notice err' }, ico('alert', 'sm'), h('div', { text: turn.err })));
      if (turn.phase === 'cancelled') {
        pad.append(h('div', { class: 'approval' }, h('div', { class: 'txt', text: L().cancelled }),
          h('div', { class: 'actions' }, h('button', { class: 'btn', type: 'button', text: L().btn_edit, onclick: () => editTurn(turn) }))));
      } else if (turn.phase === 'review' || turn.phase === 'sending') {
        if (act === 'bloquear') {
          pad.append(h('div', { class: 'approval err' }, h('div', { class: 'txt' }, a.decision.summary, h('small', { text: L().blocked_hint })),
            h('div', { class: 'actions' }, h('button', { class: 'btn', type: 'button', text: L().btn_edit, onclick: () => editTurn(turn) }))));
        } else {
          pad.append(h('div', { class: 'approval' },
            h('div', { class: 'txt' }, demo ? L().approve_demo : L().approve_gemini, h('small', {}, L().approve_hint + ' ', h('kbd', { text: 'Ctrl' }), ' + ', h('kbd', { text: 'Enter' }), ' · ', h('kbd', { text: 'Esc' }))),
            h('div', { class: 'actions' },
              h('button', { class: 'btn', type: 'button', text: L().btn_cancel, disabled: turn.phase === 'sending', onclick: () => cancelTurn(turn) }),
              h('button', { class: 'btn primary', type: 'button', text: L().btn_send, disabled: turn.phase === 'sending' || (turn.english && turn.english.phase === 'loading'), onclick: () => approve(turn) }))));
        }
      }
      const rank = { bloquear: 4, confirmar: 3, ofuscar: 2, avisar: 1, permitir: 0 };
      for (const kind of ['dato', 'legal', 'calidad']) {
        const items = a.findings.filter((f) => f.kind === kind).sort((x, y) => rank[y.action] - rank[x.action] || x.start - y.start);
        if (!items.length) continue;
        pad.append(h('div', { class: 'sec-title' }, L()['g_' + kind], h('span', { class: 'count', text: String(items.length) })));
        for (const f of items) pad.append(findingRow(turn, f));
      }
      if (a.questions.length && turn.phase === 'review') {
        pad.append(h('div', { class: 'sec-title' }, L().questions_title), h('div', { class: 'hint', text: L().questions_hint }));
        const ql = h('div', { class: 'qlist' });
        for (const q of a.questions) ql.append(h('button', { class: 'qbtn', type: 'button', text: q.text, onclick: () => addQuestion(turn, q) }));
        pad.append(ql);
      }
      const pre = h('pre');
      const counts = tokenized(a.sanitized_text, pre);
      const en = turn.english;
      const copyBtn = (txt) => h('button', { class: 'icon-btn', type: 'button', 'aria-label': L().copy, title: L().copy, onclick: async () => { try { await navigator.clipboard.writeText(txt); toast(L().copied); } catch { toast(L().error_generic); } } }, ico('copy', 'sm'));
      pad.append(h('div', { class: 'sec-title' }, en && en.phase === 'ok' ? L().sent_title_es : L().sent_title,
        counts.prot || counts.blk ? h('span', { class: 'count', text: `${counts.prot} ${L().protected} · ${counts.blk} ${L().blocked}` }) : null),
      h('div', { class: 'code' }, h('div', { class: 'code-head' }, h('span', { text: L().sent_label }), copyBtn(a.sanitized_text)), pre));
      if (en && en.phase === 'ok') {
        pad.append(h('div', { class: 'sec-title' }, L().sent_title_en,
          h('span', { class: 'count', text: L().en_by + (en.ms ? ` · ${(en.ms / 1000).toFixed(1)} s` : '') })),
        h('div', { class: 'code' }, h('div', { class: 'code-head' }, h('span', { text: 'english' }), copyBtn(en.prompt)), h('pre', { text: en.prompt })));
      } else if (en && (en.phase === 'loading' || en.phase === 'waiting')) {
        pad.append(h('div', { class: 'notice violet' }, h('span', { class: 'spinner' }), h('div', { text: en.phase === 'loading' ? L().en_loading : L().en_waiting })));
      } else if (en && en.phase === 'fail') {
        pad.append(h('div', { class: 'notice warn' }, ico('alert', 'sm'), h('div', { text: en.note === 'unavailable' ? L().en_unavailable : L().en_fail })));
      }
    }
    const step = h('div', { class: 'step' + (turn.open ? ' open' : ''), 'data-state': state }, head, h('div', { class: 'step-body' }, h('div', { class: 'inner' }, pad)));
    return step;
  }

  function responseBlock(turn) {
    const r = turn.resp;
    const box = h('div', { class: 'assistant' });
    if (r.demo) box.append(h('div', { class: 'notice violet' }, ico('sparkle', 'sm'), h('div', { text: L().demo_note })));
    if (r.image_missing) box.append(h('div', { class: 'notice warn' }, ico('alert', 'sm'), h('div', { text: L().no_image + ' ' + r.model })));
    if (r.images.length) {
      const files = h('div', { class: 'files' });
      for (const im of r.images) {
        files.append(h('div', { class: 'file-card' }, h('img', { src: `data:${im.mime};base64,${im.data_b64}`, alt: im.alt || L().ai_image }),
          h('div', { class: 'cap' }, ico('image', 'sm'), r.demo ? L().demo_image : L().ai_image)));
      }
      box.append(files);
    }
    const hexes = [...new Set((r.response.match(/#[0-9A-Fa-f]{6}\b/g) || []).map((x) => x.toUpperCase()))].slice(0, 8);
    if (hexes.length) {
      const sw = h('div', { class: 'swatches' });
      for (const hx of hexes) { const d = h('i'); d.style.backgroundColor = hx; sw.append(h('span', { class: 'swatch' }, d, hx)); }
      box.append(sw);
    }
    S._markersView = turn.markers;
    const text = r.segments.map((p) => (p.t === 'restored' ? RS + (turn.markers ? p.m : p.v) + RE : p.v)).join('');
    const md = h('div', { class: 'md' });
    renderMd(md, text);
    box.append(md);
    if (r.unresolved.length) box.append(h('div', { class: 'notice warn' }, ico('alert', 'sm'), h('div', { text: L().unresolved + r.unresolved.join(', ') })));
    const hasRestored = r.segments.some((p) => p.t === 'restored');
    const tools = h('div', { class: 'assist-tools' });
    tools.append(h('button', { class: 'btn sm ghost', type: 'button', onclick: async () => { try { await navigator.clipboard.writeText(r.response); toast(L().copied); } catch { toast(L().error_generic); } } }, ico('copy', 'sm'), L().copy));
    if (hasRestored) {
      tools.append(h('button', { class: 'btn sm ghost', type: 'button', text: turn.markers ? L().view_restored : L().view_markers, onclick: () => { turn.markers = !turn.markers; renderThread(); } }));
      if (!turn.markers) tools.append(h('span', { text: L().restored_note }));
    }
    tools.append(h('span', { class: 'mono', text: `${r.provider} · ${r.model}` + (r.english && r.english.used ? ` · ${L().en_used}` : '') }));
    box.append(tools);
    return box;
  }

  function hintChips(turn) {
    const a = turn.analysis;
    if (!a || turn.phase === 'analyzing') return null;
    const chips = [];
    const prot = a.findings.filter((f) => f.action === 'ofuscar').length;
    const blk = a.findings.filter((f) => f.action === 'bloquear').length;
    const leg = a.findings.filter((f) => f.kind === 'legal').length;
    if (blk) chips.push(h('span', { class: 'hint-chip err', text: `${blk} ${L().blocked}` }));
    if (prot) chips.push(h('span', { class: 'hint-chip warn', text: `${prot} ${L().protected}` }));
    if (leg) chips.push(h('span', { class: 'hint-chip info', text: `${leg} ${L().g_legal.toLowerCase()}` }));
    if (!chips.length) chips.push(h('span', { class: 'hint-chip ok', text: L().st_permitir }));
    return h('div', { class: 'msg-hints' }, chips);
  }

  function renderThread(forceScroll = false) {
    const root = $('#thread');
    root.textContent = '';
    for (const turn of S.turns) {
      const el = h('div', { class: 'turn' + (turn.fresh ? ' enter' : '') });
      turn.fresh = false;
      const bubble = h('div', { class: 'msg-user' + (turn.text.length > 600 || turn.text.split('\n').length > 6 ? ' long' : '') });
      markedText(turn.text, turn.analysis && turn.analysisText === turn.text ? turn.analysis : null, bubble);
      el.append(bubble);
      const chips = hintChips(turn);
      if (chips) el.append(chips);
      el.append(stepCard(turn));
      if (turn.phase === 'sending') el.append(h('div', { class: 'thinking' }, h('i'), h('i'), h('i')));
      if (turn.resp && turn.phase === 'sent') el.append(responseBlock(turn));
      root.append(el);
    }
    const first = S.turns[0];
    $('#title').textContent = first ? first.text.split('\n')[0].slice(0, 70) : L().new_chat;
    if (forceScroll) scrollEnd();
  }
  function scrollEnd() { const sc = $('#scroll'); requestAnimationFrame(() => { sc.scrollTop = sc.scrollHeight; }); }

  /* ------------------------------------------------------------------ compositor */
  function autosize() {
    const ta = $('#input');
    ta.style.height = 'auto';
    ta.style.height = Math.min(ta.scrollHeight, 220) + 'px';
  }
  function updateSend() { $('#send').disabled = !$('#input').value.trim(); }
  const lastReview = () => [...S.turns].reverse().find((t) => t.phase === 'review');

  async function openAudit() {
    const r = await api('/api/audit?limit=100');
    if (!r.ok) { toast(L().error_generic); return; }
    const tr = L();
    const head = $('#audit-table thead'), body = $('#audit-table tbody'), tot = $('#audit-totals');
    head.textContent = ''; body.textContent = ''; tot.textContent = '';
    head.append(h('tr', {}, ['c_when', 'c_mode', 'c_decision', 'c_cats', 'c_sent'].map((k) => h('th', { text: tr[k] }))));
    for (const [cat, n] of Object.entries(r.data.totals)) tot.append(h('span', { class: 'chip', text: `${cat} · ${n}` }));
    for (const e of r.data.entries) {
      body.append(h('tr', {},
        h('td', { text: e.ts.replace('T', ' ').slice(0, 19) }),
        h('td', { text: `${e.mode}${e.model ? ' · ' + e.model : ''}` }),
        h('td', {}, h('span', { class: 'chip ' + (e.decision === 'bloquear' ? 'bloquear' : e.decision === 'ofuscar' ? 'ofuscar' : ''), text: tr['st_' + e.decision] || e.decision })),
        h('td', { text: Object.entries(e.categories).map(([c, n]) => `${c} ×${n}`).join(', ') || '—' }),
        h('td', { text: e.sent ? tr.yes : tr.no })));
    }
    $('#audit-empty').hidden = r.data.entries.length > 0;
    $('#audit-table').hidden = r.data.entries.length === 0;
    $('#dlg-audit').showModal();
  }

  async function onConfig(patch) {
    const r = await api('/api/config', { method: 'POST', body: patch });
    if (!r.ok) { toast(L().error_generic); return; }
    S.cfg = r.data; renderSettings(); renderForcedNote();
    scheduleDraft();
    for (const t of S.turns.filter((x) => x.phase === 'review' || x.phase === 'cancelled')) analyzeTurn(t);
  }
  async function setMode(mode) {
    if (mode === 'gemini') {
      if (!S.cfg.gemini_key_present) { toast(L().no_key_hint); return; }
      const r = await api('/api/models');
      const msel = $('#model');
      msel.textContent = '';
      msel.append(h('option', { value: '', text: L().model_auto }));
      for (const m of (r.data && r.data.models) || []) msel.append(h('option', { value: m, text: m }));
    } else S.model = '';
    S.mode = mode; renderSettings(); renderNote(); renderThread();
  }
  function applyBrief() {
    const lines = [];
    for (const i of $$('input[data-brief]')) {
      const v = i.value.trim();
      if (v) { lines.push(`${L()['b_' + i.dataset.brief]}: ${v}`); i.value = ''; }
    }
    if (!lines.length) return;
    const ta = $('#input');
    ta.value += (ta.value && !ta.value.endsWith('\n') ? '\n\n' : '') + lines.join('\n');
    autosize(); updateSend(); scheduleDraft();
  }
  async function newConversation() {
    await api('/api/reset', { method: 'POST', body: { conversation_id: S.conv } });
    S.conv = uid(); S.turns = []; S.draft = null;
    $('#input').value = ''; autosize(); updateSend();
    renderHero(); renderThread(); renderLive(); $('#input').focus();
  }

  /* ------------------------------------------------------------------ arranque */
  function wire() {
    const ta = $('#input');
    ta.addEventListener('input', () => { autosize(); updateSend(); scheduleDraft(); });
    ta.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); $('#composer').requestSubmit(); }
    });
    $('#composer').addEventListener('submit', (e) => { e.preventDefault(); const t = ta.value.trim(); if (t) submit(ta.value); });
    document.addEventListener('keydown', (e) => {
      const turn = lastReview();
      if (!turn) return;
      if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') { e.preventDefault(); approve(turn); }
      else if (e.key === 'Escape' && !$('#dlg-audit').open) { cancelTurn(turn); }
    });
    $('#new-chat').addEventListener('click', newConversation);
    $('#sb-open').addEventListener('click', () => setSidebar(true));
    $('#sb-close').addEventListener('click', () => setSidebar(false));
    $('#theme-btn').addEventListener('click', () => { S.theme = S.theme === 'dark' ? 'light' : 'dark'; store.set('gp-theme', S.theme); applyTheme(); });
    $('#lang-btn').addEventListener('click', () => {
      S.lang = S.lang === 'es' ? 'en' : 'es'; store.set('gp-lang', S.lang); applyLang(); scheduleDraft();
      for (const t of S.turns) analyzeTurn(t);
    });
    $('#audit-btn').addEventListener('click', openAudit);
    $('#audit-clear').addEventListener('click', async () => { if (!window.confirm(L().audit_clear_q)) return; await api('/api/audit', { method: 'DELETE' }); openAudit(); });
    for (const b of $$('#seg-plan button')) b.addEventListener('click', () => onConfig({ plan: b.dataset.v }));
    for (const b of $$('#seg-mode button')) b.addEventListener('click', () => setMode(b.dataset.v));
    for (const b of $$('#seg-english button')) b.addEventListener('click', () => {
      S.english = b.dataset.v === 'on'; store.set('gp-english', b.dataset.v); renderSettings();
      for (const t of S.turns.filter((x) => x.phase === 'review')) maybeEnglish(t);
      renderThread();
    });
    $('#profile').addEventListener('change', (e) => onConfig({ profile: e.target.value }));
    $('#model').addEventListener('change', (e) => { S.model = e.target.value; });
    $('#brief-btn').addEventListener('click', () => { const b = $('#brief'); b.hidden = !b.hidden; $('#brief-btn').setAttribute('aria-expanded', String(!b.hidden)); });
    $('#brief-apply').addEventListener('click', applyBrief);
    window.matchMedia('(max-width: 820px)').addEventListener('change', () => setSidebar(!narrow()));
  }

  async function init() {
    put('#brand-mark', ico('shieldcheck'));
    put('#sb-open', ico('sidebar')); put('#sb-close', ico('sidebar')); put('#audit-btn', ico('list')); put('#brief-btn', ico('sliders')); put('#send', ico('arrowup'));
    const fromUrl = new URLSearchParams(location.search).get('t');
    if (fromUrl) { store.set('gp-token', fromUrl, true); history.replaceState(null, '', location.pathname); }
    S.token = fromUrl || store.get('gp-token', true);
    S.lang = store.get('gp-lang') || ((navigator.language || 'es').toLowerCase().startsWith('en') ? 'en' : 'es');
    S.theme = document.documentElement.getAttribute('data-theme') || 'dark';
    setSidebar(!narrow());
    applyTheme(); wire();
    if (!S.token) { applyLang(); toast(L().no_token); put('#hero', h('p', { text: L().no_token })); return; }
    const [st, ex] = await Promise.all([api('/api/state'), api('/api/examples')]);
    if (!st.ok) { applyLang(); put('#hero', h('p', { text: L().no_token })); return; }
    S.cfg = st.data; S.examples = ex.data || [];
    applyLang(); pollAi();
    $('#input').focus();
  }
  init();
})();
