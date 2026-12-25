"""Paints flat maps of the planets for the game to wrap around its balls: concept/himmel/p_*.webp.

python3 tools/planeter.py [names]
Earth needs two free data sets once (land from Natural Earth, towns from GeoNames), unpacked from npm:
  LAND=.../world-atlas/land-50m.json TOWNS=.../cities.json/cities.json python3 tools/planeter.py earth
"""
import json
import os
import sys
import numpy as np
from brus import *

W, H = 1024, 512
P, LON, LAT = ball(W, H)


def pull(p, seed, freq, amount, octaves=5):
    """Move every point a little, so shapes curl instead of being round."""
    n = [Noise3(seed + i)(p, freq, octaves) - 0.5 for i in range(3)]
    q = [c + d * amount for c, d in zip(p, n)]
    r = np.sqrt(sum(c * c for c in q))
    return tuple(c / r for c in q)


def put(name, col, q=86, height=None):
    """The colours, and for rocky worlds a height map in the lower half, so the Sun can light real slopes."""
    col = grain(col, 0.8, 5)
    if height is not None:
        h = height - blur(height, 60)
        h = np.clip(0.5 + h / (np.percentile(np.abs(h), 99.6) * 2), 0, 1) * 255
        col = np.concatenate([col, np.repeat(h[..., None], 3, -1)], 0)
    save(col, f'himmel/p_{name}.webp', q)


def spot(lon, lat, r):
    """Angular distance to a point on the ball, 0 in the middle and 1 at the edge of the spot."""
    a, b = np.radians(lon), np.radians(lat)
    d = P[0] * np.cos(b) * np.cos(a) + P[1] * np.cos(b) * np.sin(a) + P[2] * np.sin(b)
    return np.arccos(np.clip(d, -1, 1)) / np.radians(r)


def craters(h, seed, n, big, rays=0):
    """Bowls with a raised rim, many small and few large, old ones worn down. Returns the height and the thrown-out dust."""
    r, dust = np.random.default_rng(seed), np.zeros_like(h)
    for i in range(n):
        lat = np.degrees(np.arcsin(r.uniform(-1, 1)))
        size = 0.7 + (big - 0.7) * r.random() ** 6 if i >= rays else r.uniform(0.8, 2.6)
        lon = r.uniform(0, 360)
        d = spot(lon, lat, size)
        m = d < 2.6
        dd = d[m]
        fresh = 1.0 if i < rays else r.uniform(0.25, 1.0)
        deep = size ** 0.75 * 0.09
        bowl = -np.clip(1 - dd * dd, 0, 1) ** 0.8 + 0.34 * np.exp(-((dd - 1.02) / 0.2) ** 2) + 0.14 * np.exp(-(dd - 1).clip(0) * 2.2) * (dd > 1)
        if size > 3.5:
            bowl = np.maximum(bowl, -0.62) + 0.25 * np.exp(-(dd / 0.14) ** 2)  # flat floor and a peak in the middle
        h[m] = h[m] * (1 - 0.55 * (dd < 1) * fresh) + bowl * deep * fresh
        if i < rays:
            far = d < 11
            a = np.arctan2(LAT[far] - np.radians(lat), (np.mod(LON[far] - np.radians(lon) + np.pi, 2 * np.pi) - np.pi) * np.cos(np.radians(lat)))
            k = r.integers(7, 12)
            dust[far] += np.exp(-d[far] / 2.4) * (0.3 + 0.7 * (0.5 + 0.5 * np.sin(a * k + 2 * np.sin(a * 3 + r.random() * 6))) ** 2.5) * 0.9
    return h, dust


def mercury():
    n = Noise3(3)(pull(P, 5, 2.2, 0.35), 2.0, 7)
    h, dust = craters((Noise3(9)(P, 5, 7) - 0.5) * 0.22, 11, 900, 9, 12)
    k = np.clip(n * 0.7 + (Noise3(8)(P, 9, 6, 0.6) - 0.5) * 0.3 + dust * 0.5 + 0.06, 0, 1)
    put('mercury', ramp(k, [(0, (62, 53, 48)), (0.35, (112, 97, 86)), (0.7, (168, 149, 132)), (1, (240, 226, 208))]), height=h)


def moon():
    seas, edge = np.zeros_like(LAT), (Noise3(23)(P, 3.2, 7, 0.58) - 0.5) * 0.9
    for lon, lat, r in ((165, 33, 19), (190, 26, 14), (205, 10, 14), (222, 0, 15), (232, 17, 9), (120, 20, 24), (135, -5, 22), (150, -20, 11), (172, -21, 9), (212, -14, 9), (110, -10, 13), (20, 25, 8), (330, -28, 7)):
        seas = np.maximum(seas, 1 - smooth(0.72, 1.12, spot(lon, lat, r) + edge * 0.55))
    h, dust = craters((Noise3(29)(P, 6, 7) - 0.5) * 0.2 * (1 - seas * 0.7), 31, 950, 8, 8)
    k = np.clip(0.74 - seas * 0.3 + (Noise3(33)(P, 6, 7, 0.6) - 0.5) * 0.36 + dust * 0.45, 0, 1)
    put('moon', ramp(k, [(0, (62, 64, 70)), (0.35, (112, 113, 118)), (0.7, (172, 171, 170)), (1, (246, 245, 240))]), height=h)


def ceres():
    h, dust = craters((Noise3(43)(P, 4, 7) - 0.5) * 0.3, 47, 620, 13, 4)
    k = np.clip(0.42 + (Noise3(41)(P, 2.6, 7) - 0.5) * 0.6 + dust * 0.35, 0, 1)
    col = ramp(k, [(0, (48, 45, 43)), (0.5, (104, 97, 90)), (1, (184, 174, 160))])
    glow = np.exp(-spot(120, 20, 4) ** 2 * 2) + 0.7 * np.exp(-spot(127, 22, 2.4) ** 2 * 2)
    put('ceres', col + glow[..., None] * np.array([150, 170, 175]), height=h)


def venus():
    q = pull(P, 51, 1.4, 0.55)
    lat = LAT + (Noise3(53)(q, 1.8, 6) - 0.5) * 1.2 + 0.32 * np.cos(LON * 1 + 0.6) * np.cos(LAT)
    k = 0.5 + 0.28 * np.sin(lat * 6.0) + (Noise3(57)((q[0], q[1], q[2] * 3.2), 2.2, 7) - 0.5) * 0.75
    put('venus', ramp(np.clip(k, 0, 1), [(0, (138, 88, 44)), (0.35, (206, 152, 88)), (0.7, (242, 206, 146)), (1, (255, 242, 210))]))


def mars():
    q = pull(P, 61, 1.5, 0.5, 6)
    n, fine = Noise3(63)(q, 1.5, 8, 0.55), Noise3(67)(pull(P, 68, 4, 0.2), 5, 7)
    dark = smooth(0.5, 0.66, n) * (1 - smooth(0.8, 1.25, np.abs(LAT))) * (0.75 + 0.5 * fine)
    h, _ = craters((Noise3(69)(P, 5, 8) - 0.5) * 0.5, 71, 420, 6, 0)
    k = np.clip(0.62 + (fine - 0.5) * 0.46 - dark * 0.5, 0, 1)
    col = ramp(k, [(0, (54, 26, 20)), (0.3, (112, 54, 34)), (0.62, (188, 100, 56)), (0.85, (224, 146, 92)), (1, (248, 196, 142))])
    # the great canyon, and the volcanoes west of it with Tharsis among them
    can = np.abs(LAT + 0.16 + (Noise3(73)(P, 5, 5) - 0.5) * 0.28 + 0.03 * np.sin(LON * 7))
    along = smooth(np.radians(262), np.radians(276), LON) * (1 - smooth(np.radians(312), np.radians(330), LON))
    col *= (1 - 0.5 * np.exp(-(can / 0.026) ** 2) * along)[..., None]
    h -= np.exp(-(can / 0.03) ** 2) * along * 0.8
    for lon, lat, r in ((226, 18, 7), (247, 1, 4.2), (251, -8, 4.2), (239, 11, 4.6)):
        d = spot(lon, lat, r)
        col += (np.exp(-d * d * 1.2) * 0.3)[..., None] * np.array([150, 100, 70])
        h += np.exp(-d * d * 1.5) * 1.1 * r / 7 - np.exp(-(d / 0.17) ** 2) * 0.9
    edge = (Noise3(77)(P, 4, 6) - 0.5) * 0.22
    ice = np.maximum(smooth(1.24, 1.32, LAT + edge), smooth(1.3, 1.36, -LAT + edge))
    col = col * (1 - ice[..., None]) + np.array([244, 240, 236]) * ice[..., None]
    haze = smooth(1.0, 1.35, np.abs(LAT))[..., None] * 0.22 * (1 - ice[..., None])
    put('mars', col * (1 - haze) + np.array([214, 178, 160]) * haze, height=h * (1 - ice * 0.8))


def swirl(col, seed, rounds, force, freq, shear=0.0, keep=1.0):
    """Lets the colours of a gas planet flow along whirls, many small steps at a time."""
    a = Noise3(seed)((P[0], P[1], P[2] * 2.6), freq, 2, 0.4)
    gy, gx = np.gradient(a)
    c = np.cos(LAT) + 0.12
    vx, vy = gy * W * force / c, -gx * H * force * 2
    vx, vy = (vx + shear * np.sin(LAT * 22) * c) * keep, vy * keep
    x0, y0 = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    pad = 64
    for _ in range(rounds):
        big = cv2.copyMakeBorder(col, pad, pad, pad, pad, cv2.BORDER_WRAP)
        big[:pad], big[-pad:] = big[pad:pad + 1], big[-pad - 1:-pad]
        col = cv2.remap(big, (x0 + vx + pad).astype(np.float32), np.clip(y0 + vy, 0, H - 1).astype(np.float32) + pad, cv2.INTER_CUBIC)
    return col


def bands(stops, seed, wobble):
    """Colour by latitude, a little uneven around the planet."""
    q = (P[0], P[1], P[2] * 5)
    s = np.sin(LAT) + (Noise3(seed)(q, 2.4, 6) - 0.5) * wobble
    return ramp(s, stops)


def jupiter():
    c = dict(z=(238, 222, 194), w=(250, 242, 226), b=(172, 112, 72), d=(126, 74, 50), t=(204, 160, 116), g=(120, 112, 110))
    col = bands([(-1, c['g']), (-0.82, (146, 130, 120)), (-0.7, c['t']), (-0.62, c['z']), (-0.54, c['t']), (-0.46, c['w']), (-0.38, c['z']), (-0.33, c['b']), (-0.2, c['d']), (-0.12, c['b']), (-0.07, c['w']),
                 (0.05, c['w']), (0.1, c['b']), (0.17, c['d']), (0.27, c['b']), (0.33, c['z']), (0.44, c['w']), (0.5, c['t']), (0.57, c['z']), (0.64, c['t']), (0.76, (150, 132, 120)), (1, c['g'])], 81, 0.05)
    streak = Noise3(83)((P[0], P[1], P[2] * 13), 1.7, 8, 0.62) - 0.5
    col = col * (1 + streak[..., None] * 0.62)
    x = (np.mod(LON - np.radians(300) + np.pi, 2 * np.pi) - np.pi) * np.cos(LAT)
    y = LAT + np.radians(21)
    spot_d = np.hypot(x / np.radians(12.5), y / np.radians(7))
    pale = np.exp(-((spot_d - 1.25) / 0.24) ** 2)[..., None]
    col = col * (1 - pale * 0.75) + np.array([246, 234, 212]) * pale * 0.75
    red = (1 - smooth(0.7, 1.05, spot_d))[..., None]
    col = col * (1 - red) + (np.array([194, 92, 58]) * (0.86 + 0.24 * np.sin(spot_d * 9 + np.arctan2(y, x))[..., None])) * red
    calm = np.clip(1 - np.exp(-(spot_d / 1.5) ** 2), 0, 1)  # the great storm keeps its shape
    col = swirl(col.astype(np.float32), 85, 16, 0.006, 5, 0.9, calm)
    col = swirl(col, 87, 9, 0.0045, 10, 0.5, calm)
    for lon in (40, 78, 118, 160, 205, 236):  # the string of small white storms
        d = np.hypot((np.mod(LON - np.radians(lon) + np.pi, 2 * np.pi) - np.pi) * np.cos(LAT) / np.radians(3.4), (LAT + np.radians(34)) / np.radians(2.2))
        col += (np.exp(-d * d) * 60 - np.exp(-((d - 1.5) / 0.3) ** 2) * 26)[..., None]
    put('jupiter', col, 88)


def saturn():
    col = bands([(-1, (132, 118, 92)), (-0.8, (170, 150, 112)), (-0.6, (212, 188, 140)), (-0.42, (196, 166, 118)), (-0.25, (232, 210, 162)), (-0.08, (246, 230, 190)), (0.08, (250, 236, 200)), (0.2, (226, 196, 142)),
                 (0.36, (206, 172, 120)), (0.5, (228, 202, 152)), (0.66, (190, 164, 118)), (0.82, (156, 146, 122)), (0.94, (118, 124, 118)), (1, (92, 104, 108))], 91, 0.03)
    col = col * (1 + (Noise3(93)((P[0], P[1], P[2] * 12), 2.6, 6, 0.55) - 0.5)[..., None] * 0.26)
    put('saturn', swirl(col.astype(np.float32), 95, 14, 0.01, 6, 0.2))


def uranus():
    col = bands([(-1, (120, 178, 190)), (-0.4, (150, 212, 218)), (0.1, (164, 220, 224)), (0.6, (182, 228, 230)), (1, (198, 234, 234))], 97, 0.08)
    put('uranus', col * (1 + (Noise3(99)((P[0], P[1], P[2] * 6), 1.6, 5) - 0.5)[..., None] * 0.1))


def neptune():
    col = bands([(-1, (22, 44, 122)), (-0.6, (34, 74, 176)), (-0.3, (48, 104, 214)), (0, (60, 126, 232)), (0.35, (44, 98, 208)), (0.7, (30, 66, 162)), (1, (20, 40, 112))], 101, 0.08)
    col = col * (1 + (Noise3(103)((P[0], P[1], P[2] * 7), 2.4, 6) - 0.5)[..., None] * 0.4)
    d = np.hypot((np.mod(LON - 2.2 + np.pi, 2 * np.pi) - np.pi) * np.cos(LAT) / np.radians(13), (LAT - np.radians(18)) / np.radians(6.5))
    col *= (1 - 0.5 * np.exp(-d ** 2.4))[..., None]
    q = (P[0], P[1], P[2] * 11)
    wisp = smooth(0.62, 0.95, Noise3(107)(q, 1.5, 7, 0.55)) * smooth(0.45, 0.62, Noise3(106)(P, 1.6, 4)) * np.exp(-((np.abs(LAT) - 0.5) / 0.3) ** 2)
    wisp += np.exp(-((d - 1.05) / 0.22) ** 2) * 0.5 * (1 - smooth(10, 20, np.degrees(LAT))) * Noise3(108)(q, 4, 5)
    col = swirl(col.astype(np.float32), 111, 14, 0.012, 6, 0.25)
    put('neptune', col + np.clip(wisp, 0, 1)[..., None] * np.array([140, 158, 165]))


def land_mask():
    t = json.load(open(os.environ['LAND']))
    (sx, sy), (tx, ty) = t['transform']['scale'], t['transform']['translate']
    arcs = []
    for arc in t['arcs']:
        a = np.cumsum(np.array(arc, np.float64), 0)
        arcs.append(np.stack([a[:, 0] * sx + tx, a[:, 1] * sy + ty], 1))
    k = 4
    m = np.zeros((H * k, W * k), np.uint8)

    def fill(rings):
        """Outlines that cross the date line are laid out in one piece and drawn three times, once per lap."""
        out = []
        for ids in rings:
            a = np.concatenate([(arcs[i] if i >= 0 else arcs[~i][::-1])[0 if j == 0 else 1:] for j, i in enumerate(ids)])
            lon = np.degrees(np.unwrap(np.radians(a[:, 0])))
            a = np.stack([lon, a[:, 1]], 1)
            if abs(lon[-1] - lon[0]) > 180:  # goes all the way round: Antarctica
                a = np.concatenate([a, [[lon[-1], -90], [lon[0], -90]]])
            out.append(a)
        for lap in (-360, 0, 360):
            cv2.fillPoly(m, [np.stack([(a[:, 0] + lap + 180) / 360 * W * k, (90 - a[:, 1]) / 180 * H * k], 1).round().astype(np.int32) for a in out], 255)

    def walk(g):
        if g['type'] == 'GeometryCollection':
            for q in g['geometries']:
                walk(q)
        elif g['type'] == 'Polygon':
            fill(g['arcs'])
        else:
            for poly in g['arcs']:
                fill(poly)
    walk(t['objects']['land'])
    return cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def at(lon, lat, rx, ry, rough_edge):
    """A soft patch on the real map, lon and lat in degrees."""
    x = (np.mod(np.degrees(LON) - 180 - lon + 180, 360) - 180) * np.cos(np.radians(lat)) / rx
    y = (np.degrees(LAT) - lat) / ry
    return 1 - smooth(0.55, 1.15, np.hypot(x, y) + rough_edge)


def earth():
    land = land_mask()
    lat = np.degrees(LAT)
    n, fine = Noise3(121)(pull(P, 122, 3, 0.25), 3.2, 8, 0.55), Noise3(125)(P, 9, 6, 0.6)
    e = (n - 0.5) * 0.9
    dry = np.zeros_like(land)
    for a in ((12, 23, 32, 10), (45, 24, 14, 10), (58, 31, 12, 7), (72, 28, 6, 5), (62, 42, 16, 6), (88, 40, 14, 5), (104, 43, 14, 6), (-110, 33, 9, 9), (-104, 26, 6, 6), (133, -25, 17, 9), (21, -24, 8, 8), (-69, -24, 4, 9), (-68, -42, 5, 9), (46, 6, 6, 7)):
        dry = np.maximum(dry, at(*a, e))
    wet = np.zeros_like(land)
    for a in ((-62, -5, 17, 12), (22, 0, 14, 7), (108, 0, 20, 9), (102, 18, 10, 9), (-85, 14, 8, 7), (-52, -24, 9, 8), (-83, 36, 12, 9), (10, 50, 18, 8), (115, 28, 9, 7), (140, 37, 6, 7), (145, -6, 9, 5), (78, 14, 6, 8)):
        wet = np.maximum(wet, at(*a, e))
    north = smooth(48, 58, lat + e * 14) * (1 - smooth(64, 70, lat + e * 10))
    tundra = smooth(62, 70, lat + e * 10)
    high = np.zeros_like(land)
    for a in ((86, 32, 15, 5), (72, 38, 6, 5), (-113, 46, 7, 12), (-106, 39, 5, 6), (-71, -18, 4, 12), (-70, -36, 3, 12), (10, 46, 6, 2.4), (43, 41, 6, 2.6), (95, 50, 10, 5), (39, 9, 5, 6), (-150, 62, 10, 3.5)):
        high = np.maximum(high, at(*a, e))

    def mix(c, k, to):
        return c * (1 - k[..., None]) + np.array(to, np.float32) * k[..., None]
    col = np.zeros((H, W, 3), np.float32) + np.array([104, 112, 62], np.float32)
    col = mix(col, north, (52, 76, 44))
    col = mix(col, np.clip(wet, 0, 1), (38, 78, 34))
    col = mix(col, dry, (212, 172, 112))
    col = mix(col, tundra * 0.9, (134, 132, 112))
    col = mix(col, high * 0.6, (142, 118, 90))
    peaks = Noise3(127)(P, 14, 5, 0.6, ridged=True)
    col *= (1 - high * 0.35 * (1 - peaks))[..., None]
    snow = np.maximum(smooth(0.62, 0.78, peaks) * high * 0.8 * smooth(8, 40, np.abs(lat)), smooth(70, 78, lat + e * 12))
    snow = np.maximum(snow, at(-42, 72, 16, 13, e * 0.5))
    snow = np.maximum(snow, smooth(64, 69, -lat))
    col *= (0.72 + 0.56 * fine)[..., None]
    col = mix(col, np.clip(snow, 0, 1), (240, 245, 250))
    shelf = np.clip(blur(land, 5) * 1.7, 0, 1)
    sea = ramp(np.clip(shelf * 0.75 + (n - 0.5) * 0.2, 0, 1), [(0, (8, 26, 62)), (0.5, (14, 52, 96)), (1, (38, 112, 138))])
    col = sea * (1 - land[..., None]) + col * land[..., None]
    pack = smooth(74, 79, lat + e * 10)  # floating ice in the north
    col = mix(col, pack * (1 - land) * 0.92, (228, 238, 246))
    put('earth', col, 88)

    q = pull(P, 131, 2.0, 0.55, 6)
    big = Noise3(133)((q[0], q[1], q[2] * 1.7), 2.1, 9, 0.6)
    thread = Noise3(137)(pull((q[0], q[1], q[2] * 2.4), 139, 4, 0.22), 5.2, 7, 0.62, ridged=True)
    where = -0.02 + 0.1 * np.exp(-((lat - 6) / 8) ** 2) + 0.1 * np.exp(-((np.abs(lat) - 54) / 14) ** 2) - 0.12 * np.exp(-((np.abs(lat) - 24) / 10) ** 2)
    k = big * 0.66 + thread * 0.42 + where
    for lon, la, r, turn in ((212, 20, 9, 1), (148, 46, 15, 1), (326, 54, 15, 1), (62, -22, 9, -1)):  # low pressure pulls the clouds into arms
        d = spot(lon, la, r)
        x = (np.mod(LON - np.radians(lon) + np.pi, 2 * np.pi) - np.pi) * np.cos(LAT)
        a = np.arctan2(LAT - np.radians(la), x)
        arm = 0.5 + 0.5 * np.cos(2 * a * turn + 6.5 * np.log(d + 0.16) + (big - 0.5) * 7)
        near = np.exp(-(d / 0.75) ** 2)
        k = k * (1 - near * 0.7) + near * (0.44 + 0.34 * arm + 0.26 * (thread - 0.5)) - 0.4 * np.exp(-(d / 0.05) ** 2)
    cloud = smooth(0.5, 0.94, k) ** 1.15 * 0.98
    lights = np.zeros((H * 2, W * 2), np.float32)
    for c in json.load(open(os.environ['TOWNS'])):
        x, y = (float(c['lng']) + 180) / 360 * W * 2, (90 - float(c['lat'])) / 180 * H * 2
        lights[min(H * 2 - 1, int(y)), int(x) % (W * 2)] += 1
    # compare every town with the land around it, or Europe becomes one white patch
    near, far = blur(np.minimum(lights, 8), 1.1), blur(lights, 9)
    glow = near / (0.12 + far * 1.5) * smooth(0.0, 0.05, far) * (0.35 + 0.65 * smooth(0.0, 0.5, far)) + 0.22 * smooth(0.05, 1.1, far)
    lights = cv2.resize(np.clip(glow, 0, 1.4).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
    lights = np.clip(lights * (0.7 + 0.6 * fine) * np.clip(land * 1.5, 0, 1), 0, 1)
    water = (1 - land) * (1 - pack)
    grey = np.concatenate([cloud, lights, water], 0) * 255
    save(np.repeat(grey[..., None], 3, -1), 'himmel/p_earth2.webp', 84)


def ring():
    """Saturn's ring from above, with the gaps in the right places."""
    n = 720
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    r = np.hypot(x - n / 2 + 0.5, y - n / 2 + 0.5) / (n / 2)
    rr = np.linspace(0, 1, 4096)
    g = np.random.default_rng(5)
    fine = sum(np.interp(rr, np.linspace(0, 1, k), g.random(k)) * a for k, a in ((40, 0.4), (130, 0.34), (420, 0.26)))
    # inner edge 0.52, dark gap 0.862 to 0.89, outer edge 0.995, thin gap near the outer edge
    body = smooth(0.515, 0.55, rr) * (1 - smooth(0.985, 1.0, rr)) * (0.24 + 0.76 * smooth(0.6, 0.68, rr))
    body *= 1 - 0.94 * smooth(0.85, 0.86, rr) * (1 - smooth(0.888, 0.898, rr))
    body *= 1 - 0.85 * np.exp(-((rr - 0.968) / 0.0035) ** 2)
    alpha = np.clip(body * (0.42 + 0.78 * fine), 0, 1)
    tone = np.clip(0.35 + 0.65 * fine + 0.2 * (rr - 0.7), 0, 1)
    col = ramp(np.interp(r, rr, tone), [(0, (120, 100, 74)), (0.5, (204, 178, 134)), (1, (250, 234, 200))])
    a = np.interp(r, rr, alpha) * (r < 1)
    save(np.dstack([col, a * 255]), 'himmel/p_ring.webp', 86)


if __name__ == '__main__':
    for name in sys.argv[1:] or ['mercury', 'venus', 'moon', 'mars', 'ceres', 'jupiter', 'saturn', 'uranus', 'neptune', 'ring']:
        globals()[name]()
