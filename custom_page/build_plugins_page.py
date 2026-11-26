#!/usr/bin/env python3
"""Gallery III, tab 2 — "Maps & Plugins": D3 *plugins* (awesome-d3) and real MAPS inside a
Databricks AI/BI custom page.

The sandbox's curated d3@7 strips d3-geo, d3-dispatch, d3-random, d3-time intervals, etc.,
and `required_modules` only allows d3@7. So each plugin is pre-bundled by
`plugins/build_plugin.mjs` (esbuild): d3 modules the sandbox HAS are rewired to the page's own
`d3` (one shared selection/transition prototype); modules it STRIPS are bundled in. Bundles
live in `plugins/bundles/*.min.js` and are inlined here, only those a tile uses.

Every plugin here was verified rendering in the live sandbox (Nov 2026 probe).

Imported by build_custom_page.py (adds this as the dashboard's second page), or run alone:
  python3 build_plugins_page.py --emit-js out.js
"""
import argparse, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
PLUG = os.path.join(HERE, "plugins")

# bundle name -> file in plugins/bundles  (order = load order)
BUNDLES = ["geo", "topojson", "d3-cloud", "d3-sankey", "d3-hexbin", "d3-voronoi-treemap",
           "d3-svg-annotation", "d3-svg-legend", "textures", "venn.js", "d3-flame-graph",
           "roughjs", "d3-dag", "d3-funnel", "dagre-d3", "d3plus-text", "d3-area-label",
           "d3-beeswarm", "d3-loom", "d3-interpolate-path", "webcola", "d3fc-lite"]
# loom's bundle exports a factory (it needs d3.nest from d3-collection)
FACTORY = {"d3-loom": "LIB.make()"}

TILES = r"""
var PAL=['#2463EB','#2EB88A','#AB47BD','#F69E23','#DD2C4D','#1BA3BB','#9B61D1','#34B262','#92A4B3'];
var ACCENT='#2272B4', INK='#11171C', INK2='#5F7281', HILITE='#DD2C4D', GRIDC='#E8ECF0', CARD='#FFFFFF', CANVAS='#F5F7FA';
var SEQ=['#E5ECFA','#8CABEE','#2562E4','#0F3995'];var FONT='DM Sans, Inter, system-ui, sans-serif';
function S(h){return d3.select(h).append('svg').attr('viewBox','0 0 360 230').attr('width','100%').attr('height',230).style('font-family',FONT);}
function rng(seed){var a=seed>>>0;return function(){a|=0;a=a+0x6D2B79F5|0;var t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
var G=function(){return L.geo;}, T=function(){return L.topojson;};
var _land,_countries,_states,_nation;
function countries(){return _countries||(_countries=T().feature(WORLD,WORLD.objects.countries));}
function land(){return _land||(_land=T().feature(LAND,LAND.objects.land));}
function states(){return _states||(_states=T().feature(US,US.objects.states));}
function stateMesh(){return T().mesh(US,US.objects.states,function(a,b){return a!==b;});}
function nation(){return _nation||(_nation=T().feature(US,US.objects.nation));}
function centroidAlbers(f){return d3.geoPath?null:null;}

/* ================= Maps (d3-geo + topojson, inlined) ================= */
function worldMap(h){var p=G().geoNaturalEarth1().fitSize([356,226],{type:'Sphere'}).translate([180,115]);var path=G().geoPath(p);var s=S(h);
  s.append('path').attr('d',path({type:'Sphere'})).attr('fill','#EEF4FF');s.append('path').attr('d',path(G().geoGraticule10())).attr('stroke','#C7D2DE').attr('fill','none').attr('stroke-width',0.4);
  s.selectAll('path.c').data(countries().features).join('path').attr('class','c').attr('d',path).attr('fill',function(d,i){return PAL[i%8];}).attr('opacity',0.78).attr('stroke','#fff').attr('stroke-width',0.3)
   .append('title').text(function(d){return d.properties.name;});}
function worldChoropleth(h){var r=rng(3);var v={};countries().features.forEach(function(f){v[f.id]=r()*100;});var c=d3.scaleSequential(d3.interpolateBlues).domain([0,100]);
  var p=G().geoEqualEarth().fitSize([356,200],{type:'Sphere'}).translate([180,105]);var path=G().geoPath(p);var s=S(h);
  s.append('path').attr('d',path({type:'Sphere'})).attr('fill','#F5F7FA').attr('stroke','#C7D2DE');
  s.selectAll('path.c').data(countries().features).join('path').attr('class','c').attr('d',path).attr('fill',function(d){return c(v[d.id]);}).attr('stroke','#fff').attr('stroke-width',0.25).append('title').text(function(d){return d.properties.name+': '+Math.round(v[d.id]);});
  var lg=s.append('g').attr('transform','translate(110,214)');d3.range(10).forEach(function(i){lg.append('rect').attr('x',i*14).attr('width',14).attr('height',7).attr('fill',c(i*10+5));});lg.append('text').attr('x',-4).attr('y',7).attr('text-anchor','end').attr('font-size',8).attr('fill',INK2).text('0');lg.append('text').attr('x',144).attr('y',7).attr('font-size',8).attr('fill',INK2).text('100');}
function spinningGlobe(h){var p=G().geoOrthographic().fitSize([216,216],{type:'Sphere'}).translate([180,115]).clipAngle(90);var path=G().geoPath(p);var s=S(h);
  var sea=s.append('path').attr('fill','#0F3995');var grat=s.append('path').attr('fill','none').attr('stroke','rgba(255,255,255,0.18)').attr('stroke-width',0.5);var l=s.append('path').attr('fill','#2EB88A');
  var rot=0,drag=null;function draw(){p.rotate([rot,-18]);sea.attr('d',path({type:'Sphere'}));grat.attr('d',path(G().geoGraticule10()));l.attr('d',path(land()));}
  s.call(d3.drag().on('start',function(e){drag=[e.x,rot];}).on('drag',function(e){rot=drag[1]+(e.x-drag[0])*0.6;draw();}).on('end',function(){drag=null;}));
  draw();var iv=setInterval(function(){if(!drag){rot+=0.8;draw();}},40);return function(){clearInterval(iv);};}
function projectionTour(h){var names=['geoNaturalEarth1','geoRobinson','geoMollweide','geoWinkel3','geoAitoff','geoHammer','geoEckert4','geoInterruptedHomolosine','geoArmadillo','geoBerghaus','geoPolyhedralWaterman','geoGilbert'];
  var s=S(h);var sea=s.append('path').attr('fill','#EEF4FF').attr('stroke','#8CABEE');var gr=s.append('path').attr('fill','none').attr('stroke','#C7D2DE').attr('stroke-width',0.4);var l=s.append('path').attr('fill','#2463EB').attr('opacity',0.85);
  var lab=s.append('text').attr('x',8).attr('y',224).attr('font-size',10).attr('fill',INK2);var i=0;
  function show(){var n=names[i%names.length];var f=G()[n];if(!f){i++;return show();}var p=f().fitExtent([[8,8],[352,212]],{type:'Sphere'});var path=G().geoPath(p);
    sea.attr('d',path({type:'Sphere'}));gr.attr('d',path(G().geoGraticule10()));l.attr('d',path(land()));lab.text(n.replace('geo',''));}
  show();var iv=setInterval(function(){i++;show();},2200);return function(){clearInterval(iv);};}
function usChoropleth(h){var r=rng(7);var path=G().geoPath();var fs=states().features;var v={};fs.forEach(function(f){v[f.id]=Math.round(20+r()*80);});
  var c=d3.scaleQuantize().domain([20,100]).range(['#E5ECFA','#B9CBF5','#8CABEE','#5A86E8','#2562E4','#0F3995']);var s=S(h);var g=s.append('g').attr('transform','scale(0.37)translate(10,10)');
  g.selectAll('path').data(fs).join('path').attr('d',path).attr('fill',function(d){return c(v[d.id]);}).append('title').text(function(d){return d.properties.name+': '+v[d.id]+' DBU/day (synthetic)';});
  g.append('path').attr('d',path(stateMesh())).attr('fill','none').attr('stroke','#fff').attr('stroke-width',1.4);}
function usBubbles(h){var r=rng(11);var path=G().geoPath();var fs=states().features;var s=S(h);var g=s.append('g').attr('transform','scale(0.37)translate(10,10)');
  g.append('path').attr('d',path(nation())).attr('fill','#EEF1F5');g.append('path').attr('d',path(stateMesh())).attr('fill','none').attr('stroke','#fff').attr('stroke-width',1.5);
  var d=fs.map(function(f){return {c:path.centroid(f),v:r()*r()*1000,n:f.properties.name};}).filter(function(x){return isFinite(x.c[0]);}).sort(function(a,b){return b.v-a.v;});
  var rad=d3.scaleSqrt().domain([0,1000]).range([0,42]);g.selectAll('circle').data(d).join('circle').attr('cx',function(x){return x.c[0];}).attr('cy',function(x){return x.c[1];}).attr('r',function(x){return rad(x.v);}).attr('fill',HILITE).attr('fill-opacity',0.45).attr('stroke','#fff').attr('stroke-width',1.2).append('title').text(function(x){return x.n;});}
function usSpikes(h){var r=rng(13);var path=G().geoPath();var fs=states().features;var s=S(h);var g=s.append('g').attr('transform','scale(0.37)translate(10,30)');
  g.append('path').attr('d',path(nation())).attr('fill','#F2F4F7');g.append('path').attr('d',path(stateMesh())).attr('fill','none').attr('stroke','#fff').attr('stroke-width',1.2);
  var len=d3.scaleLinear().domain([0,1]).range([0,180]);var d=fs.map(function(f){return {c:path.centroid(f),v:Math.pow(r(),2)};}).filter(function(x){return isFinite(x.c[0]);}).sort(function(a,b){return a.c[1]-b.c[1];});
  g.selectAll('path.sp').data(d).join('path').attr('class','sp').attr('d',function(x){var hh=len(x.v);return 'M'+(x.c[0]-7)+','+x.c[1]+'L'+x.c[0]+','+(x.c[1]-hh)+'L'+(x.c[0]+7)+','+x.c[1];}).attr('fill',HILITE).attr('fill-opacity',0.3).attr('stroke',HILITE).attr('stroke-width',1.5);}
function usHexMap(h){var r=rng(17);var path=G().geoPath();var s=S(h);var g=s.append('g').attr('transform','scale(0.37)translate(10,10)');
  g.append('path').attr('d',path(nation())).attr('fill','#EEF1F5');var cs=states().features.map(function(f){return path.centroid(f);}).filter(function(c){return isFinite(c[0]);});
  var pts=[];cs.forEach(function(c){var n=Math.round(5+r()*r()*120);for(var i=0;i<n;i++)pts.push([c[0]+(r()-0.5)*90,c[1]+(r()-0.5)*60]);});
  var H=L['d3-hexbin'].hexbin().radius(18).extent([[0,0],[975,610]]);var bins=H(pts);var c=d3.scaleSequential(d3.interpolateYlOrRd).domain([0,d3.max(bins,function(b){return b.length;})]);
  g.selectAll('path.h').data(bins).join('path').attr('class','h').attr('d',H.hexagon(17)).attr('transform',function(b){return 'translate('+b.x+','+b.y+')';}).attr('fill',function(b){return c(b.length);}).attr('stroke','#fff').attr('stroke-width',0.8);}
function bivariate(h){var r=rng(19);var path=G().geoPath();var fs=states().features;var cols=['#e8e8e8','#ace4e4','#5ac8c8','#dfb0d6','#a5add3','#5698b9','#be64ac','#8c62aa','#3b4994'];
  var v={};fs.forEach(function(f){v[f.id]=[r()*3|0,r()*3|0];});var s=S(h);var g=s.append('g').attr('transform','scale(0.33)translate(10,20)');
  g.selectAll('path').data(fs).join('path').attr('d',path).attr('fill',function(d){var a=v[d.id];return cols[a[1]*3+a[0]];}).attr('stroke','#fff').attr('stroke-width',1);
  var lg=s.append('g').attr('transform','translate(318,150)rotate(-45)');for(var i=0;i<3;i++)for(var j=0;j<3;j++)lg.append('rect').attr('x',i*11).attr('y',(2-j)*11).attr('width',11).attr('height',11).attr('fill',cols[j*3+i]);
  s.append('text').attr('x',300).attr('y',200).attr('font-size',8).attr('fill',INK2).text('Spend → / Users ↑');}
function dorling(h){var r=rng(23);var path=G().geoPath();var fs=states().features;var nodes=fs.map(function(f){var c=path.centroid(f);return {x:c[0],y:c[1],x0:c[0],y0:c[1],v:Math.pow(r(),1.4),n:f.properties.name};}).filter(function(n){return isFinite(n.x);});
  var rad=d3.scaleSqrt().domain([0,1]).range([4,46]);nodes.forEach(function(n){n.r=rad(n.v);});
  var sim=d3.forceSimulation(nodes).force('x',d3.forceX(function(n){return n.x0;}).strength(0.2)).force('y',d3.forceY(function(n){return n.y0;}).strength(0.2)).force('c',d3.forceCollide(function(n){return n.r+1;})).stop();for(var i=0;i<160;i++)sim.tick();
  var s=S(h);var g=s.append('g').attr('transform','scale(0.37)translate(10,10)');var c=d3.scaleSequential(d3.interpolateViridis).domain([0,1]);
  g.selectAll('circle').data(nodes).join('circle').attr('cx',function(n){return n.x;}).attr('cy',function(n){return n.y;}).attr('r',function(n){return n.r;}).attr('fill',function(n){return c(n.v);}).attr('stroke','#fff').attr('stroke-width',1.5).append('title').text(function(n){return n.n;});}
function flightArcs(h){var hubs=[[-122.4,37.8,'SFO'],[-73.8,40.6,'JFK'],[-0.45,51.5,'LHR'],[2.55,49.0,'CDG'],[139.8,35.5,'HND'],[103.99,1.36,'SIN'],[151.2,-33.9,'SYD'],[55.4,25.25,'DXB'],[-46.5,-23.4,'GRU'],[77.1,28.6,'DEL']];
  var p=G().geoNaturalEarth1().fitSize([356,220],{type:'Sphere'}).translate([180,115]);var path=G().geoPath(p);var s=S(h);s.append('path').attr('d',path({type:'Sphere'})).attr('fill','#0B1A33');s.append('path').attr('d',path(land())).attr('fill','#1E3354');
  var routes=[];hubs.forEach(function(a,i){hubs.slice(i+1).forEach(function(b,j){if((i+j)%3===0)routes.push({type:'LineString',coordinates:[a.slice(0,2),b.slice(0,2)]});});});
  var paths=s.selectAll('path.r').data(routes).join('path').attr('class','r').attr('d',path).attr('fill','none').attr('stroke','#F69E23').attr('stroke-opacity',0.55).attr('stroke-width',1).attr('stroke-dasharray','4 6');
  s.selectAll('circle').data(hubs).join('circle').attr('transform',function(d){return 'translate('+p(d)+')';}).attr('r',2.6).attr('fill','#fff');
  var off=0;var iv=setInterval(function(){off-=1;paths.attr('stroke-dashoffset',off);},50);return function(){clearInterval(iv);};}
function tissot(h){var p=G().geoMercator().scale(52).translate([180,118]).clipExtent([[0,0],[360,230]]);var path=G().geoPath(p);var s=S(h);s.append('path').attr('d',path(land())).attr('fill','#E5ECFA');
  var circles=[];for(var y=-60;y<=60;y+=20)for(var x=-165;x<180;x+=30)circles.push(G().geoCircle().center([x,y]).radius(4)());
  s.selectAll('path.t').data(circles).join('path').attr('class','t').attr('d',path).attr('fill',HILITE).attr('fill-opacity',0.45).attr('stroke',HILITE).attr('stroke-width',0.5);
  s.append('text').attr('x',8).attr('y',222).attr('font-size',9).attr('fill',INK2).text("Tissot's indicatrix — Mercator area distortion");}

/* ================= Layout plugins ================= */
function wordCloud(h){var w='databricks lakehouse delta spark unity catalog genie mosaic photon serverless sql python apps lakebase governance streaming agents vector search notebooks dashboards lineage volumes clean rooms'.split(' ').map(function(t,i){return {text:t,size:11+((i*13)%32)};});
  var g=S(h).append('g').attr('transform','translate(180,115)');L['d3-cloud'].default().size([360,230]).words(w).padding(2).rotate(function(){return (Math.random()*2|0)*90;}).font(FONT).fontSize(function(d){return d.size;}).on('end',function(ws){
  g.selectAll('text').data(ws).join('text').attr('text-anchor','middle').attr('font-family',FONT).attr('font-weight',700).attr('font-size',function(d){return d.size;}).attr('fill',function(d,i){return PAL[i%8];}).attr('transform',function(d){return 'translate('+d.x+','+d.y+')rotate('+d.rotate+')';}).text(function(d){return d.text;});}).start();}
function sankeyPlugin(h){var K=L['d3-sankey'];var g=K.sankey().nodeWidth(10).nodePadding(10).nodeAlign(K.sankeyJustify).extent([[4,6],[300,224]])({nodes:['Kafka','S3','Postgres','Bronze','Silver','Gold','BI','ML','Apps'].map(function(n){return {name:n};}),links:[[0,3,4],[1,3,6],[2,3,3],[3,4,12],[4,5,10],[5,6,5],[5,7,3],[5,8,2],[4,7,2]].map(function(l){return {source:l[0],target:l[1],value:l[2]};})});
  var s=S(h);s.append('g').selectAll('path').data(g.links).join('path').attr('d',K.sankeyLinkHorizontal()).attr('stroke',function(d){return PAL[d.source.index%8];}).attr('stroke-width',function(d){return Math.max(1,d.width);}).attr('fill','none').attr('opacity',0.38).append('title').text(function(d){return d.source.name+' → '+d.target.name+': '+d.value;});
  s.append('g').selectAll('rect').data(g.nodes).join('rect').attr('x',function(d){return d.x0;}).attr('y',function(d){return d.y0;}).attr('width',10).attr('height',function(d){return d.y1-d.y0;}).attr('rx',2).attr('fill',INK);
  s.append('g').selectAll('text').data(g.nodes).join('text').attr('x',function(d){return d.x1+4;}).attr('y',function(d){return (d.y0+d.y1)/2+3;}).attr('font-size',9).attr('fill',INK).text(function(d){return d.name;});}
function hexbinPlugin(h){var H=L['d3-hexbin'].hexbin().radius(9).extent([[0,0],[360,230]]);var r=rng(29);var pts=d3.range(2200).map(function(){var a=r()*6.28,rr=Math.sqrt(-2*Math.log(r()+1e-9))*42;return [180+rr*Math.cos(a),115+rr*Math.sin(a)*0.7];});
  var b=H(pts);var c=d3.scaleSequential(d3.interpolateViridis).domain([0,d3.max(b,function(d){return d.length;})]);S(h).selectAll('path').data(b).join('path').attr('d',H.hexagon()).attr('transform',function(d){return 'translate('+d.x+','+d.y+')';}).attr('fill',function(d){return c(d.length);}).attr('stroke','#fff').attr('stroke-width',0.4);}
function voronoiTreemap(h){var root=d3.hierarchy({children:[{n:'Compute',children:[{n:'Jobs',v:22},{n:'All-purpose',v:12},{n:'Serverless',v:16}]},{n:'SQL',children:[{n:'Pro',v:14},{n:'Serverless SQL',v:18}]},{n:'AI',children:[{n:'Serving',v:10},{n:'Vector',v:6},{n:'Training',v:8}]},{n:'Storage',v:9},{n:'Apps',v:5}]}).sum(function(d){return d.v||0;});
  var cx=180,cy=115,R=108,clip=d3.range(48).map(function(i){var a=i/48*6.283;return [cx+R*Math.cos(a),cy+R*Math.sin(a)];});L['d3-voronoi-treemap'].voronoiTreemap().clip(clip).minWeightRatio(0.01)(root);var s=S(h);
  s.selectAll('path.l').data(root.leaves()).join('path').attr('class','l').attr('d',function(d){return 'M'+d.polygon.join('L')+'Z';}).attr('fill',function(d){var t=d;while(t.depth>1)t=t.parent;return PAL[root.children.indexOf(t)%8];}).attr('fill-opacity',function(d){return d.depth>1?0.7:0.9;}).attr('stroke','#fff').attr('stroke-width',1.5);
  s.selectAll('path.p').data(root.children).join('path').attr('class','p').attr('d',function(d){return 'M'+d.polygon.join('L')+'Z';}).attr('fill','none').attr('stroke','#fff').attr('stroke-width',4);
  s.selectAll('text').data(root.leaves()).join('text').attr('x',function(d){return d.polygon.site?d.polygon.site.x:d3.mean(d.polygon,function(p){return p[0];});}).attr('y',function(d){return (d.polygon.site?d.polygon.site.y:d3.mean(d.polygon,function(p){return p[1];}))+3;}).attr('text-anchor','middle').attr('font-size',8.5).attr('font-weight',600).attr('fill','#fff').text(function(d){return d.data.n;});}
function dagLayout(h){var D=L['d3-dag'];var g=D.graphStratify()([{id:'ingest'},{id:'bronze',parentIds:['ingest']},{id:'silver',parentIds:['bronze']},{id:'features',parentIds:['silver']},{id:'gold',parentIds:['silver']},{id:'model',parentIds:['features','gold']},{id:'dashboard',parentIds:['gold']},{id:'app',parentIds:['model','dashboard']}]);
  var sz=D.sugiyama().nodeSize([70,44]).gap([12,12])(g);var k=Math.min(340/Math.max(1,sz.width),205/Math.max(1,sz.height));var s=S(h).append('g').attr('transform','translate('+(180-sz.width*k/2)+',12)scale('+k+')');
  s.selectAll('path').data(Array.from(g.links())).join('path').attr('d',function(l){return d3.line().curve(d3.curveMonotoneY)(l.points);}).attr('stroke','#8CABEE').attr('fill','none').attr('stroke-width',2/k);
  var n=s.selectAll('g').data(Array.from(g.nodes())).join('g').attr('transform',function(d){return 'translate('+d.x+','+d.y+')';});n.append('circle').attr('r',13).attr('fill',function(d,i){return PAL[i%8];});n.append('text').attr('text-anchor','middle').attr('dy',27).attr('font-size',11).attr('fill',INK).text(function(d){return d.data.id;});}
function dagreGraph(h){var D=L['dagre-d3'].default;var g=new D.graphlib.Graph().setGraph({rankdir:'LR',nodesep:14,ranksep:26,marginx:4,marginy:4}).setDefaultEdgeLabel(function(){return {};});
  ['Source','Auto Loader','Bronze','DLT','Silver','Gold','Genie','Dashboard'].forEach(function(n,i){g.setNode(n,{label:n,rx:6,ry:6,padding:6,style:'fill:'+(i<2?'#FDF1E0':i<6?'#E5ECFA':'#E3F6EE')+';stroke:'+(i<2?'#F69E23':i<6?'#2463EB':'#2EB88A'),labelStyle:'font-size:11px;font-family:DM Sans,sans-serif'});});
  [['Source','Auto Loader'],['Auto Loader','Bronze'],['Bronze','DLT'],['DLT','Silver'],['Silver','Gold'],['Gold','Genie'],['Gold','Dashboard']].forEach(function(e){g.setEdge(e[0],e[1],{style:'stroke:#5F7281;fill:none',arrowheadStyle:'fill:#5F7281',curve:d3.curveBasis});});
  var s=S(h);var inner=s.append('g');new D.render()(inner,g);var gw=g.graph().width,gh=g.graph().height,k=Math.min(350/gw,220/gh);inner.attr('transform','translate('+(180-gw*k/2)+','+(115-gh*k/2)+')scale('+k+')');}
function colaLayout(h){var C=L.webcola;var nodes=d3.range(15).map(function(i){return {name:i,width:22,height:22};});var links=d3.range(1,15).map(function(i){return {source:Math.floor((i-1)/2),target:i};});
  new C.Layout().size([360,230]).nodes(nodes).links(links).avoidOverlaps(true).linkDistance(34).flowLayout('y',32).start(30,20,30,0,false);var s=S(h);
  s.selectAll('line').data(links).join('line').attr('x1',function(d){return d.source.x;}).attr('y1',function(d){return d.source.y;}).attr('x2',function(d){return d.target.x;}).attr('y2',function(d){return d.target.y;}).attr('stroke','#C7D2DE').attr('stroke-width',1.5);
  s.selectAll('rect').data(nodes).join('rect').attr('x',function(d){return d.x-10;}).attr('y',function(d){return d.y-10;}).attr('width',20).attr('height',20).attr('rx',5).attr('fill',function(d,i){return PAL[Math.floor(Math.log2(i+1))%8];});}
function beeswarmPlugin(h){var r=rng(31);var data=d3.range(180).map(function(){return {v:(r()+r()+r())/3*330+15,g:r()*4|0};});var arr=L['d3-beeswarm'].beeswarm().data(data).distributeOn(function(d){return d.v;}).radius(3.8).orientation('horizontal').side('symetric').arrange();
  var s=S(h);s.append('line').attr('x1',10).attr('x2',350).attr('y1',115).attr('y2',115).attr('stroke',GRIDC);s.selectAll('circle').data(arr).join('circle').attr('cx',function(d){return d.x;}).attr('cy',function(d){return 115+d.y;}).attr('r',3.4).attr('fill',function(d){return PAL[d.datum.g];});}
function vennPlugin(h){var V=L['venn.js'];d3.select(h).datum([{sets:['SQL'],size:14},{sets:['Python'],size:14},{sets:['ML'],size:9},{sets:['SQL','Python'],size:5},{sets:['Python','ML'],size:5},{sets:['SQL','ML'],size:2},{sets:['SQL','Python','ML'],size:1.5}]).call(V.VennDiagram().width(360).height(230).duration(0).colours?V.VennDiagram().width(360).height(230).duration(0):V.VennDiagram().width(360).height(230).duration(0));
  d3.select(h).selectAll('.venn-circle path').style('fill-opacity',0.35);d3.select(h).selectAll('text').style('font-family',FONT);}
function flameGraph(h){var st=document.createElement('style');st.textContent='.d3-flame-graph rect{stroke:#fff;stroke-width:1;fill-opacity:.9}.d3-flame-graph-label{pointer-events:none;white-space:nowrap;text-overflow:ellipsis;overflow:hidden;font:11px DM Sans,sans-serif;margin-left:4px;margin-top:3px;color:#11171C}.d3-flame-graph .fade{opacity:.6}';h.appendChild(st);var F=L['d3-flame-graph'].default.default||L['d3-flame-graph'].default;d3.select(h).datum({name:'query',value:100,children:[{name:'scan',value:45,children:[{name:'parquet read',value:28,children:[{name:'decompress',value:12}]},{name:'decode',value:15}]},{name:'join',value:35,children:[{name:'shuffle',value:20},{name:'hash build',value:15}]},{name:'aggregate',value:20,children:[{name:'partial',value:12}]}]})
  .call(F().width(Math.max(300,h.clientWidth||340)).height(220).cellHeight(22).transitionDuration(0).tooltip(false).sort(true));}
function funnelPlugin(h){var el=document.createElement('div');h.appendChild(el);var F=L['d3-funnel'].default&&L['d3-funnel'].default.default?L['d3-funnel'].default.default:L['d3-funnel'].default;
  new F(el).draw([{label:'Visits',value:12000},{label:'Signups',value:7400},{label:'Trials',value:4100},{label:'POCs',value:1600},{label:'Wins',value:620}],{chart:{width:Math.max(300,h.clientWidth||340),height:220,curve:{enabled:true},bottomPinch:1},block:{dynamicHeight:true,minHeight:26,fill:{scale:PAL},highlight:true},label:{format:'{l}: {f}',fontFamily:FONT,fontSize:'12px'}});}
function loomPlugin(h){var Lm=L['d3-loom'];var outers=['Spark','SQL','ML'];var data=[];outers.forEach(function(o,oi){['Ana','Ben','Cy','Dee','Eli'].forEach(function(p,pi){data.push({outer:o,inner:p,words:Math.round(5+((oi*7+pi*11)%30))});});});
  var loom=Lm.loom().padAngle(0.05).widthInner(function(){return 34;}).emptyPerc(0.25).value(function(d){return d.words;}).inner(function(d){return d.inner;}).outer(function(d){return d.outer;});
  var arc=d3.arc().innerRadius(90).outerRadius(100);var str=Lm.string().radius(88).thicknessInner(0);var g=S(h).append('g').attr('transform','translate(180,115)');var D=loom(data);
  g.selectAll('path.s').data(D).join('path').attr('class','s').attr('d',str).attr('fill',function(d){return PAL[outers.indexOf(d.outer.outername)];}).attr('opacity',0.5);
  g.selectAll('path.a').data(D.groups).join('path').attr('class','a').attr('d',arc).attr('fill',function(d,i){return PAL[i];});
  g.selectAll('text.i').data(D.innergroups).join('text').attr('class','i').attr('text-anchor','middle').attr('x',function(d){return d.x;}).attr('y',function(d){return d.y+3;}).attr('font-size',9).attr('fill',INK).text(function(d){return d.name;});}

/* ================= Annotation, text, texture ================= */
function annotations(h){var A=L['d3-svg-annotation'];var s=S(h);var data=d3.range(30).map(function(i){return [10+i*11.6,150-Math.sin(i/4)*60-i];});
  s.append('path').attr('d',d3.line().curve(d3.curveMonotoneX)(data)).attr('fill','none').attr('stroke',PAL[0]).attr('stroke-width',2.2);
  s.append('g').attr('class','annotation-group').style('font-size','10px').call(A.annotation().type(A.annotationCalloutCircle).annotations([{note:{title:'Peak',label:'Serverless GA',wrap:110},x:data[6][0],y:data[6][1],dx:52,dy:-22,subject:{radius:9},color:HILITE},{note:{title:'Dip',label:'Migration window',wrap:110},x:data[19][0],y:data[19][1],dx:-70,dy:28,subject:{radius:9},color:ACCENT}]));}
function legends(h){var Gl=L['d3-svg-legend'];var s=S(h).style('font-size','10px');s.append('g').attr('transform','translate(14,22)').call(Gl.legendColor().shapeWidth(32).orient('horizontal').cells(7).labelFormat(d3.format('.0f')).scale(d3.scaleSequential(d3.interpolateViridis).domain([0,100])));
  s.append('g').attr('transform','translate(14,96)').call(Gl.legendColor().shape('path',d3.symbol().type(d3.symbolCircle).size(110)()).shapePadding(6).scale(d3.scaleOrdinal().domain(['Jobs','SQL','ML','Apps']).range(PAL)));
  s.append('g').attr('transform','translate(200,96)').call(Gl.legendSize().shape('circle').shapePadding(16).labelOffset(14).cells(4).scale(d3.scaleSqrt().domain([0,100]).range([3,18])));}
function textBoxes(h){var s=S(h);var boxes=[[10,10,160,210,'Unity Catalog governs every table, model, volume, and dashboard across clouds with one permission model and full lineage.'],[190,10,160,90,'Short label'],[190,110,160,110,'This box auto-shrinks its font to fit, however much text is poured into it — handy for dynamic labels.']];
  s.selectAll('rect').data(boxes).join('rect').attr('x',function(d){return d[0];}).attr('y',function(d){return d[1];}).attr('width',function(d){return d[2];}).attr('height',function(d){return d[3];}).attr('rx',8).attr('fill','#F5F7FA').attr('stroke','#C7D2DE').attr('stroke-dasharray','3 3');
  new L['d3plus-text'].TextBox().select(s.node()).data(boxes.map(function(b){return {text:b[4],x:b[0]+8,y:b[1]+8,width:b[2]-16,height:b[3]-16};})).fontResize(true).fontMax(30).fontMin(7).fontFamily(FONT).fontColor(INK).render();}
function areaLabels(h){var keys=['Jobs','SQL','ML','Apps','DLT'];var r=rng(37);var data=d3.range(40).map(function(i){var o={i:i};keys.forEach(function(k,j){o[k]=3+Math.sin(i/6+j)*2+r();});return o;});
  var st=d3.stack().keys(keys).offset(d3.stackOffsetWiggle).order(d3.stackOrderInsideOut)(data);var x=d3.scaleLinear().domain([0,39]).range([0,360]),y=d3.scaleLinear().domain([d3.min(st,function(l){return d3.min(l,function(d){return d[0];});}),d3.max(st,function(l){return d3.max(l,function(d){return d[1];});})]).range([225,5]);
  var area=d3.area().x(function(d){return x(d.data.i);}).y0(function(d){return y(d[0]);}).y1(function(d){return y(d[1]);}).curve(d3.curveBasis);var s=S(h);
  s.selectAll('path').data(st).join('path').attr('d',area).attr('fill',function(d,i){return PAL[i];});s.selectAll('text').data(st).join('text').text(function(d){return d.key;}).attr('fill','#fff').attr('font-weight',700).attr('transform',L['d3-area-label'].areaLabel(area));}
function texturesPlugin(h){var Tx=L.textures.default;var s=S(h);var ts=[['lines',Tx.lines().stroke(PAL[0])],['circles',Tx.circles().fill(HILITE)],['diagonal',Tx.lines().orientation('3/8','7/8').stroke(PAL[1])],['hexagons',Tx.paths().d('hexagons').size(8).strokeWidth(1).stroke(PAL[2])],['waves',Tx.paths().d('waves').thicker().stroke(PAL[3])],['crosses',Tx.paths().d('crosses').lighter().thicker().stroke(PAL[5])]];
  ts.forEach(function(t,i){s.call(t[1]);var x=10+(i%3)*118,y=6+Math.floor(i/3)*112;s.append('rect').attr('x',x).attr('y',y).attr('width',105).attr('height',88).attr('rx',8).attr('fill',t[1].url()).attr('stroke','#C7D2DE');s.append('text').attr('x',x+52).attr('y',y+100).attr('text-anchor','middle').attr('font-size',9).attr('fill',INK2).text(t[0]);});}
function roughBars(h){var Rg=L.roughjs.default&&L.roughjs.default.svg?L.roughjs.default:(L.roughjs.default&&L.roughjs.default.default)||L.roughjs;var s=S(h).node();var rc=Rg.svg(s);
  [['Q1',40],['Q2',90],['Q3',65],['Q4',120],['Q5',80]].forEach(function(d,i){s.appendChild(rc.rectangle(24+i*58,198-d[1]*1.4,40,d[1]*1.4,{fill:PAL[i],fillStyle:['hachure','cross-hatch','zigzag','dots','solid'][i],hachureGap:5,roughness:1.6,stroke:INK}));var t=document.createElementNS('http://www.w3.org/2000/svg','text');t.setAttribute('x',44+i*58);t.setAttribute('y',214);t.setAttribute('text-anchor','middle');t.setAttribute('font-size','10');t.textContent=d[0];s.appendChild(t);});
  s.appendChild(rc.line(10,199,350,199,{roughness:2,stroke:INK}));s.appendChild(rc.circle(322,40,44,{fill:'#F69E23',fillStyle:'sunburst',roughness:1.2}));}
function pathMorph(h){var I=L['d3-interpolate-path'].interpolatePath;var r=rng(41);function mk(n){return d3.line().curve(d3.curveCatmullRom)(d3.range(n).map(function(i){return [10+i*340/(n-1),115+(r()-0.5)*150];}));}
  var s=S(h);var a=mk(6),b=mk(18);var p=s.append('path').attr('d',a).attr('fill','none').attr('stroke',PAL[2]).attr('stroke-width',3).attr('stroke-linecap','round');var t=0,dir=1,f=I(a,b);
  var iv=setInterval(function(){t+=0.02*dir;if(t>=1){t=1;dir=-1;a=b;b=mk(4+(r()*16|0));f=I(b,a);}if(t<=0){t=0;dir=1;}p.attr('d',f(t));},30);return function(){clearInterval(iv);};}
function d3fcFinance(h){var F=L['d3fc-lite'];var data=F.randomFinancial().startDate(new Date(2026,0,1))(64);var bb=F.indicatorBollingerBands().value(function(d){return d.close;})(data);
  var x=d3.scaleTime().domain(d3.extent(data,function(d){return d.date;})).range([8,352]),y=d3.scaleLinear().domain([d3.min(data,function(d){return d.low;}),d3.max(data,function(d){return d.high;})]).nice().range([222,8]);var s=S(h);
  var pts=data.map(function(d,i){return {date:d.date,b:bb[i]};}).filter(function(d){return d.b&&d.b.upper;});s.append('path').attr('d',d3.area().x(function(d){return x(d.date);}).y0(function(d){return y(d.b.lower);}).y1(function(d){return y(d.b.upper);})(pts)).attr('fill','rgba(36,99,235,0.12)');
  s.append('path').attr('d',d3.line().x(function(d){return x(d.date);}).y(function(d){return y(d.b.average);})(pts)).attr('fill','none').attr('stroke',PAL[0]).attr('stroke-dasharray','3 3');
  s.append('g').datum(data).call(F.seriesSvgCandlestick().xScale(x).yScale(y).bandwidth(3.6));s.selectAll('.up path').attr('fill',PAL[1]).attr('stroke',PAL[1]);s.selectAll('.down path').attr('fill',HILITE).attr('stroke',HILITE);}

var SECTIONS=[
 ['Maps — world (d3-geo + topojson, inlined)',[['World map (Natural Earth)',worldMap],['World choropleth (Equal Earth)',worldChoropleth],['Spinning globe (drag to rotate)',spinningGlobe],['Projection tour (12 projections)',projectionTour],['Flight routes (great circles)',flightArcs],["Tissot's indicatrix",tissot]]],
 ['Maps — United States',[['US choropleth',usChoropleth],['Bubble map',usBubbles],['Spike map',usSpikes],['Hexbin map',usHexMap],['Bivariate choropleth',bivariate],['Dorling cartogram',dorling]]],
 ['Layout plugins (awesome-d3)',[['Word cloud (d3-cloud)',wordCloud],['Sankey (d3-sankey)',sankeyPlugin],['Hexbin (d3-hexbin)',hexbinPlugin],['Voronoi treemap (d3-voronoi-treemap)',voronoiTreemap],['DAG — Sugiyama (d3-dag)',dagLayout],['Directed graph (dagre-d3)',dagreGraph],['Constraint layout (WebCola)',colaLayout],['Beeswarm (d3-beeswarm)',beeswarmPlugin],['Venn / Euler (venn.js)',vennPlugin],['Flame graph (d3-flame-graph)',flameGraph],['Funnel (d3-funnel)',funnelPlugin],['Loom (d3-loom)',loomPlugin],['Candlestick + Bollinger (d3fc)',d3fcFinance]]],
 ['Annotation, text & texture',[['Annotations (d3-svg-annotation)',annotations],['Legends (d3-svg-legend)',legends],['Auto-fit text (d3plus-text)',textBoxes],['Streamgraph area labels (d3-area-label)',areaLabels],['SVG textures (textures.js)',texturesPlugin],['Hand-drawn (rough.js)',roughBars],['Path morphing (d3-interpolate-path)',pathMorph]]]
];
function Tile(props){var ref=R.useRef(null);
  R.useEffect(function(){var host=ref.current;if(!host)return;host.innerHTML='';var cleanup;try{cleanup=props.draw(host);}catch(e){host.innerHTML='<div style="color:#B00020;font:11px ui-monospace,monospace;padding:8px">'+String((e&&e.message)||e)+'</div>';}
    return function(){if(typeof cleanup==='function')try{cleanup();}catch(_){}};},[]);
  return R.createElement('div',{style:{background:CARD,border:'1px solid '+GRIDC,borderRadius:12,padding:14,display:'flex',flexDirection:'column'}},
    R.createElement('div',{style:{fontFamily:FONT,fontWeight:700,fontSize:13,marginBottom:8,color:INK}},props.title),R.createElement('div',{ref:ref,style:{flex:1,minHeight:230}}));}
function App(){var count=0;SECTIONS.forEach(function(s){count+=s[1].length;});var nl=Object.keys(L).filter(function(k){return !L[k].__err;}).length;
  var errs=Object.keys(L).filter(function(k){return L[k].__err;});
  return R.createElement('div',{style:{padding:26,fontFamily:FONT,background:CANVAS,color:INK}},
    R.createElement('div',{style:{borderLeft:'6px solid '+ACCENT,paddingLeft:14,marginBottom:4}},
      R.createElement('h1',{style:{margin:0,fontSize:24,letterSpacing:'-0.3px'}},'Du Bois Custom-Viz Gallery III — Maps & Plugins'),
      R.createElement('p',{style:{margin:'4px 0 0',color:INK2,fontSize:13}},count+' tiles · '+nl+' awesome-d3 libraries inlined into the custom page, sharing the sandbox d3 — real maps via bundled d3-geo + topojson.'+(errs.length?' (load errors: '+errs.join(', ')+')':''))),
    R.createElement('div',{style:{height:18}}),
    SECTIONS.map(function(sec,si){return R.createElement('div',{key:si,style:{marginBottom:28}},
      R.createElement('h2',{style:{margin:'0 0 12px',fontSize:15,color:ACCENT,borderBottom:'2px solid '+GRIDC,paddingBottom:5}},sec[0]),
      R.createElement('div',{style:{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(300px,1fr))',gap:16}},
        sec[1].map(function(t,i){return R.createElement(Tile,{key:i,title:t[0],draw:t[1]});})));}));}
module.exports.default=App;
"""


def page_code():
    out = ["/** @custom-page-source jsx */\nvar R=require('react');var d3=require('d3');var __SANDBOX_D3__=d3;var L={};\n"]
    for n in BUNDLES:
        src = open(os.path.join(PLUG, "bundles", n + ".min.js"), encoding="utf-8").read()
        ret = FACTORY.get(n, "LIB")
        out.append("try{L[%s]=(function(){%s\n;return %s;})();}catch(e){L[%s]={__err:String(e&&e.message||e)};}\n"
                   % (json.dumps(n), src, ret, json.dumps(n)))
    for var, f in [("WORLD", "countries-110m.json"), ("LAND", "land-110m.json"), ("US", "states-albers-10m.json")]:
        out.append("var %s=%s;\n" % (var, open(os.path.join(PLUG, f)).read()))
    out.append(TILES)
    return "".join(out)


def page_spec(custom_page_widget):
    return {"name": "plugins", "displayName": "Maps & Plugins",
            "widgets": [custom_page_widget("w_plugins", page_code(), w=12, h=90)]}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--emit-js", required=True)
    a = ap.parse_args()
    c = page_code()
    open(a.emit_js, "w", encoding="utf-8").write(c)
    print("wrote", a.emit_js, len(c) // 1024, "KB")
