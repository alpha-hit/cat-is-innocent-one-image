#!/usr/bin/env python3
"""The Domino Alibi - one single-frame picture for make.fun's
"One Image: The Cat Is Innocent" bounty.

A very large, very serene cat sits upright beneath a golden arch,
eyes closed in perfect blameless meditation. Beside it, a long chain
of dominoes lies toppled in sequence across the floor - flat at the
cat's paw, still leaning mid-chain, still standing at the far end.
One visual clue carries the whole joke; no caption, no text.

Everything is drawn in code with Pillow: no network, no external
assets, fixed geometry, so the output PNG is byte-for-byte
deterministic. The scene is rendered at 2x and downscaled for clean
anti-aliased edges.

Usage:
    python3 main.py [--out PATH]

Without --out, the PNG is written as cat-innocent.png inside
$MAKEFUN_OUTPUT_DIR when that environment variable is set (the
make.fun grader runs with a read-only working directory and points
MAKEFUN_OUTPUT_DIR at its writable output folder), otherwise in the
current directory.
"""

import argparse
import math
import os

from PIL import Image, ImageDraw

# Logical canvas; rendered at SCALE x and downscaled at the end.
W, H = 1200, 900
SCALE = 2

# Palette - warm room, bold flat shapes, high contrast for thumbnails.
WALL = (246, 231, 216)
ARCH = (247, 215, 116)
ARCH_EDGE = (233, 180, 76)
FLOOR = (201, 139, 94)
FLOOR_LINE = (176, 116, 74)
BASEBOARD = (232, 214, 196)
RUG = (31, 111, 107)
RUG_RING = (233, 180, 76)
CAT = (245, 155, 60)
CAT_DARK = (217, 122, 38)
CAT_CREAM = (255, 243, 224)
PINK = (244, 143, 177)
INK = (74, 46, 31)
DOMINO = (34, 48, 74)
DOMINO_EDGE = (20, 29, 46)
PIP = (250, 248, 240)
SHADOW = (150, 98, 64)       # solid muted brown: alpha shadows stack
RUG_SHADOW = (22, 78, 75)    # solid deep teal on the rug
WINDOW = (196, 222, 235)
WINDOW_FRAME = (232, 214, 196)
SUN = (247, 215, 116)


def s(v):
    """Scale a logical coordinate to render resolution."""
    return v * SCALE


def box(x0, y0, x1, y1):
    return [s(x0), s(y0), s(x1), s(y1)]


def pts(points):
    return [(s(x), s(y)) for x, y in points]


class Canvas:
    """Thin wrapper so every shape is authored in logical coordinates."""

    def __init__(self, img):
        self.img = img
        self.d = ImageDraw.Draw(img, "RGBA")

    def ellipse(self, x0, y0, x1, y1, **kw):
        if "width" in kw:
            kw["width"] = s(kw["width"])
        self.d.ellipse(box(x0, y0, x1, y1), **kw)

    def rrect(self, x0, y0, x1, y1, r, **kw):
        if "width" in kw:
            kw["width"] = s(kw["width"])
        self.d.rounded_rectangle(box(x0, y0, x1, y1), radius=s(r), **kw)

    def rect(self, x0, y0, x1, y1, **kw):
        self.d.rectangle(box(x0, y0, x1, y1), **kw)

    def poly(self, points, **kw):
        self.d.polygon(pts(points), **kw)

    def line(self, points, width=4, **kw):
        self.d.line(pts(points), width=s(width), joint="curve", **kw)

    def arc(self, x0, y0, x1, y1, start, end, width=5, **kw):
        self.d.arc(box(x0, y0, x1, y1), start, end, width=s(width), **kw)

    def pieslice(self, x0, y0, x1, y1, start, end, **kw):
        self.d.pieslice(box(x0, y0, x1, y1), start, end, **kw)


# ---------------------------------------------------------------- room

def draw_room(c):
    c.rect(0, 0, W, 618, fill=WALL)
    c.rect(0, 618, W, H, fill=FLOOR)
    # Floorboards: a few long seams so the floor reads as a floor.
    for y in (672, 738, 812):
        c.line([(0, y), (W, y)], width=3, fill=FLOOR_LINE)
    for x, y in ((180, 618), (520, 672), (240, 738), (900, 812), (60, 812)):
        c.line([(x, y), (x, y + 54)], width=3, fill=FLOOR_LINE)
    c.rect(0, 596, W, 620, fill=BASEBOARD)
    c.line([(0, 596), (W, 596)], width=3, fill=FLOOR_LINE)

    # A quiet window, top left, to balance the room. Muted on purpose:
    # nothing up here is evidence, the evidence is on the floor.
    c.rrect(96, 84, 420, 404, 18, fill=WINDOW, outline=WINDOW_FRAME, width=14)
    c.line([(258, 84), (258, 404)], width=10, fill=WINDOW_FRAME)
    c.line([(96, 244), (420, 244)], width=10, fill=WINDOW_FRAME)
    c.ellipse(316, 116, 392, 192, fill=SUN)
    c.ellipse(128, 300, 236, 348, fill=(255, 255, 255))
    c.ellipse(176, 282, 272, 348, fill=(255, 255, 255))

    # Golden arch behind the cat, like a saint's portrait niche:
    # the composition itself insists this cat could never.
    c.rrect(712, 66, 1152, 640, 220, fill=ARCH)
    c.rrect(712, 66, 1152, 640, 220, outline=ARCH_EDGE, width=6)

    # Rug the cat has chosen for its meditation.
    c.ellipse(668, 716, 1168, 852, fill=RUG)
    c.ellipse(668, 716, 1168, 852, outline=RUG_RING, width=7)
    c.ellipse(706, 736, 1130, 832, outline=RUG_RING, width=3)


# -------------------------------------------------------------- domino

PIP_LAYOUT = {
    1: [(0, 0)],
    2: [(-1, -1), (1, 1)],
    3: [(-1, -1), (0, 0), (1, 1)],
    4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
    5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)],
    6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)],
}


def domino_tile(top, bottom):
    """One upright domino as its own tile, so it can be rotated into
    any stage of falling. Logical size 52 x 156."""
    w, h = 52, 156
    tile = Image.new("RGBA", (s(w + 8), s(h + 8)), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.rounded_rectangle(box(4, 4, 4 + w, 4 + h), radius=s(10),
                        fill=DOMINO, outline=DOMINO_EDGE, width=s(3))
    cx = 4 + w / 2
    d.line([(s(12), s(4 + h / 2)), (s(4 + w - 8), s(4 + h / 2))],
           fill=PIP, width=s(3))
    for value, cy in ((top, 4 + h / 4), (bottom, 4 + 3 * h / 4)):
        for gx, gy in PIP_LAYOUT[value]:
            px, py = cx + gx * 12, cy + gy * 20
            d.ellipse(box(px - 6, py - 6, px + 6, py + 6), fill=PIP)
    return tile


def place_domino(img, tile, cx, cy, angle_deg):
    """Paste a domino tile centred at (cx, cy), rotated by angle_deg
    (positive = tipping toward the right, toward the cat)."""
    rotated = tile.rotate(-angle_deg, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(rotated,
                        (int(s(cx) - rotated.width / 2),
                         int(s(cy) - rotated.height / 2)))


def draw_domino_chain(img, c):
    """The evidence. Far left: still standing, untouched. Then the
    fall in progress, leaning harder and harder. Nearest the cat:
    flat on the floor, the last one resting against its paw."""
    floor_y = 798

    # One soft shadow strip so the dominoes sit on the floor.
    c.ellipse(28, floor_y - 4, 806, floor_y + 22, fill=SHADOW)

    # (centre x, tilt degrees, top pips, bottom pips)
    # 0 = standing, 90 = flat. The tilt grows toward the cat.
    chain = [
        (72, 0, 6, 3),
        (148, 0, 5, 2),
        (224, 5, 4, 6),
        (306, 28, 3, 5),
        (396, 54, 6, 1),
        (492, 76, 2, 4),
        (578, 89, 5, 6),
    ]
    for x, tilt, top, bottom in chain:
        # A falling domino pivots on its base corner; approximate by
        # sinking the centre as the tilt grows.
        cy = floor_y - 78 * math.cos(math.radians(tilt)) - 8
        place_domino(img, domino_tile(top, bottom), x, cy, tilt)

    # The final domino, flat, slid right up under the cat's paw -
    # the one that started it all, or ended it. Who can say.
    place_domino(img, domino_tile(6, 6), 712, floor_y - 20, 90)

    # Three motion ticks trailing the domino caught mid-fall.
    for x, y in ((352, 668), (388, 640), (428, 650)):
        c.line([(x, y), (x - 18, y - 24)], width=7, fill=INK)


# ----------------------------------------------------------------- cat

def draw_cat(img, c):
    cx = 932          # cat centre line
    head_cy = 322
    head_r = 138

    # Grounding shadow on the rug.
    c.ellipse(764, 772, 1108, 838, fill=RUG_SHADOW)

    # Tail, back pass: the full wrap drawn behind the body, so the
    # side run emerges from behind the cat instead of ending on it.
    tail_pts = []
    for i in range(41):
        t = i / 40
        ang = math.radians(-46 + t * 158)
        tail_pts.append((cx + 172 * math.cos(ang), 624 + 176 * math.sin(ang)))
    c.line(tail_pts, width=52, fill=INK)
    c.line(tail_pts, width=40, fill=CAT)

    # Body: one big pear of innocence.
    c.ellipse(cx - 152, 408, cx + 152, 812, fill=CAT, outline=INK, width=6)

    # Left front leg: stretched out to the side, paw resting flat
    # and casual on top of the final fallen domino. Pure coincidence,
    # surely. The cat is not even looking at it. Drawn before the
    # chest bib so the bib covers the leg's root.
    c.line([(cx - 66, 648), (cx - 166, 752)], width=66, fill=INK)
    c.line([(cx - 66, 648), (cx - 166, 752)], width=54, fill=CAT)
    c.ellipse(cx - 216, 732, cx - 118, 784, fill=CAT_CREAM,
              outline=INK, width=5)
    for dx in (-26, 0, 26):
        x = cx - 167 + dx
        c.line([(x, 750), (x, 774)], width=4, fill=INK)

    # Cream chest bib.
    c.ellipse(cx - 82, 486, cx + 82, 796, fill=CAT_CREAM)
    # Flank stripes.
    for side in (-1, 1):
        for i, y in enumerate((540, 600, 660)):
            x0 = cx + side * 146
            c.line([(x0, y), (x0 - side * (44 - i * 6), y + 16)],
                   width=11, fill=CAT_DARK)

    # Tail, front pass: only the wrap across the front of the body,
    # striped tip resting by the paws - arranged, composed,
    # deliberate. The back pass already laid the side run.
    front_pts = [p for p in tail_pts if p[1] > 742]
    c.line(front_pts, width=52, fill=INK)
    c.line(front_pts, width=40, fill=CAT)
    tip_x, tip_y = tail_pts[-1]
    c.ellipse(tip_x - 26, tip_y - 26, tip_x + 26, tip_y + 26, fill=INK)
    c.ellipse(tip_x - 20, tip_y - 20, tip_x + 20, tip_y + 20, fill=CAT)
    for t in (0.82, 0.91):
        i = int(t * 40)
        x, y = tail_pts[i]
        c.line([(x - 6, y - 18), (x + 8, y + 16)], width=10, fill=CAT_DARK)

    # Right front leg: a straight column, paw placed with dignity,
    # drawn last so it sits in front of the tail wrap.
    c.rrect(cx + 30, 640, cx + 96, 792, 30, fill=CAT, outline=INK, width=6)
    c.ellipse(cx + 22, 772, cx + 104, 812, fill=CAT_CREAM, outline=INK, width=5)
    for dx in (-18, 0, 18):
        x = cx + 63 + dx
        c.line([(x, 786), (x, 804)], width=4, fill=INK)

    # Ears, tall and alert in the way of the truly blameless.
    for side in (-1, 1):
        base_x = cx + side * 104
        tip_x = cx + side * 86
        c.poly([(base_x - side * 58, head_cy - 84),
                (tip_x, head_cy - 208),
                (base_x + side * 34, head_cy - 118)],
               fill=CAT, outline=INK)
        c.poly([(base_x - side * 34, head_cy - 96),
                (tip_x + side * 2, head_cy - 168),
                (base_x + side * 14, head_cy - 116)],
               fill=PINK)
    # Ear outlines need a stroke pass (polygon fill has no width).
    for side in (-1, 1):
        base_x = cx + side * 104
        tip_x = cx + side * 86
        c.line([(base_x - side * 58, head_cy - 84),
                (tip_x, head_cy - 208),
                (base_x + side * 34, head_cy - 118)],
               width=6, fill=INK)

    # Head.
    c.ellipse(cx - head_r, head_cy - head_r, cx + head_r, head_cy + head_r,
              fill=CAT, outline=INK, width=6)
    # Cream muzzle.
    c.ellipse(cx - 74, head_cy + 34, cx + 74, head_cy + 128, fill=CAT_CREAM)
    # Forehead tabby stripes.
    for dx, ln in ((-44, 34), (0, 42), (44, 34)):
        c.line([(cx + dx, head_cy - 126), (cx + dx, head_cy - 126 + ln)],
               width=10, fill=CAT_DARK)
    # Cheek stripes.
    for side in (-1, 1):
        for i, dy in enumerate((6, 38)):
            x0 = cx + side * (head_r - 8)
            c.line([(x0, head_cy + dy),
                    (x0 - side * (40 - i * 8), head_cy + dy + 10)],
                   width=9, fill=CAT_DARK)

    # The face: eyes serenely closed, a smile of total peace.
    # This cat has never done anything, ever, in its life.
    for side in (-1, 1):
        ex = cx + side * 58
        c.arc(ex - 30, head_cy - 34, ex + 30, head_cy + 22,
              195, 345, width=9, fill=INK)
    # Nose.
    c.poly([(cx - 15, head_cy + 44), (cx + 15, head_cy + 44),
            (cx, head_cy + 64)], fill=PINK, outline=INK)
    # Mouth: two small contented arcs under the nose.
    c.arc(cx - 34, head_cy + 52, cx + 2, head_cy + 88, 15, 150,
          width=6, fill=INK)
    c.arc(cx - 2, head_cy + 52, cx + 34, head_cy + 88, 30, 165,
          width=6, fill=INK)
    # Whiskers, fanned with dignity.
    for side in (-1, 1):
        for i, dy in enumerate((-6, 14, 34)):
            c.line([(cx + side * 66, head_cy + 58 + dy // 2),
                    (cx + side * 196, head_cy + 34 + dy)],
                   width=4, fill=INK)


# ---------------------------------------------------------------- main

def render(out_path):
    img = Image.new("RGBA", (s(W), s(H)), WALL + (255,))
    c = Canvas(img)
    draw_room(c)
    draw_domino_chain(img, c)
    draw_cat(img, c)
    img = img.convert("RGB").resize((W, H), Image.LANCZOS)
    img.save(out_path, "PNG")


def main():
    parser = argparse.ArgumentParser(
        description="Draw 'The Domino Alibi': an innocent cat, "
                    "a toppled chain of dominoes.")
    parser.add_argument(
        "--out", default=None,
        help="output PNG path (default: cat-innocent.png inside "
             "$MAKEFUN_OUTPUT_DIR if set, else the current directory)")
    args = parser.parse_args()
    out_path = args.out or os.path.join(
        os.environ.get("MAKEFUN_OUTPUT_DIR", "."), "cat-innocent.png")
    render(out_path)
    os.chmod(out_path, 0o644)
    print(f"wrote {out_path} ({W}x{H})")


if __name__ == "__main__":
    main()
