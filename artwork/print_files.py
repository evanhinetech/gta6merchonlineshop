#!/usr/bin/env python3
"""Makes print-ready files for every printed product.

For each item it writes, into print/<product>/:
  <name>.pdf  vector PDF at real size, including bleed (send this to printers)
  <name>.png  300 dpi image of the same thing (for print-on-demand uploads)

Sizes, bleed and formats are in the SPECS table below: change a size there and
re-run. Each design is redrawn at the item's own shape, so nothing is cropped.

    python3 artwork/print_files.py             # everything
    python3 artwork/print_files.py posters     # one product folder
"""
import pathlib
import subprocess
import sys
import tempfile

from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from generate import CYAN, DEFS, INK, NAVY, PINK, YELLOW, art, car, palm  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "print"
DPI = 300

DESIGNS = {"sunset": "sunset-strip", "night": "night-drive", "flamingo": "flamingo-getaway"}
SCENTS = {
    "black-ice": ("Black Ice", "#0d0d12", CYAN),
    "cherry": ("Cherry", "#d0102e", "#ffffff"),
    "coconut": ("Coconut", "#f3e6cf", "#6b4226"),
    "new-car": ("New Car", "#1f5fd1", "#ffffff"),
}


def doc(w, h, body, extra_defs=""):
    """An SVG page of w x h millimetres, drawn in millimetre units."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">'
        f"{DEFS}<defs>{extra_defs}</defs>{body}</svg>"
    )


def full_bleed(key, trim_w, trim_h, bleed):
    """A rectangle of artwork covering the trim size plus bleed on every side."""
    w, h = trim_w + 2 * bleed, trim_h + 2 * bleed
    return doc(w, h, art(key, 0, 0, w, h, fit=True))


def air_freshener(scent, trim_w=70, trim_h=100, bleed=3):
    name, band, text = SCENTS[scent]
    w, h = trim_w + 2 * bleed, trim_h + 2 * bleed
    band_top = bleed + trim_h * 0.72
    body = f"""
    <rect width="{w}" height="{h}" fill="{band}"/>
    {art("night", 0, 0, w, band_top, fit=True)}
    <text x="{w / 2}" y="{band_top + 13}" text-anchor="middle" font-family="Bungee" font-size="9.5" fill="{text}">{name.upper()}</text>
    <text x="{w / 2}" y="{band_top + 20}" text-anchor="middle" font-family="Montserrat" font-weight="700" font-size="3.6" letter-spacing="1.4" fill="{text}">AIR FRESHENER</text>
    """
    return doc(w, h, body)


def enamel_pin(key, d=30):
    clip = f'<clipPath id="pin"><circle cx="{d / 2}" cy="{d / 2}" r="{d / 2 - 1.6}"/></clipPath>'
    body = f"""
    <circle cx="{d / 2}" cy="{d / 2}" r="{d / 2}" fill="url(#gold)"/>
    {art(key, 1.6, 1.6, d - 3.2, d - 3.2, clip="pin", fit=True, title=key != "night", tagline=False)}
    <circle cx="{d / 2}" cy="{d / 2}" r="{d / 2 - 1.6}" fill="none" stroke="url(#gold)" stroke-width=".5"/>
    """
    return doc(d, d, body, clip)


def pin_card(trim_w=55, trim_h=80, bleed=3):
    w, h = trim_w + 2 * bleed, trim_h + 2 * bleed
    body = f"""
    <rect width="{w}" height="{h}" fill="{INK}"/>
    <text x="{w / 2}" y="{bleed + trim_h - 15}" text-anchor="middle" font-family="Pacifico" font-size="7.5" fill="#fff">Palm &amp; Pistons</text>
    <text x="{w / 2}" y="{bleed + trim_h - 8}" text-anchor="middle" font-family="Montserrat" font-weight="700" font-size="2.6" letter-spacing="1.2" fill="{YELLOW}">HARD ENAMEL PIN</text>
    """
    return doc(w, h, body)


def sticker(kind, border=2.5):
    if kind in DESIGNS:
        d = 70
        clip = f'<clipPath id="st"><circle cx="{d / 2}" cy="{d / 2}" r="{d / 2 - border}"/></clipPath>'
        body = f'<circle cx="{d / 2}" cy="{d / 2}" r="{d / 2}" fill="#fff"/>{art(kind, border, border, d - 2 * border, d - 2 * border, clip="st", fit=True, tagline=False)}'
        return doc(d, d, body, clip)
    if kind == "palm":
        d = 60
        body = (
            f'<circle cx="{d / 2}" cy="{d / 2}" r="{d / 2}" fill="#fff"/>'
            f'<circle cx="{d / 2}" cy="{d / 2}" r="{d / 2 - border}" fill="{PINK}"/>'
            f"{palm(d / 2, d * 0.86, 0.17, color=INK)}"
        )
        return doc(d, d, body)
    if kind == "car":
        w, h = 90, 40
        body = (
            f'<rect width="{w}" height="{h}" rx="10" fill="#fff"/>'
            f'<rect x="{border}" y="{border}" width="{w - 2 * border}" height="{h - 2 * border}" rx="8" fill="{NAVY}"/>'
            f"{car(9, 29, 0.22)}"
        )
        return doc(w, h, body)
    w, h = 100, 33
    body = (
        f'<rect width="{w}" height="{h}" rx="{h / 2}" fill="#fff"/>'
        f'<rect x="{border}" y="{border}" width="{w - 2 * border}" height="{h - 2 * border}" rx="{h / 2 - border}" fill="{YELLOW}"/>'
        f'<text x="{w / 2}" y="{h / 2 + 4.6}" text-anchor="middle" font-family="Pacifico" font-size="13.5" fill="{INK}">Palm &amp; Pistons</text>'
    )
    return doc(w, h, body)


# folder, file name, SVG maker, notes for the README
SPECS = []
for k, slug in DESIGNS.items():
    SPECS.append(("keyrings", f"keyring-{slug}", lambda k=k: full_bleed(k, 40, 50, 2),
                  "40 × 50 mm acrylic, 2 mm bleed, 4 mm corner radius, 3 mm hole centred 4 mm from the top. Same art on both sides."))
for k, slug in DESIGNS.items():
    SPECS.append(("magnets", f"magnet-{slug}", lambda k=k: full_bleed(k, 50, 70, 3),
                  "50 × 70 mm, 3 mm bleed. One of each design per set."))
for k, slug in (("sunset", "sunset-strip"), ("night", "night-drive")):
    for size, (pw, ph) in {"a4": (210, 297), "a3": (297, 420), "a2": (420, 594)}.items():
        SPECS.append(("posters", f"poster-{slug}-{size}", lambda k=k, pw=pw, ph=ph: full_bleed(k, pw, ph, 3),
                      f"{size.upper()} ({pw} × {ph} mm), 3 mm bleed."))
for scent in SCENTS:
    SPECS.append(("air-fresheners", f"air-freshener-{scent}", lambda s=scent: air_freshener(s),
                  "70 × 100 mm card, 3 mm bleed, 12 mm corner radius, 5 mm hole centred 6 mm from the top. Print both sides."))
SPECS += [
    ("mousepads", "mousepad-standard", lambda: full_bleed("sunset", 250, 210, 3), "250 × 210 mm, 3 mm bleed."),
    ("mousepads", "mousepad-xl", lambda: full_bleed("sunset", 800, 300, 5), "800 × 300 mm desk mat, 5 mm bleed."),
    ("mugs", "mug-wrap-sunset-strip", lambda: full_bleed("sunset", 230, 95, 2),
     "230 × 95 mm wrap for an 11oz mug, 2 mm bleed. Check your blank's template: sizes vary by supplier."),
]
for kind, slug in list(DESIGNS.items()) + [("palm", "palm"), ("car", "car"), ("logo", "logo")]:
    SPECS.append(("stickers", f"sticker-{slug}", lambda kind=kind: sticker(kind),
                  "Die-cut: cut along the outside of the white border. Transparent background."))
for k, slug in (("flamingo", "flamingo-getaway"), ("night", "night-drive")):
    SPECS.append(("pins", f"pin-{slug}", lambda k=k: enamel_pin(k),
                  "30 mm hard enamel pin. Pin factories redraw art into flat enamel colours, so send this as the reference."))
SPECS.append(("pins", "pin-backing-card", pin_card, "55 × 80 mm backing card, 3 mm bleed. The pin goes through the empty upper part."))
for k, slug in list(DESIGNS.items()) + [("logo", "logo")]:
    SPECS.append(("coasters", f"coaster-{slug}", lambda k=k: full_bleed(k, 95, 95, 3), "95 × 95 mm, 3 mm bleed."))


def render(folder, name, svg):
    target = OUT / folder
    target.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        src = pathlib.Path(tmp) / f"{name}.svg"
        src.write_text(svg)
        subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(target / f"{name}.pdf"), str(src)], check=True)
        png = target / f"{name}.png"
        subprocess.run(["rsvg-convert", "-f", "png", "-d", str(DPI), "-p", str(DPI), "-o", str(png), str(src)], check=True)
        img = Image.open(png)
        if img.mode == "RGBA" and img.getextrema()[3][0] == 255:
            img = img.convert("RGB")  # no transparency needed: smaller file
        img.save(png, optimize=True, dpi=(DPI, DPI))
        return img.size


def write_readme():
    lines = [
        "# Print files",
        "",
        "Generated by `python3 artwork/print_files.py` from the artwork in `artwork/generate.py`.",
        "Don't edit these files by hand: change the artwork or the `SPECS` table and re-run.",
        "",
        "- **PDF**: vector, at real size, bleed included. Send this to printers.",
        f"- **PNG**: the same at {DPI} dpi, for print-on-demand services that want an image.",
        "- **Bleed** is extra artwork past the cut line, so a slightly off cut leaves no white edge.",
        "  Keep anything important at least 3 mm inside the cut line.",
        "",
        "| Product | File | Size and notes |",
        "| --- | --- | --- |",
    ]
    for folder, name, _, note in SPECS:
        lines.append(f"| {folder} | `{folder}/{name}.pdf` | {note} |")
    (OUT / "README.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    only = set(sys.argv[1:])
    for folder, name, make, _ in SPECS:
        if only and folder not in only:
            continue
        w, h = render(folder, name, make())
        print(f"✓ {folder}/{name}  ({w} × {h} px)")
    write_readme()
