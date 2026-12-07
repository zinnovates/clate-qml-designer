#!/usr/bin/env python3
"""Draw and render designs in Qt Clate through its local MCP server (standard library only).

أداة صغيرة لرسم التصميمات في Clate وتصويرها، على نفس الجهاز فقط.

CLI:
  clate_kit.py status                     find the server (ports 26700-26719, paths / and /mcp)
  clate_kit.py tools                      list tool names
  clate_kit.py schema NAME                print one tool's live input schema
  clate_kit.py call NAME [ARGS.json]      call a tool; images are saved to --out
  clate_kit.py pages                      page names and root node ids
  clate_kit.py render "PAGE" [PREFIX]     render every top frame of a page (twice, with retries) to --out
  clate_kit.py check DRAFT.json           lint a list of nodes for overflow before drawing

Library (import from a drawing script):
  from clate_kit import frame, rect, text, lines, text_input, ellipse, image, linear_gradient, add_svg_assets,
                        draw_page, render_page, render_node, check_layout, mirror_rtl,
                        get_tree, find_nodes, set_props, tool
"""
import argparse
import base64
import copy
import json
import sys
import tempfile
import textwrap
import time
import urllib.error
import urllib.request
from pathlib import Path

PORTS = range(26700, 26720)
PATHS = ("/", "/mcp")  # the root answered on Clate 0.6.0; some client configs use /mcp
CLEAR = "#00000000"
OUT = Path(tempfile.gettempdir()) / "clate-renders"
# Loopback only: never route design content through a proxy.
_HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
_URL = None


# ------------------------------------------------------------------ transport
def _rpc(url, method, params, timeout=120):
    request = urllib.request.Request(
        url,
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode(),
        {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
         "MCP-Protocol-Version": "2025-06-18"},
    )
    with _HTTP.open(request, timeout=timeout) as response:
        reply = json.load(response)
    if "error" in reply:
        raise RuntimeError(f"Clate error: {json.dumps(reply['error'])}")
    return reply["result"]


def find_server():
    """Return (url, serverInfo). Clate must be running; Settings > Enable MCP Server must be on."""
    global _URL
    hello = {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "clate-kit", "version": "1"}}
    for port in PORTS:
        for path in PATHS:
            url = f"http://127.0.0.1:{port}{path}"
            try:
                info = _rpc(url, "initialize", hello, timeout=3)["serverInfo"]
            except (urllib.error.URLError, OSError, ValueError, KeyError, RuntimeError):
                continue
            if info.get("name", "").startswith("Clate"):
                _URL = url
                return url, info
    raise SystemExit("No Clate MCP server on 127.0.0.1:26700-26719. Ask the user to start Clate with a project "
                     "open (Welcome > Clate > Settings > Enable MCP Server).")


def call_raw(name, arguments=None):
    if _URL is None:
        find_server()
    return _rpc(_URL, "tools/call", {"name": name, "arguments": arguments or {}})


def tool(name, arguments=None):
    """Call a tool and return its first text block parsed as JSON (or the raw text)."""
    result = call_raw(name, arguments)
    texts = [item.get("text", "") for item in result.get("content", []) if item.get("type") == "text"]
    if result.get("isError"):
        raise RuntimeError(f"{name} failed: {' '.join(texts)}")
    try:
        return json.loads(texts[0]) if texts else {}
    except ValueError:
        return texts[0]


# ------------------------------------------------------------------ node builders
def frame(name, x, y, w, h, fill=CLEAR, kids=(), radius=0, stroke=None, stroke_width=1):
    """A RectangleShape that can hold children ("kind": "frame"). Each top frame on a page is one screen/export file."""
    return {"typeName": "QtQuick.Shapes.DesignHelpers.RectangleShape", "displayName": name, "kind": "frame",
            "properties": {"x": x, "y": y, "width": w, "height": h, "fillColor": fill, "radius": radius,
                           "strokeColor": stroke or CLEAR, "strokeWidth": stroke_width if stroke else 0},
            "children": [copy.deepcopy(k) for k in kids]}


def rect(name, x, y, w, h, fill, radius=0, stroke=None, stroke_width=1):
    """A leaf rectangle (divider, bar, swatch). Use frame() when it needs children."""
    node = frame(name, x, y, w, h, fill, (), radius, stroke, stroke_width)
    node["kind"] = "object"
    del node["children"]
    return node


def ellipse(name, x, y, w, h, fill, stroke=None, stroke_width=1):
    return {"typeName": "QtQuick.Shapes.DesignHelpers.EllipseShape", "displayName": name, "kind": "object",
            "properties": {"x": x, "y": y, "width": w, "height": h, "fillColor": fill,
                           "strokeColor": stroke or CLEAR, "strokeWidth": stroke_width if stroke else 0}}


def text(value, x, y, w, h, size=13, color="#ff1b2430", weight=400, align="AlignLeft", valign="AlignVCenter",
         family=None):
    """One line of text. Clate does not wrap: use lines() for paragraphs. Colours are #RRGGBB or #AARRGGBB."""
    props = {"text": value, "x": x, "y": y, "width": w, "height": h, "color": color, "font.pixelSize": size,
             "font.weight": weight, "horizontalAlignment": align, "verticalAlignment": valign}
    if family:
        props["font.family"] = family
    return {"typeName": "QtQuick.Text", "displayName": (value[:40] or "Text"), "kind": "object", "properties": props}


def lines(value, x, y, w, size=12, color="#ff1b2430", weight=400, step=None, chars=None, family=None):
    """A paragraph as one text node per line. chars defaults to width / (0.52 * size), a safe Latin estimate."""
    step = step or round(size * 1.45)
    chars = chars or max(8, int(w / (0.52 * size)))
    return [text(part, x, y + i * step, w, step + 2, size, color, weight, family=family)
            for i, part in enumerate(textwrap.wrap(value, chars))]


def text_input(value, x, y, w, h, size=14, color="#ff1b2430", family=None):
    """An editable field's text (QtQuick.TextInput). Put it inside a frame() that draws the field box."""
    node = text(value, x, y, w, h, size, color, family=family)
    node["typeName"], node["displayName"] = "QtQuick.TextInput", f"Input {value[:30]}"
    del node["properties"]["font.weight"]
    return node


def linear_gradient(stops, x1=0, y1=0, x2=None, y2=0, width=100):
    """A child spec that fills its parent shape's fillGradient. stops: [(position 0-1, '#AARRGGBB'), ...].
    Coordinates are in the parent's pixels; x2 defaults to `width` (left-to-right)."""
    return {"typeName": "QtQuick.Shapes.LinearGradient", "displayName": "Fill gradient", "propertyName": "fillGradient",
            "properties": {"x1": x1, "y1": y1, "x2": width if x2 is None else x2, "y2": y2},
            "children": [{"typeName": "QtQuick.GradientStop", "displayName": f"Stop {pos}",
                          "properties": {"position": pos, "color": color}} for pos, color in stops]}


def image(name, asset_id, x, y, w, h):
    """An image; source must be a project asset id (from add_svg_assets or list_assets), never a path or URL."""
    return {"typeName": "QtQuick.Image", "displayName": name, "kind": "object",
            "properties": {"x": x, "y": y, "width": w, "height": h, "source": {"asset": asset_id}}}


def add_svg_assets(files):
    """Import SVG/PNG files once and return {displayName: assetId}; reuses assets already in the project."""
    have = {a["displayName"]: a["assetId"] for a in tool("list_assets", {"mimeType": "image"}).get("assets", [])}
    changes = []
    for name, path in files.items():
        if name in have:
            continue
        subtype = "svg+xml" if str(path).endswith(".svg") else Path(path).suffix.lstrip(".").replace("jpg", "jpeg")
        changes.append({"op": "add_asset", "mimeType": "image", "mimeSubtype": subtype, "displayName": name,
                        "ref": name, "content": {"path": str(Path(path).resolve())}})
    if changes:
        for item in tool("apply_changes", {"changes": changes}).get("assets", []):
            have[item["ref"]] = item["assetId"]
    return {name: have[name] for name in files}


# ------------------------------------------------------------------ edit existing designs
def get_tree(node_id, depth=0):
    """The node and its subtree (get_node wraps it in {"tree": ...}). depth 0 = everything."""
    return tool("get_node", {"nodeId": node_id, "maxDepth": depth})["tree"]


def find_nodes(tree, display_name):
    """All nodes in a get_tree() result whose displayName matches exactly."""
    found = [tree] if tree.get("displayName") == display_name else []
    for child in tree.get("children", []):
        found += find_nodes(child, display_name)
    return found


def set_props(edits):
    """Apply {node_id: {property: value}} as one atomic, single-undo apply_changes."""
    changes = [{"op": "set_property", "objectId": node_id, "name": name, "value": value}
               for node_id, props in edits.items() for name, value in props.items()]
    return tool("apply_changes", {"changes": changes})


# ------------------------------------------------------------------ RTL
FLIP = {"AlignLeft": "AlignRight", "AlignRight": "AlignLeft"}
TEXT_TYPES = ("QtQuick.Text", "QtQuick.TextInput", "QtQuick.TextEdit")


def _placed(node):
    """True for nodes laid out on the canvas; property objects (gradients, stops) have no x/width."""
    props = node.get("properties", {})
    return not node.get("propertyName") and "x" in props and "width" in props


def mirror_rtl(node, keep=("Chart", "Logo")):
    """Right-to-left in place: children swap sides inside their parent and text alignment flips.

    Nodes whose displayName starts with a name in `keep` are moved but their insides are not mirrored
    (charts keep time left-to-right; logos are placed, never flipped)."""
    width = node["properties"]["width"]
    for child in node.get("children", []):
        if not _placed(child):
            continue
        props = child["properties"]
        props["x"] = round(width - props["x"] - props["width"], 2)
        if child["typeName"] in TEXT_TYPES and "horizontalAlignment" in props:
            props["horizontalAlignment"] = FLIP.get(props["horizontalAlignment"], props["horizontalAlignment"])
        if not child["displayName"].startswith(keep):
            mirror_rtl(child, keep)
    return node


# ------------------------------------------------------------------ checks
def check_layout(nodes, char_w=0.52):
    """Return problems a render usually shows too late: children outside their parent, text too long for its box."""
    problems = []

    def walk(node, path, parent):
        if not _placed(node):
            return
        p = node["properties"]
        here = f"{path}/{node.get('displayName', '?')}"
        if parent and (p["x"] < 0 or p["y"] < 0 or p["x"] + p["width"] > parent["width"] + 0.5
                       or p["y"] + p["height"] > parent["height"] + 0.5):
            problems.append(f"outside parent: {here}")
        if node["typeName"] in TEXT_TYPES and "text" in p:
            need = len(p["text"]) * char_w * p.get("font.pixelSize", 13)
            if need > p["width"] * 1.05:
                problems.append(f"text may overflow ({need:.0f}px > {p['width']}px): {here}")
        for child in node.get("children", []):
            walk(child, here, p)

    for node in nodes:
        walk(node, "", None)
    return problems


# ------------------------------------------------------------------ pages
def draw_page(title, frames, guard_page=None):
    """Create page `title` (or replace the root nodes of an existing page *you* drew) with `frames`, atomically.

    Place frames side by side yourself (e.g. x = i * (width + 60)). guard_page: a page name that must exist,
    to prove the expected project is open before writing."""
    pages = {p["name"]: p for p in tool("get_pages")["pages"]}
    if guard_page and guard_page not in pages:
        raise SystemExit(f"Expected page {guard_page!r} not found: wrong Clate project open?")
    old = []
    if title in pages:
        page_id, old = pages[title]["id"], pages[title]["rootNodeIds"]
    else:
        page_id = tool("create_page", {"displayName": title})["pageId"]
    changes = [{"op": "remove_node", "nodeId": n} for n in old]
    for f in frames:
        f = copy.deepcopy(f)
        f.update(op="create_object", parentId=page_id)
        changes.append(f)
    result = tool("apply_changes", {"changes": changes})
    return page_id, result.get("created", [])


def render_node(node_id, path, tries=5, wait=8):
    """Render one node to PNG. Retries while Clate returns no image (common right after drawing or a restart)."""
    for _ in range(tries):
        result = call_raw("get_instance_image", {"nodeId": node_id})
        for item in result.get("content", []):
            if item.get("type") == "image":
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(base64.b64decode(item["data"]))
                return path
        time.sleep(wait)
    raise RuntimeError(f"No image for node {node_id} after {tries} tries: is Clate hung? Ask the user to restart it.")


def render_page(title, prefix="render", out=OUT, settle=15):
    """Render each top frame of a page twice (the first pass can be half drawn) and return the PNG paths."""
    pages = {p["name"]: p for p in tool("get_pages")["pages"]}
    if title not in pages:
        raise SystemExit(f"No page named {title!r}")
    ids = pages[title]["rootNodeIds"]
    for n in ids:
        render_node(n, Path(out) / f".warmup_{n}.png")
    time.sleep(settle)
    paths = [render_node(n, Path(out) / f"{prefix}{i}.png") for i, n in enumerate(ids, 1)]
    for n in ids:
        (Path(out) / f".warmup_{n}.png").unlink(missing_ok=True)
    return paths


# ------------------------------------------------------------------ CLI
def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["status", "tools", "schema", "call", "pages", "render", "check"])
    parser.add_argument("name", nargs="?")
    parser.add_argument("extra", nargs="?")
    parser.add_argument("--out", type=Path, default=OUT)
    o = parser.parse_args()
    if o.command in ("schema", "call", "render", "check") and not o.name:
        parser.error(f"{o.command} needs an argument")
    if o.command == "check":
        problems = check_layout(json.loads(Path(o.name).read_text(encoding="utf-8")))
        print("\n".join(problems) or "no problems found")
        sys.exit(1 if problems else 0)
    url, info = find_server()
    if o.command == "status":
        print(f"{info['name']} {info.get('version', '?')} at {url}")
    elif o.command == "pages":
        for p in tool("get_pages")["pages"]:
            print(f"{p['name']}\t{p['id']}\t{p['rootNodeIds']}")
    elif o.command == "render":
        print("\n".join(str(p) for p in render_page(o.name, o.extra or "render", o.out)))
    elif o.command == "call":
        args = json.loads(Path(o.extra).read_text(encoding="utf-8")) if o.extra else {}
        result = call_raw(o.name, args)
        for item in result.get("content", []):
            if item["type"] == "image":
                o.out.mkdir(parents=True, exist_ok=True)
                handle, path = tempfile.mkstemp(prefix=f"{o.name}_", suffix=".png", dir=o.out)
                with open(handle, "wb") as fh:
                    fh.write(base64.b64decode(item["data"]))
                print(f"image: {path}")
            else:
                print(item.get("text", ""))
        sys.exit(1 if result.get("isError") else 0)
    else:
        tools = _rpc(url, "tools/list", {})["tools"]
        if o.command == "tools":
            print("\n".join(t["name"] for t in tools))
        else:
            match = [t for t in tools if t["name"] == o.name]
            if not match:
                sys.exit(f"Unknown tool: {o.name}")
            print(json.dumps(match[0]["inputSchema"], indent=1))


if __name__ == "__main__":
    main()
