/* ===== Gallery V-h · Page 5: Data Synth — sonify a dataset with Web Audio; analyser drives a 3D spectrum terrain ===== */
/* Datasets are real figures already used elsewhere in this gallery (Du Bois plates) plus a synthetic grid-load day. */
var SONG_DATA=[
  {k:'valuation',name:'Georgia property valuation 1870–1900 (Du Bois plate 21)',unit:'$',v:[300000,800000,1100000,1200000,1150000,1200000,1180000,1100000,1050000,1050000,1200000,1400000,1600000,1800000,1900000,2000000,2200000,2500000,2700000,3200000,3400000,4000000,4700000,4850000,4600000,4300000,4300000,4200000,4300000,4300000,4350000],x0:1870},
  {k:'illiteracy',name:'Illiteracy rate 1860–1900 (Du Bois plate 14), descending',unit:'%',v:[99,92.1,81.6,67.2,50],x0:1860,step:10},
  {k:'grid',name:'Synthetic grid load, 48 half-hours',unit:'GW',v:(function(){var a=[];for(var i=0;i<48;i++){var h=i/2;a.push(+(28+7*Math.exp(-Math.pow((h-8.5)/2.2,2))+10*Math.exp(-Math.pow((h-18.5)/2.6,2))-4*Math.exp(-Math.pow((h-3.5)/2.5,2))).toFixed(1));}return a;})(),x0:0,step:0.5}];
var SCALES={'Pentatonic':[0,2,4,7,9],'Dorian':[0,2,3,5,7,9,10],'Blues':[0,3,5,6,7,10],'Major':[0,2,4,5,7,9,11]};
function noteFor(v,mn,mx,scale,root){var deg=scale.length*3,i=Math.round((v-mn)/(mx-mn||1)*(deg-1)),oct=Math.floor(i/scale.length);return root+oct*12+scale[i%scale.length];}
function mtof(m){return 440*Math.pow(2,(m-69)/12);}

function SynthPage(){var mount=R.useRef(null),hud=R.useRef(null);var s=R.useState(0),ds=s[0],setDs=s[1];var s2=R.useState('Pentatonic'),sc=s2[0],setSc=s2[1];var s3=R.useState(false),playing=s3[0],setPlaying=s3[1];var s4=R.useState(132),bpm=s4[0],setBpm=s4[1];
  var audio=R.useRef(null);var ctl=R.useRef({});ctl.current.ds=ds;ctl.current.sc=sc;ctl.current.playing=playing;ctl.current.bpm=bpm;
  function ensureAudio(){if(audio.current)return audio.current;var AC=window.AudioContext||window.webkitAudioContext;var ac=new AC();
    var master=ac.createGain();master.gain.value=0.55;var comp=ac.createDynamicsCompressor();comp.threshold.value=-18;comp.ratio.value=4;
    var an=ac.createAnalyser();an.fftSize=1024;an.smoothingTimeConstant=0.78;
    // simple feedback delay for space
    var dl=ac.createDelay(1.0),fb=ac.createGain(),wet=ac.createGain();dl.delayTime.value=0.33;fb.gain.value=0.32;wet.gain.value=0.28;dl.connect(fb);fb.connect(dl);dl.connect(wet);
    master.connect(comp);wet.connect(comp);master.connect(dl);comp.connect(an);an.connect(ac.destination);
    audio.current={ac:ac,master:master,an:an,bins:new Uint8Array(an.frequencyBinCount),wave:new Uint8Array(an.fftSize)};return audio.current;}
  function voice(A,f,t,dur,type,gain,cut){var o=A.ac.createOscillator(),o2=A.ac.createOscillator(),g=A.ac.createGain(),fl=A.ac.createBiquadFilter();o.type=type;o2.type=type;o.frequency.value=f;o2.frequency.value=f*1.005;
    fl.type='lowpass';fl.frequency.setValueAtTime(cut,t);fl.frequency.exponentialRampToValueAtTime(Math.max(200,cut*0.25),t+dur);fl.Q.value=6;
    g.gain.setValueAtTime(0.0001,t);g.gain.exponentialRampToValueAtTime(gain,t+0.012);g.gain.exponentialRampToValueAtTime(0.0001,t+dur);
    o.connect(fl);o2.connect(fl);fl.connect(g);g.connect(A.master);o.start(t);o2.start(t);o.stop(t+dur+0.05);o2.stop(t+dur+0.05);}
  function kick(A,t){var o=A.ac.createOscillator(),g=A.ac.createGain();o.frequency.setValueAtTime(140,t);o.frequency.exponentialRampToValueAtTime(42,t+0.18);g.gain.setValueAtTime(0.9,t);g.gain.exponentialRampToValueAtTime(0.001,t+0.3);o.connect(g);g.connect(A.master);o.start(t);o.stop(t+0.32);}
  function hat(A,t){var n=A.ac.sampleRate*0.04,b=A.ac.createBuffer(1,n,A.ac.sampleRate),d=b.getChannelData(0);for(var i=0;i<n;i++)d[i]=(Math.random()*2-1)*(1-i/n);var src=A.ac.createBufferSource();src.buffer=b;
    var hp=A.ac.createBiquadFilter();hp.type='highpass';hp.frequency.value=7000;var g=A.ac.createGain();g.gain.value=0.16;src.connect(hp);hp.connect(g);g.connect(A.master);src.start(t);}
  var seq=R.useRef({step:0,next:0,timer:null,cur:-1});
  R.useEffect(function(){if(!playing)return;var A=ensureAudio();if(A.ac.state==='suspended')A.ac.resume();var S=seq.current;S.next=A.ac.currentTime+0.06;
    function tick(){var c=ctl.current,D=SONG_DATA[c.ds],sp=60/c.bpm/2,mn=Math.min.apply(null,D.v),mx=Math.max.apply(null,D.v);
      while(S.next<A.ac.currentTime+0.12){var i=S.step%D.v.length,v=D.v[i],m=noteFor(v,mn,mx,SCALES[c.sc],48),nt=(v-mn)/(mx-mn||1);
        voice(A,mtof(m),S.next,sp*1.6,'sawtooth',0.16,900+nt*4200);
        if(S.step%4===0){voice(A,mtof(36+SCALES[c.sc][0]+(i%8<4?0:SCALES[c.sc][Math.min(2,SCALES[c.sc].length-1)])),S.next,sp*3.6,'triangle',0.22,500);kick(A,S.next);}
        if(S.step%2===1)hat(A,S.next);
        var at=S.next,ii=i;setTimeout(function(){S.cur=ii;},Math.max(0,(at-A.ac.currentTime)*1000));
        S.step++;S.next+=sp;}}
    S.timer=setInterval(tick,25);tick();return function(){clearInterval(S.timer);};},[playing]);
  R.useEffect(function(){return function(){if(audio.current){try{audio.current.ac.close();}catch(e){}}};},[]);
  useThree(mount,function(host){var H=600,k=makeRenderer(host,H),r=k.r,W=k.W;r.toneMapping=THREE.ACESFilmicToneMapping;r.outputColorSpace=THREE.SRGBColorSpace;
    var scene=new THREE.Scene();scene.fog=new THREE.Fog(0x07040f,30,90);var cam=new THREE.PerspectiveCamera(42,W/H,0.1,300);var tg=new THREE.Vector3(0,2,-6);var st={yaw:0,pitch:0.32,dist:30*k.fit,user:0};orbit(r.domElement,st);
    k.onResize(function(w,h){cam.aspect=w/h;cam.updateProjectionMatrix();W=w;});
    var COLS=96,ROWS=64,geo=new THREE.PlaneGeometry(48,40,COLS-1,ROWS-1);geo.rotateX(-Math.PI/2);var P=geo.attributes.position,hist=new Float32Array(COLS*ROWS),cA=new Float32Array(P.count*3);geo.setAttribute('color',new THREE.BufferAttribute(cA,3));
    var mat=new THREE.MeshBasicMaterial({vertexColors:true,wireframe:false,transparent:true,opacity:0.95,side:THREE.DoubleSide});var mesh=new THREE.Mesh(geo,mat);scene.add(mesh);
    var wire=new THREE.LineSegments(new THREE.WireframeGeometry(geo),new THREE.LineBasicMaterial({color:0xffffff,transparent:true,opacity:0.06}));scene.add(wire);
    // sun + horizon
    var sun=new THREE.Mesh(new THREE.CircleGeometry(9,64),new THREE.ShaderMaterial({transparent:true,uniforms:{t:{value:0}},vertexShader:'varying vec2 vU;void main(){vU=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader:'uniform float t;varying vec2 vU;void main(){vec3 c=mix(vec3(1.,0.21,0.13),vec3(1.,0.8,0.25),vU.y);float band=step(0.5,fract(vU.y*14.-t*0.3))+step(0.55,vU.y);gl_FragColor=vec4(c,band>0.5?1.:0.);}'}));sun.position.set(0,7,-38);scene.add(sun);
    // waveform ring
    var wN=256,wg=new THREE.BufferGeometry(),wp=new Float32Array(wN*3);wg.setAttribute('position',new THREE.BufferAttribute(wp,3));var wl=new THREE.LineLoop(wg,new THREE.LineBasicMaterial({color:0x7fd8ff}));wl.position.set(0,7,-37.5);scene.add(wl);
    // data ribbon (dataset as bars)
    var bars=new THREE.Group();scene.add(bars);var lastDs=-1,barMeshes=[];
    function buildBars(D){bars.clear();barMeshes=[];var mn=Math.min.apply(null,D.v),mx=Math.max.apply(null,D.v),n=D.v.length,w=Math.min(1.2,30/n);
      D.v.forEach(function(v,i){var h=0.4+4*(v-mn)/(mx-mn||1);var m=new THREE.Mesh(new THREE.BoxGeometry(w*0.8,h,0.5),new THREE.MeshBasicMaterial({color:0x3a2a5a}));m.position.set((i-(n-1)/2)*w,h/2-0.2,-24);bars.add(m);barMeshes.push(m);});}
    var c=new THREE.Color(),raf,alive=true,t0=performance.now(),fake=new Uint8Array(512),frameN=0;
    function frame(now){if(!alive)return;raf=requestAnimationFrame(frame);var t=(now-t0)/1000,C=ctl.current,A=audio.current,bins,wave;
      if(C.ds!==lastDs){lastDs=C.ds;buildBars(SONG_DATA[C.ds]);}
      if(A&&C.playing){A.an.getByteFrequencyData(A.bins);A.an.getByteTimeDomainData(A.wave);bins=A.bins;wave=A.wave;}
      else{for(var i=0;i<512;i++)fake[i]=Math.max(0,70*Math.exp(-i/60)*(0.6+0.4*Math.sin(t*1.3+i*0.15))+25*Math.sin(t*0.7+i*0.05));bins=fake;wave=null;}
      frameN++;if(frameN%2===0){hist.copyWithin(COLS,0,COLS*(ROWS-1));for(var x=0;x<COLS;x++){var lo=Math.floor(Math.pow(x/COLS,1.8)*300),v=bins[lo]/255;var xm=Math.abs(x-COLS/2)/(COLS/2);hist[x]=v*(0.35+0.65*Math.pow(xm,0.7))*9;}}
      for(var j=0;j<ROWS;j++)for(x=0;x<COLS;x++){var id=j*COLS+x,h=hist[id];P.setY(id,h);var fr=j/ROWS;c.setHSL(0.78-0.62*clamp(h/7,0,1),1,0.12+0.5*clamp(h/6,0,1)*(1-fr*0.6));cA[id*3]=c.r;cA[id*3+1]=c.g;cA[id*3+2]=c.b;}
      P.needsUpdate=true;geo.attributes.color.needsUpdate=true;if(frameN%6===0){wire.geometry.dispose();wire.geometry=new THREE.WireframeGeometry(geo);}
      for(i=0;i<wN;i++){var a=i/wN*Math.PI*2,amp=wave?(wave[i*4%wave.length]-128)/128:0.04*Math.sin(t*3+i*0.3);var rr=10+amp*3.5;wp[i*3]=Math.cos(a)*rr;wp[i*3+1]=Math.sin(a)*rr;wp[i*3+2]=0;}wg.attributes.position.needsUpdate=true;
      sun.material.uniforms.t.value=t;var cur=seq.current.cur;barMeshes.forEach(function(m,i){var on=C.playing&&i===cur;m.material.color.setHex(on?0xff3621:0x3a2a5a);m.scale.x=on?1.25:1;});
      if(now-st.user>3000)st.yaw=0.25*Math.sin(t*0.08);placeCam(cam,st,tg);r.setClearColor(0x07040f,1);r.render(scene,cam);
      if(hud.current){var D=SONG_DATA[C.ds];var ci=Math.max(0,cur)%D.v.length;var mn=Math.min.apply(null,D.v),mx=Math.max.apply(null,D.v);var nm=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'],mi=noteFor(D.v[ci],mn,mx,SCALES[C.sc],48);
        var xl=D.step?(D.x0+ci*D.step):(D.x0+ci);hud.current.innerHTML=C.playing?'<div style="font:700 22px '+MONOA+'">'+nm[mi%12]+(Math.floor(mi/12)-1)+'</div><div style="font-size:11px;opacity:.8">'+(D.k==='grid'?(Math.floor(xl)+':'+(xl%1?'30':'00')):xl)+' → '+fmt(D.v[ci],D.unit==='$'?0:1)+' '+D.unit+'</div>':'<div style="font-size:12px;opacity:.85">Press ▶ PLAY. Sound starts only after a click (browser autoplay rule).</div>';}}
    raf=requestAnimationFrame(frame);
    return {dispose:function(){alive=false;k.stop();cancelAnimationFrame(raf);r.dispose();r.domElement.remove();}};},[]);
  var D=SONG_DATA[ds];
  return R.createElement('div',null,
    R.createElement(Header,{tag:VH_TAG,sheet:'WONDER 5 OF 5',title:'Data Synth: hear a dataset, watch its spectrum',sub:'Sonification: each data point becomes a note. The value picks the pitch on a musical scale and the filter brightness, with a drum machine and bass underneath. The audio analyser drives a 3D spectrum terrain that scrolls toward you, plus an oscilloscope ring. Everything is synthesized live with Web Audio; there are no samples.'}),
    R.createElement(Stage,{bg:'#07040f',border:'#2a1f3d'},
      R.createElement('div',{ref:mount,style:{position:'relative',width:'100%',height:600}}),
      vhRow([vhChip(playing?'■ STOP':'▶ PLAY',playing,function(){ensureAudio();setPlaying(!playing);},true)].concat(SONG_DATA.map(function(d,i){return vhChip(['PROPERTY $','ILLITERACY','GRID LOAD'][i],ds===i,function(){setDs(i);seq.current.step=0;},true);})).concat(Object.keys(SCALES).map(function(n){return vhChip(n.toUpperCase(),sc===n,function(){setSc(n);},true);})),{left:16,top:14,right:300}),
      R.createElement('div',{ref:hud,style:{position:'absolute',right:14,top:14,width:250,padding:'12px 14px',borderRadius:10,background:'rgba(20,10,36,0.72)',color:'#f2ecff',font:'12px '+FONT}}),
      R.createElement('div',{style:{position:'absolute',left:16,bottom:14,display:'flex',alignItems:'center',gap:10,color:'#cfc3e6',font:'600 11px '+FONT}},'TEMPO',
        R.createElement('input',{type:'range',min:70,max:200,value:bpm,onChange:function(e){setBpm(+e.target.value);},style:{width:180,accentColor:'#FF3621'}}),R.createElement('span',{style:{font:'600 11px '+MONO}},bpm+' bpm'),
        R.createElement('span',{style:{marginLeft:14,opacity:.8}},'Now sonifying: '+D.name))),
    R.createElement(Card,null,R.createElement('b',null,'Why sonify? '),'Ears pick up rhythm and change that eyes skim past. The fall in Du Bois’s property figures after the 1893 peak lands as a falling phrase, and the evening grid peak as a climb. The two Du Bois series are the plates’ own figures. The grid-load day is synthetic and labelled as such. The bars under the sun show the series, and the playing point lights up red.'));}
