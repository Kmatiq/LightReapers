"""Paints the wide sky behind each chapter: concept/himmel/sky1.webp, sky2.webp, sky3.webp and the gate's glow.

python3 tools/himmel.py [1 2 3 glow]
"""
import sys
import numpy as np
from brus import *

W, H = 2560, 1440


def clouds(seed, cells=2.2, pull=1.0, light=(-0.6, -0.8), steps=16, reach=150, dens=3.2, lo=0.44, hi=0.72, rough=0.55):
    """Billowing clouds that shade themselves. Returns how thick they are and how much light reaches them."""
    P = 300
    w, h = W + 2 * P, H + 2 * P
    a, b = fbm(w, h, cells * 1.3, 7, seed + 1) - 0.5, fbm(w, h, cells * 1.3, 7, seed + 2) - 0.5
    d = warp(fbm(w, h, cells, 10, seed + 3, rough), a * 560 * pull, b * 560 * pull)
    e = warp(fbm(w, h, cells * 3, 8, seed + 4, 0.6, ridged=True), b * 420 * pull, a * 420 * pull)  # threads and folds
    d = np.clip(d * 0.74 + e * 0.36 - 0.07, 0, 1)
    thick = smooth(lo, hi, d) ** 1.15
    folds = thick * (0.35 + 0.65 * smooth(0.3, 0.8, e))
    shade = np.zeros_like(thick)
    for i in range(1, steps + 1):  # walk towards the light and add up what is in the way
        k = (i / steps) ** 1.6 * reach
        shade += warp(folds, np.full_like(thick, light[0] * k), np.full_like(thick, light[1] * k))
    lit = np.exp(-shade / steps * dens) * (0.55 + 0.45 * thick)
    lo_l, hi_l = np.percentile(lit[thick > 0.25], [4, 98])
    lit = np.clip((lit - lo_l) / (hi_l - lo_l), 0, 1)
    return thick[P:-P, P:-P], lit[P:-P, P:-P], d[P:-P, P:-P]


def calm_middle(strength=0.6, cx=0.5, cy=0.5, rx=0.42, ry=0.44):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    q = np.hypot((x / W - cx) / rx, (y / H - cy) / ry)
    return 1 - strength * (1 - smooth(0.35, 1.25, q))


def star_dust(n, seed, where, lo=6, hi=90):
    """Only the very smallest stars. The larger ones are drawn by the game so they stay sharp."""
    r = np.random.default_rng(seed)
    x, y = r.integers(0, W, n), r.integers(0, H, n)
    keep = r.random(n) < 0.25 + 0.75 * where[y, x]
    x, y = x[keep], y[keep]
    lum = lo + (hi - lo) * r.random(len(x)) ** 7
    tint = r.random(len(x))[:, None]
    col = np.where(tint < 0.25, (0.8, 0.92, 1.0), np.where(tint < 0.42, (1.0, 0.86, 0.7), (1.0, 1.0, 1.0)))
    out = np.zeros((H, W, 3), np.float32)
    np.add.at(out, (y, x), col * lum[:, None])
    return out * 0.75 + blur(out, 0.8) * 1.6


def grade(col, seed, amount=1.3):
    return grain(col, amount, seed)


def sky1():
    """The gate: teal black and rust, like the intro paintings."""
    base = ramp(fbm(W, H, 1.3, 5, 5), [(0, (4, 10, 15)), (0.55, (8, 24, 31)), (1, (15, 43, 52))])
    t, l, d = clouds(11)
    t2, l2, d2 = clouds(37, cells=1.8, light=(0.7, -0.5), lo=0.46, hi=0.74)
    warm = smooth(0.42, 0.62, fbm(W, H, 1.6, 4, 21))
    mid = calm_middle(0.5)
    teal = ramp(l, [(0, (4, 18, 24)), (0.25, (10, 58, 68)), (0.6, (34, 128, 134)), (0.85, (108, 190, 182)), (1, (188, 230, 214))])
    rust = ramp(l2, [(0, (18, 9, 8)), (0.25, (76, 36, 22)), (0.6, (170, 88, 44)), (0.85, (228, 154, 92)), (1, (250, 214, 160))])
    a = (t * mid)[..., None]
    col = base * (1 - a) + teal * a
    b = (t2 * warm * 0.85 * mid)[..., None]
    col = col * (1 - b) + rust * b
    dark = smooth(0.5, 0.78, fbm(W, H, 2.6, 9, 63, 0.58)) * 0.7  # cold dust in front, so it has depth
    dark = warp(dark, (d - 0.5) * 340, (d2 - 0.5) * 340)
    col *= (1 - dark)[..., None]
    col += star_dust(60000, 9, np.clip(0.35 + d * 0.9 - t * 0.35, 0, 1), 14, 200) * (1 - 0.7 * t[..., None])
    save(grade(col, 3), 'himmel/sky1.webp', 78)


def sky2():
    """The Court: cold and still, blue black, with thin veils and a little old gold."""
    base = ramp(fbm(W, H, 1.2, 5, 105), [(0, (4, 7, 16)), (0.55, (9, 19, 38)), (1, (17, 38, 68))])
    t, l, d = clouds(143, cells=1.5, pull=1.6, light=(0.25, -1.0), reach=210, lo=0.45, hi=0.76)
    t2, l2, d2 = clouds(171, cells=2.3, pull=1.0, light=(-0.9, -0.3), lo=0.5, hi=0.76)
    mid = calm_middle(0.55)
    ice = ramp(l, [(0, (6, 13, 28)), (0.25, (20, 52, 92)), (0.6, (66, 124, 172)), (0.85, (158, 206, 232)), (1, (226, 242, 250))])
    gold = ramp(l2, [(0, (13, 10, 8)), (0.25, (58, 45, 25)), (0.6, (150, 118, 62)), (0.85, (220, 190, 124)), (1, (250, 232, 186))])
    a = (t * 0.92 * mid)[..., None]
    col = base * (1 - a) + ice * a
    g = (t2 * smooth(0.5, 0.68, fbm(W, H, 1.5, 4, 121)) * 0.7 * mid)[..., None]
    col = col * (1 - g) + gold * g
    dark = warp(smooth(0.5, 0.8, fbm(W, H, 2.2, 9, 163, 0.57)) * 0.7, (d - 0.5) * 400, (d2 - 0.5) * 240)
    col *= (1 - dark)[..., None]
    col += star_dust(66000, 109, np.clip(0.4 + d * 0.8 - t * 0.35, 0, 1), 14, 210) * (1 - 0.7 * t[..., None])
    save(grade(col, 13), 'himmel/sky2.webp', 78)


def roots(seed):
    """Light growing across the sky from the lower left, the way roots do: every branch thinner than the last."""
    r, thin = np.random.default_rng(seed), np.zeros((H, W), np.float32)

    def grow(x, y, a, width, left, home):
        bend, since = 0.0, 0
        while left > 0 and width > 0.12 and -80 < x < W + 80 and -80 < y < H + 80:
            bend = bend * 0.8 + r.normal(0, 0.052)
            a += bend + (home - a) * 0.085
            nx, ny = x + np.cos(a) * 9, y + np.sin(a) * 9
            t = max(1, int(round(width)))
            cv2.line(thin, (int(x * 8), int(y * 8)), (int(nx * 8), int(ny * 8)), float(min(1.0, width / t) * (0.55 + 0.45 * r.random())), t, cv2.LINE_AA, 3)
            x, y, left, since = nx, ny, left - 9, since + 9
            width *= 0.9965
            if since > 38 and r.random() < 0.1:
                side = r.choice((-1, 1))
                grow(x, y, a + side * r.uniform(0.3, 0.8), width * r.uniform(0.38, 0.68), left * r.uniform(0.3, 0.7), home + side * r.uniform(0.25, 0.75))
                a -= side * 0.12
                since = 0

    for x, y, a, width, left in ((-40, H * 0.93, -0.34, 5.0, 2100), (W * 0.06, H + 40, -1.0, 3.8, 1250), (-40, H * 0.55, -0.12, 3.6, 1250), (W * 0.3, H + 40, -0.42, 3.6, 1500)):
        grow(x, y, a, width, left, a)
    fade = 0.25 + 0.75 * smooth(0.35, 0.66, fbm(W, H, 4, 6, seed + 1))  # some stretches glow, others have gone dark
    fine = (thin * 0.42 + blur(thin, 1.2) * 0.5) * fade
    wide = (blur(thin, 7) * 1.7 + blur(thin, 30) * 2.6) * fade
    return np.clip(fine, 0, 0.85), np.clip(wide, 0, 0.9)


def sky3():
    """Grown wild: ash and pale gold, with roots of light reaching across."""
    base = ramp(fbm(W, H, 1.3, 5, 205), [(0, (10, 10, 13)), (0.55, (24, 22, 23)), (1, (46, 41, 38))])
    t, l, d = clouds(239, cells=1.7, pull=1.3, light=(-0.8, 0.5), reach=190, lo=0.44, hi=0.74)
    t2, l2, d2 = clouds(277, cells=2.4, pull=0.9, light=(0.5, -0.8), lo=0.5, hi=0.78)
    mid = calm_middle(0.52)
    ash = ramp(l, [(0, (15, 12, 12)), (0.25, (72, 54, 38)), (0.6, (168, 130, 78)), (0.85, (236, 200, 134)), (1, (255, 242, 206))])
    cold = ramp(l2, [(0, (8, 12, 14)), (0.3, (28, 46, 50)), (0.7, (84, 118, 116)), (1, (180, 206, 196))])
    c = (t2 * smooth(0.5, 0.7, fbm(W, H, 1.6, 4, 221)) * 0.7 * mid)[..., None]
    col = base * (1 - c) + cold * c
    a = (t * 0.9 * mid)[..., None]
    col = col * (1 - a) + ash * a
    fine, wide = roots(7)
    col += fine[..., None] * np.array([255, 226, 160], np.float32) + wide[..., None] * np.array([120, 88, 44], np.float32)
    dark = smooth(0.5, 0.8, fbm(W, H, 2.4, 9, 263, 0.57)) * 0.62
    col *= (1 - warp(dark, (d - 0.5) * 320, (d2 - 0.5) * 300))[..., None]
    col += star_dust(46000, 209, np.clip(0.4 + d * 0.8 - t * 0.35, 0, 1), 14, 200) * (1 - 0.7 * t[..., None])
    save(grade(col, 23), 'himmel/sky3.webp', 78)


if __name__ == '__main__':
    pick = sys.argv[1:] or ['1', '2', '3']
    for p in pick:
        {'1': sky1, '2': sky2, '3': sky3}[p]()
