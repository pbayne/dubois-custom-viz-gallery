/* ===== Gallery V-h shared helpers (on top of warship/kit.js + warship/pages.js) ===== */
var VH_TAG='V-h';
var MONOA=MONO.replace(/"/g,"'");  // MONO has double quotes: unsafe inside style="..." in innerHTML
function vhChip(label,on,onClick,dark){var bg=dark?(on?'rgba(255,255,255,0.92)':'rgba(10,16,24,0.62)'):(on?'#141414':'rgba(245,240,230,0.9)');
  var fg=dark?(on?'#0b1118':'#dbe6ef'):(on?'#f5efe4':'#2c2620');var bd=dark?(on?'#fff':'rgba(255,255,255,0.3)'):(on?'#141414':'rgba(20,20,20,0.3)');
  return R.createElement('button',{onClick:onClick,style:{font:'600 11px '+FONT,letterSpacing:'0.06em',padding:'7px 12px',borderRadius:6,cursor:'pointer',border:'1px solid '+bd,background:bg,color:fg,backdropFilter:'blur(4px)'}},label);}
function vhRow(children,style){return R.createElement.apply(null,['div',{style:Object.assign({position:'absolute',display:'flex',gap:8,flexWrap:'wrap'},style||{})}].concat(children));}
/* HTML tags anchored to 3D points. items: [{p:Vector3,t:html,c:color,cls:css}] ; vis(i) -> bool */
function tags3d(host,items,css){var els=items.map(function(it){var d=el('div','position:absolute;pointer-events:none;white-space:nowrap;transform:translate(-50%,-50%);transition:opacity .45s;opacity:0;'+(css||'')+(it.css||''));d.innerHTML=it.t;host.appendChild(d);return d;});
  var v=new THREE.Vector3();
  return {els:els,update:function(cam,W,H,vis){items.forEach(function(it,i){v.copy(it.p);v.project(cam);var e=els[i];e.style.left=((v.x+1)/2*W)+'px';e.style.top=((1-v.y)/2*H)+'px';e.style.opacity=(v.z<1&&(!vis||vis(i)))?1:0;});},
    remove:function(){els.forEach(function(e){e.remove();});}};}
/* click (not drag) on a canvas -> cb(ndcX, ndcY) */
function onTap(dom,cb){var d=null;dom.addEventListener('pointerdown',function(e){d=[e.clientX,e.clientY];});
  dom.addEventListener('pointerup',function(e){if(!d)return;var m=Math.hypot(e.clientX-d[0],e.clientY-d[1]);d=null;if(m>4)return;var b=dom.getBoundingClientRect();cb((e.clientX-b.left)/b.width*2-1,-((e.clientY-b.top)/b.height)*2+1,e);});}
function rng(seed){var s=seed>>>0||1;return function(){s=(s*1664525+1013904223)>>>0;return s/4294967296;};}
function fmt(n,d){return Number(n).toLocaleString('en-US',{maximumFractionDigits:d==null?0:d,minimumFractionDigits:d==null?0:d});}
function b64ToBytes(b){var s=atob(b),u=new Uint8Array(s.length);for(var i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u;}
function gunzip(bytes){return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();}
function Card(p){return R.createElement('div',{style:Object.assign({marginTop:14,padding:'14px 18px',borderRadius:10,background:'#fff',border:'1px solid #e3e7ec',color:'#3a4651',fontSize:13,lineHeight:1.55},p.style||{})},p.children);}
function Stage(p){return R.createElement('div',{style:Object.assign({position:'relative',borderRadius:12,overflow:'hidden',border:'1px solid '+(p.border||'#d8dde3'),background:p.bg||'#fff'},p.style||{})},p.children);}
