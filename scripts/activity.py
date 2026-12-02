"""
Carte « GitHub activity » : calendrier de contributions des 12 derniers mois,
dans les couleurs du portfolio, avec la série en cours et le record.

Données : API GraphQL GitHub (variable GITHUB_TOKEN). Avec un PAT personnel,
les contributions sur dépôts privés sont comptées (agrégées, sans nom de dépôt).
"""

from __future__ import annotations

import json
import os
import re
import urllib.request
from datetime import date
from pathlib import Path

from svgkit import WHITE, Svg, measure, white

LOGIN = os.environ.get("GITHUB_USERNAME", "AntoineGsr")
W = 900

QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
  totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
COLORS = [white(0.06), "rgba(6,95,70,.75)", "#059669", "#10b981", "#34d399"]

# Flamme de série (même dessin que FlameIcon sur le site), grille 32 × 40.
FLAME = """
<defs><linearGradient id="fo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6ee7b7"/><stop offset=".55" stop-color="#10b981"/><stop offset="1" stop-color="#047857"/></linearGradient>
<linearGradient id="fm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d1fae5"/><stop offset="1" stop-color="#34d399"/></linearGradient></defs>
<g class="fl loop" style="animation-duration:2.2s"><path d="M17.5 2.5c1.6 6.2 9.5 9.6 9.5 20.6C27 31.6 22 38 15.8 38 9.4 38 4.5 32.6 4.5 26c0-5.8 3.1-9.4 6.2-12.8.4 3.4 1.7 5.6 3.8 6.9C13.6 13.4 14.6 7.4 17.5 2.5z" fill="url(#fo)" stroke="#022c22" stroke-width="2.4" stroke-linejoin="round"/>
<path d="M7.2 29.5c1.6 4.6 5.1 7 8.6 7 4.6 0 8.2-3.2 9.5-8.3-2.2 3.4-5.4 5.2-9.2 5.2-3.7 0-6.8-1.4-8.9-3.9z" fill="#065f46" opacity=".55"/></g>
<g class="fl loop" style="animation-duration:1.5s"><path d="M16.8 14.5c1 4.1 6.1 6.4 6.1 13.1 0 5-3.1 8.6-6.8 8.6-3.6 0-6.5-3-6.5-7 0-3.3 2-5.7 4-7.4.3 2 1 3.2 2.2 3.9-.3-3.9-.1-7.2 1-11.2z" fill="url(#fm)"/></g>
<g class="fl loop" style="animation-duration:1.1s"><path d="M16.3 25.6c.6 2 3 3.2 3 6.1 0 2.4-1.5 4-3.3 4-1.9 0-3.3-1.5-3.3-3.6 0-1.7 1-2.9 2-3.7.1 1 .5 1.6 1.1 2-.1-1.7 0-3 .5-4.8z" fill="#ecfdf5"/></g>
<path d="M9.6 21.2c-1.4 1.8-2.1 3.6-2 5.6" stroke="#ecfdf5" stroke-width="1.8" stroke-linecap="round" fill="none" opacity=".8"/>
"""


def fetch_public() -> tuple[int, list[list[dict]]]:
    """Repli sans jeton : le calendrier public du profil (même données que sur github.com)."""
    req = urllib.request.Request(f"https://github.com/users/{LOGIN}/contributions", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        html = r.read().decode()
    counts = {}
    for cid, label in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        m = re.match(r"(\d+) contribution", label)
        counts[cid] = int(m.group(1)) if m else 0
    days = []
    for td in re.findall(r"<td[^>]*data-date[^>]*>", html):
        attr = dict(re.findall(r'([\w-]+)="([^"]*)"', td))
        lvl = int(attr.get("data-level", 0))
        days.append({
            "date": attr["data-date"],
            "contributionCount": counts.get(attr.get("id", ""), 0),
            "contributionLevel": [k for k, v in LEVEL.items() if v == lvl][0],
        })
    days.sort(key=lambda d: d["date"])
    # Regroupe par semaine (dimanche → samedi), comme l'API.
    weeks: list[list[dict]] = []
    for d in days:
        if not weeks or date.fromisoformat(d["date"]).isoweekday() == 7:
            weeks.append([])
        weeks[-1].append(d)
    return sum(d["contributionCount"] for d in days), weeks


def fetch() -> tuple[int, list[list[dict]]]:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        print("  GITHUB_TOKEN not set: using the public contributions calendar.")
        return fetch_public()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-readme"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            cal = json.load(r)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    except Exception as e:
        print(f"  GraphQL API failed ({type(e).__name__}): using the public contributions calendar.")
        return fetch_public()
    weeks = [w["contributionDays"] for w in cal["weeks"]]
    return cal["totalContributions"], weeks


def streaks(days: list[dict]) -> tuple[int, int]:
    """Série en cours (aujourd'hui peut encore être vide) et record sur la période."""
    best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    current = 0
    tail = days[:-1] if days and not days[-1]["contributionCount"] else days
    for d in reversed(tail):
        if not d["contributionCount"]:
            break
        current += 1
    return current, best


def render(total: int, weeks: list[list[dict]]) -> Svg:
    days = [d for w in weeks for d in w]
    active = sum(1 for d in days if d["contributionCount"])
    current, best = streaks(days)

    s = Svg(W, 10, "GitHub activity", f"{total} contributions in the last year · {active} active days · current streak {current} days · best {best} days")
    top = s.heading("GitHub activity", "A Lead who still builds the product: working across the whole product is the key to success.", lead_w=780)

    # Chiffres.
    stats = [
        (f"{total:,}", "contributions", "/ 12 months"),
        (f"{active}", "active days", "/ 365 d"),
        (f"{current}", "days in a row" if current != 1 else "day in a row", "current streak"),
        (f"{best}", "days in a row", "12-month best"),
    ]
    sy = top + 30
    sw = (W - 80) / len(stats)
    s.css.append(
        "@keyframes flick{0%,100%{transform:scale(1,1) skewX(0)}20%{transform:scale(.92,1.14) skewX(-6deg)}"
        "45%{transform:scale(1.06,.9) skewX(4.5deg)}70%{transform:scale(.95,1.1) skewX(-3deg)}85%{transform:scale(1.03,.95) skewX(2deg)}}"
        ".fl{transform-box:fill-box;transform-origin:50% 100%;animation:flick 1.8s ease-in-out infinite;}"
    )
    for i, (value, unit, note) in enumerate(stats):
        x = 40 + i * sw
        if i == 2:
            s.add(f'<g transform="translate({x} {sy - 32}) scale(.85)">{FLAME}</g>')
            x += 32
        s.add(s.text(x, sy, value, "serif", 40, WHITE, cls="rise"))
        vx = x + measure(value, "serif", 40) + 8
        s.add(s.text(vx, sy - 4, unit, "sans", 13.5, white(0.75), cls="rise"))
        s.add(s.text(x, sy + 22, note.upper(), "mono", 10.5, white(0.45), tracking=1))

    # Calendrier.
    cell, gap = 11.5, 3
    pitch = cell + gap
    gx = 74
    gy = sy + 72
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    last_m, last_col = -1, -99
    for c, w in enumerate(weeks):
        m = date.fromisoformat(w[0]["date"]).month
        if m != last_m:
            if c - last_col >= 3 and c < len(weeks) - 1:
                s.add(s.text(gx + c * pitch, gy - 10, month_names[m - 1], "mono", 10.5, white(0.45)))
                last_col = c
            last_m = m
    for row, label in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        s.add(s.text(40, gy + row * pitch + cell - 2, label, "mono", 10.5, white(0.45)))

    s.css.append("@keyframes pop{from{opacity:0;transform:scale(.4)}to{opacity:1;transform:none}}"
                 ".d{transform-box:fill-box;transform-origin:center;animation:pop .5s cubic-bezier(.2,.8,.2,1) both;}")
    cells = []
    for c, w in enumerate(weeks):
        cells.append(f'<g style="--c:{c}">')
        for d in w:
            r = date.fromisoformat(d["date"]).isoweekday() % 7  # 0 = dimanche, comme GitHub
            lvl = LEVEL.get(d["contributionLevel"], 0)
            cells.append(
                f'<rect class="d" style="animation-delay:{0.3 + c * 0.018 + r * 0.01:.3f}s" x="{gx + c * pitch:.1f}" y="{gy + r * pitch:.1f}" '
                f'width="{cell}" height="{cell}" rx="2.5" fill="{COLORS[lvl]}"/>'
            )
        cells.append("</g>")
    s.add("".join(cells))

    ly = gy + 7 * pitch + 26
    s.add(s.text(40, ly, f"github.com/{LOGIN} · updated daily", "mono", 10.5, white(0.45)))
    lx = gx + len(weeks) * pitch - gap
    lx -= measure("More", "mono", 10.5)
    s.add(s.text(lx, ly, "More", "mono", 10.5, white(0.45)))
    for lvl in reversed(range(5)):
        lx -= pitch + 2 if lvl == 4 else pitch
        s.add(f'<rect x="{lx:.1f}" y="{ly - cell + 1:.1f}" width="{cell}" height="{cell}" rx="2.5" fill="{COLORS[lvl]}"/>')
    lx -= 6 + measure("Less", "mono", 10.5)
    s.add(s.text(lx, ly, "Less", "mono", 10.5, white(0.45)))

    s.h = ly + 36
    s.card(24)
    return s


def main(out: Path) -> None:
    total, weeks = fetch()
    svg = render(total, weeks)
    out.mkdir(exist_ok=True)
    data = svg.render()
    (out / "activity.svg").write_text(data, encoding="utf-8")
    print(f"  activity.svg  {len(data) / 1024:.1f} KB  ({total} contributions)")
