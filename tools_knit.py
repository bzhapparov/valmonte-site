# -*- coding: utf-8 -*-
"""Фактура вязки для фона: python3 tools_knit.py src/img  ->  knit.png (мелкая) и knit-macro.png (крупная).
Прозрачная плитка из теней и бликов петель; кладётся поверх любого цвета пряжи."""
import sys, os
import numpy as np
from PIL import Image


def tile(w, h, twist=1.0, strength=1.0):
    ss = 3; W, H = w * ss, h * ss
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x = xx / W; y = yy / H                     # 0..1 в пределах одной петли
    r = 0.235                                   # полутолщина нити в долях ширины петли
    best = np.full((H, W), 9.0, np.float32); along = np.zeros((H, W), np.float32); side = np.zeros((H, W), np.float32)
    # петля — «галочка»: две ветви сходятся внизу по центру; учитываем соседей по плитке
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            for sgn in (-1, 1):
                ax, ay = 0.5 + sgn * 0.44 + ox, -0.42 + oy
                bx, by = 0.5 + sgn * 0.035 + ox, 0.78 + oy
                dx, dy = bx - ax, (by - ay) * (h / w)
                px, py = x - ax, (y - ay) * (h / w)
                t = np.clip((px * dx + py * dy) / (dx * dx + dy * dy), 0, 1)
                d = np.hypot(px - t * dx, py - t * dy)
                upd = d < best
                best = np.where(upd, d, best); along = np.where(upd, t, along); side = np.where(upd, sgn * (px * dy - py * dx), side)
    q = np.clip(best / r, 0, 1.6)
    inside = q < 1
    # блик по оси нити, тень к краю, глубокая тень в просветах
    hi = np.where(inside, 0.20 * (1 - q) ** 1.6, 0)
    sh = np.where(inside, 0.34 * q ** 3.2, 0.46 + 0.14 * np.clip(q - 1, 0, 0.6))
    if twist:   # крутка пряжи: тонкие косые волокна вдоль ветви
        fib = np.sin((along * 9.0 + side * 30.0) * np.pi) * 0.5 + 0.5
        hi = hi * (1 - 0.28 * twist + 0.5 * twist * fib); sh = sh + np.where(inside, 0.05 * twist * (1 - fib), 0)
    val = hi - sh                                # >0 свет, <0 тень
    a = np.clip(np.abs(val) * strength, 0, 1); white = val > 0
    rgba = np.zeros((H, W, 4), np.float32)
    rgba[..., :3] = np.where(white[..., None], 255, 0); rgba[..., 3] = a * 255
    im = Image.fromarray(rgba.astype(np.uint8), 'RGBA').resize((w, h), Image.LANCZOS)
    return im


if __name__ == '__main__':
    out = sys.argv[1]
    tile(56, 46, strength=0.8).save(os.path.join(out, 'knit.png'), optimize=True)
    tile(220, 180, twist=0.35, strength=0.5).save(os.path.join(out, 'knit-macro.png'), optimize=True)
    print({f: os.path.getsize(os.path.join(out, f)) for f in ('knit.png', 'knit-macro.png')})
