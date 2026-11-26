#!/usr/bin/env python3
"""Port the official Apache ECharts example catalog (apache/echarts-examples) into tile
functions for Gallery IV — automatically.

Every example is a small TS script that assigns `option = {...}` and may use `myChart`,
`echarts`, `app`, `ROOT_PATH`, `$.get(...)`, setInterval/setTimeout. We transpile each
with esbuild (TS -> ES2017) and wrap it as

    function(myChart, echarts){ <shims>; var option; <body>; option && myChart.setOption(option); return cleanup; }

Shims: local setInterval/setTimeout that are cleared on unmount, an `app` object,
`ROOT_PATH=''`, and `$.get/$.getJSON` served from an inlined DATA map (the sandbox CSP
blocks all network). Examples needing maps/GL/3rd-party imports are skipped.

Usage: python3 port_echarts_examples.py <echarts-examples repo> <out.json> [--data-budget-kb N]
Writes [{id, cat, title, fn_js, data_keys}] + a DATA dict to out.json.
"""
import json, os, re, subprocess, sys, tempfile

REPO, OUT = sys.argv[1], sys.argv[2]
BUDGET = int(sys.argv[sys.argv.index("--data-budget-kb") + 1]) * 1024 if "--data-budget-kb" in sys.argv else 600 * 1024
TS = os.path.join(REPO, "public/examples/ts")
DATA_DIR = os.path.join(REPO, "public")
src = open(os.path.join(REPO, "src/data/chart-list-data.js")).read()
catalog = json.loads(src[src.find("["):src.rfind("]") + 1])

SKIP_RE = re.compile(r"echarts-gl|bar3D|scatter3D|globe|surface|line3D|geo3D|scatterGL|linesGL|graphGL|flowGL|"
                     r"registerMap|type:\s*['\"]map['\"]|\bgeo:\s*\{|coordinateSystem:\s*['\"](geo|bmap|amap)|bmap|amap|"
                     r"echarts-stat|ecStat|d3-|^import (?!\* as echarts)", re.M)
GET_RE = re.compile(r"ROOT_PATH\s*\+\s*['\"]([^'\"]+)['\"]")

def transpile(code):
    with tempfile.NamedTemporaryFile("w", suffix=".ts", delete=False) as f:
        f.write(code)
    r = subprocess.run(["npx", "esbuild", f.name, "--loader:.ts=ts", "--target=es2017", "--log-level=error"],
                       capture_output=True, text=True, cwd=os.path.dirname(os.path.abspath(__file__)) or ".")
    os.unlink(f.name)
    if r.returncode:
        raise RuntimeError(r.stderr[:300])
    return r.stdout

out, data, used = [], {}, 0
skipped = {"no-category": 0, "no-src": 0, "gl/map/import": 0, "data-too-big": 0, "data-missing": 0, "transpile": 0}
for ex in catalog:
    cid = ex["id"]
    if not ex.get("category") or cid.startswith("doc-example"):
        skipped["no-category"] += 1; continue
    p = os.path.join(TS, cid + ".ts")
    if not os.path.exists(p):
        skipped["no-src"] += 1; continue
    code = open(p, encoding="utf-8").read()
    if SKIP_RE.search(code):
        skipped["gl/map/import"] += 1; continue
    keys = GET_RE.findall(code)
    need = 0; ok = True
    for k in keys:
        if k in data: continue
        fp = os.path.join(DATA_DIR, k.lstrip("/"))
        if not os.path.exists(fp) or not k.endswith(".json"):
            ok = False; skipped["data-missing"] += 1; break
        need += os.path.getsize(fp)
    if not ok: continue
    if used + need > BUDGET:
        skipped["data-too-big"] += 1; continue
    code = re.sub(r"^export \{\};?\s*$", "", code, flags=re.M)
    code = re.sub(r"^import \* as echarts.*$", "", code, flags=re.M)
    try:
        js = transpile(code)
    except Exception:
        skipped["transpile"] += 1; continue
    for k in keys:
        if k not in data:
            data[k] = json.load(open(os.path.join(DATA_DIR, k.lstrip("/"))))
    used += need
    out.append({"id": cid, "cat": ex["category"][0], "title": ex.get("title") or cid,
                "difficulty": ex.get("difficulty", 0), "js": js, "data_keys": keys})

json.dump({"examples": out, "DATA": data}, open(OUT, "w"))
print(len(out), "ported; data", used // 1024, "KB;", "skipped", skipped)
