# Du Bois D3 Gallery — Custom Page

A companion to the Vega-Lite gallery in this repo: **194 D3 visualizations in a single
Databricks AI/BI [Custom Page](https://docs.databricks.com/aws/en/dashboards/)** — charts,
interactions, animations, and generative-art simulations — all themed with the Du Bois
design-system palette.

Where the main gallery renders native + custom-Vega widgets in a grid, this is **one
custom-page widget** running author-written **React + D3**, so it supports real
interactivity (hover, zoom, drag, click-to-expand) and live animation while staying a
governed AI/BI dashboard (one `.lvdash` spec; versions / publishes / shares like any other).

## Contents

| Path | Description |
|------|-------------|
| `build_custom_page.py` | Self-contained build + deploy. Embeds the full React/D3 source and the 14-section tile registry; creates + publishes the dashboard. |
| `deploy_custom_page.py` | Tiny vendored Lakeview REST helper (`custom_page_widget`, `deploy`) — no external dependencies beyond the Databricks CLI. |
| `examples/example_live_data.py` | **D3 bound to LIVE Unity Catalog data** (not synthetic) — see below. |
| `build_echarts_page.py` | **Gallery IV — Apache ECharts** (39 tiles, 9 sections): universal-transition morphs, 100k-point canvas scatter, dataZoom, gauges, calendar, themeRiver, pictorial/custom series, brush-linked views. `--emit-js` writes the page code for offline gates. |
| `build_retro_pc_page.py` | **Gallery V-d/V-e — Retro PC**: v86 x86 emulator booting KolibriOS, FreeDOS, OpenGEM or Linux on a three.js CRT. See below. |
| `build_warship_page.py` + `warship/` | **Gallery V-f — three.js Warship Schematics**: blueprint draw-on, exploded assembly, three-view lines plan (3 pages). `warship/kit.js` + `pages.js` are the shared schematic kit. |
| `build_ev_page.py` + `tesla/` | **Gallery V-g — three.js EV Schematics**: the same 3-page format for a fictional fastback EV ("Model Δ concept"). |
| `build_city_page.py` + `city/` | **Gallery V-i — Lakehouse City**: a catalog's tables, freshness and lineage as a live 3D city, from Unity Catalog system tables. See below. |
| `build_wonders_page.py` + `wonders/` | **Gallery V-h — three.js Wonders** (5 pages): Du Bois plates as 3D sculptures, wind-farm digital twin, flight globe with live sun, Gaussian splats, data synth. See below. |
| `vendor/echarts-5.6.0.min.js` | Vendored ECharts UMD bundle (Apache-2.0, see `vendor/ECHARTS_LICENSE`), inlined into the page. |

## Gallery V-i — Lakehouse City (live Unity Catalog)

```bash
python3 build_city_page.py --profile <cli-profile> --warehouse <id> --catalog <your_catalog>
```

Every table and view in one catalog as a three.js city: schemas are districts, tables are
buildings (height = column count, log scale; colour = days since last change), views are glass, and
lineage pulses travel along the last 30 days of `system.access.table_lineage` flows. Hover to inspect,
click to trace upstream and downstream.

The data path is live and governed: one dashboard dataset queries `system.information_schema` +
`system.access.table_lineage`, and the rows reach the scene through `datasetMap` + `viz.CustomWidget`.
A snapshot of the same query is embedded as a labelled fallback, which is what the local harness renders.
Needs SELECT on those system tables. The dashboard publishes with embedded credentials, so
viewers see the catalog's metadata as the publisher sees it: point it only at a catalog you're happy to show.

![Lakehouse City](../docs/screenshots/vi_city.png)

## Gallery V-h — three.js Wonders (5 pages, one dashboard)

```bash
cd custom_page
python3 build_wonders_page.py --profile <cli-profile> --warehouse <id>
python3 build_wonders_page.py --emit-js out/            # page JS for the local visual harness
```

| Page | What it shows |
|---|---|
| **Du Bois in 3D** | Plates 11, 22, 12 and 27 of the 1900 Paris Exposition rebuilt from their own figures as lit paper sculptures. Click one to fly in and watch it rebuild. |
| **Wind-Farm Twin** | 24 turbines driven by a simulated SCADA feed (gusty wind field, power curve, wake losses, gearbox temp, vibration). Click a turbine for telemetry; inject a fault on WTG-08. |
| **Flight Globe** | 520 dense OpenFlights routes between ~160 hubs as pulsing great-circle arcs. Day/night from the sun's real position each frame, city lights on the night side, time scrubber, click a hub to isolate its routes. |
| **Gaussian Splats** | Four CC0 Met Museum objects as ~32k-Gaussian splats, rendered by a hand-written WebGL splat renderer (CPU depth sort, no splat library). |
| **Data Synth** | Web Audio sonification of a series (Du Bois property values, illiteracy, a synthetic grid-load day); the analyser drives a scrolling 3D spectrum terrain. |

All data is inlined (each page is under the ~5.7 MB publish cap; splats is the largest at ~3.6 MB).
Sources and licences: `wonders/SOURCES.md`. The Du Bois figures are CC BY-NC, so keep V-h internal / non-commercial.

![Du Bois plates in 3D](../docs/screenshots/vh_dubois3d.png)
![Wind-farm digital twin with an injected fault](../docs/screenshots/vh_windfarm_fault.png)
![Flight globe](../docs/screenshots/vh_globe.png)
![Gaussian splat of a Met Museum object](../docs/screenshots/vh_splats.png)
![Data synth](../docs/screenshots/vh_synth.png)

## Gallery V-f / V-g — three.js schematics

`build_warship_page.py` and `build_ev_page.py` each publish a three-page schematic dashboard
(blueprint draw-on, exploded assembly, three-view lines plan) from procedurally lofted geometry.
Both objects are fictional ("USS LAKEHOUSE", "Model Δ concept"), with no brand marks.

![Warship blueprint](../docs/screenshots/vf_warship.png)
![EV blueprint](../docs/screenshots/vg_ev.png)

## Gallery V-d / V-e — Retro PC (x86 PC emulator in a custom page)

`build_retro_pc_page.py` boots a real x86 PC emulator ([v86](https://github.com/copy/v86),
WebAssembly) inside the custom page and paints its screen onto a three.js beige CRT next to a
tower PC. Click a floppy (or a button) to boot: **KolibriOS** (GUI desktop), **FreeDOS** (try
`invaders`, `snake`, `tetris`), **OpenGEM** (the 1985 GEM desktop, GPL, on FreeDOS), or
**Linux** (Buildroot). Click the screen to use the PC's keyboard and mouse; drag around it to orbit.

```bash
cd custom_page
python3 build_retro_pc_page.py --profile <cli-profile> --warehouse <id>                 # V-d: KolibriOS + FreeDOS + OpenGEM
python3 build_retro_pc_page.py --oses LINUX --name "Du Bois Custom-Viz Gallery V-e — Retro PC (Linux)" \
    --profile <cli-profile> --warehouse <id>                                            # V-e: Linux
```

Everything ships inside the page (CSP is `connect-src 'none'`): BIOS, emulator wasm and disk
images are gzip+base64 inlined. Sources and licenses: `vendor/v86/SOURCES.md`. Things the
sandbox does that a plain browser doesn't, and how the builder handles them:

- **Publish cap ~5.7 MB of page code** (save allows more, publish returns an empty 400) — so
  Linux lives in its own dashboard, and the builder refuses pages over the cap.
- The sandbox defines `process`/`global` (v86 would take its Node path) and blocks blob:
  Workers (v86's CPU tick timer) — the wrapper shadows `process` and supplies a main-thread
  MessageChannel timer.
- OpenGEM reuses the FreeDOS floppy with `AUTOEXEC.BAT` patched in memory, so FreeDOS isn't
  shipped twice.

![OpenGEM on the retro PC](../docs/screenshots/retro_pc_opengem.png)

## Gallery IV — why ECharts is inlined

ECharts is **not** on the custom-page module allowlist — `required_modules: ["echarts@5"]`
fails with *"Module "echarts@5" is not on the Custom Page third-party allowlist."* The
sandbox CSP does allow inline script, so `build_echarts_page.py` inlines the vendored UMD
bundle behind a local CommonJS shim (~1 MB page; deploy passes the payload via a temp
file to avoid `Argument list too long`). Both the SVG and canvas renderers are verified
in-sandbox. Bump the version by replacing the file in `vendor/` and `ECHARTS_FILE`.

## Example: D3 on live, governed data

The 194-tile gallery uses synthetic data to showcase D3 *technique*. The real payoff of a
custom page (vs. a standalone D3 app) is rendering D3 — and native widgets — from **live,
UC-governed SQL queries**. `examples/example_live_data.py` demonstrates it against the
built-in `samples.bakehouse` catalog:

- `viz.Value` → a KPI bound to `SUM(totalPrice)`
- `viz.CustomWidget` → a D3 bar chart drawn from a "revenue by product" query

```bash
cd custom_page/examples
python3 example_live_data.py --profile <cli-profile> --warehouse <id>
```

Verified rendering (Oct 2026): KPI = **66,471**; bars labeled with the real
top products (Golden Gate Ginger, Outback Oatmeal, …).

> **Gotcha worth knowing:** `viz.CustomWidget` **requires a `schema` prop**
> (`schema:{fields:[{name,type},…]}`). Omit it and the whole page crashes with *"Custom Page
> sandbox failed to render … Cannot convert undefined or null to object."* `viz.Value` needs
> no schema. Query rows arrive at `render(config, data)` as `data.main.rows` (array-of-arrays,
> column order). The dashboard carries the SQL as `datasets`; a `datasetMap` maps an alias →
> datasetId, and each `viz.*` query references the alias via `datasetName`.

## The 194 tiles — 14 sections

Distribution · Correlation · Ranking · Part of a whole · Grouped & stacked bars ·
Evolution (time series) · Hierarchy · Flow & network · Gauges & radial · Time & calendar ·
Interaction · Animation & algorithms · Scales, color & text · **Generative art & simulation** (32)

The generative section is the showpiece: Fourier epicycles, double pendulum, boids,
Conway's Game of Life, reaction-diffusion (Turing patterns), Mandelbrot & animated Julia
sets, Barnsley fern, Perlin terrain, Hilbert curve, Lorenz/Clifford/De Jong attractors,
Langton's ant, n-body orbits, and more.

## Prerequisites

1. **The workspace preview "Custom pages in AI/BI dashboards" must be ENABLED.** This is a
   Private Preview — enable it on the workspace *Previews* page (FEVM: post your workspace
   id in `#feature-preview-discuss`; customer workspaces: nominate via the SFDC Preview
   Portal). Without it the page renders blank.
2. Databricks CLI authenticated to a profile, and a SQL warehouse id.

## Install

As part of the repo's one-command installer (adds this on top of the Vega-Lite dashboards):

```bash
./install.sh --profile <cli-profile> --with-custom-page
```

Or standalone (no data generation needed — all tile data is synthetic / self-contained):

```bash
cd custom_page
python3 build_custom_page.py --profile <cli-profile> --warehouse <warehouse-id>
```

Options: `--parent-path /Users/you` (workspace folder; default = your home),
`--name "..."` (dashboard display name). Re-running is **idempotent** — it adopts and
updates the same-named dashboard in place.

## Notes & constraints

- **Core d3 only.** The custom-page sandbox ships a curated `d3@7` build. Stripped modules
  (verified): `d3-geo`, `d3-brush`, `d3-quadtree`, `d3-ease`, `d3-polygon`, `d3-dsv`, and
  top-level `d3-timer` (`d3.interval`/`timer`/`timeout`). All tiles here avoid those — maps
  use the native `symbol-map`/`choropleth-map` widgets in the main gallery instead.
- **Animations use `setInterval` / `requestAnimationFrame`** and each returns a cleanup fn;
  heavy point clouds (Barnsley, De Jong) render as path strings rather than thousands of
  SVG nodes.
- All 194 tiles render against real `d3@7` without throwing (headless-verified), and the
  deployed page was visually QA'd end-to-end.
