/* ===== EV kit: procedural Tesla Model S-inspired fastback sedan (fictional "Model Δ concept") =====
   Units: 1 = 0.4 m. x forward (+x = nose), y up (ground y=0), z = right side. Depends on warship/kit.js helpers. */
var CAR={name:'MODEL \u0394 CONCEPT',hullLabel:'VIN ',hull:'LKH-26-0001',org:'LAKEHOUSE MOTORS',massLabel:'CURB',disp:'2,069 kg',scale:'1 : 20',loa:'4.97 m',width:'1.96 m'};
var CHL=6.2,CU=0.4,AXF=3.8,AXR=-3.6,TR=0.86,ARCH=1.03;
function cu(x){return (x+CHL)/(2*CHL);}
function mono(tab){var n=tab.length,xs=tab.map(function(a){return a[0];}),ys=tab.map(function(a){return a[1];}),d=[],m=[],i;
  for(i=0;i<n-1;i++)d[i]=(ys[i+1]-ys[i])/(xs[i+1]-xs[i]);m[0]=d[0];m[n-1]=d[n-2];for(i=1;i<n-1;i++)m[i]=d[i-1]*d[i]<=0?0:(d[i-1]+d[i])/2;
  return function(x){if(x<=xs[0])return ys[0];if(x>=xs[n-1])return ys[n-1];var k=0;while(x>xs[k+1])k++;var h=xs[k+1]-xs[k],t=(x-xs[k])/h,t2=t*t,t3=t2*t;
    return (2*t3-3*t2+1)*ys[k]+(t3-2*t2+t)*h*m[k]+(-2*t3+3*t2)*ys[k+1]+(t3-t2)*h*m[k+1];};}
var C_BOT=mono([[0,1.25],[0.03,0.7],[0.1,0.42],[0.9,0.4],[0.965,0.6],[1,1.05]]);
var C_BELT=mono([[0,2.0],[0.035,2.4],[0.12,2.55],[0.3,2.48],[0.7,2.4],[0.8,2.26],[0.92,1.98],[1,1.4]]);
var C_W=mono([[0,1.35],[0.015,1.85],[0.05,2.22],[0.14,2.42],[0.5,2.46],[0.82,2.42],[0.93,2.2],[0.985,1.85],[1,1.3]]);
var C_ROOF=mono([[0.13,2.6],[0.2,2.92],[0.3,3.3],[0.42,3.56],[0.5,3.55],[0.58,3.3],[0.64,2.95],[0.70,2.42]]);
var GU0=0.13,GU1=0.70;
function cBot(x){var b=C_BOT(cu(x));[AXF,AXR].forEach(function(a){var d=x-a;if(Math.abs(d)<ARCH)b=Math.max(b,TR+Math.sqrt(ARCH*ARCH-d*d)*0.98);});return b;}
function cBelt(x){return C_BELT(cu(x));}
function cW(x){return C_W(cu(x));}
function cRoof(x){var u=cu(x);return (u<=GU0||u>=GU1)?cBelt(x):Math.max(cBelt(x),C_ROOF(u));}
function cTop(x){return Math.max(cRoof(x),cBelt(x)+0.14);}
function spow(c,n){return (c<0?-1:1)*Math.pow(Math.abs(c),2/n);}
function lowerSection(x,n){var b=cBot(x),bl=cBelt(x),w=cW(x),r=Math.min(0.55,(bl-b)*0.45),ym=b+r,pts=[],i;
  for(i=0;i<=n;i++){var ph=-Math.PI/2+i/n*Math.PI/2;pts.push([w*spow(Math.cos(ph),2.6),ym+r*spow(Math.sin(ph),2.6)]);}
  var sh=Math.max(bl-0.12,ym+0.02);for(i=1;i<=4;i++){var t=i/4;pts.push([w*(1+0.025*Math.sin(t*Math.PI*0.9)-0.05*t*t),ym+(sh-ym)*t]);}
  var a=w*0.95;for(i=1;i<=n;i++){var p2=i/n*Math.PI/2;pts.push([a*spow(Math.cos(p2),2.4),sh+0.26*spow(Math.sin(p2),2.4)]);}
  return pts;}
function glassSection(x,n){var bl=cBelt(x),w=cW(x)*0.86,h=Math.max(0.02,cRoof(x)-bl+0.12),pts=[];
  for(var i=0;i<=n;i++){var ph=i/n*Math.PI/2;pts.push([w*spow(Math.cos(ph),2.3)*(1-0.3*Math.sin(ph)),(bl-0.1)+h*spow(Math.sin(ph),2.5)]);}return pts;}
function fullRing(half){var out=[],i;for(i=half.length-1;i>=0;i--)out.push([-half[i][0],half[i][1]]);for(i=1;i<half.length;i++)out.push([half[i][0],half[i][1]]);return out;}
function bodyStations(){var xs=[],i;for(i=0;i<=170;i++)xs.push(-CHL+2*CHL*i/170);[AXF,AXR].forEach(function(a){[-ARCH,ARCH].forEach(function(d){xs.push(a+d-0.002,a+d+0.002);});});
  return xs.sort(function(a,b){return a-b;});}
function glassStations(){var xs=[],a=-CHL+2*CHL*GU0,b=-CHL+2*CHL*GU1;for(var i=0;i<=70;i++)xs.push(a+(b-a)*i/70);return xs;}
function loftGeom(xs,secFn,n,closeRing,caps){var pos=[],idx=[],rings=xs.map(function(x){var r=fullRing(secFn(x,n));return r;}),m=rings[0].length,i,j;
  rings.forEach(function(r,i2){r.forEach(function(p){pos.push(xs[i2],p[1],p[0]);});});
  for(i=0;i<xs.length-1;i++)for(j=0;j<m-1;j++){var A=i*m+j,B=A+m;idx.push(A,A+1,B,B,A+1,B+1);}
  if(caps)[0,xs.length-1].forEach(function(e){var r=rings[e],cy=0;r.forEach(function(p){cy+=p[1];});cy/=r.length;var c=pos.length/3;pos.push(xs[e],cy,0);
    for(j=0;j<m-1;j++){if(e===0)idx.push(c,e*m+j+1,e*m+j);else idx.push(c,e*m+j,e*m+j+1);}});
  var g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals();return g;}
function loftLines(xs,secFn,n,ringEvery,longIdx){var seg=[],acc=[],i;
  for(i=0;i<xs.length;i+=ringEvery){var r=fullRing(secFn(xs[i],n));addPoly(seg,r.map(function(p){return [xs[i],p[1],p[0]];}));}
  var rl=fullRing(secFn(xs[xs.length-1],n));addPoly(seg,rl.map(function(p){return [xs[xs.length-1],p[1],p[0]];}));
  longIdx.forEach(function(k){[-1,1].forEach(function(sd){var pl=xs.map(function(x){var h=secFn(x,n)[k];return [x,h[1],sd*h[0]];});addPoly(k.acc?acc:seg,pl);});});
  return seg;}
function shoulderLines(){var seg=[],xs=bodyStations();[-1,1].forEach(function(sd){addPoly(seg,xs.map(function(x){var h=lowerSection(x,10)[14];return [x,h[1]+0.005,sd*(h[0]+0.01)];}));});return seg;}
function doorLines(){var seg=[];[-1,1].forEach(function(sd){[2.35,0.05,-2.25].forEach(function(x){var b=cBot(x)+0.12,bl=cBelt(x)-0.05,w=cW(x)+0.015;seg.push(x,b,sd*w,x,bl,sd*w);});
  [[0.75],[-1.5]].forEach(function(q){var x=q[0],w=cW(x)+0.02,y=cBelt(x)-0.28;seg.push(x,y,sd*w,x-0.45,y,sd*w);});
  var x0=-2.25,x1=2.35,y=cBot(0)+0.12;seg.push(x0,y,sd*(cW(0)+0.015),x1,y,sd*(cW(0)+0.015));});return seg;}

function helixPts(r,h,turns,n){var p=[];for(var i=0;i<=n;i++){var a=i/n*turns*Math.PI*2;p.push(new THREE.Vector3(Math.cos(a)*r,i/n*h,Math.sin(a)*r));}return p;}
function strutGeom(a,b,r){var dir=new THREE.Vector3().subVectors(b,a),len=dir.length();var g=new THREE.CylinderGeometry(r,r,len,8);g.translate(0,len/2,0);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0,1,0),dir.normalize()));g.translate(a.x,a.y,a.z);return g;}
function drawScreen(sc,t,charge,speed){var x=sc.ctx,W=sc.c.width,H=sc.c.height;x.fillStyle='#0b1118';x.fillRect(0,0,W,H);
  x.strokeStyle='rgba(127,216,255,0.16)';x.lineWidth=1;var off=(t*40)%40;for(var i=-1;i<14;i++){x.beginPath();x.moveTo(250,i*40+off);x.lineTo(W,i*40+off-60);x.stroke();x.beginPath();x.moveTo(250+i*40,0);x.lineTo(250+i*40-30,H);x.stroke();}
  x.strokeStyle='#3e9bff';x.lineWidth=6;x.beginPath();for(var k=0;k<=20;k++){var yy=H-k*16,xx=380+Math.sin(k*0.5+t*0.6)*50;k?x.lineTo(xx,yy):x.moveTo(xx,yy);}x.stroke();
  x.fillStyle='#fff';x.beginPath();x.arc(380+Math.sin(t*0.6)*50,H-4,8,0,7);x.fill();
  x.fillStyle='#0b1118';x.fillRect(0,0,250,H);x.fillStyle='#eaf8ff';x.font='700 92px DM Sans, Helvetica, Arial';x.textAlign='center';x.fillText(String(Math.round(speed)),125,150);
  x.font='600 22px DM Sans, Helvetica, Arial';x.fillStyle='#8fb8d6';x.fillText('MPH',125,182);
  x.strokeStyle='#8fb8d6';x.lineWidth=2;x.strokeRect(45,226,150,30);x.fillStyle=charge<0.2?'#ff5a36':'#39d98a';x.fillRect(48,229,144*charge,24);
  x.fillStyle='#eaf8ff';x.font='600 20px DM Sans, Helvetica, Arial';x.fillText(Math.round(charge*100)+'%',125,290);
  x.save();x.translate(W-62,H-60);x.scale(2,2);x.fillStyle='#FF3621';x.fill(new Path2D(DBX_LOGO_PATH));x.restore();sc.tex.needsUpdate=true;}

/* M = {fill, line, accent, glass?, paint?, rubber?, red?} */
function buildCar(M){
  var root=new THREE.Group(),parts=[],anim={spin:[],steer:[],springs:[],cells:[],rotors:[],screen:null},anchors=[];
  var lightW=new THREE.MeshBasicMaterial({color:0xeaf8ff}),lightR=new THREE.MeshBasicMaterial({color:0xff2a2a}),red=M.red||new THREE.MeshBasicMaterial({color:0xd62828,transparent:true,opacity:0.85});
  function edges(g,ang,mat){var e=new THREE.LineSegments(new THREE.EdgesGeometry(g,ang||28),mat||M.line);e.renderOrder=2;return e;}
  function mk(g,ang,mat,noEdge){var grp=new THREE.Group();var fm=mat===undefined?M.fill:mat;if(fm){var m=new THREE.Mesh(g,fm);m.renderOrder=1;grp.add(m);}if(!noEdge)grp.add(edges(g,ang));return grp;}
  function add(obj,x,y,z,ex,drop){obj.position.set(x,y,z);root.add(obj);var es=[];obj.traverse(function(c){if(c.isLineSegments||c.isLine)es.push(c);});
    var p={obj:obj,home:obj.position.clone(),edges:es,drop:drop==null?1:drop,ex:ex||new THREE.Vector3(0,2,0),order:parts.length};parts.push(p);return obj;}
  function box(w,h,d){return new THREE.BoxGeometry(w,h,d);}
  // ---- body shell (lofted) + character lines + door cuts
  var body=new THREE.Group(),bx=bodyStations();var bm=null;
  if(M.paint||M.fill){bm=new THREE.Mesh(loftGeom(bx,lowerSection,10,false,true),M.paint||M.fill);bm.renderOrder=1;body.add(bm);}
  var bl=new THREE.LineSegments(segGeom(loftLines(bx,lowerSection,10,9,[0,6,10,14,19,24])),M.line);bl.renderOrder=2;body.add(bl);
  var dl=new THREE.LineSegments(segGeom(doorLines()),M.line);dl.renderOrder=2;body.add(dl);
  if(M.accent){var sl=new THREE.LineSegments(segGeom(shoulderLines()),M.accent);sl.renderOrder=3;body.add(sl);}
  add(body,0,0,0,new THREE.Vector3(0,0,0),0);
  // ---- glass canopy
  var gl=new THREE.Group(),gx=glassStations(),gm=null;if(M.glass||M.fill){gm=new THREE.Mesh(loftGeom(gx,glassSection,10,false,false),M.glass||M.fill);gm.renderOrder=1;gl.add(gm);}
  var gll=new THREE.LineSegments(segGeom(loftLines(gx,glassSection,10,7,[0,3,6,10])),M.line);gll.renderOrder=2;gl.add(gll);
  add(gl,0,0,0,new THREE.Vector3(0,3.0,0));anchors.push({obj:gl,at:new THREE.Vector3(-0.6,3.55,0),t:'GLASS CANOPY',s:'panoramic roof · UV/IR laminated'});
  // ---- wheels, discs, calipers
  var prof=[[0.58,-0.3],[0.78,-0.31],[0.85,-0.23],[0.87,0],[0.85,0.23],[0.78,0.31],[0.58,0.3]].map(function(p){return new THREE.Vector2(p[0],p[1]);});
  [[AXF,1],[AXF,-1],[AXR,1],[AXR,-1]].forEach(function(wd,i){var ax=wd[0],sd=wd[1],front=ax>0,zc=sd*(cW(ax)-0.36);
    var wg=new THREE.Group(),steer=new THREE.Group(),spin=new THREE.Group();wg.add(steer);steer.add(spin);
    var tg=new THREE.LatheGeometry(prof,36);tg.rotateX(Math.PI/2);spin.add(mk(tg,40,M.rubber));
    var barrel=new THREE.CylinderGeometry(0.58,0.58,0.5,28,1,true);barrel.rotateX(Math.PI/2);spin.add(mk(barrel,40));
    for(var s=0;s<10;s++){var sp=mk(box(0.07,0.5,0.05),30);var a=(Math.floor(s/2)*2*Math.PI/5)+(s%2?0.13:-0.13);sp.position.set(Math.sin(a)*0.3,Math.cos(a)*0.3,sd*0.24);sp.rotation.z=-a;spin.add(sp);}
    var hub=new THREE.CylinderGeometry(0.13,0.13,0.1,14);hub.rotateX(Math.PI/2);var hb=mk(hub,30);hb.position.z=sd*0.25;spin.add(hb);
    add(wg,ax,TR,zc,new THREE.Vector3(front?0.7:-0.7,-0.1,sd*3.1));anim.spin.push({o:spin,w:2.6});if(front)anim.steer.push({o:steer});
    if(i===0)anchors.push({obj:spin,at:new THREE.Vector3(0,0.86,0),t:'21in AERO WHEEL',s:'245/35 R21 · low-rolling tire'});
    var dg=new THREE.Group(),ds=new THREE.Group(),dsp=new THREE.Group();dg.add(ds);ds.add(dsp);
    var disc=new THREE.CylinderGeometry(0.47,0.47,0.06,32);disc.rotateX(Math.PI/2);dsp.add(mk(disc,40));
    for(var v=0;v<12;v++){var a2=v/12*Math.PI*2;var hole=mk(new THREE.CylinderGeometry(0.03,0.03,0.07,6),30,null);hole.rotation.x=Math.PI/2;hole.position.set(Math.cos(a2)*0.33,Math.sin(a2)*0.33,0);dsp.add(hole);}
    add(dg,ax,TR,zc-sd*0.05,new THREE.Vector3(front?0.5:-0.5,0.1,sd*2.0));anim.spin.push({o:dsp,w:2.6});if(front)anim.steer.push({o:ds});
    var cg=new THREE.Group(),cs=new THREE.Group();cg.add(cs);var cal=mk(box(0.34,0.5,0.2),30,red);cal.position.set(front?-0.36:0.36,0.22,0);cal.rotation.z=front?0.6:-0.6;cs.add(cal);
    add(cg,ax,TR,zc-sd*0.05,new THREE.Vector3(front?0.4:-0.4,0.6,sd*2.4));if(front)anim.steer.push({o:cs});
    if(i===1)anchors.push({obj:cal,at:new THREE.Vector3(0,0.2,0),t:'4-PISTON CALIPER',s:'regen-first blended braking'});});
  // ---- battery pack: tray + 16 modules
  var pack=new THREE.Group();pack.add(mk(box(6.9,0.05,3.6),30));pack.children[0].position.y=-0.1;
  [[0,1.8],[0,-1.8]].forEach(function(q){var wl=mk(box(6.9,0.26,0.05),30);wl.position.set(0,0.02,q[1]);pack.add(wl);});
  [[3.45],[-3.45]].forEach(function(q){var wl=mk(box(0.05,0.26,3.6),30);wl.position.set(q[0],0.02,0);pack.add(wl);});
  for(var mi=0;mi<16;mi++){var cx=-3.0+(mi%8)*0.86,cz=mi<8?-0.86:0.86;var mm=new THREE.MeshBasicMaterial({color:0x39d98a,transparent:true,opacity:0.15,depthWrite:false});
    var mod=mk(box(0.76,0.18,1.55),30,mm);mod.position.set(cx,0.0,cz);pack.add(mod);anim.cells.push({m:mm,i:mi%8+(mi<8?0:0)});}
  add(pack,-0.1,0.56,0,new THREE.Vector3(0,-2.7,0));anchors.push({obj:pack,at:new THREE.Vector3(1.2,0.1,1.7),t:'STRUCTURAL PACK',s:'16 modules · 100 kWh class'});
  // ---- drive units + half shafts
  [[AXF,'FRONT DRIVE UNIT','induction · 1st-gear reduction'],[AXR,'REAR DRIVE UNIT','PM synchronous · 20,000 rpm']].forEach(function(du,i){var x=du[0],g=new THREE.Group();
    var st=new THREE.CylinderGeometry(0.4,0.4,1.0,24);st.rotateX(Math.PI/2);g.add(mk(st,40));var gb=mk(box(0.7,0.62,0.5),30);gb.position.set(x>0?-0.55:0.55,-0.05,0.3);g.add(gb);
    var rot=new THREE.Group();var rs=[];for(var k=0;k<6;k++){var a=k/6*Math.PI*2;rs.push(0,0,0,Math.cos(a)*0.34,Math.sin(a)*0.34,0);}rot.add(new THREE.LineSegments(segGeom(rs),M.accent||M.line));
    rot.add(new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.CircleGeometry(0.34,20)),M.accent||M.line));rot.position.z=0.52;g.add(rot);anim.rotors.push({o:rot,w:9});
    add(g,x,TR,0,new THREE.Vector3(x>0?1.0:-1.0,-2.0,0));anchors.push({obj:g,at:new THREE.Vector3(0,0.4,0),t:du[1],s:du[2]});
    [-1,1].forEach(function(sd){var hs=new THREE.CylinderGeometry(0.05,0.05,1.35,8);hs.rotateX(Math.PI/2);var h=mk(hs,40);add(h,x,TR,sd*1.18,new THREE.Vector3(x>0?0.6:-0.6,-2.0,sd*0.9));});});
  // ---- suspension corners: wishbones + coilover
  [[AXF,1],[AXF,-1],[AXR,1],[AXR,-1]].forEach(function(c,i){var x=c[0],sd=c[1],g=new THREE.Group(),zw=sd*(cW(x)-0.7),V=THREE.Vector3;
    g.add(mk(strutGeom(new V(-0.45,-0.25,sd*0.65-zw),new V(0,-0.3,0),0.045),40));g.add(mk(strutGeom(new V(0.45,-0.25,sd*0.65-zw),new V(0,-0.3,0),0.045),40));
    g.add(mk(strutGeom(new V(-0.3,0.55,sd*0.85-zw),new V(0,0.45,0),0.04),40));g.add(mk(strutGeom(new V(0.3,0.55,sd*0.85-zw),new V(0,0.45,0),0.04),40));
    var spr=new THREE.Group();var hp=helixPts(0.16,0.95,6,120);spr.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(hp),M.accent||M.line));
    if(M.fill)spr.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(hp),120,0.025,5,false),M.fill));
    spr.position.set(0,0.05,-sd*0.55);g.add(spr);var damper=mk(new THREE.CylinderGeometry(0.06,0.06,1.0,10),40);damper.position.set(0,0.55,-sd*0.55);g.add(damper);
    add(g,x,TR,zw,new THREE.Vector3(x>0?0.9:-0.9,1.3,sd*2.2));anim.springs.push({o:spr,i:i});
    if(i===2)anchors.push({obj:spr,at:new THREE.Vector3(0,0.9,0),t:'ADAPTIVE SUSPENSION',s:'double wishbone · coilover'});});
  // ---- interior: seats, dash, wheel, screen
  [[0.55,0.95],[0.55,-0.95]].forEach(function(s){var g=new THREE.Group();var cus=mk(box(1.0,0.28,0.95),30);cus.position.y=1.25;g.add(cus);var bk=mk(box(0.25,1.25,0.9),30);bk.position.set(-0.5,1.95,0);bk.rotation.z=0.2;g.add(bk);
    var hr=mk(box(0.16,0.32,0.55),30);hr.position.set(-0.66,2.75,0);hr.rotation.z=0.2;g.add(hr);add(g,s[0],0,s[1],new THREE.Vector3(0.3,4.6,s[1]*0.9));});
  var bench=new THREE.Group();var c2=mk(box(1.0,0.28,2.9),30);c2.position.y=1.2;bench.add(c2);var b2=mk(box(0.25,1.05,2.9),30);b2.position.set(-0.55,1.85,0);b2.rotation.z=0.25;bench.add(b2);
  add(bench,-1.75,0,0,new THREE.Vector3(-0.4,4.9,0));anchors.push({obj:bench,at:new THREE.Vector3(0,1.6,0.9),t:'5-SEAT CABIN',s:'heated · flat rear floor'});
  var dash=mk(box(0.55,0.4,4.1),30);add(dash,2.05,2.1,0,new THREE.Vector3(1.4,3.6,0));
  var sw=new THREE.Group();var tor=new THREE.TorusGeometry(0.3,0.04,8,28);tor.rotateY(Math.PI/2);var tw=mk(tor,40);tw.rotation.z=0.45;sw.add(tw);
  sw.add(mk(strutGeom(new THREE.Vector3(0,0,0),new THREE.Vector3(0.5,0.15,0),0.04),40));add(sw,1.55,2.05,-0.95,new THREE.Vector3(1.0,4.2,-0.4));anim.wheel=tw;
  var sc={c:document.createElement('canvas')};sc.c.width=512;sc.c.height=336;sc.ctx=sc.c.getContext('2d');sc.tex=new THREE.CanvasTexture(sc.c);sc.tex.colorSpace=THREE.SRGBColorSpace;
  var scr=new THREE.Group();var sp=new THREE.Mesh(new THREE.PlaneGeometry(0.78,0.52),new THREE.MeshBasicMaterial({map:sc.tex,side:THREE.DoubleSide,toneMapped:false}));sp.rotation.y=-Math.PI/2;scr.add(sp);
  scr.add(edges(new THREE.BoxGeometry(0.02,0.54,0.8)));scr.rotation.z=-0.18;add(scr,1.78,2.5,0,new THREE.Vector3(1.6,4.7,0));anim.screen=sc;drawScreen(sc,0,0.8,0);
  anchors.push({obj:scr,at:new THREE.Vector3(0,0.28,0),t:'17in CENTER DISPLAY',s:'live: speed · charge · nav'});
  // ---- lights (flush strips that follow the surface), mirrors, charge port
  function strip(pts,mat,r){var g=new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),48,r||0.045,6,false);var o=new THREE.Group();o.add(new THREE.Mesh(g,mat));return o;}
  [-1,1].forEach(function(sd){var P=[];for(var i=0;i<=12;i++){var x=5.05+0.95*i/12;P.push(new THREE.Vector3(x,cBelt(x)-0.16-0.12*i/12,sd*(cW(x)*0.97)));}
    var hl=strip(P,lightW,0.05);add(hl,0,0,0,new THREE.Vector3(2.3,0.5,sd*0.7));
    var mr=mk(new THREE.BoxGeometry(0.34,0.17,0.44),30);mr.rotation.y=sd*-0.2;add(mr,2.05,cBelt(2.05)+0.12,sd*(cW(2.05)+0.18),new THREE.Vector3(0.2,0.6,sd*1.6));});
  anchors.push({obj:parts[parts.length-2].obj,at:new THREE.Vector3(5.6,cBelt(5.6)-0.2,cW(5.6)),t:'MATRIX LED HEADLAMP',s:'adaptive high beam'});
  var TP=[],xb=-CHL+0.02;for(var i=0;i<=8;i++){var x=-5.3-(i/8)*(5.3+xb)*-1;x=-5.3+(xb+5.3)*i/8;TP.push(new THREE.Vector3(x,cBelt(x)-0.14,-(cW(x)*0.98)));}
  for(var j=1;j<=10;j++){var z=-cW(xb)*0.98+(2*cW(xb)*0.98)*j/10;TP.push(new THREE.Vector3(xb-0.01,cBelt(xb)-0.14,z));}
  for(i=7;i>=0;i--){var x2=-5.3+(xb+5.3)*i/8;TP.push(new THREE.Vector3(x2,cBelt(x2)-0.14,cW(x2)*0.98));}
  var tl=strip(TP,lightR,0.045);add(tl,0,0,0,new THREE.Vector3(-2.4,0.6,0));anchors.push({obj:tl,at:new THREE.Vector3(xb,cBelt(xb)-0.14,0.6),t:'FULL-WIDTH LIGHT BAR',s:'sequential · 2,000 LEDs'});
  var cp=mk(box(0.3,0.25,0.04),30,M.accent?new THREE.MeshBasicMaterial({color:0x7fd8ff}):null);add(cp,-5.05,2.1,-cW(-5.05)-0.01,new THREE.Vector3(-0.6,0.3,-1.5));
  return {root:root,parts:parts,anim:anim,anchors:anchors,bodyMesh:bm,glassMesh:gm};}

function animateCar(car,t,drive){var a=car.anim,sp=drive===false?0:1;car.wt=(car.wt||0)+(t-(car.lt||t))*sp;car.lt=t;var wt=car.wt;
  a.spin.forEach(function(s){s.o.rotation.z=-wt*s.w;});var st=Math.sin(t*0.4)*0.3;a.steer.forEach(function(s){s.o.rotation.y=st;});if(a.wheel)a.wheel.rotation.x=-st*2.2;
  a.rotors.forEach(function(r){r.o.rotation.z=wt*r.w;});a.springs.forEach(function(s){s.o.scale.y=1+0.07*Math.sin(t*2.2+s.i*1.3)*sp;});
  var ch=(t*0.09)%1.15,c=clamp(ch,0,1);car.charge=0.12+0.88*c;a.cells.forEach(function(cl){var lit=clamp(c*8-cl.i,0,1);cl.m.opacity=0.1+0.55*lit*(ch>1?(1.15-ch)/0.15:1);});
  if(a.screen&&(!car.ls||t-car.ls>0.15)){car.ls=t;drawScreen(a.screen,t,car.charge,sp?62+9*Math.sin(t*0.3):0);}}
