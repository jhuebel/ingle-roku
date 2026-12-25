#!/usr/bin/env python3
"""Draw Seilf's brand art with Pillow: app icon (3 sizes), splash (2 sizes), the sign-in and stats panels,
the screensaver's shelf, and the copy of the icon the README shows.

    python3 -I tools/make_brand.py

The logo is a shelf of books on a woven knot, in St Patrick's blue, manuscript gold and cream. It is drawn
again in the Android TV app (tools/make_icons.py there); keep the two in step. Needs the Noto Serif font.
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "src" / "images"
NIGHT = (10, 18, 41); GLOW = (32, 62, 112); INK = (6, 12, 30)
GOLD = (226, 178, 70); CREAM = (244, 239, 224); TEAL = (92, 168, 160); BRICK = (200, 90, 74); WOOD = (180, 140, 60)
COLOURS = [GOLD, CREAM, TEAL, BRICK]
BOOKS = [(330, 560, 150), (505, 440, 120), (650, 620, 170), (845, 500, 130), (1000, 380, 160), (1185, 560, 120), (1330, 470, 150), (1505, 590, 125)]
SERIF = "/usr/share/fonts/google-noto/NotoSerif-Bold.ttf"


def line(d, pts, colour, width):
    d.line(pts, fill=colour, width=int(width), joint="curve")
    r = width / 2
    for x, y in (pts[0], pts[-1]): d.ellipse((x - r, y - r, x + r, y + r), fill=colour)


def plait(d, x0, x1, cy, amp, period, width):
    def strand(sign, a=x0, b=x1):
        n = int(a); pts = []
        while n <= b:
            pts.append((n, cy + sign * amp * math.sin(2 * math.pi * (n - x0) / period))); n += 2
        return pts
    for pts, c in ((strand(-1), CREAM), (strand(1), GOLD)):
        line(d, pts, INK, width * 1.5); line(d, pts, c, width)
    k = 0; x = x0 + period / 2
    while x < x1 - 4:
        if k % 2 == 0:
            seg = strand(-1, x - width * .9, x + width * .9)
            line(d, seg, INK, width * 1.5); line(d, seg, CREAM, width)
        k += 1; x += period / 2


def logo(width):
    """The books and the woven shelf on a transparent canvas `width` wide (aspect 1660:800)."""
    S = 4; W = int(width * S); k = W / 1660
    im = Image.new("RGBA", (W, int(800 * k)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def at(x, y): return ((x + 100 - 250) * k, (y - 370) * k)
    base = 1010
    for i, (x, top, w) in enumerate(BOOKS):
        x0, y0 = at(x, top); x1, y1 = at(x + w, base)
        d.rounded_rectangle((x0 - 4 * k, y0 - 4 * k, x1 + 4 * k, y1 + 4 * k), 20 * k, fill=INK)
        d.rounded_rectangle((x0, y0, x1, y1), 16 * k, fill=COLOURS[i % 4])
        sx0, sy0 = at(x + w * .18, top + 70); sx1, sy1 = at(x + w * .82, top + 100)
        d.rounded_rectangle((sx0, sy0, sx1, sy1), 12 * k, fill=INK)
        cx, cy = at(x + w / 2, base - 66); r = 14 * k
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=COLOURS[(i + 1) % 4])
    sy = (base - 370) * k
    d.rounded_rectangle((0, sy - 3 * k, 1660 * k, sy + 39 * k), 21 * k, fill=INK)
    d.rounded_rectangle((3 * k, sy, 1657 * k, sy + 36 * k), 18 * k, fill=WOOD)
    plait(d, 20 * k, 1640 * k, (base + 110 - 370) * k, 30 * k, 120 * k, 20 * k)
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
    d = ImageDraw.Draw(im); f = ImageFont.truetype(SERIF, size)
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
    panel = background(806, 1080, corner=(0.0, 0.0), strength=0.85); put(panel, logo(560), 403, 250)
    panel.save(IMAGES / "signin_panel.png")
    background(806, 1080, corner=(0.0, 0.0), strength=0.85).save(IMAGES / "stats_panel.png")
    # the screensaver shows the shelf in place of a cover when nothing is loaded
    lg = logo(460); lg.save(IMAGES / "afterglow_icon.png")
    print("wrote the icon (3 sizes), splash (2), panels (2), screensaver shelf and docs/seilf-icon.png")


main()
