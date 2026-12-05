/* ===== Gallery V-h · Page 3: Flight Globe — OpenFlights hub network + live day/night terminator ===== */
function subsolar(date){var d=(date.getTime()/86400000)+2440587.5-2451545.0;var g=(357.529+0.98560028*d)*Math.PI/180,q=280.459+0.98564736*d;
  var L=(q+1.915*Math.sin(g)+0.020*Math.sin(2*g))*Math.PI/180,e=(23.439-0.00000036*d)*Math.PI/180;var dec=Math.asin(Math.sin(e)*Math.sin(L));
  var ra=Math.atan2(Math.cos(e)*Math.sin(L),Math.cos(L));var gmst=(18.697374558+24.06570982441908*d)%24;var lon=(ra*180/Math.PI-gmst*15)%360;if(lon>180)lon-=360;if(lon<-180)lon+=360;
  return {lat:dec*180/Math.PI,lon:lon};}
function ll2v(lat,lon,r){var p=(90-lat)*Math.PI/180,t=(lon+180)*Math.PI/180;return new THREE.Vector3(-r*Math.sin(p)*Math.cos(t),r*Math.cos(p),r*Math.sin(p)*Math.sin(t));}
function earthTextures(){var Wt=4096,Ht=2048;function cv(){var c=document.createElement('canvas');c.width=Wt;c.height=Ht;return c;}
  var day=cv(),x=day.getContext('2d');var oc=x.createLinearGradient(0,0,0,Ht);oc.addColorStop(0,'#1d4f7a');oc.addColorStop(0.5,'#2a6f9e');oc.addColorStop(1,'#1d4f7a');x.fillStyle=oc;x.fillRect(0,0,Wt,Ht);
  var P=function(lon,lat){return [(lon+180)/360*Wt,(90-lat)/180*Ht];};
  function path(ctx,ring){ctx.beginPath();for(var i=0;i<ring.length;i+=2){var p=P(ring[i]/10,ring[i+1]/10);if(i&&Math.abs(ring[i]-ring[i-2])>1800){ctx.moveTo(p[0],p[1]);}else if(i)ctx.lineTo(p[0],p[1]);else ctx.moveTo(p[0],p[1]);}ctx.closePath();}
  var land=x.createLinearGradient(0,0,0,Ht);land.addColorStop(0,'#e9eef0');land.addColorStop(0.14,'#9bae8a');land.addColorStop(0.35,'#6f8f5a');land.addColorStop(0.5,'#a39062');land.addColorStop(0.65,'#6f8f5a');land.addColorStop(0.86,'#9bae8a');land.addColorStop(1,'#eef2f3');
  x.fillStyle=land;WONDER_GEO.land.forEach(function(r){path(x,r);x.fill('evenodd');});
  x.strokeStyle='rgba(255,255,255,0.35)';x.lineWidth=1.4;WONDER_GEO.borders.forEach(function(r){x.beginPath();for(var i=0;i<r.length;i+=2){var p=P(r[i]/10,r[i+1]/10);if(!i||Math.abs(r[i]-r[i-2])>1800)x.moveTo(p[0],p[1]);else x.lineTo(p[0],p[1]);}x.stroke();});
  // night: dark land + city lights at airports (sized by route degree)
  var night=cv(),n=night.getContext('2d');n.fillStyle='#02060d';n.fillRect(0,0,Wt,Ht);n.fillStyle='#16283d';WONDER_GEO.land.forEach(function(r){path(n,r);n.fill('evenodd');});
  var rr=rng(5);n.globalCompositeOperation='lighter';WONDER_GEO.airports.forEach(function(a){var p=P(a[3],a[2]),s=1.6+Math.min(4,Math.sqrt(a[4])*0.22);
    for(var j=0;j<Math.min(8,3+a[4]/60);j++){var ox=(rr()-0.5)*s*3,oy=(rr()-0.5)*s*2;var gr=n.createRadialGradient(p[0]+ox,p[1]+oy,0,p[0]+ox,p[1]+oy,s*(0.6+rr()));gr.addColorStop(0,'rgba(255,214,140,0.3)');gr.addColorStop(1,'rgba(255,170,60,0)');n.fillStyle=gr;n.fillRect(p[0]+ox-s*2,p[1]+oy-s*2,s*4,s*4);}});
  var t1=new THREE.CanvasTexture(day),t2=new THREE.CanvasTexture(night);[t1,t2].forEach(function(t){t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;});return [t1,t2];}

function GlobePage(){var mount=R.useRef(null),info=R.useRef(null);var s=R.useState(0),off=s[0],setOff=s[1];var s2=R.useState(true),live=s2[0],setLive=s2[1];var s3=R.useState(-1),hub=s3[0],setHub=s3[1];var s4=R.useState(true),spin=s4[0],setSpin=s4[1];
  var ctl=R.useRef({});ctl.current.off=off;ctl.current.live=live;ctl.current.hub=hub;ctl.current.spin=spin;
  useThree(mount,function(host){var H=640,k=makeRenderer(host,H),r=k.r,W=k.W;r.outputColorSpace=THREE.SRGBColorSpace;
    var scene=new THREE.Scene();var cam=new THREE.PerspectiveCamera(32,W/H,0.1,200);var p0=ll2v(28,-38,5);var st={yaw:Math.atan2(p0.x,p0.z),pitch:0.42,dist:17*k.fit,user:0};orbit(r.domElement,st);
    r.domElement.addEventListener('wheel',function(){st.dist=clamp(st.dist,9,40);});k.onResize(function(w,h){cam.aspect=w/h;cam.updateProjectionMatrix();W=w;});
    // starfield
    var sp=new Float32Array(3000*3),rs=rng(3);for(var i=0;i<3000;i++){var v=new THREE.Vector3(rs()-0.5,rs()-0.5,rs()-0.5).normalize().multiplyScalar(90+rs()*30);sp.set([v.x,v.y,v.z],i*3);}
    var sg=new THREE.BufferGeometry();sg.setAttribute('position',new THREE.BufferAttribute(sp,3));scene.add(new THREE.Points(sg,new THREE.PointsMaterial({color:0xffffff,size:0.25,sizeAttenuation:true,transparent:true,opacity:0.8})));
    var tex=earthTextures(),sunDir=new THREE.Vector3(1,0,0);
    var earthMat=new THREE.ShaderMaterial({uniforms:{day:{value:tex[0]},night:{value:tex[1]},sun:{value:sunDir}},
      vertexShader:'varying vec2 vUv;varying vec3 vN;varying vec3 vW;void main(){vUv=uv;vN=normalize(mat3(modelMatrix)*normal);vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',
      fragmentShader:'uniform sampler2D day;uniform sampler2D night;uniform vec3 sun;varying vec2 vUv;varying vec3 vN;varying vec3 vW;\n'+
        'void main(){float c=dot(normalize(vN),normalize(sun));float m=smoothstep(-0.12,0.18,c);vec3 d=texture2D(day,vUv).rgb;vec3 n=texture2D(night,vUv).rgb*1.6;\n'+
        'vec3 V=normalize(cameraPosition-vW);vec3 Hh=normalize(normalize(sun)+V);float spec=pow(max(dot(normalize(vN),Hh),0.),60.)*step(d.b,d.r*0.9+0.5)*(d.b>d.g?0.25:0.);\n'+
        'vec3 col=mix(n,d*(0.35+0.85*max(c,0.)),m)+spec*m;float tw=1.-smoothstep(0.,0.1,abs(c+0.02));col+=vec3(1.,0.5,0.2)*tw*0.1;gl_FragColor=vec4(col,1.);}'});
    var earth=new THREE.Mesh(new THREE.SphereGeometry(5,160,100),earthMat);var world=new THREE.Group();world.add(earth);scene.add(world);
    var atm=new THREE.Mesh(new THREE.SphereGeometry(5.32,96,64),new THREE.ShaderMaterial({uniforms:{sun:{value:sunDir}},transparent:true,side:THREE.BackSide,depthWrite:false,blending:THREE.AdditiveBlending,
      vertexShader:'varying vec3 vN;varying vec3 vW;void main(){vN=normalize(mat3(modelMatrix)*normal);vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',
      fragmentShader:'uniform vec3 sun;varying vec3 vN;varying vec3 vW;void main(){vec3 V=normalize(cameraPosition-vW);float rim=pow(1.-abs(dot(V,vN)),2.2);float l=0.25+0.75*smoothstep(-0.3,0.4,dot(-vN,normalize(sun)));gl_FragColor=vec4(vec3(0.35,0.62,1.)*rim*l*1.4,rim*l);}'}));scene.add(atm);
    // airports + arcs
    var A=WONDER_GEO.airports,RT=WONDER_GEO.routes,apos=A.map(function(a){return ll2v(a[2],a[3],5.005);});
    var deg=new Array(A.length).fill(0);RT.forEach(function(rt){deg[rt[0]]++;deg[rt[1]]++;});
    var hubsIdx=A.map(function(a,i){return i;}).filter(function(i){return deg[i]>0;});
    var dg=new THREE.BufferGeometry(),dp=new Float32Array(hubsIdx.length*3);hubsIdx.forEach(function(i,j){dp.set([apos[i].x*1.002,apos[i].y*1.002,apos[i].z*1.002],j*3);});dg.setAttribute('position',new THREE.BufferAttribute(dp,3));
    world.add(new THREE.Points(dg,new THREE.PointsMaterial({color:0xffe1a8,size:0.09,transparent:true,opacity:0.95,depthWrite:false})));
    var arcMat=new THREE.ShaderMaterial({uniforms:{t:{value:0},hl:{value:-1}},transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,
      vertexShader:'attribute float u;attribute float seed;attribute float rid;varying float vU;varying float vS;varying float vR;void main(){vU=u;vS=seed;vR=rid;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader:'uniform float t;uniform float hl;varying float vU;varying float vS;varying float vR;void main(){float ph=fract(vU*1.0-t*(0.35+vS*0.3)+vS*7.);float pulse=smoothstep(0.86,1.0,ph);\n'+
        'bool on=hl<0.||abs(vR-hl)<0.5;float base=on?0.22:0.035;vec3 c=mix(vec3(1.,0.32,0.18),vec3(1.,0.85,0.45),vU);gl_FragColor=vec4(c*(base+pulse*(on?1.6:0.25)),base+pulse*(on?0.9:0.1));}'});
    var SEG=48,ap=[],au=[],as=[],ar=[],routeHub=[];
    RT.forEach(function(rt,ri){var a=apos[rt[0]],b=apos[rt[1]],ang=a.angleTo(b),hgt=0.25+ang*1.25,sd=rs();
      for(var j=0;j<SEG;j++){[j,j+1].forEach(function(jj){var u=jj/SEG;var p=new THREE.Vector3().copy(a).normalize().lerp(b.clone().normalize(),u);
        // slerp
        var s0=Math.sin((1-u)*ang)/Math.sin(ang),s1=Math.sin(u*ang)/Math.sin(ang);p.copy(a).multiplyScalar(s0).add(b.clone().multiplyScalar(s1)).normalize().multiplyScalar(5.01+hgt*Math.sin(Math.PI*u));
        ap.push(p.x,p.y,p.z);au.push(u);as.push(sd);ar.push(ri);});}routeHub.push([rt[0],rt[1]]);});
    var ag=new THREE.BufferGeometry();ag.setAttribute('position',new THREE.Float32BufferAttribute(ap,3));ag.setAttribute('u',new THREE.Float32BufferAttribute(au,1));ag.setAttribute('seed',new THREE.Float32BufferAttribute(as,1));ag.setAttribute('rid',new THREE.Float32BufferAttribute(ar,1));
    var arcs=new THREE.LineSegments(ag,arcMat);world.add(arcs);
    // hub highlight: a second arc set for the chosen hub, drawn brighter via per-vertex alpha
    var hlGeo=new THREE.BufferGeometry(),hl=new THREE.LineSegments(hlGeo,new THREE.LineBasicMaterial({color:0xfff2c8,transparent:true,opacity:0.95,depthWrite:false,blending:THREE.AdditiveBlending}));world.add(hl);
    var marker=new THREE.Mesh(new THREE.RingGeometry(0.1,0.16,32),new THREE.MeshBasicMaterial({color:0xFF3621,side:THREE.DoubleSide,transparent:true,depthWrite:false}));world.add(marker);marker.visible=false;
    var top=[];hubsIdx.slice().sort(function(a,b){return A[b][4]-A[a][4];}).forEach(function(i){if(top.length<14&&top.every(function(j){return apos[j].distanceTo(apos[i])>0.9;}))top.push(i);});
    var tg=tags3d(host,top.map(function(i){return {p:apos[i],t:'<b>'+A[i][0]+'</b> '+A[i][1]};}),'font:600 10.5px '+FONT+';color:#fff;text-shadow:0 1px 3px #000;padding:1px 5px;border-left:2px solid #ffb35c;transform:translate(6px,-50%);');
    var lastHub=-2,raf,alive=true,t0=performance.now(),wp=new THREE.Vector3(),camDir=new THREE.Vector3();
    function setHubGeo(h){var pos=[];if(h>=0){RT.forEach(function(rt,ri){if(rt[0]!==h&&rt[1]!==h)return;for(var j=0;j<SEG*2;j++){var o=(ri*SEG*2+j)*3;pos.push(ap[o]*1.002,ap[o+1]*1.002,ap[o+2]*1.002);}});}
      hlGeo.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));hlGeo.computeBoundingSphere();}
    function frame(now){if(!alive)return;raf=requestAnimationFrame(frame);var c=ctl.current;var date=new Date(Date.now()+(c.live?0:c.off*3600000));var ss=subsolar(date);
      sunDir.copy(ll2v(ss.lat,ss.lon,1));arcMat.uniforms.t.value=(now-t0)/1000;
      if(c.hub!==lastHub){lastHub=c.hub;setHubGeo(c.hub);marker.visible=c.hub>=0;if(c.hub>=0){marker.position.copy(apos[c.hub]).multiplyScalar(1.003);marker.lookAt(0,0,0);
        // rotate camera to hub
        var p=apos[c.hub];st.yaw=Math.atan2(p.x,p.z);st.pitch=clamp(Math.asin(p.y/5),-1.2,1.3);st.user=now;}
        arcMat.uniforms.hl.value=-1;}
      if(c.spin&&now-st.user>3000)st.yaw+=0.0009;placeCam(cam,st,new THREE.Vector3(0,0,0));
      tg.update(cam,W,H,function(i){wp.copy(apos[top[i]]);camDir.copy(cam.position).normalize();return wp.clone().normalize().dot(camDir)>0.25;});
      r.render(scene,cam);
      if(info.current){var hh=String(date.getUTCHours()).padStart(2,'0')+':'+String(date.getUTCMinutes()).padStart(2,'0');var txt='<div style="font:700 22px '+MONOA+'">'+hh+' UTC</div><div style="font-size:11px;opacity:.75">'+date.toUTCString().slice(0,16)+' · sun overhead '+fmt(Math.abs(ss.lat),1)+'°'+(ss.lat>=0?'N':'S')+' '+fmt(Math.abs(ss.lon),1)+'°'+(ss.lon>=0?'E':'W')+'</div>';
        if(c.hub>=0){var a=A[c.hub],links=RT.filter(function(rt){return rt[0]===c.hub||rt[1]===c.hub;}).map(function(rt){return A[rt[0]===c.hub?rt[1]:rt[0]][0];});
          txt+='<div style="margin-top:8px;padding-top:8px;border-top:1px solid rgba(255,255,255,.15)"><b style="font-size:14px">'+a[0]+'</b> · '+a[1]+'<div style="font-size:11px;opacity:.8;margin-top:2px">'+a[4]+' routes in OpenFlights · shown: '+links.length+'</div><div style="font:10.5px '+MONOA+';opacity:.85;margin-top:4px;white-space:normal">'+links.join(' · ')+'</div></div>';}
        info.current.innerHTML=txt;}}
    raf=requestAnimationFrame(frame);
    onTap(r.domElement,function(nx,ny){var best=-1,bd=34,v=new THREE.Vector3(),px=(nx+1)/2*W,py=(1-ny)/2*H,cd=cam.position.clone().normalize();
      hubsIdx.forEach(function(i){if(apos[i].clone().normalize().dot(cd)<0.15)return;v.copy(apos[i]).project(cam);var d=Math.hypot((v.x+1)/2*W-px,(1-v.y)/2*H-py)-Math.min(10,deg[i]*0.6);if(d<bd){bd=d;best=i;}});setHub(best);});
    return {dispose:function(){alive=false;k.stop();cancelAnimationFrame(raf);tg.remove();r.dispose();r.domElement.remove();}};},[]);
  var panel={position:'absolute',right:14,top:14,width:270,padding:'12px 14px',borderRadius:10,background:'rgba(4,10,20,0.72)',color:'#eef4f8',font:'12px '+FONT,backdropFilter:'blur(6px)'};
  return R.createElement('div',null,
    R.createElement(Header,{tag:VH_TAG,sheet:'WONDER 3 OF 5',title:'Flight Globe: the world’s busiest air network under a live sun',sub:'520 of the densest airline routes between 160 hub airports (OpenFlights), drawn as great-circle arcs with pulses flowing along them. Day and night are lit from the sun’s real position, computed every frame from the clock, and city lights glow on the night side. Click near an airport to isolate its routes.'}),
    R.createElement(Stage,{bg:'radial-gradient(ellipse at 50% 50%, #0b1a33 0%, #02050c 75%)',border:'#1c2a40'},
      R.createElement('div',{ref:mount,style:{position:'relative',width:'100%',height:640}}),
      R.createElement('div',{ref:info,style:panel}),
      vhRow([vhChip('● LIVE SUN',live,function(){setLive(true);setOff(0);},true),vhChip('AUTO-SPIN',spin,function(){setSpin(!spin);},true),vhChip('ALL ROUTES',hub<0,function(){setHub(-1);},true)],{left:16,top:14,right:300}),
      R.createElement('div',{style:{position:'absolute',left:16,right:16,bottom:14,display:'flex',alignItems:'center',gap:12,color:'#dbe6ef',font:'600 11px '+FONT}},
        R.createElement('span',null,'SCRUB TIME'),R.createElement('input',{type:'range',min:-24,max:24,step:0.25,value:off,style:{flex:1,accentColor:'#FF3621'},onChange:function(e){setOff(+e.target.value);setLive(false);}}),
        R.createElement('span',{style:{width:70,textAlign:'right',font:'600 11px '+MONO}},(off>=0?'+':'')+off.toFixed(2)+' h'))),
    R.createElement(Card,null,'Route data: ',R.createElement('b',null,'OpenFlights'),' (openflights.org, Open Database License), airports and routes, snapshot of mid-2014. Land and borders: Natural Earth 1:110m via world-atlas (public domain). The sun’s position comes from the standard low-precision solar ephemeris (accurate to about 0.01°), computed in the browser with no network.'));}
