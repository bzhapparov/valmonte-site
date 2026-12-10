# -*- coding: utf-8 -*-
"""Перекраска макетов пар в цвета первой поставки: python3 tools_recolor.py assets-src/pairs src/img/pairs
Исходники - картинки из «Valmonte_упаковка_обзор.pdf» (и макет Basic). Красится только носок: этикетка и крючок не трогаются."""
import sys, os
import numpy as np
from PIL import Image, ImageFilter

COLOURS = {  # ключ: (название пряжи, hex)
    'abisso': '#1B2742', 'nero': '#1A1B1E', 'lavagna': '#4B5058', 'vinaccia': '#5C1E2C', 'muschio': '#3E4B33', 'mukufa': '#B4B6B8',
}
LINES = ['signature', 'essential', 'denver', 'basic', 'wool', 'cashmere', 'silk', 'kids']
LABEL = {'default': (176, 824, 462, 1104), 'kids': (176, 86, 392, 232)}
W = np.array([.299, .587, .114], np.float32)


def hexrgb(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def label_box(a, key):
    """этикетка: у взрослых стоит в одном месте, у детской ищем по цвету бумаги"""
    if key != 'kids': return LABEL['default']
    rgb, al = a[..., :3], a[..., 3]
    paper = (np.abs(rgb - np.array([244, 240, 232], np.float32)).sum(axis=2) < 46) & (al > 200)
    paper[400:, :] = False
    ys, xs = np.where(paper)
    return (xs.min() - 4, ys.min() - 26, xs.max() + 5, ys.max() + 7)   # сверху - зелёная полоса и крючок


def sock_mask(a, key):
    rgb, al = a[..., :3], a[..., 3]
    lum = rgb @ W; sat = rgb.max(axis=2) - rgb.min(axis=2)
    m = al > 8
    x0, y0, x1, y1 = label_box(a, key)
    m[max(y0, 0):y1, max(x0, 0):x1] = False
    # крючок: тёмный нейтральный пластик вверху; тонкие линии (контрастная нить, шум) убираем «открытием»
    hook = (lum < (36 if key == 'basic' else 46)) & (sat < 24)
    hook[310:, :] = False; hook[:, :215] = False
    if key == 'kids':
        hook = (lum < 70) & (sat < 34); hook[y1 + 4:, :] = False
    hk = Image.fromarray((hook * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(11))
    m &= ~(np.asarray(hk) > 0)
    return m


def recolor(a, key, target):
    rgb = a[..., :3]; m = sock_mask(a, key)
    lum = rgb @ W
    base = np.median(lum[m]); ratio = lum / max(base, 1.0)
    t = hexrgb(target); tl = float(t @ W)
    # тёмным целям добавляем свет в бликах, светлым - глубину в тенях
    gain = 0.55 if tl < 60 else (0.8 if tl < 120 else 1.0)
    shade = np.clip(1 + (ratio - 1) * gain, 0.18, 2.4)
    new = np.clip(t[None, None, :] * shade[..., None] + (np.clip(ratio - 1, 0, None)[..., None] * (14 if tl < 60 else 6)), 0, 255)
    soft = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32)[..., None] / 255
    out = a.copy(); out[..., :3] = rgb * (1 - soft) + new * soft
    return out


def main(src, dst):
    os.makedirs(dst, exist_ok=True)
    for key in LINES:
        a = np.asarray(Image.open(os.path.join(src, key + '.png')).convert('RGBA')).astype(np.float32)
        for ck, hx in COLOURS.items():
            if key == 'denver' and ck in ('abisso', 'nero'): continue   # контрастная нить на тёмно-синем и чёрном не видна
            o = recolor(a, key, hx)
            Image.fromarray(o.astype(np.uint8), 'RGBA').save(os.path.join(dst, '%s-%s.webp' % (key, ck)), 'WEBP', quality=82, method=6)
    print('ok')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
