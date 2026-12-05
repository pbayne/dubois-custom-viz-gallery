/* ===== Gallery V-h · Page 4: Gaussian Splats — real 3DGS objects (The Met, CC0) in a hand-written WebGL splat renderer ===== */
function decodeSplats(o,bytes){var n=o.n,dv=new DataView(bytes),lo=o.lo,hi=o.hi;
  var C=new Float32Array(n*3),COL=new Float32Array(n*4),CA=new Float32Array(n*3),CB=new Float32Array(n*3);
  for(var i=0;i<n;i++){var b=i*17;var x=lo[0]+dv.getUint16(b,true)/65535*(hi[0]-lo[0]),y=lo[1]+dv.getUint16(b+2,true)/65535*(hi[1]-lo[1]),z=lo[2]+dv.getUint16(b+4,true)/65535*(hi[2]-lo[2]);
    C[i*3]=x;C[i*3+1]=-y;C[i*3+2]=-z;                                // dataset is y-down: rotate π about X
    COL[i*4]=dv.getUint8(b+6)/255;COL[i*4+1]=dv.getUint8(b+7)/255;COL[i*4+2]=dv.getUint8(b+8)/255;COL[i*4+3]=dv.getUint8(b+9)/255;
    var s=[0,1,2].map(function(k){return Math.exp(o.smin+dv.getUint8(b+10+k)/255*(o.smax-o.smin));});
    var w=dv.getInt8(b+13)/127,qx=dv.getInt8(b+14)/127,qy=dv.getInt8(b+15)/127,qz=dv.getInt8(b+16)/127,m=Math.hypot(w,qx,qy,qz)||1;w/=m;qx/=m;qy/=m;qz/=m;
    var r00=1-2*(qy*qy+qz*qz),r01=2*(qx*qy-w*qz),r02=2*(qx*qz+w*qy),r10=2*(qx*qy+w*qz),r11=1-2*(qx*qx+qz*qz),r12=2*(qy*qz-w*qx),r20=2*(qx*qz-w*qy),r21=2*(qy*qz+w*qx),r22=1-2*(qx*qx+qy*qy);
    var m00=r00*s[0],m01=r01*s[1],m02=r02*s[2],m10=r10*s[0],m11=r11*s[1],m12=r12*s[2],m20=r20*s[0],m21=r21*s[1],m22=r22*s[2];
    var xx=m00*m00+m01*m01+m02*m02,xy=m00*m10+m01*m11+m02*m12,xz=m00*m20+m01*m21+m02*m22,yy=m10*m10+m11*m11+m12*m12,yz=m10*m20+m11*m21+m12*m22,zz=m20*m20+m21*m21+m22*m22;
    CA[i*3]=xx;CA[i*3+1]=-xy;CA[i*3+2]=-xz;CB[i*3]=yy;CB[i*3+1]=yz;CB[i*3+2]=zz;}   // F Σ F with F=diag(1,-1,-1)
  return {n:n,C:C,COL:COL,CA:CA,CB:CB};}
var SPLAT_VS='precision highp float;attribute vec2 corner;attribute vec3 center;attribute vec4 color;attribute vec3 covA;attribute vec3 covB;\n'+
 'uniform mat4 modelViewMatrix;uniform mat4 projectionMatrix;uniform vec2 viewport;uniform vec2 focal;uniform float uAsm;uniform float uPoint;uniform float uTime;\n'+
 'varying vec4 vColor;varying vec2 vPos;\n'+
 'mat3 tr3(mat3 m){return mat3(m[0][0],m[1][0],m[2][0],m[0][1],m[1][1],m[2][1],m[0][2],m[1][2],m[2][2]);}\n'+
 'vec3 h3(vec3 p){p=fract(p*vec3(443.897,441.423,437.195));p+=dot(p,p.yxz+19.19);return fract((p.xxy+p.yxx)*p.zyx)*2.-1.;}\n'+
 'void main(){vec3 c=center;float k=1.-uAsm;vec3 hd=h3(center*3.1);c+=normalize(hd+vec3(0.,0.6,0.))*k*k*3.2;c.y+=sin(uTime*1.4+center.x*6.)*0.02*k;\n'+
 ' vec4 cam=modelViewMatrix*vec4(c,1.);vec4 pos2d=projectionMatrix*cam;\n'+
 ' mat3 V=mat3(covA.x,covA.y,covA.z,covA.y,covB.x,covB.y,covA.z,covB.y,covB.z);float z=cam.z;\n'+
 ' mat3 J=mat3(focal.x/-z,0.,0., 0.,focal.y/-z,0., focal.x*cam.x/(z*z),focal.y*cam.y/(z*z),0.);\n'+
 ' mat3 W=mat3(modelViewMatrix);mat3 T=J*W;mat3 cov2=T*V*tr3(T);\n'+
 ' float a=cov2[0][0]+0.3,b=cov2[0][1],d=cov2[1][1]+0.3;float mid=(a+d)/2.,rad=length(vec2((a-d)/2.,b));float l1=mid+rad,l2=max(mid-rad,0.1);\n'+
 ' vec2 v1=vec2(b,l1-a);float vl=dot(v1,v1);if(vl<1e-12||vl!=vl){v1=a>=d?vec2(1.,0.):vec2(0.,1.);}else{v1=v1*inversesqrt(vl);}vec2 maj=min(sqrt(2.*l1),1024.)*v1,mnr=min(sqrt(2.*l2),1024.)*vec2(-v1.y,v1.x);\n'+
 ' if(uPoint>0.5){maj=vec2(1.3,0.);mnr=vec2(0.,1.3);}\n'+
 ' vColor=vec4(color.rgb,color.a*(uPoint>0.5?1.:1.));vPos=corner;\n'+
 ' vec2 ndc=pos2d.xy/pos2d.w+(corner.x*maj+corner.y*mnr)*2./viewport;gl_Position=vec4(ndc,pos2d.z/pos2d.w,1.);}';
var SPLAT_FS='precision highp float;varying vec4 vColor;varying vec2 vPos;uniform float uPoint;void main(){float A=-dot(vPos,vPos);if(A<-4.)discard;float B=exp(A)*vColor.a;if(uPoint>0.5)B=A>-1.?1.:0.;if(B<1./255.)discard;gl_FragColor=vec4(vColor.rgb*B,B);}';

function makeSplatMesh(S){var g=new THREE.InstancedBufferGeometry();g.setAttribute('corner',new THREE.Float32BufferAttribute([-2,-2,2,-2,2,2,-2,2],2));g.setIndex([0,1,2,0,2,3]);
  var at={center:3,color:4,covA:3,covB:3},src={center:S.C,color:S.COL,covA:S.CA,covB:S.CB},buf={};
  Object.keys(at).forEach(function(k){buf[k]=new Float32Array(src[k].length);var a=new THREE.InstancedBufferAttribute(buf[k],at[k]);a.setUsage(THREE.DynamicDrawUsage);g.setAttribute(k,a);});
  g.instanceCount=S.n;g.boundingSphere=new THREE.Sphere(new THREE.Vector3(),100);
  var mat=new THREE.RawShaderMaterial({vertexShader:SPLAT_VS,fragmentShader:SPLAT_FS,uniforms:{viewport:{value:new THREE.Vector2(1,1)},focal:{value:new THREE.Vector2(1,1)},uAsm:{value:0},uPoint:{value:0},uTime:{value:0}},
    transparent:true,side:THREE.DoubleSide,depthWrite:false,depthTest:true,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.OneFactor,blendDstAlpha:THREE.OneMinusSrcAlphaFactor});
  var mesh=new THREE.Mesh(g,mat);mesh.frustumCulled=false;
  var depth=new Float32Array(S.n),keys=new Uint32Array(S.n),order=new Uint32Array(S.n),counts=new Uint32Array(65536),starts=new Uint32Array(65536);
  mesh.userData.sort=function(mv){var e=mv.elements,mn=1e9,mx=-1e9,i;for(i=0;i<S.n;i++){var d=e[2]*S.C[i*3]+e[6]*S.C[i*3+1]+e[10]*S.C[i*3+2];depth[i]=d;if(d<mn)mn=d;if(d>mx)mx=d;}
    var sc=65535/(mx-mn||1);counts.fill(0);for(i=0;i<S.n;i++){keys[i]=((depth[i]-mn)*sc)|0;counts[keys[i]]++;}
    starts[0]=0;for(i=1;i<65536;i++)starts[i]=starts[i-1]+counts[i-1];for(i=0;i<S.n;i++)order[starts[keys[i]]++]=i;   // ascending view-z = farthest first
    for(i=0;i<S.n;i++){var j=order[i];buf.center[i*3]=S.C[j*3];buf.center[i*3+1]=S.C[j*3+1];buf.center[i*3+2]=S.C[j*3+2];
      buf.color[i*4]=S.COL[j*4];buf.color[i*4+1]=S.COL[j*4+1];buf.color[i*4+2]=S.COL[j*4+2];buf.color[i*4+3]=S.COL[j*4+3];
      buf.covA[i*3]=S.CA[j*3];buf.covA[i*3+1]=S.CA[j*3+1];buf.covA[i*3+2]=S.CA[j*3+2];buf.covB[i*3]=S.CB[j*3];buf.covB[i*3+1]=S.CB[j*3+1];buf.covB[i*3+2]=S.CB[j*3+2];}
    Object.keys(at).forEach(function(k){g.attributes[k].needsUpdate=true;});};
  return mesh;}

function SplatPage(){var mount=R.useRef(null),stat=R.useRef(null);var s=R.useState(0),obj=s[0],setObj=s[1];var s2=R.useState(false),pts=s2[0],setPts=s2[1];var s3=R.useState(true),spin=s3[0],setSpin=s3[1];var s4=R.useState(0),rb=s4[0],setRb=s4[1];
  var ctl=R.useRef({});ctl.current.pts=pts;ctl.current.spin=spin;ctl.current.rb=rb;
  useThree(mount,function(host){var H=620,k=makeRenderer(host,H),r=k.r,W=k.W;r.setClearColor(0x000000,0);
    var scene=new THREE.Scene();var cam=new THREE.PerspectiveCamera(32,W/H,0.05,100);var st={yaw:0.0,pitch:0.14,dist:4.6*k.fit,user:0};orbit(r.domElement,st);
    r.domElement.addEventListener('wheel',function(){st.dist=clamp(st.dist,1.2,12);});k.onResize(function(w,h){cam.aspect=w/h;cam.updateProjectionMatrix();W=w;});
    var O=WONDER_SPLATS[obj],alive=true,raf,mesh=null,turn=new THREE.Group();scene.add(turn);var tg=new THREE.Vector3();
    var plinth=new THREE.Mesh(new THREE.CylinderGeometry(1.25,1.32,0.5,64),new THREE.MeshStandardMaterial({color:0x2b2f36,roughness:0.6,metalness:0.1}));scene.add(plinth);
    scene.add(new THREE.HemisphereLight(0xffffff,0x222222,1.0));var dl=new THREE.DirectionalLight(0xffffff,1.6);dl.position.set(2,5,3);scene.add(dl);
    if(stat.current)stat.current.textContent='decompressing '+fmt(O.n)+' Gaussians…';
    gunzip(b64ToBytes(O.b64)).then(function(buf){if(!alive)return;var t0=performance.now();var S=decodeSplats(O,buf);
      // frame: centre + normalise to ~2 units tall
      var mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];for(var i=0;i<S.n;i++)for(var a=0;a<3;a++){var v=S.C[i*3+a];if(S.COL[i*4+3]>0.25){if(v<mn[a])mn[a]=v;if(v>mx[a])mx[a]=v;}}
      var sz=Math.max(mx[0]-mn[0],mx[1]-mn[1],mx[2]-mn[2]),sc=1.75/sz,cx=(mn[0]+mx[0])/2,cz=(mn[2]+mx[2])/2;
      for(i=0;i<S.n;i++){S.C[i*3]=(S.C[i*3]-cx)*sc;S.C[i*3+1]=(S.C[i*3+1]-mn[1])*sc;S.C[i*3+2]=(S.C[i*3+2]-cz)*sc;for(a=0;a<3;a++){S.CA[i*3+a]*=sc*sc;S.CB[i*3+a]*=sc*sc;}}
      var hgt=(mx[1]-mn[1])*sc;plinth.position.y=-0.25;tg.set(0,hgt*0.5,0);
      mesh=makeSplatMesh(S);turn.add(mesh);mesh.userData.born=performance.now();
      if(stat.current)stat.current.innerHTML='<b>'+fmt(S.n)+'</b> anisotropic 3D Gaussians · decoded in '+fmt(performance.now()-t0)+' ms · depth-sorted on the CPU each view change';});
    var lastSort=new THREE.Matrix4(),lastRb=0,fcount=0,ft=performance.now(),fps=0;
    function frame(now){if(!alive)return;raf=requestAnimationFrame(frame);var c=ctl.current;
      if(c.spin&&now-st.user>2500)st.yaw+=0.0045;placeCam(cam,st,tg);
      if(mesh){if(c.rb!==lastRb){lastRb=c.rb;mesh.userData.born=now;}var u=mesh.material.uniforms;u.uAsm.value=ease(clamp((now-mesh.userData.born)/2600,0,1));u.uPoint.value=c.pts?1:0;u.uTime.value=now/1000;
        var pr=r.getPixelRatio(),Wp=W*pr,Hp=H*pr;u.viewport.value.set(Wp,Hp);u.focal.value.set(cam.projectionMatrix.elements[0]*Wp/2,cam.projectionMatrix.elements[5]*Hp/2);
        mesh.updateMatrixWorld();cam.updateMatrixWorld();var mv=new THREE.Matrix4().multiplyMatrices(cam.matrixWorldInverse,mesh.matrixWorld);
        var e=mv.elements,l=lastSort.elements;if(Math.abs(e[2]*l[2]+e[6]*l[6]+e[10]*l[10])<0.9995||!mesh.userData.sorted){mesh.userData.sorted=true;mesh.userData.sort(mv);lastSort.copy(mv);}}
      r.render(scene,cam);fcount++;if(now-ft>1000){fps=fcount*1000/(now-ft);fcount=0;ft=now;if(fpsEl)fpsEl.textContent=fmt(fps)+' fps';}}
    var fpsEl=el('div','position:absolute;right:14px;bottom:12px;font:600 11px '+MONO+';color:#9fb0c0;pointer-events:none');host.appendChild(fpsEl);
    raf=requestAnimationFrame(frame);
    return {dispose:function(){alive=false;k.stop();cancelAnimationFrame(raf);if(mesh){mesh.geometry.dispose();mesh.material.dispose();}fpsEl.remove();r.dispose();r.domElement.remove();}};},[obj]);
  var O=WONDER_SPLATS[obj];
  return R.createElement('div',null,
    R.createElement(Header,{tag:VH_TAG,sheet:'WONDER 4 OF 5',title:'Gaussian Splats: museum objects as clouds of 3D Gaussians',sub:'Gaussian splatting is the photoreal 3D format behind today’s scan-to-3D tools. Each object here is about 32,000 coloured, oriented, semi-transparent ellipsoids, depth-sorted and blended by a WebGL splat renderer written for this page (no splat library). Drag to orbit, scroll to zoom, and toggle POINTS to see the raw Gaussian centres.'}),
    R.createElement(Stage,{bg:'radial-gradient(ellipse at 50% 38%, #3a404a 0%, #1b1e24 55%, #0d0f12 100%)',border:'#2a2f37'},
      R.createElement('div',{ref:mount,style:{position:'relative',width:'100%',height:620}}),
      vhRow(WONDER_SPLATS.map(function(o,i){return vhChip(o.title.length>30?o.title.slice(0,28)+'…':o.title,obj===i,function(){setObj(i);},true);}),{left:16,top:14,right:16}),
      vhRow([vhChip('POINTS',pts,function(){setPts(!pts);},true),vhChip('TURNTABLE',spin,function(){setSpin(!spin);},true),vhChip('↻ ASSEMBLE',false,function(){setRb(rb+1);},true)],{left:16,top:52}),
      R.createElement('div',{style:{position:'absolute',left:16,bottom:14,maxWidth:460,padding:'12px 14px',borderRadius:8,background:'rgba(245,240,230,0.94)',color:'#1d1d1d',font:'12px '+FONT,boxShadow:'0 4px 18px rgba(0,0,0,.35)'}},
        R.createElement('div',{style:{font:'700 15px '+FONT}},O.title),R.createElement('div',{style:{marginTop:2,color:'#555'}},[O.culture,O.date].filter(Boolean).join(' · ')),
        R.createElement('div',{style:{marginTop:2,color:'#555'}},O.medium),R.createElement('div',{style:{marginTop:6,font:'600 10.5px '+MONO,color:'#7a5a2a'}},'THE MET · '+O.dept.toUpperCase()+' · OBJECT '+O.id),
        R.createElement('div',{ref:stat,style:{marginTop:6,fontSize:11,color:'#444'}}))),
    R.createElement(Card,null,R.createElement('b',null,'Source and honesty note. '),'Splats come from “The Met in 3D” (huggingface.co/datasets/cfahlgren1/met-splats-ply, CC0). Each was generated by the Idol image-to-3D model from ONE Met Open Access photo (CC0), so the back of every object is the model’s guess, not a scan. Packed here at 17 bytes per Gaussian and gzip-inlined because the page has no network.'));}
