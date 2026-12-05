#!/usr/bin/env python3
"""Gallery V-g — three.js EV Schematics: an animated, procedurally-lofted electric fastback sedan
(Tesla Model S-inspired, fictional "Model Δ concept"; no Tesla trademarks/logos used)
rendered as three AI/BI custom pages inside ONE dashboard:

  1. Blueprint        — hull lines draft themselves, sub-assemblies drop in, callouts + title block
  2. Exploded view    — live PBR geometry pulled apart along tethers (slider / breathe / X-ray)
  3. Lines plan       — profile + half-breadth + body plan via 3 orthographic viewports, sonar sweep

three.js r187 is inlined (vendor/three-r187.iife.min.js); no network, no textures by URL.

Usage:
  python3 build_warship_page.py --profile P --warehouse W
  python3 build_warship_page.py --emit-js out_dir/        # one .js per page for the local harness
"""
import argparse, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
DBX_LOGO_PATH = ("M.95 14.184L12 20.403l9.919-5.55v2.21L12 22.662l-10.484-5.96-.565.308v.77L12 24l11.05-6.218v-4.317"
                 "l-.515-.309L12 19.118l-9.867-5.653v-2.21L12 16.805l11.05-6.218V6.32l-.515-.308L12 11.974 2.647 6.681 "
                 "12 1.388l7.76 4.368.668-.411v-.566L12 0 .95 6.27v.72L12 13.207l9.919-5.55v2.26L12 15.52 1.516 9.56l-.565.308Z")
PAGES = [("blueprint", "Blueprint", "CarBlueprintPage"),
         ("exploded", "Exploded Assembly", "CarExplodedPage"),
         ("lines", "Body Lines", "CarLinesPage")]


def page_code(component):
    three = open(os.path.join(HERE, "vendor", "three-r187.iife.min.js"), encoding="utf-8").read()
    kit = open(os.path.join(HERE, "warship", "kit.js"), encoding="utf-8").read()
    pages = open(os.path.join(HERE, "warship", "pages.js"), encoding="utf-8").read()
    pages += "\n" + open(os.path.join(HERE, "tesla", "car.js"), encoding="utf-8").read()
    pages += "\n" + open(os.path.join(HERE, "tesla", "pages.js"), encoding="utf-8").read()
    return ("/** @custom-page-source jsx */\n"
            "var THREE=(function(){var module={exports:{}},exports=module.exports,define=undefined;\n" + three +
            "\n;return THREE;})();\nvar DBX_LOGO_PATH='" + DBX_LOGO_PATH + "';\n" + kit + "\n" + pages +
            "\nmodule.exports.default=function App(){return R.createElement(Shell,{page:" + component + "});};\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile"); ap.add_argument("--warehouse"); ap.add_argument("--parent-path")
    ap.add_argument("--name", default="Du Bois Custom-Viz Gallery V-g — three.js EV Schematics")
    ap.add_argument("--emit-js")
    a = ap.parse_args()
    if a.emit_js:
        os.makedirs(a.emit_js, exist_ok=True)
        for slug, _, comp in PAGES:
            code = page_code(comp)
            open(os.path.join(a.emit_js, f"ev_{slug}.js"), "w").write(code)
            print("wrote", slug, len(code) // 1024, "KB")
        return
    if not (a.profile and a.warehouse):
        ap.error("--profile and --warehouse are required to deploy")
    from deploy_custom_page import custom_page_widget, deploy
    pages = [{"name": slug, "displayName": disp,
              "widgets": [custom_page_widget("w_" + slug, page_code(comp), required_modules=[], w=12, h=24)]}
             for slug, disp, comp in PAGES]
    did, url = deploy(a.name, pages, a.profile, a.warehouse, a.parent_path, publish=True)
    print("DASHBOARD_ID", did); print("PUBLISHED_URL", url)


if __name__ == "__main__":
    main()
