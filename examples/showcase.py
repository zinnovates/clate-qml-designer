#!/usr/bin/env python3
"""Showcase for clate-qml-designer: five advanced screens drawn in Clate from one script.

  python3 -I showcase.py [--logo MARK.svg] [--viewbox "x y w h"] [--page NAME] [--out DIR]

Screens (synthetic data): brand splash, operations analytics dashboard, UI kit (controls),
settings with a confirmation dialog and toasts, and an 800x480 dark HMI panel.
Without --logo a neutral placeholder mark is drawn.
"""
import argparse
import hashlib
import math
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for candidate in (HERE.parent / "clate-qml-designer" / "scripts", HERE.parent / "scripts",
                  Path.home() / ".claude/skills/clate-qml-designer/scripts"):
    if (candidate / "clate_kit.py").exists():
        sys.path.insert(0, str(candidate))
        break
from clate_kit import (frame, rect, ellipse, text, lines, text_input, image, linear_gradient,  # noqa: E402
                       add_svg_assets, draw_page, render_page, render_node, check_layout, get_tree, find_nodes)

FONT = "Inter"


def hx(code, alpha=1.0):
    return "#%02x%s" % (round(alpha * 255), code.lstrip("#").lower())


C = {k: hx(v) for k, v in dict(
    navy="0B1B33", navy2="13284A", blue="2563EB", blue_l="DBEAFE", blue_m="93C5FD", sky="0EA5E9",
    violet="7C3AED", violet_l="EDE9FE", red="E21420", green="16A34A", green_l="DCFCE7", amber="D97706",
    amber_l="FEF3C7", danger="DC2626", danger_l="FEE2E2", ink="0F172A", ink2="475569", ink3="94A3B8",
    line="E2E8F0", soft="F1F5F9", bg="F5F7FB", card="FFFFFF", white="FFFFFF", muted="CBD5E1").items()}
CLEAR = "#00000000"
HEX = dict(slate="#64748b", white="#ffffff", blue="#2563eb", green="#16a34a", danger="#dc2626",
           amber="#d97706", ink3="#94a3b8", brand="#e21420", navy="#0b1b33", cyan="#22d3ee")

# ------------------------------------------------------------------ assets (resolved after building)
REG = {}
ICONS = {
    "home": '<path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/>',
    "chart": '<path d="M4 20V11M10 20V4M16 20v-8M21 20H3"/>',
    "users": '<circle cx="9" cy="8" r="4"/><path d="M2 21c0-4 3-6 7-6s7 2 7 6"/><path d="M16 4a4 4 0 010 8M22 21c0-3-2-5-4-5.5"/>',
    "box": '<path d="M3 7l9-4 9 4v10l-9 4-9-4z"/><path d="M3 7l9 4 9-4M12 11v10"/>',
    "settings": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9L7 7M17 17l2.1 2.1M4.9 19.1L7 17M17 7l2.1-2.1"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.5-4.5"/>',
    "bell": '<path d="M6 16v-5a6 6 0 0112 0v5l2 2H4z"/><path d="M10 21h4"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7"/>',
    "chevron": '<path d="M6 9l6 6 6-6"/>',
    "up": '<path d="M12 19V5M6 11l6-6 6 6"/>',
    "down": '<path d="M12 5v14M6 13l6 6 6-6"/>',
    "x": '<path d="M6 6l12 12M18 6L6 18"/>',
    "info": '<circle cx="12" cy="12" r="9.5"/><path d="M12 11v6M12 7.5v.5"/>',
    "alert": '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18v.5"/>',
    "download": '<path d="M12 3v12M6 10l6 6 6-6M4 21h16"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "minus": '<path d="M5 12h14"/>',
    "bolt": '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
    "fan": '<circle cx="12" cy="12" r="2"/><path d="M12 10c0-5 4-7 6-5s-1 5-6 5M14 12c5 0 7 4 5 6s-5-1-5-6M12 14c0 5-4 7-6 5s1-5 6-5M10 12c-5 0-7-4-5-6s5 1 5 6"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 018 0v4"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5L19 19M5 19l1.5-1.5M17.5 6.5L19 5"/>',
    "drop": '<path d="M12 3s7 7.5 7 12a7 7 0 01-14 0c0-4.5 7-12 7-12z"/>',
    "wind": '<path d="M3 8h11a3 3 0 10-3-3M3 12h16a3 3 0 11-3 3M3 16h8"/>',
}


def asset(name, svg):
    key = f"{name}-{hashlib.sha1(svg.encode()).hexdigest()[:8]}"
    REG[key] = svg
    return key


def ic(name, color, x, y, size=20):
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="%s" stroke-width="2" '
           'stroke-linecap="round" stroke-linejoin="round">%s</svg>') % (HEX[color], ICONS[name])
    return image(f"Icon {name}", asset(f"icon-{name}-{color}", svg), x, y, size, size)


LOGO = {"path": None, "viewbox": None, "aspect": 1.0}


def load_logo(svg_file, viewbox=None):
    """Use the last <path> of a single-colour SVG as the brand mark, cropped to `viewbox` ("x y w h")."""
    src = Path(svg_file).read_text(encoding="utf-8")
    LOGO["path"] = re.findall(r'<path[^>]*\sd="([^"]+)"', src)[-1]
    LOGO["viewbox"] = viewbox or re.search(r'viewBox="([^"]+)"', src).group(1)
    _, _, vw, vh = (float(v) for v in LOGO["viewbox"].split())
    LOGO["aspect"] = vw / vh


def logo(color, x, y, height):
    if LOGO["path"]:
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s"><path fill="%s" d="%s"/></svg>'
               % (LOGO["viewbox"], HEX[color], LOGO["path"]))
    else:  # neutral placeholder: rounded square with a spark
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect x="4" y="4" width="92" height="92" '
               'rx="24" fill="%s"/><path d="M30 70L70 30M40 30h30v30" stroke="#fff" stroke-width="10" fill="none" '
               'stroke-linecap="round"/></svg>' % HEX[color])
    return image("Logo mark", asset(f"logo-{color}", svg), x, y, round(height * LOGO["aspect"], 1), height)


def sparkline(values, color, w=132, h=36):
    lo, hi = min(values), max(values)
    pts = [(round(i * (w - 4) / (len(values) - 1) + 2, 1), round(h - 4 - (v - lo) / (hi - lo or 1) * (h - 10), 1))
           for i, v in enumerate(values)]
    line = " ".join(f"{x},{y}" for x, y in pts)
    area = f"M{pts[0][0]},{h} L" + " L".join(f"{x},{y}" for x, y in pts) + f" L{pts[-1][0]},{h} Z"
    lx, ly = pts[-1]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><path d="{area}" fill="{HEX[color]}" '
           f'fill-opacity="0.12"/><polyline points="{line}" fill="none" stroke="{HEX[color]}" stroke-width="2" '
           f'stroke-linejoin="round" stroke-linecap="round"/><circle cx="{lx}" cy="{ly}" r="3" fill="{HEX[color]}"/></svg>')
    return asset(f"spark-{color}", svg)


def resolve_assets(frames, folder):
    folder.mkdir(parents=True, exist_ok=True)
    used = set()

    def walk(node):
        src = node.get("properties", {}).get("source")
        if isinstance(src, dict) and isinstance(src.get("asset"), str):
            used.add(src["asset"])
        for child in node.get("children", []):
            walk(child)
    for f in frames:
        walk(f)
    files = {}
    for key in sorted(used):
        path = folder / f"{key}.svg"
        path.write_text(REG[key], encoding="utf-8")
        files[f"showcase {key}"] = path
    ids = add_svg_assets(files)

    def patch(node):
        src = node.get("properties", {}).get("source")
        if isinstance(src, dict) and isinstance(src.get("asset"), str):
            src["asset"] = ids[f"showcase {src['asset']}"]
        for child in node.get("children", []):
            patch(child)
    for f in frames:
        patch(f)
    return len(files)


# ------------------------------------------------------------------ small components
def t(value, x, y, w, h, size=13, color=None, weight=400, align="AlignLeft", valign="AlignVCenter"):
    return text(value, x, y, w, h, size, color or C["ink"], weight, align, valign, family=FONT)


def para(value, x, y, w, size=13, color=None, step=None):
    return lines(value, x, y, w, size, color or C["ink2"], step=step, family=FONT)


def card(name, x, y, w, h, kids, fill=None, radius=12, stroke=None, shadow=True):
    body = frame(name, x, y, w, h, fill or C["card"], kids, radius, stroke or C["line"])
    if not shadow:
        return [body]
    return [rect(f"{name} shadow", x, y + 3, w, h, hx("0F172A", 0.05), radius), body]


def head(title, sub, w):
    return [t(title, 20, 16, w - 40, 24, 16, weight=700), t(sub, 20, 40, w - 40, 18, 12, C["ink2"])]


TONES = {"blue": (C["blue_l"], hx("1D4ED8"), "blue"), "green": (C["green_l"], hx("15803D"), "green"),
         "amber": (C["amber_l"], hx("B45309"), "amber"), "danger": (C["danger_l"], hx("B91C1C"), "danger"),
         "violet": (C["violet_l"], hx("6D28D9"), "blue"), "plain": (C["soft"], C["ink2"], "slate")}


def chip(label, x, y, w, tone="plain", h=24, icon=None, size=12):
    fill, ink, icolor = TONES[tone]
    kids = []
    if icon:
        kids.append(ic(icon, icolor, 8, (h - 14) / 2, 14))
        kids.append(t(label, 26, 0, w - 32, h, size, ink, 600))
    else:
        kids.append(t(label, 0, 0, w, h, size, ink, 600, "AlignHCenter"))
    return frame(f"Chip {label}", x, y, w, h, fill, kids, h / 2)


def button(label, x, y, w, h=40, style="primary", icon=None, size=14):
    fill, ink, edge, icolor = {
        "primary": (C["blue"], C["white"], None, "white"), "secondary": (C["white"], C["ink"], C["muted"], "slate"),
        "ghost": (CLEAR, C["blue"], None, "blue"), "danger": (C["danger"], C["white"], None, "white"),
        "disabled": (C["soft"], C["ink3"], None, "ink3"),
        "danger_off": (hx("DC2626", 0.4), C["white"], None, "white")}[style]
    kids = []
    if icon:
        kids.append(ic(icon, icolor, 14, (h - 18) / 2, 18))
        kids.append(t(label, 40, 0, w - 48, h, size, ink, 600))
    else:
        kids.append(t(label, 0, 0, w, h, size, ink, 600, "AlignHCenter"))
    return frame(f"Button {label}", x, y, w, h, fill, kids, 8, edge)


def toggle(x, y, on=True, enabled=True, color=None):
    track = (color or C["blue"]) if on else C["muted"]
    if not enabled:
        track = hx("2563EB", 0.35) if on else C["soft"]
    return frame("Switch", x, y, 44, 24, track, [ellipse("Knob", 22 if on else 2, 2, 20, 20, C["white"])], 12)


def ring(name, x, y, size, pct, color, track, ratio=0.78, start=-90):
    return [ellipse(f"{name} track", x, y, size, size, track),
            ellipse(f"{name} value", x, y, size, size, color)], dict(start=start, sweep=360 * pct / 100, ratio=ratio)


def arc_nodes(name, x, y, size, pct, color, track, ratio=0.78, start=0, span=360):
    """Clate EllipseShape angles: 0 = 12 o'clock, clockwise (90 = 3 o'clock)."""
    base = ellipse(f"{name} track", x, y, size, size, track)
    base["properties"].update(innerArcRatio=ratio, startAngle=start, sweepAngle=span)
    val = ellipse(f"{name} value", x, y, size, size, color)
    val["properties"].update(innerArcRatio=ratio, startAngle=start, sweepAngle=span * pct / 100)
    return [base, val]


def corners(node, tl=0, tr=0, br=0, bl=0):
    node["properties"].update(radius=0, topLeftRadius=tl, topRightRadius=tr, bottomRightRadius=br, bottomLeftRadius=bl)
    return node


def field(label, value, x, y, w, state="", hint=None, icon=None, chevron=False):
    edge, sw, fill, ink = {"": (C["muted"], 1, C["white"], C["ink"]), "focus": (C["blue"], 2, C["white"], C["ink"]),
                           "error": (C["danger"], 2, C["white"], C["ink"]),
                           "disabled": (C["line"], 1, C["soft"], C["ink3"])}[state]
    out = [t(label, x, y, w, 18, 12, C["ink2"], 600)] if label else []
    top = y + (20 if label else 0)
    if state == "focus":
        out.append(frame(f"{label} focus ring", x - 3, top - 3, w + 6, 46, CLEAR, [], 11, hx("2563EB", 0.25), 3))
    left = 12
    kids = []
    if icon:
        kids.append(ic(icon, "slate", 12, 11, 18))
        left = 38
    kids.append(text_input(value, left, 0, w - left - (34 if chevron else 12), 40, 14, ink, FONT))
    if state == "focus" and not chevron:
        kids.append(rect("Caret", left + len(value) * 7.6 + 2, 10, 1.5, 20, C["blue"]))
    if chevron:
        kids.append(ic("chevron", "slate", w - 30, 11, 18))
    out.append(frame(f"Field {label or value}", x, top, w, 40, fill, kids, 8, edge, sw))
    if hint:
        out.append(t(hint, x, top + 44, w, 16, 11, C["danger"] if state == "error" else C["ink2"], 500))
    return out


def checkbox(x, y, state, label):
    if state == "on":
        box = frame("Checkbox on", x, y, 20, 20, C["blue"], [ic("check", "white", 2, 2, 16)], 5)
    elif state == "mixed":
        box = frame("Checkbox mixed", x, y, 20, 20, C["blue"], [rect("Dash", 5, 9, 10, 2, C["white"], 1)], 5)
    else:
        box = frame("Checkbox off", x, y, 20, 20, C["white"], [], 5, C["muted"], 1.5)
    return [box, t(label, x + 30, y - 2, 170, 24, 13)]


def radio(x, y, on, label):
    outer = ellipse("Radio", x, y, 20, 20, C["white"], C["blue"] if on else C["muted"], 2 if on else 1.5)
    out = [outer, t(label, x + 30, y - 2, 150, 24, 13)]
    if on:
        out.insert(1, ellipse("Radio dot", x + 5, y + 5, 10, 10, C["blue"]))
    return out


def star(x, y, size, fill):
    return {"typeName": "QtQuick.Shapes.DesignHelpers.StarShape", "displayName": "Rating star", "kind": "object",
            "properties": {"x": x, "y": y, "width": size, "height": size, "fillColor": fill, "strokeWidth": 0,
                           "pointCount": 5, "ratio": 0.45}}


def polygon(x, y, size, sides, fill, stroke):
    return {"typeName": "QtQuick.Shapes.DesignHelpers.RegularPolygonShape", "displayName": f"Polygon {sides}",
            "kind": "object", "properties": {"x": x, "y": y, "width": size, "height": size, "fillColor": fill,
                                             "strokeColor": stroke, "strokeWidth": 2, "sideCount": sides}}


def radial(cx, cy, r, inner, outer):
    return {"typeName": "QtQuick.Shapes.RadialGradient", "displayName": "Background glow", "propertyName": "fillGradient",
            "properties": {"centerX": cx, "centerY": cy, "centerRadius": r, "focalX": cx, "focalY": cy, "focalRadius": 0},
            "children": [{"typeName": "QtQuick.GradientStop", "displayName": "Glow centre",
                          "properties": {"position": 0, "color": inner}},
                         {"typeName": "QtQuick.GradientStop", "displayName": "Glow edge",
                          "properties": {"position": 1, "color": outer}}]}


# ------------------------------------------------------------------ 1. brand splash
def splash():
    W, H, cx, cy = 1280, 800, 640, 300
    kids = [radial(cx, cy, 760, hx("1E3A6B"), hx("060D1A"))]
    for size, alpha in ((600, 0.05), (460, 0.07), (330, 0.10)):
        kids.append(ellipse(f"Orbit {size}", cx - size / 2, cy - size / 2, size, size, CLEAR, hx("FFFFFF", alpha), 1.5))
    for r, ang, size, color in ((230, -28, 12, C["red"]), (230, 152, 8, C["blue_m"]), (165, 62, 10, C["sky"]),
                                (300, 200, 6, hx("FFFFFF", 0.5)), (300, -12, 7, C["blue_m"])):
        a = math.radians(ang)
        kids.append(ellipse("Orbit dot", round(cx + r * math.cos(a) - size / 2, 1), round(cy + r * math.sin(a) - size / 2, 1),
                            size, size, color))
    kids += [ellipse("Halo outer", cx - 150, cy - 150, 300, 300, hx("FFFFFF", 0.05)),
             ellipse("Halo inner", cx - 125, cy - 125, 250, 250, hx("FFFFFF", 0.07)),
             ellipse("Logo badge", cx - 105, cy - 105, 210, 210, C["white"])]
    lh = 132
    kids.append(logo("brand", round(cx - lh * LOGO["aspect"] / 2, 1), cy - lh / 2, lh))
    kids += [t("Zinnovates Systems", 240, 440, 800, 56, 44, C["white"], 700, "AlignHCenter"),
             t("Intelligent systems. Limitless impact.", 240, 498, 800, 30, 20, hx("FFFFFF", 0.72), 400, "AlignHCenter"),
             frame("Website chip", 548, 548, 184, 36, hx("FFFFFF", 0.10),
                   [t("zinnovates.com", 0, 0, 184, 36, 14, C["white"], 600, "AlignHCenter")], 18, hx("FFFFFF", 0.22)),
             rect("Progress track", 490, 640, 300, 6, hx("FFFFFF", 0.14), 3)]
    bar = frame("Progress fill", 490, 640, 198, 6, C["blue"], [], 3)
    bar["children"].append(linear_gradient([(0, C["sky"]), (1, C["red"])], width=198))
    assert round(198 / 300 * 100) == 66
    kids += [bar, t("Starting services…  66%", 440, 656, 400, 20, 12, hx("FFFFFF", 0.6), 500, "AlignHCenter"),
             t("ERP Hosting  ·  Cloud Migration  ·  Hosting Security  ·  Business Email  ·  DevOps  ·  Managed Operations",
               140, 706, 1000, 20, 12, hx("FFFFFF", 0.45), 500, "AlignHCenter"),
             t("Designed in Clate 0.6 with clate-qml-designer", 32, 756, 500, 20, 11, hx("FFFFFF", 0.4)),
             t("© 2026 Zinnovates Systems", 748, 756, 500, 20, 11, hx("FFFFFF", 0.4), 400, "AlignRight")]
    return frame("01 · Brand splash", 0, 0, W, H, C["navy"], kids)


# ------------------------------------------------------------------ 2. analytics dashboard
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
REQ = [9.1, 9.6, 10.2, 9.8, 10.9, 11.4, 11.0, 11.8, 12.1, 11.6, 12.4, 13.1]


def dashboard():
    W, H, X0, CW = 1440, 900, 264, 1152
    side = [logo("white", 24, 24, 32), t("Zinnovates", 64, 22, 150, 20, 16, C["white"], 700),
            t("Operations console", 64, 42, 150, 16, 11, hx("FFFFFF", 0.55))]
    nav = [("home", "Overview"), ("chart", "Analytics"), ("box", "Services"), ("alert", "Incidents"),
           ("users", "Customers"), ("download", "Reports"), ("settings", "Settings")]
    for i, (icon, label) in enumerate(nav):
        y = 96 + i * 44
        active = label == "Analytics"
        if active:
            side += [rect("Active item", 12, y, 216, 40, hx("FFFFFF", 0.10), 8), rect("Active marker", 12, y + 10, 3, 20, C["red"], 2)]
        side += [ic(icon, "white" if active else "ink3", 28, y + 10, 20),
                 t(label, 60, y, 120, 40, 14, C["white"] if active else hx("FFFFFF", 0.7), 600 if active else 500)]
        if label == "Incidents":
            side.append(chip("3", 192, y + 10, 24, "danger", 20, size=11))
    side.append(frame("User card", 12, 820, 216, 60, hx("FFFFFF", 0.06), [
        frame("Avatar", 12, 12, 36, 36, C["blue"], [t("SA", 0, 0, 36, 36, 13, C["white"], 700, "AlignHCenter")], 18),
        t("Sample Admin", 58, 12, 150, 18, 13, C["white"], 600), t("Operations lead", 58, 30, 150, 16, 11, hx("FFFFFF", 0.55))], 10))
    kids = [frame("Sidebar", 0, 0, 240, H, C["navy"], side)]

    # top bar
    seg = frame("Range picker", 844, 24, 216, 36, C["white"], [], 8, C["line"])
    for i, label in enumerate(["7D", "30D", "90D", "12M"]):
        if label == "12M":
            seg["children"].append(rect("Selected range", 4 + i * 52, 4, 52, 28, C["blue"], 6))
        seg["children"].append(t(label, 4 + i * 52, 4, 52, 28, 13, C["white"] if label == "12M" else C["ink2"], 600, "AlignHCenter"))
    kids += [t("Operations analytics", X0, 20, 520, 32, 24, weight=700),
             t("All services  ·  synthetic sample data  ·  updated 2 min ago", X0, 52, 520, 18, 12, C["ink2"]), seg,
             frame("Search", 1072, 24, 248, 36, C["white"], [ic("search", "slate", 12, 9, 18),
                                                              text_input("Search services…", 38, 0, 198, 36, 13, C["ink3"], FONT)], 8, C["line"]),
             frame("Notifications", 1332, 24, 36, 36, C["white"], [ic("bell", "slate", 8, 8, 20),
                                                                   ellipse("Unread dot", 22, 6, 8, 8, C["red"])], 8, C["line"]),
             frame("Avatar", 1380, 24, 36, 36, C["violet"], [t("SA", 0, 0, 36, 36, 13, C["white"], 700, "AlignHCenter")], 18)]

    # KPIs
    growth = (REQ[-1] / REQ[-2] - 1) * 100
    kpis = [("Uptime (30 days)", "99.98%", "+0.02 pt", "green", "up", "check", [99.91, 99.95, 99.93, 99.97, 99.96, 99.98, 99.99, 99.98]),
            ("Requests (Dec)", f"{REQ[-1]:.1f}M", f"+{growth:.1f}%", "green", "up", "chart", REQ[-8:]),
            ("P95 latency", "182 ms", "−8.5%", "green", "down", "bolt", [214, 209, 205, 199, 201, 192, 188, 182]),
            ("Open incidents", "3", "+1 today", "danger", "up", "alert", [1, 2, 1, 0, 1, 2, 2, 3])]
    assert f"{growth:.1f}" == "5.6"
    for i, (label, value, delta, tone, arrow, icon, series) in enumerate(kpis):
        x = X0 + i * 292
        kids += card(f"KPI {label}", x, 92, 276, 128, [
            frame("KPI icon", 16, 16, 36, 36, C["danger_l"] if tone == "danger" else C["blue_l"],
                  [ic(icon, "danger" if tone == "danger" else "blue", 8, 8, 20)], 8),
            t(label, 64, 14, 196, 18, 12, C["ink2"], 500), t(value, 64, 32, 196, 32, 24, weight=700),
            chip(delta, 16, 88, 96, tone, 24, icon=arrow),
            image("Sparkline", sparkline(series, "danger" if tone == "danger" else "blue"), 128, 76, 132, 36)])

    # bar chart
    bars = head("Requests per month", "Millions of requests  ·  last 12 months", 752)
    bars += [ellipse("Legend dot", 560, 23, 10, 10, C["blue"]), t("This year", 576, 18, 70, 20, 12, C["ink2"]),
             ellipse("Legend dot", 652, 23, 10, 10, C["blue_m"]), t("Earlier", 668, 18, 64, 20, 12, C["ink2"])]
    px, py, pw, ph, top = 64, 72, 664, 196, 16
    for v in range(0, top + 1, 4):
        y = py + ph - v / top * ph
        bars += [rect(f"Grid {v}", px, round(y, 1), pw, 1, C["line"]), t(f"{v}M", 16, round(y - 8, 1), 40, 16, 11, C["ink3"], 500, "AlignRight")]
    slot = pw / 12
    for i, (m, v) in enumerate(zip(MONTHS, REQ)):
        h = v / top * ph
        bx = px + i * slot + (slot - 28) / 2
        bars.append(corners(rect(f"Bar {m}", round(bx, 1), round(py + ph - h, 1), 28, round(h, 1),
                                 C["blue"] if i == 11 else C["blue_m"]), 6, 6))
        bars.append(t(m, round(px + i * slot, 1), py + ph + 8, round(slot, 1), 16, 11, C["ink3"], 500, "AlignHCenter"))
    last_x = px + 11 * slot + slot / 2
    last_top = py + ph - REQ[-1] / top * ph
    tip_x, tip_y = round(last_x - 58, 1), round(last_top - 54, 1)
    bars += [rect("Tooltip pointer", round(last_x - 5, 1), round(tip_y + 39, 1), 10, 10, C["navy"]),  # under the box
             frame("Tooltip", tip_x, tip_y, 100, 46, C["navy"], [
                 t("Dec 2026", 10, 5, 80, 16, 11, hx("FFFFFF", 0.7), 500), t("13.1M req", 10, 21, 80, 20, 14, C["white"], 700)], 8)]
    bars[-2]["properties"]["rotation"] = 45
    kids += card("Requests chart", X0, 236, 752, 316, bars)

    # donut
    mix = [("ERP Hosting", 42, C["blue"]), ("Business Email", 23, C["sky"]), ("Cloud Platform", 18, C["violet"]),
           ("DevOps", 11, C["amber"]), ("Monitoring", 6, C["green"])]
    assert sum(p for _, p, _ in mix) == 100
    donut = head("Traffic by service", "Share of requests  ·  30 days", 384)
    start = 0
    for name, pct, color in mix:
        seg_node = ellipse(f"Donut {name}", 28, 100, 164, 164, color)
        seg_node["properties"].update(innerArcRatio=0.68, startAngle=start + 0.8, sweepAngle=pct * 3.6 - 1.6,
                                        cornerRadius=3)  # arcs default to very round ends
        donut.append(seg_node)
        start += pct * 3.6
    donut += [t("13.1M", 28, 160, 164, 26, 22, weight=700, align="AlignHCenter"),
              t("requests", 28, 186, 164, 16, 11, C["ink2"], 500, "AlignHCenter")]
    for i, (name, pct, color) in enumerate(mix):
        y = 104 + i * 32
        donut += [ellipse("Legend dot", 214, y + 5, 10, 10, color), t(name, 232, y, 100, 20, 12),
                  t(f"{pct}%", 326, y, 40, 20, 12, weight=700, align="AlignRight")]
    donut.append(t("ERP hosting leads for the 9th month", 214, 268, 152, 32, 11, C["ink2"], 500, valign="AlignTop"))
    donut[-1] = para("ERP hosting has led for nine months.", 214, 272, 152, 11, step=15)
    donut = donut[:-1] + donut[-1]
    kids += card("Traffic mix", 1032, 236, 384, 316, donut)

    # table
    rows = [("ERP Hosting · Cairo", "EG-1", 99.99, 72, "Healthy"), ("Business Email", "EU-2", 99.97, 48, "Healthy"),
            ("Cloud Platform", "EU-1", 99.92, 86, "Degraded"), ("CI/CD Pipelines", "EG-1", 99.95, 64, "Healthy"),
            ("Monitoring Stack", "ME-1", 99.71, 93, "Incident")]
    table = head("Service health", "Live status of hosted services", 752)
    table[0]["properties"]["width"] = 400
    table.append(button("View all", 640, 14, 92, 32, "ghost", size=13))
    table.append(rect("Header band", 1, 64, 750, 32, hx("F8FAFC")))
    for label, x, w, al in (("SERVICE", 20, 200, "AlignLeft"), ("REGION", 240, 90, "AlignLeft"), ("UPTIME", 330, 90, "AlignRight"),
                            ("LOAD", 460, 150, "AlignLeft"), ("STATUS", 630, 100, "AlignLeft")):
        table.append(t(label, x, 64, w, 32, 11, C["ink3"], 700, al))
    tone = {"Healthy": "green", "Degraded": "amber", "Incident": "danger"}
    for i, (name, region, up, load, status) in enumerate(rows):
        y = 96 + i * 43
        bar_color = C["danger"] if load > 90 else C["amber"] if load > 80 else C["blue"]
        table += [frame("Service icon", 20, y + 8, 28, 28, C["soft"], [ic("box", "slate", 6, 6, 16)], 6),
                  t(name, 56, y, 180, 43, 13, weight=600), t(region, 240, y, 80, 43, 13, C["ink2"]),
                  t(f"{up:.2f}%", 330, y, 90, 43, 13, align="AlignRight"),
                  rect("Load track", 460, y + 18, 110, 8, C["soft"], 4), rect("Load fill", 460, y + 18, round(110 * load / 100, 1), 8, bar_color, 4),
                  t(f"{load}%", 576, y, 44, 43, 12, C["ink2"], 600, "AlignRight"),
                  chip(status, 630, y + 10, 96, tone[status], 24)]
        if i < len(rows) - 1:
            table.append(rect("Row line", 20, y + 42, 712, 1, C["line"]))
    kids += card("Service health", X0, 568, 752, 312, table)

    # heatmap
    heat = head("Alerts by hour", "Last 7 days  ·  local time", 384)
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    for r, day in enumerate(days):
        heat.append(t(day, 16, 70 + r * 26, 32, 22, 11, C["ink3"], 500))
        for c in range(12):
            hour = c * 2 + 1
            v = max(0.0, math.sin((hour - 6) / 24 * math.pi * 2 - math.pi / 6)) * (0.45 if r >= 5 else 1.0)
            v = min(1.0, 0.08 + v * 0.85 + (0.25 if (r, c) in ((2, 6), (3, 7), (0, 5)) else 0))
            heat.append(rect(f"Cell {day} {hour}h", 52 + c * 26, 70 + r * 26, 22, 22, hx("2563EB", round(v, 2)), 4))
    for c in range(0, 12, 2):
        heat.append(t(f"{c * 2:02d}", 52 + c * 26, 254, 22, 14, 10, C["ink3"], 500, "AlignHCenter"))
    heat.append(t("Less", 52, 280, 34, 16, 10, C["ink3"], 500))
    for i, a in enumerate((0.08, 0.3, 0.55, 0.8, 1.0)):
        heat.append(rect("Legend cell", 88 + i * 18, 281, 14, 14, hx("2563EB", a), 3))
    heat.append(t("More", 184, 280, 40, 16, 10, C["ink3"], 500))
    heat.append(chip("Peak  Thu 14:00", 248, 276, 116, "blue", 24, size=11))
    kids += card("Alerts heatmap", 1032, 568, 384, 312, heat)
    return frame("02 · Analytics dashboard", 1360, 0, W, H, C["bg"], kids)


# ------------------------------------------------------------------ 3. UI kit
def ui_kit():
    W, H = 1440, 900
    kids = [logo("brand", 32, 26, 32), t("Zinnovates UI kit", 72, 22, 400, 28, 22, weight=700),
            t("Every control below is drawn from Clate shapes, text and SVG assets", 72, 50, 600, 18, 12, C["ink2"])]
    seg = frame("Theme switch", 1100, 28, 160, 36, C["white"], [rect("Selected", 4, 4, 76, 28, C["navy"], 6),
                                                                 ic("sun", "white", 14, 9, 18), t("Light", 36, 4, 44, 28, 13, C["white"], 600),
                                                                 t("Dark", 80, 4, 76, 28, 13, C["ink2"], 600, "AlignHCenter")], 8, C["line"])
    kids += [seg, button("Export tokens", 1272, 26, 136, 40, "primary", icon="download", size=13)]
    cols = [32 + i * 464 for i in range(3)]
    W3 = 448

    # A buttons
    a = head("Buttons", "Primary, secondary, ghost, danger, disabled, loading, icon", W3)
    a += [button("Primary", 20, 76, 120), button("Secondary", 152, 76, 120, style="secondary"),
          button("Ghost", 284, 76, 100, style="ghost"), button("Delete", 20, 128, 120, style="danger", icon="x"),
          button("Disabled", 152, 128, 120, style="disabled")]
    load = frame("Button loading", 284, 128, 144, 40, C["blue"], [*arc_nodes("Spinner", 14, 12, 16, 70, C["white"], hx("FFFFFF", 0.3), 0.7, 0),
                                                                  t("Saving…", 40, 0, 96, 40, 14, C["white"], 600)], 8)
    a.append(load)
    for i, (icon, fill, color, edge) in enumerate((("plus", C["blue"], "white", None), ("settings", C["white"], "slate", C["muted"]),
                                                   ("bell", C["white"], "slate", C["muted"]), ("x", C["danger_l"], "danger", None))):
        b = frame(f"Icon button {icon}", 20 + i * 52, 184, 40, 40, fill, [ic(icon, color, 10, 10, 20)], 20, edge)
        if icon == "bell":
            b["children"].append(ellipse("Badge", 26, 6, 8, 8, C["red"]))
        a.append(b)
    a.append(button("Download", 232, 184, 140, 40, "secondary", icon="download"))
    a += [button("Small", 20, 244, 76, 28, size=12), button("Medium", 108, 240, 96, 36, size=13), button("Large", 216, 234, 124, 48, size=15)]
    group = frame("Button group", 20, 304, 270, 40, C["white"], [], 8, C["muted"])
    for i, label in enumerate(["Day", "Week", "Month"]):
        if label == "Week":
            group["children"].append(rect("Selected", i * 90, 0, 90, 40, C["blue_l"]))
        group["children"].append(t(label, i * 90, 0, 90, 40, 13, C["blue"] if label == "Week" else C["ink"], 600, "AlignHCenter"))
        if i:
            group["children"].append(rect("Divider", i * 90, 0, 1, 40, C["muted"]))
    a.append(group)
    kids += card("Buttons", cols[0], 96, W3, 420, a)

    # B inputs
    b = head("Text fields", "Default, focus, error, disabled, search, select, stepper", W3)
    b += field("Full name", "Sample User", 20, 72, 196)
    b += field("Email", "ops@zinnovates.com", 232, 72, 196, "focus")
    b += field("Password", "••••••", 20, 148, 196, "error", hint="At least 12 characters")
    b += field("Workspace", "production-eu-1", 232, 148, 196, "disabled")
    b += field("Search", "Find a service", 20, 236, 196, icon="search")
    b += field("Region", "EG-1 · Cairo", 232, 236, 196, "focus", chevron=True)
    b += [t("Quantity", 20, 312, 196, 18, 12, C["ink2"], 600),
          frame("Stepper", 20, 332, 196, 40, C["white"], [
              frame("Minus", 0, 0, 44, 40, C["soft"], [ic("minus", "slate", 12, 10, 20)], 0),
              t("3 servers", 44, 0, 108, 40, 14, weight=600, align="AlignHCenter"),
              frame("Plus", 152, 0, 44, 40, C["soft"], [ic("plus", "slate", 12, 10, 20)], 0)], 8, C["muted"])]
    menu_items = [("EG-1 · Cairo", "selected"), ("EU-1 · Frankfurt", "hover"), ("ME-1 · Dubai", "")]
    menu = frame("Dropdown menu", 232, 302, 196, 104, C["white"], [], 10, C["line"])
    for i, (label, state) in enumerate(menu_items):
        y = 4 + i * 32
        if state:
            menu["children"].append(rect("Row highlight", 4, y, 188, 32, C["blue_l"] if state == "selected" else C["soft"], 6))
        menu["children"].append(t(label, 14, y, 140, 32, 13, C["blue"] if state == "selected" else C["ink"], 600 if state else 400))
        if state == "selected":
            menu["children"].append(ic("check", "blue", 164, y + 8, 16))
    b += [rect("Menu shadow", 232, 307, 196, 104, hx("0F172A", 0.08), 10), menu]
    kids += card("Text fields", cols[1], 96, W3, 420, b)

    # C selection
    c = head("Selection", "Checkbox, radio, switch, slider, rating", W3)
    for i, (state, label) in enumerate((("on", "Email alerts"), ("off", "SMS alerts"), ("mixed", "Weekly digest (some)"))):
        c += checkbox(20, 80 + i * 34, state, label)
    for i, (on, label) in enumerate(((True, "Daily"), (False, "Weekly"), (False, "Monthly"))):
        c += radio(250, 80 + i * 34, on, label)
    for i, (on, enabled, label) in enumerate(((True, True, "Auto-scale"), (False, True, "Maintenance mode"), (True, False, "Locked by admin"))):
        y = 190 + i * 38
        c += [toggle(20, y, on, enabled), t(label, 76, y - 2, 200, 28, 13, C["ink"] if enabled else C["ink3"])]
        if not enabled:
            c.append(ic("lock", "ink3", 210, y + 2, 16))
    c += [t("CPU alert threshold", 20, 308, 250, 20, 13, weight=600), t("75%", 368, 308, 60, 20, 13, C["blue"], 700, "AlignRight"),
          rect("Slider track", 20, 340, 408, 6, C["soft"], 3), rect("Slider fill", 20, 340, 306, 6, C["blue"], 3),
          ellipse("Slider thumb shadow", 315, 333, 22, 22, hx("2563EB", 0.18)),
          ellipse("Slider thumb", 315, 332, 22, 22, C["white"], C["blue"], 2),
          t("0%", 20, 352, 40, 16, 10, C["ink3"]), t("100%", 388, 352, 40, 16, 10, C["ink3"], 400, "AlignRight")]
    assert 306 / 408 == 0.75
    for i in range(5):
        c.append(star(20 + i * 28, 380, 22, C["amber"] if i < 4 else C["line"]))
    c.append(t("4.0  ·  128 reviews", 168, 380, 200, 22, 12, C["ink2"], 500))
    kids += card("Selection", cols[2], 96, W3, 420, c)

    # D feedback
    d = head("Feedback", "Alerts, progress, skeleton loading", W3)
    for i, (tone, icon, msg) in enumerate((("blue", "info", "Maintenance window Sat 02:00–04:00"),
                                           ("amber", "alert", "Disk usage 86% on EU-1"),
                                           ("green", "check", "Nightly backup completed in 4 min"))):
        fill, ink, icolor = TONES[tone]
        d.append(frame(f"Alert {tone}", 20, 70 + i * 50, 408, 42, fill,
                       [rect("Accent", 0, 0, 4, 42, ink, 2), ic(icon, icolor, 14, 11, 20), t(msg, 44, 0, 356, 42, 13, ink, 600)], 8))
    d += [t("Migration progress", 20, 228, 250, 20, 13, weight=600), t("62%", 270, 228, 50, 20, 13, C["blue"], 700, "AlignRight"),
          rect("Progress track", 20, 256, 300, 8, C["soft"], 4), rect("Progress fill", 20, 256, 186, 8, C["blue"], 4),
          *arc_nodes("Ring", 352, 216, 64, 62, C["blue"], C["soft"], 0.78),
          t("62%", 352, 216, 64, 64, 14, weight=700, align="AlignHCenter")]
    assert round(186 / 300 * 100) == 62
    d += [ellipse("Skeleton avatar", 20, 288, 36, 36, C["soft"]), rect("Skeleton line", 68, 292, 240, 10, C["soft"], 5),
          rect("Skeleton line", 68, 310, 160, 10, C["soft"], 5)]
    kids += card("Feedback", cols[0], 532, W3, 340, d)

    # E navigation
    e = head("Navigation", "Tabs, breadcrumb, steps, pagination", W3)
    tabs = ["Overview", "Metrics", "Logs", "Settings"]
    e.append(rect("Tab baseline", 20, 105, 408, 1, C["line"]))
    for i, label in enumerate(tabs):
        e.append(t(label, 20 + i * 96, 70, 90, 34, 13, C["blue"] if i == 0 else C["ink2"], 700 if i == 0 else 500, "AlignHCenter"))
    e.append(rect("Tab underline", 20, 103, 90, 3, C["blue"], 2))
    e += [t("Home", 20, 122, 44, 22, 13, C["ink2"]), t("/", 64, 122, 16, 22, 13, C["ink3"], 400, "AlignHCenter"),
          t("Services", 80, 122, 64, 22, 13, C["ink2"]), t("/", 144, 122, 16, 22, 13, C["ink3"], 400, "AlignHCenter"),
          t("ERP Hosting", 160, 122, 120, 22, 13, weight=700)]
    steps = [("Plan", "done"), ("Migrate", "done"), ("Verify", "now"), ("Go live", "next")]
    for i, (label, state) in enumerate(steps):
        x = 40 + i * 120
        if i:
            e.append(rect("Step connector", x - 92, 179, 84, 2, C["green"] if state != "next" else C["line"], 1))
        if state == "done":
            e.append(frame(f"Step {label}", x - 14, 166, 28, 28, C["green"], [ic("check", "white", 6, 6, 16)], 14))
        elif state == "now":
            e.append(frame(f"Step {label}", x - 14, 166, 28, 28, C["white"], [t(str(i + 1), 0, 0, 28, 28, 13, C["blue"], 700, "AlignHCenter")], 14, C["blue"], 2))
        else:
            e.append(frame(f"Step {label}", x - 14, 166, 28, 28, C["soft"], [t(str(i + 1), 0, 0, 28, 28, 13, C["ink3"], 700, "AlignHCenter")], 14))
        e.append(t(label, x - 40, 200, 80, 18, 12, C["ink"] if state != "next" else C["ink3"], 600 if state == "now" else 500, "AlignHCenter"))
    for i, label in enumerate(["‹", "1", "2", "3", "…", "12", "›"]):
        on = label == "2"
        e.append(frame(f"Page {label}", 20 + i * 42, 262, 34, 34, C["blue"] if on else C["white"],
                       [t(label, 0, 0, 34, 34, 13, C["white"] if on else C["ink"], 600, "AlignHCenter")], 8, None if on else C["line"]))
    e.append(t("Showing 11–20 of 118", 318, 262, 110, 34, 11, C["ink2"], 500, "AlignRight"))
    kids += card("Navigation", cols[1], 532, W3, 340, e)

    # F data display
    f = head("Data display", "Avatars, tags, badges, tooltip, shape primitives", W3)
    for i, (ini, color) in enumerate((("SA", C["blue"]), ("MK", C["violet"]), ("LR", C["green"]), ("NH", C["amber"]))):
        f.append(frame(f"Avatar {ini}", 20 + i * 26, 72, 36, 36, color, [t(ini, 0, 0, 36, 36, 12, C["white"], 700, "AlignHCenter")], 18, C["white"], 2))
    f.append(frame("Avatar more", 124, 72, 36, 36, C["soft"], [t("+5", 0, 0, 36, 36, 12, C["ink2"], 700, "AlignHCenter")], 18, C["white"], 2))
    f += [frame("Avatar online", 184, 72, 36, 36, C["navy"], [t("ZS", 0, 0, 36, 36, 12, C["white"], 700, "AlignHCenter")], 18),
          ellipse("Presence", 210, 98, 12, 12, C["green"], C["white"], 2), t("Online", 228, 72, 80, 36, 12, C["ink2"], 500),
          chip("12", 316, 78, 32, "danger", 24, size=11), chip("New", 356, 78, 48, "blue", 24, size=11)]
    x = 20
    for label, tone in (("ERP", "blue"), ("Cloud", "violet"), ("Security", "danger"), ("DevOps", "amber")):
        w = 18 + len(label) * 8
        f.append(chip(label, x, 128, w, tone, 26))
        x += w + 8
    f.append(frame("Tag removable", x, 128, 96, 26, C["white"], [t("EG-1", 10, 0, 50, 26, 12, C["ink"], 600),
                                                                 ic("x", "slate", 70, 6, 14)], 13, C["muted"]))
    f += [button("Copy link", 20, 176, 112, 36, "secondary", size=13),
          rect("Tooltip pointer", 141, 189, 10, 10, C["navy"]),
          frame("Tooltip", 146, 178, 150, 32, C["navy"], [t("Copied to clipboard", 0, 0, 150, 32, 12, C["white"], 600, "AlignHCenter")], 6)]
    f[-2]["properties"]["rotation"] = 45
    f += [polygon(20, 236, 52, 6, C["blue_l"], C["blue"]), polygon(84, 236, 52, 3, C["amber_l"], C["amber"]),
          star(148, 236, 52, C["violet"])]
    pie = ellipse("Pie", 212, 236, 52, 52, C["green"])
    pie["properties"].update(startAngle=0, sweepAngle=270)
    f += [ellipse("Pie rest", 212, 236, 52, 52, C["green_l"]), pie,
          t("Polygon · triangle · star · arc", 280, 236, 150, 52, 11, C["ink2"], 500)]
    f[-1] = para("RegularPolygon, Star and Ellipse arcs, all native shapes", 280, 240, 150, 11, step=15)
    f = f[:-1] + f[-1]
    kids += card("Data display", cols[2], 532, W3, 340, f)
    return frame("03 · UI kit", 0, 1000, W, H, C["bg"], kids)


# ------------------------------------------------------------------ 4. settings + modal + toasts
def settings():
    W, H = 1280, 800
    top = frame("Top bar", 0, 0, W, 56, C["white"], [logo("brand", 20, 14, 28), t("Workspace settings", 60, 0, 300, 56, 16, weight=700),
                                                    chip("Production", 236, 16, 96, "danger", 24), rect("Bar line", 0, 55, W, 1, C["line"])])
    nav = [t("SETTINGS", 24, 76, 180, 16, 11, C["ink3"], 700)]
    for i, label in enumerate(["General", "Members", "Billing", "Integrations", "Security", "Danger zone"]):
        y = 100 + i * 40
        if label == "Danger zone":
            nav.append(rect("Active", 12, y, 196, 36, C["danger_l"], 8))
        nav.append(t(label, 28, y, 170, 36, 14, C["danger"] if label == "Danger zone" else C["ink2"], 600 if label == "Danger zone" else 500))
    form = head("General", "Name, region and defaults for this workspace", 940)
    form += field("Workspace name", "Sample Workspace", 20, 76, 430)
    form += field("Default region", "EU-1 · Frankfurt", 470, 76, 430, chevron=True)
    form += [toggle(20, 160, True), t("Require two-factor sign-in", 76, 156, 300, 32, 14),
             toggle(470, 160, False), t("Allow public status page", 526, 156, 300, 32, 14)]
    danger = [t("Danger zone", 20, 16, 400, 24, 16, C["danger"], 700),
              t("Removes every service, database and backup in this environment.", 20, 40, 600, 18, 12, C["ink2"]),
              button("Delete environment", 740, 24, 180, 40, "danger", icon="x", size=13)]
    kids = [top, frame("Settings nav", 0, 56, 220, H - 56, C["white"], nav), rect("Nav line", 219, 56, 1, H - 56, C["line"]),
            *card("General form", 244, 80, 940, 220, form, shadow=False),
            frame("Danger card", 244, 316, 940, 88, C["white"], danger, 12, hx("DC2626", 0.35)),
            rect("Scrim", 0, 0, W, H, hx("0B1B33", 0.55))]
    mx, my, mw, mh = 380, 214, 520, 372
    msg = para("This permanently removes 14 services, 3 databases and every backup older than 30 days. "
               "Members lose access at once. This cannot be undone.", 88, 58, 408, 13, step=19)
    stats = frame("Impact", 24, 128, 472, 64, C["soft"], [], 10)
    for i, (num, label) in enumerate((("14", "services"), ("3", "databases"), ("212 GB", "backups"))):
        stats["children"] += [t(num, 16 + i * 152, 8, 140, 28, 20, weight=700), t(label, 16 + i * 152, 36, 140, 18, 12, C["ink2"], 500)]
    modal = [frame("Alert icon", 24, 24, 48, 48, C["danger_l"], [ic("alert", "danger", 12, 12, 24)], 24),
             t("Delete production-eu-1?", 88, 24, 400, 30, 18, weight=700), *msg, stats,
             t("Type the environment name to confirm", 24, 208, 472, 18, 12, C["ink2"], 600),
             *field("", "production-eu", 24, 230, 472, "error"),
             ic("alert", "danger", 24, 276, 14), t("The name does not match production-eu-1", 44, 274, 440, 18, 11, C["danger"], 500),
             rect("Footer line", 0, 304, mw, 1, C["line"]),
             button("Cancel", 270, 318, 110, 40, "secondary"), button("Delete", 390, 318, 106, 40, "danger_off")]
    kids += [rect("Modal shadow", mx, my + 8, mw, mh, hx("000000", 0.18), 16), frame("Confirm dialog", mx, my, mw, mh, C["white"], modal, 16)]
    for i, (tone, icon, title, sub) in enumerate((("green", "check", "Backup started", "Snapshot sb-2026-12-07 is queued"),
                                                  ("blue", "info", "2 members invited", "They will get an email in a minute"))):
        fill, ink, icolor = TONES[tone]
        y = 72 + i * 76
        kids.append(frame(f"Toast {title}", W - 364, y, 340, 64, C["white"], [
            rect("Accent", 0, 0, 4, 64, ink, 2), frame("Toast icon", 16, 16, 32, 32, fill, [ic(icon, icolor, 7, 7, 18)], 16),
            t(title, 60, 12, 240, 20, 13, weight=700), t(sub, 60, 32, 240, 18, 12, C["ink2"]), ic("x", "slate", 312, 12, 16)], 10, C["line"]))
    return frame("04 · Settings with dialog", 1520, 1000, W, H, C["bg"], kids)


# ------------------------------------------------------------------ 5. HMI panel (dark)
def hmi():
    W, H = 800, 480
    D = dict(bg=hx("070C18"), panel=hx("101A2E"), edge=hx("FFFFFF", 0.07), track=hx("1F2A44"), text=C["white"],
             dim=hx("FFFFFF", 0.6), faint=hx("FFFFFF", 0.35), cyan=hx("22D3EE"))
    kids = [radial(200, 250, 420, hx("12203B"), D["bg"]),
            logo("white", 16, 8, 20), t("Rack A-07  ·  EG-1 Cairo", 44, 6, 260, 24, 13, C["white"], 600),
            ic("bolt", "green", 548, 9, 18), t("Mains", 570, 6, 60, 24, 12, D["dim"], 500),
            frame("Alarm", 640, 6, 64, 24, hx("DC2626", 0.18), [ic("bell", "danger", 8, 4, 16), t("1", 30, 0, 26, 24, 12, hx("FCA5A5"), 700)], 12),
            t("14:32", 712, 6, 72, 24, 14, C["white"], 700, "AlignRight"), rect("Status line", 0, 36, W, 1, D["edge"])]
    cx, cy, R = 200, 250, 140
    temp, lo, hi = 27.4, 15, 45
    frac = (temp - lo) / (hi - lo)
    track = ellipse("Gauge track", cx - R, cy - R, 2 * R, 2 * R, D["track"])
    track["properties"].update(innerArcRatio=0.86, startAngle=225, sweepAngle=270)  # 225 = 7:30
    value = ellipse("Gauge value", cx - R, cy - R, 2 * R, 2 * R, C["amber"])
    value["properties"].update(innerArcRatio=0.86, startAngle=225, sweepAngle=round(270 * frac, 1))
    kids += [track, value]
    for i in range(31):
        ang = math.radians(135 + i * 9)
        major = i % 5 == 0
        w, h, r = (3, 12, 112) if major else (2, 7, 114)
        tick = rect("Tick", round(cx + r * math.cos(ang) - w / 2, 1), round(cy + r * math.sin(ang) - h / 2, 1), w, h,
                    hx("FFFFFF", 0.5 if major else 0.22), 1)
        tick["properties"]["rotation"] = round(135 + i * 9 + 90, 1)
        kids.append(tick)
    end = math.radians(135 + 270 * frac)
    mid = R * (1 + 0.86) / 2
    kids += [ellipse("Value marker", round(cx + mid * math.cos(end) - 9, 1), round(cy + mid * math.sin(end) - 9, 1), 18, 18,
                     C["white"], C["amber"], 3),
             t("INLET TEMPERATURE", cx - 100, cy - 70, 200, 18, 11, D["dim"], 700, "AlignHCenter"),
             t(f"{temp}", cx - 100, cy - 48, 200, 64, 56, C["white"], 700, "AlignHCenter"),
             t("°C", cx - 100, cy + 16, 200, 20, 14, D["dim"], 600, "AlignHCenter"),
             chip("Above target +0.4", cx - 74, cy + 44, 148, "amber", 26, icon="alert", size=12),
             t(f"{lo}°", round(cx - R * 0.7071 - 20, 1), round(cy + R * 0.7071 + 6, 1), 40, 18, 11, D["faint"], 600, "AlignHCenter"),
             t(f"{hi}°", round(cx + R * 0.7071 - 20, 1), round(cy + R * 0.7071 + 6, 1), 40, 18, 11, D["faint"], 600, "AlignHCenter")]
    assert abs(temp - 27.0 - 0.4) < 1e-9
    for i, (icon, label, val) in enumerate((("drop", "Humidity", "41%"), ("sun", "Dew point", "12.8°"), ("wind", "Airflow", "1,920"))):
        x = 24 + i * 120
        kids.append(frame(f"Stat {label}", x, 404, 110, 60, D["panel"], [ic(icon, "cyan", 10, 10, 16),
                                                                         t(label, 32, 8, 74, 20, 11, D["dim"], 500),
                                                                         t(val, 10, 30, 96, 24, 17, C["white"], 700)], 10, D["edge"]))
    # power
    draw_kw, budget = 4.82, 7.5
    lit = round(20 * draw_kw / budget)
    assert lit == 13
    power = [t("POWER DRAW", 16, 12, 200, 16, 11, D["dim"], 700), t("4.82 kW", 16, 30, 200, 36, 28, C["white"], 700),
             t(f"of {budget} kW budget  ·  {draw_kw / budget * 100:.0f}%", 200, 40, 188, 20, 12, D["dim"], 500, "AlignRight")]
    for i in range(20):
        color = (C["green"] if i < 11 else C["amber"]) if i < lit else D["track"]
        power.append(rect(f"Segment {i + 1}", 16 + i * 18.6, 80, 14, 22, color, 3))
    kids.append(frame("Power card", 380, 52, 404, 120, D["panel"], power, 12, D["edge"]))
    # cooling
    cool = [t("COOLING", 16, 12, 200, 16, 11, D["dim"], 700)]
    seg = frame("Cooling mode", 200, 8, 188, 30, D["track"], [], 8)
    for i, label in enumerate(["Eco", "Auto", "Boost"]):
        if label == "Auto":
            seg["children"].append(rect("Selected", 2 + i * 61.3, 2, 61.3, 26, C["blue"], 6))
        seg["children"].append(t(label, 2 + i * 61.3, 2, 61.3, 26, 12, C["white"] if label == "Auto" else D["dim"], 600, "AlignHCenter"))
    cool.append(seg)
    for i, pct in enumerate((62, 64, 71)):
        x = 16 + i * 128
        cool += [*arc_nodes(f"Fan {i + 1}", x, 50, 64, pct, D["cyan"], D["track"], 0.8),
                 ic("fan", "white", x + 22, 72, 20), t(f"Fan {i + 1}", x + 72, 58, 50, 18, 12, D["dim"], 500),
                 t(f"{pct}%", x + 72, 76, 50, 24, 18, C["white"], 700)]
    kids.append(frame("Cooling card", 380, 184, 404, 132, D["panel"], cool, 12, D["edge"]))
    # controls
    ctrl = [t("CONTROLS", 16, 12, 200, 16, 11, D["dim"], 700),
            toggle(16, 40, True, color=C["green"]), ic("lock", "white", 70, 42, 18), t("Door locked", 94, 36, 110, 28, 13, C["white"], 500),
            toggle(16, 76, False), t("Aisle lights", 70, 72, 120, 28, 13, D["dim"], 500),
            t("Setpoint", 210, 36, 100, 20, 12, D["dim"], 500), t("25 °C", 318, 36, 70, 20, 13, C["white"], 700, "AlignRight"),
            rect("Setpoint track", 210, 66, 178, 6, D["track"], 3), rect("Setpoint fill", 210, 66, 89, 6, D["cyan"], 3),
            ellipse("Setpoint thumb", 289, 59, 20, 20, C["white"]),
            button("Silence", 210, 84, 84, 36, "secondary", size=13), button("E-stop", 300, 84, 96, 36, "danger", icon="alert", size=13)]
    ctrl[-2]["properties"]["fillColor"] = D["track"]
    ctrl[-2]["properties"]["strokeColor"] = D["edge"]
    ctrl[-2]["children"][0]["properties"]["color"] = C["white"]
    kids.append(frame("Controls card", 380, 328, 404, 136, D["panel"], ctrl, 12, D["edge"]))
    return frame("05 · HMI rack panel (800×480)", 2880, 0, W, H, D["bg"], kids)


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--logo", help="an SVG whose first <path> is the brand mark (single colour)")
    ap.add_argument("--viewbox", help="crop for the mark, 'x y w h'")
    ap.add_argument("--page", default="Showcase · clate-qml-designer")
    ap.add_argument("--out", default=str(Path.cwd() / "showcase-renders"))
    ap.add_argument("--dry-run", action="store_true", help="build and check only; do not touch Clate")
    o = ap.parse_args()
    if o.logo:
        load_logo(o.logo, o.viewbox)
    frames = [splash(), dashboard(), ui_kit(), settings(), hmi()]
    problems = check_layout(frames)
    print("check_layout:", "clean" if not problems else f"{len(problems)} problems")
    for p in problems:
        print("  ", p)
    if o.dry_run:
        return
    out = Path(o.out)
    print("assets:", resolve_assets(frames, out / "assets"))
    page_id, created = draw_page(o.page, frames)
    print("page", page_id, "frames", created)
    for path in render_page(o.page, "screen", out):
        print(path)


if __name__ == "__main__":
    main()
