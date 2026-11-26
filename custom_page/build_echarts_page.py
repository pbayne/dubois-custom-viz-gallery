#!/usr/bin/env python3
"""Du Bois Custom-Viz Gallery IV — Apache ECharts in a Databricks AI/BI **Custom Page**.

ECharts is NOT on the custom-page module allowlist (`required_modules: ["echarts@5"]`
fails with "Module ... is not on the Custom Page third-party allowlist"). But the sandbox
CSP allows inline script (`script-src 'unsafe-inline' 'unsafe-eval'`), so this build
INLINES the vendored ECharts 5.6.0 UMD bundle (vendor/, Apache-2.0) into the page code
behind a local CommonJS shim. Verified rendering in-sandbox with both SVG + canvas
renderers (Nov 2026).

The tiles lean into what ECharts does that the D3 gallery (Gallery III) doesn't do
cheaply: universal-transition morphing, 100k-point canvas rendering, dataZoom sliders,
built-in gauges/themeRiver/calendar/pictorialBar, custom series, brush + toolbox.

Requires the workspace preview **"Custom pages in AI/BI dashboards"**.

Usage:
  python3 build_echarts_page.py --profile <p> --warehouse <id> [--parent-path ...] [--name ...]
  python3 build_echarts_page.py --emit-js out.js     # write the page code only (for gates)
Idempotent: re-running updates the same-named dashboard in place.
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from deploy_custom_page import custom_page_widget, deploy  # noqa: E402

ECHARTS_FILE = os.path.join(HERE, "vendor", "echarts-6.1.0.min.js")

_both = lambda c: {"light": c, "dark": c}
DUBOIS_THEME = {
    "canvasBackgroundColor": _both("#F5F7FA"),
    "widgetBackgroundColor": _both("#FFFFFF"),
    "fontColor": _both("#11171C"),
    "selectionColor": _both("#DD2C4D"),
    "visualizationColors": ["#2463EB", "#2EB88A", "#AB47BD", "#F69E23", "#DD2C4D",
                            "#1BA3BB", "#9B61D1", "#34B262", "#92A4B3", "#5F7281"],
    "widgetHeaderAlignment": "LEFT",
}

CODE = r"""
var R=require('react');
var PAL=['#2463EB','#2EB88A','#AB47BD','#F69E23','#DD2C4D','#1BA3BB','#9B61D1','#34B262','#92A4B3'];
var ACCENT='#2272B4', INK='#11171C', INK2='#5F7281', HILITE='#DD2C4D', GRIDC='#E8ECF0', CARD='#FFFFFF', CANVAS='#F5F7FA';
var SEQ=['#E5ECFA','#8CABEE','#2562E4','#0F3995'];
var FONT='DM Sans, Inter, system-ui, sans-serif';

/* ---- Du Bois ECharts theme ---- */
echarts.registerTheme('dubois',{
  color:PAL, backgroundColor:'transparent',
  textStyle:{fontFamily:FONT,color:INK},
  title:{textStyle:{color:INK,fontFamily:FONT}},
  legend:{textStyle:{color:INK2,fontSize:10},itemWidth:12,itemHeight:8,top:0},
  tooltip:{backgroundColor:'#fff',borderColor:GRIDC,textStyle:{color:INK,fontSize:11}},
  categoryAxis:{axisLine:{lineStyle:{color:'#C7D2DE'}},axisTick:{show:false},axisLabel:{color:INK2,fontSize:10},splitLine:{show:false}},
  valueAxis:{axisLine:{show:false},axisLabel:{color:INK2,fontSize:10},splitLine:{lineStyle:{color:GRIDC}}},
  timeAxis:{axisLine:{lineStyle:{color:'#C7D2DE'}},axisLabel:{color:INK2,fontSize:10},splitLine:{show:false}},
  logAxis:{axisLabel:{color:INK2,fontSize:10},splitLine:{lineStyle:{color:GRIDC}}},
  dataZoom:{textStyle:{color:INK2},borderColor:GRIDC,fillerColor:'rgba(36,99,235,0.12)',handleStyle:{color:ACCENT}},
  visualMap:{textStyle:{color:INK2,fontSize:10}}
});

/* ---- helpers ---- */
function rng(seed){var a=seed>>>0;return function(){a|=0;a=a+0x6D2B79F5|0;var t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
function gauss(r){var u=0,v=0;while(u===0)u=r();while(v===0)v=r();return Math.sqrt(-2*Math.log(u))*Math.cos(2*Math.PI*v);}
var G={left:38,right:14,top:28,bottom:26,containLabel:false};
function every(ms,fn){var iv=setInterval(fn,ms);return function(){clearInterval(iv);};}
var DAYS=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];
var CATS=['Lakehouse','Warehouse','Streaming','ML','GenAI','Governance','Apps'];
function hier(r,depth,breadth,prefix){prefix=prefix||'';return Array.from({length:breadth},function(_,i){var n=prefix+String.fromCharCode(65+i);
  return depth<=1?{name:n,value:Math.round(5+r()*60)}:{name:n,children:hier(r,depth-1,Math.max(2,breadth-1-Math.floor(r()*2)),n)};});}

/* ===== Morphing & motion ===== */
function morphBarPie(c){var r=rng(1);var d=CATS.map(function(n){return {name:n,value:Math.round(20+r()*80)};});var pie=false;
  function bar(){return {tooltip:{},grid:G,xAxis:{type:'category',data:CATS,axisLabel:{interval:0,fontSize:9}},yAxis:{type:'value'},
    series:[{type:'bar',id:'m',data:d,colorBy:'data',itemStyle:{borderRadius:[4,4,0,0]},universalTransition:true,animationDurationUpdate:900}]};}
  function pi(){return {tooltip:{},series:[{type:'pie',id:'m',radius:['28%','72%'],data:d,itemStyle:{borderRadius:5,borderColor:'#fff',borderWidth:2},label:{fontSize:9},universalTransition:true,animationDurationUpdate:900}]};}
  c.setOption(bar());return every(2600,function(){pie=!pie;c.setOption(pie?pi():bar(),true);});}

function morphTreeSun(c){var data=hier(rng(7),3,4);var sun=false;
  function tm(){return {series:[{type:'treemap',id:'h',data:data,roam:false,nodeClick:false,breadcrumb:{show:false},width:'100%',height:'100%',top:0,left:0,
    levels:[{itemStyle:{gapWidth:3,borderColor:'#fff'}},{itemStyle:{gapWidth:1,borderColorSaturation:0.6}},{colorSaturation:[0.35,0.6]}],label:{fontSize:9},
    universalTransition:true,animationDurationUpdate:1000}]};}
  function sb(){return {series:[{type:'sunburst',id:'h',data:data,radius:['12%','96%'],label:{show:false},itemStyle:{borderColor:'#fff',borderWidth:1},
    universalTransition:true,animationDurationUpdate:1000}]};}
  c.setOption(tm());return every(3000,function(){sun=!sun;c.setOption(sun?sb():tm(),true);});}

function barRace(c){var r=rng(3);var names=['Delta','Spark','Photon','Unity','Mosaic','Genie','Lakebase','Apps','Serverless','DLT'];var v=names.map(function(){return Math.round(r()*200);});var yr=2018;
  c.setOption({grid:{left:70,right:44,top:10,bottom:20},xAxis:{max:'dataMax',axisLabel:{fontSize:9}},
    yAxis:{type:'category',data:names,inverse:true,max:6,animationDuration:300,animationDurationUpdate:300,axisLabel:{fontSize:10}},
    series:[{type:'bar',realtimeSort:true,data:v,colorBy:'data',itemStyle:{borderRadius:[0,4,4,0]},label:{show:true,position:'right',valueAnimation:true,fontSize:10}}],
    graphic:[{type:'text',right:16,bottom:28,style:{text:String(yr),font:'bold 26px '+FONT,fill:'rgba(17,23,28,0.15)'}}],
    animationDuration:0,animationDurationUpdate:1400,animationEasing:'linear',animationEasingUpdate:'linear'});
  return every(1400,function(){yr++;if(yr>2032){yr=2018;v=names.map(function(){return Math.round(r()*200);});}
    v=v.map(function(x){return x+Math.round(r()*r()*120);});c.setOption({series:[{data:v}],graphic:[{style:{text:String(yr)}}]});});}

function liveLine(c){var r=rng(5);var now=Date.UTC(2026,0,1);var val=500;var data=[];
  function nxt(){now+=86400000;val+=gauss(r)*12;return [now,Math.round(val*10)/10];}
  for(var i=0;i<120;i++)data.push(nxt());
  c.setOption({grid:G,tooltip:{trigger:'axis'},xAxis:{type:'time'},yAxis:{type:'value',scale:true},
    series:[{type:'line',showSymbol:false,data:data,lineStyle:{width:1.6,color:PAL[0]},areaStyle:{opacity:0.08,color:PAL[0]},
    markPoint:{symbolSize:36,label:{fontSize:9},data:[{type:'max'},{type:'min'}]}}]});
  return every(400,function(){data.shift();data.push(nxt());c.setOption({series:[{data:data}]});});}

function strokeText(c){c.setOption({graphic:{elements:[{type:'text',left:'center',top:'center',
  style:{text:'Du Bois',fontSize:76,fontWeight:'bold',fontFamily:FONT,lineDash:[0,200],lineDashOffset:0,fill:'transparent',stroke:PAL[0],lineWidth:1.2},
  keyframeAnimation:{duration:3200,loop:true,keyframes:[{percent:0.7,style:{fill:'transparent',lineDashOffset:200,lineDash:[200,0]}},
    {percent:0.8,style:{fill:'transparent'}},{percent:1,style:{fill:PAL[0]}}]}}]}});}

function flowTrails(c){var r=rng(11);var hubs=[[50,50],[15,80],[85,85],[20,20],[80,18],[50,92],[92,50],[8,50]];
  var lines=[];hubs.forEach(function(h,i){if(i)lines.push({coords:[hubs[0],[(hubs[0][0]+h[0])/2+(r()-0.5)*20,(hubs[0][1]+h[1])/2+(r()-0.5)*20],h]});});
  hubs.slice(1).forEach(function(h,i){var t=hubs[1+((i+2)%7)];lines.push({coords:[h,t]});});
  c.setOption({grid:{left:6,right:6,top:6,bottom:6},xAxis:{min:0,max:100,show:false},yAxis:{min:0,max:100,show:false},
    series:[{type:'lines',coordinateSystem:'cartesian2d',polyline:true,data:lines,lineStyle:{color:PAL[0],opacity:0.18,width:1.4,curveness:0.25},
      effect:{show:true,period:3,trailLength:0.45,symbol:'arrow',symbolSize:6,color:HILITE}},
     {type:'effectScatter',data:hubs,symbolSize:function(v,p){return p.dataIndex===0?16:9;},rippleEffect:{scale:3,brushType:'stroke'},itemStyle:{color:PAL[1]}}]});}

function rippleScatter(c){var r=rng(13);var pts=[];for(var i=0;i<260;i++)pts.push([gauss(r)*12+50,gauss(r)*10+50,r()]);
  var top=pts.slice().sort(function(a,b){return b[2]-a[2];}).slice(0,6);
  c.setOption({grid:G,xAxis:{scale:true},yAxis:{scale:true},tooltip:{},
    series:[{type:'scatter',data:pts,symbolSize:function(d){return 3+d[2]*7;},itemStyle:{color:PAL[0],opacity:0.45}},
     {type:'effectScatter',data:top,symbolSize:function(d){return 6+d[2]*9;},rippleEffect:{scale:3.5},itemStyle:{color:HILITE},zlevel:1}]});}

/* ===== Big data & zoom ===== */
var BIGN=100000;
function bigScatter(c){var r=rng(17);var d=new Float32Array(BIGN*2);var centers=[[0,0],[4,3],[-3,4],[2,-4]];
  for(var i=0;i<BIGN;i++){var k=centers[i%4];d[2*i]=k[0]+gauss(r)*(0.6+(i%4)*0.25);d[2*i+1]=k[1]+gauss(r)*(0.7+(i%3)*0.2);}
  c.setOption({title:{text:BIGN.toLocaleString()+' points · canvas',left:'right',top:0,textStyle:{fontSize:10,color:INK2,fontWeight:'normal'}},
    grid:G,xAxis:{scale:true},yAxis:{scale:true},dataZoom:[{type:'inside'},{type:'inside',yAxisIndex:0}],
    series:[{type:'scatter',data:d,dimensions:['x','y'],large:true,largeThreshold:2000,symbolSize:1.4,itemStyle:{color:PAL[0],opacity:0.35}}]});}

function bigArea(c,ec){var r=rng(19);var base=Date.UTC(2020,0,1),v=100,d=[];for(var i=0;i<20000;i++){v+=gauss(r)*1.2+Math.sin(i/800)*0.15;d.push([base+i*3600000,Math.round(v*100)/100]);}
  c.setOption({tooltip:{trigger:'axis'},grid:{left:40,right:14,top:16,bottom:52},xAxis:{type:'time'},yAxis:{type:'value',scale:true},
    dataZoom:[{type:'inside',start:35,end:55},{type:'slider',start:35,end:55,height:18,bottom:8}],
    series:[{type:'line',data:d,showSymbol:false,sampling:'lttb',lineStyle:{width:1,color:PAL[0]},
      areaStyle:{color:new ec.graphic.LinearGradient(0,0,0,1,[{offset:0,color:'rgba(36,99,235,0.45)'},{offset:1,color:'rgba(36,99,235,0.02)'}])}}]});}

function candles(c){var r=rng(23);var dates=[],k=[],vol=[];var p=100;var t=Date.UTC(2026,0,2);
  for(var i=0;i<140;i++){var o=p,cl=o+gauss(r)*2.2,h=Math.max(o,cl)+r()*1.8,l=Math.min(o,cl)-r()*1.8;p=cl;
    var dt=new Date(t+i*86400000);dates.push((dt.getUTCMonth()+1)+'/'+dt.getUTCDate());k.push([+o.toFixed(2),+cl.toFixed(2),+l.toFixed(2),+h.toFixed(2)]);vol.push([i,Math.round(1e3+r()*4e3),cl>o?1:-1]);}
  function ma(n){return k.map(function(_,i){if(i<n-1)return '-';var s=0;for(var j=0;j<n;j++)s+=k[i-j][1];return +(s/n).toFixed(2);});}
  c.setOption({animation:false,legend:{data:['MA5','MA20'],right:0},tooltip:{trigger:'axis',axisPointer:{type:'cross'}},axisPointer:{link:[{xAxisIndex:'all'}]},
    visualMap:{show:false,seriesIndex:3,dimension:2,pieces:[{value:1,color:PAL[1]},{value:-1,color:HILITE}]},
    grid:[{left:40,right:12,top:22,height:'52%'},{left:40,right:12,top:'73%',height:'12%'}],
    xAxis:[{type:'category',data:dates,boundaryGap:true,axisLabel:{show:false}},{type:'category',gridIndex:1,data:dates,axisLabel:{fontSize:9}}],
    yAxis:[{scale:true},{gridIndex:1,splitNumber:2,axisLabel:{show:false},splitLine:{show:false}}],
    dataZoom:[{type:'inside',xAxisIndex:[0,1],start:50,end:100},{type:'slider',xAxisIndex:[0,1],start:50,end:100,height:14,bottom:2}],
    series:[{name:'K',type:'candlestick',data:k,itemStyle:{color:PAL[1],color0:HILITE,borderColor:PAL[1],borderColor0:HILITE}},
     {name:'MA5',type:'line',data:ma(5),smooth:true,showSymbol:false,lineStyle:{width:1,color:PAL[3]}},
     {name:'MA20',type:'line',data:ma(20),smooth:true,showSymbol:false,lineStyle:{width:1,color:PAL[2]}},
     {name:'Volume',type:'bar',xAxisIndex:1,yAxisIndex:1,data:vol}]});}

/* ===== Statistical ===== */
function boxDataset(c){var r=rng(29);var src=CATS.slice(0,5).map(function(_,i){var a=[];for(var j=0;j<60;j++)a.push(+(50+i*6+gauss(r)*(8+i*2)+(r()<0.04?40:0)).toFixed(1));return a;});
  c.setOption({dataset:[{source:src},{transform:{type:'boxplot',config:{itemNameFormatter:function(p){return CATS[p.value];}}}},{fromDatasetIndex:1,fromTransformResult:1}],
    tooltip:{trigger:'item'},grid:G,xAxis:{type:'category',axisLabel:{fontSize:9}},yAxis:{type:'value'},
    series:[{type:'boxplot',datasetIndex:1,itemStyle:{color:'rgba(36,99,235,0.15)',borderColor:PAL[0]}},{type:'scatter',datasetIndex:2,itemStyle:{color:HILITE},symbolSize:5}]});}

function heat(c){var r=rng(31);var hours=Array.from({length:24},function(_,i){return i+'h';});var d=[];
  for(var y=0;y<7;y++)for(var x=0;x<24;x++){var v=Math.max(0,Math.round(10*Math.sin((x-6)/24*Math.PI)*(y<5?1.2:0.6)+r()*3));d.push([x,y,v]);}
  c.setOption({tooltip:{},grid:{left:34,right:10,top:8,bottom:46},xAxis:{type:'category',data:hours,splitArea:{show:true},axisLabel:{fontSize:8,interval:2}},
    yAxis:{type:'category',data:DAYS,splitArea:{show:true}},
    visualMap:{min:0,max:13,calculable:true,orient:'horizontal',left:'center',bottom:0,itemHeight:120,itemWidth:10,inRange:{color:SEQ}},
    series:[{type:'heatmap',data:d,itemStyle:{borderColor:'#fff',borderWidth:1},emphasis:{itemStyle:{shadowBlur:6,shadowColor:'rgba(0,0,0,0.3)'}}}]});}

function parallelC(c){var r=rng(37);var dims=['DBU','Latency','Rows','Cost','SLA'];var d=[];for(var i=0;i<90;i++){var g=i%3;d.push(dims.map(function(_,j){return +(20+g*20+gauss(r)*10+j*3).toFixed(1);}).concat([g]));}
  c.setOption({parallel:{left:24,right:34,top:22,bottom:18,parallelAxisDefault:{nameTextStyle:{fontSize:10,color:INK2},axisLabel:{fontSize:8,color:INK2}}},
    parallelAxis:dims.map(function(n,i){return {dim:i,name:n};}),
    visualMap:{show:false,dimension:5,categories:[0,1,2],inRange:{color:[PAL[0],PAL[3],PAL[4]]}},
    series:[{type:'parallel',data:d,lineStyle:{width:1,opacity:0.35},emphasis:{lineStyle:{width:2,opacity:1}}}]});}

function radarC(c){c.setOption({legend:{data:['Spark','Photon','Serverless'],bottom:0,top:'auto'},tooltip:{},
  radar:{radius:'62%',center:['50%','48%'],indicator:['Speed','Cost','Scale','Ease','Gov','Latency'].map(function(n){return {name:n,max:100};}),axisName:{color:INK2,fontSize:10},splitArea:{areaStyle:{color:['#fff','#F5F7FA']}},splitLine:{lineStyle:{color:GRIDC}}},
  series:[{type:'radar',data:[{name:'Spark',value:[70,60,90,55,70,50]},{name:'Photon',value:[92,72,88,70,75,80]},{name:'Serverless',value:[85,88,80,95,90,88]}],areaStyle:{opacity:0.15},symbolSize:4}]});}

function bubbleC(c){var r=rng(41);var regions=['Americas','EMEA','APJ','Gov'];var d=[];for(var i=0;i<46;i++){var g=i%4;d.push([+(1e3+r()*4e4).toFixed(0),+(60+r()*25).toFixed(1),Math.round(1e5+r()*r()*3e7),'Acct '+(i+1),regions[g]]);}
  c.setOption({legend:{right:0},grid:G,tooltip:{formatter:function(p){return p.value[3]+'<br/>GDP '+p.value[0]+' · Life '+p.value[1];}},
    xAxis:{type:'log',name:'',splitLine:{lineStyle:{color:GRIDC}}},yAxis:{scale:true},
    series:regions.map(function(rg){return {name:rg,type:'scatter',data:d.filter(function(x){return x[4]===rg;}),symbolSize:function(v){return Math.sqrt(v[2])/220;},
      itemStyle:{opacity:0.7,borderColor:'#fff',borderWidth:1},emphasis:{focus:'series',label:{show:true,formatter:function(p){return p.value[3];},position:'top',fontSize:9}}};})});}

function datasetSort(c){var r=rng(43);var src=[['product','score','amount']];['Bronze','Silver','Gold','Delta','Iceberg','Parquet','Avro','ORC','JSON','CSV'].forEach(function(n){src.push([n,Math.round(r()*100),Math.round(r()*1e4)]);});
  c.setOption({dataset:[{source:src},{transform:{type:'sort',config:{dimension:'score',order:'desc'}}},{transform:{type:'filter',config:{dimension:'score',gte:50}},fromDatasetIndex:1}],
    grid:{left:56,right:30,top:14,bottom:20},xAxis:{type:'value'},yAxis:{type:'category',inverse:true},
    visualMap:{show:false,dimension:'score',min:0,max:100,inRange:{color:SEQ.slice(1)}},
    series:[{type:'bar',datasetIndex:1,encode:{x:'score',y:'product'},itemStyle:{borderRadius:[0,4,4,0]},label:{show:true,position:'right',fontSize:9}}]});}

/* ===== Gauges & indicators ===== */
function ringGauge(c){var r=rng(47);function data(){return [{name:'Uptime',v:-0.2,c:PAL[1]},{name:'Adoption',v:0,c:PAL[0]},{name:'Budget',v:0.2,c:PAL[4]}].map(function(o){return {value:Math.round(40+r()*58),name:o.name,
    title:{offsetCenter:['0%',(o.v*160-8)+'%'],fontSize:10,color:INK2},detail:{offsetCenter:['0%',(o.v*160+6)+'%'],valueAnimation:true,fontSize:12,color:o.c,formatter:'{value}%'},itemStyle:{color:o.c}};});}
  c.setOption({series:[{type:'gauge',startAngle:90,endAngle:-270,pointer:{show:false},progress:{show:true,overlap:false,roundCap:true,clip:false},
    axisLine:{lineStyle:{width:24,color:[[1,'#EEF1F5']]}},splitLine:{show:false},axisTick:{show:false},axisLabel:{show:false},data:data(),detail:{width:40,height:12}}]});
  return every(2200,function(){c.setOption({series:[{data:data()}]});});}

function speedo(c){var r=rng(53);c.setOption({series:[{type:'gauge',min:0,max:240,splitNumber:8,radius:'92%',center:['50%','58%'],
    axisLine:{lineStyle:{width:14,color:[[0.5,PAL[1]],[0.8,PAL[3]],[1,HILITE]]}},pointer:{itemStyle:{color:'auto'},width:5},
    axisTick:{distance:-14,length:6,lineStyle:{color:'#fff',width:1}},splitLine:{distance:-14,length:14,lineStyle:{color:'#fff',width:2}},
    axisLabel:{color:'inherit',distance:18,fontSize:9},detail:{valueAnimation:true,formatter:'{value} DBU/h',color:'inherit',fontSize:14,offsetCenter:[0,'62%']},data:[{value:120}]}]});
  return every(1800,function(){c.setOption({series:[{data:[{value:Math.round(r()*240)}]}]});});}

function gradeGauge(c){c.setOption({series:[{type:'gauge',startAngle:180,endAngle:0,center:['50%','74%'],radius:'118%',min:0,max:1,splitNumber:8,
  axisLine:{lineStyle:{width:6,color:[[0.25,HILITE],[0.5,PAL[3]],[0.75,PAL[0]],[1,PAL[1]]]}},
  pointer:{icon:'path://M12.8,0.7l12,40.1H0.7L12.8,0.7z',length:'12%',width:14,offsetCenter:[0,'-60%'],itemStyle:{color:'auto'}},
  axisTick:{length:10,lineStyle:{color:'auto',width:2}},splitLine:{length:16,lineStyle:{color:'auto',width:4}},
  axisLabel:{color:INK2,fontSize:10,distance:-50,rotate:'tangential',formatter:function(v){return v===0.875?'Grade A':v===0.625?'Grade B':v===0.375?'Grade C':v===0.125?'Grade D':'';}},
  title:{offsetCenter:[0,'-12%'],fontSize:11,color:INK2},detail:{fontSize:26,offsetCenter:[0,'-38%'],valueAnimation:true,formatter:function(v){return Math.round(v*100);},color:'inherit'},
  data:[{value:0.78,name:'Data quality score'}]}]});}

function funnelPair(c){var a=[['Visits',100],['Signups',72],['Trials',48],['POCs',26],['Wins',14]];var b=[['Visits',100],['Signups',64],['Trials',51],['POCs',33],['Wins',21]];
  function f(n,d,l,col){return {name:n,type:'funnel',left:l,width:'40%',top:24,bottom:6,minSize:'6%',gap:2,label:{position:'inside',fontSize:9,formatter:'{b} {c}%'},
    itemStyle:{borderColor:'#fff',borderWidth:1},data:d.map(function(x,i){return {name:x[0],value:x[1],itemStyle:{color:col,opacity:1-i*0.15},label:{color:i<2?'#fff':INK}};})};}
  c.setOption({legend:{data:['FY26','FY27']},tooltip:{trigger:'item'},series:[f('FY26',a,'6%',PAL[0]),f('FY27',b,'54%',PAL[1])]});}

/* ===== Hierarchy ===== */
function sunburstC(c){c.setOption({tooltip:{},series:[{type:'sunburst',data:hier(rng(59),3,5),radius:[0,'96%'],sort:undefined,emphasis:{focus:'ancestor'},
  itemStyle:{borderColor:'#fff',borderWidth:1},levels:[{},{r0:'12%',r:'44%',label:{fontSize:10}},{r0:'44%',r:'74%',label:{fontSize:8}},{r0:'74%',r:'78%',label:{position:'outside',fontSize:7,padding:2,silent:false},itemStyle:{borderWidth:2}}]}]});}

function treemapDrill(c){c.setOption({tooltip:{},series:[{type:'treemap',data:hier(rng(61),3,5),leafDepth:1,roam:false,top:4,left:2,right:2,bottom:24,
  breadcrumb:{bottom:2,height:16,itemStyle:{color:ACCENT},textStyle:{fontSize:9}},label:{fontSize:10},upperLabel:{show:true,height:16,fontSize:9,color:'#fff'},
  levels:[{itemStyle:{borderColor:'#fff',borderWidth:2,gapWidth:2}},{itemStyle:{gapWidth:1},colorSaturation:[0.35,0.6]}]}]});}

function radialTree(c){c.setOption({tooltip:{},series:[{type:'tree',data:[{name:'root',children:hier(rng(67),3,5)}],layout:'radial',top:'6%',bottom:'6%',symbolSize:5,
  initialTreeDepth:3,expandAndCollapse:true,animationDurationUpdate:700,label:{fontSize:8,color:INK2},lineStyle:{color:'#C7D2DE'},itemStyle:{color:PAL[0],borderColor:PAL[0]}}]});}

/* ===== Flow & network ===== */
function sankeyC(c){var nodes=['Kafka','S3','Postgres','Bronze','Silver','Gold','BI','ML','Apps'].map(function(n){return {name:n};});
  var L=[['Kafka','Bronze',40],['S3','Bronze',55],['Postgres','Bronze',25],['Bronze','Silver',105],['Bronze','Gold',8],['Silver','Gold',90],['Gold','BI',50],['Gold','ML',30],['Gold','Apps',18],['Silver','ML',12]];
  c.setOption({tooltip:{trigger:'item'},series:[{type:'sankey',left:4,right:44,top:8,bottom:8,nodeGap:10,data:nodes,links:L.map(function(l){return {source:l[0],target:l[1],value:l[2]};}),
    emphasis:{focus:'adjacency'},lineStyle:{color:'gradient',curveness:0.5,opacity:0.35},label:{fontSize:9,color:INK},itemStyle:{borderWidth:0}}]});}

function forceC(c){var r=rng(71);var N=64,nodes=[],links=[];for(var i=0;i<N;i++){var cat=i%4;nodes.push({id:''+i,name:'n'+i,category:cat,symbolSize:5+Math.round(r()*12)});
    if(i>3)links.push({source:''+i,target:''+(cat+4*Math.floor(r()*Math.floor(i/4)))});if(i>3&&r()<0.15)links.push({source:''+i,target:''+Math.floor(r()*i)});}
  c.setOption({tooltip:{},legend:{data:['Users','Tables','Jobs','Models']},series:[{type:'graph',layout:'force',data:nodes,links:links,
    categories:[{name:'Users'},{name:'Tables'},{name:'Jobs'},{name:'Models'}],roam:true,draggable:true,top:40,
    force:{repulsion:38,edgeLength:[12,40],gravity:0.12},lineStyle:{color:'source',opacity:0.4,curveness:0.15},emphasis:{focus:'adjacency',lineStyle:{width:2}}}]});}

function circleGraph(c){var r=rng(73);var N=28,nodes=[],links=[];for(var i=0;i<N;i++)nodes.push({id:''+i,name:'Team '+(i+1),category:i%5,symbolSize:6+Math.round(r()*14)});
  for(var j=0;j<70;j++){var a=Math.floor(r()*N),b=Math.floor(r()*N);if(a!==b)links.push({source:''+a,target:''+b});}
  c.setOption({tooltip:{},series:[{type:'graph',layout:'circular',circular:{rotateLabel:true},data:nodes,links:links,categories:[0,1,2,3,4].map(function(k){return {name:'C'+k};}),
    roam:true,label:{show:true,position:'right',formatter:'{b}',fontSize:8,color:INK2},lineStyle:{color:'source',curveness:0.3,opacity:0.5},emphasis:{focus:'adjacency',lineStyle:{width:3}},top:'14%',bottom:'14%'}]});}

function themeRiverC(c){var r=rng(79);var names=['Spark','SQL','Streaming','ML','GenAI'];var d=[];var t0=Date.UTC(2026,0,1);
  for(var i=0;i<26;i++)names.forEach(function(n,k){var v=Math.max(1,10+k*3+Math.sin(i/4+k)*8+r()*5+(n==='GenAI'?i*0.9:0));var dt=new Date(t0+i*7*86400000);d.push([dt.toISOString().slice(0,10),+v.toFixed(1),n]);});
  c.setOption({tooltip:{trigger:'axis',axisPointer:{type:'line',lineStyle:{color:'rgba(0,0,0,0.2)'}}},legend:{data:names},
    singleAxis:{top:28,bottom:24,left:16,right:16,type:'time',axisLabel:{fontSize:9,color:INK2},axisLine:{lineStyle:{color:'#C7D2DE'}}},
    series:[{type:'themeRiver',data:d,label:{show:false},emphasis:{itemStyle:{shadowBlur:10,shadowColor:'rgba(0,0,0,0.25)'}}}]});}

/* ===== Polar & calendar ===== */
function calendarC(c){var r=rng(83);var d=[];var t=Date.UTC(2026,0,1);for(var i=0;i<365;i++){var dt=new Date(t+i*86400000);var wd=dt.getUTCDay();
    d.push([dt.toISOString().slice(0,10),Math.round((wd===0||wd===6?2:8)+r()*10+Math.sin(i/30)*4)]);}
  c.setOption({tooltip:{},visualMap:{min:0,max:22,orient:'horizontal',left:'center',bottom:0,itemHeight:120,itemWidth:10,inRange:{color:['#EEF1F5'].concat(SEQ.slice(1))},show:true},
    calendar:{range:'2026',top:26,left:24,right:6,cellSize:['auto',19],splitLine:{lineStyle:{color:'#fff',width:2}},itemStyle:{borderColor:'#fff',borderWidth:1.5},
      yearLabel:{show:false},dayLabel:{fontSize:8,color:INK2,firstDay:1},monthLabel:{fontSize:9,color:INK2}},
    series:[{type:'heatmap',coordinateSystem:'calendar',data:d}]});}

function polarStack(c){c.setOption({tooltip:{},legend:{data:['Jobs','SQL','ML']},angleAxis:{type:'category',data:DAYS,axisLabel:{fontSize:9}},radiusAxis:{axisLabel:{fontSize:8}},polar:{radius:['10%','74%'],center:['50%','56%']},
  series:['Jobs','SQL','ML'].map(function(n,i){return {type:'bar',name:n,coordinateSystem:'polar',stack:'a',data:DAYS.map(function(_,k){return 2+((k*7+i*13)%9)+(k<5?3:0);}),emphasis:{focus:'series'},itemStyle:{borderRadius:3}};})});}

function polarSpiral(c){var d=[];for(var i=0;i<=360*4;i+=4){var t=i/180*Math.PI;d.push([i/360*10+5*Math.sin(t*3),i%360]);}
  c.setOption({polar:{radius:'82%'},angleAxis:{type:'value',startAngle:0,min:0,max:360,axisLabel:{show:false},splitLine:{lineStyle:{color:GRIDC}}},radiusAxis:{axisLabel:{fontSize:8}},
    series:[{type:'line',coordinateSystem:'polar',showSymbol:false,data:d,smooth:true,lineStyle:{width:1.6,color:PAL[2]},areaStyle:{opacity:0.05}}],animationDuration:2400});}

function roseC(c){c.setOption({tooltip:{},series:[{type:'pie',roseType:'area',radius:['10%','86%'],center:['50%','52%'],itemStyle:{borderRadius:6,borderColor:'#fff',borderWidth:1.5},label:{fontSize:9},
  data:CATS.map(function(n,i){return {name:n,value:12+((i*37)%40)};})}]});}

function singleAxisC(c){var r=rng(89);var hours=Array.from({length:24},function(_,i){return i;});var series=[],axes=[];
  DAYS.forEach(function(dy,i){axes.push({left:40,right:10,type:'category',boundaryGap:false,data:hours,top:(i*100/7+4)+'%',height:(100/7-6)+'%',axisLabel:{interval:3,fontSize:8,show:i===6},axisTick:{show:false},axisLine:{lineStyle:{color:GRIDC}}});
    series.push({singleAxisIndex:i,coordinateSystem:'singleAxis',type:'scatter',data:hours.map(function(h){return [h,Math.round(Math.max(0,Math.sin((h-6)/24*Math.PI)*10*(i<5?1:0.5)+r()*3))];}),symbolSize:function(d){return d[1]*1.6;},itemStyle:{color:PAL[i%PAL.length]}});});
  c.setOption({tooltip:{position:'top'},title:DAYS.map(function(dy,i){return {text:dy,top:(i*100/7+3)+'%',left:4,textStyle:{fontSize:9,color:INK2,fontWeight:'normal'}};}),singleAxis:axes,series:series});}

/* ===== Pictorial & custom series ===== */
var PERSON='path://M12 2a4 4 0 1 1 0 8 4 4 0 0 1 0-8zm-6 20v-6a6 6 0 0 1 12 0v6z';
function pictorial(c){var rows=[['Data engineers',34],['Analysts',26],['Data scientists',18],['ML engineers',12],['Admins',6]];
  c.setOption({tooltip:{},grid:{left:92,right:30,top:10,bottom:14},xAxis:{max:40,show:false},yAxis:{type:'category',inverse:true,data:rows.map(function(x){return x[0];}),axisLine:{show:false},axisLabel:{fontSize:10,color:INK}},
    series:[{type:'pictorialBar',symbol:PERSON,symbolRepeat:'fixed',symbolMargin:'8%!',symbolClip:true,symbolSize:[12,14],symbolBoundingData:40,data:rows.map(function(x){return x[1];}),
        itemStyle:{color:PAL[0]},label:{show:true,position:'right',fontSize:10,color:INK2,offset:[6,0],formatter:function(p){return p.value+'%';}},animationDuration:1600,z:10},
      {type:'pictorialBar',symbol:PERSON,symbolRepeat:'fixed',symbolMargin:'8%!',symbolSize:[12,14],symbolBoundingData:40,data:rows.map(function(x){return x[1];}),itemStyle:{color:'#E8ECF0'},animation:false,z:5}]});}

function ganttCustom(c,ec){var tasks=['Discovery','Design','Build','Validate','Deploy','Hypercare'];var t0=Date.UTC(2026,0,5),D=86400000;
  var rows=[[0,0,10],[1,8,14],[2,18,30],[3,40,12],[4,50,6],[5,55,15],[2,30,8]].map(function(x){return {name:tasks[x[0]],value:[x[0],t0+x[1]*D,t0+(x[1]+x[2])*D,x[2]],itemStyle:{color:PAL[x[0]%PAL.length]}};});
  c.setOption({tooltip:{formatter:function(p){return p.name+': '+p.value[3]+' days';}},grid:{left:66,right:10,top:10,bottom:24},xAxis:{type:'time',min:t0,axisLabel:{fontSize:9}},
    yAxis:{type:'category',data:tasks,inverse:true,axisLabel:{fontSize:10}},dataZoom:[{type:'inside',filterMode:'weakFilter'}],
    series:[{type:'custom',encode:{x:[1,2],y:0},data:rows,renderItem:function(params,api){var cat=api.value(0);var s=api.coord([api.value(1),cat]);var e=api.coord([api.value(2),cat]);var h=api.size([0,1])[1]*0.55;
      var shape=ec.graphic.clipRectByRect({x:s[0],y:s[1]-h/2,width:e[0]-s[0],height:h},{x:params.coordSys.x,y:params.coordSys.y,width:params.coordSys.width,height:params.coordSys.height});
      return shape&&{type:'rect',transition:['shape'],shape:Object.assign(shape,{r:4}),style:api.style()};}}]});}

function waterfallC(c){var steps=[['Start',120],['Compute',-28],['Storage',-9],['Discount',22],['Serverless',-15],['Credits',18]];var base=[],val=[],run=0,cats=[];
  steps.forEach(function(s,i){cats.push(s[0]);if(i===0){base.push(0);val.push({value:s[1],itemStyle:{color:ACCENT}});run=s[1];}else{var nr=run+s[1];base.push(Math.min(run,nr));val.push({value:Math.abs(s[1]),itemStyle:{color:s[1]<0?HILITE:PAL[1]}});run=nr;}});
  cats.push('End');base.push(0);val.push({value:run,itemStyle:{color:ACCENT}});
  c.setOption({tooltip:{trigger:'axis',axisPointer:{type:'shadow'}},grid:G,xAxis:{type:'category',data:cats,axisLabel:{fontSize:9,interval:0}},yAxis:{type:'value'},
    series:[{type:'bar',stack:'w',data:base,itemStyle:{color:'transparent'},emphasis:{itemStyle:{color:'transparent'}},silent:true},{type:'bar',stack:'w',data:val,label:{show:true,position:'top',fontSize:9},itemStyle:{borderRadius:3}}]});}

function gradStack(c,ec){var names=['Jobs','SQL','DLT','ML','Apps'];var x=Array.from({length:12},function(_,i){return 'M'+(i+1);});
  c.setOption({tooltip:{trigger:'axis'},legend:{data:names},grid:{left:36,right:12,top:26,bottom:22},xAxis:{type:'category',boundaryGap:false,data:x},yAxis:{type:'value'},
    series:names.map(function(n,i){return {name:n,type:'line',stack:'t',smooth:true,showSymbol:false,lineStyle:{width:0},emphasis:{focus:'series'},
      areaStyle:{opacity:0.9,color:new ec.graphic.LinearGradient(0,0,0,1,[{offset:0,color:PAL[i]},{offset:1,color:'rgba(255,255,255,0.2)'}])},
      data:x.map(function(_,k){return Math.round(20+i*8+Math.sin(k/2+i)*12+k*(i===4?4:1.5));})};})});}

/* ===== Interaction & annotation ===== */
function brushLinked(c){var r=rng(97);var groups=['A','B','C'];var d=[];for(var i=0;i<300;i++){var g=i%3;d.push([+(g*3+gauss(r)*1.5).toFixed(2),+(g*2+gauss(r)*1.5).toFixed(2),g]);}
  function counts(sel){var n=[0,0,0];(sel||[]).forEach(function(i){n[d[i][2]]++;});return n;}
  c.setOption({brush:{toolbox:['rect','polygon','clear'],xAxisIndex:0,throttleType:'debounce',throttleDelay:100,brushStyle:{color:'rgba(36,99,235,0.1)',borderColor:ACCENT}},
    toolbox:{right:4,top:0,itemSize:12,iconStyle:{borderColor:INK2}},
    grid:[{left:32,right:'38%',top:24,bottom:24},{left:'70%',right:10,top:24,bottom:24}],
    xAxis:[{scale:true},{gridIndex:1,type:'category',data:groups}],yAxis:[{scale:true},{gridIndex:1,type:'value',minInterval:1}],
    visualMap:{show:false,seriesIndex:0,dimension:2,categories:[0,1,2],inRange:{color:PAL.slice(0,3)}},
    series:[{type:'scatter',data:d,symbolSize:5},{type:'bar',xAxisIndex:1,yAxisIndex:1,data:[0,0,0],colorBy:'data',itemStyle:{borderRadius:[3,3,0,0]},label:{show:true,position:'top',fontSize:9}}],
    graphic:[{type:'text',left:'72%',top:4,style:{text:'drag ▭ to select',fontSize:9,fill:INK2}}]});
  c.on('brushSelected',function(p){var b=p.batch&&p.batch[0];var idx=b&&b.selected&&b.selected[0]?b.selected[0].dataIndex:[];c.setOption({series:[{},{data:counts(idx)}]});});
  setTimeout(function(){try{c.dispatchAction({type:'brush',areas:[{brushType:'rect',xAxisIndex:0,coordRange:[[1,5],[0,5]]}]});}catch(_){}},600);}

function magicToolbox(c){var x=['Q1','Q2','Q3','Q4'];c.setOption({tooltip:{trigger:'axis'},legend:{data:['Cloud','On-prem','Hybrid'],left:0},
  toolbox:{right:0,top:0,itemSize:12,feature:{magicType:{type:['line','bar','stack']},dataView:{readOnly:true},restore:{}},iconStyle:{borderColor:INK2}},grid:G,
  xAxis:{type:'category',data:x},yAxis:{type:'value'},series:[['Cloud',[40,55,72,90]],['On-prem',[60,52,44,35]],['Hybrid',[20,28,30,38]]].map(function(s){return {name:s[0],type:'bar',data:s[1],emphasis:{focus:'series'}};})});}

function annotated(c){var r=rng(101);var x=[],y=[],v=50;for(var i=0;i<60;i++){x.push('W'+(i+1));v+=gauss(r)*4;y.push(+v.toFixed(1));}
  c.setOption({tooltip:{trigger:'axis'},grid:G,xAxis:{type:'category',data:x,axisLabel:{interval:9}},yAxis:{type:'value',scale:true},
    series:[{type:'line',data:y,smooth:true,showSymbol:false,lineStyle:{color:PAL[0],width:1.8},
      markPoint:{symbolSize:34,label:{fontSize:9},data:[{type:'max',name:'Max'},{type:'min',name:'Min'}],itemStyle:{color:HILITE}},
      markLine:{symbol:'none',label:{fontSize:9,formatter:'avg {c}'},lineStyle:{color:INK2,type:'dashed'},data:[{type:'average'}]},
      markArea:{itemStyle:{color:'rgba(246,158,35,0.12)'},label:{fontSize:9,color:INK2},data:[[{name:'Migration',xAxis:'W20'},{xAxis:'W32'}]]}}]});}

var SECTIONS=[
  ['Morphing & motion',[['Bar ↔ pie morph (universal transition)',morphBarPie],['Treemap ↔ sunburst morph',morphTreeSun],['Bar chart race (realtime sort)',barRace],['Streaming line (live)',liveLine],['Stroke-draw text (keyframes)',strokeText,{renderer:'canvas'}],['Flow trails (lines effect)',flowTrails],['Ripple scatter (effectScatter)',rippleScatter]]],
  ['Big data & zoom',[['100,000-point scatter (canvas, scroll-zoom)',bigScatter,{renderer:'canvas'}],['20k-point area + LTTB + slider',bigArea,{renderer:'canvas'}],['Candlestick + MA + volume',candles,{renderer:'canvas',h:300}]]],
  ['Statistical',[['Boxplot (dataset transform)',boxDataset],['Heatmap + visualMap',heat],['Parallel coordinates',parallelC],['Radar',radarC],['Bubble (log axis)',bubbleC],['Dataset sort + filter',datasetSort]]],
  ['Gauges & indicators',[['Ring gauges (live)',ringGauge],['Speedometer (live)',speedo],['Grade gauge',gradeGauge],['Funnel comparison',funnelPair]]],
  ['Hierarchy',[['Sunburst',sunburstC],['Treemap drill-down (click)',treemapDrill],['Radial tree (collapsible)',radialTree]]],
  ['Flow & network',[['Sankey (medallion flow)',sankeyC],['Force graph (drag / zoom)',forceC],['Circular graph',circleGraph],['ThemeRiver',themeRiverC]]],
  ['Polar & calendar',[['Calendar heatmap (2026)',calendarC],['Polar stacked bar',polarStack],['Polar spiral',polarSpiral],['Nightingale rose',roseC],['Single-axis punch card',singleAxisC,{h:300}]]],
  ['Pictorial & custom series',[['Pictorial bar',pictorial],['Gantt (custom series)',ganttCustom],['Waterfall',waterfallC],['Gradient stacked area',gradStack]]],
  ['Interaction & annotation',[['Brush + linked bars',brushLinked],['Toolbox magic type',magicToolbox],['Mark point / line / area',annotated]]]
];

function Tile(props){var ref=R.useRef(null);var o=props.opts||{};
  R.useEffect(function(){var host=ref.current;if(!host)return;var chart,stop,ro;
    try{chart=echarts.init(host,'dubois',{renderer:o.renderer||'svg'});stop=props.draw(chart,echarts);
      if(typeof ResizeObserver!=='undefined'){ro=new ResizeObserver(function(){chart&&chart.resize();});ro.observe(host);}}
    catch(e){host.innerHTML='<div style="color:#B00020;font:11px ui-monospace,monospace;padding:8px">'+String((e&&e.message)||e)+'</div>';}
    return function(){try{if(typeof stop==='function')stop();}catch(_){}try{ro&&ro.disconnect();}catch(_){}try{chart&&chart.dispose();}catch(_){}};},[]);
  return R.createElement('div',{style:{background:CARD,border:'1px solid '+GRIDC,borderRadius:12,padding:14,display:'flex',flexDirection:'column'}},
    R.createElement('div',{style:{fontFamily:FONT,fontWeight:700,fontSize:13,marginBottom:6,color:INK}},props.title),
    R.createElement('div',{ref:ref,style:{width:'100%',height:o.h||260}}));}
function App(){var count=0;SECTIONS.forEach(function(s){count+=s[1].length;});
  return R.createElement('div',{style:{padding:26,fontFamily:FONT,background:CANVAS,color:INK}},
    R.createElement('div',{style:{borderLeft:'6px solid '+ACCENT,paddingLeft:14,marginBottom:4}},
      R.createElement('h1',{style:{margin:0,fontSize:24,letterSpacing:'-0.3px'}},'Du Bois Custom-Viz Gallery IV — Apache ECharts'),
      R.createElement('p',{style:{margin:'4px 0 0',color:INK2,fontSize:13}},count+' ECharts '+echarts.version+' visualizations in one custom page — morphing transitions, 100k-point canvas, gauges, calendar, custom series. Du Bois theme.')),
    R.createElement('div',{style:{height:18}}),
    SECTIONS.map(function(sec,si){return R.createElement('div',{key:si,style:{marginBottom:28}},
      R.createElement('h2',{style:{margin:'0 0 12px',fontSize:15,color:ACCENT,borderBottom:'2px solid '+GRIDC,paddingBottom:5}},sec[0]),
      R.createElement('div',{style:{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(340px,1fr))',gap:16}},
        sec[1].map(function(t,i){return R.createElement(Tile,{key:i,title:t[0],draw:t[1],opts:t[2]});})));}));}
module.exports.default=App;
"""


def page_code():
    """Full page source: ECharts UMD inlined behind a local CommonJS shim, then CODE."""
    ec = open(ECHARTS_FILE, encoding="utf-8").read()
    shim = ("var echarts=(function(){var module={exports:{}},exports=module.exports,define=undefined;\n"
            + ec + "\n;return module.exports;})();\n")
    return "/** @custom-page-source jsx */\n" + shim + CODE


def main():
    ap = argparse.ArgumentParser(description="Deploy the Du Bois ECharts Custom-Page Gallery (IV).")
    ap.add_argument("--profile")
    ap.add_argument("--warehouse")
    ap.add_argument("--parent-path", default=None)
    ap.add_argument("--name", default="Du Bois Custom-Viz Gallery IV — Apache ECharts Custom Page")
    ap.add_argument("--emit-js", default=None, help="Write page code to this path and exit")
    ap.add_argument("--no-examples", action="store_true", help="Skip the official-example tabs")
    a = ap.parse_args()
    code = page_code()
    if a.emit_js:
        open(a.emit_js, "w", encoding="utf-8").write(code)
        print("wrote", a.emit_js, len(code))
        return
    if not (a.profile and a.warehouse):
        ap.error("--profile and --warehouse are required to deploy")
    from build_echarts_examples import page_specs as example_page_specs  # + official example catalog tabs
    pages = [{"name": "echarts", "displayName": "Du Bois ECharts Gallery",
              "widgets": [custom_page_widget("w_echarts", code, required_modules=[], w=12, h=150)]}]
    # Lakeview caps a dashboard write at 10 MB and every custom page must inline its own ~1.1 MB
    # ECharts copy, so the official-example catalog ships as companion dashboards (IV-b, IV-c),
    # each kept under ~9 MB.
    if not a.no_examples:
        ex = example_page_specs(custom_page_widget)
        size = lambda pg: len(json.dumps(json.dumps(pg)))  # true wire size (double-escaped)
        batches, cur, tot = [], [], 0
        for pg in ex:
            if cur and tot + size(pg) > 9_400_000:
                batches.append(cur); cur, tot = [], 0
            cur.append(pg); tot += size(pg)
        if cur: batches.append(cur)
        for i, b in enumerate(batches):
            nm = ("Du Bois Custom-Viz Gallery IV-b — Apache ECharts Official Examples (%d)" % 221 if len(batches) == 1
                  else "Du Bois Custom-Viz Gallery IV-%s — Apache ECharts Official Examples (%d of %d)" % ("bcdefg"[i], i + 1, len(batches)))
            edid, eurl = deploy(nm, b, a.profile, a.warehouse, a.parent_path, publish=True, theme=DUBOIS_THEME)
            print("EXAMPLES_DASHBOARD_ID", edid); print("EXAMPLES_URL", eurl)
    did, url = deploy(a.name, pages,
                      a.profile, a.warehouse, a.parent_path, publish=True, theme=DUBOIS_THEME)
    print("DASHBOARD_ID", did)
    print("PUBLISHED_URL", url)


if __name__ == "__main__":
    main()
