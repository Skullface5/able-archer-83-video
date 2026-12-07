#!/usr/bin/env python3
"""Build the 1080x1920 (9:16) thumbnail for an Able Archer 83 short part.

Shorts are displayed as vertical tiles, so the thumbnail is vertical too:
portrait art fills the frame, landscape art (documents, telegrams) sits as an
archive sheet on a dark blurred ground. Brand line on top, headline block in
the lower third above a dark gradient; bottom ~190px kept clear of text.

usage: thumb.py [part ...]   (default: all)
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), "art")
BASE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920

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
BLACK = (8, 7, 6)
FONT_DIR = "/usr/share/fonts/TTF"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def cover(im, w, h):
    sc = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1), Image.LANCZOS)
    x = (im.width - w) // 2
    y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def fit_width(im, w):
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)


def build(part):
    src_name, lines, sub = PARTS[part]
    src = Image.open(os.path.join(ART, src_name)).convert("RGB")
    ar = src.width / src.height

    # dark, blurred, desaturated ground
    k = 0.36 if ar >= 1.0 else 0.58
    bg = cover(src, W, H).filter(ImageFilter.GaussianBlur(26))
    bg = Image.eval(bg, lambda v: int(v * k))
    gray = bg.convert("L")
    bg = Image.blend(Image.merge("RGB", (gray, gray, gray)), bg, 0.35)

    base = bg.copy()

    if ar >= 1.0:
        # archive document: full width, upper third, shadow + hairline border
        fw = 960
        fg = fit_width(src, fw)
        fx = (W - fw) // 2
        fy = 250
        sh = Image.new("RGBA", (fg.width + 160, fg.height + 160), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.rectangle([80, 80, 80 + fg.width, 80 + fg.height], fill=(0, 0, 0, 165))
        sh = sh.filter(ImageFilter.GaussianBlur(24))
        base.paste(Image.new("RGB", sh.size, BLACK), (fx - 80, fy - 80), sh.split()[3])
        base.paste(fg, (fx, fy))
        d = ImageDraw.Draw(base)
        d.rectangle([fx, fy, fx + fg.width - 1, fy + fg.height - 1],
                    outline=(186, 174, 150), width=2)
    else:
        # portrait: fill the frame
        base.paste(cover(src, W, H), (0, 0))

    # darken top band + heavy bottom gradient for the text block
    veil = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(veil)
    for y in range(H):
        if y < 230:
            a = int(150 * (1 - y / 230))
        elif y > 980:
            a = int(252 * min(1.0, (y - 980) / 480) ** 1.05)
        else:
            a = 0
        vd.line([(0, y), (W, y)], fill=a)
    base = Image.composite(Image.new("RGB", (W, H), BLACK), base, veil)

    d = ImageDraw.Draw(base)
    brand = font("DejaVuSansMono-BoldOblique.ttf", 40)
    big = font("DejaVuSansMono-Bold.ttf", 88)
    small = font("DejaVuSansMono-Bold.ttf", 33)

    d.text((72, 76), "ABLE ARCHER 83  ·  1983", font=brand, fill=RED,
           stroke_width=4, stroke_fill=BLACK)
    for k, line in enumerate(lines):
        d.text((64, 1286 + k * 106), line, font=big, fill=CREAM,
               stroke_width=5, stroke_fill=BLACK)
    d.line([(68, 1640), (700, 1640)], fill=RED, width=8)
    d.text((68, 1684), sub, font=small, fill=(214, 204, 182),
           stroke_width=4, stroke_fill=BLACK)

    out = os.path.join(BASE, "part%d_thumb.jpg" % part)
    base.save(out, quality=92)
    print("wrote", out, base.size)


if __name__ == "__main__":
    parts = [int(a) for a in sys.argv[1:]] or sorted(PARTS)
    for p in parts:
        build(p)