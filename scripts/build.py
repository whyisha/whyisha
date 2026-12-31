#!/usr/bin/env python3
"""Draws every graphic in assets/. Standard library only.

    python3 scripts/build.py
"""
from math import cos, pi, radians, sin
from pathlib import Path

from linescreen import box, cut, disc, ellipse, line, move, poly, stroke, union

OUT = Path(__file__).resolve().parent.parent / "assets"

THEMES = {
    "dark": dict(ink="#e8eaed", rule="#2d333b", soft="#9198a1", accent="#ff5a1f"),
    "light": dict(ink="#16191d", rule="#d3d8de", soft="#59636e", accent="#e8470a"),
}
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"

PITCH = 7          # distance between lines in the banner
THICK = 5          # line weight inside a letter
XH = 168           # x-height
STEM = PITCH * 6


# --- wordmark ---------------------------------------------------------------

def letter_i(x, base):
    return box(x, base - XH, x + STEM, base)


def tittle(x, base):
    return disc(x + STEM / 2, base - XH - 47, 28)


def letter_s(x, base, w):
    t = 38
    l, r = x + t / 2, x + w - t / 2
    cx, rx, ry = x + w / 2, (r - l) / 2, (XH - t) / 4
    y1, y2 = base - XH + t / 2 + ry, base - t / 2 - ry
    pts = [(cx + rx * cos(radians(a)), y1 + ry * sin(radians(a))) for a in range(-22, -181, -6)]
    k = ry * 1.25
    for i in range(1, 24):
        u = i / 24
        a, b, c, d = (1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3
        pts.append(((a + b) * l + (c + d) * r, a * y1 + b * (y1 + k) + c * (y2 - k) + d * y2))
    pts += [(cx + rx * cos(radians(a)), y2 + ry * sin(radians(a))) for a in range(0, 159, 6)]
    return stroke(pts, t)


def letter_h(x, base, w):
    t, top, ry = 38, base - XH, XH / 2
    cx = x + w / 2
    arch = cut(union(ellipse(cx, top + ry, w / 2, ry), box(x, top + ry, x + w, base)),
               union(ellipse(cx, top + ry, w / 2 - STEM, ry - t),
                     box(x + STEM, top + ry, x + w - STEM, base + 40)))
    return union(box(x, top - 84, x + STEM, base), arch)


def letter_a(x, base, w):
    t, cy = 38, base - XH / 2
    bowl = cut(ellipse(x + w / 2, cy, w / 2, XH / 2), ellipse(x + w / 2, cy, w / 2 - STEM, XH / 2 - t))
    return union(bowl, box(x + w - STEM, base - XH, x + w, base))


def wordmark(col, base):
    """Letters start and end exactly between lines, so stems stay crisp."""
    at = lambda c: (col + c) * PITCH
    letters = union(letter_i(at(0), base), letter_s(at(10), base, 19 * PITCH),
                    letter_h(at(33), base, 22 * PITCH), letter_a(at(60), base, 22 * PITCH))
    return letters, tittle(at(0), base)


# --- svg helpers ------------------------------------------------------------

def svg(w, h, body, css="", size=None):
    sw, sh = size or (w, h)
    style = f"<style>{css}</style>" if css else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{sw}" height="{sh}" '
            f'viewBox="0 0 {w} {h}">{style}{body}</svg>\n')


def screen(shape, x0, cols, y0, y1, pitch, thick, **kw):
    return "".join(line(x0 + (k + .5) * pitch, y0, y1, shape, thick, **kw)
                   for k in range(cols))


# --- banner -----------------------------------------------------------------

def banner(theme, narrow):
    c = THEMES[theme]
    cols, left, h, base, pad = (88, 3, 356, 296, 0) if narrow else (120, 5, 356, 296, 3)
    w = cols * PITCH + 2 * pad
    letters, dot = wordmark(left, base)
    letters, dot = move(letters, pad, 0), move(dot, pad, 0)

    rules = "".join(f"M{pad + k * PITCH + 3}.5 0V{h}" for k in range(cols))
    ink = screen(letters, pad, cols, 0, h, PITCH, THICK)
    tit = screen(dot, pad, cols, 0, h, PITCH, THICK)
    # The same dot again, large and unlit, running off the right edge.
    echo = "" if narrow else screen(disc(806, 186, 134), pad, cols, 0, h, PITCH, 4, soft=(3, 10))

    rest = cols - 2 if narrow else cols - 9
    goal = left + 3
    hops = rest - goal
    css = (
        f".p{{animation:p 14s steps({hops}) infinite}}"
        ".g{transform-origin:0 0;animation:g 14s cubic-bezier(.2,.7,.2,1) infinite}"
        ".d{animation:d 14s ease-out infinite}"
        f"@keyframes p{{0%,30%{{transform:none}}72%,100%{{transform:translateX(-{hops * PITCH}px)}}}}"
        + ("@keyframes g{0%,30%{opacity:0}30.1%,72%{opacity:1}72.1%,100%{opacity:0}}" if narrow else
           "@keyframes g{0%{transform:scaleY(0)}12%,72%{transform:none;opacity:1}72.1%,100%{opacity:0}}") +
        "@keyframes d{0%,71%{opacity:1}72%{opacity:.25}82%,100%{opacity:1}}"
        "@media(prefers-reduced-motion:reduce){.p,.g,.d{animation:none}}"
    )
    # No room for the signal to rest on a narrow banner, so it only shows while moving.
    hidden = ' opacity="0"' if narrow else ""
    x = pad + rest * PITCH + 2.5
    body = (f'<path d="{rules}" stroke="{c["rule"]}"/><path d="{echo}" fill="{c["rule"]}"/>'
            f'<g class="p"><path class="g"{hidden} d="M{x} 0h2V{h}h-2Z" fill="{c["accent"]}"/></g>'
            f'<path d="{ink}" fill="{c["ink"]}"/>'
            f'<path class="d" d="{tit}" fill="{c["accent"]}"/>')
    return svg(w, h, body, css, (w // 2, h // 2) if narrow else None)


# --- areas of work ----------------------------------------------------------

def g_api():
    right = union(box(0, 12, 40, 22), poly((36, 0), (60, 17), (36, 34)))
    left = union(box(24, 42, 64, 52), poly((28, 30), (28, 64), (4, 47)))
    return right, left


def g_bot():
    b = union(box(0, 6, 64, 48, 11), poly((12, 44), (32, 44), (12, 64)))
    return cut(b, disc(20, 27, 6), disc(44, 27, 6)), disc(44, 27, 4.5)


def g_data():
    body = union(box(4, 12, 60, 52), ellipse(32, 52, 28, 10))
    top = ellipse(32, 12, 28, 9)
    band = lambda y: cut(ellipse(32, y + 4, 33, 11), ellipse(32, y, 33, 11))
    return cut(body, ellipse(32, 12, 32, 13), band(27), band(42)), top


def g_web():
    return cut(box(0, 6, 64, 58, 4), box(-9, 18, 73, 22), box(8, 30, 28, 48)), box(8, 30, 28, 48)


def g_server():
    rows = union(*(box(0, y, 64, y + 16, 2) for y in (4, 24, 44)))
    leds = [disc(52, y, 5) for y in (12, 32, 52)]
    return cut(rows, *leds), leds[1]


AREAS = [
    ("Backend and APIs", ["Python, FastAPI, Flask"], g_api),
    ("Discord and Telegram bots", ["disnake, aiogram"], g_bot),
    ("Databases", ["PostgreSQL, MySQL, SQLite,", "SQLAlchemy"], g_data),
    ("Web and online stores", ["JavaScript, HTML, CSS,", "PHP, OpenCart"], g_web),
    ("Servers and automation", ["Linux, Docker, Nginx, Git"], g_server),
]


def glyph(make, x, y, scale, c):
    shape, spot = make()
    a = screen(shape, 0, 16, 0, 64, 4, 3, soft=(1, 2.2), step=.5)
    b = screen(spot, 0, 16, 0, 64, 4, 3, soft=(1, 2.2), step=.5)
    return (f'<g transform="translate({x} {y}) scale({scale})">'
            f'<path d="{a}" fill="{c["ink"]}"/><path d="{b}" fill="{c["accent"]}"/></g>')


def areas(theme, narrow):
    c = THEMES[theme]
    w, row = (308, 88) if narrow else (846, 100)
    css = (f"text{{font-family:{FONT};fill:{c['soft']};font-size:{14 if narrow else 17}px}}"
           f".t{{fill:{c['ink']};font-weight:600;font-size:{16 if narrow else 22}px}}")
    o = []
    for i, (title, stack, make) in enumerate(AREAS):
        y = i * row
        if i:
            o.append(f'<path d="M0 {y}.5H{w}" stroke="{c["rule"]}"/>')
        if narrow:
            o.append(glyph(make, 0, y + 20, .75, c))
            lines = [", ".join(s.strip(",") for s in stack)] if len(stack) == 1 else stack
            top = y + (42 if len(lines) == 1 else 32)
            o.append(f'<text class="t" x="66" y="{top}">{title}</text>')
            o += [f'<text x="66" y="{top + 21 + 19 * j}">{s}</text>' for j, s in enumerate(lines)]
        else:
            o.append(glyph(make, 0, y + 18, 1, c))
            o.append(f'<text class="t" x="98" y="{y + 58}">{title}</text>')
            o.append(f'<text x="462" y="{y + 57}">{" ".join(stack)}</text>')
    return svg(w, row * len(AREAS) - 14, "".join(o), css)


def main():
    OUT.mkdir(exist_ok=True)
    for theme in THEMES:
        for narrow in (False, True):
            tail = f"{theme}{'-narrow' if narrow else ''}.svg"
            (OUT / f"banner-{tail}").write_text(banner(theme, narrow))
            (OUT / f"areas-{tail}").write_text(areas(theme, narrow))


if __name__ == "__main__":
    main()
