"""
Petit kit SVG pour le README : polices embarquées (sous-ensemble WOFF2 en base64),
mesure du texte pour la mise en page, et palette reprise du portfolio
(www.antoine-gasser.fr) : neutral-950, Instrument Serif, Geist, indigo-200, émeraude.

GitHub affiche les SVG du README dans une balise <img> : pas de script, pas de
ressource externe. Tout (polices, images) doit donc être embarqué dans le fichier,
et les animations passent par CSS.
"""

from __future__ import annotations

import base64
import io
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"

# ── Palette (Tailwind, comme sur le portfolio) ──────────────────────────
BG = "#0a0a0a"  # neutral-950
WHITE = "#ffffff"
INDIGO_200 = "#c7d2fe"
INDIGO_300 = "#a5b4fc"
INDIGO_500 = "#6366f1"
EMERALD_300 = "#6ee7b7"
EMERALD_400 = "#34d399"
EMERALD_500 = "#10b981"
EMERALD_600 = "#059669"
EMERALD_800 = "#065f46"


def white(a: float) -> str:
    return f"rgba(255,255,255,{a})"


# ── Polices ─────────────────────────────────────────────────────────────
FONT_FILES = {
    "serif": ("Instrument Serif", "InstrumentSerif-Regular.woff2", "normal", "400"),
    "serif-i": ("Instrument Serif", "InstrumentSerif-Italic.woff2", "italic", "400"),
    "sans": ("Geist", "Geist-Variable.woff2", "normal", "100 900"),
    "mono": ("Geist Mono", "GeistMono-Variable.woff2", "normal", "100 900"),
}
FAMILY_CSS = {
    "serif": "'Instrument Serif', Georgia, serif",
    "serif-i": "'Instrument Serif', Georgia, serif",
    "sans": "'Geist', system-ui, sans-serif",
    "mono": "'Geist Mono', ui-monospace, monospace",
}


class Font:
    def __init__(self, path: Path):
        self.path = path
        self.tt = TTFont(path)
        self.cmap = self.tt.getBestCmap()
        self.hmtx = self.tt["hmtx"]
        self.upm = self.tt["head"].unitsPerEm

    def width(self, text: str, size: float, tracking: float = 0.0) -> float:
        units = 0
        for ch in text:
            g = self.cmap.get(ord(ch))
            if g is None:
                g = self.cmap.get(ord("?"))
            units += self.hmtx[g][0]
        return units * size / self.upm + tracking * len(text)


_FONTS: dict[str, Font] = {}


def font(key: str) -> Font:
    if key not in _FONTS:
        _FONTS[key] = Font(SRC / "fonts" / FONT_FILES[key][1])
    return _FONTS[key]


def measure(text: str, key: str, size: float, tracking: float = 0.0) -> float:
    return font(key).width(text, size, tracking)


def wrap(text: str, key: str, size: float, max_w: float) -> list[str]:
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if cur and measure(trial, key, size) > max_w:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def ellipsize(text: str, key: str, size: float, max_w: float) -> str:
    if measure(text, key, size) <= max_w:
        return text
    while text and measure(text + "…", key, size) > max_w:
        text = text[:-1].rstrip()
    return text + "…"


def _subset_b64(key: str, chars: set[str]) -> str:
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga", "calt", "tnum", "lnum"]
    opts.hinting = False
    opts.desubroutinize = True
    opts.name_IDs = [1, 2]
    opts.notdef_outline = True
    tt = TTFont(SRC / "fonts" / FONT_FILES[key][1])
    sub = subset.Subsetter(opts)
    sub.populate(text="".join(sorted(chars)) + " ")
    sub.subset(tt)
    buf = io.BytesIO()
    tt.flavor = "woff2"
    tt.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


def data_uri(path: Path, mime: str | None = None) -> str:
    mime = mime or {".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg"}[path.suffix]
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


def img(name: str) -> Path:
    return SRC / "img" / name


# ── Document SVG ────────────────────────────────────────────────────────
class Svg:
    def __init__(self, w: float, h: float, title: str, desc: str = ""):
        self.w, self.h = w, h
        self.title, self.desc = title, desc
        self.used: dict[str, set[str]] = defaultdict(set)
        self.css: list[str] = []
        self.defs: list[str] = []
        self.body: list[str] = []
        self._ids = 0

    def uid(self, prefix: str = "i") -> str:
        self._ids += 1
        return f"{prefix}{self._ids}"

    # Texte : enregistre les glyphes utilisés pour le sous-ensemble de police.
    def text(
        self,
        x: float,
        y: float,
        s: str,
        key: str = "sans",
        size: float = 16,
        fill: str = WHITE,
        weight: int | None = None,
        anchor: str | None = None,
        tracking: float = 0.0,
        cls: str | None = None,
        style: str | None = None,
        extra: str = "",
    ) -> str:
        self.used[key].update(s)
        attrs = [f'x="{x:.2f}"', f'y="{y:.2f}"', f'class="f-{key}{" " + cls if cls else ""}"', f'font-size="{size}"', f'fill="{fill}"']
        if weight:
            attrs.append(f'font-weight="{weight}"')
        if anchor:
            attrs.append(f'text-anchor="{anchor}"')
        if tracking:
            attrs.append(f'letter-spacing="{tracking}"')
        if style:
            attrs.append(f'style="{style}"')
        if extra:
            attrs.append(extra)
        return f"<text {' '.join(attrs)}>{escape(s)}</text>"

    def add(self, *parts: str) -> None:
        self.body.extend(parts)

    def card(self, r: float = 20) -> None:
        """Fond de carte sombre, bordure fine white/10, comme les blocs du site."""
        self.body.insert(
            0,
            f'<rect x="0.5" y="0.5" width="{self.w - 1}" height="{self.h - 1}" rx="{r}" fill="{BG}" stroke="{white(0.1)}"/>',
        )

    def heading(self, title: str, lead: str | None = None, x: float = 40, y: float = 66, lead_w: float = 640) -> float:
        """Titre de section en Instrument Serif + chapô. Renvoie le y sous le bloc."""
        self.add(self.text(x, y, title, "serif", 38, WHITE, cls="rise"))
        if not lead:
            return y + 28
        ly = y + 34
        for line in wrap(lead, "sans", 15, lead_w):
            self.add(self.text(x, ly, line, "sans", 15, white(0.62), cls="rise", style="animation-delay:.08s"))
            ly += 24
        return ly + 4

    def render(self) -> str:
        faces = []
        for key, chars in self.used.items():
            fam, _, style, weight = FONT_FILES[key]
            b64 = _subset_b64(key, chars)
            faces.append(
                f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{weight};"
                f"src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
            )
        classes = [f".f-{k}{{font-family:{FAMILY_CSS[k]};{'font-style:italic;' if k == 'serif-i' else ''}}}" for k in FAMILY_CSS]
        base = [
            "text{font-kerning:normal;text-rendering:geometricPrecision;}",
            "@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}",
            ".rise{animation:rise .7s cubic-bezier(.2,.7,.2,1) both;}",
            "@keyframes ping{0%{transform:scale(1);opacity:.75}70%,100%{transform:scale(3);opacity:0}}",
            ".ping{transform-box:fill-box;transform-origin:center;animation:ping 2.4s cubic-bezier(0,0,.2,1) infinite;}",
        ]
        # Moins d'animations : les apparitions sautent à leur état final (compteurs compris),
        # les boucles s'arrêtent sur leur état de repos.
        reduced = (
            "@media (prefers-reduced-motion:reduce){"
            "*{animation-duration:.001s!important;animation-delay:0s!important;animation-iteration-count:1!important}"
            ".loop,.ping{animation:none!important}}"
        )
        style = "\n".join(faces + classes + base + self.css + [reduced])
        desc = f"<desc>{escape(self.desc)}</desc>" if self.desc else ""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{escape(self.title)}">'
            f"<title>{escape(self.title)}</title>{desc}"
            f"<style>{style}</style>"
            f"<defs>{''.join(self.defs)}</defs>"
            + "".join(self.body)
            + "</svg>\n"
        )


# ── Petits éléments récurrents ──────────────────────────────────────────
def live_dot(s: Svg, x: float, y: float, r: float = 4, color: str = EMERALD_400, ping: bool = True) -> str:
    """Pastille « en ligne » avec onde, comme sur le site."""
    ring = f'<circle class="ping" cx="{x}" cy="{y}" r="{r}" fill="{color}"/>' if ping else ""
    return f'{ring}<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'


def chip(s: Svg, x: float, y: float, label: str, size: float = 11.5, pad_x: float = 8, h: float = 22,
         fill: str = white(0.06), color: str = white(0.72), key: str = "mono", cls: str = "", style: str = "") -> float:
    """Étiquette mono sur fond white/6 (compétences, stack). Renvoie la largeur."""
    w = measure(label, key, size) + pad_x * 2
    attrs = f' class="{cls}"' if cls else ""
    attrs += f' style="{style}"' if style else ""
    s.add(
        f"<g{attrs}>"
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h}" rx="6" fill="{fill}"/>'
        + s.text(x + pad_x, y + h / 2 + size * 0.36, label, key, size, color)
        + "</g>"
    )
    return w
