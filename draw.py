#!/usr/bin/env python3
"""Draw the 4 December 2026 world-news front page (1024x1024 PNG).

All artwork is drawn programmatically with Pillow shapes; no downloaded
images and no AI image generation. Six verified stories from Friday
4 December 2026, each in its own panel with a small drawn icon.
"""
import math
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
F_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
F_REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")

PAPER = (247, 243, 234)
INK = (24, 24, 28)
NAVY = (18, 32, 66)
GOLD = (212, 175, 55)
WHITE = (255, 255, 255)
GREY = (90, 90, 96)
PANEL_LINE = (205, 198, 184)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap measured with the real font."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for w in words:
            trial = (cur + " " + w).strip()
            if d.textlength(trial, font=fnt) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def draw_text_block(d, x, y, lines, fnt, fill, leading):
    for line in lines:
        d.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- icons
def icon_blast(d, cx, cy, s):
    """Explosion starburst with a flame centre."""
    pts = []
    for i in range(16):
        ang = math.pi * i / 8
        r = s if i % 2 == 0 else s * 0.45
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=(232, 126, 32))
    pts2 = []
    for i in range(12):
        ang = math.pi * i / 6
        r = s * 0.55 if i % 2 == 0 else s * 0.28
        pts2.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts2, fill=(240, 196, 25))
    d.ellipse([cx - s * 0.22, cy - s * 0.22, cx + s * 0.22, cy + s * 0.22],
              fill=(178, 34, 34))


def icon_gavel(d, cx, cy, s):
    """A judge's gavel, head tilted, above a sounding block."""
    d.line([cx - s, cy + s * 0.85, cx + s, cy + s * 0.85],
           fill=(120, 72, 20), width=8)
    # handle
    d.line([cx - s * 0.55, cy + s * 0.55, cx + s * 0.35, cy - s * 0.35],
           fill=(146, 94, 32), width=10)
    # head: two tilted bars
    import math as _m
    ang = _m.radians(-45)
    ca, sa = _m.cos(ang), _m.sin(ang)

    def rot(px, py, ox, oy):
        return (ox + (px - ox) * ca - (py - oy) * sa,
                oy + (px - ox) * sa + (py - oy) * ca)

    hx, hy = cx + s * 0.45, cy - s * 0.45
    for dx, dy in ((-38, -14), (38, 14)):
        pass
    # head as a rotated rectangle
    corners = [(-s * 0.55, -s * 0.28), (s * 0.55, -s * 0.28),
               (s * 0.55, s * 0.28), (-s * 0.55, s * 0.28)]
    poly = [rot(hx + x, hy + y, hx, hy) for x, y in corners]
    d.polygon(poly, fill=(120, 72, 20))
    d.ellipse([hx - 6, hy - 6, hx + 6, hy + 6], fill=(90, 50, 14))


def icon_chip(d, cx, cy, s):
    """A computer chip with pins."""
    # pins
    for i in range(4):
        off = -s * 0.45 + i * s * 0.3
        d.line([cx + off, cy - s * 0.95, cx + off, cy - s * 0.62],
               fill=(60, 60, 70), width=6)
        d.line([cx + off, cy + s * 0.62, cx + off, cy + s * 0.95],
               fill=(60, 60, 70), width=6)
        d.line([cx - s * 0.95, cy + off, cx - s * 0.62, cy + off],
               fill=(60, 60, 70), width=6)
        d.line([cx + s * 0.62, cy + off, cx + s * 0.95, cy + off],
               fill=(60, 60, 70), width=6)
    d.rounded_rectangle([cx - s * 0.62, cy - s * 0.62, cx + s * 0.62, cy + s * 0.62],
                        radius=8, fill=(28, 52, 110))
    d.rounded_rectangle([cx - s * 0.34, cy - s * 0.34, cx + s * 0.34, cy + s * 0.34],
                        radius=5, fill=(120, 170, 235))
    d.text((cx, cy), "AI", font=font(F_BOLD, 26), fill=NAVY, anchor="mm")


def icon_skyline(d, cx, cy, s):
    """City skyline, four separate towers, with a blast over the tallest."""
    base = cy + s * 0.9
    # (x0, height, width) in units of s; towers do not overlap
    towers = [(-0.95, 0.50, 0.38), (-0.52, 0.85, 0.38),
              (-0.09, 0.60, 0.38), (0.34, 1.00, 0.38)]
    for tx, th, tw in towers:
        x0 = cx + tx * s
        x1 = x0 + tw * s
        d.rectangle([x0, base - th * s, x1, base], fill=(52, 68, 96))
        rows = max(1, int(th * s // 22))
        for r in range(rows):
            wy = base - th * s + 8 + r * 20
            if wy + 7 > base - 4:
                break
            d.rectangle([x0 + 5, wy, x0 + 12, wy + 7], fill=(240, 196, 25))
            d.rectangle([x1 - 12, wy, x1 - 5, wy + 7], fill=(240, 196, 25))
    # blast star over the tallest tower
    bx, by = cx + 0.53 * s, base - 1.18 * s
    pts = []
    for i in range(12):
        ang = math.pi * i / 6
        r = s * 0.32 if i % 2 == 0 else s * 0.15
        pts.append((bx + r * math.cos(ang), by + r * math.sin(ang)))
    d.polygon(pts, fill=(232, 126, 32))
    d.line([cx - s, base + 8, cx + s, base + 8], fill=(52, 68, 96), width=4)


def icon_plane(d, cx, cy, s):
    """A passenger jet climbing up-right, with a short trail behind it."""
    # fuselage: tapered body from tail (lower left) to nose (upper right)
    d.polygon([(cx - 0.95 * s, cy + 0.30 * s), (cx - 0.72 * s, cy - 0.02 * s),
               (cx + 0.78 * s, cy - 0.45 * s), (cx + 0.95 * s, cy - 0.22 * s),
               (cx + 0.55 * s, cy + 0.08 * s), (cx - 0.30 * s, cy + 0.48 * s)],
              fill=(28, 52, 110))
    # tail fin
    d.polygon([(cx - 0.88 * s, cy + 0.05 * s), (cx - 0.72 * s, cy - 0.55 * s),
               (cx - 0.48 * s, cy - 0.48 * s), (cx - 0.50 * s, cy - 0.02 * s)],
              fill=(18, 32, 66))
    # main wing, swept down-back toward the tail under the body
    d.polygon([(cx - 0.05 * s, cy + 0.08 * s), (cx - 0.30 * s, cy + 0.62 * s),
               (cx - 0.48 * s, cy + 0.54 * s), (cx - 0.25 * s, cy + 0.02 * s)],
              fill=(18, 32, 66))
    # windows along the body centre line
    for i in range(4):
        t = 0.18 + i * 0.18
        wx = cx - 0.55 * s + t * 1.25 * s
        wy = cy + 0.02 * s - t * 0.42 * s
        d.ellipse([wx - 4, wy - 4, wx + 4, wy + 4], fill=(255, 255, 255))


def icon_rocket(d, cx, cy, s):
    """A rocket lifting off, flame below, stars around."""
    # stars
    for sx, sy, sr in [(-0.9, -0.8, 4), (0.85, -0.7, 3), (-0.75, 0.3, 3),
                       (0.9, 0.45, 4)]:
        d.ellipse([cx + sx * s - sr, cy + sy * s - sr,
                   cx + sx * s + sr, cy + sy * s + sr], fill=GOLD)
    # flame
    d.polygon([(cx - s * 0.22, cy + s * 0.55), (cx + s * 0.22, cy + s * 0.55),
               (cx, cy + s * 1.0)], fill=(232, 126, 32))
    d.polygon([(cx - s * 0.12, cy + s * 0.55), (cx + s * 0.12, cy + s * 0.55),
               (cx, cy + s * 0.82)], fill=(240, 196, 25))
    # fins
    d.polygon([(cx - s * 0.28, cy + s * 0.15), (cx - s * 0.55, cy + s * 0.6),
               (cx - s * 0.28, cy + s * 0.6)], fill=(178, 34, 34))
    d.polygon([(cx + s * 0.28, cy + s * 0.15), (cx + s * 0.55, cy + s * 0.6),
               (cx + s * 0.28, cy + s * 0.6)], fill=(178, 34, 34))
    # body
    d.rounded_rectangle([cx - s * 0.28, cy - s * 0.75, cx + s * 0.28, cy + s * 0.6],
                        radius=8, fill=(240, 240, 244), outline=(28, 52, 110),
                        width=3)
    # nose cone
    d.polygon([(cx - s * 0.28, cy - s * 0.7), (cx + s * 0.28, cy - s * 0.7),
               (cx, cy - s * 1.0)], fill=(178, 34, 34))
    # window
    d.ellipse([cx - s * 0.13, cy - s * 0.35, cx + s * 0.13, cy - s * 0.09],
              fill=(120, 170, 235), outline=(28, 52, 110), width=2)


ICONS = {
    "blast": icon_blast,
    "gavel": icon_gavel,
    "chip": icon_chip,
    "skyline": icon_skyline,
    "plane": icon_plane,
    "rocket": icon_rocket,
}

STORIES = [
    {
        "tag": "SAROV  ·  RUSSIA",
        "color": (178, 34, 34),
        "icon": "blast",
        "headline": "BLAST AT NUCLEAR CENTRE KILLS FIVE",
        "summary": "Explosion and fire at Russia's main nuclear research centre in Sarov; officials said a gunpowder charge detonated.",
    },
    {
        "tag": "SEOUL  ·  SOUTH KOREA",
        "color": (28, 52, 110),
        "icon": "gavel",
        "headline": "YOON'S SENTENCE CUT TO 23 YEARS",
        "summary": "Appeals court cuts ex-president Yoon Suk Yeol's term to 23 years over drones flown over North Korea.",
    },
    {
        "tag": "WASHINGTON  ·  USA",
        "color": (18, 90, 90),
        "icon": "chip",
        "headline": "NVIDIA CHIEF GRILLED IN SENATE",
        "summary": "CEO Jensen Huang tells the Senate Banking Committee that Nvidia AI chips were smuggled into China.",
    },
    {
        "tag": "KYIV  ·  UKRAINE",
        "color": (122, 90, 18),
        "icon": "skyline",
        "headline": "STRIKES HIT KYIV MALL; EIGHT DEAD",
        "summary": "Russian strikes kill eight across Ukraine, including four at a shopping centre in Kyiv.",
    },
    {
        "tag": "CARACAS  ·  VENEZUELA",
        "color": (90, 40, 110),
        "icon": "plane",
        "headline": "EXILED LEADER RETURNS HOME",
        "summary": "Edmundo González lands back in Venezuela after two years in exile, greeted by crowds and María Corina Machado.",
    },
    {
        "tag": "CAPE CANAVERAL  ·  SPACE",
        "color": (30, 90, 40),
        "icon": "rocket",
        "headline": "SPACEX LAUNCHES MDA CHORUS",
        "summary": "Falcon 9 lifts off from Cape Canaveral with two MDA Earth-observation satellites; its booster returns.",
    },
]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.text((W // 2, 44), "FRIDAY 4 DECEMBER 2026",
           font=font(F_BOLD, 52), fill=WHITE, anchor="mm")
    d.text((W // 2, 96), "WORLD NEWS IN ONE IMAGE",
           font=font(F_BOLD, 28), fill=GOLD, anchor="mm")
    d.rectangle([0, 118, W, 124], fill=GOLD)

    # ---- grid of panels: 2 columns x 3 rows ----
    margin = 16
    gutter = 14
    grid_top = 138
    grid_bottom = 976
    panel_w = (W - 2 * margin - gutter) // 2
    panel_h = (grid_bottom - grid_top - 2 * gutter) // 3

    f_tag = font(F_BOLD, 20)
    f_head = font(F_BOLD, 25)
    f_body = font(F_REG, 19)

    for i, st in enumerate(STORIES):
        col, row = i % 2, i // 2
        x0 = margin + col * (panel_w + gutter)
        y0 = grid_top + row * (panel_h + gutter)
        x1, y1 = x0 + panel_w, y0 + panel_h

        d.rectangle([x0, y0, x1, y1], fill=WHITE, outline=PANEL_LINE, width=2)
        # location tag bar
        d.rectangle([x0, y0, x1, y0 + 36], fill=st["color"])
        d.text((x0 + 14, y0 + 18), st["tag"], font=f_tag, fill=WHITE,
               anchor="lm")

        # icon zone on the left
        icon_cx = x0 + 78
        icon_cy = y0 + 36 + (panel_h - 36) // 2
        ICONS[st["icon"]](d, icon_cx, icon_cy, 52)

        # headline + summary on the right
        tx = x0 + 150
        tw = x1 - tx - 16
        head_lines = wrap(d, st["headline"], f_head, tw)
        y = y0 + 52
        y = draw_text_block(d, tx, y, head_lines, f_head, INK, 30)
        body_lines = wrap(d, st["summary"], f_body, tw)
        y = draw_text_block(d, tx, y + 6, body_lines, f_body, (48, 48, 54), 25)

    # ---- footer ----
    d.rectangle([0, 986, W, H], fill=NAVY)
    d.text((W // 2, 1005),
           "Sources: Reuters  ·  CNN  ·  BBC  ·  Florida Today  ·  Paris Times",
           font=font(F_REG, 17), fill=(200, 205, 220), anchor="mm")

    img.save(OUT, optimize=True)
    print("saved", OUT, img.size, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
