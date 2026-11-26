#!/usr/bin/env python3
"""Gallery I-c — the COMPLETE official Vega-Lite example gallery (vega.github.io/vega-lite/examples)
rendered by the real Vega + Vega-Lite engine inlined into AI/BI custom pages.

Why a custom page (vs the custom-vega-viz widgets of Gallery I/II): the widget sizes to its
container and only binds one Databricks query, so faceting / repeat / concat / params+selections /
maps were marked "infeasible". Inside a custom page we run vega-embed ourselves, so EVERY example
works as authored — including interactive selections, small multiples and geo.

Data: the CSP blocks network, so each spec's `data.url` is rewritten to inline `values` (or to a
named dataset passed to the loader). Datasets over a size cap are deterministically down-sampled
(rows) — noted in the tile subtitle. TopoJSON files are inlined whole.

Pages are grouped by gallery section and batched into dashboards under the 10 MB Lakeview cap.
Usage: python3 build_vegalite_examples.py --vlrepo <vega-lite clone> --datasets <vega-datasets/data>
                                           --vega-dir <node_modules> [--profile P --warehouse W | --emit DIR]
"""
import argparse, csv, io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

ROW_CAP_BYTES = 180_000      # per-dataset inline budget before downsampling
SECTION_PAGES = [            # gallery group -> page
    ("vl_bars", "Bars & Histograms", ["Bar Charts", "Histograms, Density Plots, and Dot Plots"]),
    ("vl_scatter_line", "Scatter, Lines & Areas", ["Scatter & Strip Plots", "Line Charts", "Area Charts & Streamgraphs"]),
    ("vl_table_circ_calc", "Tables, Circular & Calculations", ["Table-based Plots", "Circular Plots", "Advanced Calculations"]),
    ("vl_composite_layer", "Composite & Layered", ["Error Bars & Error Bands", "Box Plots", "Labeling & Annotation", "Other Layered Plots"]),
    ("vl_multiview", "Facets, Repeat & Concat", ["Faceting (Trellis Plot / Small Multiples)", "Repeat & Concatenation"]),
    ("vl_maps", "Maps", [""]),
    ("vl_interactive", "Interactive", ["Interactive Charts", "Interactive Multi-View Displays"]),
]

RUNTIME = r"""
var R=require('react');var FONT='DM Sans, Inter, system-ui, sans-serif';
var LOADER=vega.loader();var _load=LOADER.load.bind(LOADER);
LOADER.load=function(uri,opt){var k=String(uri).replace(/^.*data\//,'data/');if(DATA[k]!=null)return Promise.resolve(DATA[k]);return Promise.reject(new Error('blocked (no network): '+uri));};
var DUBOIS={background:'#ffffff',font:FONT,range:{category:['#2463EB','#2EB88A','#AB47BD','#F69E23','#DD2C4D','#1BA3BB','#9B61D1','#34B262','#92A4B3','#5F7281']},
  axis:{labelColor:'#5F7281',titleColor:'#11171C',gridColor:'#E8ECF0',domainColor:'#C7D2DE',tickColor:'#C7D2DE',labelFont:FONT,titleFont:FONT},legend:{labelFont:FONT,titleFont:FONT,labelColor:'#5F7281'},title:{font:FONT,color:'#11171C'},view:{stroke:'#E8ECF0'}};
function fit(box,inner){inner.style.transform='none';inner.style.width='max-content';
  // measure the WHOLE embed (svg + vega-bind form widgets), not just the svg
  var w=Math.max(inner.scrollWidth,inner.getBoundingClientRect().width),h=Math.max(inner.scrollHeight,inner.getBoundingClientRect().height);
  if(!w)return;var cw=box.clientWidth||w;var k=Math.min(1,cw/w);
  inner.style.width=w+'px';inner.style.transformOrigin='0 0';inner.style.transform='scale('+k+')';box.style.height=Math.ceil(h*k)+2+'px';}
function Tile(p){var box=R.useRef(null),ref=R.useRef(null);var st=R.useState(null),err=st[0],setErr=st[1];
  R.useEffect(function(){var view,alive=true,ro;var spec=JSON.parse(JSON.stringify(p.ex.spec));
    vegaEmbed(ref.current,spec,{actions:false,renderer:'svg',loader:LOADER,config:DUBOIS,tooltip:true}).then(function(r){view=r.view;if(!alive){view.finalize();return;}
      var refit=function(){fit(box.current,ref.current);};refit();view.addResizeListener&&view.addResizeListener(refit);view.runAfter&&view.runAfter(refit);
      if(typeof ResizeObserver!=='undefined'){ro=new ResizeObserver(refit);ro.observe(box.current);}}).catch(function(e){setErr(String(e&&e.message||e));});
    return function(){alive=false;try{ro&&ro.disconnect();}catch(_){}try{view&&view.finalize();}catch(_){}};},[]);
  return R.createElement('div',{style:{background:'#fff',border:'1px solid #E8ECF0',borderRadius:12,padding:12,overflow:'hidden'}},
    R.createElement('div',{style:{display:'flex',justifyContent:'space-between',gap:8,alignItems:'baseline'}},
      R.createElement('div',{style:{font:'700 13px '+FONT,color:'#11171C'}},p.ex.title),
      R.createElement('div',{style:{font:'10px ui-monospace,monospace',color:'#92A4B3'}},p.ex.name)),
    p.ex.note?R.createElement('div',{style:{font:'10px '+FONT,color:'#F69E23',marginTop:2}},p.ex.note):null,
    err?R.createElement('div',{style:{font:'11px ui-monospace,monospace',color:'#DD2C4D',marginTop:4}},err):null,
    R.createElement('div',{ref:box,style:{marginTop:8,minHeight:60,overflow:'hidden',position:'relative'}},R.createElement('div',{ref:ref})));}
if(typeof document!=='undefined'&&!document.getElementById('vl-bind-css')){var st_=document.createElement('style');st_.id='vl-bind-css';
  st_.textContent='.vega-bindings{display:flex;flex-wrap:wrap;gap:4px 14px;font:11px DM Sans,sans-serif;color:#5F7281;max-width:100%}.vega-bind{display:flex;align-items:center;gap:6px;max-width:100%}.vega-bind input[type=range]{max-width:140px}.vega-bind select,.vega-bind input[type=text],.vega-bind input[type=search]{max-width:160px}';document.head.appendChild(st_);}
function App(){var groups={};EXAMPLES.forEach(function(e){(groups[e.sub]=groups[e.sub]||[]).push(e);});
  return R.createElement('div',{style:{padding:26,fontFamily:FONT,background:'#F5F7FA',color:'#11171C'}},
    R.createElement('div',{style:{borderLeft:'6px solid #2272B4',paddingLeft:14,marginBottom:18}},
      R.createElement('h1',{style:{margin:0,fontSize:22}},PAGE_TITLE),
      R.createElement('p',{style:{margin:'4px 0 0',color:'#5F7281',fontSize:13}},EXAMPLES.length+' official examples (vega.github.io/vega-lite/examples) rendered by Vega-Lite '+vegaLite.version+' / Vega '+vega.version+' inside the custom page — selections, facets, repeat & maps included.')),
    Object.keys(groups).map(function(g){return R.createElement('div',{key:g,style:{marginBottom:26}},
      R.createElement('h2',{style:{margin:'0 0 12px',fontSize:15,color:'#2272B4',borderBottom:'2px solid #E8ECF0',paddingBottom:5}},(g||'Maps')+' ('+groups[g].length+')'),
      R.createElement('div',{style:{display:'grid',gridTemplateColumns:'repeat(auto-fill,minmax(440px,1fr))',gap:14}},
        groups[g].map(function(e){return R.createElement(Tile,{key:e.name,ex:e});})));}));}
module.exports.default=App;
"""


def downsample(path, raw):
    """Return (text, note). Keeps JSON arrays / CSV rows evenly spaced under ROW_CAP_BYTES."""
    # lookup tables (joined by key) must stay whole or routes/joins silently drop rows
    if len(raw) <= ROW_CAP_BYTES or os.path.basename(path) in ("airports.csv",):
        return raw, None
    ext = path.rsplit(".", 1)[-1]
    if ext == "json":
        obj = json.loads(raw)
        if isinstance(obj, list):
            k = max(2, -(-len(raw) // ROW_CAP_BYTES))
            sub = obj[::k]
            return json.dumps(sub, separators=(",", ":")), "data down-sampled 1/%d (%d of %d rows) to fit the page" % (k, len(sub), len(obj))
        return raw, None  # topojson etc: keep whole
    if ext in ("csv", "tsv"):
        lines = raw.splitlines()
        head, body = lines[0], lines[1:]
        k = max(2, -(-len(raw) // ROW_CAP_BYTES))
        sub = body[::k]
        return "\n".join([head] + sub), "data down-sampled 1/%d (%d of %d rows) to fit the page" % (k, len(sub), len(body))
    return raw, None


def collect(vlrepo, dsdir):
    gal = json.load(open(os.path.join(vlrepo, "site/_data/examples.json")))
    seen, exs, data = set(), [], {}
    for grp, subs in gal.items():
        for sub, items in subs.items():
            for it in items:
                n = it["name"]
                if n in seen:
                    continue
                seen.add(n)
                sp = os.path.join(vlrepo, "examples/specs", n + ".vl.json")
                if not os.path.exists(sp):
                    continue
                spec = json.load(open(sp))
                notes = []
                txt = json.dumps(spec)
                for u in set(re.findall(r'"url"\s*:\s*"([^"]+)"', txt)):
                    key = "data/" + u.split("data/")[-1]
                    if key not in data:
                        fp = os.path.join(dsdir, key[5:])
                        if not os.path.exists(fp):
                            notes.append("missing dataset " + key); continue
                        raw = open(fp, encoding="utf-8", errors="replace").read()
                        raw, note = downsample(fp, raw)
                        data[key] = (raw, note)
                    if data.get(key, (None, None))[1]:
                        notes.append(data[key][1])
                spec.pop("$schema", None)
                exs.append({"name": n, "title": it.get("title") or n, "grp": grp, "sub": sub, "spec": spec,
                            "note": "; ".join(sorted(set(notes))) or None,
                            "keys": sorted({"data/" + u.split("data/")[-1] for u in re.findall(r'"url"\s*:\s*"([^"]+)"', txt)})})
    return exs, data


def vendor_js(vega_dir):
    out = []
    for f in ["vega/build/vega.min.js", "vega-lite/build/vega-lite.min.js", "vega-embed/build/vega-embed.min.js"]:
        out.append(open(os.path.join(vega_dir, f), encoding="utf-8").read())
    shim = ("var __G={};(function(){var self=__G,globalThis_=__G;var module=undefined,exports=undefined,define=undefined;\n"
            "var window_=window;\n")
    # UMD bundles attach to `this`/globalThis when module/define are absent; run each with `this`=__G
    js = "var __G={};\n" + "".join("(function(){var module,exports,define;\n%s\n}).call(__G);\n" % s for s in out)
    js += "var vega=__G.vega||globalThis.vega,vegaLite=__G.vegaLite||globalThis.vegaLite,vegaEmbed=__G.vegaEmbed||globalThis.vegaEmbed;\n"
    return js


def page_code(title, exs, data, vjs):
    keys = sorted({k for e in exs for k in e["keys"] if k in data})
    parts = ["/** @custom-page-source jsx */\n", vjs,
             "var PAGE_TITLE=", json.dumps(title), ";\n",
             "var DATA={", ",".join("%s:%s" % (json.dumps(k), json.dumps(data[k][0])) for k in keys), "};\n",
             RUNTIME.replace("module.exports.default=App;", ""),
             "var EXAMPLES=", json.dumps([{k: e[k] for k in ("name", "title", "sub", "spec", "note")} for e in exs], separators=(",", ":")),
             ";\nmodule.exports.default=App;\n"]
    return "".join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vlrepo", required=True); ap.add_argument("--datasets", required=True); ap.add_argument("--vega-dir", required=True)
    ap.add_argument("--profile"); ap.add_argument("--warehouse"); ap.add_argument("--parent-path"); ap.add_argument("--emit")
    a = ap.parse_args()
    exs, data = collect(a.vlrepo, a.datasets)
    vjs = vendor_js(a.vega_dir)
    pages = []
    for name, title, subs in SECTION_PAGES:
        pe = [e for e in exs if e["sub"] in subs]
        if pe:
            pages.append((name, "%s (%d)" % (title, len(pe)), page_code("Gallery I-c — Vega-Lite Official Examples · " + title, pe, data, vjs), len(pe)))
    print(len(exs), "examples;", [(p[0], p[3], len(p[2]) // 1024) for p in pages])
    if a.emit:
        os.makedirs(a.emit, exist_ok=True)
        for n, _, c, _ in pages:
            open(os.path.join(a.emit, n + ".js"), "w").write(c)
        return
    from deploy_custom_page import custom_page_widget, deploy
    specs = [{"name": n, "displayName": t, "widgets": [custom_page_widget("w_" + n, c, required_modules=[], w=12, h=max(40, k * 7))]} for n, t, c, k in pages]
    batches, cur, tot = [], [], 0
    for s in specs:
        sz = len(json.dumps(json.dumps(s)))  # true wire size: JSON-in-JSON-string doubles escapes
        if cur and tot + sz > 9_400_000:
            batches.append(cur); cur, tot = [], 0
        cur.append(s); tot += sz
    if cur:
        batches.append(cur)
    for i, b in enumerate(batches):
        nm = "Du Bois Custom-Viz Gallery I-c — Vega-Lite Official Examples (%d of %d)" % (i + 1, len(batches))
        did, url = deploy(nm, b, a.profile, a.warehouse, a.parent_path, publish=True)
        print("DASHBOARD_ID", did, url)


if __name__ == "__main__":
    main()
