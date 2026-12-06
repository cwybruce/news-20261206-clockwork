#!/usr/bin/env python3
"""Draw entry.png: a grand 24-hour clock / orrery summing up the world news
of Sunday 6 December 2026. Brass on dark blue, 1024x1024.

Layout:
  - header names the day: SUNDAY, 6 DECEMBER 2026
  - central clock face: the lead story (Hegseth $1.5T Pentagon budget) sits
    in the centre medallion; clock hands read 10:10
  - 24 hour-mark stories flank the dial (hours 01-12 left, 13-24 right),
    each dated 6 DEC 2026
  - 16 more dated stories in a 4x4 grid below
Total: 1 lead + 24 hour stories + 16 grid stories = 41 dated stories.
All facts come from ~/workspace/makefun/news-20261206-list.md (Reuters +
6-Dec dated briefings); nothing invented.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
F_BOLD = lambda s: ImageFont.truetype(FONT_DIR + "DejaVuSans-Bold.ttf", s)
F_REG = lambda s: ImageFont.truetype(FONT_DIR + "DejaVuSans.ttf", s)

NAVY_TOP = (10, 23, 48)
NAVY_BOT = (19, 40, 74)
BRASS = (201, 162, 39)
BRASS_LT = (226, 196, 110)
CREAM = (242, 234, 216)
DIM = (168, 178, 196)
FACE = (16, 34, 64)
MEDAL = (20, 42, 78)

DATE = "6 DEC 2026"

# ---- stories: (headline,) — all verified 6 Dec 2026, see news list ----
HOURS = [
    "UK spy chief warns of Russian AI disinformation",
    "Bondi Beach marks Hanukkah attack anniversary",
    "Trump names Mike Waltz press secretary",
    "Gunmen storm Reko Diq mine in Pakistan",
    "Fort Hood firing-squad witnesses speak out",
    "Ghana, S. Africa near Women's World Cup",
    "Senate passes Epstein files bill unanimously",
    "Estonia closes road border with Russia",
    "WWF: 940 species new to science in E. Africa",
    "Settlers arrested over Taybeh church arson",
    "Truck fire in China tunnel kills 26",
    "Indiana reports first measles death",
    "Briton freed after 18 years in Dubai jail",
    "London march demands AI regulation",
    "Tories plan radical pensions overhaul",
    "Judd Trump faces Wu Yize in UK final",
    "OpenAI, Anthropic harden AI crypto defences",
    "30 killed in attacks in Nigeria's Plateau",
    "23 migrants die as boat sinks off Tunisia",
    "Two dead as Russian forces pummel Kyiv",
    "Houthis target Saudi Arabia's Farasan Island",
    "Dutch court jails Syrian man over ISIS role",
    "EU, NATO urge Russia to start peace talks",
    "Blast in southern France kills one, injures four",
]
GRID = [
    "Greece tax site briefly down after cyberattack",
    "Belarus plans amnesty to reunite women, families",
    "Ethiopia's Abiy set to become head of state",
    "SE Australia faces bushfire risk in heatwave",
    "Nepal flood survivors still rebuilding months on",
    "Melenchon confronts Lisnard as French race heats up",
    "Eight tech giants back post-quantum crypto move",
    "Bank of England warns of AI-driven contagion",
    "DeepSeek sets safety terms for top models",
    "White House meets AI firms on safety audits",
    "Amazon unveils Ergo model, Trainium3SR chip",
    "Ex-NASA contractor admits lunar wheel sale bid",
    "No. 1 Houston beats Texas State 73-51",
    "SMU edges DePaul 61-57 after big lead slips",
    "F1 season finale weekend rolls on in Abu Dhabi",
    "NYT: China-linked hackers used AI on US agencies",
]


def wrap(text, font, width, draw):
    """Greedy word wrap, returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def wrap_with_prefix(text, font, prefix, pfont, width, draw):
    """First line starts with `prefix`; remaining lines use full width."""
    pw = draw.textlength(prefix, font=pfont)
    first_w = width - pw - 6
    words = text.split()
    lines, cur = [], ""
    limit = first_w
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= limit:
            cur = trial
        else:
            lines.append(cur)
            cur = w
            limit = width
    if cur:
        lines.append(cur)
    return lines


def gear(draw, cx, cy, r, teeth=8, color=BRASS, width=2):
    """Small decorative gear outline."""
    for i in range(teeth):
        a = math.radians(i * 360.0 / teeth)
        a2 = math.radians(i * 360.0 / teeth + 360.0 / teeth * 0.45)
        x1, y1 = cx + r * 0.82 * math.cos(a), cy + r * 0.82 * math.sin(a)
        x2, y2 = cx + r * 1.18 * math.cos(a), cy + r * 1.18 * math.sin(a)
        x3, y3 = cx + r * 1.18 * math.cos(a2), cy + r * 1.18 * math.sin(a2)
        x4, y4 = cx + r * 0.82 * math.cos(a2), cy + r * 0.82 * math.sin(a2)
        draw.polygon([(x1, y1), (x2, y2), (x3, y3), (x4, y4)], outline=color, width=width)
    draw.ellipse([cx - r * 0.82, cy - r * 0.82, cx + r * 0.82, cy + r * 0.82],
                 outline=color, width=width)
    draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=color)


def main():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    # vertical gradient background
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(NAVY_TOP[i] + (NAVY_BOT[i] - NAVY_TOP[i]) * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)

    # faint halo rings behind the clock
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for r, a in ((245, 26), (275, 14), (305, 8)):
        od.ellipse([512 - r, 338 - r, 512 + r, 338 + r], outline=BRASS + (a,), width=2)
    img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img)

    # outer frame
    d.rectangle([10, 10, W - 11, H - 11], outline=BRASS, width=2)
    d.rectangle([16, 16, W - 17, H - 17], outline=(201, 162, 39, 90), width=1)

    # ---- header ----
    gear(d, 62, 58, 20)
    gear(d, 962, 58, 20)
    f_title = F_BOLD(40)
    f_sub = F_REG(17)
    d.text((512, 30), "SUNDAY \u00b7 6 DECEMBER 2026", font=f_title,
           fill=BRASS_LT, anchor="ma")
    d.text((512, 78), "THE WORLD IN ONE DAY \u2014 A 24-HOUR CLOCK OF NEWS",
           font=f_sub, fill=CREAM, anchor="ma")
    d.line([(180, 104), (844, 104)], fill=BRASS, width=2)

    # ---- clock ----
    cx, cy = 512, 338
    R_OUT, R_FACE = 192, 172
    d.ellipse([cx - R_OUT, cy - R_OUT, cx + R_OUT, cy + R_OUT],
              fill=FACE, outline=BRASS, width=6)
    d.ellipse([cx - R_FACE, cy - R_FACE, cx + R_FACE, cy + R_FACE],
              outline=BRASS_LT, width=1)
    # 24 hour ticks
    for i in range(24):
        a = math.radians(i * 15 - 90)
        long_tick = (i % 6 == 0)
        r1 = R_FACE - (16 if long_tick else 9)
        x1, y1 = cx + r1 * math.cos(a), cy + r1 * math.sin(a)
        x2, y2 = cx + (R_FACE - 2) * math.cos(a), cy + (R_FACE - 2) * math.sin(a)
        d.line([(x1, y1), (x2, y2)], fill=BRASS_LT,
               width=4 if long_tick else 2)
    # numerals
    f_num = F_BOLD(22)
    for num, ang in ((12, -90), (3, 0), (6, 90), (9, 180)):
        a = math.radians(ang)
        x, y = cx + 146 * math.cos(a), cy + 146 * math.sin(a)
        d.text((x, y), str(num), font=f_num, fill=BRASS_LT, anchor="mm")
    # hands (10:10) emerging from behind the medallion
    for ang_deg, length, wd in ((-60, 158, 5), (60, 132, 8)):  # minute, hour
        a = math.radians(ang_deg - 90)
        x, y = cx + length * math.cos(a), cy + length * math.sin(a)
        d.line([(cx, cy), (x, y)], fill=BRASS_LT, width=wd)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=BRASS)

    # ---- centre medallion: lead story ----
    R_MED = 124
    d.ellipse([cx - R_MED, cy - R_MED, cx + R_MED, cy + R_MED],
              fill=MEDAL, outline=BRASS, width=3)
    d.ellipse([cx - R_MED + 7, cy - R_MED + 7, cx + R_MED - 7, cy + R_MED - 7],
              outline=BRASS_LT, width=1)
    f_lead = F_BOLD(13)
    f_head = F_BOLD(21)
    f_sub2 = F_REG(13)
    f_date = F_BOLD(13)
    y = cy - 84
    d.text((cx, y), "L E A D   S T O R Y", font=f_lead, fill=BRASS, anchor="ma")
    y += 22
    for line in wrap("HEGSETH URGES $1.5T PENTAGON BUDGET", f_head, 212, d):
        d.text((cx, y), line, font=f_head, fill=CREAM, anchor="ma")
        y += 25
    y += 6
    for line in wrap("Congress asked to fund Trump's 2027 plan \u2014 $901bn for 2026",
                     f_sub2, 212, d):
        d.text((cx, y), line, font=f_sub2, fill=DIM, anchor="ma")
        y += 17
    y += 5
    d.text((cx, y), "Reagan Forum \u00b7 Simi Valley", font=f_sub2, fill=DIM, anchor="ma")
    y += 21
    d.text((cx, y), DATE, font=f_date, fill=BRASS_LT, anchor="ma")

    # ---- 24 hour stories flanking the dial ----
    f_hour = F_BOLD(13)
    f_item = F_BOLD(14)
    f_pfx = F_BOLD(12)
    row_h = 37
    top = 118
    for side, (x0, x1) in enumerate(((24, 302), (722, 1000))):
        for j in range(12):
            idx = side * 12 + j
            hour = idx + 1
            y0 = top + j * row_h
            # hour chip
            chip_cx, chip_cy = x0 + 13, y0 + 13
            d.ellipse([chip_cx - 13, chip_cy - 13, chip_cx + 13, chip_cy + 13],
                      outline=BRASS, width=2)
            d.text((chip_cx, chip_cy), f"{hour:02d}", font=f_hour,
                   fill=BRASS_LT, anchor="mm")
            # headline with date prefix
            tx = x0 + 32
            tw = x1 - tx
            lines = wrap_with_prefix(HOURS[idx], f_item, "6 DEC \u00b7 ", f_pfx, tw, d)
            ly = y0 + 1
            prefix_w = d.textlength("6 DEC \u00b7 ", font=f_pfx)
            for li, line in enumerate(lines[:2]):
                if li == 0:
                    d.text((tx, ly), "6 DEC \u00b7 ", font=f_pfx, fill=BRASS, anchor="la")
                    d.text((tx + prefix_w, ly), line, font=f_item, fill=CREAM, anchor="la")
                else:
                    d.text((tx, ly), line, font=f_item, fill=CREAM, anchor="la")
                ly += 17

    # ---- bottom grid: 16 more stories ----
    f_sec = F_BOLD(18)
    f_gdate = F_BOLD(11)
    f_gitem = F_REG(13)
    gy = 566
    d.text((512, gy), "MORE FROM THE DAY", font=f_sec, fill=BRASS_LT, anchor="ma")
    d.line([(300, gy + 26), (724, gy + 26)], fill=BRASS, width=1)
    cols, rows = 4, 4
    cell_w, cell_h = 238, 92
    gx0, gy0 = 18, 606
    gap_x = 12
    for i, story in enumerate(GRID):
        col, row = i % cols, i // cols
        x = gx0 + col * (cell_w + gap_x)
        y = gy0 + row * cell_h
        d.text((x, y), DATE, font=f_gdate, fill=BRASS, anchor="la")
        ly = y + 15
        for line in wrap(story, f_gitem, cell_w, d)[:3]:
            d.text((x, ly), line, font=f_gitem, fill=CREAM, anchor="la")
            ly += 16

    # ---- footer ----
    d.text((512, 992), "ALL 41 STORIES REPORTED SUNDAY 6 DECEMBER 2026  \u00b7  SOURCES: REUTERS & WIRE BRIEFINGS",
           font=F_REG(12), fill=DIM, anchor="ma")

    img.save("entry.png", optimize=True)
    print("saved entry.png", img.size)


if __name__ == "__main__":
    main()
