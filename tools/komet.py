"""Paints the comet that crosses the map now and then: concept/himmel/komet.webp

The picture lies on its side: the head is at (HX, middle) and the tails stream to the right. The game turns it so
that the tails point away from the Sun, and adds it to the sky ('lighter'), so black means nothing.
There are two tails, as on a real comet: a thin blue one of gas, straight and stringy, and a wide pale gold one
of dust that bends a little.

    python3 tools/komet.py
"""
import numpy as np
from brus import blur, fbm, save, smooth, warp

W, H, HX = 1280, 512, 150


def strings(cells, stretch, seed, octaves=5):
    """Noise pulled out along the tail."""
    n = fbm(max(64, W // stretch), H, cells, octaves, seed, 0.6)
    import cv2
    return cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)


def main():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = x - HX, y - H / 2
    u = np.clip(dx / (W - HX), 0, 1)

    # dust: a wide fan that bends downwards and fades slowly, with faint stripes across the fan
    bend = 74 * u ** 1.7
    wide = 10 + 150 * u ** 0.84
    v = (dy - bend) / wide
    dust = np.exp(-np.abs(v) ** 1.9 * 1.7) * smooth(-0.012, 0.03, dx / W) * (1 - u) ** 1.15 / (1 + 1.1 * u)
    fan = np.arctan2(dy - bend * 0.6, dx + 40)
    rays = 0.5 + 0.5 * np.sin(fan * 130 + 9 * fbm(W, H, 3, 3, 5)) * smooth(0.05, 0.4, u)
    cloud = fbm(W, H, 4, 6, 11, 0.55)
    dust *= 0.4 + 0.62 * cloud + 0.3 * rays

    # gas: thin blue threads that wave a little and are pulled off the head in knots
    wave = 7 * np.sin(u * 13 + 0.6) * u + 5 * np.sin(u * 31 + 2) * u ** 1.5
    gas = np.zeros((H, W), np.float32)
    for off, w0, w1, a in ((-0.05, 2.4, 10, 1), (-0.075, 1.2, 4, 0.6), (-0.105, 1.6, 6, 0.6), (-0.028, 1.1, 4, 0.5), (0.0, 1.5, 7, 0.6), (-0.14, 1, 4, 0.4), (-0.17, 1.2, 6, 0.32), (0.022, 1, 3, 0.4), (0.05, 1.2, 6, 0.3)):
        line = dy - (off * dx + wave)
        gas += a * np.exp(-(line / (w0 + w1 * u)) ** 2)
    knots = strings(14, 7, 23)
    gas *= (0.3 + 1.25 * smooth(0.3, 0.8, knots)) * smooth(-0.004, 0.02, dx / W) * (1 - u) ** 1.0 / (1 + 1.2 * u)

    # the head: a small hard light in a soft ball of gas, brighter on the side that meets the Sun
    r = np.hypot(dx * (1 + 0.35 * (dx < 0)), dy)
    coma = 1.5 * np.exp(-(r / 13) ** 1.3) + 0.55 * np.exp(-(r / 42) ** 1.15) + 0.16 * np.exp(-(r / 95) ** 1.2)
    bow = np.exp(-((np.hypot(dx + 4, dy) - 46) / 9) ** 2) * smooth(10, -40, dx) * 0.07
    core = 1.6 * np.exp(-(r / 5.2) ** 2)

    c = np.zeros((H, W, 3), np.float32)
    for amount, col in ((dust * 1.25, (1.0, 0.82, 0.56)), (gas * 0.62, (0.36, 0.72, 1.0)), (coma * 0.72 + bow, (0.6, 0.98, 0.94)), (core, (1, 1, 1))):
        c += amount[..., None] * np.array(col, np.float32)
    c += blur(c, 14) * 0.22
    c = 1 - np.exp(-c * 1.25)

    # nothing may show at the edge of the picture
    edge = smooth(0, 46, x) * smooth(0, 60, W - 1 - x) * smooth(0, 40, y) * smooth(0, 40, H - 1 - y)
    c *= edge[..., None]
    save(c * 255, 'himmel/komet.webp', 88)


main()
