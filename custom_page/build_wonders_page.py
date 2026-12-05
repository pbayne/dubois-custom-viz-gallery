#!/usr/bin/env python3
"""Gallery V-h — three.js Wonders: five 3D custom pages in ONE dashboard.

  1. Du Bois in 3D      — four 1900 Paris Exposition plates rebuilt as lit paper sculptures
  2. Wind-Farm Twin     — digital twin driven by a simulated SCADA feed; click a turbine for telemetry
  3. Flight Globe       — OpenFlights hub network as great-circle arcs on a globe, live day/night terminator
  4. Gaussian Splats    — real 3D Gaussian splats of Met Open Access objects (CC0), sorted + rendered in WebGL
  5. Data Synth         — Web Audio synth sonifying a dataset; 3D spectrum terrain driven by the analyser

three.js r187 is inlined; every asset is inlined (no network: the sandbox CSP is connect-src 'none').

Usage:
  python3 build_wonders_page.py --emit-js out_dir/            # one .js per page for the local harness
  python3 build_wonders_page.py --profile P --warehouse W     # deploy + publish
"""
import argparse, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_ev_page import DBX_LOGO_PATH  # noqa: E402

PUBLISH_CAP = 5_700_000
PAGES = [  # slug, display name, component, wonders source files, asset files
    ("dubois3d", "Du Bois in 3D", "DuBois3DPage", ["dubois3d.js"], []),
    ("windfarm", "Wind-Farm Twin", "WindFarmPage", ["windfarm.js"], []),
    ("globe", "Flight Globe", "GlobePage", ["globe.js"], ["assets/geo.js"]),
    ("splats", "Gaussian Splats", "SplatPage", ["splats.js"], ["assets/splats.js"]),
    ("synth", "Data Synth", "SynthPage", ["synth.js"], []),
]


def rd(*p):
    return open(os.path.join(HERE, *p), encoding="utf-8").read()


def page_code(component, srcs, assets):
    body = rd("warship", "kit.js") + "\n" + rd("warship", "pages.js") + "\n" + rd("wonders", "common.js")
    for a in assets:
        body += "\n" + rd("wonders", a)
    for s in srcs:
        body += "\n" + rd("wonders", s)
    code = ("/** @custom-page-source jsx */\n"
            "var THREE=(function(){var module={exports:{}},exports=module.exports,define=undefined;\n"
            + rd("vendor", "three-r187.iife.min.js") +
            "\n;return THREE;})();\nvar DBX_LOGO_PATH='" + DBX_LOGO_PATH + "';\n" + body +
            "\nmodule.exports.default=function App(){return R.createElement(Shell,{page:" + component + "});};\n")
    if len(code) > PUBLISH_CAP:
        raise SystemExit(f"{component}: {len(code):,} chars exceeds the ~5.7 MB publish cap")
    return code


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile"); ap.add_argument("--warehouse"); ap.add_argument("--parent-path")
    ap.add_argument("--name", default="Du Bois Custom-Viz Gallery V-h — three.js Wonders")
    ap.add_argument("--emit-js"); ap.add_argument("--only")
    a = ap.parse_args()
    pages = [p for p in PAGES if not a.only or p[0] in a.only.split(",")]
    if a.emit_js:
        os.makedirs(a.emit_js, exist_ok=True)
        for slug, _, comp, srcs, assets in pages:
            code = page_code(comp, srcs, assets)
            open(os.path.join(a.emit_js, f"vh_{slug}.js"), "w").write(code)
            print("wrote", slug, len(code) // 1024, "KB")
        return
    if not (a.profile and a.warehouse):
        ap.error("--profile and --warehouse are required to deploy")
    from deploy_custom_page import custom_page_widget, deploy
    spec = [{"name": slug, "displayName": disp,
             "widgets": [custom_page_widget("w_" + slug, page_code(comp, srcs, assets), required_modules=[], w=12, h=26)]}
            for slug, disp, comp, srcs, assets in pages]
    did, url = deploy(a.name, spec, a.profile, a.warehouse, a.parent_path, publish=True)
    print("DASHBOARD_ID", did); print("PUBLISHED_URL", url)


if __name__ == "__main__":
    main()
