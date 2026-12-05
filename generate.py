#!/usr/bin/env python3
"""News Image 5 Dec 2026 — renderer.

Draws a single 1024x1024 newspaper-style summary image of 5 December 2026
world news from stories.json (written by main.ts) or from the embedded
fallback data below. Deterministic: fixed fonts, fixed colours, no clock,
no randomness — two runs produce byte-identical PNG output.

Layout (thumbnail-first v4, adapted to the verified story count):
  masthead / date 96pt / one-line lead dek / LEAD 58pt + drawn globe /
  story-count chips / card headlines 27pt bold / UTC footer strip.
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
    "date_line": "FRIDAY",
    "date": "5 DECEMBER 2026",
    "date_check": "DATE CHECK \u2713 5 DEC 2026",
    "dek": "US jet down near the strait \u2014 Trump says pilot in \u201cgreat shape\u201d; cause unconfirmed.",
    "lead": {
        "kicker": "MIDDLE EAST \u00b7 DEFENCE \u2014 LEAD",
        "headline": "F-16 DOWN NEAR HORMUZ \u2014 PILOT RESCUED BY DRONE BOAT",
    },
    "cards": [
        {
            "kicker": "UNITED STATES \u00b7 POLITICS",
            "headline": "TRUMP TEASES WALTZ SHAKEUP AT REAGAN FORUM",
        },
        {
            "kicker": "UNITED STATES \u00b7 SPORT",
            "headline": "CHIP KELLY RETURNS TO OREGON AS OFFENSIVE COORDINATOR",
        },
    ],
    "chips": ["3 VERIFIED STORIES", "2 REGIONS COVERED",
              "EARLY EDITION \u00b7 05:30 UTC"],
    "honesty": ("EARLY EDITION \u2014 MORE STORIES AS 5 DECEMBER DEVELOPS \u00b7 "
                "ALL STORIES FIRST PUBLISHED ON/AFTER 00:00 UTC"),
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


def draw_globe(draw, cx, cy, r):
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
    # abstract land blobs (stylised continents, not a real map)
    blobs = [
        [(cx - 118, cy - 88), (cx - 78, cy - 108), (cx - 48, cy - 82),
         (cx - 62, cy - 48), (cx - 96, cy - 44), (cx - 122, cy - 62)],
        [(cx - 30, cy - 96), (cx + 8, cy - 112), (cx + 42, cy - 92),
         (cx + 30, cy - 58), (cx - 6, cy - 56), (cx - 34, cy - 72)],
        [(cx + 52, cy - 30), (cx + 96, cy - 52), (cx + 122, cy - 18),
         (cx + 104, cy + 22), (cx + 66, cy + 18), (cx + 48, cy - 8)],
        [(cx - 108, cy + 34), (cx - 72, cy + 18), (cx - 44, cy + 44),
         (cx - 70, cy + 78), (cx - 104, cy + 72)],
        [(cx - 8, cy + 52), (cx + 26, cy + 44), (cx + 44, cy + 74),
         (cx + 18, cy + 100), (cx - 14, cy + 88)],
    ]
    for blob in blobs:
        draw.polygon(blob, fill=LAND)
    # highlight arc, top-left
    draw.arc([cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10],
             start=140, end=250, fill=GOLD, width=5)
    # red story dots: Hormuz (right), US West Coast + Oregon (left)
    for dx, dy in ((88, -18), (-92, -42), (-78, -72)):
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

    # --- LEAD (58pt) + drawn globe, dominant ---------------------------
    lead = data["lead"]
    text(d, (MARGIN, 274), lead["kicker"], font(True, 20), RED)
    lead_fnt = font(True, 58)
    lines = wrap(d, lead["headline"], lead_fnt, 560)
    y = 306
    for ln in lines:
        text(d, (MARGIN, y), ln, lead_fnt, NAVY)
        y += 70
    draw_globe(d, 800, 445, 145)

    # --- story-count chips ----------------------------------------------
    chip_fnt = font(True, 20)
    x = MARGIN
    cy0, cy1 = 664, 712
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

    # --- cards: 27pt bold headlines only --------------------------------
    cards = data["cards"]
    cw = (W - 2 * MARGIN - 20) // max(1, len(cards))
    for i, card in enumerate(cards):
        x0 = MARGIN + i * (cw + 20)
        x1 = x0 + cw
        d.rounded_rectangle([x0, 736, x1, 946], radius=12, fill=CARD)
        text(d, (x0 + 22, 758), card["kicker"], font(True, 18), RED)
        head_fnt = font(True, 27)
        clines = wrap(d, card["headline"], head_fnt, cw - 44)
        yy = 790
        for ln in clines[:5]:
            text(d, (x0 + 22, yy), ln, head_fnt, NAVY)
            yy += 34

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
