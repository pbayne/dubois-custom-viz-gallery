#!/usr/bin/env python3
"""Gallery IV, official-examples tabs: render the auto-ported Apache ECharts example catalog
(see tools/port_echarts_examples.py) as extra pages of the Gallery IV dashboard.

Each page = ECharts UMD (inlined once per page, the sandbox can't share across pages) +
the examples for a group of categories + only the DATA files those examples fetch.
Examples run inside a sandboxed wrapper:
  - `option`/`myChart`/`echarts`/`app`/`ROOT_PATH` provided
  - `$.get/$.getJSON(url, cb)` served synchronously-async from inlined DATA (CSP blocks network)
  - setInterval/setTimeout are tracked and cleared on unmount
  - the official example look is kept (default ECharts theme) — this is the reference catalog;
    the hand-built tabs carry the Du Bois theme.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ECHARTS_FILE = os.path.join(HERE, "vendor", "echarts-6.1.0.min.js")
PORTED = os.path.join(HERE, "vendor", "echarts_examples_ported.json")

# page name -> categories (sized to keep each page ~<1.6 MB incl. the 1 MB lib)
PAGE_GROUPS = [
    ("ex_line", "Examples · Line", ["line"]),
    ("ex_bar", "Examples · Bar & Pictorial", ["bar", "pictorialBar"]),
    ("ex_pie_scatter", "Examples · Pie, Scatter & Radar", ["pie", "scatter", "radar", "funnel", "themeRiver"]),
    ("ex_fin_stat", "Examples · Candlestick, Boxplot, Heatmap & Calendar", ["candlestick", "boxplot", "heatmap", "calendar", "parallel"]),
    ("ex_hier_flow", "Examples · Tree, Sunburst, Graph, Sankey & Chord", ["tree", "treemap", "sunburst", "graph", "sankey", "chord"]),
    ("ex_misc", "Examples · Gauge, Matrix, Dataset, Custom & Graphic", ["gauge", "matrix", "dataset", "custom", "graphic"]),
]

RUNTIME = r"""
var R=require('react');
var FONT='DM Sans, Inter, system-ui, sans-serif';
function makeRunner(src){
  // compiled once per example; called with a fresh sandbox per mount
  return new Function('myChart','echarts','$','app','ROOT_PATH','setInterval','setTimeout','clearInterval','clearTimeout','window',
    'var option;\n'+src+'\n;return option;');
}
function runExample(ex,chart){
  var ivs=[],tos=[],alive=true;
  var si=function(f,ms){var id=window.setInterval(function(){if(alive)try{f();}catch(e){}},ms);ivs.push(id);return id;};
  var st=function(f,ms){var id=window.setTimeout(function(){if(alive)try{f();}catch(e){}},ms);tos.push(id);return id;};
  var ci=function(id){window.clearInterval(id);}, ct=function(id){window.clearTimeout(id);};
  var get=function(url,cb){var k=String(url).replace(/^\.?/,'');var d=DATA[k];st(function(){cb(d);},0);return {done:function(f){st(function(){f(d);},0);return this;}};};
  var $={get:get,getJSON:get,ajax:function(o){get(o.url,o.success);}};
  var app={config:{},configParameters:{}};
  var win={addEventListener:function(){},removeEventListener:function(){},innerWidth:VW,innerHeight:VH,devicePixelRatio:window.devicePixelRatio||1};
  var option=ex.run(chart,echarts,$,app,'',si,st,ci,ct,win);
  if(option&&typeof option==='object')chart.setOption(option);
  else st(function(){},0);
  // examples that assign option inside $.get callbacks call myChart.setOption themselves
  return function(){alive=false;ivs.forEach(function(i){window.clearInterval(i);});tos.forEach(function(i){window.clearTimeout(i);});};
}
var VW=900,VH=600;
var WIDE=/^(matrix-|calendar-|bar-race|line-race|mix-timeline|scatter-life-expectancy-timeline|parallel-|sankey-|tree-|treemap-|sunburst-monochrome|graph-|custom-gantt|custom-profile|candlestick-(large|sh|brush))/;
function isWide(id){return WIDE.test(id)&&!/^(graph-simple|tree-basic|sankey-simple)$/.test(id);}  // logical minimum the official examples need (they're authored for a full window)
function Tile(p){var box=R.useRef(null),ref=R.useRef(null);var st=R.useState(null),err=st[0],setErr=st[1];
  R.useEffect(function(){var host=ref.current,chart,stop,ro,lastW=0;
    var MW=isWide(p.ex.id)?1200:VW,MH=isWide(p.ex.id)?700:VH;
    function refit(){var cw=box.current.clientWidth||MW;var lw=Math.max(MW,cw),k=cw/lw,lh=Math.round(Math.max(MH,lw*(isWide(p.ex.id)?0.58:0.66)));
      host.style.width=lw+'px';host.style.height=lh+'px';host.style.transform='scale('+k+')';box.current.style.height=Math.ceil(lh*k)+'px';
      if(chart&&Math.abs(lw-lastW)>2){lastW=lw;chart.resize({width:lw,height:lh});}}
    try{var cw0=box.current.clientWidth||MW,lw0=Math.max(MW,cw0);lastW=lw0;
      chart=echarts.init(host,null,{renderer:'canvas',width:lw0,height:Math.round(Math.max(MH,lw0*(isWide(p.ex.id)?0.58:0.66)))});stop=runExample(p.ex,chart);refit();
      if(typeof ResizeObserver!=='undefined'){ro=new ResizeObserver(refit);ro.observe(box.current);}}
    catch(e){setErr(String(e&&e.message||e));}
    return function(){try{stop&&stop();}catch(_){}try{ro&&ro.disconnect();}catch(_){}try{chart&&chart.dispose();}catch(_){}};},[]);
  return R.createElement('div',{style:{background:'#fff',border:'1px solid #E8ECF0',borderRadius:12,padding:12,display:'flex',flexDirection:'column',overflow:'hidden',gridColumn:isWide(p.ex.id)?'1 / -1':'auto'}},
    R.createElement('div',{style:{display:'flex',justifyContent:'space-between',alignItems:'baseline',gap:8}},
      R.createElement('div',{style:{font:'700 13px '+FONT,color:'#11171C'}},p.ex.title),
      R.createElement('div',{style:{font:'10px ui-monospace,monospace',color:'#92A4B3'}},p.ex.id)),
    err?R.createElement('div',{style:{font:'11px ui-monospace,monospace',color:'#DD2C4D',marginTop:4}},err):null,
    R.createElement('div',{ref:box,style:{width:'100%',marginTop:6,overflow:'hidden',position:'relative'}},
      R.createElement('div',{ref:ref,style:{transformOrigin:'0 0'}})));}
function App(){var groups={};EXAMPLES.forEach(function(e){(groups[e.cat]=groups[e.cat]||[]).push(e);});
  return R.createElement('div',{style:{padding:26,fontFamily:FONT,background:'#F5F7FA',color:'#11171C'}},
    R.createElement('div',{style:{borderLeft:'6px solid #2272B4',paddingLeft:14,marginBottom:18}},
      R.createElement('h1',{style:{margin:0,fontSize:22}},PAGE_TITLE),
      R.createElement('p',{style:{margin:'4px 0 0',color:'#5F7281',fontSize:13}},EXAMPLES.length+' official examples from echarts.apache.org/examples (auto-ported, ECharts '+echarts.version+', default theme). Data inlined — the sandbox blocks network.')),
    Object.keys(groups).map(function(cat){return R.createElement('div',{key:cat,style:{marginBottom:26}},
      R.createElement('h2',{style:{margin:'0 0 12px',fontSize:15,color:'#2272B4',borderBottom:'2px solid #E8ECF0',paddingBottom:5}},cat+' ('+groups[cat].length+')'),
      R.createElement('div',{style:{display:'grid',gridTemplateColumns:'repeat(auto-fill,minmax(430px,1fr))',gap:14}},
        groups[cat].map(function(e){return R.createElement(Tile,{key:e.id,ex:e});})));}));}
module.exports.default=App;
"""


def load():
    return json.load(open(PORTED))


def page_code(title, cats, ported=None):
    ported = ported or load()
    exs = [e for e in ported["examples"] if e["cat"] in cats]
    keys = sorted({k for e in exs for k in e["data_keys"]})
    ec = open(ECHARTS_FILE, encoding="utf-8").read()
    parts = ["/** @custom-page-source jsx */\n",
             "var echarts=(function(){var module={exports:{}},exports=module.exports,define=undefined;\n", ec,
             "\n;return module.exports;})();\n",
             "var PAGE_TITLE=", json.dumps(title), ";\n",
             "var DATA={", ",".join("%s:%s" % (json.dumps(k), json.dumps(ported["DATA"][k], separators=(",", ":"))) for k in keys), "};\n",
             RUNTIME.replace("module.exports.default=App;", ""),
             "var EXAMPLES=[\n"]
    for e in exs:
        parts.append("{id:%s,cat:%s,title:%s,run:makeRunner(%s)},\n" % (
            json.dumps(e["id"]), json.dumps(e["cat"]), json.dumps(e["title"]), json.dumps(e["js"])))
    parts.append("];\nmodule.exports.default=App;\n")
    return "".join(parts), len(exs)


def page_specs(custom_page_widget):
    ported = load()
    specs = []
    for name, title, cats in PAGE_GROUPS:
        code, n = page_code("Gallery IV — " + title, cats, ported)
        if n:
            specs.append({"name": name, "displayName": "%s (%d)" % (title, n),
                          "widgets": [custom_page_widget("w_" + name, code, required_modules=[], w=12, h=max(40, n * 6))]})
    return specs


if __name__ == "__main__":
    import sys
    out = sys.argv[1]
    ported = load()
    for name, title, cats in PAGE_GROUPS:
        code, n = page_code(title, cats, ported)
        open(os.path.join(out, name + ".js"), "w").write(code)
        print(name, n, len(code) // 1024, "KB")
