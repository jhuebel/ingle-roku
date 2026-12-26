#!/usr/bin/env python3
"""Draw Ingle's brand art with Pillow: app icon (3 sizes), splash (2 sizes), the sign-in and stats panels,
the screensaver's shelf, and the copy of the icon the README shows.

    python3 -I tools/make_brand.py

The logo is a gold thistle between two thin gold lines, above a shelf of books (Black Watch navy, green and black-green, with gilt bands) on a
walnut shelf, on a deep Black Watch navy. It is drawn again in the Android TV app (tools/make_icons.py there); keep the two in step.
The name is set in Noto Serif Bold and the rest in Noto Sans Bold.
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "src" / "images"
NIGHT = (11, 19, 33); GLOW = (30, 58, 84); INK = (5, 9, 16)
GOLD = (214, 174, 92); CREAM = (244, 239, 224); WALNUT = (91, 58, 30)
# Black Watch: navy, forest green, black-green and a lighter slate blue; the spine bands are gilt
BOOK_COLOURS = [(33, 58, 102), (34, 78, 56), (20, 34, 30), (58, 84, 128)]
BOOKS = [(330, 560, 150), (505, 440, 120), (650, 620, 170), (845, 500, 130), (1000, 380, 160), (1185, 560, 120), (1330, 470, 150), (1505, 590, 125)]
HEIGHT = 875      # the logo's height in the design's own units (it is 1660 wide)
SHIFT = 175       # the books and shelf stand this far down, to leave room for the thistle above them
SERIF = "/usr/share/fonts/google-noto/NotoSerif-Bold.ttf"  # the name only
SANS = "/usr/share/fonts/google-noto/NotoSans-Bold.ttf"    # everything else


def lighten(c, f): return tuple(min(255, int(v + (255 - v) * f)) for v in c)
def darken(c, f): return tuple(int(v * (1 - f)) for v in c)


def line(d, pts, colour, width):
    d.line(pts, fill=colour, width=int(max(1, width)), joint="curve")
    r = width / 2
    for x, y in (pts[0], pts[-1]): d.ellipse((x - r, y - r, x + r, y + r), fill=colour)


def thistle(d, cx, by, u, k):
    """A thistle in one flat colour: stem, two spiky leaves, a crosshatched bulb and a fan of petals. `by` is the foot of the stem."""
    def P(x, y): return ((cx + x * u) * k, (by + y * u) * k)
    line(d, [P(0, 0), P(0, -1.1)], GOLD, .13 * u * k)
    for s in (-1, 1):
        d.polygon([P(0, -.3), P(s * .35, -.75), P(s * .75, -.95), P(s * .55, -.62), P(s * .8, -.55), P(s * .4, -.38), P(s * .2, -.15)], fill=GOLD)
    (bx0, by0), (bx1, by1) = P(-.42, -1.5), P(.42, -.95)
    d.ellipse((bx0, by0, bx1, by1), fill=GOLD)
    for i in range(-3, 4):                                   # crosshatch on the bulb, in the background colour
        d.line([P(i * .13 - .2, -1.45), P(i * .13 + .2, -1.0)], fill=NIGHT, width=max(1, int(.03 * u * k)))
        d.line([P(i * .13 + .2, -1.45), P(i * .13 - .2, -1.0)], fill=NIGHT, width=max(1, int(.03 * u * k)))
    for a in range(-62, 63, 11):                             # the tuft
        r = math.radians(a); line(d, [P(math.sin(r) * .1, -1.5), P(math.sin(r) * .72, -1.5 - math.cos(r) * .62)], GOLD, .11 * u * k)


def thistle_band(d, x0, x1, cy, k):
    """Two thin gold lines with a gold thistle between them, above the books."""
    mid = (x0 + x1) / 2; gap = 95
    for xa, xb in ((x0 + 20, mid - gap), (mid + gap, x1 - 20)):
        line(d, [(xa * k, cy * k), (xb * k, cy * k)], INK, 1.55 * 7 * k); line(d, [(xa * k, cy * k), (xb * k, cy * k)], GOLD, 7 * k)
    thistle(d, mid, cy + 50, 56, k)


def logo(width):
    """The thistle band, the books and the shelf on a transparent canvas `width` wide (aspect 1660:875)."""
    S = 4; W = int(width * S); k = W / 1660
    im = Image.new("RGBA", (W, int(HEIGHT * k)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def at(x, y): return ((x - 150) * k, (y - 370 + SHIFT) * k)
    base = 1010
    for i, (x, top, w) in enumerate(BOOKS):
        c = BOOK_COLOURS[i % 4]; x0, y0 = at(x, top); x1, y1 = at(x + w, base)
        d.rounded_rectangle((x0 - 4 * k, y0 - 4 * k, x1 + 4 * k, y1 + 4 * k), 20 * k, fill=INK)
        d.rounded_rectangle((x0, y0, x1, y1), 16 * k, fill=c)
        sx0, _ = at(x + w * .08, 0); sx1, _ = at(x + w * .26, 0)          # a soft sheen down the left side
        d.rounded_rectangle((sx0, y0 + 12 * k, sx1, y1 - 12 * k), 10 * k, fill=lighten(c, .12))
        gx0, _ = at(x + w * .12, 0); gx1, _ = at(x + w * .88, 0)
        for dy in (46, 72): d.rectangle((gx0, at(0, top + dy)[1], gx1, at(0, top + dy + 11)[1]), fill=GOLD)   # gilt bands
        for dy in (118, 92): d.rectangle((gx0, at(0, base - dy)[1], gx1, at(0, base - dy + 11)[1]), fill=GOLD)
        fx0, fy0 = at(x + w * .14, top + 100); fx1, fy1 = at(x + w * .86, base - 140)                          # a panel pressed into the cover
        d.rounded_rectangle((fx0, fy0, fx1, fy1), 6 * k, outline=darken(c, .38), width=int(5 * k))
    sy = (base - 370 + SHIFT) * k
    d.rounded_rectangle((0, sy - 3 * k, 1660 * k, sy + 39 * k), 21 * k, fill=INK)
    d.rounded_rectangle((3 * k, sy, 1657 * k, sy + 36 * k), 18 * k, fill=WALNUT)
    d.rectangle((26 * k, sy + 6 * k, 1634 * k, sy + 11 * k), fill=lighten(WALNUT, .18))
    thistle_band(d, 20, 1640, 85, k)
    return im.resize((int(width), int(width * HEIGHT / 1660)), Image.LANCZOS)


def background(w, h, corner=(1.0, 0.0), strength=0.75):
    """Deep navy with a soft glow from one corner, like the app's own glow."""
    im = Image.new("RGB", (w, h), NIGHT); px = im.load()
    cx, cy = corner[0] * w, corner[1] * h
    for y in range(h):
        for x in range(w):
            a = max(0.0, 1 - math.hypot((x - cx) / w, (y - cy) / h)) ** 2 * strength
            if a > 0:
                r, g, b = px[x, y]
                px[x, y] = (int(r + (GLOW[0] - r) * a), int(g + (GLOW[1] - g) * a), int(b + (GLOW[2] - b) * a))
    return im


def put(im, lg, cx, top):
    im.paste(lg, (int(cx - lg.width / 2), int(top)), lg)


def text_c(im, text, cx, y, size, colour):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(SERIF if text == "Ingle" else SANS, size)
    d.text((cx - d.textlength(text, font=f) / 2, y), text, font=f, fill=colour)


def main():
    # the app icon: the shelf and the name
    icon = background(540, 405); put(icon, logo(400), 270, 20)
    text_c(icon, "Ingle", 270, 228, 96, CREAM)
    text_c(icon, "Audiobook Player", 270, 360, 28, GOLD)
    icon.save(IMAGES / "icon_focus_fhd.png")
    # the README shows this copy; GitHub caches README pictures by address, so a changed icon needs a new file name
    icon.save(ROOT / "docs" / "ingle-icon.png")
    icon.resize((290, 218), Image.LANCZOS).save(IMAGES / "icon_focus_hd.png")
    sd = Image.new("RGB", (246, 140), NIGHT); small = icon.resize((187, 140), Image.LANCZOS); sd.paste(small, ((246 - 187) // 2, 0)); sd.save(IMAGES / "icon_focus_sd.png")
    # the splash
    splash = background(1920, 1080); put(splash, logo(900), 960, 150)
    text_c(splash, "Ingle", 960, 635, 150, CREAM)
    text_c(splash, "Audiobook Player", 960, 845, 48, GOLD)
    splash.save(IMAGES / "splash_fhd.png"); splash.resize((1280, 720), Image.LANCZOS).save(IMAGES / "splash_hd.png")
    # the left panel of the sign-in, user and settings screens (the tagline is a label laid on top)
    panel = background(806, 1080, corner=(0.0, 0.0), strength=0.85); put(panel, logo(560), 403, 150)
    text_c(panel, "Ingle", 403, 490, 170, CREAM)
    text_c(panel, "Audiobook Player", 403, 725, 50, GOLD)
    panel.save(IMAGES / "signin_panel.png")
    background(806, 1080, corner=(0.0, 0.0), strength=0.85).save(IMAGES / "stats_panel.png")
    # the screensaver shows the shelf in place of a cover when nothing is loaded
    lg = logo(460); lg.save(IMAGES / "afterglow_icon.png")
    print("wrote the icon (3 sizes), splash (2), panels (2), screensaver shelf and docs/ingle-icon.png")


main()
