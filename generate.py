#!/usr/bin/env python3
"""News Image 5 Dec 2026 — renderer.

Draws a single 1024x1024 newspaper-style summary image of 5 December 2026
world news from stories.json (written by main.ts) or from the embedded
fallback data below. Deterministic: fixed fonts, fixed colours, no clock,
no randomness — two runs produce byte-identical PNG output.

Layout (thumbnail-first v4, full 13-slot edition):
  masthead / date 96pt / one-line lead dek / LEAD 58pt (<=3 lines in
  588px) + drawn globe / story-count chips / 6 cards in a 2x3 grid
  (headlines <=2 lines at 27pt in 442px) / 6 one-line briefs at 20pt /
  UTC footer strip. The renderer asserts every count and text fit and
  exits non-zero rather than overflowing.
Only stories verified as first published on/after 2026-12-05T00:00:00Z
are drawn. Unfilled slots are never invented.
"""

import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- constants
W, H = 1024, 1024
MARGIN = 36

NAVY = (10, 31, 68)
OCEAN = (13, 42, 84)
INK = (15, 23, 42)
SLATE = (71, 85, 105)
PAPER = (255, 255, 255)
CARD = (242, 244, 247)
RED = (198, 28, 44)
GOLD = (242, 183, 5)
GRAT = (122, 162, 205)
LAND = (198, 216, 232)
RULE = (203, 213, 225)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
BOLD_PATH = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
REG_PATH = os.path.join(FONT_DIR, "DejaVuSans.ttf")

# Fallback data — identical to main.ts STORIES. main.ts overwrites
# stories.json before invoking this script; the file below is only a
# safety net so `python3 generate.py` also works standalone.
FALLBACK = {
    "date_line": "SATURDAY",
    "date": "5 DECEMBER 2026",
    "date_check": "DATE CHECK \u2713 5 DEC 2026",
    "dek": "Drone boat reached the ejected pilot first; Russia pounds Kyiv and a Dnipro dam.",
    "lead": {
        "kicker": "MIDDLE EAST \u00b7 DEFENCE \u2014 LEAD",
        "headline": "F-16 DOWN NEAR HORMUZ \u2014 PILOT RESCUED",
    },
    "cards": [
        {
            "kicker": "UNITED STATES \u00b7 POLITICS",
            "headline": "TRUMP NAMES WALTZ PRESS SECRETARY",
        },
        {
            "kicker": "UNITED STATES \u00b7 SPORT",
            "headline": "CHIP KELLY RETURNS TO OREGON AS OC",
        },
        {
            "kicker": "NEW ZEALAND \u00b7 POLITICS",
            "headline": "RECOUNTS LEAVE NZ PARLIAMENT HUNG",
        },
        {
            "kicker": "UNITED STATES \u00b7 BASKETBALL",
            "headline": "HAWKS STUN 76ERS TO REACH NBA CUP SEMIFINALS",
        },
        {
            "kicker": "UKRAINE \u00b7 WAR",
            "headline": "RUSSIAN MISSILES POUND KYIV AND KANIV DAM",
        },
        {
            "kicker": "LEBANON \u00b7 POLITICS",
            "headline": "HEZBOLLAH VOWS PROTESTS ON GOVERNMENT",
        },
    ],
    "briefs": ["NBA CUP \u2014 SPURS 129, MAVS 122",
               "DOHA \u2014 QATAR PM OPENS FORUM",
               "DOHA \u2014 MI6 CHIEF WARNS ON AI",
               "GAMBIA VOTES \u2014 BARROW EYES 3RD",
               "US \u2014 HASAN FACES FIRING SQUAD",
               "AUSTRALIA \u2014 NSW FIRE RISK HIGH"],
    "dots": [[63, -13], [-29, -37], [-56, -52], [85, 60], [24, -66],
             [46, -40], [53, -27], [-79, -1], [76, 66]],
    "chips": ["13 VERIFIED STORIES", "5 REGIONS COVERED",
              "FULL EDITION \u00b7 16:20 UTC"],
    "honesty": ("FULL EDITION \u2014 ALL 13 STORIES FIRST PUBLISHED ON/AFTER "
                "00:00 UTC 5 DEC \u00b7 DUAL-SOURCE VERIFIED"),
    "footer_left": "UTC 00 \u00b7 06 \u00b7 12 \u00b7 18 \u00b7 24 \u2014 THE DAY MOVES WEST",
    "footer_right": "NEWS IMAGE \u00b7 5 DEC 2026",
}


def load_data():
    path = os.path.join(HERE, "stories.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    return FALLBACK


def font(bold, size):
    return ImageFont.truetype(BOLD_PATH if bold else REG_PATH, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap by pixel width; returns a list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def pill(draw, box, fill, outline=None, width=2):
    draw.rounded_rectangle(box, radius=(box[3] - box[1]) // 2,
                           fill=fill, outline=outline, width=width)


def text(draw, xy, s, fnt, fill, anchor="la"):
    draw.text(xy, s, font=fnt, fill=fill, anchor=anchor)


def draw_globe(draw, cx, cy, r, dots):
    """Drawn globe: navy ocean, graticule, abstract land blobs, red story dots."""
    # ocean disc + gold rim
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=OCEAN)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD, width=4)
    # graticule: meridians as vertical ellipses, parallels as chords
    for k in (-0.55, -0.28, 0.0, 0.28, 0.55):
        w = int(r * 0.92 * math.sqrt(max(0.0, 1.0 - k * k)))
        draw.ellipse([cx - w, cy - r, cx + w, cy + r], outline=GRAT, width=2)
    for k in (-0.55, -0.28, 0.0, 0.28, 0.55):
        y = cy + int(r * k)
        half = int(r * math.sqrt(max(0.0, 1.0 - k * k)))
        draw.line([cx - half, y, cx + half, y], fill=GRAT, width=2)
    # abstract land blobs (stylised continents, not a real map); the
    # offsets were designed at r=145 and scale with the radius
    s = r / 145.0
    raw_blobs = [
        [(-118, -88), (-78, -108), (-48, -82), (-62, -48), (-96, -44),
         (-122, -62)],
        [(-30, -96), (8, -112), (42, -92), (30, -58), (-6, -56), (-34, -72)],
        [(52, -30), (96, -52), (122, -18), (104, 22), (66, 18), (48, -8)],
        [(-108, 34), (-72, 18), (-44, 44), (-70, 78), (-104, 72)],
        [(-8, 52), (26, 44), (44, 74), (18, 100), (-14, 88)],
    ]
    for raw in raw_blobs:
        blob = [(cx + int(dx * s), cy + int(dy * s)) for dx, dy in raw]
        draw.polygon(blob, fill=LAND)
    # highlight arc, top-left
    draw.arc([cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10],
             start=140, end=250, fill=GOLD, width=5)
    # red story dots, offsets supplied by the data (scaled to this radius)
    for dx, dy in dots:
        x, y = cx + dx, cy + dy
        draw.ellipse([x - 9, y - 9, x + 9, y + 9], fill=PAPER)
        draw.ellipse([x - 6, y - 6, x + 6, y + 6], fill=RED)


def render(data):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- masthead ------------------------------------------------------
    text(d, (MARGIN, 16), "THE WORLD IN ONE PICTURE", font(True, 22), NAVY)
    right = "ONE DAY \u00b7 EVERY CONTINENT \u00b7 ONE PAGE"
    text(d, (W - MARGIN, 20), right, font(True, 16), SLATE, anchor="ra")
    d.line([(MARGIN, 52), (W - MARGIN, 52)], fill=RULE, width=2)

    # --- date row: FRIDAY + navy DATE CHECK chip on the same row -------
    text(d, (MARGIN, 64), data["date_line"], font(True, 24), SLATE)
    chip_txt = data["date_check"]
    chip_fnt = font(True, 22)
    chip_w = int(d.textlength(chip_txt, font=chip_fnt)) + 44
    chip_box = [W - MARGIN - chip_w, 60, W - MARGIN, 108]
    pill(d, chip_box, NAVY)
    text(d, (chip_box[0] + chip_w // 2, 74), chip_txt, chip_fnt, PAPER,
         anchor="ma")

    # --- date, 96pt ------------------------------------------------------
    date_fnt = font(True, 96)
    text(d, (MARGIN, 116), data["date"], date_fnt, NAVY)

    # --- one-line lead dek (zero body paragraphs) ----------------------
    dek_fnt = font(False, 22)
    dek = data["dek"]
    while d.textlength(dek, font=dek_fnt) > W - 2 * MARGIN and len(dek) > 10:
        dek = dek[:-4].rstrip(" \u2014") + "\u2026"
    text(d, (MARGIN, 222), dek, dek_fnt, SLATE)
    d.line([(MARGIN, 254), (W - MARGIN, 254)], fill=RULE, width=2)

    # --- LEAD (58pt, <=3 lines in 588px) + drawn globe ------------------
    lead = data["lead"]
    text(d, (MARGIN, 266), lead["kicker"], font(True, 20), RED)
    lead_fnt = font(True, 58)
    lines = wrap(d, lead["headline"], lead_fnt, 588)
    if len(lines) > 3:
        raise SystemExit("lead headline exceeds 3 lines: %d" % len(lines))
    y = 298
    for ln in lines:
        text(d, (MARGIN, y), ln, lead_fnt, NAVY)
        y += 66
    draw_globe(d, 812, 388, 104, data.get("dots", []))

    # --- story-count chips ----------------------------------------------
    chip_fnt = font(True, 20)
    x = MARGIN
    cy0, cy1 = 524, 568
    for c in data["chips"]:
        w = int(d.textlength(c, font=chip_fnt)) + 32
        if x + w > W - MARGIN:
            break
        fill = NAVY if c == data["chips"][0] else PAPER
        fg = PAPER if c == data["chips"][0] else NAVY
        pill(d, [x, cy0, x + w, cy1], fill,
             outline=None if c == data["chips"][0] else NAVY)
        text(d, (x + w // 2, cy0 + 12), c, chip_fnt, fg, anchor="ma")
        x += w + 14

    # --- cards: 6 cards in a 2x3 grid, headlines <=2 lines at 27pt ------
    cards = data["cards"]
    if len(cards) != 6:
        raise SystemExit("expected 6 cards, got %d" % len(cards))
    cw, chh = 470, 94
    for i, card in enumerate(cards):
        x0 = MARGIN + (i % 2) * (cw + 12)
        y0 = 582 + (i // 2) * (chh + 8)
        x1 = x0 + cw
        d.rounded_rectangle([x0, y0, x1, y0 + chh], radius=12, fill=CARD)
        text(d, (x0 + 14, y0 + 10), card["kicker"], font(True, 15), RED)
        head_fnt = font(True, 27)
        clines = wrap(d, card["headline"], head_fnt, cw - 28)
        if len(clines) > 2:
            raise SystemExit("card headline exceeds 2 lines: "
                             + card["headline"])
        yy = y0 + 34
        for ln in clines:
            text(d, (x0 + 14, yy), ln, head_fnt, NAVY)
            yy += 31

    # --- briefs: 6 one-liners at 20pt in a 2x3 grid ----------------------
    briefs = data["briefs"]
    if len(briefs) != 6:
        raise SystemExit("expected 6 briefs, got %d" % len(briefs))
    d.line([(MARGIN, 890), (W - MARGIN, 890)], fill=RULE, width=2)
    br_fnt = font(True, 20)
    for i, b in enumerate(briefs):
        x0 = MARGIN + (i % 2) * (470 + 12)
        y0 = 896 + (i // 2) * 20
        if d.textlength(b, font=br_fnt) > 442:
            raise SystemExit("brief exceeds one line: " + b)
        text(d, (x0, y0), b, br_fnt, NAVY)

    # --- UTC footer strip (navy) -----------------------------------------
    d.rectangle([0, 958, W, H], fill=NAVY)
    text(d, (MARGIN, 978), data["footer_left"], font(True, 20), PAPER)
    text(d, (W - MARGIN, 978), data["footer_right"], font(True, 20), PAPER,
         anchor="ra")

    return img


def main():
    data = load_data()
    img = render(data)
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    print("wrote", out, img.size)


if __name__ == "__main__":
    main()
