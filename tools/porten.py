"""Paints the gate and what comes with it. Everything is on black and added to the sky in the game.

python3 tools/porten.py [port slojan ringen]
port    the vortex itself, seen from above
slojan  the veil that spreads over the first chapter's sky, a little further every round
ringen  the Court's ring with its twelve lamps, far behind the worlds in chapter 2
"""
import sys
import numpy as np
from brus import *
from himmel import clouds


def port():
    n = 900
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (x - n / 2 + 0.5) / (n / 2), (y - n / 2 + 0.5) / (n / 2)
    r, a = np.hypot(x, y) + 1e-4, np.arctan2(y, x)
    lr = np.log(r + 0.03)
    ns, n2, n3 = Noise3(5), Noise3(6), Noise3(7)
    b = a + 2.7 * lr  # the further in, the more it is wound up
    w = ns((np.cos(b) * 1.3, np.sin(b) * 1.3, lr * 1.6), 1.6, 5) - 0.5
    b = b + w * 1.5
    big = n2((np.cos(b) * 1.0, np.sin(b) * 1.0, lr * 1.1), 2.2, 6, 0.56)
    thread = n3((np.cos(b) * 1.4, np.sin(b) * 1.4, lr * 1.5 + w), 4.6, 6, 0.6, ridged=True)
    arms = 0.5 + 0.5 * np.cos(2 * b + 5 * (big - 0.5))
    fall = np.exp(-((r - 0.17) / 0.36).clip(0) * 1.9) * (1 - smooth(0.72, 1.0, r))
    k = (0.12 + 0.62 * smooth(0.36, 0.78, big) * (0.45 + 0.55 * arms) + 0.72 * smooth(0.6, 0.97, thread) * (0.35 + 0.65 * big)) * fall * 1.35
    hole = smooth(0.125, 0.175, r)
    rim = np.exp(-((r - 0.172) / 0.012) ** 2) * (0.75 + 0.5 * thread) + np.exp(-((r - 0.18) / 0.045) ** 2) * 0.4
    k = np.clip((k + rim) * hole, 0, 1.3)
    hot = ramp(np.clip(k, 0, 1), [(0, (0, 0, 0)), (0.14, (34, 5, 34)), (0.36, (128, 16, 86)), (0.6, (240, 56, 134)), (0.82, (255, 158, 190)), (1, (255, 240, 240))])
    cold = ramp(np.clip(k, 0, 1), [(0, (0, 0, 0)), (0.2, (22, 8, 62)), (0.5, (96, 38, 168)), (0.8, (188, 130, 246)), (1, (250, 236, 255))])
    m = smooth(0.42, 0.66, n2((np.cos(a) * 0.8, np.sin(a) * 0.8, r), 1.5, 3))[..., None] * 0.75
    save(grain(hot * (1 - m) + cold * m, 0.6, 3), 'himmel/port.webp', 80)


def slojan():
    w, h = 1600, 900
    t, l, d = clouds(311, cells=2.0, pull=1.5, light=(0.9, -0.5), reach=130, lo=0.4, hi=0.74)
    size = lambda f: cv2.resize(f.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
    t, l, d = size(t), size(l), size(d)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x, y = x / w, y / h
    from_here = np.hypot((x - 0.8) * 1.15, y - 0.16) + (d - 0.5) * 0.5
    near = np.exp(-(np.clip(from_here, 0, None) / 0.5) ** 2)
    k = np.clip(l * 1.05, 0, 1)
    col = ramp(k, [(0, (10, 2, 12)), (0.25, (58, 8, 50)), (0.55, (158, 26, 96)), (0.8, (240, 92, 142)), (1, (255, 206, 206))])
    col = col * (t * near)[..., None] + np.array([64, 8, 46], np.float32) * (near ** 2 * 0.35)[..., None]
    save(grain(col, 0.6, 4), 'himmel/slojan.webp', 78)


def ringen():
    w, h = 2000, 1000
    s = 2
    out = np.zeros((h * s // 2, w * s // 2, 3), np.float32)
    cx, cy, rx, ry, tilt = w * 0.5, h * 0.56, w * 0.46, h * 0.3, -0.12
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = x - cx, y - cy
    u = (dx * np.cos(tilt) + dy * np.sin(tilt)) / rx
    v = (-dx * np.sin(tilt) + dy * np.cos(tilt)) / ry
    rr, a = np.hypot(u, v), np.arctan2(v, u)
    front = 0.5 + 0.5 * np.sin(a)  # the near side is heavier and clearer
    wide = 0.012 + 0.03 * front
    d = (rr - 1) / wide
    ns = Noise3(71)
    plate = ns((np.cos(a) * 9, np.sin(a) * 9, d * 0.35), 3.0, 5, 0.6)
    ribs = smooth(0.86, 0.97, np.cos(a * 180))
    band = (1 - smooth(0.82, 1.0, np.abs(d)))
    edge = np.exp(-((np.abs(d) - 0.9) / 0.12) ** 2)
    mist = 0.3 + 0.7 * smooth(0.25, 0.75, fbm(w, h, 1.8, 5, 72))
    lum = band * (0.1 + 0.2 * plate) * (1 - ribs * 0.55) + edge * 0.34 * (0.5 + 0.8 * plate)
    windows = band * (np.random.default_rng(9).random((h, w)) > 0.9935) * smooth(0.1, 0.6, front) * 0.9
    col = (lum * mist * (0.22 + 0.78 * front))[..., None] * np.array([104, 152, 190], np.float32) + blur((windows * mist).astype(np.float32), 0.7)[..., None] * np.array([420, 330, 190], np.float32)
    halo = np.exp(-np.abs(rr - 1) / 0.09) * 0.05 * mist
    col += halo[..., None] * np.array([90, 150, 210], np.float32)
    for i in range(12):  # twelve lamps, the seventh gold
        t = (i + 0.5) / 12 * 2 * np.pi + 0.13
        ux, uy = np.cos(t) * rx, np.sin(t) * ry
        px, py = cx + ux * np.cos(tilt) - uy * np.sin(tilt), cy + ux * np.sin(tilt) + uy * np.cos(tilt)
        near = 0.35 + 0.65 * (0.5 + 0.5 * np.sin(t))
        q = np.hypot(x - px, y - py)
        gold = i == 1
        c = np.array([255, 196, 96] if gold else [150, 205, 250], np.float32)
        size = (3.4 if gold else 2.5) * (0.6 + near)
        col += (np.exp(-(q / size) ** 2) * 1.3)[..., None] * np.array([255, 250, 240]) * near + ((1 / (1 + (q / (size * 2.4)) ** 2.2)) * (0.62 if gold else 0.42) * near * np.exp(-(q / 120) ** 2))[..., None] * c
    save(grain(col, 0.5, 5), 'himmel/ringen.webp', 80)


if __name__ == '__main__':
    for name in sys.argv[1:] or ['port', 'slojan', 'ringen']:
        globals()[name]()
