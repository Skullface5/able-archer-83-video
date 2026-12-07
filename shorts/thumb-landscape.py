#!/usr/bin/env python3
"""Build the 1280x720 thumbnail for an Able Archer 83 short part.

Layout identical to the Dyatlov shorts: blurred/darkened fill, sharp portrait
feathered into the fill bleeding off the right edge, dark gradient on the left,
brand + 3 headline lines + red rule + sub-line on the left.

usage: thumb.py [part ...]   (default: 1)
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), "art")
BASE = os.path.dirname(os.path.abspath(__file__))
W, H = 1280, 720

PARTS = {
    1: ("reagan_1983.jpg", ["EVIL EMPIRE.", "STAR WARS.", "A FIRST STRIKE."],
        "THE MOST DANGEROUS YEAR  ·  PART 1"),
    2: ("gordievsky.jpg", ["WATCH FOR", "THE SIGNS OF", "A FIRST STRIKE."],
        "THE KGB'S STANDING ORDER  ·  PART 2"),
    3: ("autumn_forge_v2.jpg", ["100,000 TROOPS.", "A NUCLEAR", "REHEARSAL."],
        "AUTUMN FORGE  ·  PART 3"),
    4: ("flash_telegram.jpg", ["AN URGENT", "TELEGRAM", "THAT WAS WRONG."],
        "THE EIGHT DAYS  ·  PART 4"),
    5: ("usaaf_note.jpg", ["THE SCRIPT", "SAID RAISE", "THE ALERT."],
        "THE MAN WHO DID NOTHING  ·  PART 5"),
    6: ("pfiab_cover.jpg", ["THE VERDICT", "STAYED SECRET", "UNTIL 2015."],
        "THE HAIR TRIGGER  ·  PART 6"),
}

CREAM = (239, 230, 210)
RED = (196, 42, 46)
BLACK = (10, 9, 8)

FONT_DIR = "/usr/share/fonts/TTF"


def font(name, size):
    for cand in (os.path.join(FONT_DIR, name), os.path.join("/usr/share/fonts/truetype/dejavu", name)):
        if os.path.exists(cand):
            return ImageFont.truetype(cand, size)
    raise SystemExit("font not found: " + name)


def build(part):
    src_name, lines, sub = PARTS[part]
    src = Image.open(os.path.join(ART, src_name)).convert("RGB")

    bg = src.copy()
    sc = max(W / bg.width, H / bg.height)
    bg = bg.resize((int(bg.width * sc) + 1, int(bg.height * sc) + 1))
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2,
                  (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    bg = bg.filter(ImageFilter.GaussianBlur(22))
    bg = Image.eval(bg, lambda v: int(v * 0.62))
    gray = bg.convert("L")
    bg = Image.blend(Image.merge("RGB", (gray, gray, gray)), bg, 0.45)

    # landscape / square art centre-cropped to 3:4 so the portrait panel keeps the
    # same width as the true portraits (a wide print would otherwise eat the text)
    if src.width / src.height > 0.95:
        target_ar = 0.75
        cw = min(src.width, int(src.height * target_ar))
        x0 = (src.width - cw) // 2
        src = src.crop((x0, 0, x0 + cw, src.height))

    ph = 820
    pw = int(src.width * ph / src.height)
    fg = src.resize((pw, ph))
    mask = Image.new("L", (pw, ph), 255)
    md = ImageDraw.Draw(mask)
    FEATHER = 90
    for i in range(FEATHER):
        md.line([(i, 0), (i, ph)], fill=int(255 * (i / FEATHER) ** 0.9))
    base = bg.copy()
    base.paste(fg, (W - pw + 34, (H - ph) // 2 + 6), mask)

    grad = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(grad)
    for i in range(W):
        gd.line([(i, 0), (i, H)], fill=int(238 * max(0.0, 1 - i / (W * 0.82)) ** 1.15))
    base = Image.composite(Image.new("RGB", (W, H), (8, 7, 6)), base, grad)

    d = ImageDraw.Draw(base)
    brand = font("DejaVuSansMono-BoldOblique.ttf", 30)
    big = font("DejaVuSansMono-Bold.ttf", 64)
    small = font("DejaVuSansMono-Bold.ttf", 26)

    d.text((64, 54), "ABLE ARCHER 83  ·  1983", font=brand, fill=RED,
           stroke_width=3, stroke_fill=BLACK)
    for k, line in enumerate(lines):
        d.text((58, 150 + k * 96), line, font=big, fill=CREAM,
               stroke_width=4, stroke_fill=BLACK)
    d.line([(64, 470), (520, 470)], fill=RED, width=6)
    d.text((64, 500), sub, font=small, fill=(214, 204, 182), stroke_width=3, stroke_fill=BLACK)

    out = os.path.join(BASE, "part%d_thumb.jpg" % part)
    base.save(out, quality=90)
    print("wrote", out, base.size)


if __name__ == "__main__":
    parts = [int(a) for a in sys.argv[1:]] or [1]
    for p in parts:
        build(p)