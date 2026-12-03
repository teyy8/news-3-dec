#!/usr/bin/env python3
"""Draw 'The Day, Clearly' v2 — same 36 stories as v1, with a 3D visual.

Run:  python3 generate_v2.py
Writes: entry-v2.png  (1024x1024, cream paper, black ink, one deep-teal accent)

v2 keeps ALL 36 stories, dates, sources, regions, UTC timeline, DATE CHECK
and CLAIM/REPORTED tags exactly as in v1 / SOURCES.md. What is new is the
3D look: a pseudo-3D isometric Kyiv lead scene, 3D pin markers on the map,
and layered panels with drop shadows — while all text stays flat and legible.
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (248, 243, 230)
INK = (17, 17, 17)
TEAL = (14, 90, 87)
TEAL_LT = (220, 232, 228)
GREY = (90, 88, 80)

F_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Wrap text to a pixel width; returns list of lines."""
    lines = []
    for para in text.split("\n"):
        words, line = para.split(), ""
        for w in words:
            trial = (line + " " + w).strip()
            if draw.textlength(trial, font=fnt) <= width:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = w
        if line:
            lines.append(line)
    return lines


def draw_wrapped(draw, x, y, text, fnt, width, fill=INK, leading=None, max_lines=None):
    lines = wrap(draw, text, fnt, width)
    if max_lines:
        lines = lines[:max_lines]
    lh = leading or int(fnt.size * 1.25)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


# --- The news: 40 stories, first reported 3 Dec 2026, 8 regions -----------
# Headlines fit one line, decks fit one line, in a 222px column.
REGIONS = [
    ("EUROPE", [
        ("Kyiv strikes kill 24; embassy hit",
         "Ten dead in Kyiv area; opera house hit.", "AFP"),
        ("Ukraine fires mass drone wave",
         "Moscow says it downed 918. [CLAIM]", "France 24"),
        ("Rubio warns war could spread",
         "NATO allies split on missile defence.", "Euronews"),
        ("Spain's winner calls Zelenskyy",
         "First overseas call after the poll.", "AFP"),
        ("Latvia keeps border open",
         "Checks tightened; no closure.", "Reuters"),
    ]),
    ("MIDDLE EAST", [
        ("UAE quits Sudan Quad group",
         "Withdraws at once; no agreement.", "AllAfrica"),
        ("Hezbollah case sent to court",
         "Lebanon refers explosives case.", "Qatar Tribune"),
        ("Rain floods tents in Gaza",
         "Storm swamps the displaced.", "Qatar Tribune"),
        ("Eisenkot nears power in Israel",
         "Coalition deals sealed in Israel.", "IBC"),
        ("Israel razes six settler outposts",
         "After church arson draws Pope's ire.", "IBC"),
    ]),
    ("ASIA", [
        ("Kim meets Xi in Beijing",
         "First China state visit in 15 years.", "Reuters"),
        ("India passes delimitation bills",
         "Lok Sabha votes 363-166.", "Jagran Josh"),
        ("Muhyiddin acquitted",
         "Sedition charge dropped; royal pardon.", "Reuters"),
        ("Indonesia to cut state firms",
         "1,000 firms to go by 2027: Prabowo.", "Reuters"),
        ("Hasina delays return to 31 Dec",
         "Ex-PM cites extradition row.", "Times of Oman"),
    ]),
    ("AFRICA", [
        ("Mauritania boat toll: 224 [REPORTED]",
         "171 of 395 aboard survived: BBC.", "BBC / DPA"),
        ("112 bodies found in Cape Town",
         "Cremation fraud probe widens.", "Qatar Tribune"),
        ("Ebola deaths pass 6,000",
         "12,000 cases; teams under attack.", "AP"),
        ("Dangote refinery IPO milestone",
         "Nigeria's industrial giant lists.", "Qatar Tribune"),
    ]),
    ("NORTH AMERICA", [
        ("Senate sends Epstein bill to Trump",
         "Unanimous vote for the act.", "Manila Times"),
        ("Fort Hood execution set 5 Dec",
         "Army sets Saturday execution date.", "AP"),
        ("Ford recalls 704,000 cars",
         "Carbon monoxide leak risk.", "Manila Times"),
        ("Trump approves Syria aid",
         "US support for Damascus.", "Manila Times"),
        ("Month's rain floods California",
         "Floods and mudslides hit the south.", "KTLA"),
    ]),
    ("LATIN AMERICA", [
        ("500+ gang suspects on trial",
         "Mass Barrio 18 trial opens.", "Qatar Tribune"),
        ("Mexico MPs camp at poll body",
         "Protests planned over the row.", "Arab News"),
        ("Paraguay ex-first lady charged",
         "Money laundering after bank collapse.", "AFP"),
        ("Haiti opens new public hospital",
         "Rare win over the gangs.", "Manila Times"),
    ]),
    ("OCEANIA", [
        ("PNG rejects Bougainville bid",
         "Parliament votes it down.", "Qatar Tribune"),
        ("Fiji sells water as rivers dry",
         "El Nino drought hits villages.", "Qatar Tribune"),
        ("Bondi survivors recall shooting",
         "A year on, Australia remembers.", "Jerusalem Post"),
    ]),
    ("BUSINESS, TECH & SCIENCE", [
        ("Warren Buffett dies at 96",
         "The 'Oracle of Omaha'.", "Qatar Tribune"),
        ("Michael Caine dies at 93",
         "Two-time Oscar winner.", "Jagran Josh"),
        ("Nvidia subpoenaed over China chips",
         "Huang to testify to Congress.", "NBC / Reuters"),
        ("World passed 2C warming",
         "Monthly threshold crossed.", "Deccan Chronicle"),
        ("DART crater in new images",
         "ESA's Hera photographs Dimorphos.", "ESA"),
    ]),
]

LEAD = ("Russian strikes kill 24\nacross Ukraine",
        "Strikes on Wednesday killed at least 24 people across Ukraine, ten "
        "in the Kyiv area. The German embassy was damaged.")

HEADLINES = [
    ("KIM MEETS XI IN BEIJING",
     "First China state visit in 15 years."),
    ("EPSTEIN BILL GOES TO TRUMP",
     "Unanimous vote for transparency act."),
    ("BUFFETT DIES AT 96",
     "Berkshire Hathaway's builder, gone."),
    ("UAE QUITS SUDAN GROUP",
     "Abu Dhabi walks out of the Quad."),
]

# (UTC time, label) — times as reported on 3 Dec 2026.
TIMELINE = [
    ("00:35", "Japan services PMI slows to a 6-month low"),
    ("04:53", "Walmart names Rohit Bhagat as Flipkart CEO"),
    ("05:13", "Indonesia to cut state firms to 70"),
    ("06:36", "Muhyiddin acquitted in Malaysia"),
    ("07:02", "Rubio warns of wider Ukraine war"),
    ("07:56", "Kyiv strikes: 24 dead, embassy hit"),
]

# (lon, lat, label) for the schematic map.
MAP_DOTS = [
    (-122, 37, "California"), (-99, 19, "Mexico"), (-77, 39, "Washington"),
    (-58, -25, "Paraguay"), (30, 50, "Kyiv"), (13, 52, "Berlin"),
    (35, 33, "Gaza"), (32, 15, "Khartoum"), (-16, 18, "Mauritania"),
    (18, -34, "Cape Town"), (77, 28, "New Delhi"), (101, 3, "Kuala Lumpur"),
    (116, 39, "Beijing"), (139, 35, "Tokyo"), (151, -34, "Sydney"),
]


def iso_block(draw, x, base, w, h, depth=18, top=(214, 210, 198),
              left=(88, 86, 78), right=(17, 17, 17)):
    """Draw one pseudo-3D building block: top face, left face, front face."""
    # top face (parallelogram, shifted up-left by depth)
    draw.polygon([(x, base - h), (x + depth, base - h - depth // 2),
                  (x + w + depth, base - h - depth // 2),
                  (x + w, base - h)], fill=top)
    # left face (extends down to the ground line so the block sits on it)
    draw.polygon([(x, base - h), (x + depth, base - h - depth // 2),
                  (x + depth, base), (x, base)], fill=left)
    # front face
    draw.rectangle([x + depth, base - h - depth // 2,
                    x + w + depth, base], fill=right)
    return x + depth


def draw_lead_scene(draw, x, y, w, h):
    """Kyiv skyline in pseudo-3D: isometric blocks, depth, shadows, smoke."""
    # 3D base slab: the whole scene sits on a raised slab with a shadow
    draw.rectangle([x + 6, y + 8, x + w + 6, y + h + 6], fill=(205, 198, 182))
    draw.rectangle([x, y, x + w, y + h], fill=(233, 226, 208))
    draw.rectangle([x, y, x + w, y + 58], fill=TEAL)
    # teal sun with a soft halo
    draw.ellipse([x + w - 88, y + 4, x + w - 24, y + 64], fill=(248, 243, 230))
    draw.ellipse([x + w - 78, y + 12, x + w - 34, y + 56], fill=(248, 243, 230))
    # layered smoke columns (3D puffs, back to front)
    for sx, sy, r, col in [(x + 90, y + 78, 26, (180, 176, 166)),
                           (x + 118, y + 62, 20, (150, 146, 136)),
                           (x + 330, y + 84, 24, (180, 176, 166)),
                           (x + 356, y + 66, 18, (150, 146, 136))]:
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=col)
        draw.ellipse([sx - r // 2, sy - r // 2, sx + r // 2, sy + r // 2],
                     fill=(205, 200, 190))
    # ground shadow band, then isometric skyline
    base = y + h - 34
    draw.rectangle([x, base, x + w, y + h], fill=(120, 116, 104))
    buildings = [(0, 62, 62), (58, 84, 84), (138, 54, 54), (188, 92, 92),
                 (276, 66, 66), (338, 80, 80), (414, 58, 58), (468, 86, 86),
                 (540, 42, 60)]
    for bx, bw, bh in buildings:
        # each block's shadow falls to the right on the ground
        draw.polygon([(x + bx + 18, base), (x + bx + bw + 34, base),
                      (x + bx + bw + 22, base + 10), (x + bx + 6, base + 10)],
                     fill=(100, 96, 86))
        iso_block(draw, x + bx, base, bw, bh)
    # 3D dome + spire in the middle, standing taller than the blocks
    dx = x + 300
    draw.polygon([(dx + 18, base - 118), (dx + 36, base - 136),
                  (dx + 48, base - 118)], fill=(214, 210, 198))
    draw.ellipse([dx, base - 118, dx + 30, base - 88], fill=INK)
    draw.polygon([(dx + 15, base - 150), (dx + 8, base - 112),
                  (dx + 22, base - 112)], fill=INK)
    draw.rectangle([dx, base - 88, dx + 30, base], fill=INK)
    # lit windows on the front faces (offset by the block depth)
    for wx in range(x + 12 + 18, x + w - 10, 26):
        for wy in (base - 70 - 9, base - 46 - 9, base - 22 - 9):
            if (wx * 7 + wy) % 3 == 0:
                draw.rectangle([wx, wy, wx + 7, wy + 9], fill=(248, 243, 230))
    draw.rectangle([x, base + 10, x + w, y + h], fill=INK)
    draw.text((x + 10, y + h - 28),
              "KYIV — SMOKE OVER THE CAPITAL AFTER THE STRIKES. (AFP, 3 DEC)",
              font=font(F_SANS_B, 11), fill=(248, 243, 230))


def draw_map(draw, x, y, w, h):
    # 3D raised slab: shadow layers under the map panel so it floats
    draw.rectangle([x + 6, y + 6, x + w + 6, y + h + 6], fill=(205, 198, 182))
    draw.rectangle([x + 3, y + 3, x + w + 3, y + h + 3], fill=(233, 226, 208))
    draw.rectangle([x, y, x + w, y + h], fill=TEAL_LT, outline=INK, width=1)
    draw.text((x + 10, y + 6), "WHERE IT HAPPENED  —  3D MAP, 3 DEC 2026",
              font=font(F_SANS_B, 12), fill=TEAL)
    # graticule
    for gx in range(1, 8):
        gx0 = x + gx * w // 8
        draw.line([(gx0, y + 26), (gx0, y + h - 4)], fill=(190, 205, 200), width=1)
    for gy in range(1, 3):
        gy0 = y + 26 + gy * (h - 30) // 3
        draw.line([(x, gy0), (x + w, gy0)], fill=(190, 205, 200), width=1)
    # raised land blocks: a few low 3D slabs marking the main regions
    for bx, by, bw, bh in [(x + 30, y + 28, 70, 14), (x + 430, y + 28, 90, 14),
                           (x + 620, y + 30, 80, 12), (x + 790, y + 32, 60, 12)]:
        draw.rectangle([bx + 3, by + 3, bx + bw + 3, by + bh + 3],
                       fill=(190, 205, 200))
        draw.rectangle([bx, by, bx + bw, by + bh], fill=(205, 220, 214))
    for lon, lat, label in MAP_DOTS:
        px = x + int((lon + 180) / 360 * w)
        py = y + 26 + int((90 - lat) / 180 * (h - 30))
        # 3D pin: drop shadow, stem, sphere with a highlight
        draw.ellipse([px - 4, py + 8, px + 8, py + 14], fill=(150, 160, 155))
        draw.line([(px, py), (px, py + 9)], fill=INK, width=2)
        draw.ellipse([px - 5, py - 12, px + 5, py - 2], fill=TEAL, outline=INK, width=1)
        draw.ellipse([px - 3, py - 11, px, py - 8], fill=(248, 243, 230))
        if label == "Kyiv":
            draw.text((px - 38, py - 26), label, font=font(F_SANS_B, 11), fill=INK)
        elif label in ("Beijing", "Sydney", "California"):
            draw.text((px + 8, py - 6), label, font=font(F_SANS_B, 11), fill=INK)


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    M = 28  # margin
    # ---- masthead ------------------------------------------------------
    d.text((M, 18), "THE DAY, CLEARLY", font=font(F_SERIF_B, 56), fill=INK)
    d.text((M, 82), "THURSDAY 3 DECEMBER 2026",
           font=font(F_SANS_B, 19), fill=TEAL)
    d.text((M, 106), "36 STORIES  •  8 REGIONS  •  ALL FIRST REPORTED ON 3 DEC 2026",
           font=font(F_SANS_B, 13), fill=GREY)
    d.rectangle([M, 128, W - M, 131], fill=INK)
    d.rectangle([M, 134, W - M, 135], fill=INK)

    # ---- lead band ------------------------------------------------------
    ly, lh = 146, 180
    draw_lead_scene(d, M, ly, 600, lh)
    lx = M + 616
    d.text((lx, ly + 2), "LEAD", font=font(F_SANS_B, 14), fill=TEAL)
    y = draw_wrapped(d, lx, ly + 24, LEAD[0], font(F_SERIF_B, 25),
                     W - M - lx, leading=30)
    y = draw_wrapped(d, lx, y + 8, LEAD[1], font(F_SERIF, 13),
                     W - M - lx, leading=18, max_lines=4)
    d.text((lx, ly + lh - 16), "Source: AFP / Reuters  •  3 Dec 2026",
           font=font(F_SANS_B, 11), fill=GREY)

    # ---- 4 headline strip ------------------------------------------------
    hy, hh = 336, 92
    cw = (W - 2 * M - 3 * 10) // 4
    for i, (head, deck) in enumerate(HEADLINES):
        x0 = M + i * (cw + 10)
        d.rectangle([x0 + 4, hy + 4, x0 + cw + 4, hy + hh + 4],
                    fill=(205, 198, 182))
        d.rectangle([x0, hy, x0 + cw, hy + hh], outline=INK, width=1)
        d.rectangle([x0, hy, x0 + cw, hy + 22], fill=TEAL)
        d.text((x0 + 8, hy + 4), f"0{i + 1}", font=font(F_SANS_B, 12),
               fill=(248, 243, 230))
        y2 = draw_wrapped(d, x0 + 8, hy + 28, head, font(F_SANS_B, 15),
                          cw - 16, leading=18, max_lines=2)
        draw_wrapped(d, x0 + 8, y2 + 4, deck, font(F_SANS, 11),
                     cw - 16, leading=13, max_lines=1)

    # ---- schematic map ---------------------------------------------------
    draw_map(d, M, 440, W - 2 * M, 52)

    # ---- region grid: 4 columns x 2 rows ----------------------------------
    gy, gh = 504, 368
    gw = (W - 2 * M - 3 * 10) // 4
    for i, (region, stories) in enumerate(REGIONS):
        col, row = i % 4, i // 4
        x0 = M + col * (gw + 10)
        y0 = gy + row * (gh // 2 + 10)
        cell_h = gh // 2
        d.rectangle([x0 + 4, y0 + 4, x0 + gw + 4, y0 + cell_h + 4],
                    fill=(205, 198, 182))
        d.rectangle([x0, y0, x0 + gw, y0 + cell_h], outline=INK, width=1)
        d.rectangle([x0, y0, x0 + gw, y0 + 24], fill=INK)
        d.text((x0 + 8, y0 + 5), region, font=font(F_SANS_B, 12),
               fill=(248, 243, 230))
        yy = y0 + 30
        for head, deck, src in stories:
            yy = draw_wrapped(d, x0 + 8, yy, head, font(F_SANS_B, 12),
                              gw - 16, leading=14, max_lines=1)
            yy = draw_wrapped(d, x0 + 8, yy + 1, deck + f"  ({src})",
                              font(F_SANS, 8.5), gw - 16, leading=11,
                              max_lines=1)
            yy += 5
            if yy > y0 + cell_h - 8:
                break

    # ---- UTC timeline ------------------------------------------------------
    ty = 882
    d.text((M, ty), "THE DAY IN UTC", font=font(F_SANS_B, 13), fill=TEAL)
    d.line([(M, ty + 34), (W - M, ty + 34)], fill=INK, width=2)
    for i, (t, label) in enumerate(TIMELINE):
        x0 = M + i * (W - 2 * M) // 6 + 6
        d.ellipse([x0 - 5, ty + 29, x0 + 5, ty + 39], fill=TEAL, outline=INK, width=1)
        d.text((x0 - 4, ty + 44), t, font=font(F_SANS_B, 12), fill=INK)
        draw_wrapped(d, x0 - 4, ty + 62, label, font(F_SANS, 10),
                     (W - 2 * M) // 6 - 8, leading=12, max_lines=2)

    # ---- footer: date check + sources --------------------------------------
    fy = 972
    d.rectangle([M, fy, W - M, fy + 2], fill=INK)
    d.text((M, fy + 8),
           "DATE CHECK — Every story here was first reported on Thu 3 Dec 2026. "
           "Left out as old news: the 2 Dec Estonia border reports and the 29 Nov Spanish election.",
           font=font(F_SANS_B, 11), fill=TEAL)
    d.text((M, fy + 26),
           "Sources: Reuters  •  AFP  •  AP  •  BBC  •  France 24  •  Euronews  •  NBC  •  Bloomberg  •  "
           "Manila Times  •  Qatar Tribune  •  Times of Oman  •  Arab News  •  Deccan Chronicle  •  ESA",
           font=font(F_SANS, 10), fill=GREY)
    d.text((M, fy + 42),
           "Contested claims are tagged CLAIM / REPORTED and never stated as fact. "
           "Drawn scenes are illustrations, not photographs.",
           font=font(F_SANS, 10), fill=GREY)

    img.save("entry-v2.png", optimize=True)
    print("saved entry-v2.png", img.size)


if __name__ == "__main__":
    main()
