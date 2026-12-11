/* Valmonté: окно оператора. Отвечает Claude через серверную часть; контакты вводятся только в формах-карточках. */
(function () {
  'use strict';
  var d = document, V = window.V, VAL = window.VAL || {}, t = V.t, $ = V.$;
  var KEY = 'val_chat', el, log, input, sendBtn, consentRow, busy = false, opened = false;
  var st = { history: [], log: [], consent: false };
  try { var s = JSON.parse(sessionStorage.getItem(KEY) || 'null'); if (s && Array.isArray(s.history)) st = s; } catch (e) {}
  function persist() { try { sessionStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {} }

  function near() { return log.scrollHeight - log.scrollTop - log.clientHeight < 90; }
  function down() { log.scrollTop = log.scrollHeight; }
  function bubble(role, text, keep) {
    var m = d.createElement('div'); m.className = 'm ' + role; m.textContent = text; log.appendChild(m);
    if (keep !== false) { st.log.push({ r: role, x: text }); persist(); }
    down(); return m;
  }
  function node(html, cls) { var n = d.createElement('div'); n.className = cls; n.innerHTML = html; log.appendChild(n); down(); return n; }
  function itemText(i) { var L = VAL.lines[i.line]; return (L ? L.title : i.line) + ' · ' + V.cartLabel(i) + ' × ' + (i.qty || 1); }

  function quick() {
    var qs = VAL.q || []; if (!qs.length) return;
    var n = node(qs.map(function (q) { return '<button type="button">' + q + '</button>'; }).join(''), 'qr');
    n.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) { n.remove(); send(b.textContent); } });
  }
  function build() {
    el = d.createElement('section'); el.className = 'chat'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-label', t.op_title);
    el.innerHTML = '<div class="ch-h"><b>' + t.op_title + '</b><div><button class="ch-new" type="button">' + t.op_new + '</button>' +
      '<button class="x" type="button" aria-label="' + t.close + '"><svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div></div>' +
      '<div class="ch-log" role="log" aria-live="polite"></div>' +
      '<form class="ch-f"><div data-consent></div><p class="msg" role="alert" hidden></p><div class="ch-in"><textarea rows="1" maxlength="800" placeholder="' + t.op_ph + '" aria-label="' + t.op_ph + '"></textarea>' +
      '<button type="submit" aria-label="' + t.send + '"><svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button></div><p class="ch-n">' + t.ai_note + '</p></form>';
    d.body.appendChild(el);
    log = $('.ch-log', el); input = $('textarea', el); sendBtn = $('.ch-in button', el); consentRow = $('[data-consent]', el);
    $('.x', el).addEventListener('click', close);
    $('.ch-new', el).addEventListener('click', function () { st = { history: [], log: [], consent: st.consent }; persist(); log.innerHTML = ''; hello(); });
    el.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
    $('form', el).addEventListener('submit', function (e) { e.preventDefault(); send(input.value); });
    input.addEventListener('keydown', function (e) { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); send(input.value); } });
    input.addEventListener('input', function () { input.style.height = 'auto'; input.style.height = Math.min(input.scrollHeight, 120) + 'px'; });
    if (!st.consent) {
      consentRow.innerHTML = '<label class="ck"><input type="checkbox"><span>' + (t.consent_chat || '').replace('{privacy}', '<a href="' + VAL.privacy + '" target="_blank" rel="noopener">' + t.privacy_link + '</a>') + '</span></label>';
    }
    if (st.log.length) st.log.forEach(function (m) { bubble(m.r, m.x, false); }); else hello();
  }
  function hello() { bubble('a', t.op_hello); quick(); }
  function off() {
    bubble('s', t.op_off, false);
    node('<div class="alt"><a class="btn" href="tel:' + VAL.phone + '">' + t.call + ' ' + VAL.phone_display + '</a></div>', 'card');
    V.config().then(function (c) { if (c.handoff) handoffCard(t.op_handoff_h, ''); });
  }
  function notice(text) { var m = $('.msg', el); m.textContent = text; m.hidden = !text; }

  function handoffCard(topic, summary) {
    var card = node('<h3>' + t.op_handoff_h + '</h3><p class="note">' + t.op_handoff_p + '</p>', 'card');
    card.appendChild(V.contactForm({ consent: 'handoff', short: true, nameOptional: true, button: t.op_handoff_btn, submit: function (v) {
      var last = st.log.slice(-8).map(function (m) { return (m.r === 'u' ? '> ' : '') + m.x; }).join('\n').slice(-1500);
      return fetch(V.API + '/api/handoff', { method: 'POST', headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ sid: V.sid, lang: VAL.lang, consent: true, contact: { name: v.name, phone: v.phone }, topic: topic || '', summary: summary || '', last_messages: last }) })
        .then(function (r) { return r.json().catch(function () { return {}; }); })
        .then(function (j) { if (!j.ok) return t.order_err; card.remove(); bubble('s', t.op_handoff_ok); V.track('chat_handoff'); return null; }, function () { return t.order_err; });
    } }));
  }
  function orderCard(ev) {
    var items = V.cartItems(); if (!items.length) return;
    var total = items.reduce(function (n, i) { return n + (VAL.lines[i.line].price || 0) * i.qty; }, 0);
    var card = node('<h3>' + t.op_order_h + '</h3><ul>' + items.map(function (i) { return '<li>' + itemText(i) + '</li>'; }).join('') + '</ul>' +
      '<p><b>' + t.subtotal + ': ' + (total ? V.money(total) : '—') + '</b>' + (ev.unpriced ? '<br><span class="note">' + t.unpriced + '</span>' : '') + '</p>', 'card');
    card.appendChild(V.contactForm({ consent: 'order', button: t.submit, submit: function (v) {
      return V.submitOrder(v, 'chat').then(function (j) {
        if (!j.ok) return j.status === 503 ? t.order_off : t.order_err;
        card.remove(); bubble('s', t.order_ok.replace('{no}', j.order_no || '') + '. ' + t.order_ok_p); V.track('chat_order', { value: j.total || 0 }); return null;
      }, function () { return t.order_err; });
    } }));
  }
  function productCards(items) {
    node((items || []).filter(function (i) { return VAL.lines[i.line]; }).map(function (i) {
      var L = VAL.lines[i.line], c = V.lineColour(i.line, i.colour || V.colour());
      return '<a class="pc" href="' + L.url + '"><img src="' + V.pairSrc(i.line, c) + '" alt=""><b>' + L.title + '</b><span>' + (L.price ? V.money(L.price) : (L.range || t.price_later_short)) + '</span></a>';
    }).join(''), 'cards');
  }

  function send(text) {
    text = (text || '').trim(); if (!text || busy) return;
    if (!st.consent) {
      var ck = $('input', consentRow); if (!ck || !ck.checked) { notice(t.need_consent); return; }
      st.consent = true; consentRow.innerHTML = ''; persist();
    }
    notice(''); input.value = ''; input.style.height = 'auto';
    var qr = log.querySelector('.qr'); if (qr) qr.remove();
    bubble('u', text); busy = true; sendBtn.disabled = true;
    var typing = bubble('a t', t.op_typing, false), cur = null, acc = '';
    V.track('chat_message');
    function fail(code) {
      typing.remove(); if (cur && !acc) cur.remove();
      if (code === 'rate_limited') bubble('s', t.op_busy, false); else if (code === 'too_long') bubble('s', t.op_long, false); else off();
    }
    fetch(V.API + '/api/chat', { method: 'POST', headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ sid: V.sid, lang: VAL.lang, consent: true, message: text, history: st.history, cart: V.cartItems(), page: location.pathname }) })
      .then(function (r) {
        if (!r.ok || !r.body) return r.json().catch(function () { return {}; }).then(function (j) { fail(j.code || 'unavailable'); });
        var reader = r.body.getReader(), dec = new TextDecoder(), buf = '';
        function handle(ev) {
          if (ev.type === 'text') {
            if (!cur) { typing.remove(); cur = d.createElement('div'); cur.className = 'm a'; log.appendChild(cur); down(); }
            var stick = near(); acc += ev.delta; cur.textContent = acc; if (stick) down();
          } else if (ev.type === 'text_reset') { acc = acc.slice(0, ev.keep || 0); if (cur) cur.textContent = acc; }
          else if (ev.type === 'cart_add') { if (V.cartAdd(ev.item, true)) bubble('s', t.op_added + ' ' + itemText(ev.item)); }
          else if (ev.type === 'cart_remove') { V.cartRemove(ev.item); bubble('s', t.op_removed + ' ' + itemText(ev.item)); }
          else if (ev.type === 'products') productCards(ev.items);
          else if (ev.type === 'order_form') orderCard(ev);
          else if (ev.type === 'handoff_form') handoffCard(ev.topic, ev.summary);
          else if (ev.type === 'done') { if (Array.isArray(ev.history)) st.history = ev.history; }
          else if (ev.type === 'error') fail(ev.code);
        }
        function pump() {
          return reader.read().then(function (x) {
            if (x.done) return;
            buf += dec.decode(x.value, { stream: true });
            var parts = buf.split('\n\n'); buf = parts.pop();
            parts.forEach(function (p) {
              p.split('\n').forEach(function (ln) { if (ln.indexOf('data:') === 0) { try { handle(JSON.parse(ln.slice(5))); } catch (e) {} } });
            });
            return pump();
          });
        }
        return pump().then(function () { typing.remove(); if (acc) { st.log.push({ r: 'a', x: acc }); } persist(); });
      })
      .catch(function () { fail('unavailable'); })
      .then(function () { busy = false; sendBtn.disabled = false; });
  }

  function open(question) {
    if (!el) build();
    el.classList.add('on'); d.documentElement.classList.add('chat-on');
    if (!opened) { opened = true; V.track('chat_open'); }
    V.config().then(function (c) {
      if (!c.chat) { if (!el.dataset.off) { el.dataset.off = '1'; $('.ch-f', el).hidden = true; off(); } return; }
      if (question) { if (st.consent) send(question); else { input.value = question; input.focus(); } } else input.focus();
    });
  }
  function close() { el.classList.remove('on'); d.documentElement.classList.remove('chat-on'); var b = $('.opbtn'); if (b) b.focus(); }
  V.openChat = open;
})();
