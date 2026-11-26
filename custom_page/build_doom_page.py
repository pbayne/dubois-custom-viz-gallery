#!/usr/bin/env python3
"""Gallery V — three.js: DOOM (1993, shareware episode) running as WebAssembly inside a
Databricks AI/BI custom page, rendered onto the screen of a 3D CRT monitor in three.js.

How it fits the sandbox:
  - CSP `connect-src 'none'` -> no fetch. The DOOM wasm (doomgeneric-style build from
    diekmann/wasm-fizzbuzz via the MIT `wasm-doom` npm package; shareware DOOM1.WAD is embedded
    in the binary) is shipped INSIDE the page as gzip+base64 and decompressed in-browser with
    DecompressionStream, then WebAssembly.instantiate(bytes) — allowed by `script-src 'unsafe-eval'`.
  - three.js r187 inlined (vendor/three-r187.iife.min.js). Each DOOM frame (640x400 RGBA in wasm
    memory) is copied to a canvas -> CanvasTexture on the CRT screen mesh.
  - Click the panel to focus, then: arrows move/turn, Ctrl fire, Space open, Enter menu,
    Shift run, Alt+arrows strafe, 1-7 weapons. Drag outside the screen to orbit the monitor.

Usage: python3 build_doom_page.py --profile P --warehouse W   |   --emit-js out.js
The shareware WAD is freely redistributable under id Software's shareware terms; the engine is GPL.
"""
import argparse, base64, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

CODE = r"""
var R=require('react');
var FONT='DM Sans, Inter, system-ui, sans-serif';
function b64ToBytes(s){var bin=atob(s),n=bin.length,u=new Uint8Array(n);for(var i=0;i<n;i++)u[i]=bin.charCodeAt(i);return u;}
function gunzip(u){var ds=new DecompressionStream('gzip');return new Response(new Blob([u]).stream().pipeThrough(ds)).arrayBuffer();}
function mapKey(k){switch(k){case 8:return 127;case 17:return 157;case 18:return 184;case 16:return 182;case 37:return 172;case 38:return 173;case 39:return 174;case 40:return 175;case 27:return 27;case 13:return 13;case 32:return 32;
  default:if(k>=65&&k<=90)return k+32;if(k>=112&&k<=123)return k+75;return k;}}

function DoomPanel(){var mount=R.useRef(null);var st=R.useState('Decompressing DOOM (2.1 MB)…'),status=st[0],setStatus=st[1];
  R.useEffect(function(){var host=mount.current,alive=true,raf,renderer,cleanupKeys=function(){};
    var W=host.clientWidth||900,H=560;
    renderer=new THREE.WebGLRenderer({antialias:true});renderer.setPixelRatio(Math.min(2,window.devicePixelRatio||1));renderer.setSize(W,H);
    renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.shadowMap.enabled=true;host.appendChild(renderer.domElement);
    renderer.domElement.tabIndex=0;renderer.domElement.style.outline='none';renderer.domElement.style.borderRadius='12px';
    var scene=new THREE.Scene();
    var cam=new THREE.PerspectiveCamera(36,W/H,0.1,100);
    // --- DOOM framebuffer -> canvas texture
    var fb=document.createElement('canvas');fb.width=640;fb.height=400;var fctx=fb.getContext('2d');fctx.fillStyle='#000';fctx.fillRect(0,0,640,400);
    fctx.fillStyle='#b11';fctx.font='bold 40px monospace';fctx.textAlign='center';fctx.fillText('LOADING DOOM…',320,210);
    var tex=new THREE.CanvasTexture(fb);tex.colorSpace=THREE.NoColorSpace;tex.minFilter=THREE.LinearFilter;tex.magFilter=THREE.NearestFilter;
    // --- Retro beige CRT monitor (early-90s PC style) ---
    var mon=new THREE.Group();scene.add(mon);
    function plasticTex(){var c=document.createElement('canvas');c.width=c.height=256;var x=c.getContext('2d');x.fillStyle='#d9d0b8';x.fillRect(0,0,256,256);
      for(var i=0;i<9000;i++){var v=200+Math.random()*30|0;x.fillStyle='rgba('+v+','+(v-8)+','+(v-30)+',0.35)';x.fillRect(Math.random()*256,Math.random()*256,1,1);}var t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(3,3);t.colorSpace=THREE.SRGBColorSpace;return t;}
    var ptex=plasticTex();
    var beige=new THREE.MeshStandardMaterial({color:0xe6dcc2,map:ptex,roughness:0.62,metalness:0.0});
    var beigeDark=new THREE.MeshStandardMaterial({color:0xbfb497,map:ptex,roughness:0.7});
    var charcoal=new THREE.MeshStandardMaterial({color:0x2b2a28,roughness:0.5});
    function rbox(w,h,d,r,mat){var sh=new THREE.Shape();var x=-w/2,y=-h/2;sh.moveTo(x+r,y);sh.lineTo(x+w-r,y);sh.quadraticCurveTo(x+w,y,x+w,y+r);sh.lineTo(x+w,y+h-r);sh.quadraticCurveTo(x+w,y+h,x+w-r,y+h);sh.lineTo(x+r,y+h);sh.quadraticCurveTo(x,y+h,x,y+h-r);sh.lineTo(x,y+r);sh.quadraticCurveTo(x,y,x+r,y);
      var g=new THREE.ExtrudeGeometry(sh,{depth:d,bevelEnabled:true,bevelSize:0.06,bevelThickness:0.06,bevelSegments:4,curveSegments:10});g.translate(0,0,-d/2);var m=new THREE.Mesh(g,mat);m.castShadow=true;m.receiveShadow=true;return m;}
    // front bezel with a screen-shaped hole
    var bw=4.0,bh=3.25,sw=3.05,sh2=2.2,sy=0.18;var bez=new THREE.Shape();(function(){var x=-bw/2,y=-bh/2,r=0.28;bez.moveTo(x+r,y);bez.lineTo(x+bw-r,y);bez.quadraticCurveTo(x+bw,y,x+bw,y+r);bez.lineTo(x+bw,y+bh-r);bez.quadraticCurveTo(x+bw,y+bh,x+bw-r,y+bh);bez.lineTo(x+r,y+bh);bez.quadraticCurveTo(x,y+bh,x,y+bh-r);bez.lineTo(x,y+r);bez.quadraticCurveTo(x,y,x+r,y);
      var hole=new THREE.Path();var hx=-sw/2,hy=sy-sh2/2,hr=0.22;hole.moveTo(hx+hr,hy);hole.lineTo(hx+sw-hr,hy);hole.quadraticCurveTo(hx+sw,hy,hx+sw,hy+hr);hole.lineTo(hx+sw,hy+sh2-hr);hole.quadraticCurveTo(hx+sw,hy+sh2,hx+sw-hr,hy+sh2);hole.lineTo(hx+hr,hy+sh2);hole.quadraticCurveTo(hx,hy+sh2,hx,hy+sh2-hr);hole.lineTo(hx,hy+hr);hole.quadraticCurveTo(hx,hy,hx+hr,hy);bez.holes.push(hole);})();
    var bezG=new THREE.ExtrudeGeometry(bez,{depth:0.32,bevelEnabled:true,bevelSize:0.07,bevelThickness:0.08,bevelSegments:5,curveSegments:12});var bezel=new THREE.Mesh(bezG,beige);bezel.position.z=0.1;bezel.castShadow=true;mon.add(bezel);
    // inner recessed charcoal frame around the tube
    var inner=rbox(sw+0.12,sh2+0.12,0.25,0.2,charcoal);inner.position.set(0,sy,-0.22);mon.add(inner);
    // main housing (tapered tube body)
    var house=rbox(3.85,3.1,1.6,0.3,beige);house.position.set(0,0.02,-0.85);mon.add(house);
    var tube=new THREE.Mesh(new THREE.CylinderGeometry(1.05,1.55,1.9,4,1),beige);tube.rotation.x=Math.PI/2;tube.rotation.y=Math.PI/4;tube.scale.set(1.25,1,1.0);tube.position.set(0,0.12,-2.45);tube.castShadow=true;mon.add(tube);
    var cap=rbox(1.35,1.05,0.35,0.15,beigeDark);cap.position.set(0,0.12,-3.4);mon.add(cap);
    // vent slots on top
    for(var v=0;v<11;v++){var slot=new THREE.Mesh(new THREE.BoxGeometry(0.06,0.03,0.9),charcoal);slot.position.set(-1.0+v*0.2,1.6,-1.25);mon.add(slot);}
    // control strip under the screen: badge, knobs, power button, LED
    var strip=new THREE.Mesh(new THREE.BoxGeometry(3.4,0.34,0.06),beigeDark);strip.position.set(0,-1.24,0.47);mon.add(strip);
    function badge(){var c=document.createElement('canvas');c.width=640;c.height=96;var x=c.getContext('2d');x.clearRect(0,0,640,96);
      x.save();x.translate(14,10);x.scale(3.15,3.15);x.fillStyle='#FF3621';x.fill(new Path2D(DBX_LOGO_PATH));x.restore();
      x.font='700 54px "DM Sans", Helvetica, Arial, sans-serif';x.fillStyle='#4a4334';x.textBaseline='middle';x.fillText('databricks',104,50);
      var t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;}
    var logo=new THREE.Mesh(new THREE.PlaneGeometry(1.45,0.22),new THREE.MeshBasicMaterial({map:badge(),transparent:true}));logo.position.set(-0.85,-1.24,0.505);mon.add(logo);
    [0.55,0.85].forEach(function(x){var k=new THREE.Mesh(new THREE.CylinderGeometry(0.075,0.085,0.09,20),charcoal);k.rotation.x=Math.PI/2;k.position.set(x,-1.24,0.52);mon.add(k);});
    var pwr=new THREE.Mesh(new THREE.BoxGeometry(0.26,0.16,0.08),beigeDark);pwr.position.set(1.25,-1.24,0.52);mon.add(pwr);
    var led=new THREE.Mesh(new THREE.SphereGeometry(0.035,12,12),new THREE.MeshBasicMaterial({color:0x22ff55}));led.position.set(1.52,-1.24,0.51);mon.add(led);
    // CRT glass: bulging tube with scanlines / barrel distortion / vignette / phosphor glow in a shader
    var scrGeo=new THREE.PlaneGeometry(sw,sh2,48,32);var pp=scrGeo.attributes.position;for(var i=0;i<pp.count;i++){var x=pp.getX(i),y=pp.getY(i);pp.setZ(i,0.16-0.07*(x*x/2.3+y*y/1.2));}scrGeo.computeVertexNormals();
    var crtMat=new THREE.ShaderMaterial({uniforms:{map:{value:tex},t:{value:0}},toneMapped:false,
      vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}',
      fragmentShader:'uniform sampler2D map;uniform float t;varying vec2 vUv;'+
        'vec2 barrel(vec2 uv){vec2 c=uv*2.-1.;c*=1.+0.06*dot(c,c);return c*.5+.5;}'+
        'void main(){vec2 uv=barrel(vUv);if(uv.x<0.||uv.x>1.||uv.y<0.||uv.y>1.){gl_FragColor=vec4(0.02,0.025,0.02,1.);return;}'+
        'float ab=0.0016;vec3 col=vec3(texture2D(map,uv+vec2(ab,0.)).r,texture2D(map,uv).g,texture2D(map,uv-vec2(ab,0.)).b);'+
        'float scan=0.82+0.18*sin(uv.y*400.*3.14159);float mask=0.92+0.08*sin(gl_FragCoord.x*2.094);'+
        'vec2 d=vUv-.5;float vig=1.0-0.75*smoothstep(0.28,0.78,length(d*vec2(1.0,1.15)));float flick=0.985+0.015*sin(t*60.);'+
        'col=col*scan*mask*vig*flick*1.35+vec3(0.012,0.02,0.014);gl_FragColor=vec4(clamp(col,0.,1.),1.);}'});
    var screen=new THREE.Mesh(scrGeo,crtMat);screen.position.set(0,sy,0.14);mon.add(screen);
    var glass=new THREE.Mesh(scrGeo,new THREE.MeshPhysicalMaterial({color:0xffffff,transparent:true,opacity:0.07,roughness:0.03,metalness:0,clearcoat:1,clearcoatRoughness:0.05}));glass.position.set(0,sy,0.15);mon.add(glass);
    // tilt-swivel stand
    var neck=new THREE.Mesh(new THREE.CylinderGeometry(0.55,0.75,0.35,32),beigeDark);neck.position.set(0,-1.78,-0.8);neck.castShadow=true;mon.add(neck);
    var foot=new THREE.Mesh(new THREE.CylinderGeometry(1.35,1.45,0.14,40),beige);foot.scale.z=0.75;foot.position.set(0,-2.0,-0.8);foot.castShadow=true;foot.receiveShadow=true;mon.add(foot);
    mon.position.y=0.55;
    // desk (wood) + keyboard silhouette
    function woodTex(){var c=document.createElement('canvas');c.width=512;c.height=512;var x=c.getContext('2d');var g=x.createLinearGradient(0,0,512,0);g.addColorStop(0,'#4a3220');g.addColorStop(1,'#5c3f28');x.fillStyle=g;x.fillRect(0,0,512,512);
      for(var i=0;i<140;i++){x.strokeStyle='rgba(30,18,8,'+(0.08+Math.random()*0.12)+')';x.lineWidth=1+Math.random()*2;x.beginPath();var y0=Math.random()*512;x.moveTo(0,y0);for(var X=0;X<=512;X+=32)x.lineTo(X,y0+Math.sin(X/60+i)*6);x.stroke();}var t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(4,4);t.colorSpace=THREE.SRGBColorSpace;return t;}
    var desk=new THREE.Mesh(new THREE.PlaneGeometry(30,30),new THREE.MeshStandardMaterial({map:woodTex(),roughness:0.72}));desk.rotation.x=-Math.PI/2;desk.position.y=-1.53;desk.receiveShadow=true;scene.add(desk);
    var kb=rbox(3.4,0.9,0.12,0.08,beige);kb.rotation.x=-Math.PI/2+0.08;kb.position.set(0,-1.43,1.75);scene.add(kb);
    for(var r=0;r<4;r++)for(var c=0;c<14;c++){var key2=new THREE.Mesh(new THREE.BoxGeometry(0.19,0.06,0.16),c%13===0?beigeDark:new THREE.MeshStandardMaterial({color:0xf0e9d6,roughness:0.6}));key2.position.set(-1.4+c*0.215,-1.33,1.48+r*0.19);key2.castShadow=true;scene.add(key2);}
    scene.background=new THREE.Color(0x15130f);scene.fog=new THREE.Fog(0x15130f,10,26);
    // lights: warm desk lamp key + soft fill + screen glow that follows DOOM's average color
    scene.add(new THREE.HemisphereLight(0xfff1d6,0x2a1d10,0.85));
    var key=new THREE.SpotLight(0xffe2b8,90,24,0.55,0.55);key.position.set(-5,6,6);key.castShadow=true;key.shadow.mapSize.set(1024,1024);scene.add(key);
    var rim=new THREE.DirectionalLight(0x9fb6ff,0.6);rim.position.set(5,3,-4);scene.add(rim);
    var glow=new THREE.PointLight(0xff3311,7,7);glow.position.set(0,0.7,1.8);scene.add(glow);
    // orbit by dragging (outside DOOM key focus semantics)
    var yaw=-0.25,pitch=0.05,drag=null;function placeCam(){cam.position.set(Math.sin(yaw)*7.2,0.9+pitch*5,Math.cos(yaw)*7.2);cam.lookAt(0,0.25,0);}placeCam();
    renderer.domElement.addEventListener('pointerdown',function(e){renderer.domElement.focus();drag=[e.clientX,e.clientY,yaw,pitch];});
    window.addEventListener('pointerup',function(){drag=null;});
    renderer.domElement.addEventListener('pointermove',function(e){if(!drag)return;yaw=drag[2]-(e.clientX-drag[0])*0.005;pitch=Math.max(-0.2,Math.min(0.35,drag[3]+(e.clientY-drag[1])*0.003));placeCam();});
    // render loop
    var tAcc=0,samp=0;
    function frame(t){if(!alive)return;raf=requestAnimationFrame(frame);
      if(doom){try{doom.exports.doom_loop_step();}catch(e){}}
      led.material.color.setHex(Math.floor(t/500)%2?0x22ff55:0x118833);crtMat.uniforms.t.value=t/1000;
      renderer.render(scene,cam);}
    raf=requestAnimationFrame(frame);
    // boot DOOM
    var doom=null,memory=new WebAssembly.Memory({initial:108});
    function draw(ptr){var px=new Uint8ClampedArray(memory.buffer,ptr,640*400*4);fctx.putImageData(new ImageData(new Uint8ClampedArray(px),640,400),0,0);tex.needsUpdate=true;
      if((samp++&7)===0){var r=0,g=0,b=0;for(var i=0;i<px.length;i+=4*997){r+=px[i];g+=px[i+1];b+=px[i+2];}var n=px.length/(4*997);glow.color.setRGB(r/n/255+0.05,g/n/255+0.02,b/n/255+0.02);}}
    var noop=function(){};
    gunzip(b64ToBytes(DOOM_WASM_GZ_B64)).then(function(buf){if(!alive)return;setStatus('Instantiating WebAssembly…');
      return WebAssembly.instantiate(buf,{js:{js_console_log:noop,js_stdout:noop,js_stderr:noop,js_draw_screen:draw,js_milliseconds_since_start:function(){return performance.now();}},env:{memory:memory}});
    }).then(function(res){if(!alive||!res)return;doom=res.instance;doom.exports.main();
      setStatus('Running — click the screen, then arrows / Ctrl fire / Space use / Enter menu / Esc · drag to orbit');
      var kd=function(e){if(document.activeElement!==renderer.domElement)return;doom.exports.add_browser_event(0,mapKey(e.keyCode));e.preventDefault();};
      var ku=function(e){if(document.activeElement!==renderer.domElement)return;doom.exports.add_browser_event(1,mapKey(e.keyCode));e.preventDefault();};
      window.addEventListener('keydown',kd);window.addEventListener('keyup',ku);cleanupKeys=function(){window.removeEventListener('keydown',kd);window.removeEventListener('keyup',ku);};
    }).catch(function(e){setStatus('FAILED: '+String(e&&e.message||e));});
    return function(){alive=false;cancelAnimationFrame(raf);cleanupKeys();try{renderer.dispose();}catch(_){}};},[]);
  return R.createElement('div',null,
    R.createElement('div',{style:{font:'12px ui-monospace,monospace',color:status.indexOf('FAILED')===0?'#DD2C4D':'#5F7281',margin:'0 0 8px'}},status),
    R.createElement('div',{ref:mount,style:{width:'100%',minHeight:560}}));}

function App(){return R.createElement('div',{style:{padding:26,fontFamily:FONT,background:'#F5F7FA',color:'#11171C'}},
  R.createElement('div',{style:{borderLeft:'6px solid #DD2C4D',paddingLeft:14,marginBottom:16}},
    R.createElement('h1',{style:{margin:0,fontSize:24}},'Du Bois Custom-Viz Gallery V — three.js · DOOM'),
    R.createElement('p',{style:{margin:'4px 0 0',color:'#5F7281',fontSize:13}},'DOOM (1993, shareware E1) compiled to WebAssembly, running inside an AI/BI custom page, textured onto a 3D CRT in three.js r'+THREE.REVISION+'. No network: the 6.8 MB wasm ships gzip+base64 inside the page.')),
  R.createElement('div',{style:{background:'#fff',border:'1px solid #E8ECF0',borderRadius:12,padding:14}},R.createElement(DoomPanel)));}
module.exports.default=App;
"""


def page_code():
    three = open(os.path.join(HERE, "vendor", "three-r187.iife.min.js"), encoding="utf-8").read()
    wasm = base64.b64encode(open(os.path.join(HERE, "vendor", "doom.wasm.gz"), "rb").read()).decode()
    return ("/** @custom-page-source jsx */\n"
            "var THREE=(function(){var module={exports:{}},exports=module.exports,define=undefined;\n" + three +
            "\n;return THREE;})();\nvar DBX_LOGO_PATH='M.95 14.184L12 20.403l9.919-5.55v2.21L12 22.662l-10.484-5.96-.565.308v.77L12 24l11.05-6.218v-4.317l-.515-.309L12 19.118l-9.867-5.653v-2.21L12 16.805l11.05-6.218V6.32l-.515-.308L12 11.974 2.647 6.681 12 1.388l7.76 4.368.668-.411v-.566L12 0 .95 6.27v.72L12 13.207l9.919-5.55v2.26L12 15.52 1.516 9.56l-.565.308Z';\nvar DOOM_WASM_GZ_B64='" + wasm + "';\n" + CODE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile"); ap.add_argument("--warehouse"); ap.add_argument("--parent-path")
    ap.add_argument("--name", default="Du Bois Custom-Viz Gallery V — three.js (DOOM)")
    ap.add_argument("--emit-js")
    a = ap.parse_args()
    code = page_code()
    if a.emit_js:
        open(a.emit_js, "w").write(code); print("wrote", len(code) // 1024, "KB"); return
    from deploy_custom_page import custom_page_widget, deploy
    did, url = deploy(a.name, [{"name": "doom", "displayName": "DOOM (three.js + WebAssembly)",
                                "widgets": [custom_page_widget("w_doom", code, required_modules=[], w=12, h=22)]}],
                      a.profile, a.warehouse, a.parent_path, publish=True)
    print("DASHBOARD_ID", did); print("PUBLISHED_URL", url)


if __name__ == "__main__":
    main()
