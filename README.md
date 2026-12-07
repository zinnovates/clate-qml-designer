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
