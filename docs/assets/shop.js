/* Valmonté: страница линии, корзина и предзаказ. Контакты покупателя уходят на сервер только при отправке заказа. */
(function () {
  'use strict';
  var d = document, V = window.V, VAL = window.VAL || {}, t = V.t, $ = V.$, $$ = V.$$;
  var KEY = 'val_cart';

  /* ---- корзина ---- */
  function valid(i) {
    var L = VAL.lines[i.line]; if (!L) return false;
    return L.colours.indexOf(i.colour) >= 0 && L.audiences.indexOf(i.audience) >= 0 && i.qty >= 1 && i.qty <= 20 &&
      (i.audience === 'kids' || (VAL.sizes[i.audience] || []).indexOf(i.size) >= 0);
  }
  function load() { try { return (JSON.parse(V.get(KEY, '[]')) || []).filter(valid); } catch (e) { return []; } }
  var cart = load();
  function save() { V.set(KEY, JSON.stringify(cart)); badge(); if (drawer && drawer.classList.contains('on') && view === 'cart') render(); }
  function same(a, b) { return a.line === b.line && a.colour === b.colour && a.audience === b.audience && (a.size || '') === (b.size || ''); }
  function count() { return cart.reduce(function (n, i) { return n + i.qty; }, 0); }
  function total() { return cart.reduce(function (n, i) { return n + (VAL.lines[i.line].price || 0) * i.qty; }, 0); }
  function unpriced() { return cart.some(function (i) { return !VAL.lines[i.line].price; }); }
  function badge() { var n = count(); $$('.cartn').forEach(function (b) { b.textContent = n; b.hidden = !n; }); }
  function label(i) {
    var parts = [V.cmap[i.colour].name];
    if (i.audience === 'men' || i.audience === 'women' || i.audience === 'kids') parts.push(VAL.aud[i.audience]);
    if (i.size) parts.push(i.size);
    return parts.join(' · ');
  }
  function add(item, quiet) {
    item = { line: item.line, colour: item.colour, audience: item.audience, size: item.size || '', qty: Math.max(1, Math.min(20, item.qty | 0 || 1)) };
    if (!valid(item)) return false;
    var ex = cart.filter(function (i) { return same(i, item); })[0];
    if (ex) ex.qty = Math.min(20, ex.qty + item.qty); else cart.push(item);
    save();
    V.track('add_to_cart', { line: item.line, colour: item.colour, audience: item.audience, size: item.size, qty: item.qty, value: (VAL.lines[item.line].price || 0) * item.qty, src: quiet ? 'chat' : 'page' });
    if (!quiet) V.toast(t.added + ': ' + VAL.lines[item.line].title, t.open_cart, open);
    return true;
  }
  function remove(item) {
    var n = cart.length; cart = cart.filter(function (i) { return !same(i, item); });
    if (cart.length !== n) { save(); V.track('remove_from_cart', { line: item.line, colour: item.colour, size: item.size || '' }); }
  }
  V.cartItems = function () { return cart.map(function (i) { return { line: i.line, colour: i.colour, audience: i.audience, size: i.size, qty: i.qty }; }); };
  V.cartAdd = add; V.cartRemove = remove; V.cartLabel = label;

  /* ---- отправка предзаказа ---- */
  function waText() {
    var lines = cart.map(function (i) { return '— ' + VAL.lines[i.line].title + ' · ' + label(i) + ' × ' + i.qty; });
    return t.wa_hello + '\n' + lines.join('\n') + (total() ? '\n' + t.subtotal + ': ' + V.money(total()) : '');
  }
  V.submitOrder = function (contact, source) {
    return fetch(V.API + '/api/order', { method: 'POST', headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ sid: V.sid, lang: VAL.lang, consent: true, source: source, items: V.cartItems(), contact: contact }) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { j.status = r.status; return j; }); })
      .then(function (j) {
        if (j.ok) {
          V.track('purchase', { value: j.total || 0, qty: count(), src: source }); V.flush();
          cart = []; save();
        }
        return j;
      });
  };
  function consentHTML(key) {
    var text = (t['consent_' + key] || '').replace('{privacy}', '<a href="' + VAL.privacy + '" target="_blank" rel="noopener">' + t.privacy_link + '</a>');
    return '<label class="ck"><input type="checkbox" name="consent" required><span>' + text + '</span></label>';
  }
  V.contactForm = function (opts) {     // общая форма контактов: корзина, чат, «перезвоните мне»
    var f = d.createElement('form'); f.className = 'form'; f.noValidate = true;
    var id = 'f' + Math.random().toString(36).slice(2, 7);
    function fld(n, lab, type, extra) { return '<div class="f"><label for="' + id + n + '">' + lab + '</label><' + (type === 'area' ? 'textarea' : 'input type="' + type + '"') + ' id="' + id + n + '" name="' + n + '" ' + (extra || '') + '>' + (type === 'area' ? '</textarea>' : '') + '</div>'; }
    f.innerHTML = fld('name', t.name, 'text', 'autocomplete="name" maxlength="80"' + (opts.nameOptional ? '' : ' required')) +
      fld('phone', t.phone, 'tel', 'autocomplete="tel" inputmode="tel" maxlength="20" placeholder="+7" required') +
      (opts.short ? '' : fld('city', t.city, 'text', 'autocomplete="address-level2" maxlength="60" required') + fld('comment', t.comment, 'area', 'maxlength="400" placeholder="' + t.comment_ph + '"')) +
      consentHTML(opts.consent) + '<p class="msg" role="alert" hidden></p><button class="btn" type="submit">' + opts.button + '</button>';
    var msg = $('.msg', f), btn = $('button[type=submit]', f);
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var v = {}; ['name', 'phone', 'city', 'comment'].forEach(function (n) { if (f.elements[n]) v[n] = f.elements[n].value.trim(); });
      var okPhone = /^[\d\s()+-]{7,20}$/.test(v.phone || '') && (v.phone.match(/\d/g) || []).length >= 7;
      if (!okPhone || (!opts.nameOptional && !v.name) || (!opts.short && !v.city)) { msg.textContent = t.need_fields; msg.hidden = false; return; }
      if (!f.elements.consent.checked) { msg.textContent = t.need_consent; msg.hidden = false; return; }
      msg.hidden = true; btn.disabled = true; var txt = btn.textContent; btn.textContent = t.sending;
      opts.submit(v).then(function (err) { btn.disabled = false; btn.textContent = txt; if (err) { msg.textContent = err; msg.hidden = false; } });
    });
    return f;
  };

  /* ---- окно корзины ---- */
  var drawer, scrim, body, foot, view = 'cart', lastFocus;
  function build() {
    scrim = d.createElement('div'); scrim.className = 'scrim'; scrim.addEventListener('click', close);
    drawer = d.createElement('aside'); drawer.className = 'drawer'; drawer.setAttribute('role', 'dialog'); drawer.setAttribute('aria-modal', 'true'); drawer.setAttribute('aria-label', t.cart);
    drawer.innerHTML = '<div class="dr-h"><h2>' + t.cart + '</h2><button class="x" type="button" aria-label="' + t.close + '"><svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div><div class="dr-b"></div><div class="dr-f"></div>';
    d.body.appendChild(scrim); d.body.appendChild(drawer);
    body = $('.dr-b', drawer); foot = $('.dr-f', drawer);
    $('.x', drawer).addEventListener('click', close);
    drawer.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
    body.addEventListener('click', function (e) {
      var b = e.target.closest('[data-i]'); if (!b) return;
      var i = cart[+b.dataset.i]; if (!i) return;
      if (b.dataset.act === 'rm') return remove(i);
      i.qty = Math.max(1, Math.min(20, i.qty + (+b.dataset.act))); save();
    });
  }
  function altButtons() {
    return '<div class="alt"><a class="btn" target="_blank" rel="noopener" href="https://wa.me/' + VAL.wa + '?text=' + encodeURIComponent(waText()) + '">' + t.whatsapp + '</a>' +
      '<a class="btn btn-o" href="tel:' + VAL.phone + '">' + t.call + ' ' + VAL.phone_display + '</a></div>';
  }
  function render() {
    if (view === 'cart') {
      if (!cart.length) {
        body.innerHTML = '<div class="empty"><p>' + t.cart_empty + '</p><a class="btn" href="' + VAL.prefix + '/collection/">' + t.cart_empty_cta + '</a></div>';
        foot.hidden = true; return;
      }
      body.innerHTML = cart.map(function (i, n) {
        var L = VAL.lines[i.line];
        return '<div class="ci-row"><a class="ci-th" href="' + L.url + '"><img src="' + V.pairSrc(i.line, i.colour) + '" alt=""></a>' +
          '<div class="ci-t"><b>' + L.title + '</b><span>' + label(i) + '</span>' +
          '<div class="ci-q"><button type="button" data-i="' + n + '" data-act="-1" aria-label="−">−</button><output>' + i.qty + '</output><button type="button" data-i="' + n + '" data-act="1" aria-label="+">+</button></div></div>' +
          '<div class="ci-r"><span>' + (L.price ? V.money(L.price * i.qty) : (L.range || t.price_later_short)) + '</span><button type="button" data-i="' + n + '" data-act="rm">' + t.remove + '</button></div></div>';
      }).join('');
      foot.hidden = false;
      foot.innerHTML = '<div class="sum"><span>' + t.subtotal + '</span><b>' + (total() ? V.money(total()) : '—') + '</b></div>' +
        (unpriced() ? '<p class="note">' + t.unpriced + '</p>' : '') + '<p class="note">' + t.preorder + '</p>' +
        '<button class="btn btn-l" type="button" data-checkout>' + t.checkout + '</button>';
      $('[data-checkout]', foot).addEventListener('click', function () { view = 'form'; V.track('begin_checkout', { value: total(), qty: count() }); render(); });
    } else if (view === 'form') {
      foot.hidden = true;
      body.innerHTML = '<button class="backl" type="button">← ' + t.back + '</button><div class="sum" style="margin:18px 0 4px"><span>' + t.subtotal + ' · ' + count() + '</span><b>' + (total() ? V.money(total()) : '—') + '</b></div>' +
        (unpriced() ? '<p class="note">' + t.unpriced + '</p>' : '') + '<div data-slot></div>';
      $('.backl', body).addEventListener('click', function () { view = 'cart'; render(); });
      var slot = $('[data-slot]', body);
      V.config().then(function (c) {
        if (view !== 'form') return;
        if (!c.orders) { slot.innerHTML = '<p style="margin:18px 0">' + t.order_off + '</p>' + altButtons(); return; }
        slot.appendChild(V.contactForm({ consent: 'order', button: t.submit, submit: function (v) {
          return V.submitOrder(v, 'cart').then(function (j) {
            if (j.ok) { view = 'done'; render(j); return null; }
            if (j.status === 503) { slot.innerHTML = '<p style="margin:18px 0">' + t.order_off + '</p>' + altButtons(); return null; }
            return t.order_err;
          }, function () { return t.order_err; });
        } }));
        slot.insertAdjacentHTML('beforeend', '<p class="note" style="margin-top:14px">' + t.returns + '</p>');
      });
    } else {
      var j = arguments[0] || {}; foot.hidden = true;
      body.innerHTML = '<div class="done"><h3>' + t.order_ok.replace('{no}', j.order_no || '') + '</h3><p>' + t.order_ok_p + '</p><a class="btn" href="' + VAL.prefix + '/collection/">' + t.cart_empty_cta + '</a></div>';
    }
  }
  function open() {
    if (!drawer) build();
    lastFocus = d.activeElement; view = view === 'done' ? 'cart' : view; if (!cart.length) view = 'cart';
    render(); scrim.classList.add('on'); drawer.classList.add('on'); d.body.style.overflow = 'hidden';
    setTimeout(function () { $('.x', drawer).focus(); }, 60);
    V.track('view_cart', { qty: count(), value: total() });
  }
  function close() {
    scrim.classList.remove('on'); drawer.classList.remove('on'); d.body.style.overflow = '';
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  V.openCart = open;
  badge();
  addEventListener('storage', function (e) { if (e.key === KEY) { cart = load(); badge(); } });

  /* ---- страница линии ---- */
  var box = $('[data-buy]');
  if (box) {
    var line = box.dataset.buy, L = VAL.lines[line];
    var st = { aud: L.audiences[0], size: '', qty: 1 };
    var szs = $('.szs', box), sizeOpt = $('[data-sizes]', box), err = $('.opt-err', box), addBtn = $('.add', box), out = $('.qty output', box);
    function sizes() {
      if (!szs) return;
      szs.innerHTML = (VAL.sizes[st.aud] || []).map(function (s) { return '<button type="button" role="radio" aria-checked="' + (s === st.size) + '" data-size="' + s + '">' + s + '</button>'; }).join('');
    }
    box.addEventListener('click', function (e) {
      var b = e.target.closest('[data-aud],[data-size],[data-q]'); if (!b) return;
      if (b.dataset.aud) { st.aud = b.dataset.aud; st.size = ''; $$('[data-aud]', box).forEach(function (x) { x.setAttribute('aria-checked', String(x === b)); }); sizes(); }
      else if (b.dataset.size) { st.size = b.dataset.size; sizes(); if (err) err.hidden = true; V.track('select_size', { line: line, size: st.size, audience: st.aud }); }
      else { st.qty = Math.max(1, Math.min(20, st.qty + (+b.dataset.q))); out.textContent = st.qty; }
    });
    function submit() {
      if (szs && !st.size) {
        err.hidden = false; sizeOpt.classList.remove('shake'); void sizeOpt.offsetWidth; sizeOpt.classList.add('shake');
        sizeOpt.scrollIntoView({ block: 'center', behavior: V.reduce ? 'auto' : 'smooth' }); return;
      }
      if (add({ line: line, colour: V.lineColour(line, V.colour()), audience: st.aud, size: st.size, qty: st.qty })) {
        var txt = addBtn.textContent; addBtn.classList.add('ok'); addBtn.textContent = t.added + ' ✓';
        setTimeout(function () { addBtn.classList.remove('ok'); addBtn.textContent = txt; }, 1600);
      }
    }
    box.addEventListener('submit', function (e) { e.preventDefault(); submit(); });
    sizes();
    var c = V.lineColour(line, V.colour()); if (c !== V.colour()) V.applyColour(c, false, true);   // цвета нет у этой линии: показываем ближайший, выбор не меняем
    V.track('view_item', { line: line, colour: c });
    var sticky = $('.stickybuy');
    if (sticky && 'IntersectionObserver' in window) {
      sticky.hidden = false;
      new IntersectionObserver(function (es) { sticky.classList.toggle('on', !es[0].isIntersecting && es[0].boundingClientRect.top < 0 || !es[0].isIntersecting && scrollY < 40); }, { threshold: 0 }).observe(addBtn);
      $('[data-sticky-add]', sticky).addEventListener('click', submit);
    }
  }
})();
