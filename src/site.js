/* Valmonté: общее для всех страниц — цвет пряжи, нить, меню, статистика. Магазин — shop.js, оператор — chat.js. */
(function () {
  'use strict';
  var d = document, root = d.documentElement, VAL = window.VAL || {}, t = VAL.t || {};
  function get(k, def) { try { var v = localStorage.getItem(k); return v == null ? def : v; } catch (e) { return def; } }
  function set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function $(s, el) { return (el || d).querySelector(s); }
  function $$(s, el) { return Array.prototype.slice.call((el || d).querySelectorAll(s)); }
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var local = /^(localhost|127\.0\.0\.1)$/.test(location.hostname);
  var API = local ? get('val_api', 'http://localhost:8787') : (VAL.api || '');

  var sid = get('val_sid', '');
  if (!sid) {
    sid = (window.crypto && crypto.randomUUID ? crypto.randomUUID() : String(Math.random()).slice(2) + Date.now()).replace(/-/g, '').slice(0, 24);
    set('val_sid', sid);
  }

  /* ---- статистика: события копятся и уходят пачкой; контактов и текста сообщений здесь нет ---- */
  var queue = [], timer;
  function flush() {
    if (!queue.length || !API) return;
    var body = JSON.stringify({ sid: sid, lang: VAL.lang, events: queue.splice(0, 20) });
    try {
      if (!(navigator.sendBeacon && navigator.sendBeacon(API + '/api/event', body))) {
        fetch(API + '/api/event', { method: 'POST', body: body, keepalive: true, headers: { 'content-type': 'text/plain' } }).catch(function () {});
      }
    } catch (e) {}
  }
  function track(e, p) {
    if (!API) return;
    var o = { e: e, t: Date.now(), page: location.pathname };
    for (var k in (p || {})) o[k] = p[k];
    queue.push(o);
    clearTimeout(timer);
    if (queue.length >= 10) flush(); else timer = setTimeout(flush, 2500);
  }
  addEventListener('pagehide', flush);
  d.addEventListener('visibilitychange', function () { if (d.visibilityState === 'hidden') flush(); });

  /* ---- цвет пряжи: один на весь сайт ---- */
  var cmap = {}; (VAL.colours || []).forEach(function (c) { cmap[c.key] = c; });
  function lineColour(line, c) { var L = VAL.lines && VAL.lines[line]; return L && L.colours.indexOf(c) < 0 ? L.colours[0] : c; }
  function pairSrc(line, c) { return '/assets/img/pairs/' + line + '-' + lineColour(line, c) + '.webp'; }
  function applyColour(c, byUser, keep) {
    if (!cmap[c]) c = VAL.def_colour;
    root.dataset.colour = c;
    if (!keep) set('val_colour', c);
    $$('[data-colour-name]').forEach(function (el) { el.textContent = cmap[c].name; });
    $$('.sw-b').forEach(function (b) { b.setAttribute('aria-checked', String(b.dataset.colour === c)); });
    $$('img[data-pair]').forEach(function (img) {
      var src = pairSrc(img.dataset.pair, c);
      if (img.getAttribute('src') === src) return;
      var n = new Image(); n.onload = function () { img.src = src; }; n.src = src;
    });
    d.dispatchEvent(new CustomEvent('val:colour', { detail: c }));
    if (byUser) track('select_colour', { colour: c });
  }
  function colour() { return root.dataset.colour || VAL.def_colour; }

  function money(v) { return String(v).replace(/\B(?=(\d{3})+(?!\d))/g, ' ') + ' ₸'; }

  var toastEl, toastT;
  function toast(text, label, fn) {
    if (!toastEl) { toastEl = d.createElement('div'); toastEl.className = 'toast'; toastEl.setAttribute('role', 'status'); d.body.appendChild(toastEl); }
    toastEl.textContent = text;
    if (label) { var b = d.createElement('button'); b.type = 'button'; b.textContent = label; b.onclick = function () { toastEl.classList.remove('on'); fn(); }; toastEl.appendChild(b); }
    toastEl.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(function () { toastEl.classList.remove('on'); }, 4200);
  }

  var V = window.V = { API: API, sid: sid, track: track, flush: flush, applyColour: applyColour, colour: colour, lineColour: lineColour, pairSrc: pairSrc,
    cmap: cmap, money: money, toast: toast, t: t, $: $, $$: $$, get: get, set: set, reduce: reduce };

  /* ---- доступность серверной части: чат и приём заказов ---- */
  var cfgP;
  V.config = function () {
    if (cfgP) return cfgP;
    if (!API) return (cfgP = Promise.resolve({ chat: false, orders: false, handoff: false }));
    cfgP = fetch(API + '/api/config').then(function (r) { return r.ok ? r.json() : Promise.reject(); })
      .catch(function () { cfgP = null; return { chat: false, orders: false, handoff: false }; });
    return cfgP;
  };

  /* ---- клики ---- */
  d.addEventListener('click', function (e) {
    var el = e.target.closest('.sw-b,[data-open-chat],[data-ask],[data-open-cart],[data-select],[data-lang],.chip,.burger');
    if (!el) return;
    if (el.classList.contains('sw-b')) { applyColour(el.dataset.colour, true); return; }
    if (el.hasAttribute('data-ask')) { e.preventDefault(); if (V.openChat) V.openChat(el.getAttribute('data-ask')); return; }
    if (el.hasAttribute('data-open-chat')) { e.preventDefault(); if (V.openChat) V.openChat(); return; }
    if (el.hasAttribute('data-open-cart')) { e.preventDefault(); if (V.openCart) V.openCart(); return; }
    if (el.hasAttribute('data-lang')) { track('lang_switch', { src: el.getAttribute('data-lang') }); flush(); return; }
    if (el.hasAttribute('data-select')) { track('select_item', { line: el.getAttribute('data-select'), colour: colour() }); return; }
    if (el.classList.contains('chip')) {
      var f = el.getAttribute('data-filter');
      $$('.chip').forEach(function (x) { x.setAttribute('aria-pressed', String(x === el)); });
      $$('#pgrid .pcard').forEach(function (k) { k.hidden = !(f === 'all' || k.getAttribute('data-group') === f); });
      return;
    }
    if (el.classList.contains('burger')) {
      var m = d.getElementById('menu'), open = el.getAttribute('aria-expanded') === 'true';
      el.setAttribute('aria-expanded', String(!open)); m.hidden = open; $('.top').classList.toggle('is-open', !open);
    }
  });

  var top = $('.top');
  function onScroll() { if (top) top.classList.toggle('is-scrolled', scrollY > 24); }
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* ---- блеск полотна следует за курсором ---- */
  $$('[data-sheen]').forEach(function (el) {
    el.addEventListener('pointermove', function (e) {
      var r = el.getBoundingClientRect();
      el.style.setProperty('--mx', ((e.clientX - r.left) / r.width * 100).toFixed(1) + '%');
      el.style.setProperty('--my', ((e.clientY - r.top) / r.height * 100).toFixed(1) + '%');
    });
  });

  /* ---- превью пары в списке линий ---- */
  var peek = $('.peek');
  if (peek && matchMedia('(hover:hover)').matches) {
    $$('.row[data-peek]').forEach(function (row) {
      function place(e) { peek.style.left = Math.min(e.clientX + 130, innerWidth - 100) + 'px'; peek.style.top = e.clientY + 'px'; }
      row.addEventListener('pointerenter', function (e) { place(e); peek.src = pairSrc(row.dataset.peek, colour()); peek.classList.add('on'); });
      row.addEventListener('pointerleave', function () { peek.classList.remove('on'); });
      row.addEventListener('pointermove', place);
    });
    addEventListener('scroll', function () { peek.classList.remove('on'); }, { passive: true });
    $$('.row[data-peek]').forEach(function () {
    });
  }

  /* ---- нить: одна линия через всю главную, рисуется по мере прокрутки; на ней же висят пары ---- */
  var thread, tpath, tlen = 0, tsamples = [], tcur = 0, ttarget = 0, traf = 0;
  function cr(pts) {              // сглаженная кривая через точки (Catmull-Rom -> Безье)
    var s = '';
    for (var i = 0; i < pts.length - 1; i++) {
      var p0 = pts[i - 1] || pts[i], p1 = pts[i], p2 = pts[i + 1], p3 = pts[i + 2] || p2;
      s += ' C' + (p1[0] + (p2[0] - p0[0]) / 6).toFixed(1) + ' ' + (p1[1] + (p2[1] - p0[1]) / 6).toFixed(1) + ' ' +
        (p2[0] - (p3[0] - p1[0]) / 6).toFixed(1) + ' ' + (p2[1] - (p3[1] - p1[1]) / 6).toFixed(1) + ' ' + p2[0].toFixed(1) + ' ' + p2[1].toFixed(1);
    }
    return s;
  }
  function buildThread() {
    var main = $('main'); if (!main || !d.body.classList.contains('home')) return;
    var W = main.clientWidth, H = main.scrollHeight, mt = main.getBoundingClientRect().top + scrollY;
    function r(sel) { var el = $(sel); if (!el) return null; var b = el.getBoundingClientRect(); return { x: b.left, y: b.top + scrollY - mt, w: b.width, h: b.height }; }
    var st = r('.hero-stage'), band = r('.band'), rail = r('.rail'), hang = r('.hang'), knit = r('.story-knit'), idx = r('.index'), op = r('.op'), buy = r('.buy');
    if (!st || !rail || !hang || !knit || !idx || !op || !buy) return;
    var yr = rail.y + hang.w * 0.118, wide = W > 900;
    var a = [wide ? [st.x + st.w * 0.8, -30] : [W - 6, -30], wide ? [st.x + st.w * 1.02 + 30, st.y + st.h * 0.2] : [W - 4, st.y + st.h * 0.2], [st.x + st.w * 0.5, st.y + st.h * 0.62],
      [wide ? st.x - 70 : W * 0.12, st.y + st.h * (wide ? 0.97 : 1.04)], [W * 0.3, band.y + band.h + 46], [W * 0.1, yr - 70], [-40, yr]];
    var b = [[W + 40, yr], [W - 26, yr + 150], [W * 0.86, knit.y - 50], [knit.x + knit.w * 0.5, knit.y + knit.h * 0.5], [knit.x + knit.w * 0.3, knit.y + knit.h + 60],
      [W * 0.72, idx.y + 70], [W - 30, idx.y + idx.h * 0.55], [W * 0.62, idx.y + idx.h + 60], [op.x + op.w * 0.42, op.y + op.h * 0.5], [W * 0.2, op.y + op.h + 50],
      [buy.x + buy.w * 0.28, buy.y + buy.h * 0.45], [buy.x + buy.w * 0.5, buy.y + buy.h + 40]];
    if (!thread) {
      thread = d.createElementNS('http://www.w3.org/2000/svg', 'svg'); thread.setAttribute('class', 'thread'); thread.setAttribute('aria-hidden', 'true');
      tpath = d.createElementNS('http://www.w3.org/2000/svg', 'path'); thread.appendChild(tpath); main.insertBefore(thread, main.firstChild);
    }
    thread.setAttribute('height', H); thread.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
    tpath.setAttribute('d', 'M' + a[0][0].toFixed(1) + ' ' + a[0][1] + cr(a) + ' L' + b[0][0] + ' ' + b[0][1].toFixed(1) + cr(b));
    tlen = tpath.getTotalLength(); tpath.style.strokeDasharray = tlen;
    tsamples = []; var ymax = -1e9;
    for (var i = 0; i <= 240; i++) { var l = tlen * i / 240, y = tpath.getPointAtLength(l).y; if (y > ymax) ymax = y; tsamples.push([l, ymax]); }
    V.threadTop = mt; aim(true);
  }
  function aim(now) {
    if (!tpath) return;
    var y = scrollY - (V.threadTop || 0) + innerHeight * 0.74, l = 0;
    for (var i = 0; i < tsamples.length; i++) { if (tsamples[i][1] <= y) l = tsamples[i][0]; else break; }
    ttarget = reduce ? tlen : l;
    if (reduce || now === 'jump') { tcur = ttarget; tpath.style.strokeDashoffset = tlen - tcur; return; }
    if (!traf) traf = requestAnimationFrame(step);
  }
  function step() {
    traf = 0; tcur += (ttarget - tcur) * 0.085;
    if (Math.abs(ttarget - tcur) < 0.6) tcur = ttarget; else traf = requestAnimationFrame(step);
    tpath.style.strokeDashoffset = tlen - tcur;
  }
  if (d.body.classList.contains('home')) {
    var rz; addEventListener('resize', function () { clearTimeout(rz); rz = setTimeout(buildThread, 180); });
    addEventListener('scroll', function () { aim(); }, { passive: true });
    addEventListener('load', buildThread);
    if (d.fonts && d.fonts.ready) d.fonts.ready.then(buildThread);
    buildThread();
  }

  /* ---- появление блоков ---- */
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -7% 0px' });
    $$('.sec-head,.rail,.story-knit,.story-txt,.index-head,.row,.op>*,.buy>*,.pcard,.phead>*,.mat,.lg,.facts li,.two>*,.steps li').forEach(function (el) {
      var sibs = el.parentNode.children, i = Array.prototype.indexOf.call(sibs, el);
      el.style.transitionDelay = Math.min(i, 7) * 55 + 'ms';
      el.classList.add('rv'); io.observe(el);
    });
  }

  applyColour(get('val_colour', VAL.def_colour));
  var ref = ''; try { ref = d.referrer && new URL(d.referrer).hostname !== location.hostname ? d.referrer : ''; } catch (e) {}
  track('page_view', { ref: ref });
  if ($('#pgrid') || $('.rail')) track('view_item_list', { colour: colour() });
})();
