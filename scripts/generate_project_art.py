#!/usr/bin/env python3
"""Draw the project pictures in the README, in the same pixels as the header.

Run ``python scripts/generate_project_art.py`` after changing any wording here.
Lettering is Fraunces and Geist (SIL Open Font License) as outlines from
glyphs.json, because GitHub will not load web fonts inside an image.
"""

from __future__ import annotations

import html
import json
import math
from pathlib import Path

HERE = Path(__file__).parent
FONTS = json.loads((HERE / "glyphs.json").read_text(encoding="utf-8"))
WIDTH, HEIGHT, CELL, LEFT = 415, 212, 5, 7
THEMES = {
    "dark": {"ink": "#f4f1ea", "text": "#b9b5bf", "plain": "#8d8794", "faint": "#6d3f4b", "strong": "#ec8ca0"},
    "light": {"ink": "#17131a", "text": "#57515e", "plain": "#8d8794", "faint": "#f3bfca", "strong": "#d9607b"},
}


def lettering(x: float, y: float, text: str, font: str, size: float, fill: str) -> str:
    glyphs, kern = FONTS[font]["glyphs"], FONTS[font]["kern"]
    cursor, parts = 0, []
    for index, char in enumerate(text):
        advance, outline = glyphs[char]
        if outline:
            parts.append(f'<path transform="translate({cursor})" d="{outline}"/>')
        cursor += advance + kern.get(text[index:index + 2], 0)
    assert x + cursor * size / 1000 <= WIDTH - 4, f"too wide: {text}"
    return f'<g fill="{fill}" transform="translate({x} {y}) scale({size / 1000})">{"".join(parts)}</g>'


def pixels(cells, tone: str, css: str = "", delay: float | None = None) -> str:
    data = "".join(f"M{x} {y}h.86" for x, y in cells)
    style = f' style="animation-delay:{delay:.2f}s"' if delay is not None else ""
    return f'<path class="{tone} {css}"{style} d="{data}"/>'


def block(x: int, y: int, width: int, height: int):
    return [(x + i, y + j) for j in range(height) for i in range(width)]


def cadence():
    """A steady typing rhythm, then a different pair of hands."""
    steady, stranger = [6, 9, 4, 11, 7, 5, 10, 4], [15, 2, 3, 17, 12, 2, 9, 18, 3, 14, 2, 16, 5]
    out = [pixels([c for i in range(24) for c in block(i * 2, 19 - steady[i % 8], 1, steady[i % 8])], "plain")]
    for i, tall in enumerate(stranger):
        out.append(pixels(block(48 + i * 2, 19 - tall, 1, tall), "strong", "show", i * 0.22))
    return out, ".show{animation:show 11s linear infinite backwards}@keyframes show{0%{opacity:0}2%,72%{opacity:1}76%,100%{opacity:0}}"


def taskgenie():
    """A crowd wants one slot. One person gets it."""
    crowd = [(x, y) for y in range(1, 19, 2) for x in range(0, 40, 2) if (x, y) != (38, 9)]
    slots = [c for top in (1, 14) for c in block(56, top, 18, 5)]
    out = [pixels(crowd, "faint"), pixels(crowd, "plain", "hope"), pixels(slots, "plain dim"),
           pixels(block(56, 7, 18, 6), "plain dim"), pixels(block(56, 7, 18, 6), "strong", "won"),
           pixels([(38, 9)], "strong", "go")]
    return out, (".hope{opacity:0;animation:hope 10s ease-in-out infinite}@keyframes hope{0%,30%{opacity:1}42%,92%{opacity:0}100%{opacity:1}}"
                 ".go{opacity:0;animation:go 10s steps(17) infinite}@keyframes go{0%,10%{opacity:1;transform:none}30%{opacity:1;transform:translateX(17px)}30.1%,92%{opacity:0;transform:translateX(17px)}92.1%{opacity:0;transform:none}100%{opacity:1;transform:none}}"
                 ".won{animation:won 10s linear infinite}@keyframes won{0%,30%{opacity:0}33%,90%{opacity:1}96%,100%{opacity:0}}")


def udaan():
    """Two snapshots of a page. One line is different."""
    lines = [(1, 14), (5, 28), (8, 25), (15, 30), (18, 20)]
    out = [pixels([c for x in (0, 42) for y, w in lines for c in block(x, y, w, 1)] + block(0, 11, 16, 2), "plain"),
           pixels(block(42, 11, 16, 2), "plain", "was"), pixels(block(42, 11, 24, 2), "strong", "now"),
           pixels([(x, 0) for x in range(74) if not 32 <= x < 42], "faint", "scan")]
    return out, (".scan{opacity:0;animation:scan 9s linear infinite}@keyframes scan{0%{opacity:0;transform:none}3%{opacity:1}36%{opacity:1;transform:translateY(19px)}40%,100%{opacity:0;transform:translateY(19px)}}"
                 ".was{opacity:0;animation:was 9s linear infinite}@keyframes was{0%,21%{opacity:1}23%,93%{opacity:0}97%,100%{opacity:1}}"
                 ".now{animation:now 9s linear infinite}@keyframes now{0%,21%{opacity:0}23%,93%{opacity:1}97%,100%{opacity:0}}")


def flux():
    """Three tasks in a row. The link that would close the circle is refused."""
    boxes = [c for x in (0, 30, 60) for c in block(x, 1, 14, 7)]
    arrows = [c for x in (16, 46) for c in [*block(x, 4, 11, 1), (x + 9, 3), (x + 9, 5), (x + 8, 2), (x + 8, 6)]]
    route = [(66, y) for y in range(9, 16)] + [(x, 15) for x in range(65, 41, -1)]
    cross = [(36 + d, 13 + d) for d in range(5)] + [(40 - d, 13 + d) for d in range(5) if d != 2]
    rest = [(x, 15) for x in range(33, 7, -2)] + [(7, y) for y in range(15, 8, -2)]
    out = [pixels(boxes, "plain dim"), pixels(arrows, "plain"), pixels(rest, "faint")]
    out += [pixels([cell], "strong", "step", i * 0.07) for i, cell in enumerate(route)]
    out.append(pixels(cross, "strong", "no"))
    return out, (".step{animation:step 9s linear infinite backwards}@keyframes step{0%{opacity:0}1%,64%{opacity:1}68%,100%{opacity:0}}"
                 ".no{animation:no 9s linear infinite}@keyframes no{0%,27%{opacity:0}29%,33%{opacity:1}35%{opacity:.2}37%,68%{opacity:1}72%,100%{opacity:0}}")


def harmony():
    """Something said in one chat is kept, then comes back in a later one."""
    chat = [(0, 1, 16), (6, 5, 16), (0, 13, 19), (8, 17, 14)]
    later = [(52, 1, 18), (58, 5, 16), (60, 17, 14)]
    ring = [(x, y) for y in range(20) for x in range(27, 47)
            if 6.2 <= math.hypot(x - 36.5, y - 9.5) <= 9.6 and min(abs(x - 36.5), abs(y - 9.5)) > 1]
    kept = [(x, y) for x, y in ring if x < 36 and y > 10]
    out = [pixels([c for x, y, w in chat for c in block(x, y, w, 2)], "plain dim"),
           pixels([c for x, y, w in later for c in block(x, y, w, 2)], "plain dim"),
           pixels([c for c in ring if c not in kept], "plain"), pixels(kept, "faint"),
           pixels(block(0, 9, 14, 2), "strong"), pixels(kept, "strong", "keep"),
           pixels(block(52, 9, 14, 2), "strong", "back")]
    out += [pixels([(x, 9), (x, 10)], "strong", "in", i * 0.12) for i, x in enumerate(range(16, 26, 2))]
    out += [pixels([(x, 9), (x, 10)], "strong", "in", 4 + i * 0.12) for i, x in enumerate((48, 50))]
    return out, (".in{animation:in 10s linear infinite backwards}@keyframes in{0%,8%{opacity:0}9%,14%{opacity:1}18%,100%{opacity:0}}"
                 ".keep{animation:keep 10s linear infinite}@keyframes keep{0%,15%{opacity:0}19%,92%{opacity:1}97%,100%{opacity:0}}"
                 ".back{animation:back 10s linear infinite}@keyframes back{0%,52%{opacity:0}55%,92%{opacity:1}97%,100%{opacity:0}}")


PROJECTS = {
    "cadence": ("Cadence", "Spots unusual typing and pointer patterns, then", "asks for a passkey when something feels off.", cadence),
    "taskgenie": ("TaskGenie", "Find nearby service providers and book them", "without the scheduling chaos.", taskgenie),
    "udaan": ("Udaan", "Finds scholarships, checks eligibility, and", "keeps an eye on changing rules.", udaan),
    "harmony": ("Harmony", "An assistant that remembers what matters and", "lets you change or erase any of it.", harmony),
    "flux": ("Flux", "A shared sprint board that keeps tasks moving", "instead of waiting on each other.", flux),
}


def render(slug: str, theme: str) -> str:
    name, first, second, scene = PROJECTS[slug]
    colors = THEMES[theme]
    shapes, css = scene()
    css += "".join(f".{tone}{{stroke:{colors[tone]}}}" for tone in ("plain", "faint", "strong"))
    css += ".dim{stroke-opacity:.38}@media (prefers-reduced-motion:reduce){path{animation:none!important}}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" '
            f'role="img" aria-label="{html.escape(f"{name}. {first} {second}")}"><style>{css}</style>'
            f'<g transform="translate({LEFT} 14) scale({CELL}) translate(0 .5)" stroke-width=".86" fill="none">{"".join(shapes)}</g>'
            + lettering(LEFT, 148, name, "serifItalic", 32, colors["ink"])
            + lettering(LEFT, 173, first, "sans", 15, colors["text"])
            + lettering(LEFT, 194, second, "sans", 15, colors["text"]) + "</svg>\n")


if __name__ == "__main__":
    for project in PROJECTS:
        for mode in THEMES:
            (HERE.parent / "assets" / f"{project}-{mode}.svg").write_text(render(project, mode), encoding="utf-8")
