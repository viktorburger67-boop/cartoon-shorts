import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
export {THREE,mergeGeometries,RoundedBoxGeometry};
export const scene=new THREE.Scene();
let seed=7;export const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;export const rr=(a,b)=>a+(b-a)*rnd();
export function tex(w,h,fn,rep){const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;if(rep){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(...rep)}return t}
export const css=c=>typeof c=='string'?c:'#'+c.toString(16).padStart(6,'0');
export const shade=(c,k)=>{const q=new THREE.Color(c);return '#'+q.multiplyScalar(k).getHexString()};
export function grain(g,w,h,n,a,s=2){for(let i=0;i<n;i++){g.fillStyle=rnd()>.5?`rgba(255,255,255,${a*rnd()})`:`rgba(0,0,0,${a*rnd()})`;g.fillRect(rnd()*w,rnd()*h,s*rr(.5,1.6),s*rr(.5,1.6))}}
const M=(o)=>new THREE.MeshLambertMaterial(o),mats={};
export const mat=(c,o={})=>{const k=c+JSON.stringify(o);return mats[k]??=M({color:c,emissive:o.em??0})};
export function box(p,w,h,d,c,x=0,y=0,z=0,r=0){const m=new THREE.Mesh(r?new RoundedBoxGeometry(w,h,d,3,r):new THREE.BoxGeometry(w,h,d),typeof c==='object'?c:mat(c));m.position.set(x,y,z);m.castShadow=m.receiveShadow=true;p.add(m);return m}
export function cyl(p,a,b,h,c,x=0,y=0,z=0,seg=20){const m=new THREE.Mesh(new THREE.CylinderGeometry(a,b,h,seg),typeof c==='object'?c:mat(c));m.position.set(x,y,z);m.castShadow=m.receiveShadow=true;p.add(m);return m}
export const grp=(p,x=0,y=0,z=0)=>{const g=new THREE.Group();g.position.set(x,y,z);p.add(g);return g};
export function plane(p,w,h,t,x,y,z,ry=0,o={}){const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),M({map:t,transparent:true,...o}));m.position.set(x,y,z);m.rotation.y=ry;m.receiveShadow=true;p.add(m);return m}
/* ---------- shared textures ---------- */
export const woodT=(c,n=5)=>tex(256,256,(g,w,h)=>{g.fillStyle=css(c);g.fillRect(0,0,w,h);for(let i=0;i<90;i++){g.strokeStyle=`rgba(${rnd()>.5?'40,18,5':'255,220,170'},${rr(.05,.2)})`;g.lineWidth=rr(1,3);const x=rnd()*w;g.beginPath();g.moveTo(x,0);g.bezierCurveTo(x+rr(-9,9),h*.3,x+rr(-9,9),h*.6,x+rr(-5,5),h);g.stroke()}grain(g,w,h,900,.12)});
export const wood=M({map:woodT(0xb98350)});export const dwood=M({map:woodT(0x6b4326)});

/* ---------- faces: simple drawn decals ---------- */
const fc={};
export function faceTex(f){const k=JSON.stringify(f);if(fc[k])return fc[k];
 return fc[k]=tex(448,448,g=>{g.scale(448/384,448/384);const D='#15100f';g.lineCap='round';g.lineJoin='round';const L=f.x||'';
  if(f.blush){for(const s of[-1,1]){const q=g.createRadialGradient(192+s*118,236,2,192+s*118,236,34);q.addColorStop(0,'rgba(255,80,90,.5)');q.addColorStop(1,'rgba(255,80,90,0)');g.fillStyle=q;g.fillRect(192+s*118-36,200,72,72)}}
  if(L.includes('freck')){g.fillStyle='rgba(150,70,35,.6)';for(const s of[-1,1])for(const[a,b]of[[92,222],[110,232],[126,220]]){g.beginPath();g.arc(192+s*a,b,4,0,7);g.fill()}}
  const ox=(f.lx||0)*13,oy=(f.ly||0)*11;
  for(const s of[-1,1]){const x=192+s*66+ox,y=168+oy;g.strokeStyle=D;g.fillStyle=D;
   if(f.eye=='happy'||f.eye=='closed'){g.lineWidth=11;g.beginPath();if(f.eye=='happy')g.arc(x,y+16,27,Math.PI*1.1,Math.PI*1.9);else g.arc(x,y-8,27,Math.PI*.12,Math.PI*.88);g.stroke();continue}
   if(f.eye=='wide'){g.fillStyle='#fff';g.beginPath();g.ellipse(x-ox*.6,y-oy*.5,31,43,0,0,7);g.fill();g.lineWidth=7;g.stroke();g.fillStyle=D;g.beginPath();g.ellipse(x+ox*.4,y+oy*.7,11,14,0,0,7);g.fill()}
   else{g.save();if(f.eye=='half'){g.beginPath();g.rect(x-60,y-6,120,90);g.clip()}g.beginPath();g.ellipse(x,y,20,38,0,0,7);g.fill();g.fillStyle='#fff';g.beginPath();g.ellipse(x-6,y-(f.eye=='half'?-8:15),6.5,9,0,0,7);g.fill();g.restore();if(f.eye=='half'){g.lineWidth=10;g.beginPath();g.moveTo(x-29,y-7);g.lineTo(x+29,y-7);g.stroke()}}
   if(L.includes('lash')){g.lineWidth=7;for(const q of[0,1]){g.beginPath();const ex=f.eye=='wide'?30:18;g.moveTo(x+s*(ex-4),y-18-q*12);g.lineTo(x+s*(ex+17),y-30-q*14);g.stroke()}}}
  const B={angry:[-16,18],sad:[12,-12],up:[-14,-14],smug:[2,4]}[f.brow];if(B){g.strokeStyle=f.bc||D;g.lineWidth=13;for(const s of[-1,1]){const x=192+s*66+ox*.6,e=f.brow=='smug'&&s>0?-18:0;g.beginPath();g.moveTo(x+s*32,104+B[0]+oy*.5+e);g.quadraticCurveTo(x,100+(B[0]+B[1])/2-5+oy*.5+e,x-s*28,104+B[1]+oy*.5+e);g.stroke()}}
  const mx=192+ox*.7,my=272+oy*.6;g.strokeStyle=D;g.lineWidth=10;
  const O=(w,h)=>{g.save();g.beginPath();g.ellipse(mx,my,w,h,0,0,7);g.fillStyle='#2a0d10';g.fill();g.clip();g.fillStyle='#d8434e';g.beginPath();g.ellipse(mx,my+h*.95,w*.75,h*.6,0,0,7);g.fill();if(h>26){g.fillStyle='#fff';g.fillRect(mx-w,my-h,w*2,h*.4)}g.restore();g.lineWidth=7;g.beginPath();g.ellipse(mx,my,w,h,0,0,7);g.stroke()};
  switch(f.mouth){case'smile':g.beginPath();g.arc(mx,my-34,44,.2*Math.PI,.8*Math.PI);g.stroke();break;
   case'grin':g.beginPath();g.moveTo(mx-58,my-18);g.quadraticCurveTo(mx,my-4,mx+58,my-18);g.quadraticCurveTo(mx+38,my+32,mx,my+32);g.quadraticCurveTo(mx-38,my+32,mx-58,my-18);g.fillStyle='#fff';g.fill();g.lineWidth=8;g.stroke();break;
   case'open':O(24,17);break;case'shout':O(40,34);break;case'o':O(20,26);break;
   case'sad':g.beginPath();g.arc(mx,my+36,42,1.2*Math.PI,1.8*Math.PI);g.stroke();break;
   case'smirk':g.beginPath();g.moveTo(mx-32,my+4);g.quadraticCurveTo(mx+18,my+18,mx+46,my-18);g.stroke();break;
   case'wobble':g.beginPath();g.moveTo(mx-44,my);for(let i=1;i<=6;i++)g.quadraticCurveTo(mx-44+(i-.5)*14.6,my+(i%2?-15:15),mx-44+i*14.6,my);g.stroke();break;
   default:g.beginPath();g.moveTo(mx-28,my);g.lineTo(mx+28,my);g.stroke()}
  if(L.includes('tear')){g.fillStyle='#8fd6ff';for(const s of[-1,1]){g.beginPath();g.ellipse(192+s*78,232,8,20,0,0,7);g.fill()}}
  if(L.includes('sweat')){g.fillStyle='#a6e0ff';for(const[a,b]of[[318,96],[66,130]]){g.beginPath();g.moveTo(a,b-20);g.quadraticCurveTo(a+16,b+8,a,b+10);g.quadraticCurveTo(a-16,b+8,a,b-20);g.fill()}}
  if(L.includes('glass')){g.strokeStyle='#222';g.lineWidth=8;for(const s of[-1,1]){g.beginPath();g.roundRect(192+s*66-44,122,88,92,24);g.stroke()}g.beginPath();g.moveTo(170,160);g.lineTo(214,160);g.stroke()}
 })}

/* ---------- cloth ---------- */
export function cloth(c,o={},W=256,H=256){return tex(W,H,(g,w,h)=>{g.fillStyle=css(c);g.fillRect(0,0,w,h);
  if(o.stripe)for(let i=0;i<o.sn;i+=2){g.fillStyle=css(o.stripe);g.fillRect(0,(i+.5)*h/o.sn,w,h/o.sn)}
  if(o.plaid){for(let i=0;i<4;i++){g.fillStyle='rgba(20,8,8,.5)';g.fillRect(i*w/4,0,w/8,h);g.fillRect(0,i*h/4,w,h/8)}}
  o.draw?.(g,w,h);
  for(let i=0;i<14;i++){const x=rnd()*w,y=rnd()*h,q=g.createLinearGradient(x,y,x+rr(26,48),y+rr(-6,6));const a=rr(.02,.07);q.addColorStop(0,'rgba(0,0,0,0)');q.addColorStop(.5,`rgba(0,0,0,${a})`);q.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=q;g.fillRect(x-4,y-rr(30,90),50,rr(60,150))}
  for(let y=0;y<h;y+=3){g.fillStyle=`rgba(0,0,0,${.025+.03*rnd()})`;g.fillRect(0,y,w,1)}grain(g,w,h,2600,.1,1.6);
  const e=g.createLinearGradient(0,0,0,h);e.addColorStop(0,'rgba(255,255,255,.07)');e.addColorStop(.6,'rgba(0,0,0,0)');e.addColorStop(1,'rgba(0,0,0,.22)');g.fillStyle=e;g.fillRect(0,0,w,h);
  if(o.hand){g.fillStyle=css(o.hand);g.fillRect(0,h*.8,w,h*.2);g.fillStyle='rgba(0,0,0,.28)';g.fillRect(0,h*.8,w,4);g.fillStyle=css(o.cuff||shade(c,.8));g.fillRect(0,h*.75,w,h*.05)}
  if(o.shoe){g.fillStyle=css(o.shoe);g.fillRect(0,h*.5,w,h*.5);g.fillStyle='#f4f0ea';g.fillRect(0,h*.84,w,h*.16);g.fillStyle='rgba(0,0,0,.3)';g.fillRect(0,h*.5,w,5)}
  if(o.belt){g.fillStyle=css(o.belt);g.fillRect(0,h*.91,w,h*.09);g.fillStyle='#d9b45a';if(o.buckle)g.fillRect(w*.44,h*.905,w*.12,h*.1)}
 })}
export const boxM=(front,side,top)=>{const s=M({map:side}),t=typeof top=='object'?top:mat(top);return[s,s,t,t,M({map:front}),s]};

/* ---------- hair ---------- */
const hairT={};export function hairM(c){return hairT[c]??=M({map:tex(128,256,(g,w,h)=>{g.fillStyle=css(c);g.fillRect(0,0,w,h);for(let i=0;i<150;i++){g.strokeStyle=rnd()>.5?`rgba(255,235,210,${rr(.03,.2)})`:`rgba(0,0,0,${rr(.08,.4)})`;g.lineWidth=rr(1,3);const x=rnd()*w;g.beginPath();g.moveTo(x,0);g.lineTo(x+rr(-6,6),h);g.stroke()}const q=g.createLinearGradient(0,0,0,h);q.addColorStop(.0,'rgba(0,0,0,.1)');q.addColorStop(.25,'rgba(255,255,255,.14)');q.addColorStop(1,'rgba(0,0,0,.3)');g.fillStyle=q;g.fillRect(0,0,w,h)}),side:THREE.DoubleSide})}
export function lockGeo(pts,w0,fl=.4){const n=pts.length,R=7,pos=[],uv=[],ix=[];const T=new THREE.Vector3(),N=new THREE.Vector3(),B=new THREE.Vector3(),c=new THREE.Vector3(0,.5,0);
 for(let i=0;i<n;i++){const s=i/(n-1);T.subVectors(pts[Math.min(n-1,i+1)],pts[Math.max(0,i-1)]).normalize();N.subVectors(pts[i],c);N.y*=.35;if(i<n*.35)N.y+=.4;N.addScaledVector(T,-N.dot(T)).normalize();B.crossVectors(T,N).normalize();const w=w0*Math.min(1,.45+s*2)*(1-Math.pow(s,3.2)*.96);
  for(let j=0;j<=R;j++){const a=j/R*6.283;pos.push(pts[i].x+B.x*Math.cos(a)*w+N.x*Math.sin(a)*w*fl,pts[i].y+B.y*Math.cos(a)*w+N.y*Math.sin(a)*w*fl,pts[i].z+B.z*Math.cos(a)*w+N.z*Math.sin(a)*w*fl);uv.push(j/R,1-s)}}
 for(let i=0;i<n-1;i++)for(let j=0;j<R;j++){const a=i*(R+1)+j,b=a+R+1;ix.push(a,b,a+1,b,b+1,a+1)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(ix);g.computeVertexNormals();return g}
// th: 0 = front. len: how far it hangs below the dome rim
export function strand(th,len,o={}){const P=[],R=(o.r??.49),cy=.6,ht=o.ht??.37;for(let i=0;i<=11;i++){const s=i/11;let y,r;const a=.42;if(s<a||len<=0){const f=(len<=0?s:s/a)*(Math.PI/2)*(len<=0?(1+len):1);r=R*Math.sin(f);y=cy+ht*Math.cos(f)}else{const k=(s-a)/(1-a);r=R+(o.out||0)*k*k;y=cy-len*k}const t=th+(o.curl||0)*s*s;P.push(new THREE.Vector3((o.cx||0)*(1-s)+Math.sin(t)*r,y,Math.cos(t)*r))}return lockGeo(P,o.w??.15,o.fl)}
export function hair(h,c,list){const m=new THREE.Mesh(mergeGeometries(list),hairM(c));m.castShadow=m.receiveShadow=true;h.add(m);return m}
export function fringe(n,len,sp=.8,o={}){const a=[];for(let i=0;i<n;i++)a.push(strand(-sp+2*sp*i/(n-1)+rr(-.05,.05),len+rr(-.05,.04),{w:.15,curl:rr(-.15,.15),...o,cx:o.part||0}));return a}
export function around(n,len,from=.85,o={}){const a=[];for(let i=0;i<n;i++){const t=from+(6.283-2*from)*i/(n-1);a.push(strand(t+rr(-.05,.05),len*rr(.86,1.1),{w:.17,out:rr(0,.06),curl:rr(-.12,.12),...o}))}return a}

/* ---------- avatars: small round head, wide square torso, square limbs ---------- */
export const cast={};const headG=(()=>{const p=[],r=.45,h=.84,b=.13;p.push(new THREE.Vector2(0,0));for(let i=0;i<=6;i++){const a=i/6*Math.PI/2;p.push(new THREE.Vector2(r-b+b*Math.sin(a),b-b*Math.cos(a)))}for(let i=0;i<=6;i++){const a=i/6*Math.PI/2;p.push(new THREE.Vector2(r-b+b*Math.cos(a),h-b+b*Math.sin(a)))}p.push(new THREE.Vector2(0,h));return new THREE.LatheGeometry(p,40)})();
const faceG=new THREE.CylinderGeometry(.455,.455,.76,24,1,true,-.84,1.68);
export function person(name,o){const g=grp(scene),S=o.s||1;g.scale.setScalar(S);const P={g,o,n:o.n,legs:[[],[]],name};
 const leg=M({map:cloth(o.pants,o.pd||{})}),sh=M({map:cloth(o.pants,{...(o.pd||{}),shoe:o.shoe||'#2b2626'})});
 for(let s=0;s<2;s++)for(let i=0;i<Math.max(1,o.n);i++)P.legs[s].push(box(g,.595,.505,.6,i==0?sh:leg,(s?1:-1)*.3,.25+i*.5,0));
 P.feet=grp(g);for(const s of[-1,1])box(P.feet,.58,.17,.66,o.shoe||0x2b2626,s*.3,.085,.02);P.feet.visible=false;
 const b=P.body=grp(g);
 box(b,1.2,1.15,.6,boxM(cloth(o.shirt,{...(o.sd||{}),...o.front,belt:o.belt,buckle:1}),cloth(o.shirt,{...(o.sd||{}),belt:o.belt}),o.shirt),0,.575,0);
 const sl=o.sleeve||o.shirt,am=(()=>{const t=cloth(sl,{...(o.ad||o.sd||{}),hand:o.skin,cuff:o.cuff});const m=M({map:t});return[m,m,mat(new THREE.Color(sl).getHex()),mat(o.skin),m,m]})();
 P.arms=[-1,1].map(s=>{const a=grp(b,s*.9,.9,0);box(a,.585,1.14,.585,am,0,-.33,0);return a});
 const h=P.head=grp(b,0,1.15,0);const hm=new THREE.Mesh(headG,mat(o.skin));hm.castShadow=hm.receiveShadow=true;h.add(hm);
 P.face=new THREE.Mesh(faceG,M({transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2}));P.face.position.y=.42;h.add(P.face);
 o.extra&&o.extra(P,h,b);cast[name]=P;return P}
export const cap=(h,c,y=.98,r=.52)=>{const m=new THREE.Mesh(new THREE.SphereGeometry(r,28,14,0,6.283,0,Math.PI/2),M({map:cloth(c)}));m.scale.y=.72;m.position.y=y-.36;m.castShadow=true;h.add(m);return m};

/* ---------- street ---------- */
export const town=grp(scene);
export const asph=tex(512,512,(g,w)=>{g.fillStyle='#5d5653';g.fillRect(0,0,w,w);grain(g,w,w,9000,.16,2)},[14,2]);
const conc=tex(512,512,(g,w)=>{g.fillStyle='#cfc6b8';g.fillRect(0,0,w,w);grain(g,w,w,8000,.09,2);g.fillStyle='rgba(60,45,35,.35)';g.fillRect(0,0,w,5);g.fillRect(0,0,5,w)},[3.4,6]);
const gras=tex(512,512,(g,w)=>{g.fillStyle='#4f9a2c';g.fillRect(0,0,w,w);for(let i=0;i<15000;i++){g.strokeStyle=['#67b83a','#3f8423','#7bcb48','#356f1d'][i%4];g.globalAlpha=.55;g.lineWidth=1.5;const x=rnd()*w,y=rnd()*w;g.beginPath();g.moveTo(x,y);g.lineTo(x+rr(-4,4),y-rr(4,11));g.stroke()}g.globalAlpha=1},[30,30]);
export const flat=(p,w,d,m,x,y,z)=>{const q=new THREE.Mesh(new THREE.PlaneGeometry(w,d),m);q.rotation.x=-Math.PI/2;q.position.set(x,y,z);q.receiveShadow=true;p.add(q);return q};
flat(town,160,160,M({map:gras}),0,-.03,0);flat(town,8.6,16,M({map:conc}),0,.0,-3.4);
for(const s of[-1,1])box(town,.22,.14,16,0xd8d0c4,s*4.35,.04,-3.4);
flat(town,120,8,M({map:asph}),0,.0,9.4);box(town,120,.16,.5,0xd8d0c4,0,.04,5.1);box(town,120,.16,.5,0xd8d0c4,0,.04,13.7);flat(town,120,2.6,M({map:conc}),0,.01,15.2);for(let i=-9;i<10;i++)flat(town,2.2,.2,mat(0xf0ead8),i*5,.015,9.4);
export const winMat=M({color:0xffffff,map:tex(128,128,(g,w)=>{const q=g.createLinearGradient(0,0,w,w);q.addColorStop(0,'#8fc4e8');q.addColorStop(.5,'#5f9fd0');q.addColorStop(1,'#79b4dc');g.fillStyle=q;g.fillRect(0,0,w,w);g.fillStyle='rgba(255,255,255,.28)';g.beginPath();g.moveTo(20,w);g.lineTo(70,0);g.lineTo(100,0);g.lineTo(50,w);g.fill()})});
export const wh=mat(0xf3efe8);
export const clap=c=>tex(512,512,(g,w)=>{g.fillStyle=css(c);g.fillRect(0,0,w,w);const n=14;for(let i=0;i<n;i++){const y=i*w/n,hh=w/n;let x=0;while(x<w){const l=rr(90,210);g.fillStyle=`rgba(${rnd()>.5?'255,255,255':'20,15,30'},${rr(.02,.16)})`;g.fillRect(x,y,l,hh);g.fillStyle='rgba(0,0,0,.3)';g.fillRect(x,y,2,hh);x+=l}const q=g.createLinearGradient(0,y,0,y+hh);q.addColorStop(0,'rgba(0,0,0,.38)');q.addColorStop(.2,'rgba(0,0,0,0)');q.addColorStop(1,'rgba(255,255,255,.12)');g.fillStyle=q;g.fillRect(0,y,w,hh)}for(let i=0;i<260;i++){g.fillStyle=`rgba(20,15,25,${rr(.03,.12)})`;g.fillRect(rnd()*w,rnd()*w,rr(15,70),1.5)}});
export const shing=c=>tex(512,256,(g,w,h)=>{g.fillStyle=css(c);g.fillRect(0,0,w,h);for(let i=0;i<10;i++)for(let j=0;j<17;j++){g.fillStyle=`rgba(${rnd()>.5?'255,255,255':'0,0,0'},${rr(.02,.2)})`;g.fillRect(j*32-(i%2)*16,i*h/10,31,h/10);g.fillStyle='rgba(0,0,0,.35)';g.fillRect(j*32-(i%2)*16,i*h/10,32,3)}});
export function win(g,x,y,z,w=1.15,h=1.5){box(g,w+.26,h+.26,.1,wh,x,y,z);box(g,w,h,.14,winMat,x,y,z);box(g,.07,h,.18,wh,x,y,z);box(g,w,.07,.18,wh,x,y,z);box(g,w+.4,.12,.28,wh,x,y-h/2-.16,z+.04)}
function house(x,z,ry,c,rc,dc){const g=grp(town,x,0,z);g.rotation.y=ry;const w=6.6,h=5.6,d=5,wm=M({map:clap(c)}),rm=M({map:shing(rc),side:2});box(g,w,h,d,wm,0,h/2+.4,0);box(g,w+.1,.5,d+.1,0x57504c,0,.2,0);
 for(const s of[-1,1])box(g,.26,h,.26,wh,s*w/2,h/2+.4,d/2);box(g,w+.3,.22,.3,wh,0,h+.4,d/2);box(g,w+.2,.2,.16,wh,0,3.2,d/2+.02);
 const rh=2.1,sl=Math.hypot(d/2+.5,rh),an=Math.atan2(rh,d/2+.5);for(const s of[-1,1]){const r=box(g,w+.9,.14,sl,rm,0,h+.4+rh/2,s*(d/2+.5)/2);r.rotation.x=s*an}
 const tri=new THREE.Shape([new THREE.Vector2(-d/2,0),new THREE.Vector2(d/2,0),new THREE.Vector2(0,rh*.92)]);for(const s of[-1,1]){const m=new THREE.Mesh(new THREE.ShapeGeometry(tri),M({color:c,side:2}));m.rotation.y=Math.PI/2;m.position.set(s*w/2,h+.4,0);g.add(m)}
 box(g,.7,1.5,.7,0x8a4a3a,w*.28,h+2.4,-.5);
 for(const X of[-2.1,0,2.1])win(g,X,4.6,d/2+.03);win(g,-2,1.95,d/2+.03);win(g,2,1.95,d/2+.03);
 box(g,1.45,2.5,.1,wh,0,1.6,d/2+.03);box(g,1.15,2.3,.16,dc,0,1.5,d/2+.04);box(g,.8,.75,.18,winMat,0,2.05,d/2+.045);const k=new THREE.Mesh(new THREE.SphereGeometry(.07,10,8),mat(0xe8bf4a));k.position.set(.42,1.4,d/2+.18);g.add(k);
 /* porch */box(g,w,.36,1.7,0x6f6660,0,.2,d/2+.85);box(g,w+.3,.16,2,0x3a3536,0,3.15,d/2+.9);box(g,w+.34,.2,.12,wh,0,3.02,d/2+1.88);for(const X of[-w/2+.15,-1.15,1.15,w/2-.15])box(g,.2,2.7,.2,wh,X,1.7,d/2+1.6);
 for(const s of[-1,1]){box(g,2,.09,.1,wh,s*2.15,1.15,d/2+1.6);for(let i=0;i<6;i++)box(g,.07,.75,.07,wh,s*(1.35+i*.32),.75,d/2+1.6)}for(let i=0;i<2;i++)box(g,2,.18,.4,0x4c4644,0,.09+i*.12-.02,d/2+2.05-i*.25);
 flat(g,1.7,3.4,M({map:conc}),0,.02,d/2+3.5);return g}
const HC=[[0x7fb0d8,0x7c8ba0,0x3f5f8a],[0xe3c878,0xa07a52,0x6b4326],[0xd79ab0,0x6d6474,0xf3efe8],[0xa78fc4,0x4d4a72,0x5a3596],[0x9cc29a,0x59645a,0x8a3a32],[0xd98a72,0x5c4a48,0x2d4a6a]];{const q=+(new URLSearchParams(location.search).get('seed')||1);for(let i=1;i<q;i++)HC.push(HC.shift())}
[-11,-3,5].forEach((z,i)=>{if(z>3)z=2.2;house(-12.2,[-13.6,-5.7,2.2][i],Math.PI/2,...HC[i]);house(12.2,[-13.6,-5.7,2.2][i],-Math.PI/2,...HC[[3,4,0][i]])});
for(let i=-3;i<4;i++)house(i*8.2,21,Math.PI,...HC[(i+9)%6]);for(const x of[-21,21])house(x,-17,0,...HC[x>0?1:5]);
/* fences */const fb=new THREE.BoxGeometry(.2,1.05,.07),fp=[];function fence(x0,z0,x1,z1){const L=Math.hypot(x1-x0,z1-z0),n=Math.round(L/.34),a=Math.atan2(x1-x0,z1-z0);for(let i=0;i<=n;i++){const k=i/n;const m=new THREE.Matrix4().makeRotationY(a+Math.PI/2).setPosition(x0+(x1-x0)*k,.6,z0+(z1-z0)*k);fp.push(fb.clone().applyMatrix4(m));const t=new THREE.CylinderGeometry(0,.142,.14,4).rotateY(Math.PI/4).scale(1,1,.36).translate(0,.595,0).applyMatrix4(m);fp.push(t)}for(const y of[.4,.85]){const b=new THREE.BoxGeometry(L,.1,.06).applyMatrix4(new THREE.Matrix4().makeRotationY(a+Math.PI/2).setPosition((x0+x1)/2,y,(z0+z1)/2));fp.push(b)}}
for(const s of[-1,1]){fence(s*4.75,4.4,s*4.75,3.1);fence(s*4.75,1.3,s*4.75,-4.8);fence(s*4.75,-6.6,s*4.75,-10.6);fence(s*4.75,4.5,s*18,4.5)}
for(let i=-3;i<3;i++)fence(i*8.2+1.2,16.6,i*8.2+7,16.6);
const part=(L,m)=>{for(const k of[-1,0,1]){const q=L.filter(g=>{g.computeBoundingBox();const x=(g.boundingBox.min.x+g.boundingBox.max.x)/2,z=(g.boundingBox.min.z+g.boundingBox.max.z)/2;const side=Math.abs(x)>3&&Math.abs(x)<10&&z<14?Math.sign(x):0;return side==k});if(!q.length)continue;const o=new THREE.Mesh(mergeGeometries(q.map(g=>g.index?g.toNonIndexed():g)),m);o.castShadow=o.receiveShadow=true;o.userData.side=k;town.add(o)}};part(fp,wh);
/* plants */const leafT=tex(256,256,(g,w)=>{for(let i=0;i<70;i++){g.save();g.translate(rr(30,226),rr(30,226));g.rotate(rnd()*6.3);g.fillStyle=['#2f6b22','#3f8a2c','#265a1c','#56a338'][i%4];g.beginPath();g.ellipse(0,0,19,8,0,0,7);g.fill();g.strokeStyle='rgba(0,0,0,.25)';g.beginPath();g.moveTo(-17,0);g.lineTo(17,0);g.stroke();g.restore()}});
const leafM=M({map:leafT,alphaTest:.5,side:2});const LV=[];function leaves(cx,cy,cz,r,n,s=1.1){for(let i=0;i<n;i++){const u=rnd()*2-1,a=rnd()*6.283,q=Math.sqrt(1-u*u),k=r*rr(.72,1.03);const p=new THREE.Vector3(cx+q*Math.cos(a)*k,cy+u*k*.85,cz+q*Math.sin(a)*k);const g=new THREE.PlaneGeometry(s,s);const nn=new THREE.Vector3(p.x-cx,p.y-cy+.3*r,p.z-cz).normalize();const pos=g.attributes.position,no=g.attributes.normal;const e=new THREE.Quaternion().setFromEuler(new THREE.Euler(rnd()*6,rnd()*6,rnd()*6));const v=new THREE.Vector3();for(let j=0;j<4;j++){v.fromBufferAttribute(pos,j).applyQuaternion(e).add(p);pos.setXYZ(j,v.x,v.y,v.z);no.setXYZ(j,nn.x,nn.y,nn.z)}LV.push(g)}const b=new THREE.Mesh(new THREE.SphereGeometry(r*.72,12,10),mat(0x244f1a));b.scale.y=.85;b.position.set(cx,cy,cz);b.castShadow=true;town.add(b)}
for(const[x,z]of[[-7.2,-9.6],[7.2,-9.6],[-6.6,-1.8],[6.6,-1.8],[-9,16.5],[9,16.5]]){cyl(town,.16,.26,2.6,dwood,x,1.3,z);leaves(x,3.7,z,1.5,150);leaves(x+.9,3.2,z+.4,.9,60);leaves(x-.8,4.4,z-.3,1,60)}
for(const s of[-1,1])for(const z of[-8.6,-4,-.2,3.6])leaves(s*5.5,.5,z,.6,50,.6);
part(LV,leafM);
for(const s of[-1,1]){for(let i=0;i<13;i++){const b=new THREE.Mesh(new THREE.SphereGeometry(.13,10,8),mat([0xe8533f,0xf3efe8,0xf2c63c][i%3]));b.position.set(s*5.15,.12,-4.6+i*.45);b.castShadow=true;town.add(b)}}
for(let i=0;i<22;i++){const a=i/22*6.283,r=rr(44,58);const b=new THREE.Mesh(new THREE.SphereGeometry(rr(7,12),20,14),mat([0x5aa338,0x6bb544,0x4b9130][i%3]));b.position.set(Math.sin(a)*r,-2,Math.cos(a)*r);town.add(b)}
/* lamps, mailboxes, bins */export const lampMat=new THREE.MeshBasicMaterial({color:0xfff6e0});const ir=mat(0x1d1d22);
for(const[x,z]of[[-4.1,-8.4],[4.1,-8.4],[-4.1,-2.6],[4.1,-2.6],[-4.1,3.8],[4.1,3.8]]){const g=grp(town,x,0,z);box(g,.42,.5,.42,ir,0,.25,0);box(g,.16,4.1,.16,ir,0,2.2,0);box(g,.46,.56,.46,lampMat,0,4.5,0);box(g,.66,.12,.66,ir,0,4.84,0);box(g,.4,.12,.4,ir,0,4.94,0);box(g,.5,.08,.5,ir,0,4.2,0)}
export function mailbox(p,x,z,ry){const g=grp(p,x,0,z);g.rotation.y=ry;box(g,.16,1.2,.16,dwood,0,.6,0);const a=cyl(g,.26,.26,.8,0x4c4a50,0,1.42,0,20);a.rotation.x=1.57;box(g,.52,.28,.8,0x4c4a50,0,1.28,0);box(g,.05,.3,.14,0xd23f35,.29,1.6,.1);return g}
for(const z of[1.0,-5.1])for(const s of[-1,1])mailbox(town,s*4.2,z,-s*1.57);
for(const[x,c]of[[-5.6,0x2a5fb0],[-6.9,0x2f8a3a]]){const g=grp(town,x,0,3.6);box(g,1,1.3,1,c,0,.75,0,.06);const l=box(g,1.1,.12,1.12,c,0,1.46,0,.04);l.rotation.x=.04;box(g,.5,.1,.08,0x16161a,0,1.25,.54)}
export const post=mailbox(grp(scene),0,0,0);
const cm=new THREE.MeshBasicMaterial({color:0xffffff,fog:false,transparent:false});export const clouds=grp(town);clouds.mat=cm;for(const[x,y,z,s]of[[-16,19,-36,1],[13,24,-38,1.2],[34,20,-10,1],[-36,22,-2,1.2],[-34,17,14,1],[36,24,10,1.1],[-10,21,40,1],[12,18,40,1.1]]){const g=grp(clouds,x,y,z);g.scale.setScalar(s);g.lookAt(0,y,0);for(const[a,b,w,h]of[[0,0,11,2.2],[-2,1.6,6,2.4],[2.6,1.2,5,2]]){const m=new THREE.Mesh(new RoundedBoxGeometry(w,h,1.4,6,.69),cm);m.position.set(a,b,0);g.add(m)}}
for(const c of town.children){const x=c.position.x;if(c.userData.side===undefined&&Math.abs(x)>3&&Math.abs(x)<10&&c.position.z<14&&c.position.y<6)c.userData.side=Math.sign(x)}
export const nearSide=s=>town.children.forEach(c=>{if(c.userData.side)c.visible=c.userData.side!==s});
/* bank */{const b=grp(town,0,0,-15.5);const st=M({map:tex(512,512,(g,w)=>{g.fillStyle='#d8cbb2';g.fillRect(0,0,w,w);for(let i=0;i<12;i++)for(let j=0;j<7;j++){g.fillStyle=`rgba(${rnd()>.5?'255,255,255':'70,50,30'},${rr(.02,.13)})`;g.fillRect(j*84-(i%2)*42,i*43,82,41);g.fillStyle='rgba(70,50,30,.35)';g.fillRect(j*84-(i%2)*42,i*43,84,3);g.fillRect(j*84-(i%2)*42,i*43,3,43)}grain(g,w,w,3000,.08)})});box(b,9.4,6,5,st,0,3,0);for(let i=0;i<3;i++)box(b,9.6-i*.3,.2,7.6-i*.7,0xbdb2a0,0,.1+i*.2,.6);
 for(const x of[-3.7,-1.75,1.75,3.7]){cyl(b,.32,.37,4,wh,x,2.7,3.1,24);box(b,.95,.24,.95,wh,x,4.75,3.1);box(b,.95,.2,.95,wh,x,.7,3.1)}box(b,9.8,1.15,6.6,wh,0,5.4,.5);
 const s=new THREE.Shape([new THREE.Vector2(-5.1,0),new THREE.Vector2(5.1,0),new THREE.Vector2(0,1.9)]);const pm=new THREE.Mesh(new THREE.ExtrudeGeometry(s,{depth:6.6,bevelEnabled:false}),wh);pm.position.set(0,5.97,-2.8);pm.castShadow=true;b.add(pm);
 box(b,2.1,3.1,.16,0x3f3a3c,0,2.1,2.52);for(const x of[-.5,.5]){box(b,.86,2.8,.2,dwood,x,2.05,2.53);box(b,.06,.5,.1,0xe8bf4a,x*.28,2,2.68)}win(b,-2.75,2.6,2.53,1,1.9);win(b,2.75,2.6,2.53,1,1.9);
 const t=tex(1024,256,(g,w,h)=>{g.fillStyle='#8a2430';g.fillRect(0,0,w,h);g.strokeStyle='#e8cf8a';g.lineWidth=12;g.strokeRect(16,16,w-32,h-32);g.font='800 128px Montserrat';g.textAlign='center';g.fillStyle='#fff';g.fillText('TOWN BANK',w/2,174)});plane(b,5.2,1.1,t,0,5.4,3.83)}

/* ---------- vault ---------- */
export const vault=grp(scene,-100,0,0);export const gold=new THREE.MeshPhongMaterial({color:0xf2b632,shininess:90,specular:0xffe9a0,emissive:0x4a2c00});
{const mt=M({map:tex(512,512,(g,w)=>{g.fillStyle='#6d737c';g.fillRect(0,0,w,w);for(let i=0;i<500;i++){g.fillStyle=`rgba(${rnd()>.5?'255,255,255':'0,0,0'},${rr(.01,.07)})`;g.fillRect(0,rnd()*w,w,rr(1,3))}})});const fl=M({map:tex(512,512,(g,w)=>{for(let i=0;i<4;i++)for(let j=0;j<4;j++){g.fillStyle=(i+j)%2?'#8d8a88':'#a5a19d';g.fillRect(i*128,j*128,127,127)}grain(g,w,w,4000,.08)},[2,2])});
 flat(vault,14,14,fl,0,0,0);box(vault,14,8,.4,mt,0,4,-4);for(const s of[-1,1])box(vault,.4,8,14,mt,s*5,4,0);
 for(let j=0;j<6;j++)for(let i=0;i<8;i++){box(vault,1.12,.86,.1,0x8a9099,-4.2+i*1.2,1+j*.96,-3.76);const k=cyl(vault,.07,.07,.06,0xd9b45a,-4.2+i*1.2,1+j*.96,-3.68,10);k.rotation.x=1.57;box(vault,.4,.14,.04,0xf3efe8,-4.2+i*1.2,1.24+j*.96,-3.7)}
 box(vault,6,.3,2,dwood,-.2,.15,-2.4);const bg=new THREE.CylinderGeometry(.42,.56,.34,4,1).rotateY(Math.PI/4).scale(1,1,.5);vault.bars=[];for(let j=0;j<3;j++)for(let i=0;i<5-j;i++)for(let k=0;k<2;k++){const b=new THREE.Mesh(bg,gold);b.castShadow=true;b.position.set(-2.2+i*.9+j*.45,.47+j*.35,-2.7+k*.55);vault.add(b);vault.bars.push(b)}}
export const sack=grp(scene);{const m=M({map:cloth(0xb59468)});const s=new THREE.Mesh(new THREE.SphereGeometry(.7,22,16),m);s.scale.set(1,.92,.85);s.position.y=.6;s.castShadow=true;sack.add(s);cyl(sack,.36,.16,.36,m,0,1.36,0,14);cyl(sack,.18,.18,.1,0x6b4326,0,1.2,0,14);const t=tex(128,128,g=>{g.font='800 110px Montserrat';g.textAlign='center';g.fillStyle='#4a3018';g.fillText('$',64,104)});plane(sack,.7,.7,t,0,.6,.62)}

/* ---------- bedroom ---------- */
export const room=grp(scene,100,0,0);
{const wall=M({map:tex(512,512,(g,w)=>{g.fillStyle='#b9a9d6';g.fillRect(0,0,w,w);for(let i=0;i<16;i+=2){g.fillStyle='rgba(255,255,255,.14)';g.fillRect(i*32,0,32,w)}grain(g,w,w,3000,.05)},[2,1])});
 const fl=M({map:tex(512,512,(g,w)=>{for(let i=0;i<8;i++){g.fillStyle=['#c0864f','#b47a45','#cb9159','#ad733f'][i%4];g.fillRect(i*64,0,63,w);for(let k=0;k<14;k++){g.strokeStyle=`rgba(60,28,8,${rr(.08,.25)})`;const x=i*64+rnd()*60;g.beginPath();g.moveTo(x,0);g.bezierCurveTo(x+5,w*.3,x-5,w*.6,x,w);g.stroke()}g.fillStyle='rgba(40,18,5,.6)';g.fillRect(i*64+62,0,2,w)}},[3,3])});
 flat(room,14,14,fl,0,0,0);box(room,14,9,.3,wall,0,4.5,-3.1);for(const s of[-1,1])box(room,.3,9,14,wall,s*5,4.5,0);box(room,12,.4,.1,wh,0,.2,-2.92);
 const sky=tex(256,256,(g,w)=>{const l=g.createLinearGradient(0,0,0,w);l.addColorStop(0,'#0a1440');l.addColorStop(1,'#2d4390');g.fillStyle=l;g.fillRect(0,0,w,w);g.fillStyle='#fff6d8';g.beginPath();g.arc(170,80,32,0,7);g.fill();g.fillStyle='#fff';for(let i=0;i<30;i++)g.fillRect(rnd()*w,rnd()*w,2.5,2.5)});box(room,2.7,2.7,.12,wh,-1.9,4,-2.92);const sm=new THREE.Mesh(new THREE.PlaneGeometry(2.4,2.4),new THREE.MeshBasicMaterial({map:sky}));sm.position.set(-1.9,4,-2.85);room.add(sm);box(room,.09,2.4,.08,wh,-1.9,4,-2.82);box(room,2.4,.09,.08,wh,-1.9,4,-2.82);const cu=M({map:cloth(0xc9566a)});for(const s of[-1,1])for(let i=0;i<4;i++)cyl(room,.12,.13,3.3,cu,-1.9+s*(1.3+i*.17),4,-2.7,10);box(room,4.3,.1,.1,dwood,-1.9,5.7,-2.68);
 box(room,2.3,.5,3.5,wood,-3.4,.45,-1.2);box(room,2.2,.4,3.3,M({map:cloth(0xf3efe8)}),-3.4,.85,-1.15,.1);box(room,2.3,.34,2.2,M({map:cloth(0x35a39b,{stripe:0xf2d06a,sn:12})}),-3.4,.98,-.55,.1);box(room,1.5,.32,.7,M({map:cloth(0xfaf6ee)}),-3.4,1.15,-2.35,.14);box(room,2.4,1.9,.18,wood,-3.4,1,-2.88);
 box(room,1.2,1.2,1,wood,3.6,.6,-2.3);for(const y of[.4,.85])box(room,1,.36,.06,dwood,3.6,y,-1.78);cyl(room,.1,.2,.5,0xf3efe8,3.6,1.45,-2.3);cyl(room,.28,.5,.55,new THREE.MeshBasicMaterial({color:0xffe2a8}),3.6,1.95,-2.3);
 const ch=tex(256,1024,(g,w,h)=>{g.fillStyle='#f6ecd2';g.fillRect(0,0,w,h);g.fillStyle='#4a3018';g.font='800 46px Montserrat';for(let i=1;i<8;i++){const y=h-i*128;g.fillRect(0,y-4,80,7);g.fillText(i,104,y+16)}for(let i=0;i<40;i++)g.fillRect(0,h-i*25.6-2,i%5?30:50,4);grain(g,w,h,1500,.06)});plane(room,1,4,ch,1.75,2.15,-2.9);
 const t=grp(room,2.6,0,-2.2),bm=M({map:cloth(0xa8734a)});const sp=(r,x,y,z,m=bm)=>{const s=new THREE.Mesh(new THREE.SphereGeometry(r,16,12),m);s.position.set(x,y,z);s.castShadow=true;t.add(s)};sp(.42,0,.42,0);sp(.33,0,1.02,.02);for(const s of[-1,1]){sp(.12,s*.25,1.3,0);sp(.15,s*.4,.55,.15);sp(.17,s*.25,.16,.35);sp(.035,s*.11,1.08,.33,mat(0x111111))}sp(.12,0,.94,.28,mat(0xe0c09a));
 const rg=new THREE.Mesh(new THREE.CylinderGeometry(2.1,2.1,.04,44),M({map:cloth(0xd98ea0)}));rg.position.set(.3,.03,.3);rg.receiveShadow=true;room.add(rg)}
export const roomLamp=new THREE.PointLight(0xffb866,38,14,1.8);roomLamp.position.set(103,2.6,-1.2);scene.add(roomLamp);
/* misc */
export const balloon=grp(scene);{const m=new THREE.MeshPhongMaterial({color:0xe0473c,shininess:80,specular:0x888888});const s=new THREE.Mesh(new THREE.SphereGeometry(.62,28,22),m);s.scale.y=1.18;s.castShadow=true;balloon.add(s);cyl(balloon,.02,.09,.12,0xe0473c,0,-.77,0,10);const t=tex(256,256,g=>{g.font='800 210px Montserrat';g.textAlign='center';g.fillStyle='#fff';g.fillText('6',128,200)});const p=plane(balloon,.85,.85,t,0,.02,.64);box(balloon,.015,1.5,.015,0xffffff,0,-1.55,0)}
function inst(n,geo,m){const i=new THREE.InstancedMesh(geo,m,n);i.frustumCulled=false;i.castShadow=true;scene.add(i);return i}
export const confetti=inst(220,new THREE.BoxGeometry(.11,.11,.015),M({}));{const c=new THREE.Color();for(let i=0;i<220;i++)confetti.setColorAt(i,c.setHex([0xe0473c,0xf2c63c,0x2fa3c9,0x5aa338,0xa78fc4][i%5]))}
export const coins=inst(90,new THREE.CylinderGeometry(.15,.15,.045,18),gold);
const pT=tex(64,64,g=>{const q=g.createRadialGradient(32,32,2,32,32,31);q.addColorStop(0,'rgba(255,255,255,.9)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(0,0,64,64)});
export const puff=inst(22,new THREE.PlaneGeometry(.9,.9),new THREE.MeshBasicMaterial({map:pT,transparent:true,depthWrite:false,opacity:.7}));puff.castShadow=false;
export const popb=[0,1].map(()=>box(scene,.59,.5,.6,0x39455e,0,0,0));popb.mats=[M({map:cloth(0x39455e)}),M({map:cloth(0x3f6ea8)})];
