"""Direction artistique de Basalte Lab : écrit le logo, les avatars des agents et la bannière en SVG,
puis les convertit en PNG avec Edge sans fenêtre. Relançable à volonté.
Usage : python fabriquer-da.py"""
import json
import subprocess
from pathlib import Path

ICI = Path(__file__).resolve().parent
EQUIPE = json.loads((ICI.parent / "equipe.json").read_text(encoding="utf-8"))
C = EQUIPE["couleurs"]
SORTIE = ICI / "png"
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
POLICE = "Bahnschrift, 'Segoe UI', sans-serif"


def miroir(points):
    return [(512 - x, y) for x, y in points]


def pts(points):
    return " ".join(f"{x:g},{y:g}" for x, y in points)


def lueur(ident, force=6):
    return (f'<filter id="{ident}" x="-60%" y="-60%" width="220%" height="220%">'
            f'<feGaussianBlur stdDeviation="{force}" result="b"/>'
            '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')


def fond(largeur, hauteur, cx, cy, rayon):
    """Fond nuit, halo bleu marine et trame fine façon plan technique."""
    lignes = "".join(f'<path d="M{x} 0V{hauteur}"/>' for x in range(0, largeur + 1, 32))
    lignes += "".join(f'<path d="M0 {y}H{largeur}"/>' for y in range(0, hauteur + 1, 32))
    return (f'<defs><radialGradient id="halo" cx="{cx}" cy="{cy}" r="{rayon}" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="{C["navy"]}"/><stop offset="1" stop-color="{C["midnight"]}"/></radialGradient></defs>'
            f'<rect width="{largeur}" height="{hauteur}" fill="url(#halo)"/>'
            f'<g stroke="{C["titane"]}" stroke-opacity="0.035" stroke-width="1">{lignes}</g>')


import math


def eventail(cx, cy, r1, r2, n, opacite, couleurs=None, ouverture=124):
    """Crête transversale : barres rayonnantes au-dessus du casque, violet au bord, cyan au centre."""
    morceaux = []
    for i in range(n):
        t = i / (n - 1)
        angle = math.radians(-90 - ouverture / 2 + ouverture * t)
        x1, y1 = cx + r1 * math.cos(angle), cy + r1 * math.sin(angle)
        x2, y2 = cx + r2 * math.cos(angle), cy + r2 * math.sin(angle)
        centre = 1 - abs(t - 0.5) * 2
        if couleurs:
            couleur = couleurs
        else:
            couleur = C["cyan"] if centre > 0.66 else (C["bleu"] if centre > 0.33 else C["violet"])
        morceaux.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{couleur}" '
                        f'stroke-opacity="{opacite}" stroke-width="7" stroke-linecap="round"/>')
    return "".join(morceaux)


# ---------- Logo : casque corinthien futuriste ----------
COQUE_D = [(256, 118), (300, 124), (338, 142), (366, 172), (382, 212), (388, 256), (384, 300),
           (374, 344), (360, 392), (338, 432), (302, 454), (268, 460), (256, 460)]
OEIL_D = [(270, 250), (346, 238), (360, 252), (346, 282), (286, 292), (270, 276)]
BOUCHE = [(251, 326), (261, 326), (272, 460), (240, 460)]


def casque(cimier=True):
    gauche = miroir(COQUE_D)
    coque = COQUE_D + list(reversed(gauche))[1:-1]
    g = [f'<g>',
         # deux faces pour donner du volume, arête centrale
         f'<polygon points="{pts(gauche)}" fill="#0E1726"/>',
         f'<polygon points="{pts(COQUE_D)}" fill="#162338"/>',
         f'<polygon points="{pts(coque)}" fill="none" stroke="url(#arete)" stroke-width="4" stroke-linejoin="round"/>',
         # arcade, plaques des joues, arête du nez
         f'<g fill="none" stroke="{C["cyan"]}" stroke-opacity="0.45" stroke-width="2" stroke-linecap="round">'
         '<path d="M138 232 Q256 206 374 232"/>'
         '<path d="M360 252 L378 330 L352 388"/><path d="M152 252 L134 330 L160 388"/>'
         '<path d="M256 124 V212"/>'
         '</g>',
         # circuits gravés sur les joues
         f'<g fill="none" stroke="{C["bleu"]}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">'
         '<polyline points="320,306 340,326 340,372"/><polyline points="296,322 312,338 312,404"/>'
         '<polyline points="192,306 172,326 172,372"/><polyline points="216,322 200,338 200,404"/></g>',
         f'<g fill="{C["cyan"]}"><circle cx="340" cy="378" r="5"/><circle cx="312" cy="410" r="5"/>'
         '<circle cx="172" cy="378" r="5"/><circle cx="200" cy="410" r="5"/></g>',
         # ouvertures en T : yeux lumineux, fente de la bouche
         f'<polygon points="{pts(BOUCHE)}" fill="{C["midnight"]}"/>',
         f'<g fill="{C["cyan"]}" filter="url(#glowLogo)"><polygon points="{pts(OEIL_D)}"/>'
         f'<polygon points="{pts(miroir(OEIL_D))}"/></g>',
         ]
    if cimier:
        g.append(f'<g filter="url(#glowDoux)">{eventail(256, 196, 96, 150, 21, 1.0)}</g>')
    g.append("</g>")
    defs = (f'<defs>{lueur("glowLogo", 7)}{lueur("glowDoux", 3)}'
            f'<linearGradient id="arete" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{C["cyan"]}"/><stop offset="1" stop-color="{C["bleu"]}"/></linearGradient></defs>')
    return defs + "".join(g)


def logo_svg():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">'
            f'{fond(512, 512, 256, 270, 300)}<g transform="translate(40 66) scale(0.844)">{casque()}</g></svg>')


# ---------- Avatars des agents ----------
TETE = [(256, 116), (322, 132), (352, 180), (356, 262), (336, 326), (296, 360), (256, 368),
        (216, 360), (176, 326), (156, 262), (160, 180), (190, 132)]


def visiere(style, a):
    lum = f'fill="{a}" filter="url(#glowA)"'
    def trait(w=4, op=1):
        return f'fill="none" stroke="{a}" stroke-width="{w}" stroke-opacity="{op}" stroke-linecap="round" stroke-linejoin="round"'
    return {
        "T": f'<path {lum} d="M178 218 H334 L326 246 H266 V318 H246 V246 H186 Z"/>',
        "yeux": f'<g {lum}><circle cx="214" cy="236" r="22"/><circle cx="298" cy="236" r="22"/></g>'
                f'<path {trait()} d="M226 300 Q256 318 286 300"/>',
        "bande": f'<polygon {lum} points="172,222 340,222 330,256 182,256"/>',
        "fente": f'<rect {lum} x="178" y="234" width="156" height="12" rx="3"/>',
        "oeil": f'<circle {lum} cx="256" cy="240" r="38"/><circle cx="256" cy="240" r="14" fill="{C["midnight"]}"/>'
                f'<circle cx="256" cy="240" r="50" {trait(2, 0.4)}/>',
        "mono": f'<path {trait(3, 0.5)} d="M170 238 H342"/>'
                f'<circle {lum} cx="256" cy="238" r="26"/>',
        "carres": f'<g {lum}><rect x="190" y="214" width="44" height="44" rx="4"/><rect x="278" y="214" width="44" height="44" rx="4"/></g>',
        "oblique": f'<polygon {lum} points="174,214 338,230 338,256 174,240"/>',
        "scan": f'<rect x="176" y="220" width="160" height="34" rx="6" {trait(3)}/>'
                + "".join(f'<circle cx="{196 + i * 20}" cy="237" r="{7 if i == 3 else 4}" fill="{a}" '
                          f'fill-opacity="{1 if i == 3 else 0.45 + 0.1 * (3 - abs(3 - i))}" filter="url(#glowA)"/>'
                          for i in range(7)),
    }[style]


def glyphe(nom, a):
    trait = f'fill="none" stroke="{a}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"'
    trait3 = trait.replace('stroke-width="4"', 'stroke-width="3"')
    return {
        "flux": f'<g {trait}><circle cx="232" cy="444" r="8"/><circle cx="280" cy="444" r="8"/><circle cx="256" cy="478" r="8"/>'
                '<path d="M240 444 H272 M237 451 L251 471 M275 451 L261 471"/></g>',
        "bulle": f'<g {trait}><rect x="226" y="430" width="60" height="38" rx="10"/><path d="M242 468 L236 486 L256 468"/></g>'
                 f'<g fill="{a}"><circle cx="242" cy="449" r="3.5"/><circle cx="256" cy="449" r="3.5"/><circle cx="270" cy="449" r="3.5"/></g>',
        "chouette": f'<g {trait}><circle cx="242" cy="454" r="12"/><circle cx="270" cy="454" r="12"/>'
                    '<path d="M250 468 L256 478 L262 468 M232 444 L226 430 L240 440 M280 444 L286 430 L272 440"/></g>'
                    f'<g fill="{a}"><circle cx="242" cy="454" r="4"/><circle cx="270" cy="454" r="4"/></g>',
        "code": f'<g {trait}><path d="M240 438 L224 458 L240 478 M272 438 L288 458 L272 478 M262 432 L250 484"/></g>',
        "bouclier": f'<path {trait} d="M256 428 L284 438 L282 462 Q274 480 256 488 Q238 480 230 462 L228 438 Z"/>'
                    f'<path {trait3} d="M240 458 Q256 444 272 458 Q256 472 240 458 Z"/><circle cx="256" cy="458" r="4" fill="{a}"/>',
        "labyrinthe": f'<path {trait} d="M226 428 H286 V488 H234 V438 H276 V478 H244 V448 H266 V468 H254"/>',
        "plume": f'<path {trait} d="M256 488 L236 456 L256 426 L276 456 Z M256 460 V488"/><circle cx="256" cy="452" r="5" fill="{a}"/>',
        "loupe": f'<g {trait}><circle cx="250" cy="452" r="18"/><path d="M263 465 L284 486"/></g>',
        "curseur": f'<path {trait} d="M240 428 V478 L252 466 L262 488 L272 483 L262 462 H278 Z"/>',
    }[nom]


def avatar_svg(agent):
    a = agent["accent"]
    cimier = eventail(256, 150, 44, 66, 11, 0.9, couleurs=a, ouverture=110).replace('stroke-width="7"', 'stroke-width="5"')
    epaules = [(92, 512), (126, 438), (196, 404), (316, 404), (386, 438), (420, 512)]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">'
            f'{fond(512, 512, 256, 250, 280)}<defs>{lueur("glowA", 6)}</defs>'
            f'<circle cx="256" cy="256" r="244" fill="none" stroke="{a}" stroke-opacity="0.22" stroke-width="2"/>'
            f'<polygon points="228,356 284,356 294,410 218,410" fill="#0C1420"/>'
            f'<polygon points="{pts(epaules)}" fill="{C["navy"]}" stroke="{a}" stroke-opacity="0.8" stroke-width="3" stroke-linejoin="round"/>'
            f'<path d="M196 404 L256 424 L316 404" fill="none" stroke="{a}" stroke-opacity="0.35" stroke-width="2"/>'
            f'<polygon points="{pts(TETE)}" fill="{C["navy"]}" stroke="{a}" stroke-width="3.5" stroke-linejoin="round"/>'
            f'<polygon points="{pts(TETE[6:] + TETE[:1])}" fill="#0C1420" fill-opacity="0.55"/>'
            f'<g fill="none" stroke="{a}" stroke-opacity="0.35" stroke-width="2"><path d="M186 302 L256 332 L326 302"/>'
            '<path d="M256 122 V196"/></g>'
            f'<g fill="{C["navy"]}" stroke="{a}" stroke-opacity="0.7" stroke-width="2.5"><rect x="142" y="230" width="16" height="50" rx="3"/>'
            '<rect x="354" y="230" width="16" height="50" rx="3"/></g>'
            f'{cimier}'
            f'{visiere(agent["visiere"], a)}{glyphe(agent["glyphe"], a)}</svg>')


# ---------- Bannière ----------
def banniere_svg():
    l, h = 1600, 640
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{l}" height="{h}" viewBox="0 0 {l} {h}">'
            f'{fond(l, h, 400, 320, 700)}'
            f'<g transform="translate(150 60) scale(1.02)">{casque()}</g>'
            f'<g font-family="{POLICE}" fill="{C["titane"]}">'
            f'<text x="700" y="268" font-size="118" font-weight="700" textLength="800" lengthAdjust="spacingAndGlyphs">BASALTE LAB</text>'
            f'<rect x="704" y="306" width="96" height="4" fill="{C["cyan"]}"/>'
            f'<rect x="808" y="306" width="40" height="4" fill="{C["violet"]}"/>'
            f'<text x="702" y="384" font-size="50" font-weight="350" fill="{C["cyan"]}">{EQUIPE["slogan"]}</text>'
            f'<text x="704" y="452" font-size="20" font-weight="400" textLength="800" lengthAdjust="spacing" fill-opacity="0.62">{EQUIPE["devise"]}</text>'
            f'</g></svg>')


def rendre(svg_path, png_path, largeur, hauteur):
    subprocess.run([str(EDGE), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                    f"--screenshot={png_path}", f"--window-size={largeur},{hauteur}", svg_path.as_uri()],
                   check=True, capture_output=True, timeout=60)


def main():
    SORTIE.mkdir(exist_ok=True)
    fichiers = [("logo", logo_svg(), 512, 512), ("banniere", banniere_svg(), 1600, 640)]
    fichiers += [(f"avatar-{a['profil']}", avatar_svg(a), 512, 512) for a in EQUIPE["agents"]]
    for nom, svg, l, h in fichiers:
        chemin = ICI / f"{nom}.svg"
        chemin.write_text(svg, encoding="utf-8")
        rendre(chemin, SORTIE / f"{nom}.png", l, h)
        print("ok", nom)


if __name__ == "__main__":
    main()
