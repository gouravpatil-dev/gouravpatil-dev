"""data/contributions.json -> assets/contrib-heatmap.svg (animated reveal; STATIC=1 for a frozen frame)"""
import json
import os
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "contributions.json"
OUT = ROOT / "assets" / "contrib-heatmap.svg"
STATIC = os.environ.get("STATIC") == "1"

PALETTE = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
CELL, GAP = 12, 3
PITCH = CELL + GAP
LEFT, TOP = 36, 64
WIDTH = 860
HEIGHT = 230
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def main():
    data = json.loads(DATA.read_text())
    days = data["days"]
    out = []
    add = out.append

    add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="t">')
    add(f'<title id="t">{data["total"]} contributions in the last year</title>')
    add("<style>")
    add('text{font-family:"JetBrains Mono","SF Mono",ui-monospace,Menlo,Consolas,"Liberation Mono",monospace}')
    for i, colour in enumerate(PALETTE):
        add(f".l{i}{{fill:{colour}}}")
    if not STATIC:
        add(".c{opacity:0;animation:pop .5s ease-out forwards}")
        add("@keyframes pop{from{opacity:0;transform:translateY(-6px)}to{opacity:1;transform:translateY(0)}}")
        add("@media (prefers-reduced-motion:reduce){.c{animation:none;opacity:1}}")
    add("</style>")

    add(f'<rect x="0.5" y="0.5" width="{WIDTH-1}" height="{HEIGHT-1}" rx="12" fill="#0d1117" stroke="#30363d"/>')
    add(f'<path d="M0 12 a12 12 0 0 1 12 -12 h{WIDTH-24} a12 12 0 0 1 12 12 v24 h-{WIDTH} z" fill="#161b22"/>')
    for i, colour in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]):
        add(f'<circle cx="{24+20*i}" cy="18" r="6" fill="{colour}"/>')
    add(f'<text x="{WIDTH//2}" y="23" text-anchor="middle" font-size="13" fill="#8b949e">gourav@github: ~/contributions</text>')

    # month labels (first week column whose Sunday falls in days 1-7)
    last_month = None
    for d in days:
        if d["row"] != 0:
            continue
        dt = date.fromisoformat(d["date"])
        if dt.month != last_month and dt.day <= 7:
            add(f'<text x="{LEFT + d["col"]*PITCH}" y="{TOP-8}" font-size="10" fill="#8b949e">{MONTHS[dt.month-1]}</text>')
            last_month = dt.month

    # weekday labels
    for row, label in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        add(f'<text x="6" y="{TOP + row*PITCH + CELL - 2}" font-size="10" fill="#8b949e">{label}</text>')

    # cells
    for d in days:
        x = LEFT + d["col"] * PITCH
        y = TOP + d["row"] * PITCH
        level = min(d["level"], len(PALETTE) - 1)
        delay = "" if STATIC else f' style="animation-delay:{(d["col"] + d["row"]) * 0.03:.2f}s"'
        cls = f"l{level}" if STATIC else f"c l{level}"
        add(f'<rect class="{cls}" x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2"{delay}/>')

    # footer
    fy = TOP + 7 * PITCH + 24
    add(f'<text x="{LEFT}" y="{fy}" font-size="12" fill="#c9d1d9">{data["total"]:,} contributions in the last year · longest streak {data["longest_streak"]} days</text>')
    lx = WIDTH - LEFT - (len(PALETTE) * PITCH) - 70
    add(f'<text x="{lx}" y="{fy}" font-size="10" fill="#8b949e">Less</text>')
    for i in range(len(PALETTE)):
        add(f'<rect class="l{i}" x="{lx + 30 + i*PITCH}" y="{fy-10}" width="{CELL}" height="{CELL}" rx="2"/>')
    add(f'<text x="{lx + 30 + len(PALETTE)*PITCH + 4}" y="{fy}" font-size="10" fill="#8b949e">More</text>')
    add("</svg>")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(out))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
