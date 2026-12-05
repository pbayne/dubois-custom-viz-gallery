/* ===== Gallery V-h · Page 1: Du Bois in 3D — four 1900 Paris Exposition plates as paper sculptures ===== */
var DBC={red:0xd2283f,gold:0xf2b31c,green:0x3d6b4f,blue:0x4a62ad,tan:0xd5b48a,black:0x1b1b1b,paper:0xefe6d6,brown:0x8a6a4c,ivory:0xf1ebdf};
var DBHEX={red:'#d2283f',gold:'#f2b31c',green:'#3d6b4f',blue:'#4a62ad',tan:'#d5b48a',black:'#1b1b1b',brown:'#8a6a4c',ivory:'#f1ebdf'};
var DBFONT='"Futura","Avenir Next","Century Gothic","DM Sans",sans-serif';
function paperMat(c,o){return new THREE.MeshStandardMaterial(Object.assign({color:c,roughness:0.84,metalness:0,side:THREE.DoubleSide},o||{}));}
function textTex(lines,o){o=o||{};var c=document.createElement('canvas');c.width=o.w||1024;c.height=o.h||256;var x=c.getContext('2d');
  if(o.bg){x.fillStyle=o.bg;x.fillRect(0,0,c.width,c.height);}x.fillStyle=o.color||'#1b1b1b';x.textAlign='center';x.textBaseline='middle';
  lines.forEach(function(l,i){var f=(o.sizes&&o.sizes[i])||o.size||64;x.font='700 '+f+'px '+DBFONT;while(x.measureText(l).width>c.width-(o.pad||60)&&f>10){f-=2;x.font='700 '+f+'px '+DBFONT;}
    x.fillText(l,c.width/2,(i+0.5)*c.height/lines.length);});
  var t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;}
function ribbonGeom(pts,cols,hs){var n=pts.length-1,pos=new Float32Array(n*18),col=new Float32Array(n*18),c=new THREE.Color();
  for(var i=0;i<n;i++){var a=pts[i],b=pts[i+1],ha=hs[i],hb=hs[i+1];pos.set([a.x,0,a.z,b.x,0,b.z,b.x,hb,b.z,a.x,0,a.z,b.x,hb,b.z,a.x,ha,a.z],i*18);
    c.setHex(cols[i+1]);for(var j=0;j<6;j++){col[i*18+j*3]=c.r;col[i*18+j*3+1]=c.g;col[i*18+j*3+2]=c.b;}}
  var g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setAttribute('color',new THREE.BufferAttribute(col,3));g.computeVertexNormals();g.userData.n=n;return g;}

/* Plate 11 — City and Rural Population, 1890: one line whose length IS the headcount */
function plateCity(){var g=new THREE.Group(),k=2.9/78139,pts=[],cols=[],hs=[],p=new THREE.Vector3(0,0,0),tags=[];
  function push(c,h){pts.push(p.clone());cols.push(c);hs.push(h);}
  function seg(dx,dz,len,c,h){var d=new THREE.Vector3(dx,0,dz).normalize(),n=Math.max(2,Math.ceil(len/0.04));for(var i=1;i<=n;i++){p.addScaledVector(d,len/n);push(c,h);}return d;}
  push(DBC.green,0.42);var g0=p.clone();seg(1,0,78139*k,DBC.green,0.42);var g1=p.clone();
  seg(-0.6,0.8,8025*k,DBC.blue,0.42);var b1=p.clone();var y0=p.clone();seg(0.62,0.78,37699*k,DBC.gold,0.42);var y1=p.clone();
  var d=seg(-0.5,0.86,3.4,DBC.red,0.42);
  var Lr=734952*k-3.4,r0=1.32,r1=0.2,perp=new THREE.Vector3(d.z,0,-d.x),c=p.clone().addScaledVector(perp,r0),phi=Math.atan2(p.z-c.z,p.x-c.x);
  var sg=(-Math.sin(phi)*d.x+Math.cos(phi)*d.z)>0?1:-1,s=0;
  while(s<Lr){var r=r0-(r0-r1)*s/Lr;phi+=sg*0.04/r;s+=0.04;var rr=r0-(r0-r1)*Math.min(1,s/Lr);p.set(c.x+Math.cos(phi)*rr,0,c.z+Math.sin(phi)*rr);push(DBC.red,0.42+1.9*Math.pow(Math.min(1,s/Lr),1.7));}
  var bb=new THREE.Box3().setFromPoints(pts),ctr=bb.getCenter(new THREE.Vector3());ctr.y=0;pts.forEach(function(q){q.sub(ctr);});
  var geo=ribbonGeom(pts,cols,hs);var m=new THREE.Mesh(geo,new THREE.MeshStandardMaterial({vertexColors:true,roughness:0.8,side:THREE.DoubleSide}));m.castShadow=true;m.receiveShadow=true;g.add(m);
  function T(v,y,html,col){tags.push({p:v.clone().sub(ctr).setY(y),t:html,css:'border-left:3px solid '+col+';'});}
  T(g0.clone().lerp(g1,0.5).add(new THREE.Vector3(0,0,-0.45)),0.55,'<b>78,139</b> in cities over 10,000',DBHEX.green);
  T(b1.clone().add(new THREE.Vector3(0.9,0,-0.25)),0.55,'<b>8,025</b> · cities 5,000–10,000',DBHEX.blue);
  T(y0.clone().lerp(y1,0.5).add(new THREE.Vector3(1.05,0,0)),0.55,'<b>37,699</b> · cities 2,500–5,000',DBHEX.gold);
  T(c,2.75,'<b>734,952</b> in the country and villages',DBHEX.red);
  return {root:g,tags:tags,setP:function(q){geo.setDrawRange(0,Math.floor(geo.userData.n*q)*6);}};}

/* Plate 22 — Assessed valuation of taxable property, 1875–1899: rings, radius ∝ √value, height ∝ value */
function plateValuation(){var g=new THREE.Group(),Y=[[1875,5393885,DBC.black],[1880,5764293,DBC.tan],[1885,8153390,DBC.blue],[1890,12322003,DBC.gold],[1895,12941230,DBC.tan],[1899,13447423,DBC.red]],vmax=13447423,ri=0,rings=[],tags=[];
  Y.forEach(function(y,i){var ro=2.65*Math.sqrt(y[1]/vmax),h=0.22+0.34*(5-i),V=THREE.Vector2;var prof=[new V(ri+0.004,0),new V(ro,0),new V(ro,h),new V(ri+0.004,h),new V(ri+0.004,0)];
    var gap=i===0?0:0.3,a0=-1.05+i*0.42;var m=new THREE.Mesh(new THREE.LatheGeometry(prof,120,a0+gap/2,Math.PI*2-gap),paperMat(y[2]));m.castShadow=m.receiveShadow=true;g.add(m);rings.push(m);
    var am=-(a0)+Math.PI/2,rm=i===0?0:(ri+ro)/2;   // Lathe phi -> (sin,cos); tag sits in the wedge gap
    var tp=i===0?new THREE.Vector3(0,h+0.25,0):new THREE.Vector3(Math.sin(a0)*(ro+0.25),h*0.5+0.1,Math.cos(a0)*(ro+0.25));
    tags.push({p:tp,t:'<b>'+y[0]+'</b> · $'+fmt(y[1]),css:'border-left:3px solid '+(i===0?'#555':'#'+new THREE.Color(y[2]).getHexString())+';'});ri=ro;});
  return {root:g,tags:tags,setP:function(q){rings.forEach(function(m,i){m.scale.y=Math.max(0.002,ease(clamp(q*7-i,0,1)));});}};}

/* Plate 12 — Slaves and free Negroes, 1790–1870: free share on a 0–3% scale, then 100% */
function plateSlaveFree(clip){var g=new THREE.Group(),SF=[[1790,1.3],[1800,1.7],[1810,1.7],[1820,1.2],[1830,0.8],[1840,0.9],[1850,0.7],[1860,0.8],[1870,100]],Wd=2.9,Hh=4.5,D=0.7,tags=[];
  var yv=function(i){return Hh*(1-i/8);},xb=function(i){return Wd*(1-SF[i][1]/3);};var r=rng(7);
  var red=new THREE.Shape();red.moveTo(Wd,Hh);red.lineTo(Wd,0);red.lineTo(0,0);red.lineTo(0,0.32);for(var i=7;i>=0;i--)red.lineTo(xb(i),yv(i));
  var blk=new THREE.Shape();blk.moveTo(xb(0),Hh);for(i=1;i<=7;i++)blk.lineTo(xb(i),yv(i));blk.lineTo(0,0.32);for(var y=0.32;y<Hh;y+=0.05)blk.lineTo(-0.02-0.07*r(),y);blk.lineTo(0,Hh);
  var ex={depth:D,bevelEnabled:false,curveSegments:1};
  var mr=new THREE.Mesh(new THREE.ExtrudeGeometry(red,ex),paperMat(DBC.red,{clippingPlanes:[clip]})),mb=new THREE.Mesh(new THREE.ExtrudeGeometry(blk,ex),paperMat(0x161616,{clippingPlanes:[clip]}));
  [mr,mb].forEach(function(m){m.castShadow=m.receiveShadow=true;m.position.set(-Wd/2,0,-D/2);g.add(m);});
  var rule=new THREE.MeshBasicMaterial({color:0xf1ebdf,clippingPlanes:[clip]});
  for(i=1;i<8;i++){var b=new THREE.Mesh(new THREE.BoxGeometry(Wd+0.06,0.014,0.02),rule);b.position.set(0,yv(i),D/2+0.012);g.add(b);}
  SF.forEach(function(s,i){tags.push({p:new THREE.Vector3(-Wd/2-0.55,yv(i)+(i===8?0.08:-0.0),0),t:'<b>'+s[0]+'</b>',css:'border-left:3px solid #1b1b1b;'});
    tags.push({p:new THREE.Vector3(Wd/2+0.5,yv(i)+(i===8?0.08:0),0),t:(i===8?'<b>100%</b> free':s[1]+'%'),css:'border-left:3px solid '+DBHEX.red+';'});});
  return {root:g,tags:tags,setP:function(q){g.userData.q=q;},clipTop:Hh};}

/* Plate 27 — Occupations, Georgia: two opposed fans; wedge height = percent */
var OCC=[['Agriculture, fisheries & mining',DBC.red,DBHEX.red],['Domestic & personal service',DBC.gold,DBHEX.gold],['Manufacturing & mechanical',DBC.blue,DBHEX.blue],['Trade & transportation',0xe6dfd0,'#cfc6b4'],['Professions',DBC.brown,DBHEX.brown]];
function plateOccupations(){var g=new THREE.Group(),wedges=[],tags=[],R0=2.7,span=Math.PI*2/3;
  function fan(vals,a0,label,lz){var a=a0;vals.forEach(function(v,i){var da=span*v/100,sh=new THREE.Shape();sh.moveTo(0,0);var n=Math.max(2,Math.ceil(da/0.03));
      for(var j=0;j<=n;j++){var t=a-da*j/n;sh.lineTo(Math.cos(t)*R0,Math.sin(t)*R0);}sh.lineTo(0,0);
      var h=0.08+0.9*v/64;var geo=new THREE.ExtrudeGeometry(sh,{depth:h,bevelEnabled:false,curveSegments:1});geo.rotateX(-Math.PI/2);
      var m=new THREE.Mesh(geo,paperMat(OCC[i][1]));m.castShadow=m.receiveShadow=true;g.add(m);wedges.push(m);
      var am=a-da/2,rr=R0*(v<3?1.08:0.66);if(v>=2.5||v===0.5)tags.push({p:new THREE.Vector3(Math.cos(am)*rr,h+0.15,-Math.sin(am)*rr),t:'<b>'+v+'%</b>',css:'border-left:3px solid '+OCC[i][2]+';'});
      a-=da;});
    tags.push({p:new THREE.Vector3(0,0.25,lz),t:'<b>'+label+'</b>',css:'border-left:3px solid #1b1b1b;letter-spacing:0.12em;'});}
  fan([62,28,5,4.5,0.5],Math.PI*5/6,'“NEGROES.”',-R0-0.7);fan([64,5.5,13.5,13,4],-Math.PI/6,'“WHITES.”',R0+0.7);
  return {root:g,tags:tags,setP:function(q){wedges.forEach(function(m,i){m.scale.y=Math.max(0.002,ease(clamp(q*3.2-(i%5)*0.45,0,1)));});}};}

var DB_PLATES=[
  {n:11,cam:{y:1.6,pitch:0.5,dist:12.5,yaw:0.2},title:'City and Rural Population. 1890.',make:plateCity,
   desc:'Du Bois drew Georgia’s 1890 Black population as one continuous line whose LENGTH is the headcount: a short green bar for the 78,139 people in large cities, then a coil for the 734,952 who lived in the country and villages. Here the line is a paper wall, and the coil climbs as it tightens so its true length reads at a glance.'},
  {n:22,cam:{y:1.2,pitch:0.55,dist:11.5,yaw:0},title:'Assessed Valuation of All Taxable Property Owned by Georgia Negroes.',make:plateValuation,
   desc:'One ring per assessment year, 1875 at the centre as in the original. Ring radius ∝ √value, so each ring’s AREA is the dollars added, and the rings step down like a ziggurat from the 1875 core ($5.39M) to the 1899 rim ($13.45M). Each ring carries a wedge cut, after the notches in the original.'},
  {n:12,cam:{y:3.2,pitch:0.12,dist:13.5,yaw:0.22},title:'Slaves and Free Negroes.',make:null,
   desc:'The share of Black Americans who were free, 1790–1860, drawn on a 0–3% scale (black = enslaved, red = free), then 100% after emancipation in 1870. Sliced as a solid slab and revealed top to bottom; the red floods the full width at the base.'},
  {n:27,cam:{y:1.0,pitch:0.95,dist:12.5,yaw:0},title:'Occupations of Negroes and Whites in Georgia.',make:plateOccupations,
   desc:'Two opposed fans as in the original, Black Georgians on top and white Georgians below. Wedge angle is the share, and here wedge HEIGHT is the share too, so agriculture (62% and 64%) towers over the rest while professions (0.5% vs 4%) barely leave the paper.'}];

function DuBois3DPage(){var mount=R.useRef(null);var s=R.useState(-1),focus=s[0],setFocus=s[1];var s2=R.useState(0),rb=s2[0],setRb=s2[1];var s3=R.useState(true),labels=s3[0],setLabels=s3[1];
  var ctl=R.useRef({});ctl.current.focus=focus;ctl.current.rb=rb;ctl.current.labels=labels;
  useThree(mount,function(host){var H=620,k=makeRenderer(host,H),r=k.r,W=k.W;r.toneMapping=THREE.ACESFilmicToneMapping;r.outputColorSpace=THREE.SRGBColorSpace;r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFSoftShadowMap;r.localClippingEnabled=true;
    var scene=new THREE.Scene();scene.background=new THREE.Color(0xf1e9da);scene.fog=new THREE.Fog(0xf1e9da,46,110);
    var cam=new THREE.PerspectiveCamera(34,W/H,0.1,400);var tg=new THREE.Vector3(0,2.3,-0.5);var st={yaw:0,pitch:0.36,dist:27.5*k.fit,user:0};orbit(r.domElement,st);
    k.onResize(function(w,h){cam.aspect=w/h;cam.updateProjectionMatrix();W=w;});
    scene.add(new THREE.HemisphereLight(0xffffff,0xd9c7a8,1.25));var sun=new THREE.DirectionalLight(0xfff6e8,2.3);sun.position.set(9,18,12);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
    var sc=sun.shadow.camera;sc.left=-20;sc.right=20;sc.top=12;sc.bottom=-12;sc.near=1;sc.far=60;sun.shadow.bias=-0.0004;scene.add(sun);
    var floor=new THREE.Mesh(new THREE.PlaneGeometry(260,260),new THREE.MeshStandardMaterial({color:0xe7dcc7,roughness:0.95}));floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;scene.add(floor);
    // back wall with exhibit banner
    var wall=new THREE.Mesh(new THREE.PlaneGeometry(80,16),new THREE.MeshStandardMaterial({color:0xeee5d3,roughness:0.95}));wall.position.set(0,8,-11);wall.receiveShadow=true;scene.add(wall);
    var ban=new THREE.Mesh(new THREE.PlaneGeometry(30,3.0),new THREE.MeshBasicMaterial({map:textTex(['THE EXHIBIT OF AMERICAN NEGROES','DATA PORTRAITS BY W.E.B. DU BOIS · PARIS EXPOSITION 1900'],{w:2048,h:220,sizes:[96,46],color:'#1b1b1b'}),transparent:true}));ban.position.set(0,5.9,-10.95);scene.add(ban);
    var stripe=[DBC.red,DBC.gold,DBC.green,DBC.blue];stripe.forEach(function(c,i){var b=new THREE.Mesh(new THREE.PlaneGeometry(30,0.14),new THREE.MeshBasicMaterial({color:c}));b.position.set(0,4.15-i*0.2,-10.94);scene.add(b);});
    var X=[-10.6,-3.55,3.55,10.6],clip=new THREE.Plane(new THREE.Vector3(0,1,0),0),plates=[],tagItems=[];
    DB_PLATES.forEach(function(P,i){var pl=new THREE.Mesh(new THREE.BoxGeometry(6.3,0.8,6.3),new THREE.MeshStandardMaterial({color:0xf7f1e6,roughness:0.7}));pl.position.set(X[i],0.4,0);pl.castShadow=pl.receiveShadow=true;scene.add(pl);
      var card=new THREE.Mesh(new THREE.PlaneGeometry(6.1,0.7),new THREE.MeshBasicMaterial({map:textTex([P.title.toUpperCase(),'PLATE '+P.n+' · 1900'],{w:1536,h:176,sizes:[56,34],bg:'#f7f1e6',pad:70})}));card.position.set(X[i],0.4,3.155);scene.add(card);
      var obj=P.make?P.make():plateSlaveFree(clip);obj.root.position.set(X[i],0.8,0);if(i===0)obj.root.scale.setScalar(1.12);scene.add(obj.root);obj.root.updateMatrixWorld(true);obj.start=performance.now()+i*700;plates.push(obj);
      obj.tags.forEach(function(t){tagItems.push({p:obj.root.localToWorld(t.p.clone()),t:t.t,css:t.css,plate:i});});});
    var tags=tags3d(host,tagItems,'font:500 11px '+FONT+';color:#2a2420;background:rgba(250,246,238,0.9);padding:3px 8px;border-radius:3px;box-shadow:0 1px 3px rgba(0,0,0,0.12);');
    var goal=null,lastF=-2,lastRb=0,lastUser=0,t0=performance.now(),raf,alive=true;
    function setGoal(f){goal=f<0?{tg:new THREE.Vector3(0,2.3,-0.5),yaw:0,pitch:0.36,dist:27.5*k.fit}:(function(c){return {tg:new THREE.Vector3(X[f],c.y,0.2),yaw:c.yaw,pitch:c.pitch,dist:c.dist*Math.max(1,k.fit*0.82)};})(DB_PLATES[f].cam);}
    function frame(now){if(!alive)return;raf=requestAnimationFrame(frame);var f=ctl.current.focus;
      if(f!==lastF){setGoal(f);if(f>=0&&lastF!==-2)plates[f].start=now;lastF=f;}
      if(ctl.current.rb!==lastRb){lastRb=ctl.current.rb;plates.forEach(function(p,i){p.start=now+i*500;});}
      if(st.user!==lastUser){lastUser=st.user;goal=null;}
      if(goal){var a=0.07;tg.lerp(goal.tg,a);st.yaw+=(goal.yaw-st.yaw)*a;st.pitch+=(goal.pitch-st.pitch)*a;st.dist+=(goal.dist-st.dist)*a;if(Math.abs(goal.dist-st.dist)<0.02&&tg.distanceTo(goal.tg)<0.01)goal=null;}
      else if(now-st.user>5000&&f>=0)st.yaw+=0.0016;
      placeCam(cam,st,tg);
      plates.forEach(function(p,i){var q=ease(clamp((now-p.start)/3400,0,1));p.q=q;p.setP(q);if(p.clipTop){clip.constant=-(0.8+p.clipTop+0.05-q*(p.clipTop+0.12));}});
      tags.update(cam,W,H,function(i){var it=tagItems[i];return ctl.current.labels&&(f<0?false:it.plate===f)&&plates[it.plate].q>0.9;});
      r.render(scene,cam);}
    raf=requestAnimationFrame(frame);
    onTap(r.domElement,function(nx,ny){var rc=new THREE.Raycaster();rc.setFromCamera(new THREE.Vector2(nx,ny),cam);var best=-1,bd=1e9;
      plates.forEach(function(p,i){var hit=rc.intersectObject(p.root,true)[0];if(hit&&hit.distance<bd){bd=hit.distance;best=i;}});if(best>=0)setFocus(best);});
    return {dispose:function(){alive=false;k.stop();cancelAnimationFrame(raf);tags.remove();r.dispose();r.domElement.remove();}};},[]);
  var P=focus>=0?DB_PLATES[focus]:null;
  return R.createElement('div',null,
    R.createElement(Header,{tag:VH_TAG,sheet:'WONDER 1 OF 5',title:'Du Bois in 3D: the 1900 Paris plates as paper sculptures',sub:'Four of W.E.B. Du Bois’s hand-drawn data portraits, rebuilt from their original numbers as lit 3D sculptures in his palette. Click a sculpture (or a chip) to fly to it and watch it rebuild. Drag to orbit, scroll to zoom.'}),
    R.createElement(Stage,{bg:'#f1e9da',border:'#e0d5c1'},
      R.createElement('div',{ref:mount,style:{position:'relative',width:'100%',height:620}}),
      vhRow([vhChip('OVERVIEW',focus<0,function(){setFocus(-1);})].concat(DB_PLATES.map(function(p,i){return vhChip('PLATE '+p.n,focus===i,function(){setFocus(i);});})).concat([vhChip('↻ REBUILD',false,function(){setRb(rb+1);}),vhChip('LABELS',labels,function(){setLabels(!labels);})]),{left:16,top:14})),
    R.createElement(Card,null,P?R.createElement('div',null,R.createElement('div',{style:{font:'700 12px '+FONT,letterSpacing:'0.12em',color:'#1b1b1b',textTransform:'uppercase'}},'Plate '+P.n+' · “'+P.title+'”'),R.createElement('div',{style:{marginTop:6}},P.desc))
      :R.createElement('div',null,R.createElement('b',null,'The exhibit. '),'In 1900 Du Bois and his Atlanta University students hand-drew 63 data portraits of Black American life for the Paris Exposition. These four are rebuilt from the plates’ own figures. Plate titles are quoted as written in 1900.'),
      R.createElement('div',{style:{marginTop:8,fontSize:11.5,color:'#6b7781'}},'Data: the plates’ figures as transcribed for the #DuBoisChallenge (github.com/ajstarks/dubois-data-portraits, CC BY-NC 4.0). Originals: Library of Congress, Prints & Photographs Division.')));}
