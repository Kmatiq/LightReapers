"""Paints the title picture: Earth at night from a low orbit, with the Sun about to rise behind it.

LAND=.../world-atlas/land-50m.json TOWNS=.../cities.json/cities.json python3 tools/titel.py [width]
Three layers in concept/himmel/, all the same shape:
  titel       the night: sky, dark Earth, moonlit clouds, a thin blue edge
  titel_stad  the city lights alone on black, added by the game so they can go out
  titel_sol   what the sunrise adds, also on black
A small width (800) gives a quick draft. Data sets: see concept/himmel/CREDITS.txt.
Other views of the same Earth, used by tools/film.py: CAM moves the camera, OUT names the layers, WORLD=1 adds Asia and West Africa.
"""
import json
import os
import sys
import numpy as np
from scipy.spatial import cKDTree
from brus import *

W = int(sys.argv[1]) if len(sys.argv) > 1 else 2400
H = W * 9 // 16
S = W / 2400  # everything measured in pixels is written for the full size

# the camera: where it hangs, how high (in Earth radii), which way it looks, and where the horizon sits in the picture
CAM_LAT, CAM_LON, HIGH, AZ, FOV, HORIZON = [float(v) for v in os.environ.get('CAM', '31.8 15.5 0.165 -7 60 0.47').split()]
OUT = os.environ.get('OUT', 'himmel/titel')
AIR = 0.0034  # scale height of the air, a bit thicker than real so it can be seen
BETA = np.array([0.055, 0.128, 0.30]) / AIR  # how much red, green and blue the air scatters
MIE = 0.035 / AIR


def unit(lat, lon):
    a, b = np.radians(lat), np.radians(lon)
    return np.stack([np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)], -1)


UP = unit(CAM_LAT, CAM_LON)
EAST = np.cross([0, 0, 1.0], UP)
EAST /= np.linalg.norm(EAST)
NORTH = np.cross(UP, EAST)
C = UP * (1 + HIGH)
T = np.tan(np.radians(FOV / 2))
DIP = np.arccos(1 / (1 + HIGH))
AHEAD = np.cos(np.radians(AZ)) * NORTH + np.sin(np.radians(AZ)) * EAST
PITCH = DIP + np.arctan((0.5 - HORIZON) * H / (W / 2) * T)
F = np.cos(PITCH) * AHEAD - np.sin(PITCH) * UP
R = np.cross(F, UP)
R /= np.linalg.norm(R)
V = np.cross(R, F)


def rays():
    x, y = np.meshgrid((np.arange(W) + 0.5 - W / 2) / (W / 2) * T, (H / 2 - np.arange(H) - 0.5) / (W / 2) * T)
    d = F + x[..., None] * R + y[..., None] * V
    return (d / np.linalg.norm(d, axis=-1, keepdims=True)).astype(np.float32)


D = rays()
B = D @ C
Q = np.sqrt(np.maximum(C @ C - B * B, 1e-9))  # closest distance to the middle of the Earth
HIT = (Q < 1) & (B < 0)
DIST = np.where(HIT, -B - np.sqrt(np.maximum(1 - Q * Q, 0)), 0)
P = C + D * DIST[..., None]
MU = np.where(HIT, -np.einsum('ijk,ijk->ij', D, P), 0)  # 1 straight below, 0 at the horizon


def project(p):
    """Where points on the ground land in the picture, how far away they are and how flat we see them."""
    q = p - C
    far = np.linalg.norm(q, axis=-1)
    z = q @ F
    mu = -np.einsum('ij,ij->i', q / far[:, None], p)
    return (q @ R / z / T + 1) * W / 2, H / 2 - q @ V / z / T * W / 2, far, mu, (z > 0) & (mu > 0.012)


def sun_dir(height, side=0.0):
    """The Sun, `height` degrees over the horizon we see."""
    a = np.radians(height) - DIP
    q = np.cos(np.radians(side)) * AHEAD + np.sin(np.radians(side)) * np.cross(AHEAD, UP)
    return np.cos(a) * q + np.sin(a) * UP


def air(sun, steps=36, top=9.0):
    """Light scattered towards us by the air, one step at a time (single scattering, the usual sky model)."""
    shell = 1 + AIR * top
    disc = B * B - (C @ C - shell * shell)
    into = disc > 0
    a = np.where(into, np.maximum(-B - np.sqrt(np.maximum(disc, 0)), 0), 0)
    b = np.where(HIT, DIST, np.where(into, -B + np.sqrt(np.maximum(disc, 0)), 0))
    ds = np.maximum(b - a, 0) / steps
    cos = D @ sun
    ray = 0.0597 * (1 + cos * cos)
    g = 0.86
    mie = 0.1194 * (1 - g * g) * (1 + cos * cos) / ((2 + g * g) * (1 + g * g - 2 * g * cos) ** 1.5)
    out, depth = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)
    tangent = np.sqrt(2 * np.pi * AIR)  # air along a level line at the ground
    for i in range(steps):
        x = C + D * (a + ds * (i + 0.5))[..., None]
        r = np.linalg.norm(x, axis=-1)
        alt = np.maximum(r - 1, 0)
        rho = np.exp(-alt / AIR) * (1 - smooth(3.5, top, alt / AIR)) * into
        depth += rho * ds
        s = x @ sun
        low = np.sqrt(np.maximum(r * r - s * s, 0)) - 1  # how close to the ground the sunlight passed on its way here
        col = np.where(s > 0, rho * AIR / np.maximum(s / r, 0.06) * 0.9, np.exp(-np.maximum(low, -AIR) / AIR) * tangent)
        lit = smooth(-0.0022, 0.0022, np.where(s > 0, 1, low))
        t = np.exp(-(BETA + MIE * 1.1) * (col + depth)[..., None]) * (lit * rho * ds)[..., None]
        out += t * (BETA * ray[..., None] + MIE * mie[..., None])
    return out, depth


def tone(light, gain, rich=1.25):
    """Squeezes strong light without washing out its colour."""
    x = light * gain
    y = x.max(-1, keepdims=True) + 1e-6
    k = 1 - np.exp(-y)
    c = (x / y) ** rich
    c = c + (1 - c) * smooth(0.82, 1.0, k) ** 2 * 0.85  # only the very strongest goes white
    return 255 * (k * c) ** (1 / 2.2)


def around(width, floor):
    """Strongest in front of the Sun, fading along the edge of the Earth."""
    x = np.abs(np.linspace(-1, 1, W))[None, :, None]
    return floor + (1 - floor) * np.exp(-(x / width) ** 1.6)


BIG = """51.5 -0.1 9|48.86 2.35 11|40.42 -3.7 6.5|41.39 2.17 5|38.72 -9.14 2.9|41.15 -8.61 1.7|39.47 -0.38 1.7|37.39 -5.98 1.5|36.72 -4.42 1|43.26 -2.93 1|41.65 -0.88 .7|37.99 -1.13 .7|37.18 -3.6 .5
38.35 -0.48 .6|42.6 -5.57 .2|41.65 -4.72 .4|43.36 -5.85 .6|43.37 -8.4 .4|42.24 -8.72 .5|37.89 -4.78 .4|36.53 -6.29 .6|40.96 -5.66 .2|43.6 1.44 1.3|44.84 -.58 1.2|45.76 4.84 2.2|43.3 5.37 1.8|43.7 7.27 1|47.22 -1.55 .9|43.61 3.88 .6
50.63 3.07 1.5|48.57 7.75 .7|48.11 -1.68 .5|45.78 3.08 .4|45.19 5.72 .6|50.85 4.35 2|51.22 4.4 1|52.37 4.9 2.4|51.92 4.48 1.8|50.94 6.96 3|51.46 7.01 5|50.11 8.68 2.5|48.78 9.18 2.6|48.14 11.58 2.8|53.55 9.99 2.8|52.52 13.4 4.5
51.34 12.37 1|51.05 13.74 .9|50.08 14.44 2|48.21 16.37 2.6|47.5 19.04 2.9|52.23 21.01 3|50.26 19.02 2.7|50.06 19.94 1.4|47.37 8.54 1.5|46.2 6.14 .9|45.46 9.19 5.2|45.07 7.69 1.8|44.41 8.93 .8|44.49 11.34 1|45.44 12.32 1.2|43.77 11.26 1
41.9 12.5 4.2|40.85 14.27 3.8|41.12 16.87 1|38.12 13.36 1|37.5 15.09 1|39.22 9.12 .4|37.98 23.73 3.5|40.64 22.94 1|44.79 20.45 1.6|45.81 15.98 1|42.7 23.32 1.4|44.43 26.1 2.2|41.01 28.98 15|38.42 27.14 3|39.93 32.86 5|50.45 30.52 3
55.68 12.57 1.9|59.33 18.07 2.2|57.71 11.97 1|55.6 13 .7|59.91 10.75 1.5|60.17 24.94 1.4|53.35 -6.26 1.9|53.48 -2.24 2.8|52.48 -1.9 2.6|53.8 -1.55 1.9|55.86 -4.25 1.8|55.95 -3.19 .8|36.75 3.06 4|35.7 -.63 1.5|36.37 6.61 .9|36.81 10.18 2.4
32.89 13.19 1.2|33.57 -7.59 4.3|34.02 -6.84 1.9|34.03 -5 1.2|31.63 -8 1|35.76 -5.83 1.2|34.74 10.76 .8|35.83 10.64 .7|30.04 31.24 20|31.2 29.92 5.2|32.09 34.78 3.9|33.89 35.5 2.4|33.51 36.28 2.5|31.95 35.93 4"""
# the rest of the world, only for the film pictures
WORLD = """35.68 139.69 37|34.69 135.5 19|35.18 136.9 9|33.59 130.4 5.5|37.57 126.98 25|35.18 129.08 7.7|39.9 116.4 21|39.13 117.2 14|31.23 121.47 28|30.27 120.15 11|32.06 118.8 9|31.3 120.6 8|30.59 114.3 9|29.56 106.55 17|30.57 104.07 16|34.34 108.94 10
34.75 113.63 8|36.65 117 7|36.07 120.38 8|23.13 113.26 19|22.54 114.06 13|22.3 114.17 7.5|23.02 113.75 8|23.02 113.12 7|24.48 118.09 4|26.07 119.3 4|28.23 112.94 6|25.04 102.72 5|22.82 108.32 4|25.03 121.57 7|22.63 120.3 2.8|21.03 105.85 8
10.82 106.63 10|16.05 108.2 1.2|13.76 100.5 15|18.79 98.98 1|16.87 96.2 5.3|21.96 96.09 1.5|11.56 104.92 2.2|17.97 102.6 .9|3.14 101.69 8|1.35 103.82 6|3.6 98.67 2.5|-2.98 104.75 1.7|-6.2 106.85 30|-6.92 107.61 7|-7.25 112.75 6|14.6 120.98 14
23.81 90.41 22|22.36 91.78 5|22.57 88.36 15|28.61 77.21 32|19.08 72.88 21|12.97 77.59 13|13.08 80.27 11|17.39 78.49 10|23.02 72.57 8|18.52 73.86 7|21.17 72.83 7|26.91 75.79 4|26.85 80.95 4|26.45 80.33 3|21.15 79.09 3|25.59 85.14 2.5|22.72 75.86 3
23.26 77.41 2.4|17.69 83.22 2.2|11.02 76.96 2.8|9.93 76.27 3|9.93 78.12 1.7|6.93 79.85 2.4|27.72 85.32 1.5|24.86 67 17|31.55 74.34 13|31.42 73.08 3.6|33.68 73.05 4|26.14 91.74 1.1|20.3 85.82 1.2|16.31 80.44 1|8.52 76.94 1.6
6.52 3.38 21|7.38 3.95 3.8|9.06 7.49 3.8|12 8.52 4.2|4.82 7.05 3.4|6.34 5.62 1.8|6.15 6.79 1.6|6.44 7.5 .9|10.52 7.43 1.2|6.37 2.39 2.4|6.13 1.22 2|5.6 -.19 4.2|6.69 -1.62 3.6|5.36 -4.01 5.7|7.69 -5.03 1|12.37 -1.52 3|12.64 -8 2.9
13.51 2.13 1.4|6.3 -10.8 1.6|8.48 -13.23 1.3|9.64 -13.58 2|14.72 -17.47 3.3|4.05 9.77 4|3.85 11.5 4.3|3.75 8.78 .3|.39 9.45 .9|-4.44 15.27 16|-4.26 15.24 2.5|-8.84 13.23 9|12.13 15.06 1.6"""
if os.environ.get('WORLD'):
    BIG += '\n' + WORLD


def lights():
    """Every town as a scatter of street lamps, the great cities as real carpets, and roads between them."""
    r = np.random.default_rng(77)
    towns = np.array([(float(c['lat']), float(c['lng'])) for c in json.load(open(os.environ['TOWNS']))])
    pos = unit(towns[:, 0], towns[:, 1])
    near = np.linalg.norm(pos - UP, axis=1) < 1.1
    pos = pos[near]
    # where towns stand very close together (France and Germany list every village) each one counts for less
    tree = cKDTree(pos)
    crowd = np.array([len(q) for q in tree.query_ball_point(pos, 0.006)])
    size = np.exp(r.normal(0, 1.05, len(pos))) * 0.16 / np.maximum(crowd, 1) ** 0.42
    big = np.array([[float(v) for v in row.split()] for line in BIG.split('\n') for row in line.split('|')])
    bpos, bpop = unit(big[:, 0], big[:, 1]), big[:, 2]
    pts, val, hot = [], [], []

    def scatter(at, spread, n, each, white):
        """n lamps around every place, denser in the middle."""
        i = np.repeat(np.arange(len(at)), n)
        q = at[i] + r.normal(0, 1, (len(i), 3)) * (np.asarray(spread)[i] * r.random(len(i)) ** 0.7)[:, None]
        pts.append(q / np.linalg.norm(q, axis=1, keepdims=True))
        val.append(np.asarray(each)[i] * np.exp(r.normal(0, 0.7, len(i))))
        hot.append(np.clip(white + r.normal(0, 0.25, len(i)), 0, 1))
    n = np.clip((size * 30).astype(int), 1, 26)
    scatter(pos, 0.0005 + 0.0009 * np.sqrt(size * 6), n, size / n * 5.0, 0.25)
    m = np.clip((bpop * 260).astype(int), 60, 2600)
    scatter(bpos, 0.0011 * np.sqrt(bpop) + 0.0007, m, bpop ** 0.75 / m * 40, 0.42)
    scatter(bpos, 0.0034 * np.sqrt(bpop) + 0.001, m, bpop ** 0.75 / m * 17, 0.2)
    # roads: from every larger town to its nearest larger towns, straight with a slight bend
    hubs = np.concatenate([pos[r.random(len(pos)) < np.clip(size * 0.5, 0, 0.34)], np.repeat(bpos, 1, 0)])
    _, idx = cKDTree(hubs).query(hubs, k=4)
    a, b = np.repeat(np.arange(len(hubs)), 3), idx[:, 1:].ravel()
    gap = np.linalg.norm(hubs[a] - hubs[b], axis=1)
    ok = (gap < 0.034) & (gap > 0.002) & (a < b)
    a, b, gap = a[ok], b[ok], gap[ok]
    k = np.maximum((gap / 0.00055).astype(int), 2)
    i = np.repeat(np.arange(len(a)), k)
    t = r.random(len(i))
    bend = r.normal(0, 0.07, (len(a), 3))[i] * (gap[i] * np.sin(t * np.pi))[:, None]
    q = hubs[a[i]] * (1 - t)[:, None] + hubs[b[i]] * t[:, None] + bend
    pts.append(q / np.linalg.norm(q, axis=1, keepdims=True))
    val.append(np.exp(r.normal(0, 0.5, len(i))) * 0.021)
    hot.append(np.clip(r.normal(0.12, 0.1, len(i)), 0, 1))
    return np.concatenate(pts), np.concatenate(val), np.concatenate(hot)


def splat(land):
    pts, val, hot = lights()
    x, y, far, mu, ok = project(pts)
    ok &= (x > 0) & (x < W - 1) & (y > 0) & (y < H - 1)
    x, y, far, mu, val, hot = x[ok], y[ok], far[ok], mu[ok], val[ok], hot[ok]
    on = land[y.astype(int), x.astype(int)]
    val = val * smooth(0.25, 0.6, on)
    val = val * (0.42 / far) ** 1.15 * np.exp(-0.055 / np.maximum(mu, 0.02)) * (W / 2400) ** 1.4
    warm = np.stack([np.ones_like(hot), 0.50 + 0.28 * hot, 0.15 + 0.42 * hot], -1)
    warm[:, 1] *= 1 - 0.22 * np.exp(-mu * 9)
    warm[:, 2] *= 1 - 0.45 * np.exp(-mu * 9)
    out = np.zeros((H, W, 3), np.float32)
    ix, iy = np.floor(x - 0.5).astype(int), np.floor(y - 0.5).astype(int)
    fx, fy = x - 0.5 - ix, y - 0.5 - iy
    for dx, dy, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        np.add.at(out, (np.clip(iy + dy, 0, H - 1), np.clip(ix + dx, 0, W - 1)), warm * (val * w)[:, None])
    return out


def land_shape():
    """Coastline as a soft mask, drawn directly in the picture so it is sharp close to us."""
    big = 3
    m = np.zeros((H * big, W * big), np.uint8)
    d = json.load(open(os.environ['LAND']))
    sc, tr = d['transform']['scale'], d['transform']['translate']
    arcs = []
    for a in d['arcs']:
        q = np.cumsum(np.array(a, float), 0) * sc + tr
        arcs.append(q)
    # a flat map around the camera, straight up from the ground, then looked up pixel by pixel
    N = 6000
    flat = np.zeros((N, N), np.uint8)
    span = np.sin(DIP * 1.12)

    def ring(ids):
        out = []
        for i in ids:
            q = arcs[i] if i >= 0 else arcs[~i][::-1]
            out.append(q if not out else q[1:])
        q = np.concatenate(out)
        lon, lat = q[:, 0], q[:, 1]
        step = np.maximum(1, (np.hypot(np.diff(lon), np.diff(lat)) / 0.5).astype(int))
        lon = np.concatenate([np.linspace(lon[i], lon[i + 1], step[i], endpoint=False) for i in range(len(step))] + [lon[-1:]])
        lat = np.concatenate([np.linspace(lat[i], lat[i + 1], step[i], endpoint=False) for i in range(len(step))] + [lat[-1:]])
        p = unit(lat, lon)
        return p
    for g in d['objects']['land']['geometries']:
        for poly in (g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]):
            shapes = []
            for ids in poly:
                p = ring(ids)
                z = p @ UP
                e, n = p @ EAST, p @ NORTH
                far = z < np.cos(DIP * 1.3)
                if far.all():
                    continue
                r = np.hypot(e, n) + 1e-9
                k = np.where(z < 0, 1.6 / r, 1)
                shapes.append(np.stack([(e * k / span + 1) * N / 2, (1 - n * k / span) * N / 2], -1).astype(np.int32))
            if shapes:
                cv2.fillPoly(flat, shapes, 255)
    e, n = P @ EAST, P @ NORTH
    mx, my = (e / span + 1) * N / 2, (1 - n / span) * N / 2
    m = cv2.remap(blur(flat.astype(np.float32) / 255, 0.7), mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR)
    return m * HIT


def sky():
    """The game's own first sky, turned down, so the title and the game are the same place."""
    s = np.array(Image.open(os.path.join(ROOT, 'himmel/sky1.webp')).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
    s = s[:, ::-1]
    y = np.linspace(0, 1, H)[:, None, None]
    s = np.clip(s - 7, 0, 255) * 0.62 * (0.62 + 0.38 * smooth(0.0, 0.4, np.abs(np.linspace(-1, 1, W)))[None, :, None])
    r = np.random.default_rng(5)
    out = np.zeros((H, W, 3), np.float32)
    k = int(5200 * S * S) + 600
    x, yy = r.integers(0, W, k), r.integers(0, H, k)
    lum = 26 + 420 * r.random(k) ** 9
    tint = r.random(k)[:, None]
    col = np.where(tint < 0.3, (0.75, 0.9, 1.0), np.where(tint < 0.46, (1.0, 0.82, 0.62), (1.0, 1.0, 1.0)))
    np.add.at(out, (yy, x), col * lum[:, None])
    return s * (1 - 0.35 * y) + out * 0.7 + blur(out, 0.9) * 1.5 + blur(out, 4) * 5


def main():
    land = land_shape()
    pp = tuple(P[..., i] for i in range(3))
    q = tuple(c * HIT for c in pp)
    # clouds: long bands pulled by the wind
    n = [Noise3(210 + i)(q, 6, 5) - 0.5 for i in range(3)]
    w = tuple(c + d * 0.13 for c, d in zip(q, n))
    k = Noise3(214)(w, 7, 9, 0.6) * 0.62 + Noise3(215)(tuple(c + d * 0.05 for c, d in zip(q, n)), 19, 7, 0.6, ridged=True) * 0.42
    where = Noise3(216)(q, 2.6, 3)
    cloud = smooth(0.55, 1.12, k + (where - 0.6) * 0.62) ** 0.9 * HIT
    puff = Noise3(217)(tuple(c + d * 0.03 for c, d in zip(q, n)), 34, 7, 0.62)
    cloud = np.clip(cloud * (0.55 + 0.9 * puff), 0, 1)
    cloud = cloud * (0.45 + 0.55 * smooth(0.05, 0.4, MU))
    relief = cloud - warp(cloud, np.full_like(cloud, -5 * S), np.full_like(cloud, -7 * S))
    ground = Noise3(221)(q, 30, 7, 0.62)
    hills = Noise3(223)(q, 24, 8, 0.6, ridged=True)
    slope = np.clip((hills - warp(hills, np.full_like(hills, -2.2 * S), np.full_like(hills, -3.2 * S))) * 3.2, -1, 1)

    night, depth = air(sun_dir(-7.5))
    dawn, _ = air(sun_dir(0.55))
    veil = np.exp(-depth[..., None] * BETA * 1.2)  # what is left of the ground after the air in front of it

    moon = unit(CAM_LAT + 30, CAM_LON - 55)
    lamb = np.clip(P @ moon, 0, 1) * HIT
    half = moon - D
    half /= np.linalg.norm(half, axis=-1, keepdims=True)
    sheen = np.clip(np.einsum('ijk,ijk->ij', half, P), 0, 1) ** 90 * HIT * (1 - land)
    sea = np.array([5, 12, 20], np.float32) * (0.7 + 0.5 * lamb[..., None]) + sheen[..., None] * np.array([26, 40, 50], np.float32)
    soil = np.array([10, 13, 16], np.float32) * (0.3 + 0.8 * ground[..., None] + 1.1 * slope[..., None]).clip(0.12) * (0.6 + 0.6 * lamb[..., None])
    earth = sea * (1 - land[..., None]) + soil * land[..., None]
    white = np.array([44, 60, 78], np.float32) * (0.34 + 0.5 * lamb[..., None] + np.clip(relief, -0.35, 0.5)[..., None] * 2.2).clip(0.08)
    earth = earth * (1 - cloud[..., None] * 0.9) + white * cloud[..., None] * 0.9
    edge = np.exp(-MU / 0.045)[..., None] * HIT[..., None]  # moonlit air towards the horizon
    high = np.maximum(Q - 1, 0) / AIR
    out = (~HIT & (B < 0))[..., None]
    rim = (np.exp(-high / 1.1) * 1.0 + np.exp(-high / 4.2) * 0.34)[..., None] * out
    blue = np.array([30, 118, 168], np.float32) * (0.62 + 0.38 * around(0.75, 0.0))
    through = np.where(out, np.exp(-depth[..., None] * BETA * 0.5), 1)
    col = np.where(HIT[..., None], earth * (0.35 + 0.65 * veil), sky() * through)
    col = col * (1 - 0.7 * edge) + blue * edge * 0.6 + blue * rim
    col += tone(night, 20, 1.5) * around(0.42, 0.03)
    save(grain(col, 1.2, 3), OUT + '.webp', 84)

    town = splat(land) * (1 - 0.9 * smooth(0.05, 0.8, cloud))[..., None]
    lit = town * 1.0 + blur(town, 1.1 * S) * 1.3 + blur(town, 3.2 * S) * 1.5 + blur(town, 11 * S) * 1.25 + blur(town, 34 * S) * 0.8
    lit = 255 * (1 - np.exp(-lit * float(os.environ.get('TOWNGAIN', 1.5))))
    save(np.clip(lit - 2, 0, 255), OUT + '_stad.webp', 82)

    glow = np.clip((tone(dawn, 3.0, 1.2) @ np.array([0.4, 0.42, 0.18])) / 255, 0, 1) * around(0.36, 0.06)[..., 0]
    more = ramp(glow, [(0, (0, 0, 0)), (0.16, (26, 14, 20)), (0.38, (128, 50, 26)), (0.62, (236, 126, 48)), (0.82, (255, 202, 126)), (1, (255, 246, 226))])
    more = np.maximum(more - tone(night, 20, 1.5) * around(0.42, 0.03) * 0.6, 0)
    more += np.array([20, 96, 150], np.float32) * (np.exp(-high / 1.6)[..., None] * out + edge * 0.7) * around(0.95, 0.1) * 0.9
    # the first light also catches the tops of the clouds near the horizon
    s = sun_dir(0.55)
    ahead = np.clip((D @ s - 0.86) / 0.14, 0, 1)
    warm = (cloud * np.exp(-MU / 0.13) * ahead ** 1.6)[..., None] * np.array([255, 150, 74], np.float32) * (0.5 + 1.2 * np.clip(relief + 0.25, 0, 1)[..., None])
    sea_s = np.clip(np.einsum('ijk,ijk->ij', (s - D) / np.linalg.norm(s - D, axis=-1, keepdims=True), P), 0, 1) ** 220 * (1 - land) * (1 - cloud) * HIT
    more += warm * 1.5 + sea_s[..., None] * np.array([255, 170, 90], np.float32) * 0.55 * np.exp(-MU / 0.3)[..., None]
    save(np.clip(more - 1.5, 0, 255), OUT + '_sol.webp', 80)
    x, y, *_ = project_dir(s)
    print('the Sun is at', round(x / W, 4), round(y / H, 4))


def project_dir(d):
    z = d @ F
    return (d @ R / z / T + 1) * W / 2, H / 2 - d @ V / z / T * W / 2


if __name__ == '__main__':
    main()
