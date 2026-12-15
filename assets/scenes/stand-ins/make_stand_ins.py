"""Draw the stand-in pictures for the Projects page scenes, until Divya's own drawings replace them.

    uv run --with resvg-py --with pillow python assets/scenes/stand-ins/make_stand_ins.py

Same style and code as the Keep or Toss stand-ins on divyaduraisamy.org (one even, round-ended marker
line that wobbles; loose looping crayon scribbles under it). Each drawing is drawn as SVG, then
saved as two transparent WebP layers (small enough to send inside the page):
    <name>-ink.webp    thick black marker lines (the page shows them in its text colour, so they turn
                       cream on the dark page)
    <name>-color.webp  scribbled colour, used as it is (the book stack)
    <name>-fill.webp   scribbles in black only (the outcome pieces): the page paints them in the
                       outcome's colour, so the colour always matches
A drawing of yours with the same name in assets/scenes/ (webp, png or svg) is used instead.
"""

from __future__ import annotations

import io
import math
import random
import zlib
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZE = 600
INK_W = 13

# Colour sets: (colour, line width, row gap, loop size, opacity), lightest first.
def shades(light, mid, dark):
    return [(light, 9, 16, 22, 1), (mid, 7, 22, 18, 0.95), (dark, 5, 34, 14, 0.85)]

YELLOW = shades("#ffe14d", "#ffc21a", "#f5a300")
RED = shades("#ff5a52", "#e8243c", "#a3122a")
GREEN = shades("#a6e35a", "#4cbb3a", "#1f7a2e")
DARK_GREEN = shades("#5fae3c", "#2f7d2a", "#174f1d")
PALE_GREEN = shades("#e4f5a1", "#c9e76b", "#9ccc45")
BLUE = shades("#49b6f2", "#4f6bd8", "#1e2a8a")
PALE_BLUE = shades("#d6eefc", "#bfe3fb", "#8fcdf5")
ORANGE = shades("#ffb14d", "#ff8a1f", "#d9590b")
PINK = shades("#ffb3d1", "#ff6fae", "#d62f80")
PURPLE = shades("#c79bff", "#8f4fe0", "#55208f")
BROWN = shades("#e6b27a", "#b5763a", "#7a4a1d")
TAN = shades("#fbe3b0", "#efc275", "#cf9443")
CREAM = [("#fff4d4", 8, 18, 22, 1), ("#f6e2ac", 5, 28, 16, 0.85)]
GREY = shades("#e3e8ec", "#b9c2cb", "#8a949e")
SALMON = shades("#ffc9b0", "#ff9a7a", "#e0674a")
MEAT = shades("#ff9aa2", "#e04e5c", "#a8243a")


# ---------- shapes ----------
def ellipse(cx, cy, rx, ry, n=28, start=0.0):
    return [(cx + rx * math.cos(start + 2 * math.pi * k / n), cy + ry * math.sin(start + 2 * math.pi * k / n)) for k in range(n)]


def egg(cx, cy, rx, ry, k=0.25, n=32):
    """Narrow at the top when k > 0, narrow at the bottom when k < 0."""
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        pts.append((cx + rx * math.sin(t) * (1 - k * math.cos(t)), cy - ry * math.cos(t)))
    return pts


def wavy(cx, cy, r, waves=9, depth=0.12, n=72, squash=1.0):
    return [(cx + r * (1 + depth * math.sin(waves * t)) * math.cos(t),
             cy + squash * r * (1 + depth * math.sin(waves * t)) * math.sin(t))
            for t in (2 * math.pi * i / n for i in range(n))]


def rect(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def star(cx, cy, r1, r2, points=5, turn=-math.pi / 2):
    out = []
    for i in range(points * 2):
        r = r1 if i % 2 == 0 else r2
        t = turn + math.pi * i / points
        out.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return out


def arc(cx, cy, rx, ry, a0, a1, n=16):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def move(points, dx=0, dy=0):
    return [(x + dx, y + dy) for x, y in points]


# ---------- drawing ----------
def smooth(points, closed=False):
    pts = points + points[:3] if closed else [points[0]] + points + [points[-1]]
    d = f"M{pts[1][0]:.1f},{pts[1][1]:.1f}"
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d


def densify(points, step=38, closed=False):
    out = []
    seq = points + [points[0]] if closed else points
    for (x1, y1), (x2, y2) in zip(seq, seq[1:]):
        n = max(1, int(math.dist((x1, y1), (x2, y2)) // step))
        out += [(x1 + (x2 - x1) * k / n, y1 + (y2 - y1) * k / n) for k in range(n)]
    if not closed:
        out.append(seq[-1])
    return out


def scribble(box, rng, gap, radius, speed=9, jitter=3):
    x0, y0, x1, y1 = box
    pts, y, row, theta, spin = [], y0, 0, rng.uniform(0, 6.3), 1
    while y <= y1 + gap:
        xs = (x0 - radius, x1 + radius) if row % 2 == 0 else (x1 + radius, x0 - radius)
        direction = 1 if xs[1] > xs[0] else -1
        x = xs[0]
        while (x - xs[1]) * direction < 0:
            r = radius * rng.uniform(0.5, 1.6)
            pts.append((x + r * math.cos(theta) + rng.uniform(-jitter, jitter),
                        y + r * math.sin(theta) * rng.uniform(0.6, 1.1) + rng.uniform(-jitter, jitter)))
            if rng.random() < 0.04:
                spin = -spin
            theta += spin * rng.uniform(0.35, 0.95)
            x += direction * speed * rng.uniform(0.3, 1.1)
        y += gap * rng.uniform(0.7, 1.25)
        row += 1
    return smooth(pts)


@dataclass
class Drawing:
    rng: random.Random
    ink: list[str] = field(default_factory=list)
    color: list[str] = field(default_factory=list)
    defs: list[str] = field(default_factory=list)

    def line(self, points, closed=False, wobble=3.5, overshoot=True, width=None):
        pts = [(x + self.rng.uniform(-wobble, wobble), y + self.rng.uniform(-wobble, wobble))
               for x, y in densify(points, closed=closed)]
        if closed and overshoot and len(pts) > 2:
            pts = pts + pts[:2]
            pts[-1] = (pts[-1][0] + self.rng.uniform(4, 9), pts[-1][1] + self.rng.uniform(-6, 6))
        w = f' stroke-width="{width}"' if width else ""
        self.ink.append(f'<path d="{smooth(pts)}"{w}/>')

    def fill(self, points, palette, straight=False, scale=1.0):
        """Loopy scribbles in a few shades, clipped to the shape."""
        cid = f"c{len(self.defs)}"
        outline = ("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points) + " Z") if straight else smooth(points, closed=True)
        self.defs.append(f'<clipPath id="{cid}"><path d="{outline}"/></clipPath>')
        xs, ys = [p[0] for p in points], [p[1] for p in points]
        box = (min(xs), min(ys), max(xs), max(ys))
        body = "".join(
            f'<path d="{scribble(box, self.rng, gap * scale, radius * scale)}" fill="none" stroke="{colour}" '
            f'stroke-width="{width * max(scale, 0.6):.1f}" stroke-linecap="round" stroke-linejoin="round" opacity="{opacity}"/>'
            for colour, width, gap, radius, opacity in palette)
        self.color.append(f'<g clip-path="url(#{cid})">{body}</g>')

    def dot(self, cx, cy, r, colour):
        pts = ellipse(cx, cy, r * self.rng.uniform(0.85, 1.15), r * self.rng.uniform(0.85, 1.15), n=10)
        self.color.append(f'<path d="{smooth(pts, closed=True)}" fill="{colour}"/>')

    def shape(self, points, palette=None, closed=True, straight=False, scale=1.0):
        if palette:
            self.fill(points, palette, straight=straight, scale=scale)
        self.line(points, closed=closed)

    def svg(self, layer: str) -> str:
        if layer == "ink":
            body = (f'<g fill="none" stroke="#000" stroke-width="{getattr(self, 'ink_width', INK_W)}" stroke-linecap="round" '
                    f'stroke-linejoin="round">{"".join(self.ink)}</g>')
            defs = ""
        else:
            body = "".join(self.color)
            defs = f"<defs>{''.join(self.defs)}</defs>" if self.defs else ""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="{SIZE}" '
                f'height="{SIZE}">{defs}{body}</svg>\n')




# Black-only scribbles for the outcome pieces' fill layer: the page paints them in the outcome's colour.
# The second, fainter pass gives the crayon some light and dark.
MASK = [("#000", 8, 19, 24, 1), ("#000", 6, 30, 16, 0.6)]


def rot(points, cx, cy, degrees):
    a = math.radians(degrees)
    return [(cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a),
             cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a)) for x, y in points]


def blob(d, x, y, width=34):
    """A round marker dot."""
    d.line([(x, y), (x + 2, y + 1)], wobble=0.5, width=width)


# ---------- the outcome pieces (one per outcome, shared by every project) ----------
def clipboard(d):
    """1 Collecting data: a clipboard with a checklist."""
    d.shape(rect(150, 105, 300, 425), MASK, straight=True)
    d.line(rect(235, 72, 130, 66), closed=True)
    for k, y in enumerate((225, 320, 415)):
        d.line(rect(195, y - 26, 52, 52), closed=True, wobble=2)
        d.line([(280, y), (405, y)], wobble=2)
        if k < 2:
            d.line([(200, y - 4), (220, y + 18), (262, y - 40)], wobble=1.5, overshoot=False, width=10)


def lightbulb(d):
    """2 Insight to action: a lit bulb."""
    bulb = arc(300, 235, 140, 140, math.pi * 0.72, math.pi * 2.28, n=30) + [(362, 410), (238, 410)]
    d.shape(bulb, MASK)
    d.line(rect(240, 410, 120, 78), closed=True, wobble=2)
    d.line([(244, 437), (356, 437)], wobble=1.5)
    d.line([(244, 462), (356, 462)], wobble=1.5)
    d.line([(268, 490), (300, 522), (332, 490)], wobble=1.5)
    d.line([(262, 335), (282, 282), (300, 335), (318, 282), (338, 335)], wobble=1.5, width=9)
    for x1, y1, x2, y2 in [(300, 78, 300, 40), (172, 128, 145, 100), (428, 128, 455, 100),
                           (132, 245, 92, 245), (468, 245, 508, 245)]:
        d.line([(x1, y1), (x2, y2)], wobble=1.5)


def bar_chart(d):
    """3 Charts and models: bars with a trend line."""
    for x, h in ((165, 165), (275, 265), (385, 355)):
        d.shape(rect(x, 500 - h, 78, h), MASK, straight=True)
    d.line([(118, 85), (118, 502), (510, 502)], wobble=2.5)
    d.line([(150, 300), (300, 200), (455, 95)], wobble=2, width=9)


def laptop(d):
    """4 Programming: a laptop with code on the screen."""
    d.shape(rect(148, 118, 304, 228), MASK, straight=True)
    d.line([(118, 362), (482, 362), (545, 448), (55, 448)], closed=True)
    d.line(rect(255, 392, 90, 34), closed=True, wobble=2)
    d.line([(248, 188), (206, 232), (248, 276)], wobble=1.5, overshoot=False, width=11)
    d.line([(352, 188), (394, 232), (352, 276)], wobble=1.5, overshoot=False, width=11)
    d.line([(322, 176), (278, 288)], wobble=1.5, width=11)


def speech_bubble(d):
    """5 Communicating: a speech bubble."""
    d.fill(ellipse(300, 245, 225, 160, n=36), MASK)
    d.fill([(205, 360), (150, 505), (285, 392)], MASK, straight=True)
    d.line(ellipse(300, 245, 225, 160, n=36), closed=True)
    d.line([(210, 380), (150, 505), (272, 402)], wobble=2, overshoot=False)
    for x in (215, 300, 385):
        blob(d, x, 248)


def scale(d):
    """6 Ethics: a balance scale."""
    for cx in (120, 480):
        pan = arc(cx, 330, 82, 58, 0, math.pi, n=16)
        d.shape(pan, MASK)
        d.line([(cx, 168), (cx - 72, 330)], wobble=2)
        d.line([(cx, 168), (cx + 72, 330)], wobble=2)
    d.line([(300, 140), (300, 505)])
    d.line([(105, 168), (495, 168)])
    d.line(ellipse(300, 118, 24, 24, n=12), closed=True, wobble=1.5)
    d.line(arc(300, 528, 105, 36, math.pi, math.pi * 2, n=14) + [(195, 528)], closed=False)


# ---------- the Next Chapter scene ----------
def books(d):
    """A stack of books and a reading lamp."""
    d.ink_width = 7
    stack = [(rect(60, 445, 370, 82), BLUE, 0), (rect(88, 368, 330, 77), RED, -2.5),
             (rect(70, 296, 345, 72), GREEN, 2), (rect(118, 232, 270, 64), ORANGE, -4)]
    for points, palette, turn in stack:
        cx = sum(p[0] for p in points) / 4
        cy = sum(p[1] for p in points) / 4
        shape = rot(points, cx, cy, turn)
        d.shape(shape, palette, straight=True, scale=0.7)
        (x0, y0), (x1, _), (_, y1) = points[0], points[1], points[2]
        for x in (x0 + 34, x1 - 34):
            d.line(rot([(x, y0 + 10), (x, y1 - 10)], cx, cy, turn), wobble=1.5)
    d.fill(ellipse(520, 532, 62, 16, n=16), GREY, scale=0.5)
    d.line(ellipse(520, 532, 62, 16, n=16), closed=True, wobble=2)
    d.line([(520, 518), (505, 380), (530, 262)])
    shade = [(498, 150), (556, 150), (592, 258), (462, 258)]
    d.shape(shade, YELLOW, straight=True, scale=0.6)


# ---------- the Recipe Finder (Blog) scene ----------
def chopped(d):
    """Fruits and vegetables chopped on a cutting board, with the knife beside it."""
    d.ink_width = 7
    # the board, tilted a little, with a handle and its hole on the right
    board = rot(rect(60, 330, 470, 190), 295, 425, -3)
    d.shape(board, TAN, straight=True, scale=0.8)
    handle = rot(rect(530, 392, 52, 66), 295, 425, -3)
    d.shape(handle, TAN, straight=True, scale=0.5)
    d.line(ellipse(560, 423, 10, 10, n=10), closed=True, wobble=1)
    # tomato slices: red, with the seed pockets inside
    for cx, cy, r in ((165, 425, 46), (255, 458, 40)):
        d.shape(ellipse(cx, cy, r, r * 0.95, n=22), RED, scale=0.55)
        d.line(ellipse(cx, cy, r * 0.72, r * 0.68, n=18), closed=True, wobble=1.5)
        for k in range(4):
            a = k * math.pi / 2 + 0.4
            d.line(ellipse(cx + math.cos(a) * r * 0.38, cy + math.sin(a) * r * 0.36, r * 0.14, r * 0.2, n=8),
                   closed=True, wobble=0.8)
    # carrot coins
    for cx, cy in ((335, 392), (372, 428), (330, 455), (398, 474), (352, 500)):
        d.shape(ellipse(cx, cy, 21, 19, n=14), ORANGE, scale=0.4)
        d.line(ellipse(cx, cy, 8, 7, n=8), closed=True, wobble=0.8)
    # cucumber rounds
    for cx, cy, r in ((462, 398, 31), (478, 462, 28)):
        d.shape(ellipse(cx, cy, r, r * 0.96, n=18), PALE_GREEN, scale=0.45)
        d.line(ellipse(cx, cy, r * 0.62, r * 0.6, n=14), closed=True, wobble=1)
        for k in range(5):
            a = k * 2 * math.pi / 5
            d.line([(cx + math.cos(a) * r * 0.32, cy + math.sin(a) * r * 0.32),
                    (cx + math.cos(a) * r * 0.36 + 2, cy + math.sin(a) * r * 0.36 + 1)], wobble=0.3, width=9)
    # broccoli florets, spilling off the top of the board
    for cx, cy, r, turn in ((115, 300, 40, -8), (190, 282, 30, 10)):
        crown = rot(wavy(cx, cy, r, waves=7, depth=0.16, squash=0.8), cx, cy, turn)
        d.shape(crown, GREEN, scale=0.5)
        stem = rot([(cx - r * 0.25, cy + r * 0.6), (cx - r * 0.2, cy + r * 1.35), (cx + r * 0.22, cy + r * 1.35),
                    (cx + r * 0.28, cy + r * 0.6)], cx, cy, turn)
        d.shape(stem, PALE_GREEN, closed=False, straight=True, scale=0.4)
    # apple slices: half moons, cream inside with the red skin along the curve and a seed
    for cx, cy, turn in ((290, 268, -18), (362, 262, 14)):
        outline = rot(arc(cx, cy, 44, 44, 0, math.pi, n=14), cx, cy, turn)
        d.fill(outline + [outline[0]], CREAM, scale=0.4)
        skin = rot(arc(cx, cy, 44, 44, 0, math.pi, n=14) + arc(cx, cy, 34, 34, math.pi, 0, n=14), cx, cy, turn)
        d.fill(skin, RED, scale=0.3)
        d.line(outline + [outline[0]], closed=True, wobble=1.5)
        seed_x, seed_y = rot([(cx, cy + 14)], cx, cy, turn)[0]
        d.line(ellipse(seed_x, seed_y, 4, 7, n=6), closed=True, wobble=0.5)
    # the knife, lying above the board
    blade = [(395, 262), (520, 214), (532, 230), (412, 284)]
    d.shape(blade, GREY, straight=True, scale=0.45)
    knife_handle = [(520, 214), (586, 188), (594, 208), (532, 230)]
    d.shape(knife_handle, BROWN, straight=True, scale=0.4)
    for x, y in ((548, 210), (572, 200)):
        blob(d, x, y, width=10)


# name: (drawing, colour layer, saved width in pixels). Scenes are cropped to the drawing; pieces stay square.
DRAWINGS = {
    "books-scene": (books, "color", 900),
    "chopped-scene": (chopped, "color", 960),
    "piece-1-data": (clipboard, "fill", 300),
    "piece-2-action": (lightbulb, "fill", 300),
    "piece-3-model": (bar_chart, "fill", 300),
    "piece-4-code": (laptop, "fill", 300),
    "piece-5-communicate": (speech_bubble, "fill", 300),
    "piece-6-ethics": (scale, "fill", 300),
}


def render(svg: str, width: int):
    import resvg_py
    from PIL import Image

    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=width, height=width))))


def main() -> None:
    for name, (draw, colour_layer, width) in DRAWINGS.items():
        d = Drawing(random.Random(zlib.crc32(name.encode())))
        draw(d)
        ink, colour = render(d.svg("ink"), width), render(d.svg("color"), width)
        if name.endswith("-scene"):
            left, top, right, bottom = ink.getchannel("A").getbbox()
            pad = width // 40
            box = (max(0, left - pad), max(0, top - pad), min(width, right + pad), min(width, bottom + pad))
            ink, colour = ink.crop(box), colour.crop(box)
        ink.save(HERE / f"{name}-ink.webp", "WEBP", quality=82, method=6)
        colour.save(HERE / f"{name}-{colour_layer}.webp", "WEBP", quality=82, method=6)
    print(f"drew {len(DRAWINGS)} stand-ins in {HERE}")


if __name__ == "__main__":
    main()
