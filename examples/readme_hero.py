#!/usr/bin/env python3
"""README hero banner for clate-qml-designer, drawn in Clate (1600x640).

  python3 -I examples/readme_hero.py --screens docs/showcase --clate-icon docs/brand/clate-icon.png \
      [--logo MARK.svg --viewbox "x y w h"] [--out DIR]

Flame-like glows are ellipses filled with radial gradients that fade to transparent; the showcase renders are
imported as PNG assets and tilted with `rotation`.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import showcase as s  # noqa: E402  (reuses the kit import, palette, logo and asset helpers)
from clate_kit import frame, rect, ellipse, image, add_svg_assets, draw_page, render_page, check_layout  # noqa: E402

W, H = 1600, 640


def glow(name, x, y, w, h, colour, strength=0.9, rotation=0):
    """An ellipse whose radial gradient fades from `colour` to transparent: soft flame or aurora light."""
    e = ellipse(name, x, y, w, h, s.CLEAR)
    e["properties"]["rotation"] = rotation
    e["children"] = [{"typeName": "QtQuick.Shapes.RadialGradient", "displayName": f"{name} fade", "propertyName": "fillGradient",
                      # radius = the SHORT half-axis, so the fade reaches 0 before the ellipse edge (no hard rim)
                      "properties": {"centerX": w / 2, "centerY": h / 2, "centerRadius": min(w, h) / 2,
                                     "focalX": w / 2, "focalY": h * 0.62, "focalRadius": 0},
                      "children": [{"typeName": "QtQuick.GradientStop", "displayName": "Core",
                                    "properties": {"position": 0, "color": s.hx(colour, strength)}},
                                   {"typeName": "QtQuick.GradientStop", "displayName": "Mid",
                                    "properties": {"position": 0.45, "color": s.hx(colour, strength * 0.4)}},
                                   {"typeName": "QtQuick.GradientStop", "displayName": "Edge",
                                    "properties": {"position": 1, "color": s.hx(colour, 0)}}]}]
    return e


def shot(name, asset_id, x, y, w, h, rotation):
    pad = 8
    card = s.frame(name, x, y, w + 2 * pad, h + 2 * pad, s.hx("FFFFFF", 0.10),
                   [image(f"{name} image", asset_id, pad, pad, w, h)], 14, s.hx("FFFFFF", 0.28), 1)
    card["properties"]["rotation"] = rotation
    shade = rect(f"{name} shadow", x + 10, y + 18, w + 2 * pad, h + 2 * pad, s.hx("000000", 0.45), 16)
    shade["properties"]["rotation"] = rotation
    return [shade, card]


def hero(shots, clate_icon):
    t = s.t
    bg = s.hx("07040D")
    kids = [s.linear_gradient([(0, s.hx("140A26")), (1, s.hx("040208"))], 0, 0, W, H),
            glow("Glow blue", 0, 300, 520, 340, "2563EB", 0.40),
            glow("Glow ember", 180, 440, 620, 200, "FF6A00", 0.35),
            glow("Glow violet top", 1080, 0, 520, 300, "7C3AED", 0.70),
            glow("Flame violet", 600, 220, 420, 420, "7C3AED", 0.80),
            glow("Flame red", 900, 40, 560, 560, "E21420", 0.90),
            glow("Flame orange", 800, 220, 520, 420, "FF6A00", 0.90),
            glow("Tongue left", 640, 300, 220, 340, "FF6A00", 0.85, -18),
            glow("Tongue right", 1420, 120, 180, 420, "E21420", 0.85, 14),
            glow("Tongue centre", 1100, 380, 240, 260, "FFC24D", 0.90, 6)]
    kids += shots
    kids += [image("Clate icon", clate_icon, 80, 96, 76, 76),
             t("×", 164, 96, 36, 76, 30, s.hx("FFFFFF", 0.55), 300, "AlignHCenter"),
             s.frame("Zinnovates badge", 208, 96, 76, 76, s.C["white"],
                     [s.logo("brand", round(38 - 26 * s.LOGO["aspect"], 1), 12, 52)], 18),
             t("clate-qml-designer", 76, 200, 700, 80, 60, s.C["white"], 800),
             t("The agent skill for designing Qt Quick interfaces", 80, 286, 660, 34, 24, s.hx("FFFFFF", 0.88), 500),
             t("in Clate, from first sketch to exported QML.", 80, 320, 660, 34, 24, s.hx("FFFFFF", 0.88), 500)]
    x = 80
    for label in ("Claude Code", "Codex", "Gemini CLI", "Cursor"):
        w = 24 + len(label) * 9
        kids.append(s.frame(f"Agent {label}", x, 386, w, 34, s.hx("FFFFFF", 0.10),
                            [t(label, 0, 0, w, 34, 14, s.C["white"], 600, "AlignHCenter")], 17, s.hx("FFFFFF", 0.24)))
        x += w + 10
    kids += [t("9 MCP tools  ·  16 operations  ·  live-tested on Clate 0.6.0", 80, 446, 660, 24, 15, s.hx("FFFFFF", 0.62), 500),
             s.rect("Brand line", 80, 520, 64, 4, s.C["red"], 2),
             t("v1.2.0  ·  MIT  ·  by Zinnovates Systems  ·  zinnovates.com", 80, 540, 660, 24, 14, s.hx("FFFFFF", 0.55), 500)]
    return s.frame("README hero", 0, 0, W, H, bg, kids)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--screens", required=True, help="folder with 02-analytics-dashboard.png, 03-ui-kit.png, 05-hmi-rack-panel.png")
    ap.add_argument("--clate-icon", required=True)
    ap.add_argument("--logo")
    ap.add_argument("--viewbox")
    ap.add_argument("--page", default="README hero")
    ap.add_argument("--out", default="hero-render")
    o = ap.parse_args()
    if o.logo:
        s.load_logo(o.logo, o.viewbox)
    sc = Path(o.screens)
    files = {"hero dashboard": sc / "02-analytics-dashboard.png", "hero ui kit": sc / "03-ui-kit.png",
             "hero hmi": sc / "05-hmi-rack-panel.png", "hero clate icon": Path(o.clate_icon)}
    ids = add_svg_assets(files)  # PNGs import the same way as SVGs
    shots = (shot("Shot dashboard", ids["hero dashboard"], 830, 52, 576, 360, 5)
             + shot("Shot ui kit", ids["hero ui kit"], 712, 282, 448, 280, -6)
             + shot("Shot hmi", ids["hero hmi"], 1150, 336, 384, 230, 4))
    banner = hero(shots, ids["hero clate icon"])
    print("check_layout:", check_layout([banner]) or "clean")
    s.resolve_assets([banner], Path(o.out) / "assets")
    draw_page(o.page, [banner])
    print(render_page(o.page, "hero", Path(o.out)))


if __name__ == "__main__":
    main()
