#!/usr/bin/env python3
"""Draw the picture at the top of the README.

The name sits on the surface. Underneath it hangs the past year on GitHub, oldest
day on the left and today on the right, reaching deeper where the days were busier.

Standard library only. .github/workflows/update-profile-heatmap.yml runs it nightly.
"""

from __future__ import annotations

import json
import math
import os
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path


QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays { date contributionCount contributionLevel }
        }
      }
    }
  }
}
"""

WIDTH, HEIGHT, CELL = 860, 330, 5
SURFACE = 125  # baseline of the name, and the top row of pixels
DEEPEST = 195
STEPS, LOOP = 48, 16  # animation steps, and seconds per loop
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]

# "Sanskriti Gupta" set in Fraunces Italic (SIL Open Font License), as an outline
# because GitHub will not load web fonts inside an image.
NAME = Path(__file__).with_name("name-outline.txt").read_text(encoding="utf-8").strip()
NAME_WIDTH = 5383

THEMES = {
    "dark": {"name": "#f4f1ea", "faint": "#6d3f4b", "strong": "#ec8ca0"},
    "light": {"name": "#17131a", "faint": "#f3bfca", "strong": "#d9607b"},
}


def fetch_calendar(login: str, token: str) -> dict:
    payload = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "profile-heatmap-generator",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.load(response)
    if result.get("errors") or not result.get("data", {}).get("user"):
        raise RuntimeError(json.dumps(result.get("errors", result)))
    return result["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def depths(calendar: dict, columns: int) -> list[float]:
    """How far down each pixel column reaches, from 0 to 1, smoothed over a few weeks."""
    counts = [int(day["contributionCount"]) for week in calendar["weeks"] for day in week["contributionDays"]]
    levels = [math.sqrt(count) for count in counts]
    smoothed = []
    for column in range(columns):
        centre = (column + 0.5) / columns * (len(levels) - 1)
        weights = [math.exp(-((day - centre) / 9) ** 2 / 2) for day in range(len(levels))]
        smoothed.append(sum(w * level for w, level in zip(weights, levels)) / sum(weights))
    peak = max(smoothed) or 1
    return [value / peak for value in smoothed]


def pixels(calendar: dict) -> tuple[list, dict]:
    """Dither the depths. Returns (always on, {(layer, start, length): cells})."""
    columns, rows = WIDTH // CELL, (HEIGHT - SURFACE) // CELL
    solid, moving = [[], []], defaultdict(list)
    for column, level in enumerate(depths(calendar, columns)):
        reach = (10 + (DEEPEST - 10) * level) / CELL
        strength = 0.3 + 0.7 * level
        for row in range(rows):
            threshold = (BAYER[row % 4][column % 4] + 0.5) / 16
            shade = 1 - (row + 0.5) / reach
            if shade < -0.2:
                break
            for layer, (offset, gain) in enumerate([(0.0, 1.5), (0.34, 1.5)]):
                on = [
                    (shade - offset + 0.09 * math.sin(math.tau * (step / STEPS + column / 57 + row / 31))) * gain * strength > threshold
                    for step in range(STEPS)
                ]
                if all(on):
                    solid[layer].append((column, row))
                elif any(on):
                    start = next(step for step in range(STEPS) if on[step] and not on[step - 1])
                    length = max(1, round(sum(on) / 4)) * 4
                    moving[layer, start, min(length, STEPS - 4)].append((column, row))
    return solid, moving


def render(calendar: dict, theme: str) -> str:
    colors = THEMES[theme]
    solid, moving = pixels(calendar)

    def path(cells: list, attributes: str = "") -> str:
        return f'<path{attributes} d="{"".join(f"M{x} {y}h.86" for x, y in cells)}"/>'

    css = [f".m{{opacity:0;animation:{LOOP}s linear infinite}}.on{{opacity:1}}"]
    for length in sorted({key[2] for key in moving}):
        end = length / STEPS * 100
        css.append(f"@keyframes k{length}{{0%{{opacity:0}}4%,{end - 2:.0f}%{{opacity:1}}{end + 3:.0f}%,100%{{opacity:0}}}}"
                   f".k{length}{{animation-name:k{length}}}")
    css.append("@media (prefers-reduced-motion:reduce){.m{animation:none}}")

    layers = []
    for layer, tone in enumerate(("faint", "strong")):
        parts = [path(solid[layer])]
        for (which, start, length), cells in sorted(moving.items()):
            if which == layer:
                visible = " on" if -start % STEPS < length else ""
                delay = (start / STEPS - 1) * LOOP
                parts.append(path(cells, f' class="m k{length}{visible}" style="animation-delay:{delay:.2f}s"'))
        layers.append(f'<g stroke="{colors[tone]}">{"".join(parts)}</g>')

    scale = (WIDTH - 40) / NAME_WIDTH
    total = f"{calendar['totalContributions']:,}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">
<title id="title">Sanskriti Gupta</title>
<desc id="desc">Below the name hang {total} GitHub contributions from the past year, deeper in the busier weeks.</desc>
<style>{"".join(css)}</style>
<g transform="translate(0 {SURFACE}) scale({CELL}) translate(0 .5)" stroke-width=".86" fill="none">{"".join(layers)}</g>
<path transform="translate(20 {SURFACE - 6}) scale({scale:.5f})" fill="{colors["name"]}" d="{NAME}"/>
</svg>
"""


def main() -> None:
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("Set GH_TOKEN so the past year can be read from GitHub.")
    calendar = fetch_calendar(os.environ.get("GITHUB_USERNAME", "sanskriti49"), token)
    output = Path(os.environ.get("OUTPUT_DIR", "assets"))
    output.mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        (output / f"underneath-{theme}.svg").write_text(render(calendar, theme), encoding="utf-8")


if __name__ == "__main__":
    main()
