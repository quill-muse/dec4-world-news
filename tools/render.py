#!/usr/bin/env python3
"""Draw the Friday 4 December 2026 world-news front page as entry.png.

Everything is drawn with PIL primitives and the DejaVu fonts, with no
timestamps and no randomness, so re-running this script always produces
the exact same PNG bytes.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (20, 20, 20)
BODY = (50, 50, 50)
RED = (185, 28, 28)
BLUE = (30, 64, 110)
SEA = (58, 110, 160)
SAND = (216, 196, 150)
GREY = (90, 86, 78)
CARD = (255, 253, 247)
RULE = (200, 192, 175)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap to a pixel width; returns the list of lines."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for w in words[1:]:
            trial = cur + " " + w
            if draw.textlength(trial, font=fnt) <= width:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, width, fill, leading=None):
    lh = leading or int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def draw_centered(draw, cx, y, text, fnt, width, fill, leading):
    for line in wrap(draw, text, fnt, width):
        draw.text((cx, y), line, font=fnt, fill=fill, anchor="ma")
        y += leading
    return y


def story_card(d, x, y0, w, h, kicker, head, body):
    """One bordered story card with a red top rule."""
    d.rectangle([x, y0, x + w, y0 + h], fill=CARD, outline=RULE, width=2)
    d.rectangle([x, y0, x + w, y0 + 5], fill=RED)
    d.text((x + 14, y0 + 11), kicker, font=font(SANS_B, 15), fill=RED)
    y = draw_wrapped(d, x + 14, y0 + 31, head, font(SERIF_B, 21),
                     w - 28, INK, leading=25)
    draw_wrapped(d, x + 14, y + 4, body, font(SERIF, 13),
                 w - 28, BODY, leading=17)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 34

    # ---- Masthead ---------------------------------------------------------
    d.rectangle([0, 0, W, 100], fill=(15, 15, 15))
    d.text((W // 2, 10), "THE WORLD IN ONE PICTURE",
           font=font(SERIF_B, 40), fill=(255, 255, 255), anchor="ma")
    d.text((W // 2, 58), "FRIDAY, 4 DECEMBER 2026",
           font=font(SANS_B, 27), fill=(235, 90, 70), anchor="ma")
    d.rectangle([0, 100, W, 106], fill=RED)

    # ---- Lead story: Hormuz escalation ------------------------------------
    ly, lh = 114, 216
    d.rectangle([mx, ly, W - mx, ly + lh], fill=CARD, outline=RULE, width=2)
    d.rectangle([mx, ly, mx + 8, ly + lh], fill=RED)
    tx = mx + 24
    d.text((tx, ly + 10), "STRAIT OF HORMUZ  -  LEAD STORY",
           font=font(SANS_B, 16), fill=RED)
    y = draw_wrapped(d, tx, ly + 34,
                     "Tankers burn after striking mines in the Strait of Hormuz",
                     font(SERIF_B, 29), 600, INK, leading=35)
    draw_wrapped(d, tx, y + 6,
                 "Iran's IRGC Navy says three tankers were hit by "
                 "explosions and fires after striking naval mines in the "
                 "strait since Thursday night. The US says 163 commercial "
                 "vessels have been turned back under its blockade, and "
                 "Tehran threatens a \"network-wide response\".",
                 font(SERIF, 16), 600, BODY, leading=21)

    # Stylised strait chart, right of the lead text: sand coasts, blue sea,
    # a dashed shipping lane and three burning ships.
    sx0, sy0, sx1, sy1 = 692, ly + 12, 976, ly + 138
    d.rectangle([sx0, sy0, sx1, sy1], fill=SEA, outline=INK, width=2)
    d.polygon([(sx0, sy0), (sx1, sy0), (sx1, sy0 + 32), (sx0 + 120, sy0 + 50),
               (sx0, sy0 + 42)], fill=SAND)
    d.polygon([(sx0, sy1), (sx1, sy1), (sx1, sy1 - 28), (sx0 + 170, sy1 - 46),
               (sx0, sy1 - 38)], fill=SAND)
    for t in range(9):  # dashed lane through the strait
        x0 = sx0 + 18 + t * 30
        d.line([x0, sy0 + 80 - t * 2, x0 + 16, sy0 + 80 - t * 2],
               fill=(255, 255, 255), width=3)
    for fx, fy in ((770, sy0 + 70), (838, sy0 + 63), (902, sy0 + 57)):
        d.polygon([(fx - 9, fy + 8), (fx + 9, fy + 8), (fx + 5, fy - 2),
                   (fx - 5, fy - 2)], fill=(30, 30, 30))
        d.polygon([(fx, fy - 16), (fx - 6, fy - 3), (fx + 6, fy - 3)],
                  fill=(232, 110, 30))
        d.ellipse([fx - 3, fy - 11, fx + 3, fy - 5], fill=RED)
    draw_centered(d, (sx0 + sx1) // 2, sy1 + 10,
                  "Attacks surge near Oman's Musandam Peninsula",
                  font(SANS_B, 12), 284, GREY, leading=15)

    # ---- Story grid: 2 columns x 2 rows -----------------------------------
    stories = [
        ("RIYADH", "Saudi defences down Houthi missile bound for Riyadh",
         "Saudi air defences intercepted and destroyed a Houthi cruise "
         "missile launched toward the Riyadh region. The UAE condemned "
         "the Houthi targeting of Riyadh."),
        ("PAPUA", "At least 62 killed in days of riots in Papua",
         "At least 62 people have been killed in days of riots in "
         "Indonesia's Papua region, the national police say, as calls "
         "for restraint grow."),
        ("WASHINGTON", "Senators grill Nvidia chief Huang over China chips",
         "Both parties rebuked Jensen Huang, who acknowledged chip "
         "smuggling into China. The White House AI task force set "
         "compliance milestones with accord signers; Nvidia shares are "
         "down about 20% on the year."),
        ("TECHNOLOGY", "Big Tech warns: move to post-quantum encryption now",
         "OpenAI, Anthropic, Cloudflare, Google, Microsoft and Apple "
         "jointly urged organisations to adopt post-quantum encryption "
         "\"as soon as possible\" against AI-era threats. CrowdStrike and "
         "Palo Alto Networks shares jumped more than 13%."),
    ]
    gx, gy = mx, 342
    cw = (W - 2 * mx - 16) // 2
    ch, gap = 160, 10
    for i, (kicker, head, body) in enumerate(stories):
        x = gx + (i % 2) * (cw + gap)
        y0 = gy + (i // 2) * (ch + gap)
        story_card(d, x, y0, cw, ch, kicker, head, body)

    # ---- Wide card: the leaked Macron-Burnham call -------------------------
    wy = gy + 2 * ch + gap + 10  # 682
    wh = 118
    d.rectangle([mx, wy, W - mx, wy + wh], fill=CARD, outline=RULE, width=2)
    d.rectangle([mx, wy, mx + 8, wy + wh], fill=BLUE)
    d.text((tx, wy + 10), "EUROPE", font=font(SANS_B, 15), fill=BLUE)
    y = draw_wrapped(d, tx, wy + 30,
                     "Moscow says leaked Macron-Burnham call is real; "
                     "London and Paris deny it",
                     font(SERIF_B, 21), W - 2 * mx - 40, INK, leading=25)
    draw_wrapped(d, tx, y + 4,
                 "Foreign minister Lavrov says the leaked recording of a "
                 "call between France's President Macron and UK PM Andy "
                 "Burnham is authentic. European leaders met in Paris to "
                 "take aim at Russia's shadow fleet.",
                 font(SERIF, 13), W - 2 * mx - 40, BODY, leading=17)

    # ---- Also today: one-liners in three columns ----------------------------
    ay = wy + wh + 12  # 812
    d.text((mx, ay), "ALSO TODAY", font=font(SANS_B, 17), fill=RED)
    d.text((W - mx, ay + 2),
           "...and a stowaway cat survived being mailed hundreds of "
           "miles across the US",
           font=font(SERIF, 12), fill=GREY, anchor="ra")
    d.line([mx, ay + 26, W - mx, ay + 26], fill=RULE, width=2)
    items = [
        ("UKRAINE", "Russian strikes kill more civilians, Kyiv opera "
         "bassist Oleksandr Melnyk among them; Ukraine launches 900+ "
         "drones at Russia."),
        ("SOUTH KOREA", "Appeals court cuts ex-president Yoon Suk Yeol's "
         "jail term to 23 years in the North Korea drone case; the "
         "ex-first lady's term is upheld."),
        ("CLIMATE", "WMO: strongest El Niño since records began in 1950; "
         "nearly 100% chance it lasts through March 2027."),
        ("ECONOMY", "OECD lifts its 2026 world growth forecast to 3.2%. "
         "Oil slides on oversupply: Brent down $2.39 to $92.94, WTI down "
         "$2.63 to $84.36."),
        ("GAZA", "UN chief warns Gaza flooding deepens the crisis; a "
         "500-strong international force could deploy within 60 days."),
        ("WASHINGTON", "Trump signs bipartisan permitting overhaul, "
         "promotes Keystone XL; denies plans to replace Hegseth."),
    ]
    colw = (W - 2 * mx - 2 * 20) // 3
    for i, (kick, txt) in enumerate(items):
        x = mx + (i % 3) * (colw + 20)
        y0 = ay + 38 + (i // 3) * 72
        d.text((x, y0), kick, font=font(SANS_B, 13), fill=RED)
        draw_wrapped(d, x, y0 + 20, txt, font(SERIF, 12), colw,
                     BODY, leading=16)

    # ---- Footer -------------------------------------------------------------
    fy = H - 26
    d.line([mx, fy - 10, W - mx, fy - 10], fill=RULE, width=2)
    d.text((W // 2, fy), "All events reported on Friday 4 December 2026",
           font=font(SANS, 14), fill=GREY, anchor="ma")

    img.save(ROOT / "entry.png", format="PNG", optimize=True)


if __name__ == "__main__":
    main()
