"""Shared helpers for the scripts that paint skies, planets and fire: noise, colour and saving."""
import os
import cv2
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'concept')


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def fbm(w, h, cells, octaves, seed, gain=0.5, ridged=False):
    """Flat cloud noise, 0 to 1. `cells` is the number of large shapes across the height."""
    r, out, amp, total = np.random.default_rng(seed), np.zeros((h, w), np.float32), 1.0, 0.0
    for o in range(octaves):
        n = cells * 2 ** o
        gh, gw = int(np.ceil(n)) + 4, int(np.ceil(n * w / h)) + 4
        if n > h:
            break
        lat = r.random((gh, gw), np.float32)
        s = h / n
        ox, oy = r.random() * s, r.random() * s
        big = cv2.resize(lat, (int(gw * s), int(gh * s)), interpolation=cv2.INTER_CUBIC)
        layer = big[int(s + oy):int(s + oy) + h, int(s + ox):int(s + ox) + w]
        if ridged:
            layer = 1 - np.abs(layer * 2 - 1)
        out += layer * amp
        total += amp
        amp *= gain
    out /= total
    return np.clip((out - 0.5) * 1.5 + 0.5, 0, 1)


def warp(img, dx, dy):
    h, w = img.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return cv2.remap(img, x + dx.astype(np.float32), y + dy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def blur(img, s):
    return cv2.GaussianBlur(img, (0, 0), s)


class Noise3:
    """Smooth noise in space, so a ball can be painted without seams or a pinched pole."""

    def __init__(self, seed, n=32):
        self.n, self.v = n, np.random.default_rng(seed).random((n, n, n)).astype(np.float32)

    def __call__(self, p, freq, octaves=6, gain=0.5, ridged=False):
        out, amp, total = np.zeros(p[0].shape, np.float32), 1.0, 0.0
        for o in range(octaves):
            f, s = freq * 2 ** o, o * 7.31
            v = map_coordinates(self.v, [(c * f + s + 100).ravel() for c in p], order=3, mode='grid-wrap').reshape(p[0].shape)
            if ridged:
                v = 1 - np.abs(v * 2 - 1)
            out += v * amp
            total += amp
            amp *= gain
        return np.clip((out / total - 0.5) * 1.6 + 0.5, 0, 1)


def ball(w, h):
    """Points on a ball for every pixel of a flat map (longitude across, latitude down)."""
    lon = (np.arange(w) + 0.5) / w * 2 * np.pi
    lat = np.pi / 2 - (np.arange(h) + 0.5) / h * np.pi
    lon, lat = np.meshgrid(lon, lat)
    return (np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)), lon, lat


def ramp(t, stops):
    """Colour along a list of (position, (r, g, b))."""
    xs = [s[0] for s in stops]
    return np.stack([np.interp(t, xs, [s[1][c] for s in stops]) for c in range(3)], -1).astype(np.float32)


def grain(img, amount, seed=1):
    """Fine grain, or dark gradients show bands."""
    n = np.random.default_rng(seed).normal(0, amount, img.shape[:2]).astype(np.float32)
    return img + n[..., None]


def save(img, name, quality=82, **kw):
    path = os.path.join(ROOT, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    a = np.clip(img, 0, 255).astype(np.uint8)
    Image.fromarray(a).save(path, quality=quality, method=6, **kw)
    print(f'{name}  {a.shape[1]}x{a.shape[0]}  {os.path.getsize(path) // 1024} KB')
