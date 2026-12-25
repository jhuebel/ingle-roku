#!/usr/bin/env python3
"""Draws the soft pictures the Mirrie Dancers screensaver moves around (needs numpy and Pillow).

  python3 tools/make_aurora.py OUT_DIR

Each is a colour picture with a transparent background, made small because the apps scale
them up (they are blurry by design, and small pictures use little memory on a Roku):
  aurora_ribbon_a/b    a long wavy ribbon, green with violet fringes / teal into green
  aurora_curl_a/b      the same, with deeper curls, for the substorm
  aurora_beams         columns rising from a pink base through green to violet
  aurora_corona        rays seen from underneath, spiralling out of a bright centre
  aurora_vortex        ribbons bent into a swirl
The same script lives in the Roku and Android TV repos.
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageFilter

OUT = sys.argv[1]
GREEN = np.array([55, 225, 135.]); TEAL = np.array([40, 185, 195.]); VIOLET = np.array([150, 90, 215.])
PINK = np.array([235, 85, 175.]); RED = np.array([205, 60, 80.]); WHITE = np.array([235, 245, 235.])

def grid(w, h):
    return np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h))

def soft(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)

def mix(a, b, t):
    t = np.clip(t, 0, 1)[..., None]
    return a * (1 - t) + b * t

def save(name, col, alpha, blur=1.2):
    """col: HxWx3 colours 0..255 (not premultiplied); alpha: HxW 0..1."""
    a = np.clip(alpha, 0, 1)
    img = np.dstack([np.clip(col, 0, 255), a * 255]).astype("uint8")
    im = Image.fromarray(img, "RGBA")
    if blur:
        r, g, b, al = im.split()
        im = Image.merge("RGBA", [x.filter(ImageFilter.GaussianBlur(blur)) for x in (r, g, b, al)])
    im.save(os.path.join(OUT, name + ".png"), optimize=True)

def ribbon(name, w, h, base, amp, f, ph, L, warp, pal, sf, seed):
    u, v = grid(w, h)
    yc = base + amp * np.sin(2 * math.pi * u * f + ph + warp * np.sin(2 * math.pi * u * f * 1.7 + ph)) \
        + 0.025 * np.sin(2 * math.pi * u * f * 3.3 + ph * 2)
    d = yc - v
    I = np.where(d > 0, np.exp(-d / (L * 1.5)), np.exp(d / 0.2))
    st = 0.9 + 0.1 * np.sin(u * sf + 3 * np.sin(u * 5 + seed)) * np.sin(u * sf * 0.37 + seed)
    col = mix(mix(pal[0], pal[1], d / 0.05 + 0.5), pal[2], (d - 0.06) / 0.22)
    edge = soft(u * 6) * soft((1 - u) * 6) * soft(v / 0.4) * soft((1 - v) / 0.25)      # fade out at every edge
    save(name, col, I * st * edge * 0.75, 11)

def beams(name, w, h):
    u, v = grid(w, h); rng = np.random.RandomState(2)
    hh = np.interp(u[0], np.linspace(0, 1, 7), rng.uniform(.55, .95, 7))
    base = 0.93 + 0.02 * np.sin(u[0] * 9)
    t = (base[None, :] - v) / hh[None, :]
    I = np.where(t > 0, np.clip(1 - t, 0, 1) ** 1.8, np.exp(t / 0.12))
    I *= 0.88 + 0.12 * np.sin(u * 40 + 3 * np.sin(u * 7)) ** 2
    col = mix(mix(PINK, GREEN, t / 0.25), mix(VIOLET, RED, (t - 0.75) / 0.25), (t - 0.5) / 0.3)
    I *= soft(u * 6) * soft((1 - u) * 6) * soft(v / 0.35)
    save(name, col, I * 0.85, 9)

def corona(name, n):
    u, v = grid(n, n); dx, dy = u - 0.5, v - 0.5
    r = np.hypot(dx, dy) + 1e-4; a = np.arctan2(dy, dx) + 4.4 * r
    rays = (0.5 + 0.5 * np.sin(a * 6 + 2.0 * np.sin(a * 2))) ** 0.9
    I = ((0.15 + rays) * np.exp(-r * 3.4) * (1 - np.exp(-r * 28)) * 0.95 + 0.9 * np.exp(-r * 38))
    I *= np.clip((0.5 - r) / 0.18, 0, 1) ** 1.5
    t = 0.5 + 0.5 * np.sin(a * 2 + r * 6)
    col = mix(mix(VIOLET, GREEN, t * 1.6), WHITE, np.exp(-r * 28))
    save(name, col, I * 0.85, 7)

def vortex(name, n):
    u, v = grid(n, n); cx = cy = 0.5
    r = np.hypot(u - cx, v - cy); a = np.arctan2(v - cy, u - cx)
    a2 = a + 5.0 * np.exp(-r / 0.16)
    x2 = r * np.cos(a2) + cx; y2 = r * np.sin(a2) + cy
    out = np.zeros((n, n)); colsum = np.zeros((n, n, 3))
    for base, amp, f, ph, L, sc in ((0.5, 0.12, 0.8, 0.5, 0.10, 1.0), (0.36, 0.10, 1.2, 2.0, 0.08, .8), (0.64, 0.10, 1.0, 3.5, 0.08, .7)):
        yc = base + amp * np.sin(2 * math.pi * x2 * f + ph + 0.5 * np.sin(2 * math.pi * x2 * f * 1.7 + ph))
        d = yc - y2
        I = np.where(d > 0, np.exp(-d / (L * 1.4)), np.exp(d / 0.09)) * sc
        col = mix(mix(TEAL, GREEN, d / 0.04 + 0.5), VIOLET, (d - 0.05) / 0.2)
        out += I; colsum += I[..., None] * col
    col = colsum / np.maximum(out, 1e-3)[..., None]
    out *= np.clip((0.5 - r) / 0.16, 0, 1) ** 1.5
    save(name, col, out * 0.8, 8)

os.makedirs(OUT, exist_ok=True)
W, H = 1100, 210
ribbon("aurora_ribbon_a", W, H, 0.62, 0.12, 1.1, 0.5, 0.30, 0.4, (TEAL, GREEN, VIOLET), 60, 1.0)
ribbon("aurora_ribbon_b", W, H, 0.60, 0.10, 1.5, 2.3, 0.26, 0.5, (TEAL, TEAL, GREEN), 52, 2.0)
ribbon("aurora_curl_a", W, H, 0.62, 0.14, 2.3, 0.2, 0.30, 1.4, (TEAL, GREEN, VIOLET), 45, 3.0)
ribbon("aurora_curl_b", W, H, 0.60, 0.13, 2.9, 3.1, 0.26, 1.6, (GREEN, GREEN, VIOLET), 40, 4.0)
beams("aurora_beams", 960, 320)
corona("aurora_corona", 550)
vortex("aurora_vortex", 650)
