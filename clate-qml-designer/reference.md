# Clate MCP reference (0.6.0 beta)

Sources: [tool reference](https://doc.qt.io/clate/docs/ai/mcp-tool-reference),
[what an AI can do](https://doc.qt.io/clate/docs/ai/what-an-ai-can-do), [server](https://doc.qt.io/clate/docs/ai/mcp-server),
[export](https://doc.qt.io/clate/docs/preview-and-export/export-to-qml) (© The Qt Company Ltd, checked 7 December
2026), the companion `clate-qml-design` skill file, and the **live schema of Clate 0.6.0** read and exercised on
7 December 2026 (Linux). The live schema is more complete than the docs (more ops, types and properties): on a
new version, **`clate_kit.py schema apply_changes` wins** over this page.

## Server

`Clate MCP Server`, JSON-RPC over HTTP POST on `127.0.0.1`, port 26700 or the next free one up to 26719 ("If
Clate reports no usable port was found, another process is holding ports 26700–26719", companion skill).
Path: the root `/` answered on 0.6.0; some client guides use `/mcp`; `clate_kit.py status` tries both.
Loopback only, no password, on by default (Welcome page > Clate > Settings > Enable MCP Server). Every tool needs
an open project, otherwise: "No project is open. Ask the user to open a project first." An AI cannot open or
switch projects. Each `apply_changes` call is one step in Clate's undo history; the user undoes with `Ctrl+Z` and redoes with `Ctrl+Y`.

## Tools

| Tool | Kind | Arguments | Returns |
|---|---|---|---|
| `get_pages` | Read | — | `pages: [{id, name, rootNodeIds}]`. **Call first**; a page `id` is the `parentId` for top-level objects |
| `get_active_page` | Read | — | `pageId` (absent if none), `displayName` |
| `get_selection` | Read | — | `nodeIds`; use whenever the user says "this" or "the selected item" |
| `get_node` | Read | `nodeId`, `maxDepth` (1 node, 2 +children, 0 all, default 4) | `{"tree": {id, displayName, typeName, kind, properties, children, truncated}}` (note the `tree` wrapper) |
| `create_page` | Adds | `displayName` | `pageId`; fails if the name exists |
| `apply_changes` | Changes | `changes: [{op, ...}]` | `created` (top-level ids), `assets` (`[{ref, assetId}]`), `removed`; all or nothing |
| `get_instance_image` | Read | `nodeId` | PNG scaled to 1024 px on the longest edge (an 800 px frame comes back 1024 wide), cropped to the node, plus `hasImage`, `width`, `height`; can be stale or empty; never measure from it (use `get_node`) |
| `list_assets` | Read | `mimeType` (e.g. `image`), `mimeSubtype`, `nameFilter` | `assets: [{assetId, displayName, mimeType, mimeSubtype}]` |
| `get_asset_image` | Read | `assetId` | PNG ≤1024 px |

Errors name the failing change and say why, e.g. `Change 1 of 1 ('set_property') failed: Cannot change property
'wrapMode' of 'Text': the designer cannot edit this property.` Nothing was applied.

## `apply_changes` ops

Required fields are from the live 0.6.0 schema (16 ops; the docs list 14).

| `op` | Required fields | Does |
|---|---|---|
| `create_object` | `typeName`, `displayName`, `parentId` (+ `kind`, `properties`, `children`) | create an object and its nested children under a page, frame or component |
| `create_object_before` | `typeName`, `displayName`, `beforeSibling` | create directly before an existing sibling |
| `create_property_object` | `typeName`, `objectId`, `propertyName`, `displayName` | fill an object-valued property (e.g. `fillGradient`); remove it with `remove_property`, not `remove_node` |
| `remove_node` | `nodeId` | remove a node and everything inside it (refused while referenced) |
| `set_property` | `objectId`, `name`, `value` | set one property |
| `remove_property` | `objectId`, `name` | reset to default / delete a property object |
| `reparent_node` | `nodeId`, `newParentId` | move into another frame or page |
| `move_node_before` | `nodeId`, `beforeSibling` | reorder |
| `set_display_name` | `nodeId`, `displayName` | rename a layer |
| `change_to_frame` | `objectId` | turn a plain object into a frame |
| `change_to_component` | `objectId`, `name` | turn an object into a component (live schema only) |
| `change_to_exported_only_component` | `objectId` | turn it into an exported-only component (live schema only) |
| `add_asset` | `mimeType`, `mimeSubtype`, `displayName`, `content` (+ `ref`) | import an image; `content` is base64 or `{"path": "..."}` |
| `update_asset` | `assetId`, `content` | replace an asset's bytes |
| `remove_asset` | `assetId` | remove an unused asset |
| `set_asset_display_name` | `assetId`, `displayName` | rename an asset |

Proven shapes (all exercised live):

```json
{"op": "create_object", "parentId": PAGE_OR_FRAME_ID,
 "typeName": "QtQuick.Shapes.DesignHelpers.RectangleShape", "displayName": "Card", "kind": "frame",
 "properties": {"x": 0, "y": 0, "width": 320, "height": 200, "fillColor": "#ffffffff", "radius": 10,
                "strokeColor": "#ffd0d7e2", "strokeWidth": 1},
 "children": [ {"typeName": "QtQuick.Text", "displayName": "Title", "kind": "object",
                "properties": {"text": "Title", "x": 16, "y": 10, "width": 288, "height": 24, "color": "#ff1b2430",
                               "font.pixelSize": 15, "font.weight": 700,
                               "horizontalAlignment": "AlignLeft", "verticalAlignment": "AlignVCenter"}} ]}
{"op": "remove_node", "nodeId": 123}
{"op": "set_property", "objectId": 456, "name": "color", "value": "#ff16a34a"}
{"op": "add_asset", "mimeType": "image", "mimeSubtype": "svg+xml", "displayName": "Logo", "ref": "logo",
 "content": {"path": "/abs/path/logo.svg"}}
```

A gradient goes inside `create_object` as a **child with `propertyName`** (it fills the property instead of being
appended; no `kind`), in the parent's pixel coordinates:

```json
{"typeName": "QtQuick.Shapes.LinearGradient", "displayName": "Header gradient", "propertyName": "fillGradient",
 "properties": {"x1": 0, "y1": 0, "x2": 1024, "y2": 0},
 "children": [{"typeName": "QtQuick.GradientStop", "displayName": "Start", "properties": {"position": 0, "color": "#ff1d4ed8"}},
              {"typeName": "QtQuick.GradientStop", "displayName": "End",   "properties": {"position": 1, "color": "#ff7c3aed"}}]}
```

A child's `kind` defaults to `frame` when it has children, else `object`. Kinds: `object`, `frame`, and on a page
only, `component` / `exported_only_component`.

## Creatable types and properties

Only these types; `QtQuick.Rectangle`, `QtQuick.Item`, layouts, views and controls are rejected ("the designer
cannot place or edit this type"). Instances of a project component cannot be created yet.

| Type (full name required) | Properties (live 0.6.0 schema) |
|---|---|
| any | `x`, `y`, `z`, `width`, `height`, `visible`, `opacity`, `rotation` (degrees, around the item's centre by default: place a tick or pointer by its centre, then rotate), `transformOrigin`; anchors `anchors.left/right/top/bottom/horizontalCenter/verticalCenter` with `anchors.*Margin`, `anchors.horizontalCenterOffset`, `anchors.verticalCenterOffset` |
| `QtQuick.Shapes.DesignHelpers.RectangleShape` (also frames) | `fillColor` (not `color`), `strokeColor`, `strokeWidth`, `fillGradient`, `radius`, `topLeftRadius`, `topRightRadius`, `bottomLeftRadius`, `bottomRightRadius` |
| `...DesignHelpers.EllipseShape` | shape props + `cornerRadius`, `startAngle`, `sweepAngle`, `innerArcRatio` (rings, gauges, donuts). **Angles: 0 = 12 o'clock, clockwise** (90 = 3 o'clock), a quarter turn from Canvas/maths: Clate angle = maths angle + 90. Arc ends are very round by default; `cornerRadius: 3` gives crisp donut segments |
| `...DesignHelpers.RegularPolygonShape` / `StarShape` | shape props + `cornerRadius`; `sideCount` / `pointCount`, `ratio` |
| `QtQuick.Text`, `QtQuick.TextInput`, `QtQuick.TextEdit` | `text`, `color`, `horizontalAlignment`, `verticalAlignment`, `font.pixelSize`, `font.weight`, `font.letterSpacing`, `font.wordSpacing`, `font.family`, `font.styleName`; `styleColor` on Text |
| `QtQuick.Image` | `source: {"asset": ID}` only — no URL or file path |
| `QtQuick.Shapes.LinearGradient` | `x1`, `y1`, `x2`, `y2` |
| `QtQuick.Shapes.RadialGradient` | `centerX`, `centerY`, `centerRadius`, `focalX`, `focalY`, `focalRadius` |
| `QtQuick.Shapes.ConicalGradient` | `centerX`, `centerY`, `angle` |
| `QtQuick.GradientStop` | `position`, `color` |

Explicitly rejected: `wrapMode`, `capStyle`, `echoMode` and anything else not listed. A property a project
component declares also works. `font.family` is listed by the live schema (the docs still call it out of reach)
and an installed font (Noto Kufi Arabic) rendered; Arabic text shapes correctly; there is no RTL mirroring.

Values: bool, number, string (colours `#RRGGBB` / `#AARRGGBB` with alpha **first**, URLs, enum names such as
`AlignHCenter`), number arrays, an asset `{"asset": ID}`, a property object `{"nodeId": ID}` (read-only here), or
a **binding** `{"object": ID, "property": "name"}` (live schema; not yet exercised). A plain object cannot hold
children: set `"kind": "frame"` or use `change_to_frame`. New shapes get a thin black stroke unless `strokeWidth`
is `0`.

Assets: PNG, JPEG, SVG, WebP up to 32 MiB (live schema; the docs say 31 MiB). An SVG asset is the proven way to get
a glow, an icon, a logo, a dashed line or a chart curve Clate cannot draw natively.

## Out of reach for an AI

Layouts, views, controls, placing component instances, text wrapping, dashed lines, line caps/joins, echo modes,
behaviour, states, animation, undo/redo, selection changes, switching projects, and **Export to QML** (the user
clicks it). Anchors and bindings are the only relative positioning available.

## Exported QML

**Clate menu > Export to QML…** into an empty folder (same-named files are overwritten). Output targets Qt 6.12 and
imports `QtQuick`, `QtQuick.Shapes` and `QtQuick.Shapes.DesignHelpers`:

- each **page** becomes a folder, each **top-level layer** a `.qml` file in it (e.g. `Welcome/welcome_Shell_Top_Nav.qml`);
- image assets go to `<export>/Assets` and layers reach them with `import ...Assets` (a QML module), so the
  export folder must be on the QML import path or `Assets` will not resolve.

Preview one layer: `qml -I /path/to/export /path/to/export/PageName/layer_name.qml` (with PySide6:
`pyside6-qml -I …`). In C++: `engine.addImportPath("/path/to/export");`. Load a layer into an app, as the
companion skill shows:

```qml
import QtQuick

Window {
    width: 1280; height: 800; visible: true
    Loader {
        anchors.fill: parent
        source: "file:///path/to/export/Welcome/welcome_Shell_Top_Nav.qml"
    }
}
```

What the conversion produces (seen in Clate 0.6.0's Preview output, which uses the export conversion, and
loaded offscreen with PySide6 6.12, software backend, rendering the same as Clate):

- a top-level frame becomes a plain `Rectangle`; inner frames stay `RectangleShape`;
- **frames get `clip: true`**: anything drawn past a frame's edge is cut off in the exported file;
- ids are the layer name plus its node id (`header_33554524`), so readable layer names give readable ids;
- gradients are inline `fillGradient: LinearGradient { GradientStop { … } }`;
- the assets module is named after the project (`import Untitled.Assets`), with a `qmldir` per page folder.

The layers are absolute-position: good for fixed-resolution HMI screens; for resizable apps use them as a
reference and rebuild with layouts. Check Clate's licence before shipping exported files.
