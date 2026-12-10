# -*- coding: utf-8 -*-
"""Рисунки сайта: логотип, лицо этикетки каждой линии (по макетам для печати), стежки, знаки ухода.
Пары на крючке - картинки из «Valmonte_упаковка_обзор.pdf» (src/img/pairs, поставлены 08.12.2026 по просьбе Балташа, «пока»);
Basic - такой же макет из техописания Basic. pair_svg - прежний векторный рисунок пары, сейчас не используется."""
import os, re, math

HERE = os.path.dirname(os.path.abspath(__file__))
VERDE, PAPER, CAMEL, MARSALA = '#1F3A2E', '#F4F0E8', '#C19A5B', '#9A3B3A'
IT = 'ИТАЛЬЯНСКАЯ ПРЯЖА · СДЕЛАНО В ЕВРОПЕ'; EU = 'СДЕЛАНО В ЕВРОПЕ'

# flood - заливка лица (None = бумага), fg - цвет текста, acc - стежок; sock/rib - цвет пары на рисунке (для примера)
LAB = dict(
    signature=dict(flood=VERDE, fg=PAPER, acc=CAMEL, l1='98 % МЕРСЕРИЗОВАННЫЙ ХЛОПОК', l2='98 % МЕРСЕРЛЕНГЕН МАҚТА', org=IT, sock='#1D2947'),
    essential=dict(flood=None, fg=VERDE, acc=MARSALA, l1='80 % МЕРСЕРИЗОВАННЫЙ ХЛОПОК', l2='80 % МЕРСЕРЛЕНГЕН МАҚТА', org=IT, sock='#8B7B69'),
    denver=dict(flood=CAMEL, fg=VERDE, acc=PAPER, l1='РУБЧИК С КОНТРАСТНОЙ НИТЬЮ', l2='95 % МЕРСЕРИЗОВАННЫЙ ХЛОПОК', org=IT, sock='#8C2531', rib='#1B2545'),
    basic=dict(flood='#A3B2A4', fg=VERDE, acc=PAPER, l1='97,2 % ХЛОПОК', l2='97,2 % МАҚТА', org=EU, sock='#2B2D31'),
    wool=dict(flood='#4A3226', fg=PAPER, acc=CAMEL, l1='60 % ШЕРСТЬ', l2='60 % ЖҮН', org=EU, sock='#70737A'),
    cashmere=dict(flood='#6B1F2C', fg=PAPER, acc=CAMEL, l1='87 % КАШЕМИР', l2=None, org=EU, sock='#C7B190'),
    silk=dict(flood='#15161A', fg=PAPER, acc=CAMEL, l1='92 % ШЁЛК', l2='92 % ЖІБЕК', org=EU, sock='#4B2A47'),
    kids=dict(flood=None, fg=VERDE, acc=MARSALA, l1='ХЛОПОК ДЛЯ ДЕТЕЙ', l2='БАЛАЛАРҒА АРНАЛҒАН МАҚТА', org=None, kids=True, sock='#A5BD95'),
)
TITLES = dict(signature='SIGNATURE', essential='ESSENTIAL', denver='DENVER', basic='BASIC', wool='WOOL', cashmere='CASHMERE', silk='SILK', kids='KIDS')
PALETTE = ['#1D2947', '#2F4A7A', '#5B7FA6', '#9DB4C8', '#1F3A2E', '#3F6B4F', '#7E9A6E', '#A5BD95', '#C7B190', '#C19A5B', '#D9B23C', '#D98B2B',
           '#C4552D', '#9A3B3A', '#8C2531', '#6B1F2C', '#4B2A47', '#6C4A7E', '#A77FA8', '#D7A5B0', '#E3C9B5', '#F0E6D2', '#B8B2A6', '#8B7B69',
           '#70737A', '#4A4D55', '#2B2D31', '#15161A', '#4A3226', '#7A5236', '#A9744B', '#2E6E73', '#5FA3A0', '#B9D3C8']

_logo = open(os.path.join(HERE, 'src', 'img', 'logo.svg'), encoding='utf-8').read()
_mark = open(os.path.join(HERE, 'src', 'img', 'mark.svg'), encoding='utf-8').read()
LOGO_VB = re.search(r'viewBox="([^"]+)"', _logo).group(1)
MARK_VB = re.search(r'viewBox="([^"]+)"', _mark).group(1)


def _paths(svg, letters, stitch):
    p = re.findall(r'<path[^>]*/>', svg)
    out = ''
    for x in p:
        col = re.search(r'fill="([^"]+)"', x).group(1)
        x = re.sub(r'\sfill="[^"]+"', '', x)
        out += x.replace('<path', '<path style="fill:%s"' % (letters if col.upper() == VERDE else stitch), 1)
    return out


def symbols():
    return ('<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">'
            '<symbol id="vlogo" viewBox="%s">%s</symbol></svg>') % (LOGO_VB, _paths(_logo, 'currentColor', 'var(--st,%s)' % MARSALA))


def logo(cls, accent=None):
    w, h = LOGO_VB.split()[2:]
    return '<svg class="%s" viewBox="0 0 %s %s" role="img" aria-label="Valmonté"%s><use href="#vlogo" width="%s" height="%s"/></svg>' % (
        cls, w, h, (' style="--st:%s"' % accent) if accent else '', w, h)


def favicon():
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="13" fill="%s"/>'
            '<g transform="translate(21.1 50) scale(.25)">%s</g></svg>') % (VERDE, _paths(_mark, PAPER, CAMEL))


def _stitch(cx, cy, L, T, col, ang=38):
    a = math.radians(ang); dx, dy = L / 2 * math.cos(a), L / 2 * math.sin(a)
    return '<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.2f" stroke-linecap="round"/>' % (cx - dx, cy + dy, cx + dx, cy - dy, col, T)


def stitch_one(col=CAMEL):
    return '<svg class="st1" viewBox="0 0 24 20" aria-hidden="true">%s</svg>' % _stitch(12, 10, 17, 3.2, col)


def stitch_row():
    n = len(PALETTE)
    return '<svg class="strow" viewBox="0 0 %d 20" preserveAspectRatio="xMidYMid meet" aria-hidden="true">%s</svg>' % (
        n * 26, ''.join(_stitch(13 + i * 26, 10, 15, 3, c) for i, c in enumerate(PALETTE)))


def _txt(x, y, s, size, col, track, font='Golos Text', weight=400):
    return ('<text x="%.2f" y="%.2f" text-anchor="middle" style="font-family:\'%s\',sans-serif;font-size:%.2fpx;font-weight:%d;letter-spacing:%.3fem" fill="%s">%s</text>'
            % (x + size * track / 2, y, font, size, weight, track, col, s))


def _label(key):
    """лицо этикетки в поле 128 x 124 (68 x 66 мм)"""
    L = LAB[key]; W, H, S = 128.0, 124.0, 18.8
    fg = L['fg']
    g = '<rect width="%g" height="%g" fill="%s"/>' % (W, H, PAPER)
    if L['flood']:
        g += '<rect width="%g" height="%g" fill="%s"/>' % (W, H - S, L['flood'])
    else:
        g += '<line x1="9.4" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width=".4"/>' % (H - S, W - 9.4, H - S, VERDE)
    g += '<use href="#vlogo" x="20" y="21.5" width="88" height="16.25" style="color:%s;--st:%s"/>' % (fg, L['acc'])
    g += _stitch(64, 49.5, 6.2, 1.25, L['acc'])
    g += _txt(64, 68.5, TITLES[key], 11.2, fg, .26, 'Forum')
    g += _txt(64, 78.2, L['l1'], 3.9, fg, .13, weight=500)
    if L['l2']:
        g += _txt(64, 84.2, L['l2'], 3.5, fg, .13)
    if L.get('kids'):
        g += ''.join(_stitch(64 + (i - 4) * 7.9, 94.2, 4.2, 1.2, L['acc'] if i % 2 == 0 else VERDE) for i in range(9))
    elif L['org']:
        g += _txt(64, 95.2, L['org'], 3.05, fg, .14)
    if not L['flood']:
        g += '<rect x=".25" y=".25" width="%g" height="%g" fill="none" stroke="rgba(31,58,46,.22)" stroke-width=".5"/>' % (W - .5, H - .5)
    return g


def label_svg(key):
    return '<svg class="label" viewBox="0 0 128 124" aria-hidden="true">%s</svg>' % _label(key)


SOCK = 'M32 472 V120 Q32 95 58 99 L146 113 Q168 117 168 139 V472 Z'
SOCK2 = 'M40 475 V124 Q40 100 66 103 L154 117 Q176 121 176 143 V475 Z'


def pair_svg(key, big=False):
    """сложенная пара на чёрном крючке, этикетка на манжете - как на витрине"""
    L = LAB[key]; u = key + ('b' if big else '')
    rib = L.get('rib')
    pat = ('<pattern id="r%s" width="5" height="8" patternUnits="userSpaceOnUse">'
           '<rect x="3.6" width="1.4" height="8" fill="%s" opacity="%s"/><rect x="0" width=".7" height="8" fill="#fff" opacity=".05"/></pattern>'
           % (u, rib or '#000', '.9' if rib else '.2'))
    defs = ('<defs>%s<linearGradient id="g%s" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#000" stop-opacity=".34"/>'
            '<stop offset=".2" stop-color="#000" stop-opacity="0"/><stop offset=".52" stop-color="#fff" stop-opacity=".09"/>'
            '<stop offset=".84" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".36"/></linearGradient>'
            '<linearGradient id="v%s" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".1"/>'
            '<stop offset=".12" stop-color="#fff" stop-opacity="0"/><stop offset=".7" stop-color="#000" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#000" stop-opacity=".22"/></linearGradient></defs>') % (pat, u, u)
    hook = ('<path d="M100 108 V64 C100 37 133 39 131 64" fill="none" stroke="#17181A" stroke-width="6.5" stroke-linecap="round"/>'
            '<rect x="88" y="97" width="24" height="19" rx="3.5" fill="#17181A"/>')
    sock = ('<path d="%s" fill="%s"/><path d="%s" fill="#000" opacity=".28"/>'
            '<path d="%s" fill="%s"/><path d="%s" fill="url(#r%s)"/><path d="%s" fill="url(#g%s)"/><path d="%s" fill="url(#v%s)"/>'
            % (SOCK2, L['sock'], SOCK2, SOCK, L['sock'], SOCK, u, SOCK, u, SOCK, u))
    lab = '<rect x="36" y="350.5" width="128" height="124" fill="#000" opacity=".22"/><g transform="translate(36 348)">%s</g>' % _label(key)
    return '<svg class="pair-svg" viewBox="0 0 200 484" aria-hidden="true">%s%s%s%s</svg>' % (defs, sock, hook, lab)


def pair_img(key, alt='', big=False, eager=False):
    """пара в упаковке: макет из обзора упаковки"""
    f = 'kids-big' if (big and key == 'kids') else key
    return '<img class="pair-img" src="/assets/img/pairs/%s.webp" width="580" height="1130" alt="%s"%s>' % (
        f, alt, '' if eager else ' loading="lazy"')


def care_icon(kind, mode):
    s = '<svg class="ci" viewBox="0 0 28 28" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
    cross = '<path d="M4 4 L24 24 M24 4 L4 24"/>'
    if kind == 'wash':
        s += '<path d="M3 7 L6 21 H22 L25 7"/><path d="M4 10 C8 7.5 10 12.5 14 10 C18 7.5 20 12.5 24 10"/>'
        s += '<text x="14" y="19" text-anchor="middle" stroke="none" fill="currentColor" style="font:600 7px \'Golos Text\',sans-serif">30</text>'
        if mode == 'delicate': s += '<path d="M6 24 H22 M6 26.5 H22"/>'
    elif kind == 'bleach': s += '<path d="M14 4 L25 23 H3 Z"/>' + cross
    elif kind == 'tumble': s += '<rect x="4" y="4" width="20" height="20"/><circle cx="14" cy="14" r="7"/>' + cross
    elif kind == 'iron': s += '<path d="M4 20 H24 L21.5 9 H12 C7.5 9 5 14 4 20 Z"/>' + cross
    else: s += '<circle cx="14" cy="14" r="10"/>' + cross
    return s + '</svg>'


ICONS = dict(
    bag='<path d="M5 8h14l-1 12H6L5 8Z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/>',
    chat='<path d="M4 5h16v11H9l-5 4V5Z"/>',
    arrow='<path d="M5 12h14M13 6l6 6-6 6"/>',
    close='<path d="M6 6l12 12M18 6 6 18"/>',
    send='<path d="M4 12 20 4l-6 16-3-7-7-1Z"/>',
)


def icon(name):
    return ('<svg class="ic ic-%s" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" '
            'stroke-linecap="round" stroke-linejoin="round">%s</svg>') % (name, ICONS[name])
