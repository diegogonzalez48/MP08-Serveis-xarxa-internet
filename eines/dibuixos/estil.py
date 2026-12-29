"""Peces comunes dels dibuixos: colors, icones, fletxes i textos.

Només biblioteca estàndard. Cada dibuix és un SVG sense scripts, fonts ni
enllaços externs. El fons és clar i fix perquè es llegeixi igual amb el web
en mode clar o fosc.
"""
from html import escape

W = 800
TINTA, SUAU, FONS, VORA = "#17313a", "#48606a", "#ffffff", "#c3d0d4"
TEAL, TEAL_C = "#00695c", "#e0f2f0"
BLAU, BLAU_C = "#0b57a4", "#e3eefa"
TARONJA, TARONJA_C = "#a34700", "#fdeedd"
LILA, LILA_C = "#6a3d9a", "#f0e8f8"
VERMELL, VERMELL_C = "#b3261e", "#fbe9e7"
GRIS_C = "#f1f5f6"
SANS = "'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"
MONO = "Consolas, 'DejaVu Sans Mono', Menlo, monospace"


class Dibuix:
    def __init__(self, nom, alt, titol, descripcio):
        self.nom, self.alt, self.titol, self.desc, self.p = nom, alt, titol, descripcio, []

    def _(self, s):
        self.p.append(s)

    def text(self, x, y, s, mida=15, color=TINTA, anc="middle", pes=400, mono=False):
        f = f' font-family="{MONO}"' if mono else ""
        self._(f'<text x="{x}" y="{y}" font-size="{mida}" fill="{color}" '
               f'text-anchor="{anc}" font-weight="{pes}"{f}>{escape(s)}</text>')

    def caixa(self, x, y, w, h, fons=FONS, vora=VORA, r=10, gruix=1.5, ratlla=""):
        d = f' stroke-dasharray="{ratlla}"' if ratlla else ""
        self._(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fons}" '
               f'stroke="{vora}" stroke-width="{gruix}"{d}/>')

    def linia(self, punts, color=TINTA, gruix=2.5, ratlla="", fletxa=False, doble=False):
        d = f' stroke-dasharray="{ratlla}"' if ratlla else ""
        m = f' marker-end="url(#f{color[1:]})"' if fletxa or doble else ""
        m += f' marker-start="url(#f{color[1:]})"' if doble else ""
        self._(f'<polyline points="{" ".join(f"{a},{b}" for a, b in punts)}" fill="none" '
               f'stroke="{color}" stroke-width="{gruix}" stroke-linejoin="round"{d}{m}/>')

    def etiqueta(self, cx, cy, s, color=TINTA, fons=FONS, mida=14, mono=False, pes=600, w=None):
        w = w or round(len(s) * mida * (0.62 if mono else 0.57) + 16)
        self.caixa(cx - w / 2, cy - mida * .85, w, mida * 1.7, fons, color, 6, 1.2)
        self.text(cx, cy + mida * .35, s, mida, color, pes=pes, mono=mono)

    def numero(self, cx, cy, n, color=TEAL):
        self._(f'<circle cx="{cx}" cy="{cy}" r="13" fill="{color}"/>')
        self.text(cx, cy + 5, str(n), 15, "#ffffff", pes=700)

    # --- icones (centrades a cx, cy) ---
    def encaminador(self, cx, cy, color=TEAL):
        self._(f'<circle cx="{cx}" cy="{cy}" r="27" fill="{color}"/>'
               f'<g stroke="#fff" stroke-width="2.6" fill="none" stroke-linecap="round">'
               f'<path d="M{cx-17} {cy-5}h12m-5-5l5 5l-5 5M{cx+17} {cy+5}h-12m5-5l-5 5l5 5"/>'
               f'<path d="M{cx+5} {cy-6}v-11m-5 5l5-5l5 5M{cx-5} {cy+6}v11m-5-5l5 5l5-5"/></g>')

    def commutador(self, cx, cy, color=TEAL):
        self._(f'<rect x="{cx-38}" y="{cy-19}" width="76" height="38" rx="6" fill="{color}"/>'
               f'<g stroke="#fff" stroke-width="2.6" fill="none" stroke-linecap="round">'
               f'<path d="M{cx-22} {cy-6}h42m-6-5l6 5l-6 5M{cx+22} {cy+7}h-42m6-5l-6 5l6 5"/></g>')

    def pc(self, cx, cy, color=TINTA):
        self._(f'<rect x="{cx-20}" y="{cy-17}" width="40" height="27" rx="3" fill="{color}"/>'
               f'<rect x="{cx-16}" y="{cy-13}" width="32" height="19" fill="#fff"/>'
               f'<path d="M{cx-4} {cy+10}h8v5h7v4h-22v-4h7z" fill="{color}"/>')

    def servidor(self, cx, cy, color=TINTA):
        for i in range(3):
            y = cy - 22 + i * 15
            self._(f'<rect x="{cx-22}" y="{y}" width="44" height="13" rx="2.5" fill="{color}"/>'
                   f'<circle cx="{cx+14}" cy="{y+6.5}" r="2.4" fill="#fff"/>'
                   f'<rect x="{cx-16}" y="{y+5.2}" width="16" height="2.6" fill="#fff"/>')

    def nuvol(self, cx, cy, color=SUAU):
        self._(f'<path d="M{cx-34} {cy+18}a15 15 0 0 1 1-30a22 22 0 0 1 41-6a17 17 0 0 1 25 14'
               f'a11 11 0 0 1 1 22z" fill="{GRIS_C}" stroke="{color}" stroke-width="2.2"/>')

    def svg(self):
        cos = "\n".join(self.p)
        caps = "".join(
            f'<marker id="f{c[1:]}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="13" '
            f'markerHeight="13" markerUnits="userSpaceOnUse" orient="auto-start-reverse">'
            f'<path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
            for c in (TINTA, SUAU, TEAL, BLAU, TARONJA, LILA, VERMELL) if f"url(#f{c[1:]})" in cos)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.alt}" '
                f'role="img" aria-labelledby="t d" font-family="{SANS}">\n'
                f'<title id="t">{escape(self.titol)}</title>\n<desc id="d">{escape(self.desc)}</desc>\n'
                f'<defs>{caps}</defs>\n'
                f'<rect x="1" y="1" width="{W-2}" height="{self.alt-2}" rx="14" fill="{FONS}" stroke="{VORA}"/>\n'
                f'<text x="28" y="40" font-size="21" font-weight="700" fill="{TEAL}">{escape(self.titol)}</text>\n'
                f'{cos}\n</svg>\n')
