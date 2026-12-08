#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сборка сайта valmonte.kz: python3 build.py  ->  docs/ (его публикует GitHub Pages).
Тексты - в content.py (русский и казахский), рисунки пар и этикеток - в art.py, стили - src/site.css."""
import os, re, shutil, html, json
import content as C
import art as A

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'docs'); SRC = os.path.join(HERE, 'src')
SITE = 'https://valmonte.kz'
LANGS = ('ru', 'kk'); PREFIX = {'ru': '', 'kk': '/kz'}
VER = '5'


def T(v, lang):
    """строка или пара {'ru':..,'kk':..}"""
    return v[lang] if isinstance(v, dict) else v


def url(lang, path):
    return PREFIX[lang] + path


def esc(s):
    return html.escape(s, quote=True)


# ---------- общие части ----------
def head(lang, path, title, desc):
    alts = ''.join('<link rel="alternate" hreflang="%s" href="%s%s">' % (l, SITE, url(l, path)) for l in LANGS)
    ld = json.dumps({'@context': 'https://schema.org', '@type': 'Organization', 'name': 'Valmonté', 'url': SITE + '/',
                     'logo': SITE + '/assets/img/logo.svg', 'telephone': C.TEL_RAW,
                     'address': {'@type': 'PostalAddress', 'addressLocality': 'Алматы', 'addressCountry': 'KZ'}}, ensure_ascii=False)
    return ('<!doctype html><html lang="%s"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>%s</title><meta name="description" content="%s">'
            '<link rel="canonical" href="%s%s">%s<link rel="alternate" hreflang="x-default" href="%s%s">'
            '<meta property="og:type" content="website"><meta property="og:site_name" content="Valmonté">'
            '<meta property="og:title" content="%s"><meta property="og:description" content="%s">'
            '<meta property="og:url" content="%s%s"><meta property="og:image" content="%s/assets/img/og.jpg">'
            '<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#1F3A2E">'
            '<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/assets/img/touch.png">'
            '<link rel="preload" href="/assets/fonts/Forum.woff2" as="font" type="font/woff2" crossorigin>'
            '<link rel="preload" href="/assets/fonts/Golos400.woff2" as="font" type="font/woff2" crossorigin>'
            '<link rel="stylesheet" href="/assets/site.css?v=%s">'
            '<script type="application/ld+json">%s</script></head>') % (
        lang, esc(title), esc(desc), SITE, url(lang, path), alts, SITE, url('ru', path),
        esc(title), esc(desc), SITE, url(lang, path), SITE, VER, ld)


def header(lang, path, cur):
    n = C.NAV
    def a(key):
        p = C.PATHS[key]
        return '<a href="%s"%s>%s</a>' % (url(lang, p), ' aria-current="page"' if cur == key else '', T(n[key], lang))
    other = 'kk' if lang == 'ru' else 'ru'
    langsw = ('<span class="lang"><a href="%s" lang="ru"%s>RU</a><a href="%s" lang="kk"%s>ҚАЗ</a></span>' % (
        url('ru', path), ' aria-current="true"' if lang == 'ru' else '', url('kk', path), ' aria-current="true"' if lang == 'kk' else ''))
    return ('<body>' + A.symbols() +
            '<a class="skip" href="#main">%s</a>'
            '<header class="top"><div class="top-in">'
            '<nav class="nav nav-l" aria-label="%s">%s%s</nav>'
            '<a class="brand" href="%s" aria-label="Valmonté — %s">%s</a>'
            '<nav class="nav nav-r" aria-label="%s">%s%s%s</nav>'
            '<button class="burger" type="button" aria-expanded="false" aria-controls="menu" aria-label="%s"><i></i><i></i></button>'
            '</div>'
            '<div class="menu" id="menu" hidden>%s%s%s%s%s</div>'
            '</header><main id="main">') % (
        T(C.UI['skip'], lang), T(C.UI['menu'], lang), a('collection'), a('materials'),
        url(lang, '/'), T(C.UI['home'], lang), A.logo('logo-h'),
        T(C.UI['menu'], lang), a('care'), a('buy'), langsw, T(C.UI['menu'], lang),
        a('collection'), a('materials'), a('care'), a('buy'), langsw)


def footer(lang):
    n = C.NAV
    links = ''.join('<a href="%s">%s</a>' % (url(lang, C.PATHS[k]), T(n[k], lang)) for k in ('collection', 'materials', 'care', 'buy'))
    return ('</main><footer class="foot"><div class="wrap foot-in">'
            '<div class="foot-brand">%s<p>%s</p></div>'
            '<nav class="foot-nav" aria-label="%s">%s</nav>'
            '<div class="foot-contact"><a class="tel" href="tel:%s">%s</a><p>%s</p></div>'
            '</div><div class="wrap foot-legal"><span>© 2026 Valmonté</span><span>%s</span></div></footer>'
            '<script src="/assets/site.js?v=%s" defer></script></body></html>') % (
        A.logo('logo-f', accent='var(--camel)'), T(C.UI['made'], lang), T(C.UI['menu'], lang), links,
        C.TEL_RAW, C.TEL, T(C.UI['importer'], lang), T(C.UI['city'], lang), VER)


def page(lang, path, cur, title, desc, body, nav_path=None):
    return head(lang, path, title, desc) + header(lang, nav_path or path, cur) + body + footer(lang)


def price(v, lang):
    return ('<span class="price">%s&nbsp;₸</span>' % '{:,}'.format(v).replace(',', '&nbsp;')) if v else ''


def line_card(key, lang, h='h3'):
    L = C.LINES[key]
    pr = price(L.get('price'), lang)
    return ('<a class="lcard" href="%s" data-group="%s">'
            '<span class="lcard-art">%s</span>'
            '<span class="lcard-txt"><span class="eyebrow">%s</span><%s class="lname">%s</%s>'
            '<span class="lcomp">%s</span>%s</span></a>') % (
        url(lang, '/collection/%s/' % key), L['group'], A.label_svg(key), T(L['material'], lang).split(' · ')[0], h, L['title'], h,
        T(L['comp_short'], lang), ('<span class="lprice">%s <small>%s</small></span>' % (pr, T(C.UI['per_pair'], lang))) if pr else
        '<span class="lprice lprice-none">%s</span>' % T(L['label_colour'], lang))


def size_table(lang, only=None):
    rows = ''
    for k, lab, vals in C.SIZES:
        if only and k not in only: continue
        rows += '<tr><th scope="row">%s</th><td>%s</td></tr>' % (T(lab, lang), ' · '.join(T(v, lang) for v in vals))
    return '<table class="sizes"><tbody>%s</tbody></table>' % rows


def care_list(kind, lang):
    return '<ul class="care">%s</ul>' % ''.join('<li>%s<span>%s</span></li>' % (A.care_icon(i, kind), T(t, lang)) for i, t in C.CARE[kind])


# ---------- страницы ----------
def home(lang):
    H = C.HOME
    rail = ''.join('<a class="pair" href="%s" style="--i:%d">%s<span class="pair-cap">%s</span></a>' % (
        url(lang, '/collection/%s/' % k), i, A.pair_img(k, eager=True), C.LINES[k]['title']) for i, k in enumerate(C.RAIL))
    facts = ''.join('<li>%s<h3>%s</h3><p>%s</p></li>' % (A.stitch_one(), T(h, lang), T(p, lang)) for h, p in H['facts'])
    cards = ''.join(line_card(k, lang) for k in C.ORDER)
    body = ('<section class="hero"><div class="wrap hero-txt">'
            '<p class="eyebrow">%s</p><h1>%s</h1><p class="lead">%s</p>'
            '<p class="cta"><a class="btn" href="%s">%s</a><a class="link" href="%s">%s</a></p></div>'
            '<div class="rail" aria-label="%s"><div class="rail-in">%s</div></div></section>'
            % (T(C.UI['origin_full'], lang), T(H['h1'], lang), T(H['lead'], lang), url(lang, '/collection/'), T(H['cta'], lang),
               url(lang, '/where-to-buy/'), T(C.NAV['buy'], lang), T(H['lines_h'], lang), rail))
    body += '<div class="wrap">%s</div>' % A.stitch_row()
    body += '<section class="wrap sec"><h2>%s</h2><ul class="facts">%s</ul></section>' % (T(H['facts_h'], lang), facts)
    body += ('<section class="wrap sec" id="lines"><div class="sec-head"><h2>%s</h2><p>%s</p></div>'
             '<div class="lgrid">%s</div></section>') % (T(H['lines_h'], lang), T(H['lines_p'], lang), cards)
    body += ('<section class="band"><div class="wrap band-in"><div><p class="eyebrow">%s</p><h2>%s</h2></div>'
             '<div><p>%s</p><p>%s</p><p><a class="link" href="%s">%s</a></p></div></div></section>') % (
        T(C.NAV['materials'], lang), T(H['merc_h'], lang), T(H['merc_p'], lang), T(H['merc_p2'], lang),
        url(lang, '/materials/'), T(H['merc_link'], lang))
    body += ('<section class="wrap sec two"><div><h2>%s</h2><p>%s</p><p>%s</p></div>'
             '<div><h2>%s</h2>%s<p><a class="link" href="%s">%s</a></p></div></section>') % (
        T(H['names_h'], lang), T(H['names_p'], lang), T(H['names_p2'], lang),
        T(C.UI['sizes'], lang), size_table(lang), url(lang, '/care/'), T(H['care_link'], lang))
    body += buy_block(lang, 'h2')
    return page(lang, '/', None, T(H['title'], lang), T(H['desc'], lang), body)


def buy_block(lang, h, intro=True):
    B = C.BUY
    return ('<section class="wrap sec buy"><figure><img src="/assets/img/island.jpg" width="1280" height="853" loading="lazy" alt="%s">'
            '<figcaption>%s</figcaption></figure>'
            '<div><%s>%s</%s>%s<p>%s</p><p><a class="tel big" href="tel:%s">%s</a></p><p class="note">%s</p></div></section>') % (
        esc(T(B['alt'], lang)), T(B['cap'], lang), h, T(B['h'], lang), h, ('<p>%s</p>' % T(B['p'], lang)) if intro else '', T(B['p2'], lang), C.TEL_RAW, C.TEL,
        T(C.UI['importer'], lang))


def collection(lang):
    P = C.COLL
    chips = ''.join('<button type="button" class="chip" data-filter="%s"%s>%s</button>' % (k, ' aria-pressed="true"' if k == 'all' else ' aria-pressed="false"', T(v, lang)) for k, v in C.GROUPS)
    cards = ''.join(line_card(k, lang, 'h2') for k in C.ORDER)
    body = ('<section class="wrap phead"><p class="eyebrow">Valmonté</p><h1>%s</h1><p class="lead">%s</p></section>'
            '<section class="wrap sec tight"><div class="chips" role="group" aria-label="%s">%s</div>'
            '<div class="lgrid" id="lgrid">%s</div><p class="note">%s</p></section>') % (
        T(P['h1'], lang), T(P['lead'], lang), T(P['filter'], lang), chips, cards, T(P['note'], lang))
    return page(lang, '/collection/', 'collection', T(P['title'], lang), T(P['desc'], lang), body)


def line_page(key, lang):
    L = C.LINES[key]; U = C.UI
    pr = price(L.get('price'), lang)
    feats = ''.join('<li>%s</li>' % T(f, lang) for f in L['feats'])
    comp = ''.join('<li><b>%s</b> %s</li>' % (p, T(n, lang)) for p, n in L['comp'])
    others = ''.join(line_card(k, lang) for k in L['see'])
    body = ('<section class="wrap line"><div class="line-art" style="--panel:%s"><div class="rail solo"><div class="rail-in"><span class="pair">%s</span></div></div>'
            '<p class="note">%s</p></div>'
            '<div class="line-txt"><p class="crumbs"><a href="%s">%s</a> / %s</p>'
            '<p class="eyebrow">%s</p><h1 class="ltitle">%s</h1><p class="lead">%s</p>%s'
            '<ul class="feats">%s</ul>'
            '<dl class="spec"><div><dt>%s</dt><dd><ul class="comp">%s</ul></dd></div>'
            '<div><dt>%s</dt><dd>%s</dd></div><div><dt>%s</dt><dd>%s</dd></div></dl>'
            '<details open><summary>%s</summary>%s<p class="note">%s</p></details>'
            '<details><summary>%s</summary>%s<p class="note">%s</p></details>'
            '<details><summary>%s</summary><p>%s</p><p><a class="tel" href="tel:%s">%s</a></p></details>'
            '</div></section>'
            '<section class="wrap sec"><h2>%s</h2><div class="lgrid three">%s</div></section>') % (
        L['panel'], A.pair_img(key, esc('Valmonté %s: %s' % (L['title'].capitalize(), T(U['art_alt'], lang))), big=True, eager=True), T(U['art_note'], lang),
        url(lang, '/collection/'), T(C.NAV['collection'], lang), L['title'],
        T(L['material'], lang), L['title'], T(L['lead'], lang),
        ('<p class="pline">%s <small>%s</small></p>' % (pr, T(U['per_pair'], lang))) if pr else '',
        feats, T(U['comp'], lang), comp, T(U['origin'], lang), T(L['origin'], lang), T(U['label'], lang), T(L['label_colour'], lang),
        T(U['sizes'], lang), size_table(lang, L['sizes']), T(U['size_note'], lang),
        T(U['care'], lang), care_list(L['care'], lang), T(U['care_note'], lang),
        T(C.NAV['buy'], lang), T(C.BUY['p'], lang), C.TEL_RAW, C.TEL,
        T(U['others'], lang), others)
    title = '%s — %s | Valmonté' % (L['title'].capitalize(), T(L['lead'], lang))
    return page(lang, '/collection/%s/' % key, 'collection', title, T(L['desc'], lang), body)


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


def notfound():
    body = ('<section class="wrap phead nf"><p class="eyebrow">404</p><h1>Страница не найдена · Бет табылмады</h1>'
            '<p class="cta"><a class="btn" href="/">На главную</a><a class="link" href="/kz/">Басты бетке</a></p></section>')
    t = page('ru', '/404.html', None, 'Страница не найдена | Valmonté', 'Страница не найдена', body, nav_path='/').replace('<meta name="viewport"', '<meta name="robots" content="noindex"><meta name="viewport"', 1)
    return re.sub(r'<link rel="(?:alternate|canonical)"[^>]*>', '', t)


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
    for f in ('site.css', 'site.js'):
        shutil.copy(os.path.join(SRC, f), os.path.join(OUT, 'assets', f))
    open(os.path.join(OUT, 'favicon.svg'), 'w').write(A.favicon())
    paths = []
    for lang in LANGS:
        pg = [('/', home(lang)), ('/collection/', collection(lang)), ('/materials/', materials(lang)), ('/care/', care(lang)), ('/where-to-buy/', buy(lang))]
        pg += [('/collection/%s/' % k, line_page(k, lang)) for k in C.ORDER]
        for p, t in pg:
            write(url(lang, p), t); paths.append(url(lang, p))
    write('/404.html', notfound())
    open(os.path.join(OUT, 'CNAME'), 'w').write('valmonte.kz\n')
    open(os.path.join(OUT, '.nojekyll'), 'w').write('')
    open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n' % SITE)
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' %
        ''.join('<url><loc>%s%s</loc></url>\n' % (SITE, p) for p in paths))
    print('pages:', len(paths) + 1)


if __name__ == '__main__':
    main()
