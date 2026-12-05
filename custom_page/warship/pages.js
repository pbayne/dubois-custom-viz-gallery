/* ===== Page 1: Blueprint — animated draw-on + callouts + title block ===== */
function useThree(mountRef,setup,deps){R.useEffect(function(){var host=mountRef.current;if(!host)return;var api=setup(host);return function(){if(api&&api.dispose)api.dispose();};},deps||[]);}
function makeRenderer(host,H){var W=host.clientWidth||1100;var r=new THREE.WebGLRenderer({antialias:true,alpha:true});r.setPixelRatio(Math.min(2,window.devicePixelRatio||1));r.setSize(W,H);
  r.domElement.style.display='block';r.domElement.style.cursor='grab';host.appendChild(r.domElement);
  var k={r:r,W:W,H:H,fit:Math.max(1,2.0/(W/H)),cbs:[]};
  k.ro=new ResizeObserver(function(){var w=host.clientWidth;if(!w||Math.abs(w-k.W)<2)return;k.W=w;k.fit=Math.max(1,2.0/(w/k.H));r.setSize(w,k.H);k.cbs.forEach(function(f){f(w,k.H);});});k.ro.observe(host);
  k.onResize=function(f){k.cbs.push(f);};k.stop=function(){k.ro.disconnect();};return k;}
function lineMat(c,o){return new THREE.LineBasicMaterial({color:c,transparent:true,opacity:o==null?0.9:o,depthWrite:false});}
function ghostFill(c,o){return new THREE.MeshBasicMaterial({color:c,transparent:true,opacity:o,depthWrite:true,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:1,side:THREE.DoubleSide});}

function overlayLabels(host,ship,cam,K,color){var svgNS='http://www.w3.org/2000/svg';
  var svg=document.createElementNS(svgNS,'svg');svg.setAttribute('width','100%');svg.setAttribute('height',K.H);svg.style.cssText='position:absolute;left:0;top:0;pointer-events:none;overflow:visible';host.appendChild(svg);
  var items=ship.anchors.map(function(a,i){var g=document.createElementNS(svgNS,'g');var ln=document.createElementNS(svgNS,'polyline');ln.setAttribute('fill','none');ln.setAttribute('stroke',color);ln.setAttribute('stroke-width','1');ln.setAttribute('stroke-dasharray','3 3');
    var dot=document.createElementNS(svgNS,'circle');dot.setAttribute('r','3');dot.setAttribute('fill','none');dot.setAttribute('stroke',color);g.appendChild(ln);g.appendChild(dot);svg.appendChild(g);
    var tag=el('div','position:absolute;pointer-events:none;font:600 10.5px '+MONO+';letter-spacing:0.1em;color:#eaf8ff;white-space:nowrap;padding:3px 7px;border:1px solid '+color+';background:rgba(3,18,38,0.78);border-radius:3px;transition:opacity .4s');
    tag.innerHTML='<div>'+a.t+'</div><div style="font-weight:400;color:#8fb8d6;letter-spacing:0.02em;font-size:10px">'+a.s+'</div>';host.appendChild(tag);return {a:a,g:g,ln:ln,dot:dot,tag:tag,i:i};});
  var v=new THREE.Vector3();
  return {update:function(show){var W=K.W,H=K.H;var L=[];items.forEach(function(it){v.copy(it.a.at);it.a.obj.localToWorld(v);v.project(cam);
      var x=(v.x+1)/2*W,y=(1-v.y)/2*H;it.x=x;it.y=y;it.vis=show>it.i/items.length&&v.z<1&&it.a.obj.visible&&(W>=1000||it.i%2===0);
      L.push(it);});items.forEach(function(it){if(!it.vis){it.g.style.opacity=0;it.tag.style.opacity=0;}});L=L.filter(function(it){return it.vis;});var xs=L.map(function(it){return it.x;}).sort(function(a,b){return a-b;}),med=xs[Math.floor(xs.length/2)]||W/2;
    L.forEach(function(it){it.right=it.x>=med;it.lx=it.right?Math.max(it.x+50,W*0.66):Math.min(it.x-50,W*0.34);it.ly=it.y-30;});
    [true,false].forEach(function(side){var col=L.filter(function(it){return it.right===side;}).sort(function(a,b){return a.ly-b.ly;});
      for(var pass=0;pass<4;pass++){for(var k=1;k<col.length;k++)if(col[k].ly-col[k-1].ly<42)col[k].ly=col[k-1].ly+42;
        var over=col.length?col[col.length-1].ly-(H-90):0;if(over>0)col.forEach(function(c){c.ly-=over;});
        if(col.length&&col[0].ly<60){var d=60-col[0].ly;col.forEach(function(c){c.ly+=d;});}}});
    L.forEach(function(it){var lx=it.lx,ly=it.ly,x=it.x,y=it.y,right=it.right;
      it.ln.setAttribute('points',x+','+y+' '+lx+','+ly+' '+(lx+(right?14:-14))+','+ly);it.dot.setAttribute('cx',x);it.dot.setAttribute('cy',y);
      it.g.style.opacity=it.vis?1:0;it.tag.style.opacity=it.vis?1:0;
      var tw=it.tag.offsetWidth,left=right?Math.min(lx+16,W-tw-8):Math.max(8,lx-16-tw);it.tag.style.left=left+'px';it.tag.style.top=(ly-14)+'px';});},
    remove:function(){svg.remove();items.forEach(function(it){it.tag.remove();});}};}

function BlueprintPage(){var mount=R.useRef(null);var s=R.useState(true),labels=s[0],setLabels=s[1];var s2=R.useState(0),replay=s2[0],setReplay=s2[1];var s3=R.useState(true),auto=s3[0],setAuto=s3[1];
  var flags=R.useRef({labels:true,auto:true});flags.current.labels=labels;flags.current.auto=auto;
  useThree(mount,function(host){var H=600,k=makeRenderer(host,H),r=k.r,W=k.W;var scene=new THREE.Scene();
    var cam=new THREE.PerspectiveCamera(30,W/H,0.1,300);var tg=new THREE.Vector3(0,0.9,0);var st={yaw:0.5,pitch:0.34,dist:33*k.fit,user:0};orbit(r.domElement,st);k.onResize(function(w,h){cam.aspect=w/h;cam.updateProjectionMatrix();st.dist=33*k.fit;W=w;});
    var cyan=lineMat(0x7fd8ff,0.92),fill=ghostFill(0x0a2c55,0.55);
    var ship=buildShip({fill:fill,line:cyan,accent:lineMat(0xff5a36,1)});scene.add(ship.root);
    // drafting-table grid + ghost reflection plane
    var grid=new THREE.GridHelper(80,80,0x2a6fae,0x153d66);grid.position.y=-1.4;grid.material.transparent=true;grid.material.opacity=0.45;scene.add(grid);
    var ring=new THREE.Mesh(new THREE.RingGeometry(15.5,15.6,128),new THREE.MeshBasicMaterial({color:0x7fd8ff,transparent:true,opacity:0.35,side:THREE.DoubleSide}));ring.rotation.x=-Math.PI/2;ring.position.y=-1.39;scene.add(ring);
    for(var i=0;i<72;i++){var tl=i%6===0?0.8:0.3,a=i/72*Math.PI*2;var tick=new THREE.Line(segGeom([Math.cos(a)*15.6,-1.39,Math.sin(a)*15.6,Math.cos(a)*(15.6+tl),-1.39,Math.sin(a)*(15.6+tl)]),lineMat(0x7fd8ff,0.5));scene.add(tick);}
    // dimension lines (LOA / beam) drawn on the grid
    var dim=new THREE.Group();scene.add(dim);var dm=lineMat(0xffc46b,0.85);
    dim.add(new THREE.LineSegments(segGeom([-HL,-1.38,3.2,HL,-1.38,3.2, -HL,-1.38,2.6,-HL,-1.38,3.5, HL,-1.38,2.6,HL,-1.38,3.5]),dm));
    dim.add(new THREE.LineSegments(segGeom([-14.6,-1.38,-1.65,-14.6,-1.38,1.65, -15.0,-1.38,-1.65,-14.2,-1.38,-1.65, -15.0,-1.38,1.65,-14.2,-1.38,1.65]),dm));
    // scan plane sweeping the hull
    var scan=new THREE.Mesh(new THREE.PlaneGeometry(4.2,3.6),new THREE.MeshBasicMaterial({color:0x7fd8ff,transparent:true,opacity:0.08,side:THREE.DoubleSide,depthWrite:false}));scan.rotation.y=Math.PI/2;scene.add(scan);
    var scanEdge=new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.PlaneGeometry(4.2,3.6)),lineMat(0x7fd8ff,0.7));scan.add(scanEdge);
    var lab=overlayLabels(host,ship,cam,k,'rgba(127,216,255,0.85)');
    var dimTags=[el('div','position:absolute;font:600 11px '+MONO+';color:#ffc46b;letter-spacing:0.12em;pointer-events:none','LOA '+SHIP.loa),el('div','position:absolute;font:600 11px '+MONO+';color:#ffc46b;letter-spacing:0.12em;pointer-events:none','BEAM '+SHIP.beam)];dimTags.forEach(function(d){host.appendChild(d);});
    var t0=performance.now(),raf,alive=true,v=new THREE.Vector3(),total=0,lastReplay=-1;
    function frame(now){if(!alive)return;raf=requestAnimationFrame(frame);var t=(now-t0)/1000;
      if(flags.current.auto&&now-st.user>2500)st.yaw=0.5+0.55*Math.sin(t*0.12);placeCam(cam,st,tg);
      total=drawOn(ship,t,0.2,0.045,0.9);animateShip(ship,t);
      var sx=-HL+((t*0.18)%1)*2*HL;scan.position.set(sx,0.1,0);scan.visible=t>0.4;
      var lb=flags.current.labels?clamp((t-total+0.5)/2.5,0,1.01):0;lab.update(lb);
      [[0,-1.38,3.4],[-14.9,-1.38,0]].forEach(function(p,i){v.set(p[0],p[1],p[2]).project(cam);var d=dimTags[i];d.style.left=((v.x+1)/2*W-40)+'px';d.style.top=((1-v.y)/2*H-8)+'px';d.style.opacity=t>2.5?1:0;});
      r.render(scene,cam);}
    raf=requestAnimationFrame(frame);
    return {dispose:function(){alive=false;k.stop();cancelAnimationFrame(raf);lab.remove();dimTags.forEach(function(d){d.remove();});r.dispose();r.domElement.remove();}};},[replay]);
  return R.createElement('div',null,
    R.createElement(Header,{sheet:'SHEET 1 OF 3',title:'Warship Schematics — Blueprint',sub:'A procedurally lofted fast-battleship hull (21 stations, 5 waterlines, sheer + keel) drafts itself line by line, then every assembly drops in from its deck station. Turrets train, guns elevate, radars sweep, screws turn. Drag to orbit · scroll to zoom.'}),
    R.createElement('div',{style:{position:'relative',borderRadius:12,overflow:'hidden',border:'1px solid #1d4d80',background:BLUEPRINT_BG}},
      R.createElement('div',{style:{position:'absolute',inset:0,backgroundImage:GRID_BG,backgroundSize:'80px 80px,80px 80px,16px 16px,16px 16px',pointerEvents:'none'}}),
      R.createElement('div',{ref:mount,style:{position:'relative',width:'100%',height:600}}),
      R.createElement(TitleBlock,{sheet:'1/3',view:'ISOMETRIC · GENERAL ARRANGEMENT'}),
      R.createElement('div',{style:{position:'absolute',left:16,top:14,display:'flex',gap:8}},
        chip('↻ REDRAW',false,function(){setReplay(replay+1);}),chip('CALLOUTS',labels,function(){setLabels(!labels);}),chip('AUTO-ORBIT',auto,function(){setAuto(!auto);}))));}

function TitleBlock(p){var S=p.spec||SHIP;var cell=function(k,v,grow){return R.createElement('div',{style:{padding:'5px 9px',borderLeft:'1px solid rgba(127,216,255,0.4)',minWidth:0,flexShrink:grow?1:0,overflow:'hidden',textOverflow:'ellipsis'}},
    R.createElement('div',{style:{fontSize:8.5,color:'#6f9bc0',letterSpacing:'0.16em'}},k),R.createElement('div',{style:{fontSize:11.5,color:'#eaf8ff',fontWeight:600,letterSpacing:'0.06em'}},v));};
  return R.createElement('div',{style:{position:'absolute',right:14,bottom:14,display:'flex',whiteSpace:'nowrap',maxWidth:'calc(100% - 28px)',overflow:'hidden',border:'1px solid rgba(127,216,255,0.55)',background:'rgba(3,18,38,0.82)',font:MONO,fontFamily:MONO,pointerEvents:'none'}},
    R.createElement('div',{style:{padding:'5px 11px',display:'flex',alignItems:'center',gap:8,minWidth:0,flexShrink:1,overflow:'hidden'}},R.createElement('svg',{width:18,height:19,viewBox:'0 0 24 24'},R.createElement('path',{d:DBX_LOGO_PATH,fill:'#FF3621'})),
      R.createElement('div',null,R.createElement('div',{style:{fontSize:12,color:'#eaf8ff',fontWeight:700,letterSpacing:'0.12em'}},S.name),R.createElement('div',{style:{fontSize:9,color:'#6f9bc0',letterSpacing:'0.16em'}},(S.hullLabel||'HULL ')+S.hull+' · '+(S.org||'BUREAU OF DATA SHIPS')))),
    cell('VIEW',p.view,true),cell(S.massLabel||'DISPL.',S.disp),cell('SCALE',S.scale||'1 : 350'),cell('SHEET',p.sheet));}

/* ===== Page 2: Exploded assembly — scroll the slider to pull the ship apart ===== */
function ExplodedPage(){var mount=R.useRef(null);var s=R.useState(0.55),ex=s[0],setEx=s[1];var s2=R.useState(true),breathe=s2[0],setBreathe=s2[1];var s3=R.useState(true),xray=s3[0],setXray=s3[1];
  var ctl=R.useRef({});ctl.current.ex=ex;ctl.current.breathe=breathe;ctl.current.xray=xray;
  useThree(mount,function(host){var H=600,k=makeRenderer(host,H),r=k.r,W=k.W;r.toneMapping=THREE.ACESFilmicToneMapping;r.outputColorSpace=THREE.SRGBColorSpace;
    var scene=new THREE.Scene();var cam=new THREE.PerspectiveCamera(30,W/H,0.1,300);var tg=new THREE.Vector3(0,1.6,0);var st={yaw:-0.75,pitch:0.42,dist:40*k.fit,user:0};orbit(r.domElement,st);k.onResize(function(w,h){cam.aspect=w/h;cam.updateProjectionMatrix();st.dist=40*k.fit;W=w;});
    scene.add(new THREE.HemisphereLight(0xcfe8ff,0x0b1d33,1.1));var sun=new THREE.DirectionalLight(0xffffff,1.6);sun.position.set(8,14,10);scene.add(sun);
    var fill=new THREE.MeshStandardMaterial({color:0x6f8597,metalness:0.55,roughness:0.42,transparent:true,opacity:1,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:1});
    var line=lineMat(0xbfe9ff,0.75);var ship=buildShip({fill:fill,line:line,accent:lineMat(0xff5a36,1)});scene.add(ship.root);
    // hull gets a dark red boot-top below the waterline via a clipping-free second material swap
    var hullMesh=ship.parts[0].obj.children[0];hullMesh.material=new THREE.MeshStandardMaterial({color:0x51606d,metalness:0.5,roughness:0.5,transparent:true,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:1,
      onBeforeCompile:undefined});
    var grid=new THREE.GridHelper(80,40,0x2a6fae,0x163d63);grid.position.y=-1.6;grid.material.transparent=true;grid.material.opacity=0.35;scene.add(grid);
    // tether lines from each part's home to its exploded position
    var tethers=new THREE.LineSegments(new THREE.BufferGeometry(),lineMat(0xffc46b,0.55));tethers.geometry.setAttribute('position',new THREE.Float32BufferAttribute(new Float32Array(ship.parts.length*6),3));scene.add(tethers);
    var lab=overlayLabels(host,ship,cam,k,'rgba(255,196,107,0.9)');
    var t0=performance.now(),raf,alive=true,cur=ctl.current.ex;
    function frame(now){if(!alive)return;raf=requestAnimationFrame(frame);var t=(now-t0)/1000;if(now-st.user>2500)st.yaw+=0.0013;placeCam(cam,st,tg);
      var target=ctl.current.breathe?(0.5+0.5*Math.sin(t*0.45-1.2)):ctl.current.ex;cur+= (target-cur)*0.06;
      var arr=tethers.geometry.attributes.position.array;
      ship.parts.forEach(function(p,i){var e=ease(clamp(cur*1.15-(p.order/ship.parts.length)*0.15,0,1));p.obj.position.copy(p.home).addScaledVector(p.ex,e*p.drop*1.35);
        arr.set([p.home.x,p.home.y,p.home.z,p.obj.position.x,p.obj.position.y,p.obj.position.z],i*6);});
      tethers.geometry.attributes.position.needsUpdate=true;tethers.visible=cur>0.05;
      fill.opacity=ctl.current.xray?0.35:1;hullMesh.material.opacity=ctl.current.xray?0.22:1;fill.depthWrite=hullMesh.material.depthWrite=!ctl.current.xray;
      animateShip(ship,t);lab.update(cur>0.35?1.01:0);r.render(scene,cam);}
    raf=requestAnimationFrame(frame);
    return {dispose:function(){alive=false;k.stop();cancelAnimationFrame(raf);lab.remove();r.dispose();r.domElement.remove();}};},[]);
  return R.createElement('div',null,
    R.createElement(Header,{sheet:'SHEET 2 OF 3',title:'Exploded Assembly View',sub:'The same model as live geometry: 70+ sub-assemblies lift off their deck stations along tether lines, ordered by build sequence. Toggle X-ray to see through the hull to shafts, screws and rudders.'}),
    R.createElement('div',{style:{position:'relative',borderRadius:12,overflow:'hidden',border:'1px solid #1d4d80',background:'radial-gradient(ellipse at 50% 35%, #14385f 0%, #071a30 60%, #030b16 100%)'}},
      R.createElement('div',{ref:mount,style:{position:'relative',width:'100%',height:600}}),
      R.createElement(TitleBlock,{sheet:'2/3',view:'EXPLODED · ASSEMBLY SEQUENCE'}),
      R.createElement('div',{style:{position:'absolute',left:16,top:14,display:'flex',gap:8,alignItems:'center'}},
        chip('BREATHE',breathe,function(){setBreathe(!breathe);},'#ffc46b'),chip('X-RAY',xray,function(){setXray(!xray);},'#ffc46b'),
        R.createElement('label',{style:{display:'flex',gap:8,alignItems:'center',font:'600 11px '+MONO,color:'#8fb8d6',letterSpacing:'0.08em',background:'rgba(4,19,38,0.6)',padding:'5px 10px',borderRadius:6,border:'1px solid rgba(127,216,255,0.35)'}},'EXPLODE',
          R.createElement('input',{type:'range',min:0,max:100,value:Math.round(ex*100),onChange:function(e){setBreathe(false);setEx(+e.target.value/100);},style:{width:160,accentColor:'#ffc46b'}})))));}

/* ===== Page 3: Lines plan — orthographic profile / half-breadth / body plan + sonar sweep ===== */
function LinesPage(){var mount=R.useRef(null);var s=R.useState(true),sweep=s[0],setSweep=s[1];var fl=R.useRef({});fl.current.sweep=sweep;
  useThree(mount,function(host){var H=640,k=makeRenderer(host,H),r=k.r,W=k.W;r.autoClear=false;r.domElement.style.cursor='default';
    var cyan=lineMat(0x7fd8ff,0.85),amber=lineMat(0xffc46b,0.9),red=lineMat(0xff5a36,1);
    function view(){var sc=new THREE.Scene();var ship=buildShip({fill:ghostFill(0x061e3d,1),line:cyan,accent:red});sc.add(ship.root);return {sc:sc,ship:ship};}
    var A=view(),B=view(),bp=new THREE.Scene();bp.add(new THREE.LineSegments(segGeom(bodyPlanLines()),cyan));
    var bpw=new THREE.LineSegments(segGeom([0,0,-1.9,0,0,1.9]),red);bp.add(bpw);
    // station ticks + scale bar under profile
    var tk=[];for(var i=0;i<=20;i++){var x=-HL+2*HL*i/20;tk.push(x,-1.5,0,x,-1.75-(i%5===0?0.2:0),0);}tk.push(-HL,-1.6,0,HL,-1.6,0);A.sc.add(new THREE.LineSegments(segGeom(tk),amber));
    var sweepA=new THREE.Mesh(new THREE.PlaneGeometry(0.06,7),new THREE.MeshBasicMaterial({color:0x7fd8ff,transparent:true,opacity:0.8}));A.sc.add(sweepA);
    var sweepB=new THREE.Mesh(new THREE.PlaneGeometry(0.06,5),new THREE.MeshBasicMaterial({color:0x7fd8ff,transparent:true,opacity:0.8}));sweepB.rotation.x=-Math.PI/2;B.sc.add(sweepB);
    var hot=new THREE.Mesh(new THREE.BufferGeometry(),new THREE.MeshBasicMaterial({color:0xffc46b,depthTest:false,transparent:true,opacity:0.95}));hot.renderOrder=5;bp.add(hot);
    // cameras: profile (side), plan (top), body plan (end-on)
    function ortho(w,h){return new THREE.OrthographicCamera(-w/2,w/2,h/2,-h/2,-100,100);}
    var LW,RW,camA=ortho(30,10),camB=ortho(30,10),camC=ortho(4.6,4.6);
    function setO(c,w,h){c.left=-w/2;c.right=w/2;c.top=h/2;c.bottom=-h/2;c.updateProjectionMatrix();}
    function layout(w){W=w;LW=W*0.68;RW=W-LW;setO(camA,30,30*(H*0.5)/LW);setO(camB,30,30*(H*0.5)/LW);
      var cw=Math.max(4.6,4.6*1.0),ch=4.6*H/RW;if(ch<3.6){ch=3.6;cw=3.6*RW/H;}setO(camC,cw,ch);if(tags)tags[2].style.left=(LW+14)+'px';}
    var tags=null;layout(W);k.onResize(function(w){layout(w);});
    camA.position.set(0,1.2,50);camA.lookAt(0,1.2,0);camB.position.set(0,50,0);camB.up.set(0,0,-1);camB.lookAt(0,0,0);camC.position.set(50,-0.1,0);camC.lookAt(0,-0.1,0);
    tags=[['PROFILE · SHEER PLAN',12,10],['HALF-BREADTH · PLAN VIEW',12,H*0.5+10],['BODY PLAN · FWD ⟵ ⟶ AFT',LW+14,10]].map(function(q){var d=el('div','position:absolute;font:600 10.5px '+MONO+';letter-spacing:0.16em;color:#8fb8d6;pointer-events:none',q[0]);d.style.left=q[1]+'px';d.style.top=q[2]+'px';host.appendChild(d);return d;});
    var read=el('div','position:absolute;right:16px;top:'+(H-200)+'px;font:600 11px '+MONO+';color:#eaf8ff;letter-spacing:0.08em;text-align:right;pointer-events:none;line-height:1.6');host.appendChild(read);
    var t0=performance.now(),raf,alive=true;
    function frame(now){if(!alive)return;raf=requestAnimationFrame(frame);var t=(now-t0)/1000;
      [A,B].forEach(function(V,i){drawOn(V.ship,t,0.1+i*0.5,0.03,0.7);animateShip(V.ship,t);});
      var u=fl.current.sweep?0.04+0.92*(0.5-0.5*Math.cos(t*0.35)):0.62,x=-HL+u*2*HL;sweepA.position.set(x,1.2,1);sweepB.position.set(x,3,0);
      var pts=sectionPts(x,40).map(function(q){return new THREE.Vector3(0.05,q[1],q[2]);});
      hot.geometry.dispose();hot.geometry=new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),80,0.022,5,false);
      var st2=Math.round(u*20),hb=halfBeam(x)*10,dr=(deckY(x)-keelY(x))*10;
      read.innerHTML='STATION '+(st2<10?'0':'')+st2+' / 20<br><span style="color:#8fb8d6">x = '+(x*10).toFixed(1)+' m</span><br><span style="color:#ffc46b">½-BREADTH '+hb.toFixed(1)+' m</span><br><span style="color:#ffc46b">DEPTH '+dr.toFixed(1)+' m</span>';
      r.setScissorTest(true);r.setClearColor(0x000000,0);
      [[A.sc,camA,0,H*0.5,LW,H*0.5],[B.sc,camB,0,0,LW,H*0.5],[bp,camC,LW,0,RW,H]].forEach(function(q){r.setViewport(q[2],q[3],q[4],q[5]);r.setScissor(q[2],q[3],q[4],q[5]);r.clear();r.render(q[0],q[1]);});
      r.setScissorTest(false);}
    raf=requestAnimationFrame(frame);
    return {dispose:function(){alive=false;k.stop();cancelAnimationFrame(raf);tags.concat([read]).forEach(function(d){d.remove();});r.dispose();r.domElement.remove();}};},[]);
  return R.createElement('div',null,
    R.createElement(Header,{sheet:'SHEET 3 OF 3',title:'Lines Plan — Three-View Drawing',sub:'The naval architect\'s view: profile (sheer), half-breadth (plan) and body plan rendered with three orthographic cameras into one WebGL canvas. A sonar sweep walks the stations; the body plan highlights the live cross-section with its half-breadth and depth read out.'}),
    R.createElement('div',{style:{position:'relative',borderRadius:12,overflow:'hidden',border:'1px solid #1d4d80',background:BLUEPRINT_BG}},
      R.createElement('div',{style:{position:'absolute',inset:0,backgroundImage:GRID_BG,backgroundSize:'80px 80px,80px 80px,16px 16px,16px 16px',pointerEvents:'none'}}),
      R.createElement('div',{style:{position:'absolute',left:'68%',top:0,bottom:0,borderLeft:'1px solid rgba(127,216,255,0.4)',pointerEvents:'none'}}),
      R.createElement('div',{style:{position:'absolute',left:0,width:'68%',top:320,borderTop:'1px solid rgba(127,216,255,0.4)',pointerEvents:'none'}}),
      R.createElement('div',{ref:mount,style:{position:'relative',width:'100%',height:640}}),
      R.createElement(TitleBlock,{sheet:'3/3',view:'LINES PLAN · ORTHOGRAPHIC'}),
      R.createElement('div',{style:{position:'absolute',right:16,top:44,display:'flex',gap:8}},chip('SONAR SWEEP',sweep,function(){setSweep(!sweep);}))));}

function Shell(p){return R.createElement('div',{style:{padding:26,fontFamily:FONT,background:'#F5F7FA',color:'#11171C',minHeight:700}},R.createElement(p.page));}
