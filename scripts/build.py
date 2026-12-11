"""
Génère les SVG du README de profil (dossier assets/).

    python scripts/build.py              # toutes les sections statiques
    python scripts/build.py activity     # carte d'activité GitHub (GITHUB_TOKEN requis)

Le contenu se modifie dans scripts/content.py.
"""

from __future__ import annotations

import sys
from pathlib import Path

import content as C
from svgkit import (
    BG, EMERALD_300, EMERALD_400, INDIGO_200, INDIGO_500, WHITE,
    Svg, chip, data_uri, ellipsize, img, live_dot, measure, white, wrap,
)

OUT = Path(__file__).resolve().parent.parent / "assets"
W = 900  # largeur de référence (le README GitHub fait ~830 px de large)


def save(name: str, svg: Svg) -> None:
    OUT.mkdir(exist_ok=True)
    data = svg.render()
    (OUT / name).write_text(data, encoding="utf-8")
    print(f"  {name:<26} {len(data) / 1024:6.1f} KB")


# Icônes Lucide (grille 24, trait 2), comme sur le site.
MAP_PIN = '<path d="M20 10c0 4.993-5.539 10.193-7.399 11.799a1 1 0 0 1-1.202 0C9.539 20.193 4 14.993 4 10a8 8 0 0 1 16 0"/><circle cx="12" cy="10" r="3"/>'
FILE_DOWN = '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M12 18v-6"/><path d="m9 15 3 3 3-3"/>'
ARROW_UR = '<path d="M7 7h10v10"/><path d="M7 17 17 7"/>'
MAIL = '<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>'


def icon(paths: str, x: float, y: float, size: float, color: str) -> str:
    k = size / 24
    return (
        f'<g transform="translate({x:.2f} {y:.2f}) scale({k:.4f})" fill="none" stroke="{color}" '
        f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{paths}</g>'
    )


# ── Hero ────────────────────────────────────────────────────────────────
def hero() -> None:
    H = 420
    s = Svg(W, H, f"{C.NAME} · {C.ROLE}", C.INTRO)
    s.card(24)
    x = 48

    # Halo indigo derrière la photo, comme sur le site.
    s.defs.append(
        f'<radialGradient id="glow" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="{INDIGO_500}" stop-opacity=".42"/>'
        f'<stop offset=".55" stop-color="{INDIGO_500}" stop-opacity=".12"/>'
        f'<stop offset="1" stop-color="{INDIGO_500}" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="cardclip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="23"/></clipPath>'
    )
    px, py, ps = 636, 102, 216
    s.add(f'<g clip-path="url(#cardclip)"><circle cx="{px + ps / 2}" cy="{py + ps / 2}" r="250" fill="url(#glow)"/></g>')

    # Photo en relief : décor fixe, sujet qui bouge un peu (deux plans du site).
    s.defs.append(
        f'<clipPath id="photo"><rect x="{px}" y="{py}" width="{ps}" height="{ps}" rx="22"/></clipPath>'
        '<filter id="soft" x="-10%" y="-10%" width="120%" height="130%">'
        '<feDropShadow dx="0" dy="5" stdDeviation="6" flood-color="#000" flood-opacity=".22"/></filter>'
    )
    s.css.append(
        "@keyframes float{0%,100%{transform:translate(0,0)}35%{transform:translate(5px,3px)}70%{transform:translate(2px,6px)}}"
        ".perso{animation:float 7s ease-in-out infinite;}"
        "@keyframes tilt{0%,100%{transform:rotate(0)}50%{transform:rotate(-1.2deg)}}"
        f".frame{{transform-origin:{px + ps / 2}px {py + ps / 2}px;animation:tilt 9s ease-in-out infinite;}}"
    )
    s.add(
        f'<g class="frame loop"><g clip-path="url(#photo)">'
        f'<image href="{data_uri(img("profile-fond.webp"))}" x="{px}" y="{py}" width="{ps}" height="{ps}"/>'
        f'<g class="perso loop"><image href="{data_uri(img("profile-perso.webp"))}" x="{px - 4}" y="{py - 2}" '
        f'width="{ps + 8}" height="{ps + 8}" filter="url(#soft)"/></g></g>'
        f'<rect x="{px + .5}" y="{py + .5}" width="{ps - 1}" height="{ps - 1}" rx="21.5" fill="none" stroke="{white(0.14)}"/></g>'
    )

    s.add(s.text(x, 126, C.NAME, "serif", 76, WHITE, tracking=-1, cls="rise"))
    s.add(s.text(x, 168, C.ROLE, "sans", 22, INDIGO_200, cls="rise", style="animation-delay:.08s"))

    # Phrase qui change (le « gooey text » du site), en fondu enchaîné.
    n, step = len(C.PHRASES), 2.6
    total = n * step
    a, b, c = 0.35 / total * 100, (step - 0.35) / total * 100, step / total * 100
    s.css.append(
        f"@keyframes cycle{{0%{{opacity:0;transform:translateY(8px)}}{a:.2f}%{{opacity:1;transform:none}}"
        f"{b:.2f}%{{opacity:1;transform:none}}{c:.2f}%,100%{{opacity:0;transform:translateY(-8px)}}}}"
        f".ph{{opacity:0;animation:cycle {total}s cubic-bezier(.4,0,.2,1) infinite;}}"
        "@media (prefers-reduced-motion:reduce){.ph0{opacity:1}}"
    )
    for i, p in enumerate(C.PHRASES):
        s.add(s.text(x, 212, p, "serif", 30, white(0.92), cls=f"ph loop ph{i}", style=f"animation-delay:{i * step}s"))

    y = 258
    for line in wrap(C.INTRO, "sans", 15.5, 566):
        s.add(s.text(x, y, line, "sans", 15.5, white(0.7), cls="rise", style="animation-delay:.16s"))
        y += 25

    # Disponibilité + localisation.
    y += 16
    s.add(f'<g class="rise" style="animation-delay:.24s">')
    s.add(f'<rect x="{x}" y="{y - 8}" width="12" height="8" rx="4" fill="{EMERALD_400}"/>')
    s.add(f'<rect class="ping" x="{x}" y="{y - 8}" width="12" height="8" rx="4" fill="{EMERALD_400}"/>')
    s.add(s.text(x + 20, y, C.AVAILABILITY, "sans", 14.5, EMERALD_300))
    lx = x + 20 + measure(C.AVAILABILITY, "sans", 14.5) + 22
    s.add(icon(MAP_PIN, lx, y - 12, 15, white(0.7)))
    s.add(s.text(lx + 21, y, C.LOCATION, "sans", 14.5, white(0.7)))
    s.add("</g>")
    save("hero.svg", s)


# ── Boutons (pilules du site) ───────────────────────────────────────────
def button(name: str, label: str, primary: bool = False, ico: str | None = None, ico_right: bool = False) -> None:
    size, h, pad, isz = 15, 46, 22, 17
    iw = isz + 8 if ico else 0
    tw = measure(label, "sans", size)
    w = tw + pad * 2 + iw + 2
    s = Svg(round(w), h, label)
    fill, stroke, color = (WHITE, WHITE, "#171717") if primary else (BG, white(0.22), WHITE)
    s.add(f'<rect x="1" y="1" width="{w - 2:.2f}" height="{h - 2}" rx="{(h - 2) / 2}" fill="{fill}" stroke="{stroke}"/>')
    tx = pad if ico_right else pad + iw
    if ico:
        s.add(icon(ico, pad + tw + 8 if ico_right else pad, (h - isz) / 2, isz, color))
    s.add(s.text(tx, h / 2 + size * 0.36, label, "sans", size, color, weight=500))
    save(name, s)


# ── Chiffres clés (compteur rotatif) ────────────────────────────────────
def figures() -> None:
    H, n = 124, len(C.KEY_FIGURES)
    cw = W / n
    s = Svg(W, H, "Key figures", " · ".join(f"{v} {l}" for v, l in C.KEY_FIGURES))
    s.card(18)
    for i in range(1, n):
        s.add(f'<line x1="{i * cw:.2f}" y1="1" x2="{i * cw:.2f}" y2="{H - 1}" stroke="{white(0.1)}"/>')

    size, lh, base = 42, 56, 62
    s.css.append(".odo{animation-duration:1.7s;animation-timing-function:cubic-bezier(.2,.8,.2,1);animation-fill-mode:both;}")
    col = 0
    for i, (value, label) in enumerate(C.KEY_FIGURES):
        x0 = i * cw + 22
        cid = s.uid("c")
        s.defs.append(f'<clipPath id="{cid}"><rect x="{i * cw}" y="{base - 40}" width="{cw}" height="52"/></clipPath>')
        x = x0
        for ch in value:
            cw_ch = measure(ch, "serif", size)
            if ch.isdigit():
                d = int(ch)
                kf = s.uid("k")
                s.css.append(f"@keyframes {kf}{{from{{transform:translateY(0)}}to{{transform:translateY({-(10 + d) * lh}px)}}}}")
                rows = "".join(
                    s.text(x + cw_ch / 2, base + r * lh, str(r % 10), "serif", size, WHITE, anchor="middle")
                    for r in range(11 + d)
                )
                delay = 0.25 + i * 0.12 + col * 0.06
                s.add(f'<g clip-path="url(#{cid})"><g class="odo" style="animation-name:{kf};animation-delay:{delay:.2f}s">{rows}</g></g>')
                col += 1
            else:
                s.add(s.text(x, base, ch, "serif", size, WHITE))
            x += cw_ch
        ly = 90
        for line in wrap(label, "sans", 12.5, cw - 40):
            s.add(s.text(x0, ly, line, "sans", 12.5, white(0.6)))
            ly += 17
    save("figures.svg", s)


# ── Bandeau « What I've built » ─────────────────────────────────────────
def built() -> None:
    H = 386
    s = Svg(W, H, "What I’ve built", "Platforms I worked on and products I launched: " + ", ".join(b[1] for b in C.BUILT))
    s.card(24)
    top = s.heading("What I’ve built", "Platforms I worked on as a freelancer and products I founded and launched.")

    cw, gap = 300, 22
    ih = cw * 646 / 1200
    y0 = top + 14
    cards = []
    for k, (key, name, kind, metric) in enumerate(C.BUILT):
        x = k * (cw + gap)
        cid = s.uid("m")
        s.defs.append(f'<clipPath id="{cid}"><rect x="{x}" y="{y0}" width="{cw}" height="{ih:.2f}" rx="12"/></clipPath>')
        s.defs.append(f'<image id="im-{key}" href="{data_uri(img(key + ".webp"))}" width="{cw}" height="{ih:.2f}" preserveAspectRatio="xMidYMid slice"/>')
        kind_color = EMERALD_300 if kind == "FOUNDER" else white(0.5)
        kind_w = measure(kind, "mono", 10, 1) + 16
        cards.append(
            f'<g clip-path="url(#{cid})"><use href="#im-{key}" x="{x}" y="{y0}"/></g>'
            f'<rect x="{x + .5}" y="{y0 + .5}" width="{cw - 1}" height="{ih - 1:.2f}" rx="11.5" fill="none" stroke="{white(0.12)}"/>'
            + s.text(x, y0 + ih + 32, name, "serif", 24, WHITE)
            + f'<rect x="{x + cw - kind_w}" y="{y0 + ih + 16}" width="{kind_w}" height="20" rx="10" fill="none" stroke="{white(0.2)}"/>'
            + s.text(x + cw - kind_w / 2, y0 + ih + 30, kind, "mono", 10, kind_color, anchor="middle", tracking=1)
            + s.text(x, y0 + ih + 54, ellipsize(metric, "sans", 13, cw), "sans", 13, white(0.62))
        )
    span = len(C.BUILT) * (cw + gap)
    s.defs.append(f'<g id="strip">{"".join(cards)}</g>')
    # Fondu sur les bords, comme une bande défilante.
    s.defs.append(
        '<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset=".06" stop-color="#fff"/><stop offset=".94" stop-color="#fff"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<mask id="edges"><rect x="0" y="0" width="{W}" height="{H}" fill="url(#fade)"/></mask>'
    )
    s.css.append(
        f"@keyframes marquee{{from{{transform:translateX(0)}}to{{transform:translateX(-{span}px)}}}}"
        ".track{animation:marquee 46s linear infinite;}"
    )
    s.add(
        f'<g mask="url(#edges)"><g transform="translate(40 0)"><g class="track loop">'
        f'<use href="#strip"/><use href="#strip" x="{span}"/></g></g></g>'
    )
    save("built.svg", s)


# ── Produits fondés (une carte cliquable par produit) ───────────────────
def product(p: dict) -> None:
    PW, PH = 440, 340
    s = Svg(PW, PH, f"{p['name']}: {p['metric']}", p["tagline"])
    s.card(22)
    x = 30
    label = f"FOUNDED · {p['period'].upper()}"
    s.add(s.text(x, 44, label, "mono", 11, white(0.5), tracking=1.2))
    # Pastille « Live ».
    lw = measure("LIVE", "mono", 11, 1.2) + 34
    lx = PW - x - lw
    s.add(f'<rect x="{lx}" y="28" width="{lw}" height="24" rx="12" fill="rgba(52,211,153,.08)" stroke="rgba(52,211,153,.3)"/>')
    s.add(live_dot(s, lx + 14, 40, 3.5))
    s.add(s.text(lx + 24, 44, "LIVE", "mono", 11, EMERALD_300, tracking=1.2))

    s.add(s.text(x, 104, p["name"], "serif", 50, WHITE, tracking=-0.5, cls="rise"))
    y = 136
    for line in wrap(p["metric"], "sans", 16, PW - 2 * x):
        s.add(s.text(x, y, line, "sans", 16, INDIGO_200, cls="rise", style="animation-delay:.08s"))
        y += 23
    y += 6
    for line in wrap(p["tagline"], "sans", 13.5, PW - 2 * x):
        s.add(s.text(x, y, line, "sans", 13.5, white(0.62), cls="rise", style="animation-delay:.14s"))
        y += 21

    cx, cy = x, PH - 98
    for t in p["stack"]:
        cx += chip(s, cx, cy, t, 11) + 6
    # Pied de carte : le lien vers le produit.
    s.add(f'<line x1="0" y1="{PH - 56}" x2="{PW}" y2="{PH - 56}" stroke="{white(0.1)}"/>')
    s.add(s.text(x, PH - 23, p["host"], "mono", 13, white(0.85)))
    visit = "Visit"
    vw = measure(visit, "sans", 13.5)
    s.add(s.text(PW - x - 20 - vw, PH - 23, visit, "sans", 13.5, white(0.85)))
    s.add(icon(ARROW_UR, PW - x - 15, PH - 35, 15, white(0.85)))
    save(f"product-{p['id']}.svg", s)


# ── Expériences ─────────────────────────────────────────────────────────
def experience() -> None:
    row, n = 96, len(C.EXPERIENCE)
    top_pad = 112
    H = top_pad + n * row + 70
    s = Svg(W, H, "Experience", " · ".join(f"{e[1]} ({e[0]}): {e[4]}" for e in C.EXPERIENCE))
    s.card(24)
    s.heading("Experience", "B2B platforms, iGaming, AI, legal-tech and NGOs.")
    lx, cx = 40, 230
    for i, (period, company, contract, current, role, metric, stack) in enumerate(C.EXPERIENCE):
        y = top_pad + i * row
        d = 0.15 + i * 0.07
        s.add(f'<g class="rise" style="animation-delay:{d:.2f}s">')
        s.add(f'<line x1="{lx}" y1="{y}" x2="{W - lx}" y2="{y}" stroke="{white(0.1)}"/>')
        s.add(s.text(lx, y + 36, period, "mono", 12, white(0.55)))
        s.add(s.text(cx, y + 38, company, "serif", 28, WHITE))
        tx = cx + measure(company, "serif", 28) + 14
        if current:
            s.add(live_dot(s, tx + 5, y + 32, 4))
            s.add(s.text(tx + 15, y + 36, "CURRENT", "mono", 10.5, EMERALD_300, tracking=1))
            tx += 15 + measure("CURRENT", "mono", 10.5, 1) + 14
        s.add(s.text(tx, y + 36, contract, "mono", 10.5, white(0.45), tracking=1))
        s.add(s.text(cx, y + 63, role, "sans", 15, INDIGO_200))
        s.add(s.text(cx, y + 84, metric, "sans", 13.5, white(0.62)))
        # Stack principale, alignée à droite.
        sx = W - lx
        for t in reversed(stack):
            w = measure(t, "mono", 11) + 16
            sx -= w
            chip(s, sx, y + 20, t, 11)
            sx -= 6
        s.add("</g>")
    y = top_pad + n * row
    s.add(f'<line x1="{lx}" y1="{y}" x2="{W - lx}" y2="{y}" stroke="{white(0.1)}"/>')
    s.add(s.text(lx, y + 38, C.EARLIER, "sans", 13.5, white(0.5), cls="rise", style=f"animation-delay:{0.15 + n * 0.07:.2f}s"))
    save("experience.svg", s)


# ── Méthode : pipeline qui passe au vert, en boucle ─────────────────────
def method() -> None:
    n = len(C.METHOD)
    gx, gw = 40, W - 80
    cw = gw / n
    s = Svg(W, 10, "How I work", C.METHOD_INTRO + " " + " ".join(f"{t}: {b}" for t, b in C.METHOD) + " " + C.METHOD_OUTRO)
    top = s.heading("How I work", C.METHOD_INTRO, lead_w=760)
    gy = top + 16
    bodies = [wrap(b, "sans", 13.5, cw - 40) for _, b in C.METHOD]
    gh = 96 + max(len(b) for b in bodies) * 21
    H = gy + gh + 92
    s.h = H
    s.card(24)

    # Une boucle de 10 s : chaque étape se valide, puis la conclusion arrive.
    T, STEP = 10.0, 0.5
    pct = lambda t: f"{t / T * 100:.2f}%"
    out_at = n * STEP + 0.6
    s.css.append(
        f"@keyframes outro{{0%,{pct(out_at)}{{opacity:0;transform:translateY(6px)}}{pct(out_at + .6)},{pct(T - .6)}{{opacity:1;transform:none}}100%{{opacity:0}}}}"
        f".outro{{animation:outro {T}s cubic-bezier(.2,.8,.2,1) infinite;}}"
        ".bar{transform-box:fill-box;transform-origin:left center;}"
    )
    s.add(f'<rect x="{gx + .5}" y="{gy + .5}" width="{gw - 1}" height="{gh - 1}" rx="16" fill="none" stroke="{white(0.1)}"/>')
    s.defs.append(f'<clipPath id="grid"><rect x="{gx}" y="{gy}" width="{gw}" height="{gh}" rx="16"/></clipPath>')
    for i, ((title, _), body) in enumerate(zip(C.METHOD, bodies)):
        x = gx + i * cw
        t0 = 0.4 + i * STEP
        bar, chk = s.uid("b"), s.uid("k")
        s.css.append(
            f"@keyframes {bar}{{0%,{pct(t0)}{{transform:scaleX(0)}}{pct(t0 + .5)},{pct(T - .6)}{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}"
            f"@keyframes {chk}{{0%,{pct(t0 + .4)}{{stroke-dashoffset:1}}{pct(t0 + .75)},{pct(T - .6)}{{stroke-dashoffset:0}}100%{{stroke-dashoffset:1}}}}"
            f".{bar}{{animation:{bar} {T}s cubic-bezier(.4,0,.2,1) infinite;}}"
            f".{chk}{{stroke-dasharray:1;animation:{chk} {T}s ease-out infinite;}}"
        )
        if i:
            s.add(f'<line x1="{x}" y1="{gy}" x2="{x}" y2="{gy + gh}" stroke="{white(0.1)}"/>')
        s.add(f'<g clip-path="url(#grid)"><rect class="bar loop {bar}" x="{x}" y="{gy}" width="{cw}" height="2.5" fill="{EMERALD_400}" fill-opacity=".85"/></g>')
        s.add(s.text(x + 20, gy + 36, f"{i + 1:02d}", "mono", 12, EMERALD_300))
        s.add(
            f'<g transform="translate({x + 44} {gy + 24}) scale(.9)"><path class="loop {chk}" pathLength="1" d="M3 8.5 6.5 12 13 4.5" '
            f'fill="none" stroke="{EMERALD_300}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g>'
        )
        s.add(s.text(x + 20, gy + 72, title, "serif", 22, WHITE))
        by = gy + 98
        for line in body:
            s.add(s.text(x + 20, by, line, "sans", 13.5, white(0.65)))
            by += 21

    oy = gy + gh + 40
    s.add(f'<g class="outro loop">')
    s.add(s.text(gx, oy, C.METHOD_OUTRO, "sans", 15, white(0.78)))
    status = "all checks passed"
    sw = measure(status, "mono", 12)
    s.add(
        f'<g transform="translate({W - gx - sw - 22} {oy - 13})" fill="none" stroke="{EMERALD_400}" stroke-width="2.2" '
        f'stroke-linecap="round" stroke-linejoin="round"><circle cx="8" cy="8" r="7.5" stroke-width="1.5"/><path d="M4.8 8.3 7 10.5 11.2 5.8"/></g>'
    )
    s.add(s.text(W - gx - sw, oy, status, "mono", 12, EMERALD_300))
    s.add("</g>")
    save("method.svg", s)


# ── Ressources de la méthode (une carte cliquable par lien) ─────────────
def method_resources() -> None:
    PW, x = 300, 24
    tw = PW - 2 * x
    # Même hauteur pour les trois cartes, posées côte à côte dans le README.
    blocks = [
        (wrap(r["title"], "serif", 23, tw), wrap(r["source"], "sans", 13, tw), wrap(r["why"], "sans", 13.5, tw))
        for r in C.METHOD_RESOURCES
    ]
    PH = max(74 + len(t) * 27 + len(src) * 19 + 14 + len(why) * 21 for t, src, why in blocks) + 22
    for r, (title, source, why) in zip(C.METHOD_RESOURCES, blocks):
        s = Svg(PW, PH, f"{r['title']} ({r['source']})", r["why"])
        s.card(18)
        s.add(s.text(x, 38, r["kind"].upper(), "mono", 10.5, white(0.5), tracking=1.2))
        s.add(icon(ARROW_UR, PW - x - 16, 25, 16, white(0.55)))
        y = 80
        for line in title:
            s.add(s.text(x, y, line, "serif", 23, WHITE, cls="rise"))
            y += 27
        y -= 4
        for line in source:
            s.add(s.text(x, y, line, "sans", 13, white(0.5), cls="rise", style="animation-delay:.06s"))
            y += 19
        y += 14
        for line in why:
            s.add(s.text(x, y, line, "sans", 13.5, white(0.68), cls="rise", style="animation-delay:.12s"))
            y += 21
        save(f"method-{r['id']}.svg", s)


# ── Compétences ─────────────────────────────────────────────────────────
def skills() -> None:
    cols = 2
    gx, gw = 40, W - 80
    cw = gw / cols
    s = Svg(W, 10, "Skills", " · ".join(f"{g}: {', '.join(items)}" for g, items in C.SKILLS))
    top = s.heading("Skills")
    gy = top + 18

    # Mise en page des étiquettes par cellule, puis hauteur de chaque rangée.
    layouts = []
    for group, items in C.SKILLS:
        pos, x, y = [], 0.0, 0.0
        for it in items:
            w = measure(it, "mono", 11.5) + 16
            if x and x + w > cw - 40:
                x, y = 0.0, y + 30
            pos.append((it, x, y))
            x += w + 6
        layouts.append((group, pos, y + 22))
    rows = [layouts[i:i + cols] for i in range(0, len(layouts), cols)]
    row_h = [max(64 + l[2] + 24 for l in r) for r in rows]
    gh = sum(row_h)
    H = gy + gh + 120
    s.h = H
    s.card(24)
    s.add(f'<rect x="{gx + .5}" y="{gy + .5}" width="{gw - 1}" height="{gh - 1}" rx="16" fill="none" stroke="{white(0.1)}"/>')
    for c in range(1, cols):
        s.add(f'<line x1="{gx + c * cw}" y1="{gy}" x2="{gx + c * cw}" y2="{gy + gh}" stroke="{white(0.1)}"/>')
    ry = gy
    k = 0
    for r, (cells, rh) in enumerate(zip(rows, row_h)):
        if r:
            s.add(f'<line x1="{gx}" y1="{ry}" x2="{gx + gw}" y2="{ry}" stroke="{white(0.1)}"/>')
        for c, (group, pos, _) in enumerate(cells):
            x = gx + c * cw + 20
            s.add(s.text(x, ry + 38, group, "serif", 21, WHITE))
            for it, dx, dy in pos:
                chip(s, x + dx, ry + 54 + dy, it, 11.5, cls="rise", style=f"animation-delay:{0.2 + k * 0.025:.3f}s")
                k += 1
        ry += rh

    y = gy + gh + 46
    s.add(s.text(gx, y, "Languages", "serif", 20, WHITE))
    lx = gx + measure("Languages", "serif", 20) + 24
    for lang in C.LANGUAGES:
        s.add(s.text(lx, y, lang, "sans", 14.5, white(0.7)))
        lx += measure(lang, "sans", 14.5) + 26
    y += 34
    s.add(s.text(gx, y, "Education", "serif", 20, WHITE))
    s.add(s.text(gx + measure("Education", "serif", 20) + 24, y, C.EDUCATION, "sans", 14.5, white(0.7)))
    save("skills.svg", s)


# ── Contact ─────────────────────────────────────────────────────────────
def contact() -> None:
    H = 236
    s = Svg(W, H, C.CONTACT_TITLE, C.CONTACT_LEAD)
    s.card(24)
    s.defs.append(
        f'<radialGradient id="g2" cx="88%" cy="-10%" r="95%"><stop offset="0" stop-color="{INDIGO_500}" stop-opacity=".2"/><stop offset=".45" stop-color="{INDIGO_500}" stop-opacity=".06"/>'
        f'<stop offset="1" stop-color="{INDIGO_500}" stop-opacity="0"/></radialGradient>'
    )
    s.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="23" fill="url(#g2)"/>')
    y = 82
    for line in wrap(C.CONTACT_TITLE, "serif", 50, 760):
        s.add(s.text(48, y, line, "serif", 50, WHITE, tracking=-0.5, cls="rise"))
        y += 54
    y += 12
    s.add(f'<rect x="48" y="{y - 8}" width="12" height="8" rx="4" fill="{EMERALD_400}"/>')
    s.add(f'<rect class="ping" x="48" y="{y - 8}" width="12" height="8" rx="4" fill="{EMERALD_400}"/>')
    s.add(s.text(68, y, C.AVAILABILITY, "sans", 15, EMERALD_300))
    s.add(s.text(48, y + 28, C.CONTACT_LEAD, "sans", 15, white(0.65)))
    save("contact.svg", s)


def build_static() -> None:
    print("Building static assets:")
    hero()
    button("btn-contact.svg", "Get in touch", primary=True)
    button("btn-cv.svg", "CV (PDF, French)", ico=FILE_DOWN)
    button("btn-linkedin.svg", "LinkedIn")
    button("btn-website.svg", "antoine-gasser.fr", ico=ARROW_UR, ico_right=True)
    figures()
    built()
    for p in C.PRODUCTS:
        product(p)
    experience()
    method()
    method_resources()
    skills()
    contact()


if __name__ == "__main__":
    if sys.argv[1:] == ["activity"]:
        import activity

        activity.main(OUT)
    else:
        build_static()
