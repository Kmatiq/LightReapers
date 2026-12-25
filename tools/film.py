"""Paints the opening films of chapters 2 and 3, and the last picture of chapter 1.

python3 tools/film.py <name> [width]      a small width (800) gives a quick draft
  lamps c1_9 | ring c2_1 | outpost c2_3 | ranks c2_4 | bench c2_5 | vael c2_7 | lagos c3_1 | boat c3_3 | lantern c3_4
The files land in concept/intro, or in TO (a path that ends with a slash). ring, lagos and lantern show Earth, so they need LAND and TOWNS, the same map data as
tools/titel.py. Earth takes minutes and is kept in the folder TMP_EARTH (/tmp) for the next try.
The scenes are small 3D models walked through ray by ray, then gone over with a brush filter so they sit next to the painted intro.
"""
import os
import subprocess
import sys
import cv2
import numpy as np
from PIL import Image
from brus import *

NAME = sys.argv[1]
W = int(sys.argv[2]) if len(sys.argv) > 2 else 1600
H = W * 9 // 16
K = W / 1600  # everything measured in pixels is written for the full size
F32 = np.float32


def V(*v):
    return np.array(v, F32)


def norm(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


# ---------- camera and rays ----------
class Cam:
    def __init__(self, pos, look, fov=50, roll=0.0):
        self.o, f = V(*pos), norm(V(*look) - V(*pos))
        r = norm(np.cross(V(0, 1, 0), f))
        u = np.cross(f, r)
        c, s = np.cos(np.radians(roll)), np.sin(np.radians(roll))
        self.f, self.r, self.u, self.t = f, r * c + u * s, u * c - r * s, np.tan(np.radians(fov / 2))
        x, y = np.meshgrid((np.arange(W) + 0.5 - W / 2) / (W / 2) * self.t, (H / 2 - np.arange(H) - 0.5) / (W / 2) * self.t)
        self.d = norm(self.f + x[..., None] * self.r + y[..., None] * self.u).astype(F32)

    def at(self, p):
        """Where points land in the picture, and how far in front of us they are."""
        q = np.asarray(p, F32) - self.o
        z = q @ self.f
        k = W / 2 / self.t / np.maximum(z, 1e-6)
        return W / 2 + q @ self.r * k, H / 2 - q @ self.u * k, z


def march(o, d, f, near, far, steps=130, eps=0.0007, slack=0.92):
    """Walks every ray until it meets something; inf where it meets nothing."""
    d = d.reshape(-1, 3)
    o = np.broadcast_to(o, d.shape)
    t, out, i = np.full(len(d), near, F32), np.full(len(d), np.inf, F32), np.arange(len(d))
    for _ in range(steps):
        s = f(o[i] + d[i] * t[i, None])
        hit = s < eps * t[i]
        out[i[hit]] = t[i[hit]]
        t[i] += s * slack
        i = i[~hit & (t[i] < far)]
        if not len(i):
            break
    return out


def normal(p, f, e=0.01):
    k = np.array([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1]], F32)
    return norm(sum(q * f(p + q * e)[:, None] for q in k))


def occl(p, n, f, size=1.0):
    """Darkens corners and creases."""
    o = np.zeros(len(p), F32)
    for i in range(1, 5):
        h = size * 0.12 * i
        o += np.maximum(h - f(p + n * h), 0) / (1.55 ** i) / h
    return np.clip(1 - 0.62 * o, 0, 1)


def shade(p, l, f, far=60.0, soft=9.0, start=0.08, steps=44):
    """How much light reaches each point from direction l."""
    res, t, i = np.ones(len(p), F32), np.full(len(p), start, F32), np.arange(len(p))
    l = np.broadcast_to(l, p.shape)
    for _ in range(steps):
        s = f(p[i] + l[i] * t[i, None])
        res[i] = np.minimum(res[i], np.clip(soft * s / t[i], 0, 1))
        t[i] += np.clip(s, 0.03, 3.0)
        i = i[(res[i] > 0.01) & (t[i] < far)]
        if not len(i):
            break
    return res


# ---------- shapes ----------
def ln(v):
    return np.sqrt((v * v).sum(-1))


def box(p, b, r=0.0):
    q = np.abs(p) - (V(*b) - r)
    return ln(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def rod(p, a, b, r):
    a, b = V(*a), V(*b)
    q, e = p - a, b - a
    h = np.clip(q @ e / (e @ e), 0, 1)
    return ln(q - e * h[:, None]) - r


def tube(p, r, h, wall=None):
    """Upright cylinder; hollow with a wall."""
    d = np.hypot(p[:, 0], p[:, 2]) - r
    d = np.abs(d) - wall if wall else d
    e = np.abs(p[:, 1]) - h
    return np.minimum(np.maximum(d, e), 0) + np.hypot(np.maximum(d, 0), np.maximum(e, 0))


def hexa(p, r, h):
    """Six-sided column standing up."""
    x, z = np.abs(p[:, 0]), np.abs(p[:, 2])
    return np.maximum(np.maximum(x * 0.8660254 + z * 0.5, z) - r, np.abs(p[:, 1]) - h)


def turn(p, deg, axis=1):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    q = p.copy()
    i, j = ((1, 2), (2, 0), (0, 1))[axis]
    q[:, i], q[:, j] = p[:, i] * c + p[:, j] * s, p[:, j] * c - p[:, i] * s
    return q


# ---------- paint ----------
def brush(img, r=4, sharp=7.0):
    """Eight-way Kuwahara filter: flat strokes that follow the shapes and keep the edges."""
    r = max(2, int(round(r * K)))
    n = 2 * r + 1
    y, x = np.mgrid[-r:r + 1, -r:r + 1].astype(F32)
    ang, dist = np.arctan2(y, x), np.hypot(x, y)
    img = img.astype(F32)
    lum = img @ V(0.35, 0.5, 0.15)
    num, den = np.zeros_like(img), np.zeros(img.shape[:2], F32)
    for k in range(8):
        a = (ang - k * np.pi / 4 + np.pi) % (2 * np.pi) - np.pi
        w = np.exp(-(a / 0.42) ** 2) * (dist <= r + 0.3) * np.exp(-(dist / (r * 0.75)) ** 2)
        w[r, r] = 1
        w /= w.sum()
        m, l, l2 = (cv2.filter2D(q, -1, w, borderType=cv2.BORDER_REFLECT) for q in (img, lum, lum * lum))
        g = 1 / (1 + (np.maximum(l2 - l * l, 0) * 0.09) ** (sharp / 4))
        num += m * g[..., None]
        den += g
    return num / den[..., None]


def bloom(light, sizes=((2, 1.0), (7, 0.7), (22, 0.5), (70, 0.35))):
    return sum(blur(light, s * K) * a for s, a in sizes)


def dots(cam, pts, col, size, power=1.0, soft=1.0):
    """Lamps far away: each a small round spot whose size follows the distance."""
    x, y, z = cam.at(pts)
    out = np.zeros((H, W, 3), F32)
    col, size, power = np.broadcast_to(col, (len(x), 3)), np.broadcast_to(size, len(x)), np.broadcast_to(power, len(x))
    for i in np.argsort(-z):
        if z[i] < 0.01:
            continue
        r = max(size[i] * W / 2 / cam.t / z[i], 0.55)
        amp = power[i] * min(1.0, (size[i] * W / 2 / cam.t / z[i] / 0.55) ** 2)
        b = int(r * 3 * soft + 2)
        cx, cy = int(x[i]), int(y[i])
        x0, x1, y0, y1 = max(cx - b, 0), min(cx + b + 1, W), max(cy - b, 0), min(cy + b + 1, H)
        if x0 >= x1 or y0 >= y1:
            continue
        gy, gx = np.mgrid[y0:y1, x0:x1]
        g = np.exp(-(((gx + 0.5 - x[i]) ** 2 + (gy + 0.5 - y[i]) ** 2) / (r * soft) ** 2))
        out[y0:y1, x0:x1] += (g * amp)[..., None] * col[i]
    return out


def sky(name='sky2', gain=0.6, seed=5, count=2600, flip=False, at=(0.5, 0.5), zoom=1.25):
    """The game's own sky, darker, with fresh stars."""
    im = np.array(Image.open(os.path.join(ROOT, f'himmel/{name}.webp')).convert('RGB')).astype(F32)
    h, w = im.shape[:2]
    cw, ch = int(w / zoom), int(w / zoom * 9 / 16)
    x0, y0 = int((w - cw) * at[0]), int((h - ch) * at[1])
    im = cv2.resize(im[y0:y0 + ch, x0:x0 + cw], (W, H), interpolation=cv2.INTER_AREA if cw > W else cv2.INTER_CUBIC)
    im = im[:, ::-1] if flip else im
    r = np.random.default_rng(seed)
    st, k = np.zeros((H, W, 3), F32), int(count * max(K * K, 0.4))
    lum = 20 + 330 * r.random(k) ** 9
    tint = np.where(r.random((k, 1)) < 0.3, (0.7, 0.88, 1.0), (1.0, 0.97, 0.92))
    np.add.at(st, (r.integers(0, H, k), r.integers(0, W, k)), tint * lum[:, None])
    return np.clip(im - 5, 0, 255) * gain, st * 0.7 + blur(st, 0.9) * 1.5 + blur(st, 4) * 4


def finish(img, name, lights=None, r=4, warm=1.0, seed=3, vig=0.34, q=86):
    """Brush, lamps on top, vignette, a film curve and a little grain."""
    img = brush(np.clip(img, 0, 400), r)
    if lights is not None:
        img = img + lights
    x, y = np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H))
    img = img * (1 - vig * smooth(0.55, 1.5, np.hypot(x, y * 0.9)))[..., None]
    x = np.maximum(img, 0) / 255
    img = 255 * (x * (1.0 + x * 0.12)) / (1 + x * 0.42) * 1.24
    save(grain(img, 1.5, seed), os.environ.get('TO', 'intro/') + name + '.webp', q)


# ---------- the pictures ----------
def lamps():
    """The same bench before anyone has been called: nothing but the twelve lamps."""
    bench(True)


def bench(dark=False):
    """Twelve judges as tall as towers, a lamp for a face, and one small ship on the floor."""
    cam = Cam((0, 3.4, -36), (0, 10.4, 6), 62)
    ang = np.radians(np.linspace(-79, 79, 12))
    R0 = 25.0
    seats = np.stack([np.sin(ang) * R0, np.zeros(12), np.cos(ang) * R0 - 3], -1).astype(F32)

    def judge(p):
        """One figure, facing -z: robe, shoulders and a pointed hood with a hollow for the lamp."""
        y = p[:, 1]
        a = np.arctan2(p[:, 0], p[:, 2])
        k = np.clip(y / 15.5, 0, 1)
        fold = np.cos(a * 15 + np.sin(y * 0.35) * 0.6) * 0.09 * (1.15 - k)
        rad = 2.5 - 1.05 * k ** 0.8 + fold
        body = np.maximum(np.hypot(p[:, 0], p[:, 2] * 1.35) - rad, y - 15.6) * 0.8
        q = p - V(0, 14.9, 0)
        sh = (ln(q / V(1.95, 1.35, 1.2)) - 1) * 1.2
        d = smin(body, sh, 0.9)
        q = p - V(0, 17.6, 0)
        hood = (ln(q / V(1.12, 1.55, 1.2)) - 1) * 1.12
        tip = np.maximum(np.maximum(np.hypot(p[:, 0], p[:, 2]) - np.clip(21.2 - y, 0, 9) * 0.31, 17.6 - y), y - 21.1) * 0.9
        d = smin(d, smin(hood, tip, 0.35), 0.45)
        return np.maximum(d, -hollow(p))

    def hollow(p):
        """Where the face should be: tall and narrow, like a flame."""
        return (ln((p - V(0, 17.5, -0.95)) / V(0.56, 1.12, 0.75)) - 1) * 0.56

    def seat(p):
        a = np.arctan2(p[:, 0], p[:, 2] + 3)
        i = np.clip(np.round((a - ang[0]) / (ang[1] - ang[0])), 0, 11).astype(int)
        q = p - seats[i]
        c, s = np.cos(ang[i]), np.sin(ang[i])
        return np.stack([q[:, 0] * c - q[:, 2] * s, q[:, 1], q[:, 0] * s + q[:, 2] * c], -1), i

    def figures(p):
        return judge(seat(p)[0])

    def walls(p):
        """The curved bench in front of them, with a ledge and steps down to the floor."""
        r = np.hypot(p[:, 0], p[:, 2] + 3)
        d = np.full(len(p), 1e9, F32)
        for r0, h, w in ((R0 - 3.0, 7.2, 0.7), (R0 - 3.9, 6.4, 0.35), (R0 - 5.6, 3.1, 1.6), (R0 - 8.2, 1.9, 1.4), (R0 - 10.4, 0.9, 1.2)):
            e, g = np.abs(r - r0) - w, p[:, 1] - h
            d = np.minimum(d, np.minimum(np.maximum(e, g), 0) + np.hypot(np.maximum(e, 0), np.maximum(g, 0)))
        a = np.arctan2(p[:, 0], p[:, 2] + 3)
        step = (ang[1] - ang[0]) / 3
        u = (a / step - np.round(a / step)) * step * r
        ribs = np.maximum(np.maximum(np.abs(u) - 0.16, np.abs(r - (R0 - 4.25)) - 0.35), p[:, 1] - 6.9)
        return np.maximum(np.minimum(d, ribs), -p[:, 2] - 10.5)

    def scene(p):
        return np.minimum(np.minimum(figures(p), walls(p)), p[:, 1])

    back, t0 = V(0, 11, 34), march(cam.o, cam.d, scene, 4, 90)
    glowc, gold = V(96, 176, 226) * (0.05 if dark else 1.0), V(255, 190, 88) * (0.12 if dark else 1.0)
    # the lamps in the hoods follow the docket: some dark, one gold, one too bright
    lamp = np.array([0.0, 0.75, 0.75, 0.07, 0.75, 0.5, 1.1, 0.28, 0.0, 0.36, 1.9, 0.0], F32)
    tint = np.stack([V(255, 178, 70) if i == 6 else V(190, 226, 255) for i in range(12)])

    def light(o, d, t):
        """Colour of what each ray met, fog included."""
        n = len(d)
        col, em, hit = np.zeros((n, 3), F32), np.zeros((n, 3), F32), np.isfinite(t)
        p = o[hit] + d[hit] * t[hit, None]
        nn = normal(p, scene, 0.02)
        ao = occl(p, nn, scene, 5.0)
        lb = norm(back - p)
        rim = np.clip((nn * lb).sum(-1), 0, 1) * shade(p, lb, scene, 40, 7)
        edge = (1 - np.clip(-(nn * d[hit]).sum(-1), 0, 1)) ** 3
        top = np.clip(nn[:, 1] * 0.5 + 0.5, 0, 1)
        r = np.hypot(p[:, 0], p[:, 2] + 3)
        stone = fbm_at(p)
        c = (V(7, 12, 17) * (0.3 + 0.9 * top[:, None]) + glowc * (0.6 * rim + 0.26 * edge * (0.3 + 0.7 * top))[:, None]) * ao[:, None] * (0.62 + 0.76 * stone[:, None])
        # gold inlay on the ledges, a thin line of cold light under each
        lines = sum(np.exp(-(((p[:, 1] - h) / 0.075) ** 2)) for h in (6.05, 2.8, 1.62, 0.66)) * (r > 10) * (r < 23.2)
        c += gold * (0.34 * lines * (0.35 + 0.65 * ao))[:, None]
        q, i = seat(p)
        face = (np.abs(hollow(q)) < 0.05) & (q[:, 1] > 15.5)
        near = np.exp(-(ln(q - V(0, 17.0, -1.6)) / 1.7) ** 2) * (q[:, 1] > 12)  # the lamp also falls on the folds below it
        c += tint[i] * (near * lamp[i] * 0.34 * np.clip(-nn[:, 2] * 0.4 + 0.6, 0, 1))[:, None]
        c = c * (1 - 0.9 * face[:, None])
        col[hit] = c
        em[hit] = tint[i] * (lamp[i] * face * (0.35 + 0.8 * np.exp(-((q[:, 1] - 17.2) / 0.62) ** 2)))[:, None] * 1.15
        return col, p, hit, em

    def fbm_at(p):
        q = p * V(0.55, 0.13, 0.55)
        return N3((q[:, 0], q[:, 1], q[:, 2]), 0.5, 5, 0.6)
    N3 = Noise3(41)
    o = np.broadcast_to(cam.o, (H * W, 3))
    d = cam.d.reshape(-1, 3)
    col, p, hit, em = light(o, d, t0)
    floor = np.zeros(H * W, bool)
    floor[hit] = p[:, 1] < 0.03
    # the seal in the floor: rings and twelve spokes, and the polished stone that mirrors the judges
    q = o[floor] + d[floor] * t0[floor, None]
    r, a = np.hypot(q[:, 0], q[:, 2] + 3), np.arctan2(q[:, 0], q[:, 2] + 3)
    ink = sum(np.exp(-((r - v) / w) ** 2) for v, w in ((3.2, 0.07), (3.6, 0.05), (7.4, 0.09), (8.1, 0.05), (12.2, 0.1)))
    sp = (a / (np.pi / 6) - np.round(a / (np.pi / 6))) * (np.pi / 6) * r
    ink += np.exp(-(sp / 0.06) ** 2) * (r > 3.6) * (r < 7.4)
    dr = d[floor] * V(1, -1, 1)
    wob = (fbm_at(q * V(3, 1, 9)) - 0.5) * 0.05
    dr = norm(dr + np.stack([wob, np.zeros_like(wob), np.zeros_like(wob)], -1))
    tr = march(q + V(0, 0.03, 0), dr, scene, 0.3, 80, 90)
    mirror, _, _, em2 = light(q, dr, tr)
    mirror += em2 * 1.6
    tr = np.where(np.isfinite(tr), tr, 80)
    fr = 0.16 + 0.6 * (1 - np.clip(-d[floor, 1], 0, 1)) ** 6
    col[floor] = col[floor] * 0.75 + mirror * fr[:, None] + gold * (0.30 * np.clip(ink, 0, 1.3) * np.exp(-r / 24))[:, None]
    # fog lit from behind, thicker near the light
    t = np.where(np.isfinite(t0), t0, 95)
    toward = np.clip(d @ norm(back - cam.o), 0, 1)
    air = (1 - np.exp(-t / 70)) * (0.03 + 1.05 * toward ** 44 + 0.36 * toward ** 11)
    img = (col * np.exp(-t / 170)[:, None] + glowc * air[:, None] * 0.8).reshape(H, W, 3)
    # beams: the open sky between the figures, smeared outwards from the lamp behind them
    bx, by, _ = cam.at(back[None])
    gap = (~np.isfinite(t0)).reshape(H, W).astype(F32) * (toward.reshape(H, W) ** 9)
    beam, amp = np.zeros_like(gap), 1.0
    for i in range(26):
        s = 1 + 0.055 * i
        beam += cv2.warpAffine(gap, np.array([[s, 0, bx[0] * (1 - s)], [0, s, by[0] * (1 - s)]], np.float64), (W, H), flags=cv2.INTER_LINEAR) * amp
        amp *= 0.92
    img += glowc * (blur(beam, 2 * K) / 11)[..., None] * 0.5
    lights = bloom(em.reshape(H, W, 3), ((0.7, 1.0), (4, 0.55), (13, 0.6), (44, 0.7), (110, 0.35)))
    if dark:
        finish(img, 'c1_9', lights, 4, vig=0.5)
        return
    img, lights = small_ship(cam, V(0, 4.3, -20.5), 0.72, img, lights, floor.reshape(H, W))
    finish(img, 'c2_5', lights, 4)


def vael():
    """One judge, close. The hood, the black mask and the crack are the owner's portrait; the spark is us."""
    base, stars = sky('sky2', 0.40, 33, 2200, at=(0.25, 0.55), zoom=1.5)
    img = base * V(0.95, 0.75, 1.3) + stars * 0.8
    cam = Cam((0, -0.30, -7.4), (0, -0.02, 0), 44)
    at, us = V(0.92, 0.02, 0), V(-1.42, -0.20, -1.5)

    def into(p):
        return turn(turn(turn(p - at, 23, 1), 9, 0), 6, 2)

    def face(q):
        k = np.clip(0.5 - q[:, 1] * 0.55, 0, 1)
        s = 1 - 0.36 * k ** 1.6
        jaw = 0.018 * np.exp(-((np.abs(q[:, 0]) - 0.40 * s) / 0.05) ** 2) * (q[:, 1] < 0.25)
        return (ln(np.stack([q[:, 0] / (0.58 * s), (q[:, 1] - 0.04) / 0.90, (q[:, 2] + 0.16) / 0.64], -1)) - 1) * 0.5 - jaw

    def skin(q):
        """The outside of the hood, and the shape that is cut out of it for the face."""
        a, y = np.arctan2(q[:, 0], -q[:, 2]), q[:, 1]
        fold = 0.030 * np.sin(a * 9 + y * 3.0 + 1.6 * np.sin(y * 2.3)) * smooth(0.7, -0.7, y) + 0.012 * np.sin(y * 7 + a * 5)
        top = (ln((q - V(0, 0.14, 0.14)) / V(0.93, 1.24, 1.0)) - 1) * 0.93
        drape = np.maximum(np.hypot(q[:, 0] * 0.80, q[:, 2] - 0.20) - (0.78 + 0.40 * np.clip(-y - 0.05, 0, 2) ** 1.4), y - 0.1) * 0.8
        wide = 0.70 - 0.30 * np.clip(y - 0.15, 0, 1) ** 1.2 + 0.02 * np.sin(y * 5.1 + 0.6 * np.sign(q[:, 0]))
        gap = (ln(np.stack([q[:, 0] / wide, (y + 0.95) / 1.98, (q[:, 2] + 0.98) / 1.02], -1)) - 1) * 0.58
        return smin(top, drape, 0.35) - fold, gap

    def hood(q):
        d, gap = skin(q)
        return np.maximum(np.maximum(np.abs(d + 0.05) - 0.05, -gap), -q[:, 1] - 2.6) * 0.72

    def hem(q):
        d, gap = skin(q)
        return np.minimum(np.hypot(gap, d + 0.012) - 0.017, np.hypot(gap - 0.085 - 0.016 * np.abs((q[:, 1] * 5.5 - np.round(q[:, 1] * 5.5)) * 4 - 0.0), d - 0.004) - 0.007) * 0.66

    def robe(q):
        chest = (ln((q - V(0, -1.72, -0.30)) / V(0.74, 0.62, 0.46)) - 1) * 0.46
        ridge = np.abs(np.abs(q[:, 0]) * 0.8 + q[:, 1] + 1.62)
        chest = chest - 0.022 * np.exp(-(ridge / 0.045) ** 2) - 0.022 * np.exp(-((ridge - 0.26) / 0.03) ** 2)
        return smin((ln((q - V(0, -2.30, 0.30)) / V(2.15, 1.12, 0.98)) - 1) * 0.98, chest, 0.12) * 0.8

    def neck(q):
        r, y = np.hypot(q[:, 0], q[:, 2] - 0.06), q[:, 1]
        return np.maximum(r - 0.31 - 0.02 * np.sin(y * 46), np.abs(y + 0.95) - 0.5) * 0.8

    def collar(q):
        r, y = np.hypot(q[:, 0], (q[:, 2] - 0.08) * 1.05), q[:, 1] + 0.16 * q[:, 2]
        d = np.hypot(np.abs(r - 0.52) - 0.02, y + 1.02) - 0.075
        d = np.minimum(d, np.hypot(r - 0.68, y + 1.20) - 0.085)
        return d
    parts = (hood, hem, robe, neck, collar, face)

    def scene(p):
        q = into(p)
        return np.min([f(q) for f in parts], 0)
    # the crack: a few broken lines on the mask, thickest in the middle
    r = np.random.default_rng(11)
    lines = []

    def crack(x, y, deg, n, w):
        for _ in range(n):
            deg2 = deg + r.normal(0, 26)
            s = 0.028 + 0.045 * r.random()
            x2, y2 = x + np.cos(np.radians(deg2)) * s, y + np.sin(np.radians(deg2)) * s
            lines.append((x, y, x2, y2, w))
            if w > 0.45 and r.random() < 0.5:
                crack(x2, y2, deg2 + r.choice([-1, 1]) * r.uniform(35, 70), 3, w * 0.5)
            x, y, w = x2, y2, w * 0.86
    for deg, n in ((128, 5), (-50, 5), (72, 4), (-112, 5), (8, 2)):
        crack(0.16, 0.22, deg, n, 1.0)
    ss = 2 if W > 1000 else 1
    yy, xx = np.mgrid[0:H * ss, 0:W * ss]
    d = norm(cam.f + ((xx + 0.5) / ss - W / 2)[..., None] / (W / 2) * cam.t * cam.r + (H / 2 - (yy + 0.5) / ss)[..., None] / (W / 2) * cam.t * cam.u).astype(F32).reshape(-1, 3)
    t = march(cam.o, d, scene, 4.0, 11.0, 120, 0.0005, 0.85)
    hit = np.isfinite(t)
    p, v = cam.o + d[hit] * t[hit, None], d[hit]
    q = into(p)
    n, ao = normal(p, scene, 0.006), occl(p, normal(p, scene, 0.03), scene, 0.7)
    kind = np.argmin([f(q) for f in parts], 0)
    weave = CORE((q[:, 0], q[:, 1], q[:, 2]), 1.6, 5, 0.6)
    metal, mask = (kind == 1) | (kind == 4), kind == 5
    # gold thread down the robe, like on the portrait
    seam = np.exp(-((np.abs(np.abs(q[:, 0]) - 0.50 + 0.16 * (q[:, 1] + 1.4)) / 0.022) ** 2)) * (kind == 2) + np.exp(-((np.abs(np.abs(q[:, 0]) - 1.22 - 0.1 * q[:, 1]) / 0.02) ** 2)) * (kind == 2)
    ridge = np.abs(np.abs(q[:, 0]) * 0.8 + q[:, 1] + 1.62)
    seam = np.maximum(seam, (np.exp(-(ridge / 0.045) ** 2) + np.exp(-((ridge - 0.26) / 0.03) ** 2)) * (kind == 2) * (np.abs(q[:, 0]) < 0.72) * (q[:, 2] < -0.2))
    tone = np.where(metal[:, None], V(196, 146, 66), V(64, 56, 54)) * (0.55 + 0.8 * weave)[:, None]
    tone = tone * (1 - seam[:, None]) + V(196, 146, 66) * seam[:, None]
    tone[kind == 3] = V(20, 21, 26)
    edge = (1 - np.clip(-(n * v).sum(-1), 0, 1)) ** 3
    back = norm(V(0.75, 0.42, 0.62))
    cool = norm(V(-0.35, 0.80, -0.55))
    ship = us - p
    far_ = ln(ship)
    ship = ship / far_[:, None]
    fire = np.clip((n * ship).sum(-1), 0, 1) / (0.6 + far_ ** 2 * 0.55)
    heart = at + V(-0.16, 0.20, -0.62) - p
    hd = ln(heart)
    violet = np.clip((n * heart).sum(-1) / hd, 0, 1) / (0.35 + hd ** 2 * 2.2) * (kind < 2)
    c = tone * (V(0.34, 0.42, 0.62) * (np.clip(n @ cool, 0, 1) * shade(p, cool, scene, 5, 9, 0.05) * 0.62)[:, None]
                + V(0.70, 0.40, 1.25) * (np.clip(n @ back + 0.15, 0, 1) * (0.35 + 1.9 * edge))[:, None]
                + V(1.9, 1.05, 0.42) * (fire * 1.25)[:, None] + V(0.62, 0.42, 1.1) * (violet * 0.30)[:, None] + 0.05) * (0.25 + 0.75 * ao)[:, None]
    # polished metal and the black mask reflect the sky, and the ship
    ref = v - 2 * (v * n).sum(-1, keepdims=True) * n
    open_ = shade(p, ref, lambda a: hood(into(a)), 2.4, 10, 0.05)

    def world(a):
        s = V(12, 17, 32) * (0.5 + 0.5 * np.clip(a[:, 1:2], -1, 1)) + V(84, 48, 150) * (np.exp(-((a[:, 0:1] - 0.55) / 0.42) ** 2) * np.exp(-((a[:, 1:2] - 0.15) / 0.5) ** 2) * 0.55)
        for b, w, g in (((-0.30, 0.90, -0.42), 0.020, 300), ((-0.86, 0.30, -0.35), 0.030, 120), ((0.90, 0.20, 0.10), 0.060, 130), ((-0.10, -0.55, -0.80), 0.05, 26)):
            s = s + V(176, 206, 255) * (np.exp((a @ norm(V(*b)) - 1) / w) * g / 255)[:, None]
        k = (a * ship).sum(-1) - 1
        return s + V(255, 176, 88) * (np.exp(k / 0.0016) * 3.4 + np.exp(k / 0.03) * 0.28)[:, None]
    shine = world(ref) * (0.25 + 0.75 * open_)[:, None]
    fr = 0.75 + 0.6 * edge
    c += tone / 255 * shine * (metal * 1.7 + (kind == 2) * (0.35 + 1.2 * seam))[:, None]
    c = np.where(mask[:, None], V(3, 4, 7) + shine * fr[:, None] + (V(52, 74, 128) * np.clip(-n[:, 0:1], 0, 1) + V(84, 48, 150) * np.clip(n[:, 0:1], 0, 1)) * edge[:, None] * 0.9, c)
    k = np.clip(0.5 - q[:, 1] * 0.55, 0, 1)
    fx, fy = q[:, 0] / (1 - 0.36 * k ** 1.6), q[:, 1]
    glow_, core_ = np.zeros(len(q), F32), np.zeros(len(q), F32)
    for x1, y1, x2, y2, w in lines:
        ux, uy = x2 - x1, y2 - y1
        s = np.clip(((fx - x1) * ux + (fy - y1) * uy) / (ux * ux + uy * uy), 0, 1)
        e = np.hypot(fx - x1 - ux * s, fy - y1 - uy * s)
        core_ = np.maximum(core_, np.exp(-(e / (0.0025 + 0.0065 * w)) ** 2) * (0.4 + 0.6 * w))
        glow_ = np.maximum(glow_, np.exp(-e / (0.04 * w + 0.01)) * w ** 1.5)
    em = (V(214, 190, 255) * core_[:, None] * 1.5 + V(132, 84, 236) * glow_[:, None] * 0.42) * mask[:, None]
    A, B, C = np.zeros(len(d), F32), np.zeros((len(d), 3), F32), np.zeros((len(d), 3), F32)
    A[hit], B[hit], C[hit] = 1, c, em
    sh = lambda m: cv2.resize(m.reshape(H * ss, W * ss, -1), (W, H), interpolation=cv2.INTER_AREA).reshape(H, W, -1)
    img = img * (1 - sh(A)) + sh(B)
    lights = bloom(sh(C), ((0.7, 1.0), (4, 0.6), (15, 0.6), (50, 0.5)))
    img, lights = small_ship(cam, us, 0.155, img, lights, np.zeros((H, W), F32))
    finish(img, 'c2_7', lights, 3, vig=0.42)


def small_ship(cam, at, size, img, lights, floor):
    """The Sunsmith from behind: a dark dart with two burning engines."""
    def ship(p):
        p = p / size
        body = (ln((p - V(0, 0.02, 0)) / V(0.2, 0.17, 1.25)) - 1) * 0.17
        cab = (ln((p - V(0, 0.16, 0.25)) / V(0.11, 0.12, 0.38)) - 1) * 0.11
        x, z = np.abs(p[:, 0]), p[:, 2]
        wing = np.maximum(np.maximum(np.abs(p[:, 1] + 0.03 - x * 0.05) - 0.035, x - 1.15), np.maximum(z + x * 0.72 - 0.42, -z - 0.86 + x * 0.12)) * 0.7
        fin = np.maximum(np.maximum(np.abs(x - 0.62 - (p[:, 1]) * 0.35) - 0.03, np.abs(p[:, 1] - 0.2) - 0.24), np.maximum(z + p[:, 1] * 1.1 + 0.28, -z - 0.86)) * 0.7
        q = np.stack([x - 0.34, p[:, 1] - 0.0, z + 0.72], -1)
        eng = np.maximum(np.hypot(q[:, 0], q[:, 1]) - 0.135, np.abs(q[:, 2]) - 0.34)
        return np.minimum(np.minimum(np.minimum(body, cab), np.minimum(wing, fin)), eng) * size
    x, y, z = cam.at(at[None])
    r = int(1.7 * size * W / 2 / cam.t / z[0])
    x0, x1, y0, y1 = max(int(x[0]) - r, 0), min(int(x[0]) + r, W), max(int(y[0]) - r, 0), min(int(y[0]) + r, H)
    d = cam.d[y0:y1, x0:x1].reshape(-1, 3)
    t = march(cam.o - at, d, ship, z[0] - 3 * size, z[0] + 3 * size, 90, 0.0004)
    hit = np.isfinite(t)
    p = cam.o - at + d[hit] * t[hit, None]
    n = normal(p, ship, 0.01 * size)
    c = V(24, 26, 28) * (0.5 + 0.5 * n[:, 1:2]) + V(150, 205, 240) * (np.clip(n @ norm(V(0, 0.55, 1)), 0, 1) ** 1.4 * 0.75)[:, None] + V(255, 150, 60) * (np.clip(-n[:, 2], 0, 1) * 0.16)[:, None]
    part = img[y0:y1, x0:x1].reshape(-1, 3)
    part[hit] = c
    img[y0:y1, x0:x1] = part.reshape(y1 - y0, x1 - x0, 3)
    e = at + V(0, 0, 0) + np.stack([V(-0.34, 0, -1.08), V(0.34, 0, -1.08)]) * size
    fire = dots(cam, e, V(255, 176, 84), 0.115 * size, 2.6)
    pool = dots(cam, (at * V(1, 0, 1) + V(0, 0.02, -2.2))[None], V(255, 140, 52), 1.6 * size, 0.34, 1.0)
    pool = cv2.GaussianBlur(pool, (0, 0), sigmaX=26 * K, sigmaY=5 * K) * floor[..., None]
    return img + pool * 1.3, lights + bloom(fire, ((1, 1.0), (4, 1.1), (14, 0.9), (44, 0.6)))


def boat():
    """Night sea, two people in a small boat, and a lantern where no lantern should be."""
    r = np.random.default_rng(9)
    cam = Cam((0, 2.6, 0), (0, 5.4, 20), 56)
    d, lampdir = cam.d, norm(V(5.6, 9.9, 26))
    up = d[..., 1]
    base, stars = sky('sky2', 0.5, 12, 2600, at=(0.4, 0.2), zoom=1.5)
    # thin high clouds that catch a little of the light
    q = np.stack([d[..., 0], d[..., 2]], -1) / np.maximum(up, 0.02)[..., None]
    N = Noise3(61)
    cl = N((q[..., 0] * 0.5, q[..., 1] * 0.22, np.zeros((H, W), F32)), 1.3, 7, 0.58)
    cl = smooth(0.52, 0.86, cl) * smooth(0.02, 0.16, up)
    warm = np.clip(d @ lampdir, 0, 1)
    halo = V(255, 176, 92)

    def heaven(d, clear):
        u = np.clip(d[..., 1], 0, 1)
        c = V(5, 14, 20) * (1 - u[..., None]) + V(2, 6, 10) + V(20, 58, 70) * (np.exp(-u / 0.075)[..., None] * 0.62)
        w = np.clip(d @ lampdir, 0, 1)
        c = c + halo * (0.55 * np.exp(-(1 - w) / 0.0014) + 0.20 * np.exp(-(1 - w) / 0.009) + 0.05 * np.exp(-(1 - w) / 0.05))[..., None] * clear
        return c
    img = heaven(d, 1.0) + base * 0.75 * smooth(0.02, 0.3, up)[..., None] + stars * (smooth(0.03, 0.25, up) * (1 - cl))[..., None]
    img += (V(16, 34, 42) * 0.6 + halo * (0.42 * np.exp(-(1 - warm) / 0.03))[..., None]) * cl[..., None] * 0.7
    # the sea: a flat plane whose slope comes from many small waves
    sea = up < -0.0004
    t = np.where(sea, -cam.o[1] / np.minimum(up, -0.0004), 0)
    x, z = d[..., 0] * t, d[..., 2] * t
    sx, sz = np.zeros((H, W), F32), np.zeros((H, W), F32)
    px = t * 2 * cam.t / W  # size of a pixel out there
    for i in range(44):
        lam = 9.0 * 0.885 ** i
        a = np.radians(200 + r.normal(0, 34))
        kx, kz, k = np.cos(a), np.sin(a), 2 * np.pi / lam
        amp = 0.0105 * lam ** 0.94 * k * np.exp(-(px * 2.4 / lam / np.maximum(-up, 0.03)) ** 2 * 0.2)
        w = np.cos(k * (x * kx + z * kz) + r.random() * 6.28 + 1.6 * np.sin(k * 0.23 * (x * kz - z * kx) + i))
        sx += w * kx * amp
        sz += w * kz * amp
    n = norm(np.stack([-sx, np.ones((H, W), F32), -sz], -1))
    ref = d - 2 * (d * n).sum(-1, keepdims=True) * n
    ref[..., 1] = np.abs(ref[..., 1])
    fres = 0.03 + 0.97 * (1 - np.clip(-(d * n).sum(-1), 0, 1)) ** 5
    glit = np.zeros((H, W), F32)
    for j in range(6):  # the lamp's road over the water, many small mirrors in every pixel
        jit = r.normal(0, 0.075, (H, W, 2)).astype(F32) * (0.35 + 0.65 * smooth(6, 60, t))[..., None]
        m = norm(n + np.stack([jit[..., 0], np.zeros((H, W), F32), jit[..., 1]], -1))
        q = d - 2 * (d * m).sum(-1, keepdims=True) * m
        glit += np.exp(-(1 - np.clip(q @ lampdir, 0, 1)) / 0.0021)
    water = V(2, 9, 13) + heaven(ref, 0.5) * fres[..., None] * 0.92 + halo * (glit / 6 * (0.4 + 0.6 * fres) * 2.6)[..., None]
    haze = np.exp(-t / 240)[..., None]
    water = water * haze + (V(20, 58, 70) * 0.5 + halo * 0.03) * (1 - haze)
    img = np.where(sea[..., None], water, img)
    img, crew = fishing(img)
    # the lantern itself, small and far too steady
    lx, ly, lz = cam.at((cam.o + lampdir * 40)[None])
    lights = lantern_at(lx[0], ly[0], 74 * K, tilt=24, spin=12)
    img = img * (1 - lights[1][..., None]) + lights[0]
    core = np.zeros((H, W, 3), F32)
    cv2.circle(core, (int(lx[0]), int(ly[0])), max(int(15 * K), 2), (255., 206., 130.), -1, cv2.LINE_AA)
    finish(img, 'c3_3', bloom(core, ((5, 0.34), (18, 0.42), (60, 0.55), (150, 0.6))) + crew, 4, seed=8, vig=0.42)


def fishing(img):
    """A small boat in black, two people looking up, and their own lamp."""
    s = 4
    ox, oy, k = 0.315 * W, 0.735 * H, 2.05 * K

    def P(*pts):
        return np.array([[(ox + x * k) * s, (oy + y * k) * s] for x, y in pts]).round().astype(np.int32)
    m = np.zeros((H * s, W * s), np.uint8)
    # hull, wheelhouse, mast, rails
    cv2.fillPoly(m, [P((-92, -13), (-84, -14), (-40, -11), (30, -12), (74, -20), (97, -28), (88, -6), (76, 9), (60, 13), (-78, 13), (-88, 4))], 255)
    cv2.fillPoly(m, [P((-62, -12), (-60, -46), (-22, -46), (-18, -12))], 255)
    cv2.fillPoly(m, [P((-67, -46), (-65, -51), (-18, -51), (-14, -46))], 255)
    for a, b, w in (((-42, -50), (-42, -98), 2.0), ((-42, -92), (-4, -58), 1.0), ((-42, -92), (-82, -46), 0.8), ((-42, -78), (22, -92), 1.4), ((22, -92), (22, -66), 0.6), ((97, -28), (-42, -90), 0.5), ((52, -16), (52, -28), 1.0), ((70, -20), (70, -33), 1.0), ((52, -28), (70, -33), 0.9), ((70, -33), (92, -38), 0.9), ((92, -38), (94, -27), 0.9)):
        q = P(a, b)
        cv2.line(m, tuple(int(v) for v in q[0]), tuple(int(v) for v in q[1]), 255, max(int(w * k * s), 1), cv2.LINE_AA)

    def man(x, y, h, arm):
        """Standing, head tipped back."""
        cv2.fillPoly(m, [P((x - 3.6 * h, y), (x - 3.2 * h, y - 13 * h), (x - 4.4 * h, y - 24 * h), (x - 2 * h, y - 27 * h), (x + 2.4 * h, y - 27 * h), (x + 4.2 * h, y - 23 * h), (x + 3 * h, y - 12 * h), (x + 3.4 * h, y), (x + 0.7 * h, y), (x, y - 10 * h), (x - 0.8 * h, y))], 255)
        c = P((x - 0.9 * h, y - 30.6 * h))[0]
        cv2.circle(m, (int(c[0]), int(c[1])), int(3.2 * h * k * s), 255, -1, cv2.LINE_AA)
        for a, b in arm:
            q = P((x + a[0] * h, y + a[1] * h), (x + b[0] * h, y + b[1] * h))
            cv2.line(m, tuple(int(v) for v in q[0]), tuple(int(v) for v in q[1]), 255, int(2.1 * h * k * s), cv2.LINE_AA)
    man(8, -10, 1.0, (((3, -24), (9, -29)), ((9, -29), (15, -37))))
    man(34, -11, 0.92, (((-3, -24), (-5, -15)), ((3, -24), (5, -14))))
    a = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(F32) / 255
    # warm edge on the side that faces the lantern, their own lamp in the wheelhouse
    sh = warp(a, np.full((H, W), 1.7 * K, F32), np.full((H, W), -2.1 * K, F32))
    edge = np.clip(a - sh, 0, 1)
    body = V(5, 9, 11) + V(255, 172, 92) * (blur(edge, 0.7 * K) * 0.62)[..., None]
    # mirror under the hull, broken by the waves
    yy = np.arange(H)[:, None]
    line = int(oy + 12 * k)
    ys = np.clip(2 * line - yy, 0, H - 1).repeat(W, 1).astype(F32)
    wob = (fbm(W, H, 90, 3, 4) - 0.5) * 26 * K
    mir = cv2.remap(a, np.arange(W, dtype=F32)[None].repeat(H, 0) + wob, ys + wob * 0.4, cv2.INTER_LINEAR) * (yy > line) * np.exp(-(yy - line) / (70 * K))
    img = img * (1 - 0.78 * blur(mir.astype(F32), 1.4 * K))[..., None]
    img = img * (1 - a[..., None]) + body * a[..., None]
    win = np.zeros((H, W, 3), F32)
    p0, p1 = (P((-52, -41), (-36, -28)) / s).astype(int)
    cv2.rectangle(win, tuple(int(v) for v in p0), tuple(int(v) for v in p1), (255., 170., 82.), -1)
    q = (P((-42, -100)) / s)[0].astype(int)
    cv2.circle(win, (int(q[0]), int(q[1])), max(int(1.6 * k), 1), (255., 120., 90.), -1, cv2.LINE_AA)
    road = np.zeros((H, W, 3), F32)
    cv2.rectangle(road, (int(p0[0]), line + int(3 * k)), (int(p1[0]), line + int(26 * k)), (200., 120., 50.), -1)
    fine = (cv2.resize(np.random.default_rng(3).random((H // 3, W // 40), F32), (W, H), interpolation=cv2.INTER_CUBIC) - 0.5) * 34 * K
    road = cv2.remap(blur(road, 2.5 * K), np.arange(W, dtype=F32)[None].repeat(H, 0) + fine, yy.repeat(W, 1).astype(F32), cv2.INTER_LINEAR)
    return img + road * 0.32, bloom(win, ((0.8, 0.8), (5, 0.6), (18, 0.45), (50, 0.3)))


def cage(p):
    """The lantern: a six-sided cage around a cracked, glowing stone. About 2 wide."""
    a = np.arctan2(p[:, 0], p[:, 2])
    i = np.round(a / (np.pi / 3)) * (np.pi / 3)
    c, s = np.cos(i), np.sin(i)
    q = np.stack([p[:, 0] * c - p[:, 2] * s, p[:, 1], p[:, 0] * s + p[:, 2] * c], -1)  # one of six corners, always at +z
    y, x = q[:, 1], np.abs(q[:, 0])
    bow = 1.0 - 0.24 * (y / 1.1) ** 2
    # each corner is two thin ribs with small bridges between them
    d = np.maximum(np.maximum(np.abs(x - 0.062) - 0.026, np.abs(q[:, 2] - bow) - 0.065), np.abs(y) - 1.1)
    br = (y / 0.275 - np.round(y / 0.275)) * 0.275
    d = np.minimum(d, np.maximum(np.maximum(x - 0.07, np.abs(q[:, 2] - bow) - 0.04), np.maximum(np.abs(br) - 0.02, np.abs(y) - 1.0)))
    for h, r, w in ((1.1, 0.80, 0.05), (0.96, 0.84, 0.022), (-1.1, 0.80, 0.05), (-0.96, 0.84, 0.022), (0.0, 1.0, 0.024)):
        ring = hexa(p - V(0, h, 0), r + 0.02, w)
        d = np.minimum(d, np.maximum(ring, -hexa(p - V(0, h, 0), r - 0.10, 1)))
    # stepped caps above and below, a spike each way
    for sg in (1, -1):
        t = p * V(1, sg, 1) - V(0, 1.15, 0)
        for r0, y0, h in ((0.76, 0.0, 0.05), (0.60, 0.10, 0.06), (0.42, 0.22, 0.07), (0.22, 0.36, 0.09)):
            d = np.minimum(d, hexa(t - V(0, y0, 0), r0, h))
        d = np.minimum(d, np.maximum(np.hypot(p[:, 0], p[:, 2]) - np.clip(2.25 - np.abs(p[:, 1]), 0.0, 1) * 0.075, 1.5 - p[:, 1] * sg) * 0.95)
        d = np.maximum(d, np.where(p[:, 1] * sg > 2.24, np.abs(p[:, 1]) - 2.24, -9))
    # crescent claws at the corners, thick at the root and sharp at the tip
    u, w = q[:, 1] - 0.20, q[:, 2] - 0.72
    g = np.arctan2(u, w)
    thin = 0.012 + 0.048 * np.clip(1 - np.abs(g + 0.35) / 1.75, 0, 1)
    arc = np.sqrt((np.hypot(u, w) - 0.74) ** 2 + q[:, 0] ** 2) - thin
    d = np.minimum(d, np.maximum(arc, np.maximum(g - 1.38, -g - 1.05) * 0.6))
    return d


CORE = Noise3(77)


def core(p):
    return ln(p / V(1, 1.16, 1)) - 0.60


def lantern_render(px, tilt, spin, sun=None, size=2.6, over=2, fov=30):
    """One lantern on nothing: colour and alpha, px high for 2 * size units."""
    n = max(int(px * over), 8)
    t = np.tan(np.radians(fov / 2))
    x, y = np.meshgrid((np.arange(n) + 0.5 - n / 2) / (n / 2) * t, (n / 2 - np.arange(n) - 0.5) / (n / 2) * t)
    d = norm(np.stack([x, y, np.ones((n, n))], -1).astype(F32)).reshape(-1, 3)
    o = V(0, 0, -size / t)

    def spun(q):
        return turn(turn(q, tilt, 0), spin, 1)
    o2, d2 = spun(o[None].copy())[0], spun(d)

    def all_(p):
        return np.minimum(cage(p), core(p))
    ts = march(o2, d2, all_, size / t - size * 1.6, size / t + size * 1.6, 110, 0.0005, 0.8)
    hit = np.isfinite(ts)
    p = o2 + d2[hit] * ts[hit, None]
    nn = normal(p, all_, 0.006)
    glass = core(p) < cage(p)
    c = np.zeros((len(p), 3), F32)
    # the stone: brightest where we look straight into it, dark cracks
    f = np.clip(-(nn * d2[hit]).sum(-1), 0, 1)
    crack = CORE((p[:, 0] * 1.2 + 2, p[:, 1], p[:, 2] * 1.2), 3.1, 4, 0.45, ridged=True)
    vein = smooth(0.80, 1.0, crack)
    c[glass] = (V(176, 74, 18) * (0.14 + 0.62 * f[:, None] ** 1.2) + V(255, 176, 74) * (vein ** 1.5 * (0.2 + 0.85 * f))[:, None] + V(255, 226, 170) * (vein ** 3 * f ** 2 * 0.75)[:, None])[glass]
    # bronze, lit from inside
    toc = norm(-p)
    lam = np.clip((nn * toc).sum(-1), 0, 1) / np.maximum(ln(p), 0.7) ** 1.6
    ao = occl(p, nn, cage, 0.6)
    worn = CORE((p[:, 0] + 5, p[:, 1], p[:, 2]), 3.0, 5, 0.6)
    met = V(13, 10, 8) * (0.3 + 0.7 * ao[:, None]) + V(255, 158, 70) * (lam * 0.9)[:, None] * (0.55 + 0.75 * worn[:, None])
    if sun is not None:
        l = spun(norm(V(*sun))[None].copy())[0]
        met += (V(122, 150, 158) * 0.30 + V(150, 104, 58) * 0.42) * (np.clip(nn @ l, 0, 1) ** 1.3 * (0.35 + 1.0 * worn))[:, None] * ao[:, None]
    c[~glass] = met[~glass]
    img, al = np.zeros((n * n, 3), F32), hit.astype(F32)
    img[hit] = c
    m = int(round(px))
    return cv2.resize(img.reshape(n, n, 3), (m, m), interpolation=cv2.INTER_AREA), cv2.resize(al.reshape(n, n), (m, m), interpolation=cv2.INTER_AREA)


def paste(img, c, a, x, y):
    """Puts a small picture with alpha in the middle of (x, y)."""
    m, n = a.shape
    x0, y0 = int(round(x - n / 2)), int(round(y - m / 2))
    sx, sy, ex, ey = max(-x0, 0), max(-y0, 0), min(n, W - x0), min(m, H - y0)
    if sx < ex and sy < ey:
        q = a[sy:ey, sx:ex, None]
        img[y0 + sy:y0 + ey, x0 + sx:x0 + ex] = img[y0 + sy:y0 + ey, x0 + sx:x0 + ex] * (1 - q) + c[sy:ey, sx:ex]


def lantern_at(x, y, px, **kw):
    """A lantern pasted into an empty picture: (premultiplied colour, alpha)."""
    c, a = lantern_render(px, **kw)
    m = a.shape[0]
    out, al = np.zeros((H, W, 3), F32), np.zeros((H, W), F32)
    x0, y0 = int(round(x - m / 2)), int(round(y - m / 2))
    sx, sy, ex, ey = max(-x0, 0), max(-y0, 0), min(m, W - x0), min(m, H - y0)
    if sx < ex and sy < ey:
        out[y0 + sy:y0 + ey, x0 + sx:x0 + ex] = c[sy:ey, sx:ex]
        al[y0 + sy:y0 + ey, x0 + sx:x0 + ex] = a[sy:ey, sx:ex]
    return out, al


def far_station(p):
    """The last outpost: a wheel to live in, a spine, and a dish that listens outwards (+x)."""
    x = p[:, 0]
    r = np.hypot(p[:, 1], p[:, 2])
    a = np.arctan2(p[:, 1], p[:, 2])
    q = np.stack([x + 2.1, r - 2.55, np.zeros(len(p), F32)], -1)
    wheel = box(q, (0.42, 0.24, 1), 0.07)
    seg = np.pi / 12  # twelve sections with a rib between
    aa = (a / seg - np.round(a / seg)) * seg * r
    wheel = np.minimum(wheel, np.maximum(box(q, (0.47, 0.3, 1), 0.02), np.abs(aa) - 0.05))
    six = (a / (np.pi / 3) - np.round(a / (np.pi / 3))) * (np.pi / 3) * r
    spoke = np.maximum(np.maximum(np.abs(six) - 0.085, np.abs(x + 2.1) - 0.1), r - 2.4)
    hub = np.maximum(r - 0.62, np.abs(x + 2.1) - 0.95)
    collar = np.maximum(r - 0.78, np.abs(np.abs(x + 2.1) - 0.72) - 0.07)
    # spine: four rails with cross pieces
    y, z = np.abs(p[:, 1]), np.abs(p[:, 2])
    rails = np.maximum(np.hypot(y - 0.24, z - 0.24) - 0.045, np.abs(x - 0.6) - 5.4)
    u = x / 0.62 - np.round(x / 0.62)
    rung = np.maximum(np.maximum(np.maximum(y, z) - 0.28, 0.2 - np.maximum(y, z)), np.maximum(np.abs(u) * 0.62 - 0.035, np.abs(x - 0.6) - 5.4))
    tanks = np.minimum(ln(np.stack([np.maximum(np.abs(x + 4.6) - 0.4, 0), np.abs(p[:, 1]) - 0.62, p[:, 2]], -1)) - 0.36, ln(np.stack([np.maximum(np.abs(x + 4.6) - 0.4, 0), p[:, 1], np.abs(p[:, 2]) - 0.62], -1)) - 0.36)
    # cooling fins above and below
    fins = box(np.stack([x - 1.5, np.abs(p[:, 1]) - 1.75, p[:, 2]], -1), (0.95, 1.35, 0.02))
    ribs = np.maximum(box(np.stack([x - 1.5, np.abs(p[:, 1]) - 1.75, p[:, 2]], -1), (0.98, 1.38, 0.05)), np.minimum(np.abs(np.abs(x - 1.5) - 0.95) - 0.03, np.abs((p[:, 1] / 0.45 - np.round(p[:, 1] / 0.45)) * 0.45) - 0.02))
    # the dish
    e = p - V(5.4, 0, 0)
    er = np.hypot(e[:, 1], e[:, 2])
    bowl = np.maximum(np.abs(e[:, 0] - er * er * 0.105) * 0.72 - 0.035, er - 2.95)
    rim = np.hypot(er - 2.95, e[:, 0] - 0.914) - 0.07
    ea = np.arctan2(e[:, 1], e[:, 2])
    w = np.pi / 8
    ew = (ea / w - np.round(ea / w)) * w * er
    back = np.maximum(np.maximum(np.abs(ew) - 0.03, np.abs(e[:, 0] - er * er * 0.105 + 0.1) - 0.1), er - 2.9) * 0.8
    d = np.minimum(bowl, np.minimum(rim, back))
    for k in range(3):
        b = np.radians(90 + 120 * k)
        d = np.minimum(d, rod(e, (0.5, np.sin(b) * 2.1, np.cos(b) * 2.1), (2.5, 0, 0), 0.035))
    d = np.minimum(d, ln((e - V(2.5, 0, 0)) / V(1.6, 1, 1)) - 0.16)
    for q in (wheel, spoke, hub, collar, rails, rung, tanks, fins, ribs, rod(p, (-2.9, 0, 0), (-7.4, 0.5, 0), 0.03), rod(p, (-2.1, 0.5, 0), (-2.1, 3.9, 0), 0.03)):
        d = np.minimum(d, q)
    return d


def station_shot(cam, at, rx, ry, rz, size, sun, bounce, img, dark=1.0):
    """Draws the outpost into a picture. Returns its lit windows on their own."""
    def into(q):
        return turn(turn(turn(q / size, rx, 0), ry, 1), rz, 2)

    def f(p):
        return far_station(into(p)) * size
    x, y, z = cam.at(np.asarray(at, F32)[None])
    r = int(8.6 * size * W / 2 / cam.t / z[0])
    x0, x1, y0, y1 = max(int(x[0]) - r, 0), min(int(x[0]) + r, W), max(int(y[0]) - r, 0), min(int(y[0]) + r, H)
    ss = 2  # two rays each way, or thin rails break up
    yy, xx = np.mgrid[y0 * ss:y1 * ss, x0 * ss:x1 * ss]
    d = norm(cam.f + ((xx + 0.5) / ss - W / 2)[..., None] / (W / 2) * cam.t * cam.r + (H / 2 - (yy + 0.5) / ss)[..., None] / (W / 2) * cam.t * cam.u).astype(F32).reshape(-1, 3)
    o = cam.o - np.asarray(at, F32)
    t = march(o, d, f, max(z[0] - 9 * size, 0.05), z[0] + 9 * size, 150, 0.0005, 0.85)
    hit = np.isfinite(t)
    p = o + d[hit] * t[hit, None]
    n = normal(p, f, 0.008 * size)
    ao = occl(p, n, f, 0.8 * size)
    l = norm(V(*sun))
    lit = np.clip(n @ l, 0, 1) * shade(p, l, f, 14 * size, 30, 0.05 * size)
    q = into(p)
    worn = CORE((q[:, 0], q[:, 1], q[:, 2]), 1.1, 5, 0.6)
    panel = CORE((np.floor(q[:, 0] * 3.2), np.floor(np.arctan2(q[:, 1], q[:, 2]) * 7.6), np.zeros(len(q), F32)), 3.7, 1)
    base = V(196, 196, 188) * (0.62 + 0.28 * worn + 0.22 * panel)[:, None]
    foil = (np.abs(q[:, 0] - 1.5) < 0.93) & (np.abs(np.abs(q[:, 1]) - 1.75) < 1.33) & (np.abs(q[:, 2]) < 0.045)
    cell = np.maximum(np.abs(q[:, 0] / 0.31 - np.round(q[:, 0] / 0.31)), np.abs(q[:, 1] / 0.225 - np.round(q[:, 1] / 0.225))) > 0.455
    gold = V(255, 172, 70) * (0.8 + 0.5 * panel)[:, None] * np.where(cell, 0.30, 1.0)[:, None]
    base = np.where(foil[:, None], gold, base)
    c = base * lit[:, None] * 0.92 * dark + base * (np.clip(n @ norm(V(*bounce)), 0, 1) * 0.2 * ao)[:, None] * V(0.32, 0.68, 1.15) + base * 0.012 * ao[:, None]
    # windows along the wheel's two sides and outer edge
    a, r = np.arctan2(q[:, 1], q[:, 2]), np.hypot(q[:, 1], q[:, 2])
    s = a * 2.8 / 0.085
    row = np.exp(-((np.abs(r - 2.58) - 0.075) / 0.028) ** 2) * (np.abs(q[:, 0] + 2.1) > 0.38) + np.exp(-((np.abs(np.abs(q[:, 0] + 2.1) - 0.14)) / 0.045) ** 2) * (r > 2.74)
    on = np.random.default_rng(4).random(4000) < 0.62
    win = row * (np.abs(s - np.round(s)) < 0.3) * on[np.round(s).astype(int) % 4000] * (np.abs(q[:, 0] + 2.1) < 0.55) * (r > 2.3) * (r < 2.95)
    hubw = np.exp(-(np.abs(np.abs(q[:, 0] + 2.1) - 0.3) / 0.04) ** 2) * (np.abs(np.sin(a * 9)) > 0.5) * (r < 0.66) * (r > 0.56)
    e = V(255, 178, 84) * np.clip(win + hubw * 0.8, 0, 1)[:, None] * 1.5
    n2 = len(d)
    A, B, C = np.zeros(n2, F32), np.zeros((n2, 3), F32), np.zeros((n2, 3), F32)
    A[hit], B[hit], C[hit] = 1, c, e
    h2, w2 = y1 - y0, x1 - x0
    sh = lambda m: cv2.resize(m.reshape(h2 * ss, w2 * ss, -1), (w2, h2), interpolation=cv2.INTER_AREA).reshape(h2, w2, -1)
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - sh(A)) + sh(B)
    em = np.zeros((H, W, 3), F32)
    em[y0:y1, x0:x1] = sh(C)
    mask = np.zeros((H, W, 1), F32)
    mask[y0:y1, x0:x1] = sh(A)
    return em, mask


def ball_shot(img, cx, cy, R, sun, tex, spin=0.0, tilt=0.0, air=V(70, 150, 220), gain=1.0, night=0.02, seed=6):
    """A planet painted straight into the picture: map, extra fine cloud, soft line between day and night, thin air."""
    x, y = np.meshgrid((np.arange(W) + 0.5 - cx) / R, (cy - np.arange(H) - 0.5) / R)
    rr = np.hypot(x, y)
    z = np.sqrt(np.maximum(1 - rr * rr, 0))
    n = np.stack([x, y, -z], -1).astype(F32)
    q = turn(n.reshape(-1, 3), tilt, 2)
    lon, lat = np.arctan2(q[:, 0], -q[:, 2]) + spin, np.arcsin(np.clip(q[:, 1], -1, 1))
    m = np.array(Image.open(os.path.join(ROOT, f'himmel/{tex}.webp')).convert('RGB')).astype(F32)
    u = ((lon / (2 * np.pi)) % 1 * m.shape[1]).reshape(H, W).astype(F32)
    v = ((0.5 - lat / np.pi) * m.shape[0]).reshape(H, W).astype(F32)
    c = cv2.remap(blur(m, 1.2), u, v, cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)
    N = Noise3(seed)
    wob = N((q[:, 0] * 2, q[:, 1] * 2, q[:, 2] * 2), 1.3, 4) * 0.07
    st = N((q[:, 0] * 0.7, (q[:, 1] + wob) * 8, q[:, 2] * 0.7), 1.5, 8, 0.6).reshape(H, W)
    wisp = smooth(0.66, 0.92, N((q[:, 0] * 1.5 + 3, (q[:, 1] + wob) * 21, q[:, 2] * 1.5), 1.7, 7, 0.62).reshape(H, W)) * smooth(0.45, 0.7, N((q[:, 0], q[:, 1] * 3, q[:, 2]), 1.9, 3).reshape(H, W))
    c = c * V(0.72, 0.86, 0.94) * (0.66 + 0.62 * st)[..., None] + V(170, 208, 240) * (wisp * 0.34)[..., None]
    l = norm(V(*sun))
    mu = n @ l
    day = smooth(-0.10, 0.55, mu) ** 1.25
    inside = np.clip((1 - rr) * R + 0.5, 0, 1)
    limb = np.exp(-z / 0.16)
    c = c * (day * gain + night)[..., None] * (1 - 0.45 * limb[..., None]) + air * (limb * (0.12 + 0.95 * smooth(-0.25, 0.5, mu)))[..., None] * gain
    img = img * (1 - inside[..., None]) + c * inside[..., None]
    side = (x * l[0] + y * l[1]) / np.maximum(rr, 1e-6)
    out = np.maximum(rr - 1, 0)
    img += air * ((np.exp(-out / 0.006) * 0.75 + np.exp(-out / 0.03) * 0.22) * smooth(-0.35, 0.75, side) * (1 - inside))[..., None] * gain
    return img


def outpost():
    """Neptune, and the last lamp before the dark."""
    base, stars = sky('sky2', 0.5, 21, 2400, flip=True, at=(0.7, 0.4), zoom=1.3)
    img = base + stars
    sun = (-0.76, 0.50, 0.08)
    cx, cy, R = 0.80 * W, 0.86 * H, 0.60 * W
    img = ball_shot(img, cx, cy, R, sun, 'p_neptune', 1.3, 24, air=V(74, 158, 226), gain=0.86, night=0.012)
    # its thin rings, seen almost from the side
    x, y = np.meshgrid(np.arange(W) + 0.5 - cx, np.arange(H) + 0.5 - cy)
    a = np.radians(-17)
    u, v = (x * np.cos(a) + y * np.sin(a)) / R, (y * np.cos(a) - x * np.sin(a)) / R / 0.115
    rr = np.hypot(u, v)
    front = (v > 0) | (np.hypot(x, y) > R)
    ring = sum(np.exp(-((rr - q) / w) ** 2) * g for q, w, g in ((1.72, 0.012, 0.55), (1.54, 0.02, 0.22), (1.90, 0.010, 0.8), (1.93, 0.006, 0.4)))
    dust = 0.55 + 0.9 * fbm(W, H, 14, 5, 8)
    behind = smooth(1.05, 0.8, np.hypot(u, v * 0.115)) * (v < 0)
    img += V(150, 190, 220) * (ring * front * dust * 0.44 * (1 - behind))[..., None]
    cam = Cam((0, 0, 0), (0, 0, 10), 42)
    em, _ = station_shot(cam, (-3.7, 0.35, 20), -14, 34, -9, 0.74, sun, (0.5, -0.75, -0.4), img, dark=1.15)
    lights = bloom(em, ((0.7, 0.9), (3.5, 0.5), (12, 0.5), (42, 0.4)))
    # beacons, and the Sun: only a very bright star out here
    lights += bloom(dots(cam, V(-0.72 * 7.4 - 0.9, 1.65, 18.4)[None], V(255, 70, 50), 0.03, 1.4), ((1, 1), (6, 1), (20, 0.8)))
    s = dots(cam, V(-13.0, 7.2, 40)[None], V(255, 244, 224), 0.075, 3.2)
    lights += bloom(s, ((1, 1), (6, 0.9), (22, 0.8), (80, 0.8))) + cv2.GaussianBlur(s, (0, 0), sigmaX=60 * K, sigmaY=1.0 * K) * 5
    finish(img, 'c2_3', lights, 3, vig=0.4)


def sprite(name):
    return np.array(Image.open(os.path.join(ROOT, f'skepp/{name}.webp')).convert('RGBA')).astype(F32) / V(1, 1, 1, 255)


def ranks():
    """The Court has arrived, in perfect rows, as far as anybody can see."""
    base, stars = sky('sky2', 0.42, 33, 1600, at=(0.1, 0.8), zoom=1.2)
    img = base + stars
    cam = Cam((0, 0, 0), (0.0, -0.8, 10), 52)
    cold = V(150, 214, 255)
    lights, far = np.zeros((H, W, 3), F32), []
    kinds = {k: sprite(k) for k in ('bailiff', 'juror', 'enforcer', 'witness', 'docket')}
    ships = []
    for lay, y in enumerate((-2.6, 0.7, 4.2)):
        for i in range(-22, 23):
            for j in range(1, 30):
                x, z = i * 2.7 + 6.5, 13 + j * 4.6
                if abs(i) <= 1 and lay == 1:
                    continue  # the middle is kept clear for the Court itself
                ships.append((z, x, y, lay, i, j))
    haze = np.zeros((H, W), F32)
    xs, ys, zs = (np.array([s[k] for s in ships], F32) for k in (1, 2, 0))
    px, py, _ = cam.at(np.stack([xs, ys, zs], -1))
    order = np.argsort(-zs)
    for n in order:
        z, x, y, lay, i, j = ships[n]
        sx, sy = px[n], py[n]
        if not (-60 * K < sx < W + 60 * K and -60 * K < sy < H + 60 * K):
            continue
        fade = np.exp(-z / 62)
        w = (1.55 if j % 6 else 2.3) * W / 2 / cam.t / z
        far.append((x, y, z, fade * (1.0 if j % 6 else 1.6)))
        if w < 9 * K or z < 16:
            continue
        s = kinds['bailiff' if j % 6 else 'enforcer']
        squash = 0.2 + 0.5 * abs(y - 0.4) / np.hypot(z, 3) * 3
        # the ships face us, so the drawing (nose right) is turned and pressed flat
        q = np.rot90(s, 1 if y < 0.4 else 3)
        hh = max(int(w * q.shape[0] / q.shape[1] * min(squash, 0.6)), 3)
        q = cv2.resize(np.concatenate([q[..., :3] * q[..., 3:], q[..., 3:]], -1), (max(int(w), 3), hh), interpolation=cv2.INTER_AREA)
        paste(img, q[..., :3] * V(0.42, 0.5, 0.6) * (0.35 + 0.65 * fade), q[..., 3], sx, sy)
    f = np.array(far, F32)
    lights += dots(cam, f[:, :3], cold, 0.075, f[:, 3] * 1.5)
    # the Court's own ship: a dark theatre the size of a moon, with tiers of light and twelve lamps
    lights = bloom(lights, ((0.8, 1.0), (4, 0.55), (16, 0.4), (60, 0.35)))
    at, big = V(3.6, -0.4, 40), 7.4

    def tipped(p):
        return turn(p, -24, 0) / big

    def theatre(p):
        p = tipped(p)
        x, z = np.abs(p[:, 0]), np.abs(p[:, 2])
        r = np.maximum(np.maximum(x, z * 1.18), (x + z * 1.18) * 0.7071)
        y = p[:, 1]
        step = np.clip(np.floor((r - 0.42) / 0.09), 0, 5)
        floor_y = np.where(r < 0.42, 0.0, 0.028 + step * 0.045)
        body = np.maximum(np.maximum(r - 0.99, y - floor_y), -y - 0.14 - 0.2 * np.clip(1 - r, 0, 1)) * 0.55
        wall = np.maximum(np.abs(r - 0.985) - 0.03, np.abs(y - 0.12) - 0.2)
        tow = np.maximum(np.hypot(x - 0.735, z * 1.18 - 0.735) - 0.13, np.abs(y - 0.1) - 0.27)
        return np.minimum(np.minimum(body, wall), tow) * big
    d = cam.d.reshape(-1, 3)
    t = march(cam.o - at, d, theatre, 24, 60, 130, 0.0005, 0.85)
    hit = np.isfinite(t)
    p = cam.o - at + d[hit] * t[hit, None]
    n, q = normal(p, theatre, 0.03), tipped(p)
    x, z = np.abs(q[:, 0]), np.abs(q[:, 2])
    r = np.maximum(np.maximum(x, z * 1.18), (x + z * 1.18) * 0.7071)
    ao = occl(p, n, theatre, 2.0)
    c = V(17, 26, 34) * (0.35 + 0.65 * np.clip(n[:, 1:2], 0, 1)) * ao[:, None] + cold * (np.clip(1 + (n * d[hit]).sum(-1), 0, 1) ** 3 * 0.12)[:, None]
    u = (r - 0.42) / 0.09
    turn_ = np.arctan2(q[:, 0], q[:, 2]) * 60 / np.pi * (0.6 + r)
    full = np.random.default_rng(8).random(4096)[(np.round(turn_).astype(int) * 7 + np.round(u).astype(int) * 131) % 4096]
    seat = np.exp(-((u - np.round(u)) / 0.10) ** 2) * (r > 0.38) * (r < 0.95) * (q[:, 1] > -0.01) * (np.abs(turn_ - np.round(turn_)) < 0.3) * (0.15 + full ** 3)
    step_ = np.exp(-((u - np.round(u)) / 0.05) ** 2) * (r > 0.38) * (r < 0.95) * 0.10
    seal = (np.exp(-((r - 0.3) / 0.008) ** 2) + np.exp(-((r - 0.27) / 0.005) ** 2) + np.exp(-((r - 0.12) / 0.012) ** 2)) * (np.abs(q[:, 1]) < 0.02)
    trim = np.exp(-((q[:, 1] - 0.29) / 0.006) ** 2) * (r > 0.99) + (np.exp(-((q[:, 1] + 0.05) / 0.006) ** 2) + 0.5 * np.exp(-((q[:, 1] - 0.12) / 0.004) ** 2)) * (r > 0.99)
    slit = (np.abs(np.sin(turn_ * 1.5)) < 0.12) * (r > 0.99) * (np.abs(q[:, 1] - 0.12) < 0.12)
    em = np.zeros((H * W, 3), F32)
    em[hit] = V(110, 192, 244) * (seat * 1.25 + step_ + slit * 0.30)[:, None] + V(255, 176, 74) * (seal * 0.9 + trim * 0.62)[:, None]
    flat = hit.reshape(H, W, 1).astype(F32)
    keep = np.zeros((H * W, 3), F32)
    keep[hit] = c
    img = img * (1 - flat) + keep.reshape(H, W, 3)
    lights = lights * (1 - flat * 0.93)
    lamp = [0.0, 0.8, 0.8, 0.07, 0.8, 0.5, 1.2, 0.3, 0.0, 0.4, 1.9, 0.0]
    a = np.pi * (0.03 + 0.94 * np.arange(12) / 11)
    rim = at + turn(np.stack([-np.cos(a) * 0.95, np.full(12, 0.42), -np.sin(a) * 0.80], -1).astype(F32) * big, 24, 0)
    ring = np.zeros((H, W, 3), F32)
    for i in range(12):
        if lamp[i]:
            ring += dots(cam, rim[i][None], V(255, 170, 60) if i == 6 else cold, 0.15, lamp[i] * 1.8)
    lights += bloom(em.reshape(H, W, 3), ((0.6, 1.0), (3, 0.4), (14, 0.35), (50, 0.4))) + bloom(ring, ((0.8, 1), (5, 0.8), (18, 0.7), (60, 0.4)))
    # our outpost in front of them, black against all that light, windows still on
    em, mask = station_shot(cam, (-3.3, -1.75, 10), -20, 24, 10, 0.27, (0.7, 0.45, 0.6), (0.4, 0.3, 0.8), img, dark=0.2)
    lights = lights * (1 - mask * 0.96)
    lights += bloom(em, ((0.7, 1.0), (4, 0.6), (14, 0.5), (46, 0.45)))
    finish(img, 'c2_4', lights, 3, vig=0.42)


def lantern():
    """Up close, high over the night side: the first one, and the row behind it."""
    out = os.path.join(os.environ.get('TMP_EARTH', '/tmp'), 'film_ost')
    earth(out, '24 139 0.19 -78 62 0.60')
    img = (layer(out) + layer(out + '_stad') * 1.2 + layer(out + '_sol') * 0.05) * 0.94
    cam = Cam((0, 0, 0), (0, 0, 10), 50)
    lights = np.zeros((H, W, 3), F32)
    step = V(-1.75, 0.03, 8.4)
    at = [V(3.05, 0.35, 11.5) + step * i for i in range(0, 34)]
    for i in reversed(range(len(at))):
        x, y, z = cam.at(at[i][None])
        px = 2 * 2.6 * W / 2 / cam.t / z[0] * 1.02
        fade = np.exp(-i / 11)
        if px > 12 * K and x[0] > -px:
            c, a = lantern_render(px, 13, 21 + 9 * i, sun=(-0.6, 0.72, -0.30), over=2)
            paste(img, c * (0.3 + 0.7 * fade), a, x[0], y[0])
        lights += dots(cam, at[i][None], V(255, 160, 74), 0.42, 0.30 * (0.35 + 0.65 * fade))
    finish(img, 'c3_4', bloom(lights, ((20, 0.30), (60, 0.75), (170, 1.0))), 3, vig=0.4)


class Arch:
    """A ring of cities around the Earth, seen from a camera above it. Along it runs s, up is u, sideways v."""

    def __init__(self, high, below, aside, yaw, scale):
        self.rc, self.r, self.k = 1000 * (1 + high), 1000 * (1 + high) - below, scale
        y, up = np.radians(yaw), V(0, 1, 0)
        self.d, side = V(np.sin(y), 0, np.cos(y)), V(np.cos(y), 0, -np.sin(y))
        q = -aside / self.r
        self.e = norm(up * np.sqrt(1 - q * q) + side * q)
        self.n = norm(np.cross(self.d, self.e))

    def co(self, p):
        c = p + V(0, self.rc, 0)
        v = c @ self.n
        w = c - v[:, None] * self.n
        return (ln(w) - self.r) / self.k, v / self.k, self.r * np.arctan2(w @ self.d, w @ self.e) / self.k

    def at(self, s, u=0.0, v=0.0):
        a = np.asarray(s, F32) * self.k / self.r
        return (np.cos(a)[:, None] * self.e + np.sin(a)[:, None] * self.d) * (self.r + u * self.k) + self.n * v * self.k - V(0, self.rc, 0)

    L = 15.0

    def shape(self, p):
        u, v, s = self.co(p)
        j = np.round(s / self.L)
        t = s - j * self.L
        r = np.hypot(u, v)
        a = np.arctan2(v, u)
        drum = np.maximum(r - 1.5, np.abs(t) - 4.3)
        rib = np.maximum(np.maximum(r - 1.62, np.abs(t) - 4.4), np.abs((t / 1.45 - np.round(t / 1.45)) * 1.45) - 0.09)
        cap = np.maximum(r - np.clip(1.5 - (np.abs(t) - 4.3) * 1.1, 0.2, 1.5), np.abs(np.abs(t) - 4.8) - 0.55) * 0.7
        rails = np.hypot(np.abs(u) - 0.52, np.abs(v) - 0.52) - 0.085
        w = (t / 1.05 - np.round(t / 1.05)) * 1.05
        m = np.maximum(np.abs(u), np.abs(v))
        rung = np.maximum(np.maximum(m - 0.58, 0.44 - m), np.abs(w) - 0.06)
        d = np.minimum(np.minimum(np.minimum(drum, rib), cap), np.minimum(rails, rung))
        two = (j % 2 == 0)
        q = np.stack([u, np.abs(v) - 5.0, t], -1)
        wing = np.minimum(box(q, (0.045, 3.1, 1.75)), np.maximum(box(q, (0.1, 3.2, 1.85)), np.minimum(np.abs(np.abs(t) - 1.8) - 0.06, np.abs((q[:, 1] / 1.05 - np.round(q[:, 1] / 1.05)) * 1.05) - 0.045)))
        wing = np.minimum(wing, np.maximum(np.hypot(u, t) - 0.12, np.abs(v) - 2.2))
        d = np.minimum(d, np.where(two, wing, np.maximum(np.abs(v) - 1.6, 0.4)))
        dock = np.maximum(np.hypot(v, t) - 0.34, np.abs(u) - 3.4)
        dock = np.minimum(dock, np.maximum(np.hypot(v, t) - 0.85, np.abs(np.abs(u) - 3.2) - 0.22))
        ship = (ln(np.stack([np.abs(u) - 4.3, v, t], -1) / V(0.5, 0.62, 2.3)) - 1) * 0.5
        d = np.minimum(d, np.where(j % 4 == 1, np.minimum(dock, ship), np.maximum(np.abs(u) - 1.6, 0.4)))
        return d * self.k


def arch_shot(img, cam, A, near, far, sun, sunlight, moon, warm=1.0, dawn=0.5, at=0.60):
    """Paints the ring into a picture and returns its lamps."""
    s = np.linspace(near, far, 900)
    x, y, z = cam.at(A.at(s))
    m = np.zeros((H, W), np.uint8)
    for a, b, c in zip(x, y, z):
        if c > 1:
            cv2.circle(m, (int(a), int(b)), int(min(9.4 * A.k * W / 2 / cam.t / c, W)) + 2, 1, -1)
    yy, xx = np.nonzero(m)
    ss = 2
    acc, alp, emi = np.zeros((len(yy), 3), F32), np.zeros((len(yy), 1), F32), np.zeros((len(yy), 3), F32)
    rnd = np.random.default_rng(12)
    lit = rnd.random((97, 101)) < 0.5
    for k in range(ss * ss):
        ox, oy = (k % ss + 0.5) / ss, (k // ss + 0.5) / ss
        d = norm(cam.f + ((xx + ox - W / 2) / (W / 2) * cam.t)[:, None] * cam.r + ((H / 2 - yy - oy) / (W / 2) * cam.t)[:, None] * cam.u).astype(F32)
        t = march(cam.o, d, A.shape, 20, 1500, 150, 0.0005, 0.86)
        # the ring goes down behind the Earth
        b = d[:, 1] * A.rc
        disc = b * b - (A.rc ** 2 - 1000.0 ** 2)
        ground = np.where((disc > 0) & (b < 0), -b - np.sqrt(np.maximum(disc, 0)), np.inf)
        hit = np.isfinite(t) & (t < ground)
        p = d[hit] * t[hit, None]
        n = normal(p, A.shape, 0.03 * A.k)
        ao = occl(p, n, A.shape, 2.0 * A.k)
        u, v, q = A.co(p)
        worn = CORE((u * 0.8, v * 0.8, q * 0.8), 0.9, 5, 0.6)
        l = norm(V(*sun))
        c = V(188, 186, 178) * (0.55 + 0.6 * worn[:, None]) * (sunlight * (np.clip(n @ l, 0, 1) * shade(p, l, A.shape, 60 * A.k, 20, 0.1 * A.k, 30))[:, None] + moon * ((np.clip(n[:, 1:2] * 0.6 + 0.4, 0, 1) + 2.4 * np.clip(n @ norm(V(-0.42, 0.72, -0.55)), 0, 1)[:, None]) * ao[:, None]) + 0.016 * ao[:, None])
        # city light from below, and the sunrise caught along every edge that turns away from us
        c += V(255, 160, 74) * (np.clip(-n[:, 1:2], 0, 1) * 0.10 * ao[:, None])
        l = norm(cam.f + (H / 2 - at * H) / (W / 2) * cam.t * cam.u)
        edge = (1 - np.clip(-(n * d[hit]).sum(-1), 0, 1)) ** 2.4
        c += V(255, 168, 92) * (dawn * edge * np.clip(n @ l * 1.4 + 0.1, 0, 1) * (0.35 + 0.65 * ao))[:, None]
        j = np.round(q / A.L)
        t2, r, a = q - j * A.L, np.hypot(u, v), np.arctan2(v, u)
        ga, gs = a / (2 * np.pi) * 76, t2 / 0.135
        row, col = np.round(ga + 80 + j * 7).astype(int), np.round(gs + 60 + j * 13).astype(int)
        block = lit[(row // 5) % 97, (col // 9) % 101] | lit[(row // 3) % 89, (col // 4 + 7) % 83]
        win = (np.abs(ga - np.round(ga)) < 0.25) * (np.abs(gs - np.round(gs)) < 0.31) * lit[row % 97, col % 101] * block * (np.abs(t2) < 4.2) * (np.abs(r - 1.5) < 0.05)
        win = win + 0.10 * block * (np.abs(t2) < 4.2) * (np.abs(r - 1.5) < 0.05)
        rail = (np.abs(np.hypot(np.abs(u) - 0.52, np.abs(v) - 0.52)) < 0.13) * (np.abs((t2 / 1.05 - np.round(t2 / 1.05)) * 1.05) < 0.07) * (np.abs(t2) > 4.8)
        e = V(255, 176, 84) * (win * 1.15 * warm)[:, None] + V(150, 220, 255) * (rail * 0.8)[:, None]
        acc[hit] += c
        alp[hit] += 1
        emi[hit] += e
    k = ss * ss
    out, al, em = img.copy(), np.zeros((H, W, 1), F32), np.zeros((H, W, 3), F32)
    al[yy, xx] = alp / k
    out = out * (1 - al)
    out[yy, xx] += acc / k
    em[yy, xx] = emi / k
    # further away every city is only a spark
    j = np.arange(int(near / A.L) - 1, int(far / A.L) + 1)
    c = A.at(j * A.L)
    x, y, z = cam.at(c)
    b = norm(c)[:, 1] * A.rc
    disc = b * b - (A.rc ** 2 - 1e6)
    seen = ~((disc > 0) & (b < 0) & (ln(c) > -b - np.sqrt(np.maximum(disc, 0)))) & (z > 1)
    far_ = smooth(120, 420, z)
    pts = dots(cam, c[seen], V(255, 190, 108), 0.40 * A.k, (0.04 + 0.85 * far_[seen]) * warm)
    two = seen & (j % 2 == 0)
    red = dots(cam, np.concatenate([A.at(j[two] * A.L, 0, 8.2), A.at(j[two] * A.L, 0, -8.2)]), V(255, 74, 50), 0.10 * A.k, 1.2)
    return out, bloom(em, ((0.6, 1.0), (3, 0.6), (10, 0.5), (38, 0.4))) + bloom(pts, ((0.8, 0.8), (4, 0.5), (16, 0.4), (54, 0.35))) + bloom(red, ((0.8, 1.0), (4, 0.8), (12, 0.4))), al


def view(high, fov, horizon):
    """The same camera as tools/titel.py, in thousandths of the Earth's radius."""
    dip = np.arccos(1 / (1 + high))
    a = dip + np.arctan((0.5 - horizon) * H / (W / 2) * np.tan(np.radians(fov / 2)))
    return Cam((0, 0, 0), (0, -np.sin(a), np.cos(a)), fov)


def ring():
    """2249: Asia at night, and a ring of cities that was not there before."""
    out = os.path.join(os.environ.get('TMP_EARTH', '/tmp'), 'film_asia')
    earth(out, '9 99 0.2 4 62 0.62')
    img = layer(out) + layer(out + '_stad') * 1.15 + layer(out + '_sol') * 0.16
    cam = view(0.2, 62, 0.62)
    img, lights, al = arch_shot(img, cam, Arch(0.2, 43, 84, 21, 4.6), 2, 310, (0.35, -0.10, 1), V(120, 178, 214) / 255 * 0.55, V(90, 130, 160) / 255 * 0.20, 1.0, 1.1, 0.605)
    finish(img, 'c2_1', lights, 3, vig=0.38)


def lagos():
    """2250: morning over West Africa, the first one that belongs to nobody else."""
    out = os.path.join(os.environ.get('TMP_EARTH', '/tmp'), 'film_lagos')
    earth(out, '-3 -9 0.17 58 60 0.60')
    img = layer(out) + layer(out + '_stad') * 1.1 + layer(out + '_sol') * 1.0
    cam = view(0.17, 60, 0.60)
    img, lights, al = arch_shot(img, cam, Arch(0.17, 36, -92, -20, 4.0), 2, 330, (-0.05, -0.36, 1), V(255, 196, 132) / 255 * 1.0, V(90, 130, 160) / 255 * 0.15, 0.8, 2.2, 0.60)
    finish(img, 'c3_1', lights, 3, vig=0.34)


def earth(out, view, world=True):
    """Lets tools/titel.py paint the night side of Earth from another place."""
    if not os.path.exists(f'{out}_{W}.webp'):
        env = dict(os.environ, CAM=view, OUT=f'{out}_{W}', **({'WORLD': '1'} if world else {}))
        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'titel.py'), str(W)], env=env, check=True)


def layer(out):
    """One of the painter's three layers."""
    base, _, kind = out.partition('_stad') if '_stad' in out else out.partition('_sol') if '_sol' in out else (out, '', '')
    end = '_stad' if '_stad' in out else '_sol' if '_sol' in out else ''
    return np.array(Image.open(f'{base}_{W}{end}.webp').convert('RGB')).astype(F32)


if __name__ == '__main__':
    globals()[NAME]()
