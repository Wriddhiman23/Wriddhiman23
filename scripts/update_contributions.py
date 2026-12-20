#!/usr/bin/env python3
"""Regenerate the blue GitHub contribution heatmaps used in README.md.

Outputs:
    assets/contributions-dark.svg
    assets/contributions-light.svg

Local usage (uses your authenticated GitHub CLI):
    python3 scripts/update_contributions.py

CI usage (set a token with read:user access, e.g. the Actions GITHUB_TOKEN):
    GITHUB_TOKEN=... python3 scripts/update_contributions.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("PROFILE_USERNAME", "Wriddhiman23")
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            weekday
          }
        }
      }
    }
  }
}
"""

PALETTES = {
    "dark": {
        "0": "#12264A",
        "1": "#1E40AF",
        "2": "#2563EB",
        "3": "#3B82F6",
        "4": "#60A5FA",
        "text": "#93C5FD",
        "muted": "#60A5FA",
    },
    "light": {
        "0": "#DCE7FB",
        "1": "#93C5FD",
        "2": "#3B82F6",
        "3": "#2563EB",
        "4": "#1D4ED8",
        "text": "#1E3A8A",
        "muted": "#2563EB",
    },
}

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def fetch_calendar() -> dict:
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=json.dumps({"query": QUERY, "variables": {"login": USERNAME}}).encode(),
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "User-Agent": "profile-readme-contributions",
            },
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            payload = json.load(resp)
    else:
        out = subprocess.check_output(
            ["gh", "api", "graphql", "-f", f"query={QUERY}", "-f", f"login={USERNAME}"],
            text=True,
        )
        payload = json.loads(out)

    if payload.get("errors"):
        raise SystemExit(f"GitHub GraphQL error: {payload['errors']}")
    return payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def level(count: int, peak: int) -> int:
    if count <= 0:
        return 0
    if peak <= 0:
        return 1
    ratio = count / peak
    if ratio <= 0.25:
        return 1
    if ratio <= 0.50:
        return 2
    if ratio <= 0.75:
        return 3
    return 4


def render(calendar: dict, mode: str) -> str:
    pal = PALETTES[mode]
    weeks = calendar["weeks"]
    days = [day for week in weeks for day in week["contributionDays"]]
    peak = max((day["contributionCount"] for day in days), default=0)
    total = calendar["totalContributions"]

    cell, gap = 12, 3
    left, top = 36, 42
    cols = len(weeks)
    grid_w = cols * (cell + gap) - gap
    grid_h = 7 * (cell + gap) - gap
    width = left + grid_w + 18
    height = top + grid_h + 38
    font = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

    parts: list[str] = []
    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="GitHub contribution heatmap: {total} contributions in the last 12 months">'
    )
    parts.append(f'<g font-family="{font}">')
    parts.append(
        f'<text x="{left}" y="20" font-size="13" font-weight="700" fill="{pal["text"]}">'
        f'{total} contributions in the last 12 months</text>'
    )

    # Month labels: place a label above the first week whose Sunday starts a new month.
    last_month = None
    for i, week in enumerate(weeks):
        first_day = week["contributionDays"][0]["date"]
        month = int(first_day[5:7]) - 1
        if month != last_month:
            x = left + i * (cell + gap)
            parts.append(
                f'<text x="{x}" y="{top - 10}" font-size="11" fill="{pal["muted"]}">'
                f'{MONTHS[month]}</text>'
            )
            last_month = month

    # Weekday labels for Mon / Wed / Fri (weekday 0 = Sunday).
    for row, label in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        y = top + row * (cell + gap) + cell - 2
        parts.append(
            f'<text x="4" y="{y}" font-size="10" fill="{pal["muted"]}">{label}</text>'
        )

    # Day cells.
    for col, week in enumerate(weeks):
        for day in week["contributionDays"]:
            row = int(day["weekday"])
            x = left + col * (cell + gap)
            y = top + row * (cell + gap)
            fill = pal[str(level(day["contributionCount"], peak))]
            count = day["contributionCount"]
            label = f'{day["date"]}: {count} contribution' + ("" if count == 1 else "s")
            parts.append(
                f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" '
                f'fill="{fill}"><title>{label}</title></rect>'
            )

    # Legend.
    legend_y = top + grid_h + 18
    lx = width - 18 - (5 * (cell + 2) - 2) - 66
    parts.append(f'<text x="{lx - 6}" y="{legend_y + 10}" font-size="11" text-anchor="end" fill="{pal["muted"]}">Less</text>')
    for step in range(5):
        x = lx + step * (cell + 2)
        parts.append(
            f'<rect x="{x}" y="{legend_y}" width="{cell}" height="{cell}" rx="3" fill="{pal[str(step)]}"/>'
        )
    parts.append(
        f'<text x="{lx + 5 * (cell + 2) + 4}" y="{legend_y + 10}" font-size="11" fill="{pal["muted"]}">More</text>'
    )

    parts.append("</g>")
    parts.append("</svg>")
    return "".join(parts)


def main() -> int:
    calendar = fetch_calendar()
    ASSETS.mkdir(parents=True, exist_ok=True)
    for mode in ("dark", "light"):
        out = ASSETS / f"contributions-{mode}.svg"
        out.write_text(render(calendar, mode), encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)} ({calendar['totalContributions']} contributions)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
