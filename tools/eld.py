"""Renders explosions as small volumes of fire and smoke: concept/himmel/eld.webp.

python3 tools/eld.py
Red holds the heat, green how solid it is, blue how the smoke is lit. The game mixes the colours when it loads (LR
amber, Reaper magenta, Court ice and gold, the Sower pale gold), so one set of pictures serves every side.
"""
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from brus import *

OUT, COLS, FRAMES, KINDS = 160, 10, 20, 3
DEEP = 36  # slices from front to back


def frame(job):
    kind, i = job
    t = (i / (FRAMES - 1)) ** 1.3  # more pictures early, while things happen fast
    r = np.random.default_rng(100 + kind)
    n = 128
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (x - n / 2 + 0.5) / (n / 2), (y - n / 2 + 0.5) / (n / 2)
    z = np.linspace(-0.92, 0.92, DEEP).astype(np.float32)
    X, Y, Z = np.broadcast_arrays(x[..., None], y[..., None], z[None, None])
    grown = 1 - np.exp(-5.5 * (t + 0.03))
    R = 0.13 + 0.5 * grown + 0.1 * t
    # a few lobes, so no two blasts share an outline
    d = np.full(X.shape, 9.0, np.float32)
    for j in range(5 + kind):
        a, b = r.uniform(0, 2 * np.pi), r.uniform(-1, 1)
        far = r.uniform(0.1, 0.62) * R * (0.4 + 0.75 * grown)
        size = r.uniform(0.42, 0.74) * R
        c = (np.cos(a) * np.sqrt(1 - b * b) * far, np.sin(a) * np.sqrt(1 - b * b) * far, b * far)
        q = np.sqrt((X - c[0]) ** 2 + (Y - c[1]) ** 2 + (Z - c[2]) ** 2) - size
        h = np.clip(0.5 + 0.5 * (d - q) / 0.12, 0, 1)
        d = d * (1 - h) + q * h - 0.12 * h * (1 - h)  # melts the lobes together
    k = 1.0 / (R + 0.12)
    p = (X * k + 11, Y * k + 17, Z * k + 5 + t * 0.7)
    big = np.abs(Noise3(300 + kind)(p, 1.9, 1) * 2 - 1)
    mid = np.abs(Noise3(310 + kind)(p, 4.0, 1) * 2 - 1)
    small = np.abs(Noise3(320 + kind)(p, 8.5, 1) * 2 - 1)
    tiny = Noise3(330 + kind)(p, 17, 2)
    puff = big * 0.5 + mid * 0.28 + small * 0.15 + tiny * 0.09  # cauliflower: rounded lumps, sharp folds between them
    amp = R * (0.55 + 0.5 * t)
    depth = puff * amp - d - amp * 0.36
    wear = smooth(0.22, 1.0, t)
    holes = Noise3(340 + kind)(p, 2.8, 3, 0.6)
    solid = smooth(0.0, 0.05 + 0.1 * t, depth - wear * 0.62 * holes) * (1 - 0.8 * wear)
    # the folds between the lumps stay hot the longest
    fold = 1 - smooth(0.1, 0.44, puff)
    inside = smooth(0.02, 0.3, depth)
    warm = 1.55 * np.exp(-2.7 * t)
    skin = smooth(0.03, 0.36, t) * (1 - fold) * (1 - 0.45 * inside)  # the outside darkens first, lump by lump
    heat = np.clip(warm * (0.3 + 0.35 * inside + 1.05 * fold) * (0.62 + 0.76 * tiny) - 1.05 * skin * (0.55 + 0.9 * puff) - 0.18 * smooth(0.4, 0.8, t), 0, 1.5)
    # light falls in from the upper left, a little from the front
    lit, acc = np.zeros_like(solid), np.zeros((n, n), np.float32)
    for s in range(DEEP):
        acc = cv2.warpAffine(acc, np.float32([[1, 0, 1.7], [0, 1, 2.0]]), (n, n))
        lit[..., s] = np.exp(-acc * 0.42)
        acc = acc + solid[..., s]
    out_h, out_l, clear = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32), np.ones((n, n), np.float32)
    step = 0.62
    for s in range(DEEP):
        a = 1 - np.exp(-solid[..., s] * step)
        out_h += clear * a * heat[..., s]
        out_l += clear * a * (0.16 + 0.84 * lit[..., s])
        clear *= 1 - a
    alpha = 1 - clear
    glow = blur(out_h, 5)
    fade = 1 - smooth(0.72, 1.0, t)
    edge = 1 - smooth(0.84, 0.99, np.hypot(x, y))
    big_ = lambda f: cv2.resize(np.clip(f, 0, 1).astype(np.float32), (OUT, OUT), interpolation=cv2.INTER_CUBIC)
    light = out_l / np.maximum(alpha, 1e-3)
    return np.dstack([big_(out_h * 0.8 + glow * 0.25), big_(alpha * fade * edge), big_(light)]) * 255


if __name__ == '__main__':
    jobs = [(k, i) for k in range(KINDS) for i in range(FRAMES)]
    with ProcessPoolExecutor(4) as pool:
        cells = list(pool.map(frame, jobs))
    rows = [np.concatenate(cells[i:i + COLS], 1) for i in range(0, len(cells), COLS)]
    save(np.concatenate(rows, 0), 'himmel/eld.webp', 82)
