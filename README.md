<p align="center">
  <img src="docs/brand-flame.png" alt="Zinnovates Systems, drawn in Clate" width="100%">
</p>

<p align="center">
  <img src="docs/brand/clate-icon.png" alt="Clate" width="56">
</p>

<p align="center">
  <img alt="Version 1.2.0" src="https://img.shields.io/badge/version-1.2.0-E21420">
  <img alt="Licence MIT" src="https://img.shields.io/badge/licence-MIT-2563EB">
  <img alt="Tested on Clate 0.6.0" src="https://img.shields.io/badge/Clate-0.6.0%20beta-0B1B33">
  <img alt="Qt 6.12" src="https://img.shields.io/badge/Qt-6.12-41CD52">
  <img alt="Python 3.8+" src="https://img.shields.io/badge/python-3.8%2B-7C3AED">
</p>

# clate-qml-designer

An agent skill for designing user interfaces in **[Clate](https://www.qt.io/design/clate)**, The Qt Company's
AI-native design tool for Qt Quick / QML, through Clate's local MCP server. Current version: **1.2.0**
(see [CHANGELOG.md](CHANGELOG.md)).

The image above was drawn in Clate by [`examples/brand_flame.py`](examples/brand_flame.py): the mark is an SVG
asset with a flame gradient, the fire is a layer of SVG flame tongues fading to transparent, and the light comes
from ellipses filled with radial gradients.

It teaches a coding agent (Claude Code, Codex, Gemini CLI, Cursor and others) to:

- connect to a running Clate and confirm the right project is open;
- **edit** what the user points at ("make this button bigger") safely, in one undoable step;
- **draw** new screens, popups, themes and side-by-side design options from a script, render them to PNG and
  check the picture before reporting;
- avoid the problems that waste time in Clate 0.6 (no text wrapping, `#AARRGGBB` colours, blank or half-drawn
  renders, hangs, rejected properties);
- mirror layouts for right-to-left languages, storyboard motion, and hand an approved design over to QML,
  including loading Clate's exported Qt 6.12 files.

The skill is general: it is not tied to any product, brand or theme. Pair it with a project skill for your own
colours, logo and data rules.

## Showcase

![clate-qml-designer banner](docs/hero.png)

The banner was drawn in Clate by [`examples/readme_hero.py`](examples/readme_hero.py): glows are radial
gradients fading to transparent, and the screenshots are showcase renders imported as PNG assets and tilted with
`rotation`.

Five screens drawn in Clate 0.6.0 by one script, [`examples/showcase.py`](examples/showcase.py), in a single
atomic `apply_changes`, then rendered by Clate itself. Every element is a native Clate shape, text, text input or
SVG asset; all data is synthetic.

**Brand splash**: logo badge, radial-gradient background, orbit rings, gradient progress bar.

![Brand splash](docs/showcase/01-brand-splash.png)

**Operations analytics**: sidebar navigation, range picker, KPI cards with SVG sparklines, bar chart with
per-corner radii and a tooltip, donut from `EllipseShape` arcs, service-health table with load bars and status
chips, alert heatmap.

![Analytics dashboard](docs/showcase/02-analytics-dashboard.png)

**UI kit**: buttons (all states, loading, icon, sizes, group), text fields (focus, error, disabled, search,
select with open menu, stepper), checkboxes, radios, switches, slider, star rating, alerts, progress bar and ring,
skeleton, tabs, breadcrumb, steps, pagination, avatars, tags, badges, tooltip and shape primitives.

![UI kit](docs/showcase/03-ui-kit.png)

**Settings with a destructive-action dialog**: scrim, modal with impact summary, type-to-confirm field in an
error state, disabled destructive button, stacked toasts.

![Settings with dialog](docs/showcase/04-settings-dialog.png)

**800×480 HMI panel (dark)**: 270° gauge with rotated tick marks and value marker, segmented power meter, fan
rings, mode selector, switches, setpoint slider, emergency stop.

![HMI rack panel](docs/showcase/05-hmi-rack-panel.png)

Close-ups, each rendered from a single card node:

| | |
|---|---|
| ![Bar chart](docs/showcase/detail-bar-chart.png) | ![Donut](docs/showcase/detail-donut.png) |
| ![Text fields](docs/showcase/detail-text-fields.png) | ![Selection controls](docs/showcase/detail-selection.png) |

![Confirm dialog](docs/showcase/detail-dialog.png)

Run it against your own Clate project (it adds one page and imports its icons as SVG assets):

```bash
python3 -I examples/showcase.py --dry-run                       # build and lint only
python3 -I examples/showcase.py --out showcase-renders          # draw, then render each screen
python3 -I examples/showcase.py --logo my-mark.svg --viewbox "0 0 100 100"   # your own single-colour mark
```

Without `--logo` a neutral placeholder mark is drawn. The script uses the Inter font when it is installed.

## What's inside

```
clate-qml-designer/            the skill: copy this folder into your agent's skills directory
├── SKILL.md                   instructions the agent loads (workflow, craft, problems and fixes, limits)
├── reference.md               MCP tools, apply_changes operations, types, properties, exported-QML layout
└── scripts/
    └── clate_kit.py           helper library and command line (Python standard library only)
examples/showcase.py           the five-screen showcase above
examples/brand_flame.py        the flame image at the top of this page
examples/readme_hero.py        the showcase banner
docs/showcase/                 showcase renders
docs/brand-flame.png           flame image render
docs/hero.png                  banner render
docs/brand/clate-icon.png      Clate's app icon (from the Clate installation)
CHANGELOG.md                   version history
```

## Requirements

- **Clate** 0.6.0 beta or later, running, with a project open and **Welcome > Clate > Settings > Enable MCP
  Server** switched on (it is on by default). The server listens on `127.0.0.1:26700`, or the next free port up
  to 26719.
- **Python 3.8+** for `clate_kit.py`. No packages to install.
- An agent that supports skills (a folder with a `SKILL.md`), or one you can point at `SKILL.md` as rules.

## Install

Clone once, then copy (or symlink) the `clate-qml-designer` folder to where your agent looks for skills.

```bash
git clone [https://github.com/zinnovates/clate-qml-designer.git](https://github.com/zinnovates/clate-qml-designer.git)
```

| Agent | Personal (all projects) | One project |
|---|---|---|
| Claude Code | `~/.claude/skills/clate-qml-designer/` | `<project>/.claude/skills/clate-qml-designer/` |
| Codex, Gemini CLI, other agents that read `~/.agents/skills` | `~/.agents/skills/clate-qml-designer/` | `<project>/.agents/skills/clate-qml-designer/` |
| Cursor and agents without skill folders | add `SKILL.md` to the project rules | same |

For example, for Claude Code on Linux or macOS:

```bash
mkdir -p ~/.claude/skills
cp -r clate-qml-designer/clate-qml-designer ~/.claude/skills/
```

On Windows (PowerShell):

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse clate-qml-designer\clate-qml-designer "$HOME\.claude\skills"
```

Start a new agent session; the skill loads when you ask for Clate work ("redesign the settings screen in Clate",
"what's selected in Clate?", "load this Clate export").

## Quick start (by hand)

With Clate open:

```bash
K=~/.claude/skills/clate-qml-designer/scripts/clate_kit.py
python3 -I "$K" status                 # Clate MCP Server 0.6.0 at [http://127.0.0.1:26700/](http://127.0.0.1:26700/)
python3 -I "$K" pages                  # page names and their top-level node ids
python3 -I "$K" schema apply_changes   # the live schema of the running version
python3 -I "$K" render "My page" shot  # renders each top frame to PNG (prints the paths)
```

A drawing script:

```python
import sys, os
sys.path.insert(0, os.path.expanduser("~/.claude/skills/clate-qml-designer/scripts"))
from clate_kit import frame, text, lines, draw_page, render_page, check_layout

board = frame("01 · Settings", 0, 0, 1024, 600, "#fff4f6fa", [
    text("Display", 24, 20, 400, 32, 22, weight=700),
    *lines("Brightness follows the room light. Turn this off to set it by hand.", 24, 60, 460),
])
assert not check_layout([board]), check_layout([board])   # overflow and out-of-bounds check
draw_page("Draft · Settings", [board])                    # new page, one atomic change
print(render_page("Draft · Settings", "settings"))        # PNG paths; open and look at them
```

## Helper library

| Function | Does |
|---|---|
| `find_server()`, `tool(name, args)`, `call_raw(...)` | find Clate (ports 26700–26719, paths `/` and `/mcp`) and call any MCP tool |
| `frame`, `rect`, `ellipse`, `text`, `lines`, `text_input`, `image` | build nodes with the property names Clate accepts; `lines` splits a paragraph because Clate never wraps |
| `linear_gradient(stops, width=...)` | a child that fills its parent shape's `fillGradient` |
| `add_svg_assets({name: path})` | import SVG/PNG files once and return their asset ids |
| `get_tree(id)`, `find_nodes(tree, name)`, `set_props({id: {prop: value}})` | read an existing design and change it in one undoable step |
| `draw_page(title, frames, guard_page=None)` | create a page, or replace the frames of a page you drew, in one atomic `apply_changes` |
| `render_page(title, prefix, out)`, `render_node(...)` | render each top frame twice and retry empty images |
| `check_layout(nodes)` | list children outside their parent and text likely too long for its box |
| `mirror_rtl(frame)` | mirror a finished layout for right-to-left languages |

## Register Clate as a native MCP server (optional)

The helper needs no registration. To give an agent Clate's tools directly, use the address `status` printed:

```json
{ "mcpServers": { "clate": { "type": "http", "url": "[http://127.0.0.1:26700/](http://127.0.0.1:26700/)" } } }
```

Some guides use `http://127.0.0.1:26700/mcp`; `status` tells you which one answers on your version.

## Limits

Clate's MCP server cannot add layouts, views, controls or component instances, wrap text, draw dashed lines, set
line caps, open projects, change the selection, undo, animate, or export: export is a manual **Export to QML…** in
Clate. The skill tells the agent to say so rather than try. The live 0.6.0 schema does allow more than the docs
list (font family, anchors, `TextInput`/`TextEdit`, per-corner radii, components, bindings); details in
[reference.md](clate-qml-designer/reference.md).

## Safety and privacy

- Clate saves continuously and its MCP server is unauthenticated on loopback: any local program can change the
  open project while it runs. The skill keeps agents on new pages they name and off existing work unless asked.
- Whatever is in the open project can reach the AI provider your agent uses. Use synthetic data only.
- `clate_kit.py` talks only to `127.0.0.1` and bypasses any configured proxy.
- Clate is evaluation-licensed beta software. Read its licence before shipping exported QML.

## Tested with

Clate 0.6.0 beta on Linux (Debian), December 2026:

- about 100 frames drawn and rendered through this workflow before the kit existed;
- the kit itself against a running Clate 0.6.0: SVG asset import, gradient fill, ring gauge, per-corner radii,
  `TextInput`, Noto Kufi Arabic text, right-to-left mirroring, layout check, atomic page draw, double render, and
  edit mode (`get_tree` → `find_nodes` → `set_props`, rename), plus Clate's own rejection messages;
- offline tests against a stand-in server (project guard, redraw, empty-render retry, `/` and `/mcp` paths).

Not yet tried on Windows or macOS builds of Clate. Re-check the live schema (`schema apply_changes`) on every new
Clate version.

## Contributing

Issues and pull requests are welcome, especially field names or behaviour confirmed on newer Clate versions or
other platforms. Keep `clate_kit.py` standard-library only.

## Credits and trademarks

Clate, Qt and Qt Quick are trademarks of The Qt Company Ltd. This project is not affiliated with or endorsed by
The Qt Company. The Clate icon (`docs/brand/clate-icon.png`, shipped with Clate) is The Qt Company's and is
shown only to identify the product this skill works with; it is not covered by this project's licence. Facts about Clate's tools, limits and export are summarised from the
[Clate documentation](https://doc.qt.io/clate/) (© The Qt Company Ltd) with short quotes marked. Passages marked
"companion skill" are quoted from the `clate-qml-design` skill file (`clate_qml_design_skill.md`) and remain its
authors' work. The Zinnovates Systems name and logo shown in the showcase images are trademarks of Zinnovates
Systems; they are not licensed under MIT and may not be reused as your own branding. Icons in the example are
original SVG paths drawn for it.

## License

[MIT](LICENSE) © 2026 Zinnovates Systems.
