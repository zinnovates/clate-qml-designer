#!/usr/bin/env python3
"""Flame brand screen (1600x800) drawn in Clate: a brand mark filled with a flame gradient, with fire behind it.

  python3 -I examples/brand_flame.py --clate-icon docs/brand/clate-icon.png [--logo MARK.svg --viewbox "x y w h"]

Fire = SVG flame tongues (gradient to transparent) plus radial-gradient glows for light;
embers = small translucent dots. The mark's own gradient lives inside its SVG asset.
"""
import argparse
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import showcase as s  # noqa: E402
from readme_hero import glow  # noqa: E402
from clate_kit import ellipse, image, add_svg_assets, draw_page, render_page, check_layout  # noqa: E402

W, H, CX = 1600, 800, 800


def flame_mark(x, y, height):
    """The brand mark as an SVG asset with a vertical flame gradient (gold at the base, violet at the tips)."""
    if s.LOGO["path"]:
        vx, vy, vw, vh = (float(v) for v in s.LOGO["viewbox"].split())
        body = f'<path fill="url(#f)" d="{s.LOGO["path"]}"/>'
    else:
        vx, vy, vw, vh = 0, 0, 100, 100
        body = '<rect x="4" y="4" width="92" height="92" rx="24" fill="url(#f)"/>'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{s.LOGO["viewbox"] or "0 0 100 100"}"><defs>'
           f'<linearGradient id="f" gradientUnits="userSpaceOnUse" x1="0" y1="{vy + vh}" x2="0" y2="{vy}">'
           '<stop offset="0" stop-color="#ffd166"/><stop offset="0.35" stop-color="#ff7a1a"/>'
           '<stop offset="0.7" stop-color="#e21420"/><stop offset="1" stop-color="#8b2cf5"/></linearGradient></defs>'
           f'{body}</svg>')
    w = round(height * vw / vh, 1)
    return image("Flame mark", s.asset("logo-flame", svg), round(x - w / 2, 1), y, w, height)


def fire_layer(width=1600, height=560):
    """Flame tongues as one SVG asset: teardrop paths with a gradient from gold at the base to transparent tips.
    Qt's SVG renderer has no blur filters, so softness comes from stacking translucent layers."""
    rng = random.Random(11)
    defs, paths = [], []
    base = height - 10
    layers = [  # (count, spread, min h, max h, width, colours bottom->top, opacity)
        (9, 620, 300, 470, 170, ("#ff3b1f", "#b3001b"), 0.55),
        (8, 470, 280, 420, 150, ("#ff7a1a", "#e21420"), 0.65),
        (7, 330, 220, 360, 130, ("#ffb347", "#ff6a00"), 0.75),
        (5, 200, 150, 260, 110, ("#ffe8a3", "#ffb020"), 0.85)]
    n = 0
    for count, spread, hmin, hmax, w, (c0, c1), op in layers:
        for i in range(count):
            x = width / 2 + (i - (count - 1) / 2) * (2 * spread / max(count - 1, 1)) + rng.uniform(-20, 20)
            h = rng.uniform(hmin, hmax) * (1 - abs(x - width / 2) / (spread * 2.2))
            ww = w * rng.uniform(0.8, 1.15)
            sway = rng.uniform(-40, 40) + (x - width / 2) * 0.12
            n += 1
            defs.append(f'<linearGradient id="g{n}" gradientUnits="userSpaceOnUse" x1="0" y1="{base}" x2="0" y2="{base - h:.0f}">'
                        f'<stop offset="0" stop-color="{c0}" stop-opacity="{op}"/>'
                        f'<stop offset="0.55" stop-color="{c1}" stop-opacity="{op * 0.7:.2f}"/>'
                        f'<stop offset="1" stop-color="{c1}" stop-opacity="0"/></linearGradient>')
            l, r, tx, ty = x - ww / 2, x + ww / 2, x + sway, base - h
            paths.append(f'<path fill="url(#g{n})" d="M{l:.0f},{base} C{l:.0f},{base - h * 0.45:.0f} {tx - ww * 0.18:.0f},{base - h * 0.75:.0f} '
                         f'{tx:.0f},{ty:.0f} C{tx + ww * 0.12:.0f},{base - h * 0.7:.0f} {r:.0f},{base - h * 0.45:.0f} {r:.0f},{base} Z"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}"><defs>{"".join(defs)}</defs>'
           f'{"".join(paths)}</svg>')
    return image("Fire", s.asset("fire", svg), 0, H - height, width, height)


def screen(clate_icon):
    t, hx = s.t, s.hx
    kids = [s.linear_gradient([(0, hx("0A0410")), (1, hx("1A0508"))], 0, 0, 0, H),
            glow("Floor glow", 100, 520, 1400, 280, "FF6A00", 0.55),
            glow("Back glow", CX - 380, 40, 760, 640, "E21420", 0.55),
            glow("Violet haze left", 120, 60, 520, 420, "7C3AED", 0.35),
            glow("Violet haze right", 960, 40, 520, 420, "7C3AED", 0.35)]
    kids.append(fire_layer())
    kids.append(glow("Heat core", CX - 260, 520, 520, 260, "FFC24D", 0.45))
    rng = random.Random(7)  # deterministic embers
    for i in range(34):
        x = CX + rng.uniform(-520, 520)
        y = rng.uniform(40, 520)
        size = rng.choice((3, 4, 5, 6, 8))
        heat = 1 - y / 560
        kids.append(ellipse("Ember", round(x, 1), round(y, 1), size, size,
                            hx(rng.choice(("FFC24D", "FF6A00", "FF8A3D")), round(0.25 + 0.6 * heat, 2))))
    kids += [glow("Mark backlight", CX - 260, 50, 520, 520, "E21420", 0.30),
             flame_mark(CX, 110, 360),
             t("Zinnovates Systems", 400, 524, 800, 64, 54, s.C["white"], 800, "AlignHCenter"),
             t("Intelligent systems. Limitless impact.", 400, 592, 800, 32, 22, hx("FFFFFF", 0.85), 500, "AlignHCenter"),
             s.frame("Website", CX - 96, 642, 192, 38, hx("FFFFFF", 0.10),
                     [t("zinnovates.com", 0, 0, 192, 38, 15, s.C["white"], 600, "AlignHCenter")], 19, hx("FFFFFF", 0.28)),
             image("Clate icon", clate_icon, 40, 732, 36, 36),
             t("Designed in Clate with clate-qml-designer", 88, 732, 420, 36, 14, hx("FFFFFF", 0.6), 500),
             t("Flames: SVG gradient tongues  ·  light: radial gradients", 1060, 732, 500, 36, 13, hx("FFFFFF", 0.45), 500, "AlignRight")]
    return s.frame("Brand flame", 0, 0, W, H, hx("0A0410"), kids)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--clate-icon", required=True)
    ap.add_argument("--logo")
    ap.add_argument("--viewbox")
    ap.add_argument("--page", default="Brand flame")
    ap.add_argument("--out", default="flame-render")
    o = ap.parse_args()
    if o.logo:
        s.load_logo(o.logo, o.viewbox)
    icon = add_svg_assets({"hero clate icon": Path(o.clate_icon)})["hero clate icon"]
    banner = screen(icon)
    print("check_layout:", check_layout([banner]) or "clean")
    s.resolve_assets([banner], Path(o.out) / "assets")
    draw_page(o.page, [banner])
    print(render_page(o.page, "flame", Path(o.out)))


if __name__ == "__main__":
    main()
