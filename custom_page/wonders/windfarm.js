/* ===== Gallery V-h · Page 2: Wind-Farm Digital Twin — simulated SCADA drives a live 3D farm ===== */
var WF={n:24,rated:3.6,rotorR:3.4,hub:9.2,cutIn:3,ratedWs:12.5,cutOut:25};
function powerCurve(ws){if(ws<WF.cutIn||ws>WF.cutOut)return 0;if(ws>=WF.ratedWs)return WF.rated;var x=(ws-WF.cutIn)/(WF.ratedWs-WF.cutIn);return WF.rated*x*x*x*(1.6-0.6*x);}
function windAt(t,x,z,dir,gust){var ux=Math.cos(dir),uz=Math.sin(dir),along=x*ux+z*uz,s=t*0.35-along*0.045;
  return 9.6+3.2*Math.sin(s)+1.6*Math.sin(s*2.3+z*0.07)+gust*2.6*Math.max(0,Math.sin(s*0.5+1.3))+0.6*Math.sin(t*1.7+x*0.3);}
function terrainH(x,z){return 1.4*Math.sin(x*0.045)*Math.cos(z*0.05)+0.9*Math.sin(x*0.11+z*0.07)+0.35*Math.sin(x*0.3)*Math.sin(z*0.27);}
function turbineMesh(mats){var g=new THREE.Group();
  var tower=new THREE.Mesh(new THREE.CylinderGeometry(0.17,0.34,WF.hub,20),mats.white);tower.position.y=WF.hub/2;tower.castShadow=true;g.add(tower);
  var nac=new THREE.Group();nac.position.y=WF.hub;g.add(nac);
  var body=new THREE.Mesh(new THREE.CapsuleGeometry(0.34,1.25,6,14),mats.white);body.rotation.x=Math.PI/2;body.position.z=-0.35;body.castShadow=true;nac.add(body);
  var band=new THREE.Mesh(new THREE.CylinderGeometry(0.352,0.352,0.16,20),mats.status);band.rotation.x=Math.PI/2;band.position.z=-0.75;nac.add(band);
  var rotor=new THREE.Group();rotor.position.z=0.62;nac.add(rotor);
  var spin=new THREE.Mesh(new THREE.SphereGeometry(0.3,18,12,0,Math.PI*2,0,Math.PI/2),mats.white);spin.rotation.x=Math.PI/2;rotor.add(spin);
  var sh=new THREE.Shape();sh.moveTo(0,0.12);sh.bezierCurveTo(0.36,0.4,0.3,1.8,0.06,WF.rotorR);sh.lineTo(-0.05,WF.rotorR);sh.bezierCurveTo(-0.16,1.6,-0.2,0.4,-0.14,0.12);sh.lineTo(0,0.12);
  var bg=new THREE.ExtrudeGeometry(sh,{depth:0.05,bevelEnabled:false,curveSegments:10});
  for(var i=0;i<3;i++){var b=new THREE.Mesh(bg,mats.white);b.rotation.z=i*Math.PI*2/3;b.castShadow=true;rotor.add(b);}
  var tip=new THREE.Mesh(new THREE.SphereGeometry(0.07,8,6),mats.tip);tip.position.y=WF.rotorR*0.98;rotor.add(tip);
  return {g:g,nac:nac,rotor:rotor,band:band};}
function sparkSvg(arr,w,h,col,max){if(!arr.length)return '';var mx=max||Math.max.apply(null,arr.concat([1e-6]));var d=arr.map(function(v,i){return (i?'L':'M')+(i/(arr.length-1||1)*w).toFixed(1)+','+(h-v/mx*h).toFixed(1);}).join('');
  return '<svg width="'+w+'" height="'+h+'"><path d="'+d+'" fill="none" stroke="'+col+'" stroke-width="1.6"/></svg>';}

function WindFarmPage(){var mount=R.useRef(null);var hud=R.useRef(null);var side=R.useRef(null);
  var s=R.useState(-1),sel=s[0],setSel=s[1];var s2=R.useState(1),speed=s2[0],setSpeed=s2[1];var s3=R.useState(false),storm=s3[0],setStorm=s3[1];var s4=R.useState(true),flow=s4[0],setFlow=s4[1];var s5=R.useState(0),fault=s5[0],setFault=s5[1];
  var ctl=R.useRef({});ctl.current.sel=sel;ctl.current.speed=speed;ctl.current.storm=storm;ctl.current.flow=flow;ctl.current.fault=fault;
  useThree(mount,function(host){var H=620,k=makeRenderer(host,H),r=k.r,W=k.W;r.toneMapping=THREE.ACESFilmicToneMapping;r.outputColorSpace=THREE.SRGBColorSpace;r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFSoftShadowMap;
    var scene=new THREE.Scene();var sky=new THREE.Color(0xbfd9ee);scene.background=sky;scene.fog=new THREE.Fog(0xcfe2f0,70,190);
    var cam=new THREE.PerspectiveCamera(36,W/H,0.1,600);var tg=new THREE.Vector3(0,4,0);var st={yaw:0.65,pitch:0.42,dist:88*k.fit,user:0};orbit(r.domElement,st);
    r.domElement.addEventListener('wheel',function(){st.dist=clamp(st.dist,12,170);});
    k.onResize(function(w,h){cam.aspect=w/h;cam.updateProjectionMatrix();W=w;});
    var hemi=new THREE.HemisphereLight(0xeaf4ff,0x6f7d55,1.35);scene.add(hemi);var sun=new THREE.DirectionalLight(0xfff3df,2.4);sun.position.set(-40,60,30);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
    var sc=sun.shadow.camera;sc.left=-80;sc.right=80;sc.top=80;sc.bottom=-80;sc.far=200;sun.shadow.bias=-0.0005;scene.add(sun);
    // terrain with vertex colours + sea edge
    var tgeo=new THREE.PlaneGeometry(220,220,140,140);tgeo.rotateX(-Math.PI/2);var tp=tgeo.attributes.position,tc=new Float32Array(tp.count*3),c=new THREE.Color();
    for(var i=0;i<tp.count;i++){var x=tp.getX(i),z=tp.getZ(i),h=terrainH(x,z);var edge=Math.max(0,(Math.hypot(x,z)-75)/30);h-=edge*edge*4;tp.setY(i,h);
      c.setHSL(0.24-0.04*clamp(h/3,0,1),0.32+0.1*Math.sin(x*0.2)*Math.sin(z*0.17),0.42+0.06*h/2);tc.set([c.r,c.g,c.b],i*3);}
    tgeo.setAttribute('color',new THREE.BufferAttribute(tc,3));tgeo.computeVertexNormals();var terr=new THREE.Mesh(tgeo,new THREE.MeshStandardMaterial({vertexColors:true,roughness:0.95}));terr.receiveShadow=true;scene.add(terr);
    var sea=new THREE.Mesh(new THREE.PlaneGeometry(800,800),new THREE.MeshStandardMaterial({color:0x5e8fae,roughness:0.35,metalness:0.1}));sea.rotation.x=-Math.PI/2;sea.position.y=-1.6;scene.add(sea);
    // substation + cables
    var sub=new THREE.Group();var sb=new THREE.Mesh(new THREE.BoxGeometry(5,2.2,3.4),new THREE.MeshStandardMaterial({color:0x9aa3ab,roughness:0.6}));sb.position.y=1.1;sb.castShadow=true;sub.add(sb);
    var roof=new THREE.Mesh(new THREE.BoxGeometry(5.3,0.25,3.7),new THREE.MeshStandardMaterial({color:0xFF3621}));roof.position.y=2.3;sub.add(roof);sub.position.set(-38,terrainH(-38,26),26);scene.add(sub);
    var mats={white:new THREE.MeshStandardMaterial({color:0xf4f6f8,roughness:0.42,metalness:0.08}),tip:new THREE.MeshBasicMaterial({color:0xff3b30})};
    var tur=[],rnd=rng(11),cols=6;
    for(i=0;i<WF.n;i++){var row=Math.floor(i/cols),col=i%cols;var x0=-42+col*17+(row%2)*8.5+(rnd()-0.5)*3,z0=-30+row*19+(rnd()-0.5)*3;
      var m=Object.assign({},mats,{status:new THREE.MeshBasicMaterial({color:0x2ecc71})});var T=turbineMesh(m);T.g.position.set(x0,terrainH(x0,z0)-0.05,z0);scene.add(T.g);
      T.id='WTG-'+String(i+1).padStart(2,'0');T.i=i;T.ang=rnd()*6;T.yaw=0;T.rpm=0;T.kw=0;T.hist=[];T.temp=48+rnd()*6;T.vib=0.8;T.state='RUN';T.eff=0.97+rnd()*0.03;tur.push(T);
      var cab=new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(x0,terrainH(x0,z0)+0.06,z0),new THREE.Vector3(x0,terrainH(x0,z0)+0.06,26),new THREE.Vector3(-38,terrainH(-38,26)+0.06,26)]),new THREE.LineBasicMaterial({color:0xffc46b,transparent:true,opacity:0.55}));scene.add(cab);}
    // selection ring
    var ring=new THREE.Mesh(new THREE.RingGeometry(3.6,4.0,64),new THREE.MeshBasicMaterial({color:0xFF3621,transparent:true,opacity:0.9,side:THREE.DoubleSide,depthTest:false}));ring.rotation.x=-Math.PI/2;ring.visible=false;scene.add(ring);
    // wind streak particles
    var NP=1400,pp=new Float32Array(NP*3),age=new Float32Array(NP),pg=new THREE.BufferGeometry();for(i=0;i<NP;i++){pp[i*3]=(rnd()-0.5)*160;pp[i*3+1]=2+rnd()*16;pp[i*3+2]=(rnd()-0.5)*160;age[i]=rnd();}
    pg.setAttribute('position',new THREE.BufferAttribute(pp,3));var pts=new THREE.Points(pg,new THREE.PointsMaterial({color:0xffffff,size:0.35,transparent:true,opacity:0.55,depthWrite:false}));scene.add(pts);
    var raf,alive=true,last=performance.now(),simT=0,farmHist=[],acc=0,dir=0.35;
    function frame(now){if(!alive)return;raf=requestAnimationFrame(frame);var dt=Math.min(0.05,(now-last)/1000)*ctl.current.speed;last=now;simT+=dt;
      var gust=ctl.current.storm?1.8:0.4;dir=0.35+0.25*Math.sin(simT*0.03);var ux=Math.cos(dir),uz=Math.sin(dir),tot=0,fsel=ctl.current.fault;
      tur.forEach(function(T){var x=T.g.position.x,z=T.g.position.z,ws=windAt(simT,x,z,dir,gust)*(ctl.current.storm?1.45:1);
        // simple wake deficit from upwind turbines
        var def=0;tur.forEach(function(U){if(U===T)return;var dx=x-U.g.position.x,dz=z-U.g.position.z,al=dx*ux+dz*uz,cr=Math.abs(-dx*uz+dz*ux);if(al>0&&al<60&&cr<6+al*0.08)def=Math.max(def,0.33*(1-al/60)*(U.kw>0?1:0.2));});
        ws*=1-def;T.ws=ws;var faulted=fsel>0&&T.i===7;
        if(faulted){T.state='FAULT';T.temp+=dt*2.2;T.vib=Math.min(9,T.vib+dt*1.5);}else if(ws>WF.cutOut){T.state='STORM';}else if(ws<WF.cutIn){T.state='IDLE';}else T.state='RUN';
        if(!faulted){T.temp+=(46+T.kw/WF.rated*20-T.temp)*dt*0.3;T.vib+=(0.6+T.kw/WF.rated*1.1+(ctl.current.storm?1.2:0)-T.vib)*dt;}
        var targetRpm=T.state==='RUN'?Math.min(14.5,4+ws*0.85):0.4;if(T.state==='FAULT')targetRpm=0;T.rpm+=(targetRpm-T.rpm)*dt*0.8;
        T.kw=T.state==='RUN'?powerCurve(ws)*T.eff:0;tot+=T.kw;T.ang+=T.rpm*dt*Math.PI*2/60*6;T.rotor.rotation.z=-T.ang;
        var yawTarget=Math.atan2(-ux,-uz);T.yaw+=(yawTarget-T.yaw)*dt*0.4;T.nac.rotation.y=T.yaw;
        T.band.material.color.setHex(T.state==='RUN'?0x2ecc71:T.state==='FAULT'?(Math.floor(now/300)%2?0xff3b30:0x330000):T.state==='STORM'?0xff9f0a:0x8aa0b0);});
      acc+=dt;if(acc>0.5){acc=0;farmHist.push(tot);if(farmHist.length>120)farmHist.shift();tur.forEach(function(T){T.hist.push(T.kw);if(T.hist.length>90)T.hist.shift();});}
      // particles advect with wind
      var showFlow=ctl.current.flow;pts.visible=showFlow;if(showFlow){for(i=0;i<NP;i++){var px=pp[i*3],pz=pp[i*3+2],w=windAt(simT,px,pz,dir,gust)*0.55;pp[i*3]+=ux*w*dt*3;pp[i*3+2]+=uz*w*dt*3;age[i]+=dt*0.15;
        if(age[i]>1||Math.abs(pp[i*3])>90||Math.abs(pp[i*3+2])>90){pp[i*3]=-ux*80+(rnd()-0.5)*160*Math.abs(uz)+(rnd()-0.5)*40;pp[i*3+2]=-uz*80+(rnd()-0.5)*160*Math.abs(ux)+(rnd()-0.5)*40;pp[i*3+1]=2+rnd()*16;age[i]=0;}}pg.attributes.position.needsUpdate=true;}
      var sI=ctl.current.sel;if(sI>=0){var S=tur[sI];ring.visible=true;ring.position.set(S.g.position.x,S.g.position.y+0.15,S.g.position.z);ring.scale.setScalar(0.45+0.03*Math.sin(now/200));}else ring.visible=false;
      if(now-st.user>4000&&sI<0)st.yaw+=0.0008;
      var goalT=sI>=0?new THREE.Vector3(tur[sI].g.position.x,tur[sI].g.position.y+WF.hub*0.8,tur[sI].g.position.z):new THREE.Vector3(0,4,0);tg.lerp(goalT,0.05);
      scene.fog.near=st.dist*1.05;scene.fog.far=st.dist*2.6+60;placeCam(cam,st,tg);r.render(scene,cam);
      if(hud.current){var cf=tot/(WF.n*WF.rated)*100,run=tur.filter(function(T){return T.state==='RUN';}).length;
        hud.current.innerHTML='<div style="font:700 26px '+FONT+'">'+fmt(tot,1)+' <span style="font-size:13px;font-weight:600">MW</span></div><div style="font-size:11px;opacity:.75;margin-bottom:6px">farm output · capacity factor '+fmt(cf,0)+'%</div>'+sparkSvg(farmHist,220,42,'#FF3621',WF.n*WF.rated)+
          '<div style="display:flex;gap:14px;margin-top:6px;font-size:11px"><span>▲ '+run+'/'+WF.n+' running</span><span>wind '+fmt(windAt(simT,0,0,dir,gust)*(ctl.current.storm?1.45:1),1)+' m/s</span><span>dir '+fmt((90-dir*180/Math.PI+360)%360,0)+'°</span></div>';}
      if(side.current){var sI2=ctl.current.sel;if(sI2<0)side.current.innerHTML='<div style="font-size:12px;opacity:.8">Click any turbine to open its live SCADA telemetry.</div>';else{var T=tur[sI2],stc=({RUN:'#2ecc71',FAULT:'#ff3b30',STORM:'#ff9f0a',IDLE:'#8aa0b0'})[T.state];
        var row=function(k2,v){return '<div style="display:flex;justify-content:space-between;padding:3px 0;border-bottom:1px solid rgba(255,255,255,.08)"><span style="opacity:.7">'+k2+'</span><b>'+v+'</b></div>';};
        side.current.innerHTML='<div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:15px">'+T.id+'</b><span style="font:700 10px '+MONOA+';padding:2px 7px;border-radius:3px;background:'+stc+';color:#08121c">'+T.state+'</span></div>'+
          '<div style="margin:8px 0 4px;font-size:11px;opacity:.7">active power (last 45 s)</div>'+sparkSvg(T.hist,220,38,'#7fd8ff',WF.rated)+
          row('Power',fmt(T.kw*1000,0)+' kW')+row('Hub wind',fmt(T.ws,1)+' m/s')+row('Rotor',fmt(T.rpm,1)+' rpm')+row('Gearbox temp',fmt(T.temp,1)+' °C')+row('Vibration',fmt(T.vib,2)+' mm/s')+
          (T.state==='FAULT'?'<div style="margin-top:8px;padding:6px 8px;border-radius:4px;background:rgba(255,59,48,.18);font-size:11px">⚠ Gearbox over-temperature · vibration rising. Turbine tripped to safe stop.</div>':'');}}}
    raf=requestAnimationFrame(frame);
    onTap(r.domElement,function(nx,ny){var best=-1,bd=1e9,v=new THREE.Vector3(),px=(nx+1)/2*W,py=(1-ny)/2*H;
      tur.forEach(function(T,i){for(var f=0;f<=1;f+=0.25){v.copy(T.g.position);v.y+=WF.hub*f;v.project(cam);if(v.z>1)continue;var d=Math.hypot((v.x+1)/2*W-px,(1-v.y)/2*H-py);if(d<bd){bd=d;best=i;}}});
      if(bd>45)best=-1;setSel(best);if(best>=0)st.dist=Math.min(st.dist,36);});
    return {dispose:function(){alive=false;k.stop();cancelAnimationFrame(raf);r.dispose();r.domElement.remove();}};},[]);
  var panel='position:absolute;padding:12px 14px;border-radius:10px;background:rgba(8,18,28,0.78);color:#eef4f8;font:12px '+FONT+';backdrop-filter:blur(6px);width:236px';
  return R.createElement('div',null,
    R.createElement(Header,{tag:VH_TAG,sheet:'WONDER 2 OF 5',title:'Wind-Farm Digital Twin',sub:'24 turbines on procedurally generated coastal terrain, each driven by a simulated SCADA feed: a wind field with gusts and veer, a real power curve, wake losses from upwind machines, gearbox temperature and vibration. Click a turbine to inspect it. Inject a fault and watch it trip.'}),
    R.createElement(Stage,{bg:'#bfd9ee',border:'#b5c8d8'},
      R.createElement('div',{ref:mount,style:{position:'relative',width:'100%',height:620}}),
      vhRow([vhChip('▶ 1×',speed===1,function(){setSpeed(1);},true),vhChip('▶▶ 4×',speed===4,function(){setSpeed(4);},true),vhChip('⛈ STORM FRONT',storm,function(){setStorm(!storm);},true),vhChip('〰 AIRFLOW',flow,function(){setFlow(!flow);},true),
        vhChip(fault?'✓ CLEAR FAULT':'⚠ INJECT FAULT (WTG-08)',!!fault,function(){setFault(fault?0:1);if(!fault)setSel(7);},true),vhChip('FARM VIEW',sel<0,function(){setSel(-1);},true)],{left:16,top:14,right:272}),
      R.createElement('div',{ref:function(n){hud.current=n;if(n)n.style.cssText=panel+';right:14px;top:14px';}}),
      R.createElement('div',{ref:function(n){side.current=n;if(n)n.style.cssText=panel+';right:14px;top:168px';}})),
    R.createElement(Card,null,R.createElement('b',null,'How this maps to Databricks. '),'Here the telemetry is simulated in the browser, because a custom page has no network. In production the same scene binds to a governed Unity Catalog table (say, a Lakeflow streaming table of SCADA readings) through the dashboard’s dataset map: one row per turbine per tick drives the rotor speed, status band and sparklines.'));}
