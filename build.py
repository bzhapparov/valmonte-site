#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сборка сайта valmonte.kz: python3 build.py  ->  docs/ (его публикует GitHub Pages).
content.py - тексты о линиях и материалах, shop.py - тексты магазина и чата, legal.py - политика и условия,
catalog.json - общий с серверной частью каталог (линии, цвета, размеры, цены), art.py - рисунки, src/ - стили и скрипты."""
import os, re, shutil, html, json
import content as C
import shop as S
import art as A
try:
    import legal as LG
except Exception:          # юридические тексты подключаются, когда готовы
    LG = None

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'docs'); SRC = os.path.join(HERE, 'src')
SITE = 'https://valmonte.kz'
LANGS = ('ru', 'kk'); PREFIX = {'ru': '', 'kk': '/kz'}
VER = '23'
CAT = json.load(open(os.path.join(HERE, 'catalog.json'), encoding='utf-8'))
LINE = {l['key']: l for l in CAT['lines']}
DEF = 'abisso'
# цвет нити и акцентов для каждого цвета пряжи: должен читаться и на зелёном, и на кремовом
ACCENT = dict(abisso='#7C9AD6', nero='#C19A5B', lavagna='#93A4B8', vinaccia='#C9485C', muschio='#8DB06E', mukufa='#AEB2B8')


def T(v, lang): return v[lang] if isinstance(v, dict) else v
def url(lang, path): return PREFIX[lang] + path
def esc(s): return html.escape(s, quote=True)
def money(v): return '{:,}'.format(v).replace(',', '&nbsp;') + '&nbsp;₸'
def line_colour(key, colour=DEF): return colour if colour in LINE[key]['colours'] else LINE[key]['colours'][0]


def pair(key, lang, eager=False, cls='pair-img'):
    return '<img class="%s" data-pair="%s" src="/assets/img/pairs/%s-%s.webp" width="580" height="1130" alt="Valmonté %s"%s>' % (
        cls, key, key, line_colour(key), LINE[key]['title'], '' if eager else ' loading="lazy"')


def range_text(key):
    r = LINE[key].get('price_range')
    return ('{:,}'.format(r[0]).replace(',', '&nbsp;') + '–' + money(r[1])) if r else ''


def price_html(key, lang, small=True):
    p = LINE[key]['price']
    if p: return '<span class="price">%s</span>%s' % (money(p), (' <small>%s</small>' % T(S.UI['per_pair'], lang)) if small else '')
    if LINE[key].get('price_range'):
        return '<span class="price">%s</span>%s' % (range_text(key), (' <small>%s</small>' % T(S.UI['per_pair'], lang)) if small else '')
    return '<span class="price later">%s</span>' % T(S.UI['price_later_short'], lang)


def swatches(lang, cls='sw', keys=None):
    return '<div class="%s" role="radiogroup" aria-label="%s">%s</div>' % (cls, T(S.UI['colour'], lang), ''.join(
        '<button type="button" role="radio" aria-checked="false" class="sw-b" data-colour="%s" style="--c:%s" title="%s"><span class="vh">%s</span></button>' % (
            c['key'], c['hex'], T(c, lang), T(c, lang)) for c in CAT['colours'] if not keys or c['key'] in keys))


# ---------- общие части ----------
def head(lang, path, title, desc, body_cls=''):
    alts = ''.join('<link rel="alternate" hreflang="%s" href="%s%s">' % (l, SITE, url(l, path)) for l in LANGS)
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'Organization', 'name': 'Valmonté', 'url': SITE + '/',
                     'logo': SITE + '/assets/img/logo.svg', 'telephone': C.TEL_RAW,
                     'address': {'@type': 'PostalAddress', 'addressLocality': 'Алматы', 'addressCountry': 'KZ'}}, ensure_ascii=False)
    return ('<!doctype html><html lang="%s" data-colour="%s"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            '<title>%s</title><meta name="description" content="%s">'
            '<link rel="canonical" href="%s%s">%s<link rel="alternate" hreflang="x-default" href="%s%s">'
            '<meta property="og:type" content="website"><meta property="og:site_name" content="Valmonté">'
            '<meta property="og:title" content="%s"><meta property="og:description" content="%s">'
            '<meta property="og:url" content="%s%s"><meta property="og:image" content="%s/assets/img/og.jpg">'
            '<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#1F3A2E">'
            '<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/assets/img/touch.png">'
            '<link rel="preload" href="/assets/fonts/Forum.woff2" as="font" type="font/woff2" crossorigin>'
            '<link rel="preload" href="/assets/fonts/Golos400.woff2" as="font" type="font/woff2" crossorigin>'
            '<script>try{var c=localStorage.getItem("val_colour");if(c)document.documentElement.dataset.colour=c}catch(e){}document.documentElement.classList.add("js")</script>'
            '<link rel="stylesheet" href="/assets/site.css?v=%s">'
            '<script type="application/ld+json">%s</script></head><body class="%s">') % (
        lang, DEF, esc(title), esc(desc), SITE, url(lang, path), alts, SITE, url('ru', path),
        esc(title), esc(desc), SITE, url(lang, path), SITE, VER, ld, body_cls)


def header(lang, path, cur):
    n = C.NAV
    def a(key):
        return '<a href="%s"%s>%s</a>' % (url(lang, C.PATHS[key]), ' aria-current="page"' if cur == key else '', T(n[key], lang))
    langsw = ('<span class="lang"><a href="%s" lang="ru" data-lang="ru"%s>RU</a><a href="%s" lang="kk" data-lang="kk"%s>ҚАЗ</a></span>' % (
        url('ru', path), ' aria-current="true"' if lang == 'ru' else '', url('kk', path), ' aria-current="true"' if lang == 'kk' else ''))
    cart = '<button class="cartbtn" type="button" data-open-cart aria-label="%s">%s<span class="cartn" hidden>0</span></button>' % (T(S.UI['cart'], lang), A.icon('bag'))
    return (A.symbols() + '<a class="skip" href="#main">%s</a>'
            '<header class="top"><div class="top-in">'
            '<nav class="nav nav-l" aria-label="%s">%s%s</nav>'
            '<a class="brand" href="%s" aria-label="Valmonté — %s">%s</a>'
            '<div class="nav nav-r">%s%s%s%s</div>'
            '<div class="top-m">%s<button class="burger" type="button" aria-expanded="false" aria-controls="menu" aria-label="%s"><i></i><i></i></button></div>'
            '</div>'
            '<div class="menu" id="menu" hidden>%s%s%s%s%s</div>'
            '</header><main id="main">') % (
        T(C.UI['skip'], lang), T(C.UI['menu'], lang), a('collection'), a('materials'),
        url(lang, '/'), T(C.UI['home'], lang), A.logo('logo-h'),
        a('care'), a('buy'), langsw, cart, cart, T(C.UI['menu'], lang),
        a('collection'), a('materials'), a('care'), a('buy'), langsw)


def footer(lang):
    n = C.NAV
    links = ''.join('<a href="%s">%s</a>' % (url(lang, C.PATHS[k]), T(n[k], lang)) for k in ('collection', 'materials', 'care', 'buy'))
    legal = ''
    if LG:
        legal = ''.join('<a href="%s">%s</a>' % (url(lang, '/%s/' % k), T(S.LEGAL_LINKS[k], lang)) for k in ('privacy', 'terms'))
    return ('</main><footer class="foot"><div class="wrap foot-in">'
            '<div class="foot-brand">%s<p>%s</p></div>'
            '<nav class="foot-nav" aria-label="%s">%s</nav>'
            '<div class="foot-contact"><a class="tel" href="tel:%s">%s</a><p>%s<br>%s</p></div>'
            '</div><div class="wrap foot-legal"><span>© 2026 Valmonté · %s</span><span class="foot-ll">%s</span></div></footer>'
            '<button class="opbtn" type="button" data-open-chat>%s<span>%s</span></button>'
            '<script src="/assets/data.%s.js?v=%s"></script><script src="/assets/site.js?v=%s" defer></script>'
            '<script src="/assets/shop.js?v=%s" defer></script><script src="/assets/chat.js?v=%s" defer></script></body></html>') % (
        A.logo('logo-f', accent='var(--camel)'), T(C.UI['made'], lang), T(C.UI['menu'], lang), links,
        C.TEL_RAW, C.TEL, T(C.UI['hours'], lang), T(C.UI['importer'], lang), T(C.UI['city'], lang), legal,
        A.icon('chat'), T(S.UI['op'], lang), lang, VER, VER, VER, VER)


def page(lang, path, cur, title, desc, body, nav_path=None, body_cls=''):
    return head(lang, path, title, desc, body_cls) + header(lang, nav_path or path, cur) + body + footer(lang)


def size_table(lang, only=None):
    rows = ''
    for k, lab, vals in C.SIZES:
        if only and k not in only: continue
        rows += '<tr><th scope="row">%s</th><td>%s</td></tr>' % (T(lab, lang), ' · '.join(T(v, lang) for v in vals))
    return '<table class="sizes"><tbody>%s</tbody></table>' % rows


def care_list(kind, lang):
    return '<ul class="care">%s</ul>' % ''.join('<li>%s<span>%s</span></li>' % (A.care_icon(i, kind), T(t, lang)) for i, t in C.CARE[kind])


def card(key, lang, h='h3'):
    L = C.LINES[key]
    return ('<a class="pcard" href="%s" data-select="%s" data-group="%s"><span class="pcard-art">%s</span>'
            '<span class="pcard-txt"><span class="eyebrow">%s</span><%s class="lname">%s</%s>'
            '<span class="lcomp">%s</span><span class="lprice">%s</span></span></a>') % (
        url(lang, '/collection/%s/' % key), key, L['group'], pair(key, lang), T(L['material'], lang).split(' · ')[0], h, L['title'], h,
        T(L['comp_short'], lang), price_html(key, lang))


def buy_block(lang, h, intro=True):
    B = C.BUY
    return ('<section class="wrap sec buy"><figure><img src="/assets/img/island.jpg" width="1280" height="853" loading="lazy" alt="%s">'
            '<figcaption>%s</figcaption></figure>'
            '<div><%s>%s</%s>%s<p>%s</p><p><a class="tel big" href="tel:%s">%s</a></p><p class="note">%s</p></div></section>') % (
        esc(T(B['alt'], lang)), T(B['cap'], lang), h, T(B['h'], lang), h, ('<p>%s</p>' % T(B['p'], lang)) if intro else '', T(B['p2'], lang), C.TEL_RAW, C.TEL,
        T(C.UI['importer'], lang))


# ---------- страницы ----------
def home(lang):
    H = S.HOME
    hero = ('<section class="hero"><div class="wrap hero-in">'
            '<div class="hero-txt"><p class="eyebrow">%s</p><h1>%s</h1><p class="lead">%s</p>'
            '<div class="pick"><p class="pick-l">%s: <b data-colour-name></b></p>%s</div>'
            '<p class="cta"><a class="btn btn-l" href="%s">%s</a><button class="link" type="button" data-open-chat>%s</button></p></div>'
            '<a class="hero-stage knit knit-macro" href="%s" data-sheen data-select="signature">%s'
            '<span class="hero-tag"><b>Signature</b> %s</span></a>'
            '</div></section>') % (
        T(C.UI['origin_full'], lang), T(H['h1'], lang), T(H['lead'], lang), T(H['colour'], lang), swatches(lang, 'sw sw-xl'),
        url(lang, '/collection/'), T(H['cta'], lang), T(H['ask'], lang),
        url(lang, '/collection/signature/'), pair('signature', lang, eager=True), price_html('signature', lang, small=False))
    band = '<div class="band"><ul class="wrap band-in">%s</ul></div>' % ''.join('<li>%s<span>%s</span></li>' % (A.stitch_one('var(--yarn-accent)'), T(b, lang)) for b in H['band'])
    rail = ('<section class="sec rail-sec"><div class="wrap sec-head"><h2>%s</h2><div class="sec-side"><p>%s</p>%s</div></div>'
            '<div class="rail"><div class="rail-in">%s</div></div></section>') % (
        T(H['rail_h'], lang), T(H['rail_p'], lang), swatches(lang),
        ''.join('<a class="hang" href="%s" data-select="%s">%s<span class="hang-cap"><b>%s</b><span>%s</span></span></a>' % (
            url(lang, '/collection/%s/' % k), k, pair(k, lang), LINE[k]['title'], price_html(k, lang, small=False)) for k in C.ORDER))
    steps = ''.join('<li><span class="num">%02d</span><h3>%s</h3><p>%s</p></li>' % (i + 1, T(h, lang), T(p, lang)) for i, (h, p) in enumerate(H['story']))
    story = ('<section class="sec story"><div class="wrap story-in"><div class="story-knit knit knit-macro" data-sheen><p>%s</p></div>'
             '<div class="story-txt"><h2>%s</h2><ol class="steps">%s</ol><div class="labels" aria-hidden="true">%s</div></div></div></section>') % (
        T(H['sheen'], lang), T(H['story_h'], lang), steps, ''.join(A.label_svg(k) for k in C.ORDER))
    rows = ''.join('<a class="row" href="%s" data-select="%s" data-peek="%s"><span class="row-n">%s</span><span class="row-m">%s</span><span class="row-p">%s</span>%s</a>' % (
        url(lang, '/collection/%s/' % k), k, k, LINE[k]['title'], T(C.LINES[k]['comp_short'], lang), price_html(k, lang, small=False), A.icon('arrow')) for k in C.ORDER)
    index = ('<section class="index"><div class="wrap sec"><div class="index-head"><h2>%s</h2><p><span>%s</span><span>%s</span><span>%s</span></p></div>'
             '<div class="rows">%s</div></div></section>') % (T(H['index_h'], lang), T(H['index_cols'][0], lang), T(H['index_cols'][1], lang), T(H['index_cols'][2], lang), rows)
    op = ('<section class="wrap sec op"><div><h2>%s</h2><p class="lead">%s</p></div><div class="op-q">%s</div></section>') % (
        T(H['op_h'], lang), T(H['op_p'], lang), ''.join('<button type="button" class="q" data-ask="%s"><span>%s</span>%s</button>' % (esc(T(q, lang)), T(q, lang), A.icon('arrow')) for q in H['op_q']))
    body = hero + band + rail + story + index + op + buy_block(lang, 'h2') + '<img class="peek" alt="" aria-hidden="true">'
    return page(lang, '/', None, T(C.HOME['title'], lang), T(C.HOME['desc'], lang), body, body_cls='home')


def collection(lang):
    P = C.COLL
    chips = ''.join('<button type="button" class="chip" data-filter="%s" aria-pressed="%s">%s</button>' % (k, 'true' if k == 'all' else 'false', T(v, lang)) for k, v in C.GROUPS)
    body = ('<section class="wrap phead"><p class="eyebrow">Valmonté</p><h1>%s</h1><p class="lead">%s</p></section>'
            '<section class="wrap sec tight"><div class="filters"><div class="chips" role="group" aria-label="%s">%s</div>'
            '<div class="pick pick-row"><p class="pick-l">%s: <b data-colour-name></b></p>%s</div></div>'
            '<div class="pgrid" id="pgrid">%s</div><p class="note">%s</p></section>') % (
        T(P['h1'], lang), T(S.COLL['lead'], lang), T(P['filter'], lang), chips, T(S.UI['colour'], lang), swatches(lang),
        ''.join(card(k, lang, 'h2') for k in C.ORDER), T(S.UI['mock'], lang))
    return page(lang, '/collection/', 'collection', T(P['title'], lang), T(P['desc'], lang), body)


def line_page(key, lang):
    L = C.LINES[key]; U = C.UI; X = S.UI; K = LINE[key]
    feats = ''.join('<li>%s</li>' % T(f, lang) for f in L['feats'])
    comp = ''.join('<li><b>%s</b><span>%s</span></li>' % (p, T(n, lang)) for p, n in L['comp'])
    auds = [a for a in K['audiences'] if a in ('men', 'women')]
    aud_html = ''
    if len(auds) > 1:
        aud_html = '<div class="opt"><p class="opt-l">%s</p><div class="seg" role="radiogroup" aria-label="%s">%s</div></div>' % (
            T(X['audience'], lang), T(X['audience'], lang),
            ''.join('<button type="button" role="radio" aria-checked="%s" data-aud="%s">%s</button>' % ('true' if i == 0 else 'false', a, T(CAT['audiences'][a], lang)) for i, a in enumerate(auds)))
    if key == 'kids':
        size_html = '<p class="note kids-note">%s</p>' % T(X['kids_size'], lang)
    else:
        size_html = ('<div class="opt" data-sizes><p class="opt-l">%s <button class="mini" type="button" data-ask="%s">%s</button></p>'
                     '<div class="szs" role="radiogroup" aria-label="%s"></div><p class="opt-err" hidden>%s</p></div>') % (
            T(X['size'], lang), esc(T(X['ask_size'], lang) + ': ' + K['title']), T(X['ask_size'], lang), T(X['size'], lang), T(X['choose_size'], lang))
    pr = K['price']
    if pr:
        price = '<p class="pline">%s <small>%s</small></p>' % (money(pr), T(X['per_pair'], lang))
    elif K.get('price_range'):
        price = '<p class="pline">%s <small>%s</small></p><p class="note">%s</p>' % (range_text(key), T(X['per_pair'], lang), T(X['range_note'], lang))
    else:
        price = '<p class="pline later">%s</p>' % T(X['price_later'], lang)
    buy = ('<form class="buybox" data-buy="%s" novalidate>'
           '<div class="opt"><p class="opt-l">%s: <b data-colour-name></b></p>%s</div>%s%s'
           '<div class="buyrow"><div class="qty" role="group" aria-label="%s"><button type="button" data-q="-1" aria-label="−">−</button><output>1</output><button type="button" data-q="1" aria-label="+">+</button></div>'
           '<button class="btn btn-l add" type="submit">%s</button></div>'
           '<ul class="assure"><li>%s</li><li>%s</li></ul></form>') % (
        key, T(X['colour'], lang), swatches(lang, 'sw sw-l', K['colours']), aud_html, size_html, T(X['qty'], lang), T(X['add'], lang),
        T(X['preorder'], lang), T(X['returns'], lang))
    body = ('<section class="pdp"><div class="stage knit knit-macro" data-sheen>%s<p class="stage-cap">%s</p></div>'
            '<div class="pdp-txt"><p class="crumbs"><a href="%s">%s</a> / %s</p>'
            '<p class="eyebrow">%s</p><h1 class="ltitle">%s</h1><p class="lead">%s</p>%s%s'
            '<ul class="feats">%s</ul>'
            '<details><summary>%s</summary><ul class="comp">%s</ul><p class="note">%s</p></details>'
            '<details><summary>%s</summary>%s<p class="note">%s</p></details>'
            '<details><summary>%s</summary>%s<p class="note">%s</p></details>'
            '</div></section>'
            '<div class="stickybuy" hidden><span>%s</span><button class="btn" type="button" data-sticky-add>%s</button></div>'
            '<section class="wrap sec"><h2>%s</h2><div class="pgrid three">%s</div></section>') % (
        pair(key, lang, eager=True, cls='stage-img'), T(X['mock'], lang),
        url(lang, '/collection/'), T(C.NAV['collection'], lang), L['title'],
        T(L['material'], lang), L['title'], T(L['lead'], lang), price, buy, feats,
        T(U['comp'], lang), comp, T(L['origin'], lang),
        T(U['sizes'], lang), size_table(lang, L['sizes']), T(U['size_note'], lang),
        T(U['care'], lang), care_list(L['care'], lang), T(U['care_note'], lang),
        (K['title'] + ' · ' + (money(pr) if pr else (range_text(key) or T(X['price_later_short'], lang)))), T(X['add'], lang),
        T(U['others'], lang), ''.join(card(k, lang) for k in L['see']))
    title = '%s — %s | Valmonté' % (L['title'].capitalize(), T(L['lead'], lang))
    return page(lang, '/collection/%s/' % key, 'collection', title, T(L['desc'], lang), body, body_cls='pdp-page')


def materials(lang):
    M = C.MAT
    secs = ''.join('<article class="mat"><div>%s<h2>%s</h2></div><div><p>%s</p>%s<p class="mlinks">%s</p></div></article>' % (
        A.stitch_one(c), T(h, lang), T(p, lang), ('<p>%s</p>' % T(p2, lang)) if p2 else '',
        ' '.join('<a class="tag" href="%s">%s</a>' % (url(lang, '/collection/%s/' % k), C.LINES[k]['title'].capitalize()) for k in ks))
        for c, h, p, p2, ks in M['secs'])
    rows = ''.join('<tr><th scope="row"><a href="%s">%s</a></th><td>%s</td></tr>' % (
        url(lang, '/collection/%s/' % k), C.LINES[k]['title'].capitalize(),
        ', '.join('%s %s' % (p, T(n, lang)) for p, n in C.LINES[k]['comp'])) for k in C.ORDER)
    body = ('<section class="wrap phead"><p class="eyebrow">Valmonté</p><h1>%s</h1><p class="lead">%s</p></section>'
            '<section class="wrap sec tight mats">%s</section>'
            '<section class="wrap sec"><h2>%s</h2><table class="sizes wide"><tbody>%s</tbody></table></section>') % (
        T(M['h1'], lang), T(M['lead'], lang), secs, T(M['table_h'], lang), rows)
    return page(lang, '/materials/', 'materials', T(M['title'], lang), T(M['desc'], lang), body)


def care(lang):
    K = C.CAREP
    body = ('<section class="wrap phead"><p class="eyebrow">Valmonté</p><h1>%s</h1><p class="lead">%s</p></section>'
            '<section class="wrap sec tight two"><div><h2>%s</h2>%s<p>%s</p></div>'
            '<div><h2>%s</h2><h3>%s</h3>%s<h3>%s</h3>%s</div></section>'
            '<section class="wrap sec"><h2>%s</h2><ul class="facts tips">%s</ul></section>') % (
        T(K['h1'], lang), T(K['lead'], lang), T(C.UI['sizes'], lang), size_table(lang), T(C.UI['size_note'], lang),
        T(C.UI['care'], lang), T(K['cotton_h'], lang), care_list('cotton', lang), T(K['delicate_h'], lang), care_list('delicate', lang),
        T(K['tips_h'], lang), ''.join('<li>%s<h3>%s</h3><p>%s</p></li>' % (A.stitch_one(), T(h, lang), T(p, lang)) for h, p in K['tips']))
    return page(lang, '/care/', 'care', T(K['title'], lang), T(K['desc'], lang), body)


def buy(lang):
    B = C.BUY
    body = ('<section class="wrap phead"><p class="eyebrow">Valmonté</p><h1>%s</h1><p class="lead">%s</p></section>' % (T(B['h1'], lang), T(B['p'], lang))
            + buy_block(lang, 'h2', intro=False))
    return page(lang, '/where-to-buy/', 'buy', T(B['title'], lang), T(B['desc'], lang), body)


def legal_page(lang, slug, D):
    todo = {'ru': 'уточняется', 'kk': 'нақтыланып жатыр'}[lang]      # реквизиты, которых ещё нет: см. NEEDED.md
    def par(p): return '<p>%s</p>' % re.sub(r'\[\[НУЖНО:[^\]]*\]\]', todo, esc(T(p, lang)))
    secs = ''.join('<section class="lg"><h2>%s</h2>%s</section>' % (T(s['h'], lang), ''.join(par(p) for p in s['p'])) for s in D['sections'])
    body = ('<section class="wrap phead"><p class="eyebrow">Valmonté · %s</p><h1>%s</h1></section><section class="wrap sec tight legal">%s</section>') % (
        D['updated'], T(D['title'], lang), secs)
    return page(lang, '/%s/' % slug, None, T(D['title'], lang) + ' | Valmonté', T(D['title'], lang), body)


def notfound():
    body = ('<section class="wrap phead nf"><p class="eyebrow">404</p><h1>Страница не найдена · Бет табылмады</h1>'
            '<p class="cta"><a class="btn" href="/">На главную</a><a class="link" href="/kz/">Басты бетке</a></p></section>')
    t = page('ru', '/404.html', None, 'Страница не найдена | Valmonté', 'Страница не найдена', body, nav_path='/').replace('<meta name="viewport"', '<meta name="robots" content="noindex"><meta name="viewport"', 1)
    return re.sub(r'<link rel="(?:alternate|canonical)"[^>]*>', '', t)


def data_js(lang):
    """каталог и строки интерфейса для скриптов"""
    t = {k: T(v, lang) for k, v in S.UI.items()}
    if LG:
        for k in ('order', 'chat', 'handoff'):
            t['consent_' + k] = T(LG.CONSENT[k], lang)
        t['privacy_link'] = T(LG.PRIVACY_LINK, lang)
    d = dict(lang=lang, prefix=PREFIX[lang], api=S.API_BASE, phone=CAT['phone'], phone_display=CAT['phone_display'], wa=S.WHATSAPP,
             privacy=url(lang, '/privacy/'), def_colour=DEF, q=[T(q, lang) for q in S.HOME['op_q']],
             colours=[dict(key=c['key'], hex=c['hex'], name=T(c, lang), accent=ACCENT[c['key']]) for c in CAT['colours']],
             sizes=CAT['sizes'], aud={k: T(v, lang) for k, v in CAT['audiences'].items()},
             lines={l['key']: dict(title=l['title'], price=l['price'], range=range_text(l['key']).replace('&nbsp;', '\u00a0'), audiences=l['audiences'], colours=l['colours'],
                                   comp=T(C.LINES[l['key']]['comp_short'], lang), url=url(lang, '/collection/%s/' % l['key'])) for l in CAT['lines']},
             t=t)
    return 'window.VAL=' + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + ';'


def colour_css():
    """цвет пряжи и нити по выбранному цвету - переменные на <html data-colour>"""
    out = ''
    for c in CAT['colours']:
        r, g, b = [int(c['hex'][i:i + 2], 16) for i in (1, 3, 5)]
        light = (0.299 * r + 0.587 * g + 0.114 * b) > 150
        out += 'html[data-colour="%s"]{--yarn:%s;--yarn-accent:%s;--on-yarn:%s}\n' % (c['key'], c['hex'], ACCENT[c['key']], '#17231D' if light else '#F4F0E8')
    return out


# ---------- сборка ----------
def write(path, text):
    f = os.path.join(OUT, path.strip('/'), 'index.html') if not path.endswith('.html') else os.path.join(OUT, path.strip('/'))
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, 'w', encoding='utf-8').write(text)


def main():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, 'assets'))
    shutil.copytree(os.path.join(SRC, 'fonts'), os.path.join(OUT, 'assets', 'fonts'))
    shutil.copytree(os.path.join(SRC, 'img'), os.path.join(OUT, 'assets', 'img'))
    for f in ('site.js', 'shop.js', 'chat.js'):
        shutil.copy(os.path.join(SRC, f), os.path.join(OUT, 'assets', f))
    css = open(os.path.join(SRC, 'site.css'), encoding='utf-8').read()
    open(os.path.join(OUT, 'assets', 'site.css'), 'w', encoding='utf-8').write(css.replace('/*COLOURS*/', colour_css()))
    shutil.copy(os.path.join(HERE, 'catalog.json'), os.path.join(OUT, 'assets', 'catalog.json'))
    open(os.path.join(OUT, 'favicon.svg'), 'w').write(A.favicon())
    paths = []
    for lang in LANGS:
        open(os.path.join(OUT, 'assets', 'data.%s.js' % lang), 'w', encoding='utf-8').write(data_js(lang))
        pg = [('/', home(lang)), ('/collection/', collection(lang)), ('/materials/', materials(lang)), ('/care/', care(lang)), ('/where-to-buy/', buy(lang))]
        pg += [('/collection/%s/' % k, line_page(k, lang)) for k in C.ORDER]
        if LG:
            pg += [('/privacy/', legal_page(lang, 'privacy', LG.PRIVACY)), ('/terms/', legal_page(lang, 'terms', LG.TERMS))]
        for p, t in pg:
            write(url(lang, p), t); paths.append(url(lang, p))
    write('/404.html', notfound())
    open(os.path.join(OUT, 'CNAME'), 'w').write('valmonte.kz')
    open(os.path.join(OUT, '.nojekyll'), 'w').write('')
    open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n' % SITE)
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' %
        ''.join('<url><loc>%s%s</loc></url>\n' % (SITE, p) for p in paths))
    print('pages:', len(paths) + 1, '| legal:', bool(LG))


if __name__ == '__main__':
    main()
