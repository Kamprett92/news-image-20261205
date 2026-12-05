#!/usr/bin/env python3
"""Render THE SATURDAY GLOBE — a 1024x1024 newspaper front page.

Deterministic: running this script twice produces a byte-identical PNG.
Only Pillow and the standard library are used.
"""

import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 26
CONTENT_W = W - 2 * MARGIN  # 972

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

INK = (20, 20, 20)
ACCENT = (158, 27, 27)          # restrained dark red
RULE = (120, 120, 120)
LIGHT_RULE = (190, 190, 190)
PAPER = (255, 255, 255)
SKY_TOP = (250, 214, 165)       # dawn sky
SKY_MID = (244, 183, 140)
SKY_BOT = (214, 205, 190)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for word in words:
            trial = (cur + " " + word).strip()
            if draw.textlength(trial, font=fnt) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_w, fill=INK, leading=None):
    """Draw wrapped text; return the y just below the last line."""
    if leading is None:
        leading = int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def draw_illustration(draw, x, y, w, h):
    """Mine site at dawn: sun, mountains, headframe, rescue vehicles."""
    # Dawn sky bands.
    bands = 12
    for i in range(bands):
        t = i / (bands - 1)
        r = int(SKY_TOP[0] + (SKY_BOT[0] - SKY_TOP[0]) * t)
        g = int(SKY_TOP[1] + (SKY_BOT[1] - SKY_TOP[1]) * t)
        b = int(SKY_TOP[2] + (SKY_BOT[2] - SKY_TOP[2]) * t)
        y0 = y + int(h * 0.62 * i / bands)
        y1 = y + int(h * 0.62 * (i + 1) / bands) + 1
        draw.rectangle([x, y0, x + w, y1], fill=(r, g, b))
    # Low sun.
    sx, sy, sr = x + int(w * 0.78), y + int(h * 0.30), 26
    draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(235, 120, 60))
    draw.ellipse([sx - sr - 6, sy - sr - 6, sx + sr + 6, sy + sr + 6],
                 outline=(235, 120, 60), width=2)
    # Mountain silhouettes.
    horizon = y + int(h * 0.62)
    draw.polygon([(x, horizon), (x + int(w * 0.22), y + 18),
                  (x + int(w * 0.42), horizon)], fill=(96, 96, 110))
    draw.polygon([(x + int(w * 0.30), horizon), (x + int(w * 0.58), y + 6),
                  (x + int(w * 0.86), horizon)], fill=(74, 74, 88))
    draw.polygon([(x + int(w * 0.66), horizon), (x + int(w * 0.88), y + 26),
                  (x + w, horizon)], fill=(96, 96, 110))
    # Ground.
    draw.rectangle([x, horizon, x + w, y + h], fill=(88, 74, 60))
    draw.rectangle([x, horizon, x + w, horizon + 3], fill=(60, 50, 42))
    # Headframe (mine tower) on the left.
    hx = x + 52
    top = y + 26
    base = y + h - 8
    draw.line([(hx - 26, base), (hx - 8, top)], fill=(30, 30, 34), width=5)
    draw.line([(hx + 26, base), (hx + 8, top)], fill=(30, 30, 34), width=5)
    draw.line([(hx - 26, base), (hx + 26, base)], fill=(30, 30, 34), width=4)
    for frac in (0.30, 0.55, 0.80):
        yy = base - int((base - top) * frac)
        half = int(26 - 18 * frac)
        draw.line([(hx - half, yy), (hx + half, yy)], fill=(30, 30, 34), width=3)
    draw.line([(hx - 18, base - int((base - top) * 0.55)),
               (hx + 18, base - int((base - top) * 0.80))],
              fill=(30, 30, 34), width=2)
    draw.line([(hx + 18, base - int((base - top) * 0.55)),
               (hx - 18, base - int((base - top) * 0.80))],
              fill=(30, 30, 34), width=2)
    # Sheave wheel at the top.
    draw.ellipse([hx - 11, top - 11, hx + 11, top + 11],
                 outline=(30, 30, 34), width=4)
    draw.line([(hx, top - 11), (hx, top - 26)], fill=(30, 30, 34), width=4)
    # Mine buildings, left of the vehicles.
    bx = x + int(w * 0.46)
    draw.rectangle([bx, horizon - 42, bx + 92, horizon + 2], fill=(52, 52, 58))
    draw.polygon([(bx, horizon - 42), (bx + 46, horizon - 62),
                  (bx + 92, horizon - 42)], fill=(38, 38, 44))
    draw.rectangle([bx + 104, horizon - 28, bx + 168, horizon + 2],
                   fill=(70, 66, 62))
    for wx in (bx + 12, bx + 40, bx + 68):
        draw.rectangle([wx, horizon - 30, wx + 12, horizon - 16],
                       fill=(250, 214, 140))
    # Rescue vehicles with flashing light bars, clear of the buildings.
    for vx, body in ((x + int(w * 0.76), (196, 40, 40)),
                     (x + int(w * 0.88), (240, 240, 240))):
        vy = y + h - 30
        draw.rectangle([vx, vy - 14, vx + 62, vy], fill=body,
                       outline=(30, 30, 30), width=2)
        draw.rectangle([vx + 38, vy - 24, vx + 58, vy - 14], fill=body,
                       outline=(30, 30, 30), width=2)
        draw.rectangle([vx + 22, vy - 20, vx + 34, vy - 14], fill=(220, 60, 60))
        draw.ellipse([vx + 10, vy - 6, vx + 22, vy + 6], fill=(20, 20, 20))
        draw.ellipse([vx + 42, vy - 6, vx + 54, vy + 6], fill=(20, 20, 20))
    # Small figures (rescuers) near the tower.
    for fx in (hx - 44, hx + 40, hx + 58):
        draw.ellipse([fx - 3, base - 22, fx + 3, base - 16], fill=(20, 20, 20))
        draw.rectangle([fx - 3, base - 16, fx + 3, base - 2], fill=(20, 20, 20))


LEAD_BODY = (
    "Separatist gunmen stormed the Reko Diq copper-gold mine in Balochistan "
    "before dawn on Saturday, killing eight people \u2014 including one "
    "Australian and two South Africans \u2014 and seizing about 30 workers "
    "hostage. Security forces rescued more than 950 people from the camp, "
    "run by Canada\u2019s Barrick Mining; the Balochistan Liberation Front "
    "claimed the attack."
)

# (headline, context) — right column briefs 1-6, then bottom briefs 7-18.
RIGHT_BRIEFS = [
    ("GULF IN FLAMES",
     "A US F-16 went down near the Strait of Hormuz on Friday; its pilot "
     "was rescued off Oman. Iran claims three tankers hit mines."),
    ("CHINA \u2014 TUNNEL FIRE KILLS 26",
     "A truck fire in a Fujian expressway tunnel killed 26 people, most "
     "from smoke inhalation."),
    ("UKRAINE \u2014 KYIV HIT AGAIN",
     "Russian strikes hit Kyiv, including a shopping centre, killing four "
     "people, President Zelenskyy said."),
    ("RUSSIA \u2014 BLAST AT NUCLEAR CENTRE",
     "An explosion at the Sarov nuclear weapons centre killed five; "
     "officials said no radiation leaked."),
    ("USA \u2014 FIRING-SQUAD EXECUTION",
     "The US military executed Fort Hood gunman Nidal Hasan by firing "
     "squad, its first since 1945."),
    ("GAMBIA VOTES",
     "Gambians voted in a presidential election as President Adama Barrow "
     "seeks a third term."),
]

BOTTOM_BRIEFS = [
    ("US JOBS SHOCK",
     "US employers cut 6,000 jobs in November, against 90,000 expected. "
     "Stocks fell: the S&P 500 dropped 1.47% as AI worries hit tech."),
    ("RECORD EL NI\u00d1O",
     "The UN weather agency said this El Ni\u00f1o is the strongest since "
     "records began in 1950."),
    ("TUNISIA \u2014 23 MIGRANTS DROWN",
     "At least 23 African migrants, including four children, died when "
     "their boat sank off Tunisia."),
    ("NIGERIA \u2014 30 KILLED IN VILLAGE RAIDS",
     "Armed men attacked villages in Plateau State, killing at least 30 "
     "people, community leaders said."),
    ("INDONESIA \u2014 PAPUA TOLL 62",
     "Police in Indonesia said at least 62 people have been killed in "
     "unrest in Papua."),
    ("USA \u2014 BOLTON JAILED",
     "Former national security adviser John Bolton was sentenced to six "
     "months in prison over classified documents."),
    ("USA \u2014 FOREST RENAMED FOR JOHN WAYNE",
     "President Trump renamed California\u2019s San Bernardino National "
     "Forest after actor John Wayne and pushed a $1.5 trillion defence budget."),
    ("SAUDI ARABIA \u2014 MISSILE INTERCEPTED",
     "Saudi forces intercepted a Houthi missile aimed at Riyadh as the "
     "coalition struck Houthi positions in Yemen."),
    ("GAZA \u2014 FLOODS SWAMP TENT CAMPS",
     "Storms flooded 12 displacement camps in Gaza as meningitis cases "
     "rise, aid workers said."),
    ("LEBANON \u2014 HEZBOLLAH PROTESTS TENSE",
     "Hezbollah protests turned tense in Beirut amid Lebanon\u2019s "
     "political standoff."),
    ("CUBA \u2014 LEAFLETS OVER HAVANA",
     "A plane dropped leaflets over Havana calling for elections, and a "
     "cargo ship sank off the north coast as crowds scavenged its cargo."),
    ("NOBEL \u2014 PEACE PRIZE CHIEF OUT",
     "The head of the Nobel Peace Prize committee will not get a second "
     "term, in a rare move with global implications."),
]

MARKETS = ("MARKETS   S&P 500  7,297  \u22121.47%    \u2022    Nasdaq  "
           "\u22122.37%    \u2022    Nikkei  \u22122.70%    \u2022    "
           "Brent  $91.63    \u2022    Gold  $3,783")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead ----
    mast = font(SERIF_B, 62)
    title = "THE SATURDAY GLOBE"
    tw = d.textlength(title, font=mast)
    d.text(((W - tw) / 2, 16), title, font=mast, fill=INK)
    date_f = font(SANS, 16)
    dateline = "Saturday 5 December 2026  \u2022  World News in One Page"
    dw = d.textlength(dateline, font=date_f)
    d.text(((W - dw) / 2, 92), dateline, font=date_f, fill=INK)
    d.line([(MARGIN, 120), (W - MARGIN, 120)], fill=INK, width=4)
    d.line([(MARGIN, 126), (W - MARGIN, 126)], fill=INK, width=1)

    top = 140
    lead_w = 614
    col_x = MARGIN + lead_w + 16          # 656
    col_w = W - MARGIN - col_x            # 342

    # ---- Lead story ----
    x = MARGIN
    y = top
    kick = font(SANS_B, 15)
    d.text((x, y), "PAKISTAN", font=kick, fill=ACCENT)
    y += 22
    head_f = font(SERIF_B, 30)
    y = draw_wrapped(d, x, y, "MINE SIEGE: EIGHT KILLED,\nDOZENS HELD HOSTAGE",
                     head_f, lead_w, leading=36)
    y += 6
    ill_h = 148
    draw_illustration(d, x, y, lead_w, ill_h)
    d.rectangle([x, y, x + lead_w, y + ill_h], outline=RULE, width=1)
    y += ill_h + 4
    cap_f = font(SANS, 12)
    caption = "The Reko Diq mine camp in Balochistan at dawn."
    d.text((x, y), caption, font=cap_f, fill=(90, 90, 90))
    y += 20
    body_f = font(SERIF, 15)
    y = draw_wrapped(d, x, y, LEAD_BODY, body_f, lead_w, leading=20)

    # ---- Right column briefs 1-6 ----
    y = top
    brief_head = font(SANS_B, 15)
    brief_body = font(SANS, 13)
    for i, (headline, ctx) in enumerate(RIGHT_BRIEFS):
        if i:
            d.line([(col_x, y - 6), (W - MARGIN, y - 6)], fill=LIGHT_RULE, width=1)
        y = draw_wrapped(d, col_x, y, headline, brief_head, col_w,
                         fill=ACCENT, leading=19)
        y = draw_wrapped(d, col_x, y + 1, ctx, brief_body, col_w, leading=17)
        y += 12
    # Fail loudly instead of silently overflowing into the divider below.
    div_y = 556
    if y > div_y:
        raise SystemExit("right column overflowed: ends at y=%d, divider at %d"
                         % (y, div_y))

    # ---- Divider ----
    d.line([(MARGIN, div_y), (W - MARGIN, div_y)], fill=INK, width=3)
    d.line([(MARGIN, div_y + 5), (W - MARGIN, div_y + 5)], fill=INK, width=1)

    # ---- Bottom briefs 7-18: 3 columns x 4 rows ----
    gap = 16
    cell_w = (CONTENT_W - 2 * gap) // 3   # 313
    row_h = 96
    bx0 = MARGIN
    by0 = div_y + 18
    b_head = font(SANS_B, 14)
    b_body = font(SANS, 12)
    for idx, (headline, ctx) in enumerate(BOTTOM_BRIEFS):
        r, c = divmod(idx, 3)
        cx = bx0 + c * (cell_w + gap)
        cy = by0 + r * row_h
        if r:
            d.line([(cx, cy - 6), (cx + cell_w, cy - 6)], fill=LIGHT_RULE, width=1)
        cy = draw_wrapped(d, cx, cy, headline, b_head, cell_w,
                          fill=ACCENT, leading=18)
        end_y = draw_wrapped(d, cx, cy + 1, ctx, b_body, cell_w, leading=15)
        if end_y > by0 + (r + 1) * row_h - 8:
            raise SystemExit("bottom brief %d overflowed its cell" % (idx + 7))

    # ---- Markets strip ----
    my = by0 + 4 * row_h + 6   # ~966
    d.rectangle([MARGIN, my, W - MARGIN, my + 26], outline=INK, width=1)
    m_f = font(SANS_B, 13)
    mw = d.textlength(MARKETS, font=m_f)
    d.text(((W - mw) / 2, my + 5), MARKETS, font=m_f, fill=INK)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG")
    print("wrote", out)


if __name__ == "__main__":
    main()
