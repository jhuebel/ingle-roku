#!/usr/bin/env python3
"""Draws the sidebar icons: line icons with a gold accent.

Each icon is two white-on-transparent PNGs that the apps tint at run time:
  nav_<name>.png      the main strokes (cream, gold when current, dark on the gold highlight)
  nav_<name>_acc.png  the accent strokes (gold, or the same colour as the main ones when highlighted)
The same script lives in both the Android TV and Roku repos.

  python3 tools/make_nav_icons.py OUT_DIR [SIZE]
"""
import sys, os
from PIL import Image, ImageDraw

OUT = sys.argv[1]
SIZE = int(sys.argv[2]) if len(sys.argv) > 2 else 96
S = 4                      # supersampling
BASE, ACC, CLEAR = (255, 0, 0), (0, 255, 0), (0, 0, 0)

def make(draw_fn, name):
    px = SIZE * S
    im = Image.new("RGB", (px, px), (0, 0, 0))
    d = ImageDraw.Draw(im)
    k = px / 24.0
    W = 1.9
    def line(pts, c, w=W):
        P = [(x * k, y * k) for x, y in pts]
        d.line(P, fill=c, width=int(w * k), joint="curve")
        r = w * k / 2
        for x, y in (P[0], P[-1]):
            d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    def poly(pts, c, fill=False, w=W):
        if fill: d.polygon([(x * k, y * k) for x, y in pts], fill=c)
        else: line(pts + [pts[0], pts[1]], c, w)
    def ring(cx, cy, r, c, w=W):
        d.ellipse(((cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k), outline=c, width=int(w * k))
    def disc(cx, cy, r, c):
        d.ellipse(((cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k), fill=c)
    def rrect(x0, y0, x1, y1, c, fill=False, w=W, r=1.0):
        if fill: d.rounded_rectangle((x0 * k, y0 * k, x1 * k, y1 * k), r * k, fill=c)
        else: d.rounded_rectangle((x0 * k, y0 * k, x1 * k, y1 * k), r * k, outline=c, width=int(w * k))
    draw_fn(line, poly, ring, disc, rrect, d, k)
    im = im.resize((SIZE, SIZE), Image.LANCZOS)
    r, g, _ = im.split()
    for suffix, chan in (("", r), ("_acc", g)):
        out = Image.new("RGBA", (SIZE, SIZE), (255, 255, 255, 0))
        out.putalpha(chan)
        out.save(os.path.join(OUT, f"nav_{name}{suffix}.png"))

def home(line, poly, ring, disc, rrect, d, k):
    poly([(3.5, 11), (12, 3.5), (20.5, 11), (18.5, 11), (18.5, 20.5), (5.5, 20.5), (5.5, 11)], BASE)
    rrect(10, 14, 14, 20.5, ACC, fill=True, r=.5)
def books(line, poly, ring, disc, rrect, d, k):
    rrect(4, 5.5, 8.5, 19.5, BASE, r=.8); rrect(9.8, 3.5, 14.3, 19.5, BASE, r=.8)
    poly([(15.5, 6.5), (19, 5.8), (21.4, 18.2), (17.8, 19)], BASE)
    line([(3, 21.7), (22, 21.7)], ACC)
def series(line, poly, ring, disc, rrect, d, k):
    rrect(4, 4.5, 20, 8.5, BASE, r=.8); rrect(4, 15.5, 20, 19.5, BASE, r=.8)
    rrect(4, 10, 20, 14, ACC, fill=True, r=.8)
def authors(line, poly, ring, disc, rrect, d, k):
    ring(12, 8, 3.8, BASE)
    d.arc((4 * k, 14 * k, 20 * k, 30 * k), 180, 360, fill=BASE, width=int(1.9 * k))
    line([(4, 22), (20, 22)], BASE)
def collections(line, poly, ring, disc, rrect, d, k):
    poly([(3, 6), (9.5, 6), (11.5, 8.5), (21, 8.5), (21, 19), (3, 19)], BASE)
    line([(3, 12.5), (21, 12.5)], ACC, 1.5)
def search(line, poly, ring, disc, rrect, d, k):
    ring(10, 10, 6, BASE, 2.2); line([(14.6, 14.6), (20.5, 20.5)], ACC, 2.6)
def stats(line, poly, ring, disc, rrect, d, k):
    rrect(4, 13, 8, 20.5, ACC, fill=True, r=.8); rrect(10, 8, 14, 20.5, BASE, r=.8); rrect(16, 3.5, 20, 20.5, BASE, r=.8)
def settings(line, poly, ring, disc, rrect, d, k):
    import math
    for i in range(8):
        t = i * math.pi / 4
        line([(12 + 7.4 * math.cos(t), 12 + 7.4 * math.sin(t)), (12 + 10 * math.cos(t), 12 + 10 * math.sin(t))], BASE, 2.8)
    ring(12, 12, 7, BASE, 2.2); ring(12, 12, 2.6, ACC, 1.9)
def switch(line, poly, ring, disc, rrect, d, k):
    line([(4, 9), (19, 9)], BASE); line([(15, 5), (19.5, 9), (15, 13)], BASE)
    line([(20, 16), (5, 16)], ACC); line([(9, 12), (4.5, 16), (9, 20)], ACC)
def signout(line, poly, ring, disc, rrect, d, k):
    line([(10, 4), (4, 4), (4, 20), (10, 20)], BASE)
    line([(9, 12), (20, 12)], ACC); line([(16, 8), (20.5, 12), (16, 16)], ACC)
def library(line, poly, ring, disc, rrect, d, k):
    poly([(2.8, 9), (12, 3.5), (21.2, 9)], BASE)
    for x in (6, 12, 18): line([(x, 11), (x, 17.5)], BASE, 2)
    line([(3, 20.5), (21, 20.5)], ACC)
def chevron(line, poly, ring, disc, rrect, d, k):
    line([(6, 9), (12, 15), (18, 9)], BASE, 2.4)

def playing(line, poly, ring, disc, rrect, d, k):
    ring(12, 12, 9, BASE)
    poly([(10, 8), (10, 16), (16, 12)], ACC, fill=True)
def play(line, poly, ring, disc, rrect, d, k):
    poly([(7, 4.5), (7, 19.5), (19.5, 12)], BASE, fill=True)
def pause(line, poly, ring, disc, rrect, d, k):
    rrect(6, 4.5, 10.5, 19.5, BASE, fill=True, r=.8); rrect(13.5, 4.5, 18, 19.5, BASE, fill=True, r=.8)

def check(line, poly, ring, disc, rrect, d, k):
    line([(5.5, 12.5), (10, 17), (18.5, 7)], BASE, 2.6)
def plus(line, poly, ring, disc, rrect, d, k):
    line([(12, 5), (12, 19)], BASE, 2.6); line([(5, 12), (19, 12)], BASE, 2.6)
def restart(line, poly, ring, disc, rrect, d, k):
    d.arc((5 * k, 5 * k, 19 * k, 19 * k), 320, 250, fill=BASE, width=int(2.2 * k))
    poly([(9.4, 1.9), (9.4, 8.9), (14.4, 5.4)], ACC, fill=True)

os.makedirs(OUT, exist_ok=True)
for fn, name in ((home, "home"), (books, "books"), (series, "series"), (authors, "authors"), (collections, "collections"),
                 (search, "search"), (stats, "stats"), (settings, "settings"), (switch, "switch"), (signout, "signout"),
                 (library, "library"), (chevron, "chevron"), (playing, "playing"), (play, "play"), (pause, "pause"), (check, "check"), (restart, "restart"), (plus, "plus")):
    make(fn, name)

if len(sys.argv) > 3 and sys.argv[3] == "pill":      # Roku: the gold highlight behind the focused row
    W, H, k = 484, 54, 4
    pill = Image.new("RGBA", (W * k, H * k), (255, 255, 255, 0))
    ImageDraw.Draw(pill).rounded_rectangle((0, 0, W * k - 1, H * k - 1), H * k // 2, fill=(255, 255, 255, 255))
    pill.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, "nav_pill.png"))

if len(sys.argv) > 3 and sys.argv[3] == "pill":      # Roku: the round play/pause button on the mini player
    D, k = 64, 4
    disc = Image.new("RGBA", (D * k, D * k), (255, 255, 255, 0))
    ImageDraw.Draw(disc).ellipse((0, 0, D * k - 1, D * k - 1), fill=(255, 255, 255, 255))
    disc.resize((D, D), Image.LANCZOS).save(os.path.join(OUT, "nav_disc.png"))
