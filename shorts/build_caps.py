#!/usr/bin/env python3
"""Build karaoke .ass captions for the Able Archer 83 shorts (one part per chapter).

Both the DISPLAY text and the TIMING come from shorts/words.json — the
silence-anchored DP alignment of the recorded VO against the narration script
(1358 tokens, absolute seconds on the 449.15 s film). Unlike the Dyatlov run
there is no ASR pass and no difflib repair: the tokens are already the correct
spelling, in spoken order, with per-word start/end.

Each part is cut on a chapter boundary. Parts 2+ start a few seconds EARLY so
the previous chapter's closing sentence is inside the cut and opens the short
as a recap hook.

usage: build_caps.py [part ...]   (default: 1)
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
WORDS = os.path.join(BASE, "words.json")

# Chapter boundaries (seconds) on the 449.15 s film, from sentence_times.json.
# part -> (cut start, cut duration, cut end).  Parts 2+ start at the previous
# chapter's closing sentence so it opens the short as a spoken recap hook.
PARTS = {
    1: (0.00, 81.42, 81.42),      # The Most Dangerous Year
    2: (79.55, 83.76, 163.31),    # The KGB's Standing Order  (hook: "...cut off its head.")
    3: (159.43, 102.00, 261.43),   # Autumn Forge             (hook: "...the worst possible news.")
    4: (257.58, 84.26, 341.84),   # The Eight Days           (hook: "...the calendar was already moving.")
    5: (334.65, 33.42, 368.07),   # The Man Who Did Nothing  (hook: ch4 close) — ends ON the cliffhanger
    6: (364.64, 84.51, 449.15),   # The Hair Trigger         (hook: "...how much that mattered.")
}

MAX_CHARS = 24
MAX_WORDS = 6


def ts(x):
    x = max(0.0, float(x))
    h = int(x // 3600)
    m = int((x % 3600) // 60)
    s = x % 60
    return "%d:%02d:%05.2f" % (h, m, s)


def clean(w):
    # strip surrounding punctuation, keep internal apostrophes/hyphens
    return w.strip(".,;:!?\"'()").strip()


HDR = (
    "[Script Info]\n"
    "ScriptType: v4.00+\n"
    "PlayResX: 1080\n"
    "PlayResY: 1920\n"
    "WrapStyle: 0\n"
    "ScaledBorderAndShadow: yes\n"
    "\n"
    "[V4+ Styles]\n"
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
    "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
    "Alignment, MarginL, MarginR, MarginV, Encoding\n"
    "Style: Cap,DejaVu Sans Mono,62,&H00D2E6EF,&H00554F45,&H00151210,&H78000000,-1,0,0,0,100,100,0,0,1,5,3,2,70,70,330,1\n"
    "\n"
    "[Events]\n"
    "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
)


def build(part, words):
    ss, t, _end = PARTS[part]
    toks = []
    for w in words:
        if w["start"] < ss - 0.15 or w["start"] >= ss + t - 0.05:
            continue
        txt = clean(w["word"])
        if not txt:
            continue
        toks.append((max(0.0, w["start"] - ss), max(0.0, w["end"] - ss), txt))
    if not toks:
        raise SystemExit("part %d: no tokens in window %.2f..%.2f" % (part, ss, ss + t))

    # monotonic guard
    for i in range(1, len(toks)):
        if toks[i][0] < toks[i - 1][0]:
            toks[i] = (toks[i - 1][0], max(toks[i][1], toks[i - 1][1] + 0.05), toks[i][2])

    groups, cur, clen = [], [], 0
    for tk in toks:
        add = len(tk[2]) + (1 if cur else 0)
        if cur and (clen + add > MAX_CHARS or len(cur) >= MAX_WORDS):
            groups.append(cur)
            cur, clen, add = [], 0, len(tk[2])
        cur.append(tk)
        clen += add
    if cur:
        groups.append(cur)

    out = [HDR]
    for i, g in enumerate(groups):
        start = g[0][0]
        end = groups[i + 1][0][0] if i + 1 < len(groups) else min(t, g[-1][1] + 0.45)
        if end - start < 0.35:
            end = start + 0.35
        segs = []
        for j, w in enumerate(g):
            nxt = g[j + 1][0] if j + 1 < len(g) else w[1]
            dur = max(0.05, nxt - w[0])
            segs.append("{\\k%d}%s " % (max(1, round(dur * 100)), w[2].upper()))
        out.append(
            "Dialogue: 0,%s,%s,Cap,,0,0,0,,%s\n" % (ts(start), ts(end), "".join(segs).rstrip())
        )

    path = os.path.join(BASE, "captions_p%d.ass" % part)
    with open(path, "w") as fh:
        fh.write("".join(out))
    print("part %d -> %s  (ss=%.2f t=%.2f)  lines=%d words=%d" %
          (part, os.path.basename(path), ss, t, len(groups), len(toks)))
    for g in groups[:3]:
        print("   %6.2f  %s" % (g[0][0], " ".join(w[2] for w in g)))
    print("    ...")
    for g in groups[-2:]:
        print("   %6.2f  %s" % (g[0][0], " ".join(w[2] for w in g)))


if __name__ == "__main__":
    parts = [int(a) for a in sys.argv[1:]] or [1]
    words = json.load(open(WORDS))
    for p in parts:
        build(p, words)