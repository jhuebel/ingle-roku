#!/usr/bin/env python3
"""Draw Seilf's brand art with Pillow: app icon (3 sizes), splash (2 sizes), the sign-in and stats panels,
the screensaver's shelf, and the copy of the icon the README shows.

    python3 -I tools/make_brand.py

The logo is leather-bound books with gilt bands on a walnut shelf above a row of triskeles, on St Patrick's blue. It is drawn
again in the Android TV app (tools/make_icons.py there); keep the two in step. The name is set in Noto Serif Bold and the rest in Noto Sans Bold.
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "src" / "images"
NIGHT = (10, 18, 41); GLOW = (32, 62, 112); INK = (6, 12, 30)
GOLD = (226, 178, 70); CREAM = (244, 239, 224); WALNUT = (91, 58, 30)
# leather: oxblood, chestnut, tan, forest green; the spine bands are gilt
LEATHER = [(124, 43, 48), (138, 90, 46), (185, 138, 82), (47, 94, 72)]
BOOKS = [(330, 560, 150), (505, 440, 120), (650, 620, 170), (845, 500, 130), (1000, 380, 160), (1185, 560, 120), (1330, 470, 150), (1505, 590, 125)]
SERIF = "/usr/share/fonts/google-noto/NotoSerif-Bold.ttf"  # the name only
SANS = "/usr/share/fonts/google-noto/NotoSans-Bold.ttf"    # everything else


def lighten(c, f): return tuple(min(255, int(v + (255 - v) * f)) for v in c)
def darken(c, f): return tuple(int(v * (1 - f)) for v in c)


def line(d, pts, colour, width):
    d.line(pts, fill=colour, width=int(width), joint="curve")
    r = width / 2
    for x, y in (pts[0], pts[-1]): d.ellipse((x - r, y - r, x + r, y + r), fill=colour)


def triskele(cx, cy, R):
    arms = []
    for a in range(3):
        base = a * 2 * math.pi / 3 - math.pi / 2
        arms.append([(cx + R * (0.10 + 0.90 * (j / 40) ** 0.75) * math.cos(base + 3.1 * j / 40),
                      cy + R * (0.10 + 0.90 * (j / 40) ** 0.75) * math.sin(base + 3.1 * j / 40)) for j in range(41)])
    return arms


def triskele_row(d, x0, x1, cy, R, w):
    """A row of cream triskeles (three spirals) along the shelf."""
    step = R * 2.7; n = int((x1 - x0) / step); x = x0 + ((x1 - x0) - (n - 1) * step) / 2
    for i in range(n):
        for pts in triskele(x + i * step, cy, R):
            line(d, pts, INK, w * 1.6); line(d, pts, CREAM, w)
            ex, ey = pts[-1]; r = w * .95
            d.ellipse((ex - r - 3, ey - r - 3, ex + r + 3, ey + r + 3), fill=INK); d.ellipse((ex - r, ey - r, ex + r, ey + r), fill=CREAM)


def logo(width):
    """Leather-bound books on a walnut shelf above a row of triskeles, on a transparent canvas `width` wide (aspect 1660:800)."""
    S = 4; W = int(width * S); k = W / 1660
    im = Image.new("RGBA", (W, int(800 * k)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def at(x, y): return ((x + 100 - 250) * k, (y - 370) * k)
    base = 1010
    for i, (x, top, w) in enumerate(BOOKS):
        c = LEATHER[i % 4]; x0, y0 = at(x, top); x1, y1 = at(x + w, base)
        d.rounded_rectangle((x0 - 4 * k, y0 - 4 * k, x1 + 4 * k, y1 + 4 * k), 20 * k, fill=INK)
        d.rounded_rectangle((x0, y0, x1, y1), 16 * k, fill=c)
        sx0, _ = at(x + w * .08, 0); sx1, _ = at(x + w * .26, 0)          # a soft sheen down the left side
        d.rounded_rectangle((sx0, y0 + 12 * k, sx1, y1 - 12 * k), 10 * k, fill=lighten(c, .12))
        gx0, _ = at(x + w * .12, 0); gx1, _ = at(x + w * .88, 0)
        for dy in (46, 72): d.rectangle((gx0, at(0, top + dy)[1], gx1, at(0, top + dy + 11)[1]), fill=GOLD)   # gilt bands
        for dy in (118, 92): d.rectangle((gx0, at(0, base - dy)[1], gx1, at(0, base - dy + 11)[1]), fill=GOLD)
        fx0, fy0 = at(x + w * .14, top + 100); fx1, fy1 = at(x + w * .86, base - 140)                          # a panel pressed into the leather
        d.rounded_rectangle((fx0, fy0, fx1, fy1), 6 * k, outline=darken(c, .38), width=int(5 * k))
    sy = (base - 370) * k
    d.rounded_rectangle((0, sy - 3 * k, 1660 * k, sy + 39 * k), 21 * k, fill=INK)
    d.rounded_rectangle((3 * k, sy, 1657 * k, sy + 36 * k), 18 * k, fill=WALNUT)
    d.rectangle((26 * k, sy + 6 * k, 1634 * k, sy + 11 * k), fill=lighten(WALNUT, .18))
    triskele_row(d, 20 * k, 1640 * k, (base + 110 - 370) * k, 45 * k, 12.4 * k)
    return im.resize((int(width), int(width * 800 / 1660)), Image.LANCZOS)


def background(w, h, corner=(1.0, 0.0), strength=0.75):
    """Night blue with a soft glow from one corner, like the app's own glow."""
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
    d = ImageDraw.Draw(im); f = ImageFont.truetype(SERIF if text == "Seilf" else SANS, size)
    d.text((cx - d.textlength(text, font=f) / 2, y), text, font=f, fill=colour)


def main():
    # the app icon: the shelf and the name
    icon = background(540, 405); put(icon, logo(400), 270, 38)
    text_c(icon, "Seilf", 270, 238, 100, CREAM)
    text_c(icon, "Audiobook Player", 270, 360, 28, GOLD)
    icon.save(IMAGES / "icon_focus_fhd.png")
    # the README shows this copy; GitHub caches README pictures by address, so a changed icon needs a new file name
    icon.save(ROOT / "docs" / "seilf-icon.png")
    icon.resize((290, 218), Image.LANCZOS).save(IMAGES / "icon_focus_hd.png")
    sd = Image.new("RGB", (246, 140), NIGHT); small = icon.resize((187, 140), Image.LANCZOS); sd.paste(small, ((246 - 187) // 2, 0)); sd.save(IMAGES / "icon_focus_sd.png")
    # the splash
    splash = background(1920, 1080); put(splash, logo(900), 960, 220)
    text_c(splash, "Seilf", 960, 705, 150, CREAM)
    text_c(splash, "Audiobook Player", 960, 890, 48, GOLD)
    splash.save(IMAGES / "splash_fhd.png"); splash.resize((1280, 720), Image.LANCZOS).save(IMAGES / "splash_hd.png")
    # the left panel of the sign-in, user and settings screens (the name and tagline are labels laid on top)
    panel = background(806, 1080, corner=(0.0, 0.0), strength=0.85); put(panel, logo(560), 403, 170)
    text_c(panel, "Seilf", 403, 470, 170, CREAM)
    text_c(panel, "Audiobook Player", 403, 690, 50, GOLD)
    panel.save(IMAGES / "signin_panel.png")
    background(806, 1080, corner=(0.0, 0.0), strength=0.85).save(IMAGES / "stats_panel.png")
    # the screensaver shows the shelf in place of a cover when nothing is loaded
    lg = logo(460); lg.save(IMAGES / "afterglow_icon.png")
    print("wrote the icon (3 sizes), splash (2), panels (2), screensaver shelf and docs/seilf-icon.png")


main()
