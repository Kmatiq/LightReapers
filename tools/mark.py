"""Paints the two landing sites, Mars and Triton: the ground in the bowl, the plateau above it and the cliff between them.

Everything is a height map with a low sun on it, so dunes, stones and craters throw shadows that agree with each other and with the
shadows the game draws (SUN in the expedition engine). Run `python3 tools/mark.py [mars|triton|veil]`; writes concept/himmel/mark_*.webp and dis.webp.
"""
import sys
import cv2
import numpy as np
from brus import fbm, warp, blur, smooth, save

SUN = np.array([0.62, 0.78]) / np.hypot(0.62, 0.78)   # the way the light travels across the ground
TILT = {'mars': np.tan(np.radians(24)), 'triton': np.tan(np.radians(21))}
CLIFF = 50.0                                          # how high the plateau stands above the bowl, in world units


def outline(xs, ys):
    """How far inside the bowl a point is, in world units. The same curve as blobPath in the engine."""
    s, v = 5, []
    for _ in range(2):
        s = s * 16807 % 2147483647
        v.append(s / 2147483647 * 2 * np.pi)
    a = np.arange(720) / 720 * 2 * np.pi
    f = 1 + 0.08 * np.sin(a * 3 + v[0]) + 0.05 * np.sin(a * 7 + v[1])
    pts = np.stack([np.cos(a) * 420 * f, np.sin(a) * 350 * f], -1)
    px = xs[0, 1] - xs[0, 0]
    img = np.zeros(xs.shape, np.uint8)
    cv2.fillPoly(img, [np.round((pts - [xs[0, 0], ys[0, 0]]) / px * 16).astype(np.int32)], 1, shift=4)
    return (cv2.distanceTransform(img, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - img, cv2.DIST_L2, 5)) * px


def tfbm(n, cells, octaves, seed, gain=0.5):
    """Cloud noise that can be laid side by side without a seam."""
    r, out, amp, tot = np.random.default_rng(seed), np.zeros((n, n), np.float32), 1.0, 0.0
    for o in range(octaves):
        c = cells * 2 ** o
        if c > n // 2:
            break
        lat = np.pad(r.random((c, c)).astype(np.float32), 4, mode='wrap')
        s = n / c
        big = cv2.resize(lat, (int(round((c + 8) * s)),) * 2, interpolation=cv2.INTER_CUBIC)
        k = int(round(4 * s))
        out += big[k:k + n, k:k + n] * amp
        tot += amp
        amp *= gain
    return np.clip((out / tot - 0.5) * 1.5 + 0.5, 0, 1)


def shifted(a, dx, dy, wrap):
    h, w = a.shape
    return cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP if wrap else cv2.BORDER_REPLICATE)


def cast(H, px, tilt, reach, wrap):
    """1 where something towards the sun stands in the way; softer the further away it stands."""
    out, d = np.zeros_like(H), px
    while d < reach:
        occ = shifted(H, SUN[0] * d / px, SUN[1] * d / px, wrap) - d * tilt - H
        out = np.maximum(out, np.clip(occ / (0.25 + 0.075 * d) + 0.4, 0, 1))
        d += max(px, d * 0.045)
    return out


def rocks(H, mask, px, spots, seed, wrap):
    """Stones with flat faces: each is what is left when a handful of tilted planes have cut a lump."""
    r, (h, w) = np.random.default_rng(seed), H.shape
    for x, y, size in spots:
        m = int(size * 1.7 / px) + 2
        yy, xx = np.mgrid[-m:m + 1, -m:m + 1].astype(np.float32) * px
        k, a0, sq = r.integers(6, 10), r.random() * 6.28, r.uniform(0.62, 1)
        turn = r.random() * 6.28
        u, v = xx * np.cos(turn) + yy * np.sin(turn), (-xx * np.sin(turn) + yy * np.cos(turn)) / sq
        z = np.full(xx.shape, size * r.uniform(0.42, 0.8), np.float32) + (u * r.uniform(-0.25, 0.25) + v * r.uniform(-0.25, 0.25))
        for i in range(k):
            a = a0 + (i + r.uniform(-0.3, 0.3)) / k * 6.28
            z = np.minimum(z, (size * r.uniform(0.74, 1.08) - (u * np.cos(a) + v * np.sin(a))) * r.uniform(0.7, 2.2))
        ix, iy = int(round(x / px)), int(round(y / px))
        js, is_ = np.arange(iy - m, iy + m + 1), np.arange(ix - m, ix + m + 1)
        if wrap:
            js, is_ = js % h, is_ % w
            ok = np.ones(z.shape, bool)
        else:
            ok = ((js >= 0) & (js < h))[:, None] & ((is_ >= 0) & (is_ < w))[None, :]
            js, is_ = np.clip(js, 0, h - 1), np.clip(is_, 0, w - 1)
        J, I = np.meshgrid(js, is_, indexing='ij')
        J, I, Z = J[ok], I[ok], z[ok]
        up = Z > 0
        J, I, Z = J[up], I[up], Z[up]
        g = H[J, I]
        H[J, I] = np.maximum(g, g * 0.5 + Z)
        mask[J, I] = np.maximum(mask[J, I], np.clip(Z / 0.8, 0, 1))


def crater(H, X, Y, x, y, r, deep):
    d = np.hypot(X - x, Y - y) / r
    H += np.where(d < 1, (d * d - 1) * deep + deep * 0.35, deep * 0.35 * np.exp(-((d - 1) / 0.38) ** 2)) * (d < 3)


def light(H, px, tilt, sh, wrap):
    gx = (shifted(H, -1, 0, wrap) - shifted(H, 1, 0, wrap)) / (2 * px)
    gy = (shifted(H, 0, -1, wrap) - shifted(H, 0, 1, wrap)) / (2 * px)
    n = 1 / np.sqrt(gx * gx + gy * gy + 1)
    c, s = 1 / np.hypot(1, tilt), tilt / np.hypot(1, tilt)
    sun = np.clip((gx * SUN[0] + gy * SUN[1]) * n * c + n * s, 0, None)
    return sun / s * (1 - sh), n


def paint(kind, H, stone, rim, px, seed, wrap, noise):
    tilt = TILT[kind]
    tall = H + (smooth(2, -7, rim + (noise(26, 4, seed + 44) - 0.5) * 16) * CLIFF * (0.5 + noise(7, 5, seed + 45)) if rim is not None else 0)
    sh = cast(tall.astype(np.float32), px, tilt, 175, wrap)
    if rim is not None:
        sh = np.clip(blur(sh, 1.1), 0, 1) * 0.94
    sun, up = light(H.astype(np.float32), px, tilt, sh, wrap)
    n1, n2 = noise(5, 6, seed + 40), noise(60, 4, seed + 41)
    ao = np.clip(1 - (blur(H, 5 / px) - H) * 0.11, 0.45, 1.12)
    if rim is not None:
        ao = ao * (1 - 0.5 * np.exp(-np.clip(rim, 0, None) / 16))
    if kind == 'mars':
        sand = np.array([0.50, 0.225, 0.145]) * (1 - n1[..., None]) + np.array([0.70, 0.365, 0.225]) * n1[..., None]
        dark = smooth(0.52, 0.72, noise(4, 5, seed + 46))[..., None]        # black sand, blown into the hollows
        sand = sand * (1 - dark * 0.42) + np.array([0.23, 0.15, 0.145]) * dark * 0.42
        rock = np.array([0.27, 0.215, 0.22]) * (0.75 + 0.5 * n2[..., None])
        alb = sand * (0.9 + 0.2 * n2[..., None]) * (1 - stone[..., None]) + rock * stone[..., None]
        # dust gathers on whatever lies flat
        alb += (sand - alb) * (stone * smooth(0.86, 0.99, up) * 0.55)[..., None]
        key, sky = np.array([1.0, 0.80, 0.60]), np.array([0.36, 0.38, 0.56])
        k, f = 0.96, 0.82
    else:
        a, b, p = np.array([0.55, 0.62, 0.72]), np.array([0.74, 0.78, 0.84]), np.array([0.76, 0.66, 0.70])
        ice = a * (1 - n1[..., None]) + b * n1[..., None]
        n3 = smooth(0.5, 0.75, noise(3, 4, seed + 43))[..., None]
        ice = ice * (1 - n3 * 0.55) + p * n3 * 0.55
        rock = np.array([0.36, 0.45, 0.58]) * (0.75 + 0.5 * n2[..., None])
        alb = ice * (0.93 + 0.14 * n2[..., None]) * (1 - stone[..., None] * 0.75) + rock * stone[..., None] * 0.75
        key, sky = np.array([0.86, 0.92, 1.0]), np.array([0.19, 0.28, 0.48])
        k, f = 0.62, 0.72
    lit = np.clip(sun, 0, 2.6)[..., None] ** 0.86
    out = alb * (key * k * lit + sky * f * (ao * (0.55 + 0.45 * up))[..., None])
    # a cool edge of sky on faces that lean towards the sunrise
    out += np.array([0.10, 0.16, 0.19] if kind == 'mars' else [0.12, 0.17, 0.22]) * (stone * smooth(1.25, 2.3, sun))[..., None]
    return out, sh, sun


def finish(img, seed, lift=1.0, grain=0.016):
    r = np.random.default_rng(seed)
    img = np.clip(img * lift, 0, None)
    img = 1 - np.exp(-img * 1.28)                      # bright parts roll off instead of burning out
    g = r.normal(0, grain, img.shape[:2])
    return np.clip(img + g[..., None] * (0.35 + img), 0, 1) * 255


def dunes(X, Y, w1, w2, dirx, diry, length, height):
    """Wind ripples: a gentle climb and a steep drop, bent by the noise."""
    u = (X * dirx + Y * diry) / length + (w1 - 0.5) * 5.2 + (w2 - 0.5) * 0.9
    f = u - np.floor(u)
    return np.where(f < 0.72, f / 0.72, (1 - f) / 0.28) ** 1.25 * height


def ground(kind):
    px, seed = 0.625, 11 if kind == 'mars' else 23
    w, h = 1600, 1344
    X, Y = np.meshgrid((np.arange(w) + 0.5 - w / 2) * px, (np.arange(h) + 0.5 - h / 2) * px)
    X, Y = X.astype(np.float32), Y.astype(np.float32)
    rim = outline(X, Y).astype(np.float32)
    noise = lambda c, o, s: fbm(w, h, c, o, s)
    r = np.random.default_rng(seed)
    H, stone = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    H += (noise(3, 5, seed) - 0.5) * 30 + (noise(40, 4, seed + 1) - 0.5) * 1.5
    H += np.clip(1 - rim / 46, 0, 1) ** 2 * 13
    if kind == 'mars':
        field = smooth(0.47, 0.72, noise(4, 4, seed + 2)) * (0.35 + 0.65 * smooth(0.35, 0.6, noise(22, 3, seed + 9)))
        H += dunes(X, Y, noise(3, 3, seed + 3), noise(14, 3, seed + 4), 0.35, 0.94, 11, 1.25) * (0.1 + 0.9 * field)
        H += (noise(16, 5, seed + 10) - 0.5) * 4.6
        # one long dune that the wind has drawn through the bowl
        bend = 150 + 88 * np.sin(X / 145 + 0.7) + (noise(4, 3, seed + 5) - 0.5) * 70
        d = Y - bend
        H += np.where(d < 0, np.exp(-(d / 95) ** 2), np.exp(-(d / 20) ** 2)) * 14 * smooth(-420, -190, X) * (1 - smooth(230, 430, X))
        for x, y, q, dp in [(-236, -20, 46, 12), (214, -112, 33, 9), (-70, 232, 22, 6.5), (300, 72, 18, 5.5), (-150, 118, 13, 4), (96, -196, 25, 7), (22, 128, 9, 3), (168, 26, 11, 3.4)]:
            crater(H, X, Y, x, y, q, dp)
    else:
        # the melon-skin ground of Triton: round pits, shoulder to shoulder
        pts = r.random((260, 2)) * [w * px * 1.1, h * px * 1.1] - [w * px * 0.55, h * px * 0.55]
        wx, wy = (noise(6, 3, 61) - 0.5) * 60, (noise(6, 3, 62) - 0.5) * 60
        d1, d2 = np.full(H.shape, 1e9, np.float32), np.full(H.shape, 1e9, np.float32)
        for x, y in pts:
            d = np.hypot(X + wx - x, (Y + wy - y) * 1.15)
            d2 = np.where(d < d1, d1, np.minimum(d2, d))
            d1 = np.minimum(d1, d)
        cell = np.clip((d2 - d1) / 26, 0, 1)
        H += (1 - cell) ** 2 * 4.4 * (0.2 + 0.8 * noise(3, 3, seed + 6)) + (noise(14, 5, seed + 10) - 0.5) * 4
        # two long double ridges where the ice has cracked and frozen again
        for sx, sy, o, amp in [(0.93, -0.36, -96, 1.0), (0.42, 0.91, 214, 0.8)]:
            d = np.abs(X * sx * 0 + X * -sy + Y * sx - o + (noise(3, 3, seed + 7) - 0.5) * 120)
            H += (np.exp(-((d - 9) / 5) ** 2) * 6 - np.exp(-(d / 5) ** 2) * 5) * amp
    spots = []
    while len(spots) < 95:                             # boulders, most of them at the foot of the cliff
        x, y = r.random() * w, r.random() * h
        q = rim[int(y), int(x)]
        if q > -10 and r.random() < np.exp(-max(q, 0) / 26) + 0.012 and np.hypot(X[0, int(x)], Y[int(y), 0]) > 150:
            spots.append((x * px, y * px, (5 + 19 * r.random() ** 1.6) * (1 if q < 60 else 0.6)))
    while len(spots) < 900:                            # and pebbles
        x, y = r.random() * w, r.random() * h
        q = rim[int(y), int(x)]
        if q > -4 and r.random() < np.exp(-max(q, 0) / 60) * 0.9 + 0.13:
            spots.append((x * px, y * px, 0.9 + 3.4 * r.random() ** 3))
    rocks(H, stone, px, spots, seed + 8, False)
    out, sh, sun = paint(kind, H, stone, rim, px, seed, False, noise)
    if kind == 'triton':
        # soot from the geysers, all blown the same way
        for x, y, L, q in [(-190, -70, 360, 30), (120, 118, 300, 24), (-250, 176, 260, 17)]:
            u, v = (X - x) * 0.86 + (Y - y) * 0.51, -(X - x) * 0.51 + (Y - y) * 0.86
            wide = q * (0.35 + 1.5 * np.clip(u / L, 0, 1)) * (0.7 + 0.6 * noise(7, 4, seed + 12))
            s = np.exp(-(v / wide) ** 2) * smooth(-6, 14, u) * (1 - smooth(L * 0.35, L, u)) * (0.45 + 0.75 * noise(16, 4, seed + 13))
            out *= 1 - np.clip(s, 0, 1)[..., None] * np.array([0.74, 0.7, 0.62])
    save(finish(out, seed, 1.12 if kind == 'mars' else 1.0), f'himmel/mark_{kind}.webp', 80)


def plateau(kind):
    n, px, seed = 1024, 0.75, 31 if kind == 'mars' else 37
    noise = lambda c, o, s: tfbm(n, c, o, s)
    r = np.random.default_rng(seed)
    H, stone = (noise(3, 5, seed) - 0.5) * 44 + (noise(48, 4, seed + 1) - 0.5) * 2, np.zeros((n, n), np.float32)
    # broken slabs: steps in the rock that the wind has swept clean
    st = noise(4, 5, seed + 2) * 7
    H += (np.floor(st) + smooth(0.55, 1.0, st - np.floor(st))) * 4.2
    spots = [(r.random() * n * px, r.random() * n * px, r.uniform(5, 17)) for _ in range(70)] + [(r.random() * n * px, r.random() * n * px, 0.9 + 3.6 * r.random() ** 3) for _ in range(900)]
    rocks(H, stone, px, spots, seed + 8, True)
    edge = smooth(0.62, 0.9, st - np.floor(st)) * (1 - smooth(0.93, 1.0, st - np.floor(st)))
    out, sh, sun = paint(kind, H, np.maximum(stone, edge * 0.8), None, px, seed, True, noise)
    save(finish(out, seed, 1.02 if kind == 'mars' else 0.9), f'himmel/mark_{kind}_topp.webp', 76)


def cliff(kind):
    """The wall itself, lit from above: broken ledges, gullies and loose stone at the foot. Repeats sideways."""
    n, h, seed = 1024, 160, 53 if kind == 'mars' else 59
    px = 0.31
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None] * np.ones((1, n), np.float32)
    big, mid, fine = tfbm(n, 6, 5, seed)[:h], tfbm(n, 24, 5, seed + 1)[200:200 + h], tfbm(n, 90, 3, seed + 2)[400:400 + h]
    gully = 1 - np.abs(tfbm(n, 9, 4, seed + 3)[600:601] * 2 - 1)                   # the same all the way down: water and wind cut straight
    st = y * 3.1 + (big - 0.5) * 2.6
    ledge = np.floor(st) + smooth(0.5, 1.0, st - np.floor(st))
    H = (ledge * 2.4 + (big - 0.5) * 16 + (mid - 0.5) * 7 + (fine - 0.5) * 1.6 - smooth(0.72, 1.0, gully) * 7 + smooth(0.62, 1, y) ** 2 * 9).astype(np.float32)
    gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * px)
    gy = np.gradient(H, px, axis=0)
    nz = 1 / np.sqrt(gx * gx + gy * gy + 1)
    d = np.clip((gx * 0.45 + gy * 0.9) * nz * 0.62 + nz * 0.62, 0, 1.6)
    ao = np.clip(1 - (blur(H, 9) - H) * 0.1, 0.35, 1.2)
    base = np.array([0.46, 0.235, 0.175]) if kind == 'mars' else np.array([0.44, 0.56, 0.72])
    dust = np.array([0.70, 0.385, 0.25]) if kind == 'mars' else np.array([0.80, 0.86, 0.94])
    k = smooth(0.55, 1.1, d)[..., None] * 0.6
    img = (base * (1 - k) + dust * k) * (0.22 + 1.05 * d * ao)[..., None] * (1.12 - 0.5 * y)[..., None]
    save(finish(img, seed, 1.15, 0.02), f'himmel/mark_{kind}_kant.webp', 80)


def veil():
    """Thin drifting dust and mist: white, with the shape in the transparency. Repeats both ways."""
    n = 512
    a, b, c = tfbm(n, 3, 6, 71, 0.55), tfbm(n, 3, 4, 72), tfbm(n, 3, 4, 73)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    v = cv2.remap(np.tile(a, (3, 3)), x + n + (b - 0.5) * 210, y + n + (c - 0.5) * 90, cv2.INTER_LINEAR)
    v = smooth(0.34, 0.92, v) ** 1.25
    out = np.zeros((n, n, 4), np.float32) + 255
    out[..., 3] = v * 255
    save(out, 'himmel/dis.webp', 60, alpha_quality=60)


if __name__ == '__main__':
    for kind in sys.argv[1:] or ['mars', 'triton', 'veil']:
        if kind == 'veil':
            veil()
        else:
            ground(kind)
            plateau(kind)
            cliff(kind)
