#!/usr/bin/env python3
"""Gallery V-d — Retro PC: a real x86 PC emulator (v86, WebAssembly) booting real operating systems
onto the beige three.js CRT from the DOOM page, next to a tower PC with blinking drive LEDs.

Bootable disks (pick a floppy on the desk, or a button above the scene):
  - KolibriOS   1.44 MB floppy — full GUI desktop with apps and games (mouse + keyboard)
  - FreeDOS     720 KB floppy  — DOS prompt; try `invaders`, `snake`, `tetris`
  - Linux       6.4 MB ISO     — Buildroot Linux kernel boot to a root shell
  - OpenGEM     GPL-2 GEM desktop (Digital Research, 1985; OpenGEM 7-RC3a from the FreeDOS 1.4 repo):
                A: = the FreeDOS floppy, AUTOEXEC.BAT patched in memory to load CTMOUSE and run GEM from B:,
                B: = 2.88 MB disk with GEMAPPS (VGA fonts only). See vendor/v86/OPENGEM.LSM + OPENGEM_LICENSE.TXT.
Disk images come from the v86 project's demo images (copy.sh/v86); v86 itself is BSD-2-Clause,
SeaBIOS/VGABIOS are LGPL. Everything is inlined gzip+base64 (CSP connect-src 'none').

How it works in the sandbox:
  - The AI/BI sandbox defines a `process` global, so v86 takes its Node path (global.setImmediate ->
    'render: global.setImmediate is not a function'). The wrapper shadows `process` as undefined.
  - The sandbox also blocks blob: Workers, which v86 uses as its tick timer, so the boot hangs silently.
    The wrapper passes a main-thread MessageChannel stand-in as `Worker`.
  - v86's screen adapter renders into a hidden container with use_graphical_text, so even text mode
    paints a <canvas>; each frame we drawImage it onto the CRT texture.
  - v86's own mouse adapter is disabled; we raycast the 3D screen and send PS/2 deltas/clicks on the
    emulator bus. The keyboard adapter is enabled only while the 3D canvas has focus.

Usage: python3 build_retro_pc_page.py --images DIR [--profile P --warehouse W | --emit-js out.js]
  DIR must hold v86.wasm, libv86.js, seabios.bin, vgabios.bin, kolibri.img, freedos722.img, linux.iso
  (npm i v86; curl the images from https://i.copy.sh/ and the BIOSes from github.com/copy/v86/bios).
"""
import argparse, base64, gzip, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_doom_page as doom  # reuse the beige CRT monitor + desk scene

_start = doom.CODE.index("    // --- Retro beige CRT monitor")
_end = doom.CODE.index("    // orbit by dragging")
MONITOR = doom.CODE[_start:_end]
# brighter home-office backdrop instead of the dark void
for a, b in [("scene.background=new THREE.Color(0x15130f);scene.fog=new THREE.Fog(0x15130f,10,26);",
              "scene.background=new THREE.Color(0xdcd6ca);scene.fog=new THREE.Fog(0xdcd6ca,13,32);"),
             ("scene.add(new THREE.HemisphereLight(0xfff1d6,0x2a1d10,0.85));",
              "scene.add(new THREE.HemisphereLight(0xfff6e6,0x6b5a44,1.25));")]:
    assert MONITOR.count(a) == 1, a
    MONITOR = MONITOR.replace(a, b)
# scanline count follows the emulated display height (fixed 400 lines beat against GEM's 1-px dither = moire)
for a, b in [("uniforms:{map:{value:tex},t:{value:0}}", "uniforms:{map:{value:tex},t:{value:0},lines:{value:600},scanAmp:{value:0.12}}"),
             ("'uniform sampler2D map;uniform float t;", "'uniform sampler2D map;uniform float t;uniform float lines;uniform float scanAmp;"),
             ("'float scan=0.82+0.18*sin(uv.y*400.*3.14159);", "'float scan=1.0-scanAmp+scanAmp*sin(uv.y*lines*3.14159);")]:
    assert MONITOR.count(a) == 1, a
    MONITOR = MONITOR.replace(a, b)

CODE = r"""
var R=require('react');var FONT='DM Sans, Inter, system-ui, sans-serif';
function b64ToBytes(s){var bin=atob(s),n=bin.length,u=new Uint8Array(n);for(var i=0;i<n;i++)u[i]=bin.charCodeAt(i);return u;}
function gunzip(s){return new Response(new Blob([b64ToBytes(s)]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();}
var ALL_OSES=[{id:'KOLIBRI',name:'KolibriOS',sub:'GUI desktop · mouse + keyboard',color:'#2463EB',kind:'fda'},
          {id:'FREEDOS',name:'FreeDOS',sub:'DOS · try invaders, snake, tetris',color:'#2EB88A',kind:'fda'},
          {id:'OPENGEM',name:'OpenGEM',sub:'1985 GEM desktop (GPL) on FreeDOS · windows, icons, mouse',color:'#8E44AD',kind:'fda',fda:'FREEDOS',fdb:'OPENGEM_B'},
          {id:'LINUX',name:'Linux',sub:'kernel boot → root shell',color:'#F69E23',kind:'cdrom'}];
var OSES=ALL_OSES.filter(function(o){return ENABLED.indexOf(o.id)>=0;});
function RetroPC(){var mount=R.useRef(null),hidden=R.useRef(null),api=R.useRef({});
  var s1=R.useState('Click a floppy disk on the desk (or a button) to boot'),status=s1[0],setStatus=s1[1];var s2=R.useState(null),cur=s2[0],setCur=s2[1];
  R.useEffect(function(){var host=mount.current,alive=true,raf,renderer,emu=null,bootSeq=0;
    var W=host.clientWidth||900,H=600;
    renderer=new THREE.WebGLRenderer({antialias:true});renderer.setPixelRatio(Math.min(2,window.devicePixelRatio||1));renderer.setSize(W,H);
    renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.shadowMap.enabled=true;host.appendChild(renderer.domElement);
    var cvs=renderer.domElement;cvs.tabIndex=0;cvs.style.outline='none';cvs.style.borderRadius='12px';cvs.style.display='block';
    var scene=new THREE.Scene();var cam=new THREE.PerspectiveCamera(36,W/H,0.1,100);
    // ---- emulator framebuffer -> CRT texture (fixed 800x600; v86 canvas is scaled into it)
    var fb=document.createElement('canvas');fb.width=800;fb.height=600;var fctx=fb.getContext('2d');
    function idleScreen(t1,t2){if(fb.width!==800){fb.width=800;fb.height=600;tex.dispose&&tex.dispose();}fctx.fillStyle='#000';fctx.fillRect(0,0,800,600);fctx.fillStyle='#c7c7c7';fctx.font='bold 30px monospace';fctx.fillText(t1,60,250);fctx.font='22px monospace';fctx.fillStyle='#8a8a8a';fctx.fillText(t2,60,300);}
    idleScreen('Non-system disk or disk error','Insert a boot floppy and press any key_');
    var tex=new THREE.CanvasTexture(fb);tex.colorSpace=THREE.NoColorSpace;tex.generateMipmaps=true;tex.minFilter=THREE.LinearMipmapLinearFilter;tex.magFilter=THREE.LinearFilter;tex.anisotropy=8;
""" + MONITOR + r"""
    // ---- beige tower PC beside the monitor: floppy slot, CD tray, power + HDD LEDs
    var tower=new THREE.Group();tower.position.set(4.15,-1.53,-0.9);scene.add(tower);
    var tb=rbox(1.55,3.9,3.4,0.08,beige);tb.position.set(0,1.95,0);tower.add(tb);
    var face=new THREE.Mesh(new THREE.BoxGeometry(1.45,3.75,0.08),beigeDark);face.position.set(0,1.95,1.755);tower.add(face);
    function bay(y,h,w){var s=new THREE.Mesh(new THREE.BoxGeometry(w||1.1,h,0.04),charcoal);s.position.set(0,y,1.78);tower.add(s);return s;}
    bay(3.3,0.26);bay(2.95,0.26);var flop=bay(2.45,0.07,0.8);var fbtn=new THREE.Mesh(new THREE.BoxGeometry(0.14,0.08,0.05),beigeDark);fbtn.position.set(0.45,2.33,1.79);tower.add(fbtn);
    for(var i=0;i<9;i++){var vent=new THREE.Mesh(new THREE.BoxGeometry(1.0,0.03,0.04),charcoal);vent.position.set(0,0.4+i*0.11,1.78);tower.add(vent);}
    var pBtn=new THREE.Mesh(new THREE.CylinderGeometry(0.13,0.13,0.06,24),beigeDark);pBtn.rotation.x=Math.PI/2;pBtn.position.set(0,1.75,1.79);tower.add(pBtn);
    var pLed=new THREE.Mesh(new THREE.SphereGeometry(0.04,12,10),new THREE.MeshBasicMaterial({color:0x113311}));pLed.position.set(-0.35,1.5,1.79);tower.add(pLed);
    var hLed=new THREE.Mesh(new THREE.SphereGeometry(0.04,12,10),new THREE.MeshBasicMaterial({color:0x331a00}));hLed.position.set(0.35,1.5,1.79);tower.add(hLed);
    var turbo=document.createElement('canvas');turbo.width=256;turbo.height=64;(function(x){x.fillStyle='#bfb497';x.fillRect(0,0,256,64);x.fillStyle='#4a4334';x.font='700 30px "DM Sans",Arial';x.fillText('486 DX2/66',40,42);})(turbo.getContext('2d'));
    var tl=new THREE.Mesh(new THREE.PlaneGeometry(0.9,0.22),new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(turbo)}));tl.position.set(0,1.15,1.77);tower.add(tl);
    // ---- clickable floppy disks on the desk, one per OS
    var disks=[];
    var DPOS=[[-3.75,-1.5,0.55,0.38],[-3.15,-1.5,1.75,-0.12],[-1.95,-1.51,2.35,0.0],[-2.6,-1.5,1.0,-0.4]];
    OSES.forEach(function(o){var i=o.kind==='cdrom'?2:o.id==='OPENGEM'?3:ALL_OSES.indexOf(o);var g=new THREE.Group();g.position.set(DPOS[i][0],DPOS[i][1],DPOS[i][2]);g.rotation.y=DPOS[i][3];
      scene.add(g);
      var lab=document.createElement('canvas');lab.width=256;lab.height=256;var x=lab.getContext('2d');
      if(o.kind==='cdrom'){x.fillStyle='#dfe3e8';x.beginPath();x.arc(128,128,124,0,7);x.fill();var gr=x.createRadialGradient(128,128,20,128,128,124);gr.addColorStop(0,'rgba(255,255,255,.1)');gr.addColorStop(.6,'rgba(160,190,255,.45)');gr.addColorStop(1,'rgba(255,180,220,.4)');x.fillStyle=gr;x.beginPath();x.arc(128,128,124,0,7);x.fill();
        x.fillStyle='#fff';x.beginPath();x.arc(128,128,18,0,7);x.fill();x.fillStyle=o.color;x.font='800 34px "DM Sans",Arial';x.textAlign='center';x.fillText(o.name.toUpperCase(),128,90);}
      else{x.fillStyle=o.id==='KOLIBRI'?'#1d1a26':o.id==='OPENGEM'?'#5b2a74':'#2b3a8a';x.fillRect(0,0,256,256);x.fillStyle='#c8ccd2';x.fillRect(64,0,128,72);x.fillStyle='#555';x.fillRect(150,10,26,52);
        x.fillStyle='#fbf8f1';x.fillRect(26,104,204,140);x.fillStyle=o.color;x.fillRect(26,104,204,22);x.fillStyle='#1B3139';x.font='800 34px "DM Sans",Arial';x.textAlign='center';x.fillText(o.name,128,172);x.font='500 18px "DM Sans",Arial';x.fillStyle='#5F7281';x.fillText('BOOT DISK',128,206);}
      var tx=new THREE.CanvasTexture(lab);tx.colorSpace=THREE.SRGBColorSpace;tx.anisotropy=8;if(o.kind==='cdrom'){tx.center.set(0.5,0.5);tx.rotation=Math.PI/2;}
      var m=o.kind==='cdrom'?new THREE.Mesh(new THREE.CylinderGeometry(0.62,0.62,0.02,48),[new THREE.MeshStandardMaterial({color:0xcfd4da,metalness:0.6,roughness:0.2}),new THREE.MeshStandardMaterial({map:tx,metalness:0.3,roughness:0.25}),new THREE.MeshStandardMaterial({color:0xcfd4da})])
        :new THREE.Mesh(new THREE.BoxGeometry(0.9,0.03,0.9),[charcoal,charcoal,new THREE.MeshStandardMaterial({map:tx,roughness:0.5}),charcoal,charcoal,charcoal]);
      m.castShadow=true;m.receiveShadow=true;m.userData.os=o.id;g.add(m);disks.push(m);});
    // ---- camera orbit; click floppy = boot; screen = PC mouse
    var yaw=-0.28,pitch=0.08,dist=9.4,drag=null;function placeCam(){cam.position.set(Math.sin(yaw)*dist+0.6,0.9+pitch*6,Math.cos(yaw)*dist);cam.lookAt(0.6,0.0,0);}placeCam();
    var ray=new THREE.Raycaster(),ndc=new THREE.Vector2();function pick(e,objs){var b=cvs.getBoundingClientRect();ndc.set(((e.clientX-b.left)/b.width)*2-1,-((e.clientY-b.top)/b.height)*2+1);ray.setFromCamera(ndc,cam);return ray.intersectObjects(objs,false)[0];}
    var btns=[0,0,0];function sendClick(){if(emu)emu.bus.send('mouse-click',[!!btns[0],!!btns[1],!!btns[2]]);}
    var onScreenDown=false,downXY=null;
    cvs.addEventListener('contextmenu',function(e){e.preventDefault();});
    cvs.addEventListener('pointerdown',function(e){cvs.focus();downXY=[e.clientX,e.clientY];
      if(emu&&pick(e,[screen])){onScreenDown=true;btns[e.button===2?2:e.button===1?1:0]=1;sendClick();e.preventDefault();return;}
      drag=[e.clientX,e.clientY,yaw,pitch];});
    window.addEventListener('pointerup',function(e){if(onScreenDown){onScreenDown=false;btns=[0,0,0];sendClick();}
      else if(drag&&downXY&&Math.abs(e.clientX-downXY[0])+Math.abs(e.clientY-downXY[1])<4){var hit=pick(e,disks);if(hit)api.current.boot(hit.object.userData.os);}drag=null;});
    // mouse deltas scaled from canvas px to emulator px using the screen's projected width
    var pL=new THREE.Vector3(),pR=new THREE.Vector3(),pT=new THREE.Vector3(),pB=new THREE.Vector3();
    cvs.addEventListener('pointermove',function(e){
      if(drag&&!onScreenDown){yaw=drag[2]-(e.clientX-drag[0])*0.005;pitch=Math.max(-0.2,Math.min(0.4,drag[3]+(e.clientY-drag[1])*0.003));placeCam();return;}
      if(!emu||document.activeElement!==cvs)return;if(!onScreenDown&&!pick(e,[screen]))return;
      screen.localToWorld(pL.set(-sw/2,0,0.16));screen.localToWorld(pR.set(sw/2,0,0.16));pL.project(cam);pR.project(cam);
      var spx=Math.max(40,(pR.x-pL.x)/2*cvs.clientWidth),k=(api.current.vw||640)/spx;var lx=api.current.lastXY;api.current.lastXY=[e.clientX,e.clientY];if(!lx)return;var dx=e.clientX-lx[0],dy=e.clientY-lx[1];if(Math.abs(dx)+Math.abs(dy)>200)return;api.current.acc=api.current.acc||[0,0];var A=api.current.acc;A[0]+=dx*k;A[1]-=dy*k;while(Math.abs(A[0])>=1||Math.abs(A[1])>=1){var sx=Math.max(-3,Math.min(3,A[0]|0)),sy=Math.max(-3,Math.min(3,A[1]|0));A[0]-=sx;A[1]-=sy;emu.bus.send('mouse-delta',[sx,sy]);}});
    cvs.addEventListener('pointerleave',function(){api.current.lastXY=null;});
    cvs.addEventListener('wheel',function(e){e.preventDefault();dist=Math.max(4.5,Math.min(15,dist+e.deltaY*0.01));placeCam();},{passive:false});
    cvs.addEventListener('focus',function(){emu&&emu.keyboard_set_status(true);});cvs.addEventListener('blur',function(){emu&&emu.keyboard_set_status(false);});
    // ---- boot an OS
    var activity=0;
    api.current.boot=function(id){var my=++bootSeq,o=OSES.filter(function(x){return x.id===id;})[0];setCur(id);
      if(emu){try{emu.destroy();}catch(_){}emu=null;}hidden.current.innerHTML='<div style="white-space:pre;font:14px monospace"></div><canvas></canvas>';
      idleScreen('Loading '+o.name+'…','decompressing disk image');setStatus('Inserting '+o.name+' disk…');activity=60;
      Promise.all([gunzip(BLOB.WASM),gunzip(BLOB.BIOS),gunzip(BLOB.VGA),gunzip(BLOB[o.fda||id]).then(function(buf){
        // OpenGEM reuses the FreeDOS floppy: overwrite AUTOEXEC.BAT in place (same length) to start GEM from B:
        if(o.id==='OPENGEM'&&GEM_PATCH){var u=new Uint8Array(buf),pb=b64ToBytes(GEM_PATCH.b64);u.set(pb,GEM_PATCH.offset);}return buf;})].concat(o.fdb?[gunzip(BLOB[o.fdb])]:[])).then(function(a){if(!alive||my!==bootSeq)return;idleScreen('Starting '+o.name+'…','powering on the CPU');
        var opt={wasm_fn:function(imp){return WebAssembly.instantiate(a[0],imp).then(function(r){return r.instance.exports;});},
          memory_size:64*1024*1024,vga_memory_size:8*1024*1024,screen:{container:hidden.current,use_graphical_text:true},
          bios:{buffer:a[1]},vga_bios:{buffer:a[2]},autostart:true,disable_mouse:true,disable_speaker:true};
        if(o.kind==='cdrom')opt.cdrom={buffer:a[3]};else opt.fda={buffer:a[3]};if(a[4])opt.fdb={buffer:a[4]};
        try{emu=new V86(opt);}catch(e){setStatus('FAILED: '+e.message);idleScreen('Boot failed',String(e.message).slice(0,60));return;}
        emu.add_listener('emulator-started',function(){if(my!==bootSeq)return;setStatus(o.name+' running — click the screen to use the PC (keyboard + mouse); drag around it to orbit');emu.keyboard_set_status(document.activeElement===cvs);});
        ['ide-read-start','ide-read-end','ide-write-end'].forEach(function(ev){emu.add_listener(ev,function(){activity=12;});});
      }).catch(function(e){var m=String(e&&e.message||e);setStatus('FAILED: '+m);idleScreen('Boot failed',m.slice(0,60));});};
    // ---- render loop
    var samp=0;
    function frame(t){if(!alive)return;raf=requestAnimationFrame(frame);
      if(emu){var vc=hidden.current&&hidden.current.querySelector('canvas');if(vc&&vc.width>8&&vc.style.display!=='none'){api.current.vw=vc.width;if(fb.width!==vc.width||fb.height!==vc.height){fb.width=vc.width;fb.height=vc.height;tex.dispose();}fctx.imageSmoothingEnabled=false;fctx.drawImage(vc,0,0);crtMat.uniforms.lines.value=vc.height;}
        if((samp++&7)===0){var d=fctx.getImageData(0,0,fb.width,fb.height).data,r=0,g=0,b=0;for(var i=0;i<d.length;i+=4*1999){r+=d[i];g+=d[i+1];b+=d[i+2];}var n=d.length/(4*1999);glow.color.setRGB(r/n/255+0.05,g/n/255+0.05,b/n/255+0.06);}}
      tex.needsUpdate=true;
      pLed.material.color.setHex(emu?0x22ff55:0x113311);if(activity>0){activity--;}hLed.material.color.setHex(activity>0&&(t|0)%120<60?0xffa020:(emu&&Math.random()<0.02?0xffa020:0x331a00));
      led.material.color.setHex(emu?0x22ff55:0x118833);screen.localToWorld(pT.set(0,sh2/2,0.16));screen.localToWorld(pB.set(0,-sh2/2,0.16));pT.project(cam);pB.project(cam);var pxH=Math.abs(pT.y-pB.y)/2*H*renderer.getPixelRatio(),ppl=pxH/crtMat.uniforms.lines.value;crtMat.uniforms.scanAmp.value=0.14*Math.max(0,Math.min(1,(ppl-1.6)/1.4));
      crtMat.uniforms.t.value=t/1000;renderer.render(scene,cam);}
    raf=requestAnimationFrame(frame);
    if(OSES.length===1)setTimeout(function(){alive&&api.current.boot(OSES[0].id);},400);
    return function(){alive=false;cancelAnimationFrame(raf);try{emu&&emu.destroy();}catch(_){}try{renderer.dispose();}catch(_){}};},[]);
  var chip=function(o){var on=o.id===cur;return R.createElement('button',{key:o.id,onClick:function(){api.current.boot(o.id);},style:{border:'1px solid '+(on?o.color:'#C7D2DE'),background:on?o.color:'#fff',color:on?'#fff':'#11171C',borderRadius:999,padding:'6px 14px',font:'600 12px '+FONT,cursor:'pointer'}},'💾 '+o.name);};
  return R.createElement('div',null,
    R.createElement('div',{style:{display:'flex',gap:8,alignItems:'center',flexWrap:'wrap',marginBottom:8}},OSES.map(chip),
      R.createElement('span',{style:{font:'12px '+FONT,color:'#5F7281',marginLeft:6}},cur?OSES.filter(function(o){return o.id===cur;})[0].sub:'')),
    R.createElement('div',{style:{font:'12px ui-monospace,monospace',color:status.indexOf('FAILED')===0?'#DD2C4D':'#5F7281',margin:'0 0 8px'}},status),
    R.createElement('div',{style:{position:'absolute',width:1,height:1,overflow:'hidden',opacity:0,pointerEvents:'none'}},R.createElement('div',{ref:hidden,style:{width:1024,height:768}})),
    R.createElement('div',{ref:mount,style:{width:'100%',minHeight:600}}));}
function App(){return R.createElement('div',{style:{padding:26,fontFamily:FONT,background:'#F5F7FA',color:'#11171C'}},
  R.createElement('div',{style:{borderLeft:'6px solid #FF3621',paddingLeft:14,marginBottom:16}},
    R.createElement('h1',{style:{margin:0,fontSize:24}},'Du Bois Custom-Viz Gallery V-d — Retro PC (x86 in WebAssembly)'),
    R.createElement('p',{style:{margin:'4px 0 0',color:'#5F7281',fontSize:13}},'A real x86 PC (v86) boots '+OSES.map(function(o){return o.name;}).join(' or ')+' inside an AI/BI custom page, on a 3D CRT in three.js r'+THREE.REVISION+'. No network: CPU, BIOS and disks all ship inside the page.')),
  R.createElement('div',{style:{background:'#fff',border:'1px solid #E8ECF0',borderRadius:12,padding:14}},R.createElement(RetroPC)));}
module.exports.default=App;
"""


def page_code(images, oses=("KOLIBRI", "FREEDOS", "LINUX")):
    def b64gz(name):
        return base64.b64encode(gzip.compress(open(os.path.join(images, name), "rb").read(), 9)).decode()
    three = open(os.path.join(HERE, "vendor", "three-r187.iife.min.js"), encoding="utf-8").read()
    lib = open(os.path.join(images, "libv86.js"), encoding="utf-8").read()
    files = {"KOLIBRI": "kolibri.img", "FREEDOS": "freedos722.img", "LINUX": "linux.iso"}
    blob = {"WASM": b64gz("v86.wasm"), "BIOS": b64gz("seabios.bin"), "VGA": b64gz("vgabios.bin")}
    gem_patch = None
    for o in oses:
        if o != "OPENGEM":
            blob[o] = b64gz(files[o])
    if "OPENGEM" in oses:
        # A: = the FreeDOS floppy (shared blob) with AUTOEXEC.BAT patched at boot; B: = GEM program disk
        blob.setdefault("FREEDOS", b64gz("freedos722.img"))
        blob["OPENGEM_B"] = b64gz("opengem_disk.img")
        gem_patch = gem_autoexec_patch(os.path.join(images, "freedos722.img"))
    return ("/** @custom-page-source jsx */\n"
            "var THREE=(function(){var module={exports:{}},exports=module.exports,define=undefined;\n" + three + "\n;return THREE;})();\n"
            "// v86 drives its CPU loop through a blob: Worker timer; the sandbox CSP blocks blob workers, so the\n"
            "// emulator would never tick. This stand-in keeps the same postMessage protocol on the main thread.\n"
            "function TickWorker(){var self=this,ch=new MessageChannel(),q=[];self.onmessage=null;\n"
            "  ch.port1.onmessage=function(){var t=q.shift();self.onmessage&&self.onmessage({data:t});};\n"
            "  self.postMessage=function(m){if(m.t<1){q.push(m.tick);ch.port2.postMessage(0);}else setTimeout(function(){self.onmessage&&self.onmessage({data:m.tick});},m.t);};\n"
            "  self.terminate=function(){self.onmessage=null;ch.port1.close();};}\n"
            "var V86=(function(process,Worker){var module={exports:{}},exports=module.exports,define=undefined;\n" + lib + "\n;return module.exports.V86;}).call({},undefined,TickWorker);\n"
            "var DBX_LOGO_PATH=" + json.dumps(doom_logo()) + ";\nvar BLOB=" + json.dumps(blob) + ";\nvar GEM_PATCH=" + json.dumps(gem_patch) + ";\nvar ENABLED=" + json.dumps(list(oses)) + ";\n" + CODE)


def gem_autoexec_patch(freedos_img):
    """Same-length in-place rewrite of AUTOEXEC.BAT inside the FreeDOS floppy (no FAT changes)."""
    img = open(freedos_img, "rb").read()
    marker = b"@echo off\r\nset PATH=A:\\FDOS;A:\\GAMES"
    assert img.count(marker) == 1, "AUTOEXEC.BAT marker not found once in freedos722.img"
    off = img.index(marker)
    old_len = 193  # size recorded in the directory entry
    new = (b"@echo off\r\nset PATH=A:\\FDOS;A:\\GAMES\r\nECHO Starting OpenGEM (GPL-2) from B: ...\r\n"
           b"B:\\GEMAPPS\\GEMSYS\\CTMOUSE.EXE\r\nB:\r\nCALL GEM.BAT\r\n")
    new = new + b"REM" + b" " * (old_len - len(new) - 5) + b"\r\n"
    assert len(new) == old_len
    return {"offset": off, "b64": base64.b64encode(new).decode()}


def doom_logo():
    import re
    src = open(os.path.join(HERE, "build_doom_page.py"), encoding="utf-8").read()
    m = re.search(r"var DBX_LOGO_PATH='([^']+)'", src)
    assert m, "logo path not found in build_doom_page.py"
    return m.group(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", default=os.path.join(HERE, "vendor", "v86"))
    ap.add_argument("--profile"); ap.add_argument("--warehouse"); ap.add_argument("--parent-path")
    ap.add_argument("--name", default="Du Bois Custom-Viz Gallery V-d — Retro PC (KolibriOS + FreeDOS)")  # name is the deploy key; renaming creates a new dashboard
    ap.add_argument("--emit-js")
    ap.add_argument("--oses", default="KOLIBRI,FREEDOS,OPENGEM",
                    help="comma list; publish cap is ~5.5 MB of page code, so Linux ships in its own dashboard")
    a = ap.parse_args()
    code = page_code(a.images, tuple(a.oses.split(",")))
    if len(code) > 5_700_000:  # 5.77M chars published OK, 6.29M failed (Nov 2026 probe)
        sys.exit(f"page is {len(code)//1024} KB; Lakeview publish fails above ~5.5 MB of code. Use fewer --oses.")
    spec: dict = {"name": "retro_pc", "displayName": "Retro PC (v86)"}
    if a.emit_js:
        open(a.emit_js, "w").write(code)
        print("wrote", len(code) // 1024, "KB; wire ~", len(json.dumps(json.dumps(code))) // 1024, "KB")
        return
    from deploy_custom_page import custom_page_widget, deploy
    spec["widgets"] = [custom_page_widget("w_retro_pc", code, required_modules=[], w=12, h=24)]
    did, url = deploy(a.name, [spec], a.profile, a.warehouse, a.parent_path, publish=True)
    print("DASHBOARD_ID", did); print("PUBLISHED_URL", url)


if __name__ == "__main__":
    main()
