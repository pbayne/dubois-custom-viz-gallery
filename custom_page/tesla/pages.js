/* ===== Gallery V-g pages: EV schematics (reuses warship/kit.js + warship/pages.js helpers) ===== */
var CYAN=0x7fd8ff,AMBER=0xffc46b;
function carLinesPlanSegs(){var seg=[],i,xs=[];for(i=0;i<=16;i++)xs.push(-CHL+0.05+(2*CHL-0.1)*i/16);
  xs.forEach(function(x){var lo=lowerSection(x,10),side=x>=0?-1:1;addPoly(seg,lo.map(function(p){return [0,p[1],side*p[0]];}));
    var u=cu(x);if(u>GU0+0.01&&u<GU1-0.01)addPoly(seg,glassSection(x,10).map(function(p){return [0,p[1],side*p[0]];}));});
  [0.86,1.6,2.4,3.2].forEach(function(y){seg.push(0,y,-2.3,0,y,2.3);});seg.push(0,0,0,0,3.9,0, 0,0,-2.3,0,0,2.3);return seg;}
function streamlines(n){var lines=[];for(var k=0;k<n;k++){var z=-1.6+3.2*k/(n-1),pts=[];for(var i=0;i<=120;i++){var x=7.2-14.4*i/120;
    var top=(Math.abs(x)<CHL?cTop(x)*(1-0.12*Math.pow(Math.abs(z)/1.8,2)):1.2)+0.28+0.12*Math.abs(z);var lead=x>CHL?0.3*Math.exp(-(x-CHL)*1.2):0;
    if(x<-CHL)top=cTop(-CHL)+0.3-(-CHL-x)*0.25;pts.push(new THREE.Vector3(x,top+lead,z));}lines.push(new THREE.CatmullRomCurve3(pts));}return lines;}

function CarBlueprintPage(){var mount=R.useRef(null);var s=R.useState(true),labels=s[0],setLabels=s[1];var s2=R.useState(0),replay=s2[0],setReplay=s2[1];var s3=R.useState(true),aero=s3[0],setAero=s3[1];
  var fl=R.useRef({});fl.current.labels=labels;fl.current.aero=aero;
  useThree(mount,function(host){var H=600,k=makeRenderer(host,H),r=k.r,W=k.W;var scene=new THREE.Scene();
    var cam=new THREE.PerspectiveCamera(30,W/H,0.1,200);var tg=new THREE.Vector3(0,1.5,0);var st={yaw:0.75,pitch:0.3,dist:19*k.fit,user:0};orbit(r.domElement,st);
    k.onResize(function(w,h){cam.aspect=w/h;cam.updateProjectionMatrix();st.dist=19*k.fit;W=w;});
    var car=buildCar({fill:ghostFill(0x0a2c55,0.5),line:lineMat(CYAN,0.9),accent:lineMat(0xff5a36,1),rubber:ghostFill(0x041428,0.75)});scene.add(car.root);
    var grid=new THREE.GridHelper(40,80,0x2a6fae,0x153d66);grid.material.transparent=true;grid.material.opacity=0.45;scene.add(grid);
    var ring=new THREE.Mesh(new THREE.RingGeometry(8.2,8.26,128),new THREE.MeshBasicMaterial({color:CYAN,transparent:true,opacity:0.35,side:THREE.DoubleSide}));ring.rotation.x=-Math.PI/2;ring.position.y=0.01;scene.add(ring);
    var dm=lineMat(AMBER,0.85),zf=cW(0)+0.9;
    scene.add(new THREE.LineSegments(segGeom([-CHL,0.02,zf,CHL,0.02,zf, -CHL,0.02,zf-0.3,-CHL,0.02,zf+0.3, CHL,0.02,zf-0.3,CHL,0.02,zf+0.3,
      AXR,0.02,-zf,AXF,0.02,-zf, AXR,0.02,-zf-0.3,AXR,0.02,-zf+0.3, AXF,0.02,-zf-0.3,AXF,0.02,-zf+0.3]),dm));
    // aero: particles streaming over the body along streamlines
    var SL=streamlines(9),NP=36,pp=new Float32Array(SL.length*NP*3),pg=new THREE.BufferGeometry();pg.setAttribute('position',new THREE.BufferAttribute(pp,3));
    var pts=new THREE.Points(pg,new THREE.PointsMaterial({color:0xbff0ff,size:0.07,transparent:true,opacity:0.9,depthWrite:false}));scene.add(pts);
    var trails=new THREE.Group();SL.forEach(function(c){var l=new THREE.Line(new THREE.BufferGeometry().setFromPoints(c.getPoints(90)),lineMat(CYAN,0.12));trails.add(l);});scene.add(trails);
    var scan=new THREE.Mesh(new THREE.PlaneGeometry(4.6,4.2),new THREE.MeshBasicMaterial({color:CYAN,transparent:true,opacity:0.07,side:THREE.DoubleSide,depthWrite:false}));scan.rotation.y=Math.PI/2;
    scan.add(new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.PlaneGeometry(4.6,4.2)),lineMat(CYAN,0.6)));scene.add(scan);
    var lab=overlayLabels(host,car,cam,k,'rgba(127,216,255,0.85)');
    var tags=[el('div','position:absolute;font:600 11px '+MONO+';color:#ffc46b;letter-spacing:0.12em;pointer-events:none','LOA '+CAR.loa),el('div','position:absolute;font:600 11px '+MONO+';color:#ffc46b;letter-spacing:0.12em;pointer-events:none','WHEELBASE 2.96 m')];tags.forEach(function(d){host.appendChild(d);});
    var t0=performance.now(),raf,alive=true,v=new THREE.Vector3();
    function frame(now){if(!alive)return;raf=requestAnimationFrame(frame);var t=(now-t0)/1000;if(now-st.user>2500)st.yaw=0.75+0.6*Math.sin(t*0.12);placeCam(cam,st,tg);
      var total=drawOn(car,t,0.2,0.035,0.8);animateCar(car,t,true);
      var on=fl.current.aero&&t>total;pts.visible=trails.visible=on;if(on){var q=0;SL.forEach(function(c,ci){for(var j=0;j<NP;j++){var u=((t*0.16+j/NP+ci*0.037)%1);var P=c.getPointAt(u);pp[q++]=P.x;pp[q++]=P.y;pp[q++]=P.z;}});pg.attributes.position.needsUpdate=true;}
      scan.position.set(-CHL+((t*0.14)%1)*2*CHL,1.9,0);scan.visible=t>0.4&&!on;
      lab.update(fl.current.labels?clamp((t-total+0.5)/2.5,0,1.01):0);
      [[-2.2,0.02,zf+0.35],[(AXF+AXR)/2,0.02,-zf-0.35]].forEach(function(p,i){v.set(p[0],p[1],p[2]).project(cam);var d=tags[i];d.style.left=((v.x+1)/2*k.W-50)+'px';d.style.top=((1-v.y)/2*H-8)+'px';d.style.opacity=t>2.5&&v.z<1?1:0;});
      r.render(scene,cam);}
    raf=requestAnimationFrame(frame);
    return {dispose:function(){alive=false;k.stop();cancelAnimationFrame(raf);lab.remove();tags.forEach(function(d){d.remove();});r.dispose();r.domElement.remove();}};},[replay]);
  return R.createElement('div',null,
    R.createElement(Header,{tag:'V-g',sheet:'SHEET 1 OF 3',title:'EV Schematics — Blueprint',sub:'A fastback electric sedan lofted from 170 cross-sections (superellipse body + glass canopy) drafts itself, then the skateboard drops in: pack, two drive units, corners, wheels, cabin and live center display. Once assembled, airflow streams over the roofline. Drag to orbit · scroll to zoom.'}),
    R.createElement('div',{style:{position:'relative',borderRadius:12,overflow:'hidden',border:'1px solid #1d4d80',background:BLUEPRINT_BG}},
      R.createElement('div',{style:{position:'absolute',inset:0,backgroundImage:GRID_BG,backgroundSize:'80px 80px,80px 80px,16px 16px,16px 16px',pointerEvents:'none'}}),
      R.createElement('div',{ref:mount,style:{position:'relative',width:'100%',height:600}}),
      R.createElement(TitleBlock,{spec:CAR,sheet:'1/3',view:'ISOMETRIC · GENERAL ARRANGEMENT'}),
      R.createElement('div',{style:{position:'absolute',left:16,top:14,display:'flex',gap:8}},
        chip('↻ REDRAW',false,function(){setReplay(replay+1);}),chip('CALLOUTS',labels,function(){setLabels(!labels);}),chip('AIRFLOW',aero,function(){setAero(!aero);}))));}

function CarExplodedPage(){var mount=R.useRef(null);var s=R.useState(0.6),ex=s[0],setEx=s[1];var s2=R.useState(true),breathe=s2[0],setBreathe=s2[1];var s3=R.useState(false),xray=s3[0],setXray=s3[1];var s4=R.useState(true),drive=s4[0],setDrive=s4[1];
  var ctl=R.useRef({});ctl.current.ex=ex;ctl.current.breathe=breathe;ctl.current.xray=xray;ctl.current.drive=drive;
  useThree(mount,function(host){var H=600,k=makeRenderer(host,H),r=k.r,W=k.W;r.toneMapping=THREE.ACESFilmicToneMapping;r.outputColorSpace=THREE.SRGBColorSpace;
    var scene=new THREE.Scene();var cam=new THREE.PerspectiveCamera(30,W/H,0.1,200);var tg=new THREE.Vector3(0,2.0,0);var st={yaw:-0.8,pitch:0.4,dist:30*k.fit,user:0};orbit(r.domElement,st);
    k.onResize(function(w,h){cam.aspect=w/h;cam.updateProjectionMatrix();st.dist=30*k.fit;W=w;});
    // procedural studio environment for reflections
    var pm=new THREE.PMREMGenerator(r),es=new THREE.Scene();es.background=new THREE.Color(0x0d2440);
    [[0,8,0,14,0.4,6,0xffffff,3],[9,3,0,0.3,5,9,0xbfe0ff,1.5],[-9,3,0,0.3,5,9,0xffd9b0,1.2]].forEach(function(b){var m=new THREE.Mesh(new THREE.BoxGeometry(b[3],b[4],b[5]),new THREE.MeshBasicMaterial({color:new THREE.Color(b[6]).multiplyScalar(b[7])}));m.position.set(b[0],b[1],b[2]);es.add(m);});
    scene.environment=pm.fromScene(es,0.04).texture;
    scene.add(new THREE.HemisphereLight(0xcfe8ff,0x0b1d33,0.6));var sun=new THREE.DirectionalLight(0xffffff,1.5);sun.position.set(6,10,8);scene.add(sun);
    var paint=new THREE.MeshPhysicalMaterial({color:0xb3121b,metalness:0.6,roughness:0.32,clearcoat:1,clearcoatRoughness:0.06,transparent:true,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:1,side:THREE.DoubleSide});
    var glass=new THREE.MeshPhysicalMaterial({color:0x0a0f16,metalness:0.2,roughness:0.05,transparent:true,opacity:0.72,side:THREE.DoubleSide,depthWrite:false});
    var alu=new THREE.MeshStandardMaterial({color:0x9aa7b3,metalness:0.85,roughness:0.3});var rub=new THREE.MeshStandardMaterial({color:0x15181c,roughness:0.85});
    var car=buildCar({fill:alu,paint:paint,glass:glass,rubber:rub,line:lineMat(0xd8f1ff,0.22),accent:lineMat(0x7fd8ff,0.9),red:new THREE.MeshStandardMaterial({color:0xd62828,roughness:0.4})});scene.add(car.root);
    var floor=new THREE.Mesh(new THREE.CircleGeometry(16,64),new THREE.MeshStandardMaterial({color:0x0b1d33,roughness:0.55,metalness:0.2}));floor.rotation.x=-Math.PI/2;floor.position.y=-0.005;scene.add(floor);
    var grid=new THREE.GridHelper(32,64,0x2a6fae,0x163d63);grid.material.transparent=true;grid.material.opacity=0.3;grid.position.y=0.002;scene.add(grid);
    var tethers=new THREE.LineSegments(new THREE.BufferGeometry(),lineMat(AMBER,0.55));tethers.geometry.setAttribute('position',new THREE.Float32BufferAttribute(new Float32Array(car.parts.length*6),3));scene.add(tethers);
    var lab=overlayLabels(host,car,cam,k,'rgba(255,196,107,0.9)');
    var t0=performance.now(),raf,alive=true,cur=ctl.current.ex;
    function frame(now){if(!alive)return;raf=requestAnimationFrame(frame);var t=(now-t0)/1000;if(now-st.user>2500)st.yaw+=0.0014;placeCam(cam,st,tg);
      var target=ctl.current.breathe?(0.5+0.5*Math.sin(t*0.42-1.4)):ctl.current.ex;cur+=(target-cur)*0.06;var arr=tethers.geometry.attributes.position.array;
      car.parts.forEach(function(p,i){var e=ease(clamp(cur*1.15-(p.order/car.parts.length)*0.15,0,1));p.obj.position.copy(p.home).addScaledVector(p.ex,e*p.drop*0.8);
        arr.set([p.home.x,p.home.y,p.home.z,p.obj.position.x,p.obj.position.y,p.obj.position.z],i*6);});
      tethers.geometry.attributes.position.needsUpdate=true;tethers.visible=cur>0.05;
      var xr=ctl.current.xray;paint.opacity=xr?0.16:1;paint.depthWrite=!xr;glass.opacity=xr?0.12:0.72;
      animateCar(car,t,ctl.current.drive);lab.update(cur>0.35?1.01:0);r.render(scene,cam);}
    raf=requestAnimationFrame(frame);
    return {dispose:function(){alive=false;k.stop();cancelAnimationFrame(raf);lab.remove();pm.dispose();r.dispose();r.domElement.remove();}};},[]);
  return R.createElement('div',null,
    R.createElement(Header,{tag:'V-g',sheet:'SHEET 2 OF 3',title:'Exploded Assembly — Skateboard Platform',sub:'Clear-coated PBR body over the full EV stack. Body and glass lift off, the 16-module pack drops below the floor and charges cell row by cell row, drive-unit rotors spin, coilovers compress, the front corners steer and the center display runs live.'}),
    R.createElement('div',{style:{position:'relative',borderRadius:12,overflow:'hidden',border:'1px solid #1d4d80',background:'radial-gradient(ellipse at 50% 35%, #14385f 0%, #071a30 60%, #030b16 100%)'}},
      R.createElement('div',{ref:mount,style:{position:'relative',width:'100%',height:600}}),
      R.createElement(TitleBlock,{spec:CAR,sheet:'2/3',view:'EXPLODED · ASSEMBLY SEQUENCE'}),
      R.createElement('div',{style:{position:'absolute',left:16,top:14,display:'flex',gap:8,alignItems:'center',flexWrap:'wrap'}},
        chip('BREATHE',breathe,function(){setBreathe(!breathe);},'#ffc46b'),chip('X-RAY',xray,function(){setXray(!xray);},'#ffc46b'),chip('DRIVE',drive,function(){setDrive(!drive);},'#ffc46b'),
        R.createElement('label',{style:{display:'flex',gap:8,alignItems:'center',font:'600 11px '+MONO,color:'#8fb8d6',letterSpacing:'0.08em',background:'rgba(4,19,38,0.6)',padding:'5px 10px',borderRadius:6,border:'1px solid rgba(127,216,255,0.35)'}},'EXPLODE',
          R.createElement('input',{type:'range',min:0,max:100,value:Math.round(ex*100),onChange:function(e){setBreathe(false);setEx(+e.target.value/100);},style:{width:150,accentColor:'#ffc46b'}})))));}

function CarLinesPage(){var mount=R.useRef(null);var s=R.useState(true),sweep=s[0],setSweep=s[1];var fl=R.useRef({});fl.current.sweep=sweep;
  useThree(mount,function(host){var H=640,k=makeRenderer(host,H),r=k.r,W=k.W;r.autoClear=false;r.domElement.style.cursor='default';
    var cyan=lineMat(CYAN,0.85),amber=lineMat(AMBER,0.9);
    function view(){var sc=new THREE.Scene();var car=buildCar({fill:ghostFill(0x061e3d,1),line:cyan,accent:lineMat(0xff5a36,1),rubber:ghostFill(0x061e3d,1)});sc.add(car.root);return {sc:sc,car:car};}
    var A=view(),B=view(),bp=new THREE.Scene();bp.add(new THREE.LineSegments(segGeom(carLinesPlanSegs()),cyan));
    var tk=[];for(var i=0;i<=20;i++){var x=-CHL+2*CHL*i/20;tk.push(x,-0.15,0,x,-0.3-(i%5===0?0.12:0),0);}tk.push(-CHL,-0.2,0,CHL,-0.2,0);[AXF,AXR].forEach(function(a){tk.push(a,-0.1,0,a,3.9,0);});A.sc.add(new THREE.LineSegments(segGeom(tk),amber));
    A.sc.add(new THREE.LineSegments(segGeom([-7,0,0,7,0,0]),lineMat(0x2a6fae,0.9)));
    var sweepA=new THREE.Mesh(new THREE.PlaneGeometry(0.04,4.4),new THREE.MeshBasicMaterial({color:CYAN,transparent:true,opacity:0.8}));A.sc.add(sweepA);
    var sweepB=new THREE.Mesh(new THREE.PlaneGeometry(0.04,4.6),new THREE.MeshBasicMaterial({color:CYAN,transparent:true,opacity:0.8}));sweepB.rotation.x=-Math.PI/2;B.sc.add(sweepB);
    var hotM=new THREE.MeshBasicMaterial({color:AMBER,depthTest:false,transparent:true,opacity:0.95}),hot=new THREE.Group();bp.add(hot);
    function ortho(w,h){return new THREE.OrthographicCamera(-w/2,w/2,h/2,-h/2,-100,100);}
    function setO(c,w,h){c.left=-w/2;c.right=w/2;c.top=h/2;c.bottom=-h/2;c.updateProjectionMatrix();}
    var LW,RW,camA=ortho(15,10),camB=ortho(15,10),camC=ortho(5,5),tags=null;
    camA.position.set(0,1.75,50);camA.lookAt(0,1.75,0);camB.position.set(0,50,0);camB.up.set(0,0,-1);camB.lookAt(0,0,0);camC.position.set(50,1.85,0);camC.lookAt(0,1.85,0);
    function layout(w){W=w;LW=W*0.68;RW=W-LW;var vw=Math.max(15.0,6.6*LW/(H*0.5));setO(camA,vw,vw*(H*0.5)/LW);setO(camB,vw,vw*(H*0.5)/LW);
      var cw=5.4,ch=5.4*H/RW;if(ch<4.6){ch=4.6;cw=4.6*RW/H;}setO(camC,cw,ch);if(tags)tags[2].style.left=(LW+14)+'px';}
    layout(W);k.onResize(function(w){layout(w);});
    tags=[['PROFILE · SIDE ELEVATION',12,10],['PLAN · TOP VIEW',12,H*0.5+10],['BODY PLAN · FRONT ⟵ ⟶ REAR',LW+14,10]].map(function(q){var d=el('div','position:absolute;font:600 10.5px '+MONO+';letter-spacing:0.16em;color:#8fb8d6;pointer-events:none',q[0]);d.style.left=q[1]+'px';d.style.top=q[2]+'px';host.appendChild(d);return d;});
    var read=el('div','position:absolute;right:16px;top:'+(H-200)+'px;font:600 11px '+MONO+';color:#eaf8ff;letter-spacing:0.08em;text-align:right;pointer-events:none;line-height:1.6');host.appendChild(read);
    var t0=performance.now(),raf,alive=true;
    function frame(now){if(!alive)return;raf=requestAnimationFrame(frame);var t=(now-t0)/1000;
      [A,B].forEach(function(V,i){drawOn(V.car,t,0.1+i*0.5,0.025,0.7);animateCar(V.car,t,true);});
      var u=fl.current.sweep?0.03+0.94*(0.5-0.5*Math.cos(t*0.35)):0.45,x=-CHL+u*2*CHL;sweepA.position.set(x,1.9,1);sweepB.position.set(x,4.5,0);
      hot.children.forEach(function(c){c.geometry.dispose();});hot.clear();
      [lowerSection(x,14)].concat(cu(x)>GU0+0.01&&cu(x)<GU1-0.01?[glassSection(x,10)]:[]).forEach(function(hf){var ring=fullRing(hf).map(function(p){return new THREE.Vector3(0.05,p[1],p[0]);});
        var m=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(ring),90,0.022,5,false),hotM);m.renderOrder=5;hot.add(m);});
      read.innerHTML='STATION '+String(Math.round(u*20)).padStart(2,'0')+' / 20<br><span style="color:#8fb8d6">x = '+((x+CHL)*CU).toFixed(2)+' m from rear</span><br><span style="color:#ffc46b">WIDTH '+(cW(x)*2*CU).toFixed(2)+' m</span><br><span style="color:#ffc46b">HEIGHT '+(cTop(x)*CU).toFixed(2)+' m</span><br><span style="color:#8fb8d6">CLEARANCE '+(Math.max(0.36,cBot(x))*CU*1000/1000).toFixed(2)+' m</span>';
      r.setScissorTest(true);r.setClearColor(0x000000,0);
      [[A.sc,camA,0,H*0.5,LW,H*0.5],[B.sc,camB,0,0,LW,H*0.5],[bp,camC,LW,0,RW,H]].forEach(function(q){r.setViewport(q[2],q[3],q[4],q[5]);r.setScissor(q[2],q[3],q[4],q[5]);r.clear();r.render(q[0],q[1]);});r.setScissorTest(false);}
    raf=requestAnimationFrame(frame);
    return {dispose:function(){alive=false;k.stop();cancelAnimationFrame(raf);tags.concat([read]).forEach(function(d){d.remove();});r.dispose();r.domElement.remove();}};},[]);
  return R.createElement('div',null,
    R.createElement(Header,{tag:'V-g',sheet:'SHEET 3 OF 3',title:'Body Lines — Three-View Drawing',sub:'Side elevation, plan and body plan in one WebGL canvas via three orthographic viewports. A scanner walks nose to tail; the body plan traces the live body and glass section with width, height and ground clearance read out.'}),
    R.createElement('div',{style:{position:'relative',borderRadius:12,overflow:'hidden',border:'1px solid #1d4d80',background:BLUEPRINT_BG}},
      R.createElement('div',{style:{position:'absolute',inset:0,backgroundImage:GRID_BG,backgroundSize:'80px 80px,80px 80px,16px 16px,16px 16px',pointerEvents:'none'}}),
      R.createElement('div',{style:{position:'absolute',left:'68%',top:0,bottom:0,borderLeft:'1px solid rgba(127,216,255,0.4)',pointerEvents:'none'}}),
      R.createElement('div',{style:{position:'absolute',left:0,width:'68%',top:320,borderTop:'1px solid rgba(127,216,255,0.4)',pointerEvents:'none'}}),
      R.createElement('div',{ref:mount,style:{position:'relative',width:'100%',height:640}}),
      R.createElement(TitleBlock,{spec:CAR,sheet:'3/3',view:'BODY LINES · ORTHOGRAPHIC'}),
      R.createElement('div',{style:{position:'absolute',right:16,top:44,display:'flex',gap:8}},chip('SCANNER',sweep,function(){setSweep(!sweep);}))));}
