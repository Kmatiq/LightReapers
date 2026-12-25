"""Paints the Sun: a loop of its boiling surface and the soft light around it. concept/himmel/sol.webp, corona.webp.

python3 tools/solen.py
"""
import numpy as np
from brus import *

N, COLS, ROWS = 250, 8, 4  # 32 frames of 250 px


class Noise4:
    """Noise in three directions of space and around a circle of time, so the last frame flows into the first."""
    def __init__(self, seed, steps):
        self.g = np.random.default_rng(seed).random((steps, 24, 24, 24)).astype(np.float32)
        self.steps = steps

    def __call__(self, p, t, freq, shift=0):
        s, n = self.steps, 24
        q = [np.mod(c * freq + 100 + shift, n) for c in p]
        i = [np.floor(c).astype(int) for c in q]
        f = [c - k for c, k in zip(q, i)]
        f = [c * c * (3 - 2 * c) for c in f]
        i0, i1 = [k % n for k in i], [(k + 1) % n for k in i]
        tt = t * s
        a, b = int(tt) % s, (int(tt) + 1) % s
        w = tt - int(tt)
        w = w * w * (3 - 2 * w)
        g = self.g[a] * (1 - w) + self.g[b] * w

        def mix(z):
            x = lambda yy: g[i0[0], yy, z] * (1 - f[0]) + g[i1[0], yy, z] * f[0]
            return x(i0[1]) * (1 - f[1]) + x(i1[1]) * f[1]
        return mix(i0[2]) * (1 - f[2]) + mix(i1[2]) * f[2]


def surface():
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    x, y = (x - N / 2 + 0.5) / (N / 2 - 2), (y - N / 2 + 0.5) / (N / 2 - 2)
    r = np.hypot(x, y)
    z = np.sqrt(np.clip(1 - r * r, 0, 1))
    slow, mid, fast = Noise4(3, 5), Noise4(5, 8), Noise4(7, 13)
    sheet = np.zeros((N * ROWS, N * COLS, 4), np.float32)
    for k in range(COLS * ROWS):
        t = k / (COLS * ROWS)
        a = np.sin(t * 2 * np.pi) * 0.05  # it sways a little instead of turning, so the loop closes
        p = (x * np.cos(a) + z * np.sin(a), y, z * np.cos(a) - x * np.sin(a))
        w = [slow(p, t, 2.2, 7 * j) - 0.5 for j in range(3)]
        q = [c + d * 0.55 for c, d in zip(p, w)]
        w = [mid(q, t, 5, 5 * j) - 0.5 for j in range(3)]
        q = [c + d * 0.2 for c, d in zip(q, w)]
        big = slow(q, t, 2.6, 3)
        fil = 1 - np.abs(mid(q, t, 5.4, 11) * 2 - 1)
        fine = 1 - np.abs(fast(q, t, 13, 2) * 2 - 1)
        grain_ = fast(q, t, 26, 9)
        k_ = 0.2 + 0.36 * big + 0.34 * fil ** 2.2 + 0.2 * fine ** 2 * (0.4 + big) + 0.12 * (grain_ - 0.5)
        dark = smooth(0.62, 0.74, mid(p, t, 2.4, 19)) * np.exp(-((np.abs(p[1]) - 0.36) / 0.2) ** 2)
        k_ = k_ * (1 - 0.5 * dark)
        lit = k_ * (0.62 + 0.38 * z ** 0.7) + 0.06
        col = ramp(np.clip(lit * 1.12, 0, 1), [(0, (72, 12, 2)), (0.24, (164, 44, 6)), (0.44, (236, 104, 20)), (0.62, (255, 170, 58)), (0.8, (255, 224, 134)), (1, (255, 250, 220))])
        rim = smooth(0.8, 1.0, r)[..., None]
        col = col * (1 - rim * 0.45) + np.array([255, 120, 34]) * rim * 0.45
        gy, gx = divmod(k, COLS)
        sheet[gy * N:(gy + 1) * N, gx * N:(gx + 1) * N] = np.dstack([col, np.clip((1 - r) * (N / 2 - 2) + 0.5, 0, 1) * 255])
    save(sheet, 'himmel/sol.webp', 80)


def corona():
    """Streamers reaching out from the Sun. Drawn twice at different angles, turning slowly against each other."""
    n = 1024
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (x - n / 2 + 0.5) / (n / 2), (y - n / 2 + 0.5) / (n / 2)
    r, a = np.hypot(x, y), np.arctan2(y, x)
    R = 0.235  # the edge of the Sun inside this picture
    out = np.clip((r - R) / (1 - R), 0, 1)
    ns = Noise3(31)
    bend = ns((np.cos(a) * 1.2, np.sin(a) * 1.2, r * 2.2), 1.0, 4) - 0.5
    b = a + bend * 0.7
    ray = ns((np.cos(b), np.sin(b), r * 0.5), 4.2, 6, 0.6)
    fine = ns((np.cos(b) * 3, np.sin(b) * 3, r * 0.9), 4.0, 6, 0.62)
    wide = ns((np.cos(b) * 0.6, np.sin(b) * 0.6, 4 + r * 0.3), 2.0, 3)
    reach = 0.1 + 0.34 * smooth(0.35, 0.7, wide)
    stream = np.exp(-out / reach) * (0.25 + 1.1 * smooth(0.38, 0.75, ray) * (0.5 + fine))
    ring = np.exp(-np.abs(r - R) / 0.02) * 0.65 + np.exp(-out / 0.06) * 0.5
    k = (stream * 0.8 + ring) * (1 - smooth(0.72, 1.0, r)) * smooth(R - 0.03, R + 0.004, r)
    k = np.clip(k, 0, 1.4)
    col = ramp(np.clip(k, 0, 1), [(0, (0, 0, 0)), (0.12, (44, 16, 5)), (0.35, (150, 66, 20)), (0.65, (244, 158, 66)), (1, (255, 236, 184))])
    save(grain(col, 0.6, 3), 'himmel/corona.webp', 78)


if __name__ == '__main__':
    surface()
    corona()
