/* ===== Warship schematic kit: procedural Iowa-inspired battleship, shared by all 3 pages ===== */
var R=require('react');
var FONT='DM Sans, Inter, system-ui, sans-serif';
var MONO='ui-monospace, "SF Mono", Menlo, Consolas, monospace';
var SHIP={name:'USS LAKEHOUSE',hull:'BB-26',loa:'270.4 m',beam:'33.0 m',disp:'57,540 t'};
function clamp(v,a,b){return v<a?a:v>b?b:v;}
function ease(t){t=clamp(t,0,1);return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;}
var HL=13.52;                                   // half length (1 unit = 10 m)
function U(x){return (x+HL)/(2*HL);}            // 0 = stern, 1 = bow
function halfBeam(x){var u=U(x),B=1.65;
  if(u<0.10){var t=u/0.10;return B*(0.62+0.38*Math.sin(t*Math.PI/2));}
  if(u<0.58)return B;
  var t2=(u-0.58)/0.42;return B*Math.pow(Math.max(0,Math.cos(t2*Math.PI/2)),1.05);}
function deckY(x){var u=U(x);return 0.78+(u>0.55?Math.pow((u-0.55)/0.45,2)*0.62:0)+(u<0.15?(0.15-u)*0.4:0);}
function keelY(x){var u=U(x),k=-1.05;if(u>0.9)k+=Math.pow((u-0.9)/0.1,2)*1.25;if(u<0.06)k+=Math.pow((0.06-u)/0.06,1.5)*0.75;return k;}
function sectionHW(x,s){var u=U(x);var full=u>0.55?1-(u-0.55)/0.45*0.75:(u<0.2?0.55+u/0.2*0.45:1);
  var p=1.4+2.8*clamp(full,0,1);return halfBeam(x)*(1-Math.pow(1-clamp(s,0,1),p));}
function sectionPts(x,n){var k=keelY(x),d=deckY(x),pts=[];for(var j=0;j<=n;j++){var a=-1+2*j/n,s=Math.abs(a);pts.push([x,k+s*(d-k),(a<0?-1:1)*sectionHW(x,s)]);}return pts;}

function hullGeometry(NS,NJ){var pos=[],idx=[],i,j;
  for(i=0;i<=NS;i++){var x=-HL+2*HL*i/NS,k=keelY(x),d=deckY(x);
    for(j=0;j<=NJ;j++){var a=-1+2*j/NJ,s=Math.abs(a);pos.push(x,k+s*(d-k),(a<0?-1:1)*sectionHW(x,s));}}
  for(i=0;i<NS;i++)for(j=0;j<NJ;j++){var A=i*(NJ+1)+j,B=A+NJ+1;idx.push(A,B,A+1,B,B+1,A+1);}
  // deck strip
  var base=pos.length/3;for(i=0;i<=NS;i++){var x2=-HL+2*HL*i/NS,d2=deckY(x2),hw=sectionHW(x2,1);pos.push(x2,d2,-hw,x2,d2,hw);}
  for(i=0;i<NS;i++){var a0=base+i*2;idx.push(a0,a0+2,a0+1,a0+2,a0+3,a0+1);}
  // transom
  var xs=-HL,ks=keelY(xs),ds=deckY(xs),tb=pos.length/3;pos.push(xs,(ks+ds)/2,0);
  for(j=0;j<=NJ;j++){var aa=-1+2*j/NJ,ss=Math.abs(aa);pos.push(xs,ks+ss*(ds-ks),(aa<0?-1:1)*sectionHW(xs,ss));}
  for(j=0;j<NJ;j++)idx.push(tb,tb+1+j,tb+2+j);
  var g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals();return g;}

function segGeom(seg){var g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(seg,3));return g;}
function addPoly(seg,pts){for(var i=0;i<pts.length-1;i++)seg.push(pts[i][0],pts[i][1],pts[i][2],pts[i+1][0],pts[i+1][1],pts[i+1][2]);}
function waterline(y,side){var out=[],cur=[];for(var i=0;i<=160;i++){var x=-HL+2*HL*i/160,k=keelY(x),d=deckY(x);
    if(y>k&&y<=d){cur.push([x,y,side*sectionHW(x,(y-k)/(d-k))]);}else if(cur.length){out.push(cur);cur=[];}}
  if(cur.length)out.push(cur);return out;}
function hullLines(){var seg=[],i,s;      // the naval-architect "lines plan": stations, waterlines, sheer, keel
  for(i=0;i<=20;i++)addPoly(seg,sectionPts(-HL+2*HL*i/20,32));
  [-0.8,-0.5,-0.2,0.3,0.55].forEach(function(y){[-1,1].forEach(function(sd){waterline(y,sd).forEach(function(p){addPoly(seg,p);});});});
  [-1,1].forEach(function(sd){var p=[];for(i=0;i<=160;i++){var x=-HL+2*HL*i/160;p.push([x,deckY(x),sd*sectionHW(x,1)]);}addPoly(seg,p);});
  var kp=[];for(i=0;i<=160;i++){var x2=-HL+2*HL*i/160;kp.push([x2,keelY(x2),0]);}addPoly(seg,kp);
  return seg;}
function dwlLine(){var seg=[];[-1,1].forEach(function(sd){waterline(0,sd).forEach(function(p){addPoly(seg,p);});});return seg;}
function bodyPlanLines(){var seg=[],i;   // forebody stations on one half, afterbody on the other (classic body plan)
  for(i=0;i<=20;i++){var x=-HL+2*HL*i/20,pts=sectionPts(x,32),half=x>=0?pts.slice(0,17):pts.slice(16);addPoly(seg,half);}
  [-0.8,-0.5,-0.2,0,0.3,0.55].forEach(function(y){seg.push(0,y,-1.85,0,y,1.85);});
  seg.push(0,-1.15,0,0,1.6,0, 0,-1.05,-1.85,0,-1.05,1.85);return seg;}

/* M = {fill: Material|null, line: Material, accent: Material} */
function buildShip(M){
  var root=new THREE.Group(),parts=[],anim={turrets:[],radars:[],props:[]},anchors=[];
  function edges(g,ang){var e=new THREE.LineSegments(new THREE.EdgesGeometry(g,ang||28),M.line);e.renderOrder=2;return e;}
  function mk(g,ang,fill){var grp=new THREE.Group();if(M.fill&&fill!==false){var m=new THREE.Mesh(g,M.fill);m.renderOrder=1;grp.add(m);}grp.add(edges(g,ang));return grp;}
  function add(obj,x,y,z,o){o=o||{};obj.position.set(x,y,z);root.add(obj);var es=[];obj.traverse(function(c){if(c.isLineSegments||c.isLine)es.push(c);});
    var p={obj:obj,home:obj.position.clone(),edges:es,drop:o.drop==null?1:o.drop,ex:o.ex||new THREE.Vector3(0,1.6+y*0.5,z*0.9),order:parts.length};parts.push(p);return obj;}
  function box(w,h,d){return new THREE.BoxGeometry(w,h,d);}
  // --- hull (draws in place)
  var hull=new THREE.Group();if(M.fill){var hm=new THREE.Mesh(hullGeometry(90,28),M.fill);hm.renderOrder=1;hull.add(hm);}
  var hl=new THREE.LineSegments(segGeom(hullLines()),M.line);hl.renderOrder=2;hull.add(hl);
  if(M.accent){var wl=new THREE.LineSegments(segGeom(dwlLine()),M.accent);wl.renderOrder=3;hull.add(wl);}
  add(hull,0,0,0,{drop:0,ex:new THREE.Vector3(0,0,0)});
  // --- main battery turret: barbette + gunhouse + 3 elevating barrels
  function turret(x,raise,aft,label){var g=new THREE.Group();
    g.add(mk(new THREE.CylinderGeometry(0.66,0.7,0.36+raise,28),40));g.children[0].position.y=(0.36+raise)/2-raise*0.0;
    var sh=new THREE.Shape([[-0.78,-0.56],[0.42,-0.64],[0.9,-0.42],[0.9,0.42],[0.42,0.64],[-0.78,0.56],[-0.94,0]].map(function(p){return new THREE.Vector2(p[0],p[1]);}));
    var gg=new THREE.ExtrudeGeometry(sh,{depth:0.44,bevelEnabled:true,bevelSize:0.04,bevelThickness:0.04,bevelSegments:1});gg.rotateX(-Math.PI/2);
    var house=new THREE.Group();var gh=mk(gg,30);gh.position.y=0.36+raise;house.add(gh);
    var rf=mk(new THREE.CylinderGeometry(0.09,0.12,0.12,12),30);rf.position.set(-0.55,0.92+raise,0);house.add(rf);
    var piv=new THREE.Group();piv.position.set(0.62,0.6+raise,0);
    [-0.3,0,0.3].forEach(function(z){var bg=new THREE.CylinderGeometry(0.045,0.075,2.3,12);bg.rotateZ(-Math.PI/2);bg.translate(1.15,0,0);var b=mk(bg,30);b.position.z=z;piv.add(b);});
    house.add(piv);g.add(house);if(aft)g.rotation.y=Math.PI;
    add(g,x,deckY(x)-0.02,0,{ex:new THREE.Vector3(aft?-1.2:1.2,2.6+raise,0)});
    anim.turrets.push({house:house,piv:piv,ph:anim.turrets.length*1.7});anchors.push({obj:house,at:new THREE.Vector3(0,0.9+raise,0),t:label,s:'3× 16in/50 Mk 7 · 1,700 kg AP'});return g;}
  turret(7.4,0,false,'TURRET I');turret(5.05,0.42,false,'TURRET II');turret(-7.05,0,true,'TURRET III');
  // --- 01 deckhouse + forward tower + funnels + aft superstructure
  var dh=mk(box(7.2,0.42,2.6));add(dh,0.15,deckY(0.15)+0.21,0,{ex:new THREE.Vector3(0,1.2,0)});var top=deckY(0.15)+0.42;
  var tiers=[[2.7,1.95,0.5],[2.1,1.55,0.45],[1.6,1.25,0.45],[1.1,0.95,0.42],[0.75,0.75,0.35]],yy=top;
  tiers.forEach(function(t,i){var b=mk(box(t[0],t[2],t[1]));add(b,2.45-i*0.08,yy+t[2]/2,0,{ex:new THREE.Vector3(0.4,2.2+i*0.9,0)});yy+=t[2];});
  var ct=mk(new THREE.CylinderGeometry(0.42,0.46,1.0,20),40);add(ct,3.55,top+0.5,0,{ex:new THREE.Vector3(1,2.4,0)});
  anchors.push({obj:ct,at:new THREE.Vector3(0,0.5,0),t:'CONNING TOWER',s:'17.3in Class B armor'});
  var mast=new THREE.Group();var pole=mk(new THREE.CylinderGeometry(0.05,0.08,1.9,8),40);pole.position.y=0.95;mast.add(pole);
  var yard=mk(box(0.06,0.06,1.6));yard.position.y=1.35;mast.add(yard);
  var radar=new THREE.Group();var rad=new THREE.LineSegments(new THREE.WireframeGeometry(new THREE.PlaneGeometry(1.0,0.5,6,3)),M.line);radar.add(rad);radar.position.y=1.95;mast.add(radar);
  add(mast,2.2,yy,0,{ex:new THREE.Vector3(0,6.2,0)});anim.radars.push({o:radar,w:1.4});anchors.push({obj:radar,at:new THREE.Vector3(0,0.1,0),t:'SK-2 AIR SEARCH',s:'bedspring array · 1.4 rad/s'});
  function funnel(x){var g2=new THREE.CylinderGeometry(0.46,0.5,1.75,24,1);g2.scale(1.15,1,0.78);var f=mk(g2,40);f.rotation.z=0.07;
    var cap=mk(new THREE.TorusGeometry(0.47,0.05,6,24),50);cap.rotation.x=Math.PI/2;cap.scale.set(1.15,0.78,1);cap.position.y=0.88;f.add(cap);
    add(f,x,top+0.87,0,{ex:new THREE.Vector3(0,3.6,0)});return f;}
  var f1=funnel(0.2);funnel(-1.95);anchors.push({obj:f1,at:new THREE.Vector3(0,0.9,0),t:'UPTAKES',s:'8 boilers · 4 fire rooms'});
  yy=top;[[1.7,1.6,0.5],[1.15,1.1,0.45]].forEach(function(t,i){var b=mk(box(t[0],t[2],t[1]));add(b,-3.05,yy+t[2]/2,0,{ex:new THREE.Vector3(-0.4,2.0+i*0.9,0)});yy+=t[2];});
  var mast2=new THREE.Group();var p2=mk(new THREE.CylinderGeometry(0.04,0.07,1.7,8),40);p2.position.y=0.85;mast2.add(p2);
  var r2=new THREE.Group();r2.add(new THREE.LineSegments(new THREE.WireframeGeometry(new THREE.PlaneGeometry(0.6,0.35,4,2)),M.line));r2.position.y=1.7;mast2.add(r2);
  add(mast2,-3.0,yy,0,{ex:new THREE.Vector3(0,5.4,0)});anim.radars.push({o:r2,w:-1.9});
  // --- 5in/38 twin secondary mounts, 5 per side
  [2.95,1.65,0.35,-0.95,-2.25].forEach(function(x,i){[-1,1].forEach(function(sd){var m=new THREE.Group();
    var h=mk(box(0.62,0.32,0.52),30);h.position.y=0.16;m.add(h);
    [-0.12,0.12].forEach(function(z){var bg=new THREE.CylinderGeometry(0.025,0.035,0.75,8);bg.rotateZ(-Math.PI/2);bg.translate(0.65,0.2,z);m.add(mk(bg,30,false));});
    m.rotation.y=sd>0?-0.35:0.35;add(m,x,top,sd*1.0,{ex:new THREE.Vector3(0,1.8,sd*1.6)});
    anim.turrets.push({house:m,piv:null,ph:i*0.9+sd,base:m.rotation.y,small:true});if(i===1&&sd>0)anchors.push({obj:m,at:new THREE.Vector3(0,0.3,0),t:'5in/38 TWIN MOUNT',s:'10 mounts · DP fire control'});});});
  // --- 40mm quads on bow & fantail
  [[9.6,0.5],[9.6,-0.5],[-9.3,0.7],[-9.3,-0.7],[-4.4,1.25],[-4.4,-1.25]].forEach(function(q){var g3=mk(box(0.3,0.18,0.3),30);add(g3,q[0],deckY(q[0])+0.09,q[1],{ex:new THREE.Vector3(0,1.5,q[1]*1.4)});});
  // --- stern crane + catapult rails
  var crane=new THREE.Group();var cp=mk(new THREE.CylinderGeometry(0.07,0.09,1.2,8),40);cp.position.y=0.6;crane.add(cp);
  var jib=new THREE.CylinderGeometry(0.035,0.035,2.0,6);jib.rotateZ(-Math.PI/2.6);var jb=mk(jib,40);jb.position.set(0.7,1.05,0);crane.add(jb);
  add(crane,-12.55,deckY(-12.55),0,{ex:new THREE.Vector3(-1,2.4,0)});
  [-0.9,0.9].forEach(function(z){var c2=mk(box(2.4,0.06,0.16),30);add(c2,-11.2,deckY(-11.2)+0.08,z,{ex:new THREE.Vector3(-0.5,1.2,z)});});
  // --- bow jackstaff & breakwater
  var bw=mk(box(0.08,0.22,2.2));bw.rotation.y=0.0;add(bw,8.7,deckY(8.7)+0.11,0,{ex:new THREE.Vector3(1,1.2,0)});
  var js=mk(new THREE.CylinderGeometry(0.02,0.03,0.7,6),40);add(js,13.2,deckY(13.2)+0.35,0,{ex:new THREE.Vector3(2,1,0)});
  anchors.push({obj:js,at:new THREE.Vector3(-0.3,-0.2,0),t:'CLIPPER BOW',s:'flared · bulbous forefoot'});
  // --- shafts, screws, rudders
  [[-0.45,-5.6],[0.45,-5.6],[-1.05,-4.6],[1.05,-4.6]].forEach(function(s,i){var len=(i<2?11.0:9.6)+s[1];
    var sg=new THREE.CylinderGeometry(0.05,0.05,Math.abs(len),8);sg.rotateZ(Math.PI/2);var sh2=mk(sg,40);
    add(sh2,s[1]-Math.abs(len)/2,-0.92,s[0],{ex:new THREE.Vector3(0,-1.6,s[0]*1.2)});
    var prop=new THREE.Group();for(var b=0;b<4;b++){var bl=mk(box(0.04,0.46,0.18),30);bl.position.y=0.24;var arm=new THREE.Group();arm.rotation.x=b*Math.PI/2;bl.rotation.y=0.5;arm.add(bl);prop.add(arm);}
    prop.add(mk(new THREE.SphereGeometry(0.08,10,8),30));add(prop,s[1]-Math.abs(len)-0.05,-0.92,s[0],{ex:new THREE.Vector3(-1.2,-1.8,s[0]*1.4)});anim.props.push({o:prop,dir:s[0]>0?1:-1});
    if(i===1)anchors.push({obj:prop,at:new THREE.Vector3(0,-0.3,0),t:'4× SCREWS',s:'212,000 shp · 33 kn'});});
  [-0.55,0.55].forEach(function(z){var rd=mk(box(0.7,0.8,0.05),30);add(rd,-11.85,-0.7,z,{ex:new THREE.Vector3(-1.4,-1.6,z*1.6)});});
  return {root:root,parts:parts,anim:anim,anchors:anchors};}

function animateShip(ship,t){
  ship.anim.turrets.forEach(function(tr){if(tr.small){tr.house.rotation.y=tr.base+Math.sin(t*0.5+tr.ph)*0.5;return;}
    tr.house.rotation.y=Math.sin(t*0.28+tr.ph)*0.75;if(tr.piv)tr.piv.rotation.z=0.06+0.22*(0.5+0.5*Math.sin(t*0.45+tr.ph*1.3));});
  ship.anim.radars.forEach(function(r){r.o.rotation.y=t*r.w;});
  ship.anim.props.forEach(function(p){p.o.rotation.x=t*7*p.dir;});}

function drawOn(ship,tSec,start,stagger,dur){  // reveal edges + drop parts in sequence
  ship.parts.forEach(function(p,i){var d=i===0?start:start+1.6+i*stagger,pr=clamp((tSec-d)/(i===0?2.4:dur),0,1);p.pr=pr;
    p.edges.forEach(function(e){var n=e.geometry.attributes.position.count;e.geometry.setDrawRange(0,Math.floor(n*ease(pr)/2)*2);});
    p.obj.visible=pr>0;});
  return ship.parts.length?start+1.6+ship.parts.length*stagger+dur:0;}

function orbit(el,st){var drag=null;
  el.addEventListener('pointerdown',function(e){drag=[e.clientX,e.clientY,st.yaw,st.pitch];st.user=performance.now();});
  window.addEventListener('pointerup',function(){drag=null;});
  el.addEventListener('pointermove',function(e){if(!drag)return;st.yaw=drag[2]-(e.clientX-drag[0])*0.006;st.pitch=clamp(drag[3]+(e.clientY-drag[1])*0.004,-0.12,1.3);st.user=performance.now();});
  el.addEventListener('wheel',function(e){e.preventDefault();st.dist=clamp(st.dist*(1+e.deltaY*0.001),10,110);},{passive:false});}
function placeCam(cam,st,tg){cam.position.set(tg.x+Math.sin(st.yaw)*Math.cos(st.pitch)*st.dist,tg.y+Math.sin(st.pitch)*st.dist,tg.z+Math.cos(st.yaw)*Math.cos(st.pitch)*st.dist);cam.lookAt(tg);}
function el(tag,css,txt){var d=document.createElement(tag);if(css)d.style.cssText=css;if(txt!=null)d.textContent=txt;return d;}
function chip(label,on,onClick,accent){accent=accent||'#7fd8ff';return R.createElement('button',{onClick:onClick,style:{font:'600 11px '+MONO,letterSpacing:'0.08em',padding:'7px 12px',borderRadius:6,cursor:'pointer',
  border:'1px solid '+(on?accent:'rgba(127,216,255,0.35)'),background:on?'rgba(127,216,255,0.16)':'rgba(4,19,38,0.6)',color:on?'#eaf8ff':'#8fb8d6'}},label);}
var BLUEPRINT_BG='radial-gradient(ellipse at 50% 45%, #0c3160 0%, #061a33 55%, #020a16 100%)';
var GRID_BG='linear-gradient(rgba(127,216,255,0.07) 1px, transparent 1px), linear-gradient(90deg, rgba(127,216,255,0.07) 1px, transparent 1px), linear-gradient(rgba(127,216,255,0.035) 1px, transparent 1px), linear-gradient(90deg, rgba(127,216,255,0.035) 1px, transparent 1px)';
function Header(p){return R.createElement('div',{style:{display:'flex',alignItems:'flex-end',justifyContent:'space-between',gap:16,marginBottom:14}},
  R.createElement('div',{style:{borderLeft:'6px solid #FF3621',paddingLeft:14}},
    R.createElement('div',{style:{font:'600 11px '+MONO,letterSpacing:'0.18em',color:'#5F7281'}},'DU BOIS CUSTOM-VIZ GALLERY '+(p.tag||'V-f')+' · THREE.JS r'+THREE.REVISION+' · '+p.sheet),
    R.createElement('h1',{style:{margin:'2px 0 0',fontSize:24,color:'#11171C'}},p.title),
    R.createElement('p',{style:{margin:'4px 0 0',color:'#5F7281',fontSize:13,maxWidth:880}},p.sub)),
  R.createElement('svg',{width:30,height:32,viewBox:'0 0 24 24'},R.createElement('path',{d:DBX_LOGO_PATH,fill:'#FF3621'})));}
