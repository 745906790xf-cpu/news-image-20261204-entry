#!/usr/bin/env python3
"""Draw the 4 December 2026 front page ("The World Today") with Pillow.

Fresh code for the news-image-20261204 bounty. All stories below were
first reported on Friday 4 December 2026 (cross-checked against SCMP,
Just Security's Early Edition and the day's wire summaries):
  - Papua unrest: 62 dead, 69 injured, 11,111 displaced (Wamena 39)
  - Sarov blast: 5 dead at Russia's Federal Nuclear Centre, no radiation
  - Kim Jong Un heads home after his first state visit to China in 15 years
  - Kremlin's purported Burnham-Macron transcript denounced as fake
  - Houthi strike on a Saudi base kills Syria's navy commander + 3 officers
  - Gaza stabilisation force 'within 30-60 days', up to 500 troops in Rafah
  - Edmundo Gonzalez returns to Venezuela after two years in exile
  - Numbers: 3,000+ billionaires (wealth near $20tn), 6,000 US jobs shed
    in November, 39 C in Sydney's first summer heatwave.

Output: poster.png, 1024x1024, deterministic (no randomness, no time).
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "poster.png")

PAPER = (247, 242, 232)
INK = (26, 26, 26)
NAVY = (31, 58, 95)
RED = (176, 42, 30)
GOLD = (192, 138, 30)
TEAL = (14, 107, 107)
GREY = (110, 108, 100)
LINE = (200, 192, 175)
WHITE = (250, 248, 243)


def font(name, size):
    """Try a list of font files; fall back to PIL's default bitmap font."""
    for path in (
        f"/usr/share/fonts/truetype/dejavu/{name}",
        f"/usr/share/fonts/truetype/liberation/{name}",
        f"/usr/share/fonts/truetype/noto/{name}",
    ):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap by pixel width; returns a list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, xy, text, fnt, max_w, fill, leading=None):
    """Draw wrapped text; returns the y just below the last line."""
    x, y = xy
    leading = leading or int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, y, x0=36, x1=988, fill=INK, width=2):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def flame_scene(draw, x0, y0, x1, y1):
    """Abstract dusk scene: dark sky, orange flame tongues, rooftops."""
    draw.rectangle([x0, y0, x1, y1], fill=(28, 22, 30))
    # low sun
    cx, cy, r = (x0 + x1) // 2, y0 + 64, 34
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(214, 96, 32))
    # flame tongues
    flames = [
        (x0 + 30, y1 - 150, 70, 150, (214, 96, 32)),
        (x0 + 110, y1 - 190, 56, 190, (232, 140, 40)),
        (x0 + 180, y1 - 130, 64, 130, (176, 42, 30)),
        (x0 + 250, y1 - 175, 58, 175, (214, 96, 32)),
    ]
    for fx, fy, fw, fh, col in flames:
        draw.polygon(
            [(fx, fy + fh), (fx + fw // 2, fy), (fx + fw, fy + fh)],
            fill=col,
        )
    # rooftop silhouettes
    base = y1 - 46
    draw.rectangle([x0, base, x1, y1], fill=(12, 10, 14))
    for rx, rw, rh in ((x0 + 12, 90, 34), (x0 + 130, 70, 52),
                       (x0 + 230, 84, 30)):
        draw.rectangle([rx, base - rh, rx + rw, base], fill=(12, 10, 14))
        draw.polygon([(rx, base - rh), (rx + rw // 2, base - rh - 18),
                      (rx + rw, base - rh)], fill=(12, 10, 14))
    draw.text((x0 + 12, y1 - 24), "WAMENA, PAPUA", font=SANS_B(13),
              fill=(232, 220, 200))


def story_card(draw, x, y, w, h, tag, color, letter, headline, summary):
    """One grid card: coloured letter chip on the left, text on the right."""
    draw.rectangle([x, y, x + w - 1, y + h - 1], outline=LINE, width=1)
    draw.rectangle([x, y, x + 92, y + h - 1], fill=color)
    draw.text((x + 30, y + 38), letter, font=SERIF_B(52), fill=WHITE)
    draw.text((x + 104, y + 12), tag, font=SANS_B(12), fill=color)
    para(draw, (x + 104, y + 34), headline, SANS_B(19), w - 120, INK,
         leading=23)
    para(draw, (x + 104, y + 82), summary, SANS(14), w - 120, (70, 68, 60),
         leading=18)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 104], fill=NAVY)
    d.text((512, 14), "THE WORLD TODAY", font=SERIF_B(56), fill=WHITE,
           anchor="ma")
    d.text((512, 78), "FRIDAY 4 DECEMBER 2026", font=SANS_B(17),
           fill=(216, 200, 150), anchor="ma")
    d.text((36, 78), "ONE DAY · ONE IMAGE", font=SANS(13),
           fill=(180, 190, 205))
    d.text((988, 78), "WORLD EDITION", font=SANS(13),
           fill=(180, 190, 205), anchor="ra")
    d.rectangle([0, 104, W, 110], fill=GOLD)

    # ---- lead story ----
    y = 128
    d.text((36, y), "LEAD  ·  INDONESIA", font=SANS_B(14), fill=RED)
    y = para(d, (36, y + 24), "62 killed as unrest sweeps Papua",
             SERIF_B(40), 580, INK, leading=46)
    y = para(d, (36, y + 6),
             "Violence sparked by a dormitory arson leaves 69 injured and "
             "11,111 displaced; peace appeals mount as the toll climbs.",
             SERIF(18), 580, (60, 58, 52), leading=24)
    flame_scene(d, 648, 128, 988, 372)
    rule(d, 392)

    # ---- numbers strip ----
    stats = [
        ("62", "killed in Papua unrest"),
        ("5", "dead in Sarov blast"),
        ("3,000+", "billionaires worldwide"),
        ("6,000", "US jobs shed in Nov."),
        ("39°C", "Sydney heatwave"),
    ]
    x = 36
    bw = (988 - 36 - 4 * 12) // 5
    for num, label in stats:
        d.rectangle([x, 404, x + bw, 486], outline=LINE, width=1)
        d.text((x + bw // 2, 412), num, font=SERIF_B(30), fill=RED,
               anchor="ma")
        d.text((x + bw // 2, 452), label, font=SANS(12), fill=(70, 68, 60),
               anchor="ma")
        x += bw + 12
    rule(d, 500)

    # ---- more of the day ----
    d.text((36, 514), "MORE OF THE DAY", font=SANS_B(15), fill=NAVY)
    rule(d, 540, fill=GOLD, width=3)

    cards = [
        ("RUSSIA", RED, "S", "Blast kills five at Russia's nuclear centre",
         "Fire at the Sarov research site; officials say no radiation released."),
        ("CHINA", NAVY, "K", "Kim heads home after first state visit to China in 15 years",
         "North Korean leader ends Beijing trip, his first state visit in 15 years."),
        ("EUROPE", TEAL, "T", "Kremlin 'call' transcript denounced as fake",
         "London and Paris reject the purported Burnham-Macron conversation."),
        ("MIDEAST", (150, 90, 20), "H", "Houthi strike on Saudi base kills Syria navy chief",
         "Four Syrian officers dead in the attack, officials tell AP."),
        ("GAZA", (90, 60, 120), "G", "Gaza force 'within 30-60 days', board says",
         "Up to 500 troops to start in Rafah, peace board chief says."),
        ("AMERICAS", (40, 110, 60), "V", "González returns to Venezuela from exile",
         "Opposition figure lands in Caracas after two years in Spain."),
    ]
    gx, gy = 36, 556
    cw, ch = 464, 128
    for i, (tag, color, letter, head, summ) in enumerate(cards):
        cx = gx + (i % 2) * (cw + 24)
        cy = gy + (i // 2) * (ch + 14)
        story_card(d, cx, cy, cw, ch, tag, color, letter, head, summ)

    # ---- footer ----
    rule(d, 972)
    d.text((36, 982), "THE WORLD TODAY — Friday 4 December 2026",
           font=SANS_B(13), fill=INK)
    d.text((988, 982), "Stories first reported 4 December 2026",
           font=SANS(13), fill=GREY, anchor="ra")

    img.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
