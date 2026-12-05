/* ===== Gallery V-i: Lakehouse City — live Unity Catalog metadata as a 3D city ===== */
/* Rows come from ONE governed dataset (system.information_schema + system.access.table_lineage)
   through viz.CustomWidget. kind='T' rows are tables, kind='F' rows are lineage flows. */
var CITY_FIELDS=['kind','a','b','c','d','e','f','g','h','i'];
function cityRowsNorm(rows){return (rows||[]).map(function(r){var o={};CITY_FIELDS.forEach(function(k,i){o[k]=Array.isArray(r)?r[i]:r[k];});return o;});}
function cityModel(rows){var R2=cityRowsNorm(rows),tables=[],flows=[],byName={};
  R2.forEach(function(r){if(r.kind==='T'){var t={schema:String(r.a),name:String(r.b),type:String(r.c||''),fmt:String(r.d||''),age:+r.e||0,born:+r.f||0,cols:+r.g||0,reads:+r.h||0,writes:+r.i||0,up:[],down:[]};
      t.full='pb_demo.'+t.schema+'.'+t.name;t.view=/VIEW/.test(t.type);t.mat=/^__materialization/.test(t.name);tables.push(t);byName[t.full]=t;}
    else if(r.kind==='F')flows.push({src:String(r.a),tgt:String(r.b),age:+r.e||0,n:+r.h||0});});
  flows=flows.filter(function(f){var a=byName[f.src],b=byName[f.tgt];if(!a||!b)return false;a.down.push(b);b.up.push(a);f.A=a;f.B=b;return true;});
  var g={};tables.forEach(function(t){(g[t.schema]=g[t.schema]||[]).push(t);});
  var districts=Object.keys(g).map(function(k){var ts=g[k].sort(function(a,b){return b.cols-a.cols;});return {name:k,tables:ts,fresh:Math.min.apply(null,ts.map(function(t){return t.age;})),traffic:ts.reduce(function(s,t){return s+t.reads+t.writes;},0)};})
    .sort(function(a,b){return b.tables.length-a.tables.length;});
  return {tables:tables,flows:flows,districts:districts};}
/* freshness -> colour (days since last change) */
var AGE_STOPS=[[1,0xff3621,'< 1 day'],[7,0xf6a623,'< 1 week'],[30,0x2eb88a,'< 1 month'],[90,0x3b82c4,'< 3 months'],[1e9,0x6b7a8f,'older']];
function ageColor(d){for(var i=0;i<AGE_STOPS.length;i++)if(d<AGE_STOPS[i][0])return AGE_STOPS[i][1];return AGE_STOPS[4][1];}
function bHeight(t){return 0.5+Math.min(9,Math.log2(1+t.cols)*1.25);}
/* shelf-pack square districts */
function layoutCity(M){var LOT=1.25,ROAD=1.6,maxW=0;M.districts.forEach(function(d){d.side=Math.max(2,Math.ceil(Math.sqrt(d.tables.length)));d.w=d.side*LOT+0.8;});
  var total=M.districts.reduce(function(s,d){return s+d.w*d.w;},0),rowW=Math.sqrt(total)*1.35,x=0,z=0,rowH=0;
  M.districts.forEach(function(d){if(x>0&&x+d.w>rowW){x=0;z+=rowH+ROAD;rowH=0;}d.x=x;d.z=z;x+=d.w+ROAD;rowH=Math.max(rowH,d.w);maxW=Math.max(maxW,x);});
  var W=maxW,D=z+rowH,cx=W/2,cz=D/2;
  M.districts.forEach(function(d){d.x-=cx;d.z-=cz;d.tables.forEach(function(t,i){var r=Math.floor(i/d.side),c=i%d.side;t.x=d.x+0.4+(c+0.5)*LOT;t.z=d.z+0.4+(r+0.5)*LOT;t.h=bHeight(t);t.d=d;});});
  M.W=W;M.D=D;return M;}
function districtTex(name,n,w){var c=document.createElement('canvas');c.width=512;c.height=512;var x=c.getContext('2d');x.fillStyle='#e9edf1';x.fillRect(0,0,512,512);
  x.strokeStyle='#cfd6dd';x.lineWidth=6;x.strokeRect(3,3,506,506);x.fillStyle='#8a97a5';var f=Math.min(54,Math.max(22,900/Math.max(8,name.length)));x.font='700 '+f+'px '+FONT;x.textAlign='left';x.textBaseline='bottom';
  x.fillText(name.length>26?name.slice(0,25)+'…':name,18,500);var t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;}

function CityScene(p){var mount=R.useRef(null),panel=R.useRef(null);var s=R.useState(null),sel=s[0],setSel=s[1];var s2=R.useState(true),traffic=s2[0],setTraffic=s2[1];var s3=R.useState(false),fresh=s3[0],setFresh=s3[1];
  var s4=R.useState(true),auto=s4[0],setAuto=s4[1];var s5=R.useState(false),hideMat=s5[0],setHideMat=s5[1];
  var ctl=R.useRef({});ctl.current.sel=sel;ctl.current.traffic=traffic;ctl.current.fresh=fresh;ctl.current.auto=auto;ctl.current.hideMat=hideMat;
  var M=R.useMemo(function(){return layoutCity(cityModel(p.rows));},[p.sig]);
  useThree(mount,function(host){var H=640,k=makeRenderer(host,H),r=k.r,W=k.W;r.toneMapping=THREE.ACESFilmicToneMapping;r.outputColorSpace=THREE.SRGBColorSpace;r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFSoftShadowMap;
    var scene=new THREE.Scene();scene.background=new THREE.Color(0xdfe7ef);var span=Math.max(M.W,M.D);scene.fog=new THREE.Fog(0xdfe7ef,span*1.2,span*3.2);
    var cam=new THREE.PerspectiveCamera(36,W/H,0.1,span*8);var tg=new THREE.Vector3(0,0,0);var st={yaw:0.75,pitch:0.68,dist:span*1.28*k.fit,user:0};orbit(r.domElement,st);
    r.domElement.addEventListener('wheel',function(){st.dist=clamp(st.dist,6,span*2.5);});k.onResize(function(w,h){cam.aspect=w/h;cam.updateProjectionMatrix();W=w;});
    scene.add(new THREE.HemisphereLight(0xffffff,0xb8c4d0,1.25));var sun=new THREE.DirectionalLight(0xfff4e6,2.2);sun.position.set(span*0.6,span*0.9,span*0.35);sun.castShadow=true;sun.shadow.mapSize.set(4096,4096);
    var sc=sun.shadow.camera;sc.left=-span*0.75;sc.right=span*0.75;sc.top=span*0.75;sc.bottom=-span*0.75;sc.far=span*3;sun.shadow.bias=-0.0004;scene.add(sun);
    var ground=new THREE.Mesh(new THREE.PlaneGeometry(span*6,span*6),new THREE.MeshStandardMaterial({color:0xc9d2db,roughness:1}));ground.rotation.x=-Math.PI/2;ground.position.y=-0.02;ground.receiveShadow=true;scene.add(ground);
    M.districts.forEach(function(d){var pl=new THREE.Mesh(new THREE.PlaneGeometry(d.w,d.w),new THREE.MeshStandardMaterial({map:districtTex(d.name,d.tables.length,d.w),roughness:0.95}));pl.rotation.x=-Math.PI/2;pl.position.set(d.x+d.w/2,0,d.z+d.w/2);pl.receiveShadow=true;scene.add(pl);});
    // buildings: one InstancedMesh for tables, one for views (glass)
    var T=M.tables,box=new THREE.BoxGeometry(0.86,1,0.86);box.translate(0,0.5,0);
    var solid=new THREE.InstancedMesh(box,new THREE.MeshStandardMaterial({roughness:0.55,metalness:0.05}),T.length);solid.castShadow=true;solid.receiveShadow=true;
    var glass=new THREE.InstancedMesh(box,new THREE.MeshPhysicalMaterial({roughness:0.08,metalness:0.1,transmission:0,transparent:true,opacity:0.5}),T.length);
    var mtx=new THREE.Matrix4(),col=new THREE.Color(),base=[];
    T.forEach(function(t,i){mtx.makeScale(t.view?0.8:1,t.h,t.view?0.8:1);mtx.setPosition(t.x,0,t.z);col.setHex(ageColor(t.age));base.push(col.clone());
      (t.view?glass:solid).setMatrixAt(i,mtx);(t.view?solid:glass).setMatrixAt(i,new THREE.Matrix4().makeScale(0,0,0));solid.setColorAt(i,col);glass.setColorAt(i,col);});
    scene.add(solid);scene.add(glass);
    // rooftop beacons on heavily-read tables
    var hot=T.filter(function(t){return t.reads+t.writes>0;}),bg=new THREE.BufferGeometry(),bp=new Float32Array(hot.length*3);hot.forEach(function(t,i){bp.set([t.x,t.h+0.35,t.z],i*3);});bg.setAttribute('position',new THREE.BufferAttribute(bp,3));
    var beacons=new THREE.Points(bg,new THREE.PointsMaterial({color:0xff3621,size:0.8,transparent:true,opacity:0.9,depthWrite:false}));scene.add(beacons);
    // lineage arcs + travelling pulses (shader)
    var arcMat=new THREE.ShaderMaterial({uniforms:{t:{value:0},hl:{value:-1}},transparent:true,depthWrite:false,
      vertexShader:'attribute float u;attribute float fid;varying float vU;varying float vF;void main(){vU=u;vF=fid;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader:'uniform float t;uniform float hl;varying float vU;varying float vF;void main(){float ph=fract(vU-t*0.45+vF*0.137);float p=smoothstep(0.82,1.,ph);bool on=hl<0.||abs(vF-hl)<0.5;\n'+
        'vec3 c=mix(vec3(0.13,0.45,0.85),vec3(1.,0.21,0.13),vU);float a=(on?0.35:0.06)+p*(on?0.65:0.1);gl_FragColor=vec4(c*(0.7+p*0.8),a);}'});
    var SEG=40,ap=[],au=[],af=[];M.flows.forEach(function(f,fi){var a=new THREE.Vector3(f.A.x,f.A.h,f.A.z),b=new THREE.Vector3(f.B.x,f.B.h,f.B.z),L=a.distanceTo(b),hgt=Math.min(1.2+L*0.3,9);
      for(var j=0;j<SEG;j++)[j,j+1].forEach(function(jj){var u=jj/SEG,q=a.clone().lerp(b,u);q.y+=Math.sin(Math.PI*u)*hgt;ap.push(q.x,q.y,q.z);au.push(u);af.push(fi);});});
    var ag=new THREE.BufferGeometry();ag.setAttribute('position',new THREE.Float32BufferAttribute(ap.length?ap:[0,0,0,0,0,0],3));ag.setAttribute('u',new THREE.Float32BufferAttribute(au.length?au:[0,0],1));ag.setAttribute('fid',new THREE.Float32BufferAttribute(af.length?af:[0,0],1));
    var arcs=new THREE.LineSegments(ag,arcMat);scene.add(arcs);
    var selRing=new THREE.Mesh(new THREE.RingGeometry(0.7,0.85,40),new THREE.MeshBasicMaterial({color:0x11171c,side:THREE.DoubleSide,depthTest:false,transparent:true}));selRing.rotation.x=-Math.PI/2;selRing.visible=false;scene.add(selRing);
    var topD=M.districts.slice(0,12),tags=tags3d(host,topD.map(function(d){return {p:new THREE.Vector3(d.x+d.w/2,0.3,d.z+d.w+0.25),t:'<b>'+d.name+'</b> <span style="opacity:.6">'+d.tables.length+'</span>'};}),
      'font:600 10.5px '+FONT+';color:#11171c;background:rgba(255,255,255,0.88);padding:2px 7px;border-radius:3px;border-left:3px solid #FF3621;transform:translate(-50%,0);');
    var raf,alive=true,t0=performance.now(),lastKey='',hov=-1,ndc=new THREE.Vector2(9,9),rc=new THREE.Raycaster(),flowIdx={};M.flows.forEach(function(f,i){flowIdx[f.src+'>'+f.tgt]=i;});
    r.domElement.addEventListener('pointermove',function(e){var b=r.domElement.getBoundingClientRect();ndc.set((e.clientX-b.left)/b.width*2-1,-((e.clientY-b.top)/b.height)*2+1);});
    r.domElement.addEventListener('pointerleave',function(){ndc.set(9,9);});
    function pick(){rc.setFromCamera(ndc,cam);var h=rc.intersectObjects([solid,glass],false)[0];return h?h.instanceId:-1;}
    function restyle(){var c=ctl.current,sI=c.sel?T.indexOf(c.sel):-1,rel={};if(sI>=0){rel[sI]=1;c.sel.up.forEach(function(u){rel[T.indexOf(u)]=1;});c.sel.down.forEach(function(u){rel[T.indexOf(u)]=1;});}
      T.forEach(function(t,i){var dim=(c.fresh&&t.age>=7)||(c.hideMat&&t.mat)||(sI>=0&&!rel[i]);col.copy(base[i]);if(dim)col.lerp(new THREE.Color(0xe4e9ee),0.82);if(i===hov)col.offsetHSL(0,0,0.12);
        (t.view?glass:solid).setColorAt(i,col);var s=(c.hideMat&&t.mat)?0.001:1;mtx.makeScale((t.view?0.8:1)*s,t.h*s,(t.view?0.8:1)*s);mtx.setPosition(t.x,0,t.z);(t.view?glass:solid).setMatrixAt(i,mtx);});
      solid.instanceColor.needsUpdate=glass.instanceColor.needsUpdate=solid.instanceMatrix.needsUpdate=glass.instanceMatrix.needsUpdate=true;
      if(sI>=0){selRing.visible=true;selRing.position.set(c.sel.x,0.05,c.sel.z);}else selRing.visible=false;}
    function frame(now){if(!alive)return;raf=requestAnimationFrame(frame);var c=ctl.current;arcMat.uniforms.t.value=(now-t0)/1000;arcs.visible=c.traffic;beacons.visible=c.traffic;beacons.material.opacity=0.55+0.4*Math.sin(now/300);
      var h=pick();if(h!==hov){hov=h;r.domElement.style.cursor=h>=0?'pointer':'grab';lastKey='';}
      var key=[c.sel?c.sel.full:'',c.fresh,c.hideMat,hov].join('|');if(key!==lastKey){lastKey=key;restyle();
        if(panel.current){var t=c.sel||(hov>=0?T[hov]:null);panel.current.innerHTML=t?cityCard(t,!!c.sel):cityIdle(M);}}
      if(c.auto&&now-st.user>4000&&!c.sel)st.yaw+=0.0007;
      var goal=c.sel?new THREE.Vector3(c.sel.x,c.sel.h*0.5,c.sel.z):new THREE.Vector3(0,0,0);tg.lerp(goal,0.06);placeCam(cam,st,tg);
      tags.update(cam,W,H,function(){return !c.sel;});if(!c.sel){var boxes=[];tags.els.forEach(function(e){if(e.style.opacity==='0')return;var x=parseFloat(e.style.left),y=parseFloat(e.style.top),w=e.offsetWidth,h=e.offsetHeight,bx=[x-w/2,y,x+w/2,y+h];if(bx[0]<4||bx[2]>W-4||boxes.some(function(o){return bx[0]<o[2]+6&&bx[2]>o[0]-6&&bx[1]<o[3]+3&&bx[3]>o[1]-3;}))e.style.opacity=0;else boxes.push(bx);});}r.render(scene,cam);}
    raf=requestAnimationFrame(frame);
    onTap(r.domElement,function(){var h=pick();setSel(h>=0?T[h]:null);if(h>=0)st.dist=Math.min(st.dist,Math.max(18,span*0.45));});
    return {dispose:function(){alive=false;k.stop();cancelAnimationFrame(raf);tags.remove();r.dispose();r.domElement.remove();}};},[p.sig]);
  var fresh7=M.tables.filter(function(t){return t.age<7;}).length,views=M.tables.filter(function(t){return t.view;}).length;
  var stat=function(v,l){return R.createElement('div',{style:{padding:'10px 14px',background:'#fff',border:'1px solid #e3e7ec',borderRadius:10,minWidth:120}},R.createElement('div',{style:{font:'700 22px '+FONT,color:'#11171C'}},v),R.createElement('div',{style:{fontSize:11,color:'#5F7281'}},l));};
  return R.createElement('div',null,
    R.createElement('div',{style:{display:'flex',gap:10,flexWrap:'wrap',marginBottom:12}},stat(fmt(M.tables.length),'tables & views · '+fmt(views)+' views'),stat(fmt(M.districts.length),'schemas (districts)'),stat(fmt(fresh7),'changed in the last 7 days'),stat(fmt(M.flows.length),'lineage flows, last 30 days'),
      R.createElement('div',{style:{marginLeft:'auto',alignSelf:'center',font:'600 11px '+MONOA,color:p.live?'#2eb88a':'#b26a00'}},p.live?'● LIVE · system.information_schema + system.access.table_lineage':'● SNAPSHOT (no live rows yet): '+p.note)),
    R.createElement(Stage,{bg:'#dfe7ef',border:'#cdd6df'},
      R.createElement('div',{ref:mount,style:{position:'relative',width:'100%',height:640}}),
      vhRow([vhChip('LINEAGE TRAFFIC',traffic,function(){setTraffic(!traffic);}),vhChip('CHANGED < 7 DAYS',fresh,function(){setFresh(!fresh);}),vhChip('HIDE PIPELINE INTERNALS',hideMat,function(){setHideMat(!hideMat);}),vhChip('AUTO-ORBIT',auto,function(){setAuto(!auto);}),vhChip('CITY VIEW',!sel,function(){setSel(null);})],{left:16,top:14,right:320}),
      R.createElement('div',{ref:panel,style:{position:'absolute',right:14,top:14,width:290,maxHeight:560,overflow:'hidden',padding:'12px 14px',borderRadius:10,background:'rgba(255,255,255,0.93)',color:'#11171C',font:'12px '+FONT,boxShadow:'0 4px 16px rgba(0,0,0,.12)'}}),
      R.createElement('div',{style:{position:'absolute',left:16,bottom:14,display:'flex',gap:12,alignItems:'center',padding:'8px 12px',borderRadius:8,background:'rgba(255,255,255,0.9)',font:'600 11px '+FONT,color:'#3a4651'}},'LAST CHANGED',
        AGE_STOPS.map(function(a){return R.createElement('span',{key:a[2],style:{display:'flex',alignItems:'center',gap:5,whiteSpace:'nowrap'}},R.createElement('span',{style:{width:11,height:11,borderRadius:2,background:'#'+new THREE.Color(a[1]).getHexString()}}),a[2]);}),
        R.createElement('span',{style:{opacity:.7,fontWeight:500}},'· height = column count (log) · glass = view · red beacon = read/written in 30 d'))),
    R.createElement(Card,null,R.createElement('b',null,'What you’re looking at. '),'Every table and view in the ',R.createElement('code',null,'pb_demo'),' catalog, from a live governed query of Unity Catalog system tables. The page holds no data of its own: the dashboard dataset runs at view time and the rows flow into this three.js scene through ',R.createElement('code',null,'viz.CustomWidget'),'. Click a building to trace its upstream and downstream lineage. Row counts aren’t in information_schema, so height encodes column count.'));}
function cityCard(t,pinned){var li=function(a){return a.slice(0,8).map(function(u){return '<div style="font:10.5px '+MONOA+';white-space:nowrap;overflow:hidden;text-overflow:ellipsis">'+u.schema+'.'+u.name+'</div>';}).join('')+(a.length>8?'<div style="font-size:10.5px;opacity:.6">+'+(a.length-8)+' more</div>':'');};
  var row=function(k,v){return '<div style="display:flex;justify-content:space-between;padding:3px 0;border-bottom:1px solid #eef1f4"><span style="color:#5F7281">'+k+'</span><b>'+v+'</b></div>';};
  return '<div style="font:600 10px '+MONOA+';letter-spacing:.08em;color:#5F7281">'+(pinned?'SELECTED':'HOVER')+' · '+t.schema.toUpperCase()+'</div><div style="font:700 15px '+FONT+';margin:2px 0 8px;word-break:break-all">'+t.name+'</div>'+
    row('Type',(t.view?'View':'Table')+(t.fmt&&t.fmt!=='UNKNOWN_DATA_SOURCE_FORMAT'?' · '+t.fmt.replace('_FORMAT',''):''))+row('Columns',fmt(t.cols))+row('Last changed',t.age===0?'today':fmt(t.age)+' days ago')+row('Created',fmt(t.born)+' days ago')+row('Lineage events, 30 d',fmt(t.reads)+' read · '+fmt(t.writes)+' written')+
    (t.up.length?'<div style="margin-top:8px;font:600 10px '+MONOA+';color:#2463EB">▲ UPSTREAM ('+t.up.length+')</div>'+li(t.up):'')+(t.down.length?'<div style="margin-top:6px;font:600 10px '+MONOA+';color:#FF3621">▼ DOWNSTREAM ('+t.down.length+')</div>'+li(t.down):'')+
    (!pinned?'<div style="margin-top:8px;font-size:11px;color:#5F7281">Click to pin and trace lineage.</div>':'');}
function cityIdle(M){var top=M.districts.slice().sort(function(a,b){return b.traffic-a.traffic;}).slice(0,6);
  return '<div style="font:700 13px '+FONT+'">Busiest districts (30 d lineage)</div>'+top.map(function(d){return '<div style="display:flex;justify-content:space-between;padding:4px 0;border-bottom:1px solid #eef1f4;font-size:11.5px"><span>'+d.name+'</span><b>'+fmt(d.traffic)+'</b></div>';}).join('')+
    '<div style="margin-top:8px;font-size:11px;color:#5F7281">Hover a building for details, click to trace its lineage.</div>';}

var VIZ=null;try{VIZ=require('@databricks/viz');}catch(e){VIZ=null;}
function LakehouseCityPage(){var body;
  if(VIZ&&VIZ.CustomWidget){body=R.createElement(VIZ.CustomWidget,{widgetId:'city',schema:{fields:CITY_FIELDS.map(function(f){return {name:f,type:'string'};})},
      queries:[{queryName:'main',query:{datasetName:'city',fields:CITY_FIELDS.map(function(f){return {fieldName:f,expression:'`'+f+'`'};}),disaggregatedData:true}}],
      render:function(config,data){var rows=(data&&data.main&&data.main.rows)||[];var live=rows.length>0;var use=live?rows:CITY_SNAPSHOT.rows;
        return R.createElement(CityScene,{rows:use,sig:(live?'L':'S')+use.length,live:live,note:CITY_SNAPSHOT.taken});}});}
  else body=R.createElement(CityScene,{rows:CITY_SNAPSHOT.rows,sig:'S'+CITY_SNAPSHOT.rows.length,live:false,note:CITY_SNAPSHOT.taken});
  return R.createElement('div',null,R.createElement(Header,{tag:'V-i',sheet:'LIVE UNITY CATALOG',title:'Lakehouse City: your catalog as a living city',sub:'Schemas are districts, tables are buildings, views are glass. Colour is how recently each table changed, and lineage pulses travel between buildings along real data flows from the last 30 days. Hover to inspect, click to trace upstream and downstream.'}),body);}
