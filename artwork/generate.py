#!/usr/bin/env python3
"""Draws the product mockup images for the shop.

Everything is original vector artwork: three designs (Sunset Strip, Night Drive,
Flamingo Getaway) placed onto simple product mockups. Output goes to
catalog/images/ as 1200x1200 JPEGs.

Needs: rsvg-convert (librsvg), Python 3 with Pillow, and the fonts Monoton,
Pacifico, Bungee and Montserrat installed (all free Google Fonts).

    python3 artwork/generate.py            # render everything
    python3 artwork/generate.py --svg      # also keep the SVG sources
"""
import math
import pathlib
import subprocess
import sys
import tempfile

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "catalog" / "images"
SIZE = 1200
KEEP_SVG = "--svg" in sys.argv

# ---------------------------------------------------------------- palette
INK = "#1b1230"
PINK = "#ff3d7f"
HOTPINK = "#ff5fa2"
ORANGE = "#ff8c42"
YELLOW = "#ffd23f"
TEAL = "#00a6a6"
CYAN = "#3ef0ff"
PURPLE = "#2b1055"
NAVY = "#0b0d2e"

# ---------------------------------------------------------------- shared defs
DEFS = f"""
<defs>
  <filter id="shadow" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur in="SourceAlpha" stdDeviation="14"/>
    <feOffset dx="0" dy="18" result="b"/>
    <feComponentTransfer><feFuncA type="linear" slope="0.32"/></feComponentTransfer>
    <feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="softshadow" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur in="SourceAlpha" stdDeviation="6"/>
    <feOffset dx="0" dy="6" result="b"/>
    <feComponentTransfer><feFuncA type="linear" slope="0.28"/></feComponentTransfer>
    <feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="glow" x="-20%" y="-50%" width="140%" height="200%">
    <feGaussianBlur stdDeviation="6" result="g"/>
    <feMerge><feMergeNode in="g"/><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <linearGradient id="studio" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#f6f1ea"/><stop offset="1" stop-color="#e6ddd2"/>
  </linearGradient>
  <linearGradient id="wall" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#e9e4dc"/><stop offset="1" stop-color="#d9d1c6"/>
  </linearGradient>
  <linearGradient id="desk" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#2a2433"/><stop offset="1" stop-color="#17131d"/>
  </linearGradient>
  <linearGradient id="wood" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#c79a6b"/><stop offset="1" stop-color="#a87a4f"/>
  </linearGradient>
  <linearGradient id="metal" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#f4f4f6"/><stop offset=".45" stop-color="#9da2ab"/>
    <stop offset=".7" stop-color="#e6e8ec"/><stop offset="1" stop-color="#7c818b"/>
  </linearGradient>
  <linearGradient id="gold" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#fff1b8"/><stop offset=".4" stop-color="#d9a93a"/>
    <stop offset=".7" stop-color="#ffe08a"/><stop offset="1" stop-color="#a87618"/>
  </linearGradient>
  <linearGradient id="gloss" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity=".45"/>
    <stop offset=".35" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="mugshade" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#000" stop-opacity=".28"/>
    <stop offset=".18" stop-color="#000" stop-opacity="0"/>
    <stop offset=".62" stop-color="#fff" stop-opacity=".22"/>
    <stop offset=".75" stop-color="#fff" stop-opacity="0"/>
    <stop offset="1" stop-color="#000" stop-opacity=".32"/>
  </linearGradient>

  <!-- Sunset Strip -->
  <linearGradient id="ss-sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{PURPLE}"/><stop offset=".45" stop-color="#b3186f"/>
    <stop offset=".72" stop-color="{ORANGE}"/><stop offset="1" stop-color="{YELLOW}"/>
  </linearGradient>
  <linearGradient id="ss-sun" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{YELLOW}"/><stop offset="1" stop-color="{PINK}"/>
  </linearGradient>
  <linearGradient id="ss-sea" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#3a1a6b"/><stop offset="1" stop-color="{NAVY}"/>
  </linearGradient>
  <mask id="ss-stripes">
    <rect x="-2000" y="0" width="6000" height="500" fill="#fff"/>
    {''.join(f'<rect x="-2000" y="{230 + i * 17}" width="6000" height="{3 + i * 1.6}" fill="#000"/>' for i in range(6))}
  </mask>

  <!-- Night Drive -->
  <linearGradient id="nd-sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{NAVY}"/><stop offset=".6" stop-color="#3b1464"/>
    <stop offset="1" stop-color="#8a1f6a"/>
  </linearGradient>
  <linearGradient id="nd-sun" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{HOTPINK}"/><stop offset="1" stop-color="{ORANGE}"/>
  </linearGradient>
  <linearGradient id="nd-ground" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#140a2a"/><stop offset="1" stop-color="#05030d"/>
  </linearGradient>
  <clipPath id="nd-groundclip"><rect x="-2000" y="300" width="6000" height="200"/></clipPath>

  <!-- Flamingo Getaway -->
  <linearGradient id="fg-bg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#14c4c0"/><stop offset="1" stop-color="#9ff0de"/>
  </linearGradient>
  <linearGradient id="fg-bird" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#ff8fb8"/><stop offset="1" stop-color="{PINK}"/>
  </linearGradient>
</defs>
"""


def palm(x, y, s=1.0, flip=False, color=INK):
    """A palm tree silhouette whose trunk base sits at (x, y)."""
    sx = -s if flip else s
    fronds = []
    for ang, ln in [(-160, 95), (-130, 105), (-95, 80), (-60, 105), (-25, 95), (-195, 70), (10, 70)]:
        a = math.radians(ang)
        ex, ey = math.cos(a) * ln, math.sin(a) * ln + 35
        cx, cy = math.cos(a) * ln * 0.5, math.sin(a) * ln * 0.5 - 18
        fronds.append(
            f'<path d="M0,0 Q{cx:.1f},{cy - 14:.1f} {ex:.1f},{ey:.1f} Q{cx:.1f},{cy + 6:.1f} 0,0Z" fill="{color}"/>'
        )
    trunk = f'<path d="M-7,230 C-2,150 4,80 -3,0 L5,0 C13,80 9,150 9,230Z" fill="{color}"/>'
    return (
        f'<g transform="translate({x},{y}) scale({sx},{s}) translate(0,-230)">{trunk}'
        f'<g transform="translate(1,2)">{"".join(fronds)}</g></g>'
    )


def car(x, y, s=1.0, color="#2a1550", trim=CYAN):
    """A generic low 1980s-style wedge coupe, side view, wheels resting on y."""
    body = (
        "M0,-22 L18,-34 L95,-40 L150,-66 L230,-68 L268,-44 L320,-40 L330,-24 "
        "L326,-10 L0,-10Z"
    )
    window = "M158,-61 L226,-63 L254,-44 L146,-42Z"
    return f"""
    <g transform="translate({x},{y}) scale({s})">
      <path d="M2,-26 L-90,-44 L-90,-12Z" fill="{YELLOW}" opacity=".25"/>
      <path d="{body}" fill="{color}" stroke="{trim}" stroke-width="3" stroke-linejoin="round"/>
      <path d="{window}" fill="{trim}" opacity=".45"/>
      <path d="M8,-26 L318,-30" stroke="{HOTPINK}" stroke-width="4"/>
      <rect x="316" y="-36" width="14" height="7" rx="2" fill="#ff2e4d"/>
      <rect x="0" y="-30" width="12" height="7" rx="2" fill="{YELLOW}"/>
      <circle cx="72" cy="-10" r="22" fill="#05030a"/><circle cx="72" cy="-10" r="10" fill="#3a3550"/>
      <circle cx="262" cy="-10" r="22" fill="#05030a"/><circle cx="262" cy="-10" r="10" fill="#3a3550"/>
    </g>"""


def flamingo(x, y, s=1.0):
    """A flamingo in sunglasses standing on one leg; feet at (x, y)."""
    return f"""
    <g transform="translate({x},{y}) scale({s})">
      <path d="M0,0 L2,-150" stroke="#e8467c" stroke-width="7" stroke-linecap="round"/>
      <path d="M2,-120 L-34,-150 L-8,-170" stroke="#e8467c" stroke-width="7" fill="none"
            stroke-linecap="round" stroke-linejoin="round"/>
      <ellipse cx="10" cy="-200" rx="78" ry="48" fill="url(#fg-bird)" transform="rotate(-14 10 -200)"/>
      <path d="M-40,-210 Q-70,-190 -86,-150 Q-50,-175 -20,-190Z" fill="#e8467c"/>
      <path d="M58,-222 C110,-260 40,-300 52,-350 C60,-385 112,-392 120,-360"
            stroke="url(#fg-bird)" stroke-width="22" fill="none" stroke-linecap="round"/>
      <circle cx="116" cy="-362" r="25" fill="#ff8fb8"/>
      <path d="M134,-370 C168,-372 176,-350 160,-330 C156,-344 146,-352 134,-352Z" fill="#fff4e6"/>
      <path d="M162,-338 C168,-336 166,-326 158,-322 L156,-333Z" fill="{INK}"/>
      <rect x="96" y="-374" width="30" height="16" rx="7" fill="{INK}"/>
      <rect x="128" y="-374" width="18" height="16" rx="7" fill="{INK}"/>
      <path d="M126,-368 L128,-368" stroke="{INK}" stroke-width="4"/>
      <path d="M100,-370 L110,-364" stroke="#fff" stroke-width="3" opacity=".6"/>
    </g>"""


def stars(W, n, top, depth, opacity, seed):
    """Scatters n small stars across the sky, always in the same places for a given seed."""
    out, state = [], seed * 9973 + 1
    for i in range(n):
        state = (state * 1103515245 + 12345) % 2**31
        x = state % 10000 / 10000 * W
        state = (state * 1103515245 + 12345) % 2**31
        y = top + state % 10000 / 10000 * depth
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{1 + (i % 3 == 0)}" fill="#fff" opacity="{opacity}"/>')
    return "".join(out)


def sunset_strip(W=400, title=True, tagline=True):
    """Sunset over the sea between palms. W is the artwork width; the height is always 500."""
    c = W / 2
    extra_palms = ""
    if W > 700:
        extra_palms = palm(W * 0.06, 350, 0.75) + palm(W * 0.94, 352, 0.7, flip=True)
    return f"""
    <rect width="{W}" height="500" fill="url(#ss-sky)"/>
    {stars(W, int(14 * W / 400), 20, 160, 0.7, seed=3)}
    <circle cx="{c}" cy="270" r="120" fill="url(#ss-sun)" mask="url(#ss-stripes)"/>
    <rect x="0" y="330" width="{W}" height="170" fill="url(#ss-sea)"/>
    {''.join(f'<rect x="{c - w / 2}" y="{345 + i * 16}" width="{w}" height="4" rx="2" fill="{YELLOW}" opacity="{0.75 - i * 0.1}"/>' for i, w in enumerate([210, 170, 130, 96, 64, 40]))}
    {extra_palms}
    {palm(W * 0.175, 340, 1.05)}
    {palm(W - 55 if W <= 700 else W * 0.825, 345, 0.85, flip=True)}
    {f'<text x="{c}" y="465" text-anchor="middle" font-family="Monoton" font-size="38" fill="{YELLOW}" filter="url(#glow)">SUNSET</text>' if title else ''}
    {f'<text x="{c}" y="492" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="18" letter-spacing="10" fill="#fff">STRIP</text>' if tagline else ''}
    """


def night_drive(W=400, title=True, tagline=True):
    """Neon grid road at night with a retro coupe. W is the artwork width; the height is always 500."""
    c = W / 2
    grid_h = "".join(
        f'<line x1="0" y1="{300 + d}" x2="{W}" y2="{300 + d}" stroke="{CYAN}" stroke-width="{1 + d / 60:.1f}" opacity=".75"/>'
        for d in [6, 16, 30, 50, 78, 116, 166]
    )
    grid_v = "".join(
        f'<line x1="{c + i * 18}" y1="300" x2="{c + i * 150}" y2="500" stroke="{CYAN}" stroke-width="1.6" opacity=".75"/>'
        for i in range(-9, 10)
    )
    ridge = "M0,300 L60,250 L110,276 L170,232 L230,268 L290,238 L345,272 L400,246 L400,300Z"
    first = c - 200 - 400 * math.ceil((c - 200) / 400)
    mountains = "".join(
        f'<path d="{ridge}" fill="#1d0b38" transform="translate({first + k * 400},0)"/>'
        for k in range(int((W - first) // 400) + 2)
    )
    return f"""
    <rect width="{W}" height="500" fill="url(#nd-sky)"/>
    {stars(W, int(26 * W / 400), 15, 200, 0.8, seed=7)}
    <circle cx="{c}" cy="230" r="105" fill="url(#nd-sun)"/>
    {''.join(f'<rect x="{c - 120}" y="{252 + i * 13}" width="240" height="{2.5 + i}" fill="#3b1464"/>' for i in range(5))}
    {mountains}
    <rect x="0" y="300" width="{W}" height="200" fill="url(#nd-ground)"/>
    <g clip-path="url(#nd-groundclip)">{grid_h}{grid_v}</g>
    {car(c - 162, 392, 1.0)}
    {f'<text x="{c}" y="118" text-anchor="middle" font-family="Pacifico" font-size="62" fill="{HOTPINK}" filter="url(#glow)" transform="rotate(-6 {c} 100)">Night Drive</text>' if title else ''}
    {f'<text x="{c}" y="478" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="14" letter-spacing="9" fill="{CYAN}">AFTER DARK CLUB</text>' if tagline else ''}
    """


def flamingo_getaway(W=400, title=True, tagline=True):
    """A flamingo in sunglasses in front of the sun. W is the artwork width; the height is always 500."""
    c = W / 2
    leaves = "".join(
        f'<path d="M0,0 Q{60 + i * 8},{-20 - i * 6} {130 + i * 10},{-10 + i * 18} Q{60 + i * 6},{10 + i * 4} 0,0Z" '
        f'fill="#0b7a6a" transform="rotate({-30 + i * 22})"/>'
        for i in range(5)
    )
    return f"""
    <rect width="{W}" height="500" fill="url(#fg-bg)"/>
    <circle cx="{c}" cy="250" r="118" fill="{YELLOW}" opacity=".95"/>
    <g transform="translate(-10,-10)">{leaves}</g>
    <g transform="translate({W + 10},-10) scale(-1,1)">{leaves}</g>
    <ellipse cx="{c - 10}" cy="392" rx="100" ry="10" fill="#0b7a6a" opacity=".25"/>
    {flamingo(c - 50, 392, 0.8)}
    <rect x="0" y="405" width="{W}" height="95" fill="{PINK}"/>
    {f'<text x="{c}" y="{456 if tagline else 466}" text-anchor="middle" font-family="Pacifico" font-size="44" fill="#fff">Flamingo</text>' if title else ''}
    {f'<text x="{c}" y="487" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="17" letter-spacing="9" fill="{INK}">GETAWAY</text>' if tagline else ''}
    """


def logo_art(W=400, title=True, tagline=True):
    """The shop name on pink, used for the fourth coaster."""
    c = W / 2
    return f"""
    <rect width="{W}" height="500" fill="{PINK}"/>
    <text x="{c}" y="235" text-anchor="middle" font-family="Pacifico" font-size="96" fill="#fff">Palm &amp;</text>
    <text x="{c}" y="355" text-anchor="middle" font-family="Pacifico" font-size="96" fill="#fff">Pistons</text>
    """


ARTS = {"sunset": sunset_strip, "night": night_drive, "flamingo": flamingo_getaway, "logo": logo_art}


def art(key, x, y, w, h, clip=None, fit=False, title=True, tagline=True):
    """Places an artwork into a box.

    By default the 400-wide artwork is cropped to fill the box. With fit=True the
    artwork is redrawn at the box's own shape instead, so nothing is cropped.
    """
    clip_attr = f' clip-path="url(#{clip})"' if clip else ""
    W = 500 * w / h if fit else 400
    return (
        f'<g{clip_attr}><svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {W:.3f} 500" '
        f'preserveAspectRatio="xMidYMid slice">{ARTS[key](W, title=title, tagline=tagline)}</svg></g>'
    )


def page(body, bg="url(#studio)", extra_defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" height="{SIZE}" viewBox="0 0 {SIZE} {SIZE}">'
        f'{DEFS}<defs>{extra_defs}</defs><rect width="{SIZE}" height="{SIZE}" fill="{bg}"/>{body}</svg>'
    )


def floor_shadow(cx, cy, rx, ry, opacity=0.18):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#000" opacity="{opacity}" filter="url(#softshadow)"/>'


# ---------------------------------------------------------------- mockups
def keyring(design):
    clip = '<clipPath id="kr"><rect x="390" y="420" width="420" height="525" rx="46"/></clipPath>'
    chain = "".join(
        f'<ellipse cx="600" cy="{250 + i * 34}" rx="{10 if i % 2 else 7}" ry="18" fill="none" stroke="url(#metal)" stroke-width="6"/>'
        for i in range(5)
    )
    body = f"""
    {floor_shadow(600, 1030, 260, 26)}
    <g transform="rotate(-6 600 640)">
      <circle cx="600" cy="170" r="82" fill="none" stroke="url(#metal)" stroke-width="13"/>
      {chain}
      <g filter="url(#shadow)">
        <rect x="374" y="404" width="452" height="557" rx="58" fill="#ffffff" opacity=".55"/>
        {art(design, 390, 420, 420, 525, clip="kr")}
        <rect x="390" y="420" width="420" height="525" rx="46" fill="url(#gloss)"/>
        <rect x="374" y="404" width="452" height="557" rx="58" fill="none" stroke="#fff" stroke-width="3" opacity=".9"/>
      </g>
      <circle cx="600" cy="378" r="18" fill="none" stroke="url(#metal)" stroke-width="8"/>
      <circle cx="600" cy="440" r="13" fill="#f6f1ea" stroke="#fff" stroke-width="3"/>
    </g>"""
    return page(body, extra_defs=clip)


def magnets():
    designs = [("sunset", 150, 300, -5), ("night", 470, 260, 3), ("flamingo", 790, 320, -2)]
    clips, items = [], []
    for i, (d, x, y, r) in enumerate(designs):
        clips.append(f'<clipPath id="mg{i}"><rect x="{x}" y="{y}" width="280" height="350" rx="22"/></clipPath>')
        items.append(
            f'<g transform="rotate({r} {x + 140} {y + 175})" filter="url(#shadow)">'
            f'<rect x="{x - 8}" y="{y - 8}" width="296" height="366" rx="28" fill="#fff"/>'
            f"{art(d, x, y, 280, 350, clip=f'mg{i}')}"
            f'<rect x="{x}" y="{y}" width="280" height="350" rx="22" fill="url(#gloss)"/></g>'
        )
    body = f"""
    <rect x="0" y="0" width="{SIZE}" height="{SIZE}" fill="url(#wall)"/>
    <rect x="40" y="40" width="1120" height="1120" rx="40" fill="#f8f8f6" filter="url(#softshadow)"/>
    <rect x="1060" y="420" width="26" height="360" rx="13" fill="#d8d8d4"/>
    {''.join(items)}
    <text x="600" y="860" text-anchor="middle" font-family="Montserrat" font-weight="700" font-size="34" fill="{INK}" opacity=".75">3 magnets, one of each design</text>
    """
    return page(body, extra_defs="".join(clips))


def poster(design):
    clip = '<clipPath id="ps"><rect x="380" y="200" width="440" height="550"/></clipPath>'
    body = f"""
    <rect width="{SIZE}" height="{SIZE}" fill="url(#wall)"/>
    <rect x="0" y="930" width="{SIZE}" height="270" fill="#c9bfb2"/>
    <rect x="0" y="925" width="{SIZE}" height="10" fill="#b7ab9c"/>
    <g filter="url(#shadow)">
      <rect x="350" y="170" width="500" height="610" fill="#fffdf8"/>
      {art(design, 380, 200, 440, 550, clip="ps")}
    </g>
    <g transform="translate(940,930)">
      <path d="M-50,0 L50,0 L38,-110 L-38,-110Z" fill="#d9774a"/>
      <path d="M0,-110 C-20,-200 -90,-230 -120,-260 C-60,-250 -20,-220 0,-150 C10,-230 60,-280 110,-300 C70,-250 30,-200 10,-110Z" fill="#2f7a55"/>
    </g>
    <text x="600" y="880" text-anchor="middle" font-family="Montserrat" font-weight="700" font-size="30" fill="{INK}" opacity=".7">A4 · A3 · A2 art print</text>
    """
    return page(body, extra_defs=clip)


SCENTS = {
    "black-ice": ("Black Ice", "#0d0d12", CYAN),
    "cherry": ("Cherry", "#d0102e", "#fff"),
    "coconut": ("Coconut", "#f3e6cf", "#6b4226"),
    "new-car": ("New Car", "#1f5fd1", "#fff"),
}


def air_freshener(scent):
    name, band, text = SCENTS[scent]
    clip = '<clipPath id="af"><rect x="420" y="330" width="360" height="450" rx="70"/></clipPath>'
    body = f"""
    {floor_shadow(600, 1060, 200, 22)}
    <path d="M600,60 L600,250" stroke="#d6cfc4" stroke-width="5"/>
    <path d="M600,250 C560,265 560,305 600,318 C640,305 640,265 600,250Z" fill="none" stroke="#d6cfc4" stroke-width="5"/>
    <g transform="rotate(4 600 600)" filter="url(#shadow)">
      <rect x="400" y="310" width="400" height="640" rx="86" fill="#fff"/>
      {art("night", 420, 330, 360, 450, clip="af")}
      <rect x="420" y="800" width="360" height="130" rx="40" fill="{band}"/>
      <text x="600" y="862" text-anchor="middle" font-family="Bungee" font-size="44" fill="{text}">{name.upper()}</text>
      <text x="600" y="905" text-anchor="middle" font-family="Montserrat" font-weight="700" font-size="20" letter-spacing="6" fill="{text}" opacity=".85">AIR FRESHENER</text>
      <circle cx="600" cy="352" r="12" fill="#f6f1ea"/>
    </g>"""
    return page(body, extra_defs=clip)


def mousepad(size):
    if size == "xl":
        x, y, w, h = 90, 370, 1020, 400
        extra = f"""
        <rect x="300" y="430" width="560" height="190" rx="18" fill="#1d1a24" opacity=".92"/>
        {''.join(f'<rect x="{318 + c * 44}" y="{448 + r * 42}" width="36" height="34" rx="6" fill="#2d2938"/>' for r in range(4) for c in range(12))}
        <path d="M930,500 C930,450 1010,450 1010,500 L1010,580 C1010,640 930,640 930,580Z" fill="#1d1a24"/>
        """
        label = "XL desk mat · 80 × 30 cm"
    else:
        x, y, w, h = 280, 300, 640, 540
        extra = '<path d="M640,520 C640,450 760,450 760,520 L760,640 C760,720 640,720 640,640Z" fill="#1d1a24" filter="url(#softshadow)"/><path d="M700,455 L700,520" stroke="#3a3548" stroke-width="4"/>'
        label = "Standard · 25 × 21 cm"
    clip = f'<clipPath id="mp"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="26"/></clipPath>'
    body = f"""
    <rect width="{SIZE}" height="{SIZE}" fill="url(#desk)"/>
    <g filter="url(#shadow)">
      <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="26" fill="#111"/>
      {art("sunset", x, y, w, h, clip="mp")}
      <rect x="{x + 7}" y="{y + 7}" width="{w - 14}" height="{h - 14}" rx="20" fill="none" stroke="#111" stroke-width="5" stroke-dasharray="10 6" opacity=".7"/>
    </g>
    {extra}
    <text x="600" y="{y + h + 110}" text-anchor="middle" font-family="Montserrat" font-weight="700" font-size="32" fill="#f6f1ea" opacity=".85">{label}</text>
    """
    return page(body, bg="url(#desk)", extra_defs=clip)


def sticker_shape(i, cx, cy, r, rot):
    """Six die-cut stickers, each a crop or element of the designs, with a white border."""
    shapes = [
        ("circle", "sunset"),
        ("circle", "night"),
        ("circle", "flamingo"),
        ("palm", None),
        ("car", None),
        ("text", None),
    ]
    kind, design = shapes[i]
    if kind == "circle":
        clip = f'<clipPath id="st{i}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
        g = (
            f'<g transform="rotate({rot} {cx} {cy})" filter="url(#softshadow)">'
            f'<circle cx="{cx}" cy="{cy}" r="{r + 12}" fill="#fff"/>'
            f"{art(design, cx - r, cy - r * 1.25, r * 2, r * 2.5, clip=f'st{i}')}</g>"
        )
        return clip, g
    if kind == "palm":
        return "", (
            f'<g transform="rotate({rot} {cx} {cy})" filter="url(#softshadow)">'
            f'<circle cx="{cx}" cy="{cy}" r="{r + 12}" fill="#fff"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="{PINK}"/>'
            f'{palm(cx, cy + r * 0.8, r / 170, color=INK)}</g>'
        )
    if kind == "car":
        return "", (
            f'<g transform="rotate({rot} {cx} {cy})" filter="url(#softshadow)">'
            f'<rect x="{cx - r * 1.5 - 12}" y="{cy - r * 0.7 - 12}" width="{r * 3 + 24}" height="{r * 1.4 + 24}" rx="40" fill="#fff"/>'
            f'<rect x="{cx - r * 1.5}" y="{cy - r * 0.7}" width="{r * 3}" height="{r * 1.4}" rx="30" fill="{NAVY}"/>'
            f'{car(cx - r * 1.25, cy + r * 0.35, r / 135)}</g>'
        )
    return "", (
        f'<g transform="rotate({rot} {cx} {cy})" filter="url(#softshadow)">'
        f'<rect x="{cx - 190}" y="{cy - 62}" width="380" height="124" rx="62" fill="#fff"/>'
        f'<rect x="{cx - 178}" y="{cy - 50}" width="356" height="100" rx="50" fill="{YELLOW}"/>'
        f'<text x="{cx}" y="{cy + 22}" text-anchor="middle" font-family="Pacifico" font-size="54" fill="{INK}">Palm &amp; Pistons</text></g>'
    )


def stickers():
    spots = [(330, 330, 150, -8), (820, 300, 130, 7), (380, 760, 140, 5), (850, 740, 120, -6), (600, 1000, 95, 3), (640, 530, 0, -4)]
    clips, items = [], []
    for i, (cx, cy, r, rot) in enumerate(spots):
        c, g = sticker_shape(i, cx, cy, r or 100, rot)
        clips.append(c)
        items.append(g)
    order = [items[i] for i in (0, 1, 2, 3, 4, 5)]
    body = f'<rect width="{SIZE}" height="{SIZE}" fill="#c9ccd3"/><rect x="60" y="60" width="1080" height="1080" rx="50" fill="#d5d8de"/>{"".join(order)}'
    return page(body, bg="#c9ccd3", extra_defs="".join(clips))


def enamel_pin(design):
    clip = '<clipPath id="pn"><circle cx="600" cy="560" r="230"/></clipPath>'
    body = f"""
    <rect width="{SIZE}" height="{SIZE}" fill="url(#studio)"/>
    <g filter="url(#shadow)">
      <rect x="290" y="170" width="620" height="860" rx="30" fill="{INK}"/>
      <circle cx="600" cy="220" r="22" fill="#f6f1ea"/>
      <text x="600" y="950" text-anchor="middle" font-family="Pacifico" font-size="54" fill="#fff">Palm &amp; Pistons</text>
      <text x="600" y="992" text-anchor="middle" font-family="Montserrat" font-weight="700" font-size="18" letter-spacing="8" fill="{YELLOW}">HARD ENAMEL PIN</text>
    </g>
    <g filter="url(#shadow)">
      <circle cx="600" cy="560" r="252" fill="url(#gold)"/>
      {art(design, 370, 150 if design == "night" else 245, 460, 575, clip="pn")}
      <circle cx="600" cy="560" r="230" fill="url(#gloss)"/>
      <circle cx="600" cy="560" r="232" fill="none" stroke="url(#gold)" stroke-width="8"/>
    </g>"""
    return page(body, extra_defs=clip)


def mug():
    clip = '<clipPath id="mu"><path d="M330,330 L790,330 L790,860 C790,910 750,930 700,930 L420,930 C370,930 330,910 330,860Z"/></clipPath>'
    body = f"""
    {floor_shadow(600, 965, 330, 30, 0.22)}
    <g filter="url(#shadow)">
      <path d="M790,420 C930,420 950,470 950,560 C950,690 880,740 790,760 L790,700 C860,690 890,650 890,570 C890,500 870,480 790,480Z" fill="#f4f4f2"/>
      <path d="M330,330 L790,330 L790,860 C790,910 750,930 700,930 L420,930 C370,930 330,910 330,860Z" fill="#fbfbfa"/>
      <g clip-path="url(#mu)"><svg x="330" y="400" width="460" height="460" viewBox="0 0 400 500" preserveAspectRatio="xMidYMid slice">{sunset_strip()}</svg></g>
      <path d="M330,330 L790,330 L790,860 C790,910 750,930 700,930 L420,930 C370,930 330,910 330,860Z" fill="url(#mugshade)"/>
      <ellipse cx="560" cy="330" rx="230" ry="34" fill="#e8e8e4"/>
      <ellipse cx="560" cy="334" rx="206" ry="24" fill="#3b2418"/>
    </g>
    <text x="600" y="1080" text-anchor="middle" font-family="Montserrat" font-weight="700" font-size="30" fill="{INK}" opacity=".7">11oz ceramic mug</text>
    """
    return page(body, extra_defs=clip)


def coasters():
    spots = [("sunset", 250, 230, -6), ("night", 640, 200, 4), ("flamingo", 230, 620, 3), ("logo", 640, 600, -3)]
    clips, items = [], []
    for i, (d, x, y, r) in enumerate(spots):
        s = 330
        if d == "logo":
            inner = (
                f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="26" fill="{PINK}"/>'
                f'<text x="{x + s / 2}" y="{y + s / 2 - 10}" text-anchor="middle" font-family="Pacifico" font-size="64" fill="#fff">Palm &amp;</text>'
                f'<text x="{x + s / 2}" y="{y + s / 2 + 70}" text-anchor="middle" font-family="Pacifico" font-size="64" fill="#fff">Pistons</text>'
            )
        else:
            clips.append(f'<clipPath id="co{i}"><rect x="{x}" y="{y}" width="{s}" height="{s}" rx="26"/></clipPath>')
            inner = art(d, x, y, s, s, clip=f"co{i}")
        items.append(
            f'<g transform="rotate({r} {x + s / 2} {y + s / 2})" filter="url(#shadow)">'
            f'<rect x="{x - 6}" y="{y - 6}" width="{s + 12}" height="{s + 12}" rx="30" fill="#b0834f"/>'
            f'{inner}<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="26" fill="url(#gloss)"/></g>'
        )
    grain = "".join(
        f'<path d="M0,{40 + i * 46} C300,{20 + i * 46} 800,{70 + i * 46} 1200,{40 + i * 46}" stroke="#8f6339" stroke-width="2" fill="none" opacity=".25"/>'
        for i in range(26)
    )
    body = f'<rect width="{SIZE}" height="{SIZE}" fill="url(#wood)"/>{grain}{"".join(items)}'
    return page(body, bg="url(#wood)", extra_defs="".join(clips))


def bundle():
    clips = (
        '<clipPath id="bk"><rect x="150" y="380" width="300" height="375" rx="34"/></clipPath>'
        '<clipPath id="ba"><rect x="560" y="250" width="270" height="340" rx="56"/></clipPath>'
        '<clipPath id="bs1"><circle cx="760" cy="840" r="110"/></clipPath>'
        '<clipPath id="bs2"><circle cx="980" cy="760" r="90"/></clipPath>'
    )
    body = f"""
    {floor_shadow(600, 1050, 470, 34, 0.2)}
    <rect x="70" y="150" width="1060" height="70" rx="35" fill="{INK}"/>
    <text x="600" y="198" text-anchor="middle" font-family="Bungee" font-size="40" fill="{YELLOW}">GLOVEBOX BUNDLE</text>
    <g transform="rotate(-8 300 560)" filter="url(#shadow)">
      <circle cx="300" cy="300" r="60" fill="none" stroke="url(#metal)" stroke-width="11"/>
      <rect x="138" y="368" width="324" height="399" rx="44" fill="#fff" opacity=".6"/>
      {art("flamingo", 150, 380, 300, 375, clip="bk")}
      <rect x="150" y="380" width="300" height="375" rx="34" fill="url(#gloss)"/>
      <circle cx="300" cy="400" r="11" fill="#f6f1ea"/>
    </g>
    <g transform="rotate(6 700 520)" filter="url(#shadow)">
      <rect x="545" y="235" width="300" height="470" rx="66" fill="#fff"/>
      {art("night", 560, 250, 270, 340, clip="ba")}
      <rect x="560" y="605" width="270" height="85" rx="30" fill="#d0102e"/>
      <text x="695" y="662" text-anchor="middle" font-family="Bungee" font-size="34" fill="#fff">CHERRY</text>
    </g>
    <g filter="url(#softshadow)">
      <circle cx="760" cy="840" r="122" fill="#fff"/>{art("sunset", 650, 702, 220, 275, clip="bs1")}
      <circle cx="980" cy="760" r="102" fill="#fff"/>{art("night", 890, 648, 180, 225, clip="bs2")}
      <rect x="840" y="930" width="300" height="96" rx="48" fill="#fff"/>
      <rect x="852" y="942" width="276" height="72" rx="36" fill="{YELLOW}"/>
      <text x="990" y="991" text-anchor="middle" font-family="Pacifico" font-size="34" fill="{INK}">Palm &amp; Pistons</text>
    </g>
    <text x="330" y="930" text-anchor="middle" font-family="Montserrat" font-weight="700" font-size="28" fill="{INK}" opacity=".75">Keyring + air freshener</text>
    <text x="330" y="968" text-anchor="middle" font-family="Montserrat" font-weight="700" font-size="28" fill="{INK}" opacity=".75">+ 6 stickers</text>
    """
    return page(body, extra_defs=clips)


# ---------------------------------------------------------------- output list
IMAGES = {
    "keyring-sunset-strip": lambda: keyring("sunset"),
    "keyring-night-drive": lambda: keyring("night"),
    "keyring-flamingo-getaway": lambda: keyring("flamingo"),
    "magnet-set": magnets,
    "poster-sunset-strip": lambda: poster("sunset"),
    "poster-night-drive": lambda: poster("night"),
    "air-freshener-black-ice": lambda: air_freshener("black-ice"),
    "air-freshener-cherry": lambda: air_freshener("cherry"),
    "air-freshener-coconut": lambda: air_freshener("coconut"),
    "air-freshener-new-car": lambda: air_freshener("new-car"),
    "mousepad-standard": lambda: mousepad("standard"),
    "mousepad-xl": lambda: mousepad("xl"),
    "sticker-pack": stickers,
    "pin-flamingo-getaway": lambda: enamel_pin("flamingo"),
    "pin-night-drive": lambda: enamel_pin("night"),
    "mug": mug,
    "coaster-set": coasters,
    "glovebox-bundle": bundle,
}


def render(name, svg):
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        src = pathlib.Path(tmp) / f"{name}.svg"
        png = pathlib.Path(tmp) / f"{name}.png"
        src.write_text(svg)
        subprocess.run(["rsvg-convert", "-w", str(SIZE), "-h", str(SIZE), "-o", str(png), str(src)], check=True)
        Image.open(png).convert("RGB").save(OUT / f"{name}.jpg", quality=88, optimize=True, progressive=True)
        if KEEP_SVG:
            (OUT / f"{name}.svg").write_text(svg)


if __name__ == "__main__":
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    for name, make in IMAGES.items():
        if only and name not in only:
            continue
        render(name, make())
        print(f"✓ {name}.jpg")
