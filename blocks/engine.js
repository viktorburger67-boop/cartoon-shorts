import * as WD from './world.js';
export * from './world.js';
const {THREE,scene,cast,town,vault,room,roomLamp,balloon,confetti,coins,puff,popb,sack,post,clouds,winMat,lampMat,faceTex,nearSide,person}=WD;
const Q=new URLSearchParams(location.search);export const DIR=Q.get('dir');
const W=1080,H=1920,FPS=30;
const O=document.getElementById('o'),g2=O.getContext('2d');
const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W,H,false);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=1.0;
const cam=new THREE.PerspectiveCamera(40,W/H,.1,200);
const hemi=new THREE.HemisphereLight(0xffffff,0xffffff,1);scene.add(hemi);
const sun=new THREE.DirectionalLight(0xffffff,1);sun.castShadow=true;sun.shadow.mapSize.set(4096,4096);sun.shadow.radius=2.2;sun.shadow.bias=-.0006;sun.shadow.normalBias=.03;scene.add(sun,sun.target);
export const words=await(await fetch(DIR+'/words.json')).json();
export const w=i=>words[i].s;   // start time of narration word number i
/* ---- helpers ---- */
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),S=x=>{x=cl(x);return x*x*(3-2*x)},K=(t,a,b)=>S((t-a)/(b-a)),mix=(a,b,k)=>a+(b-a)*k;
export const back=x=>{x=cl(x);const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)},pop=(t,a,d=.3)=>t<a?0:back((t-a)/d);
export const bounce=x=>{x=cl(x);const n=7.56,d=2.75;if(x<1/d)return n*x*x;if(x<2/d)return n*(x-=1.5/d)*x+.75;if(x<2.5/d)return n*(x-=2.25/d)*x+.9375;return n*(x-=2.625/d)*x+.984};
export const hash=n=>{const x=Math.sin(n*127.1+11.7)*43758.5;return x-Math.floor(x)};
const gradT={};const sky=(a,b,c)=>{const k=a+b+c;if(gradT[k])return gradT[k];const q=document.createElement('canvas');q.width=4;q.height=512;const x=q.getContext('2d'),l=x.createLinearGradient(0,0,0,512);l.addColorStop(0,a);l.addColorStop(.6,b);l.addColorStop(1,c);x.fillStyle=l;x.fillRect(0,0,4,512);const t=new THREE.CanvasTexture(q);t.colorSpace=THREE.SRGBColorSpace;return gradT[k]=t};
export const LT={day:{h:[0xcfe4ff,0xb49a78,2.0],s:[0xffe6bf,4.4,[6,11,9]],sky:['#2f86dc','#8fcdf5','#dff1fb'],fog:[0xcfe6f5,34,110],win:0,c:0xffffff},
 drama:{h:[0xd8d4e8,0x9a7a68,1.5],s:[0xffc58a,4.6,[-9,7,8]],sky:['#4a6fa8','#d9a98a','#ffd9a8'],fog:[0xe8c8a8,30,100],win:0,c:0xffe6d0},
 night:{h:[0x6f86d8,0x2a3050,1.5],s:[0x9fb4ff,1.5,[-6,14,8]],sky:['#060b24','#14204e','#2c3c78'],fog:[0x16224c,26,85],win:0xffb84a,c:0x2c3866},
 vault:{h:[0xb8c4e0,0x605a68,1.7],s:[0xfff0d8,3.2,[4,10,8]],sky:['#10142c','#1a2044','#1a2044'],fog:[0x1a2044,24,70],win:0,c:0},
 void:{h:[0x8fa0d8,0x202840,.8],s:[0xfff4e0,4.5,[8,4,8]],sky:['#02030a','#04060f','#070a18'],fog:[0x04060f,400,900],win:0,c:0},
 room:{h:[0xa8acdc,0x6a5560,1.7],s:[0xc8d2ff,2.0,[-4,7,9]],sky:['#10142c','#1a2044','#1a2044'],fog:[0x1a2044,30,80],win:0,c:0}};
export const bg=k=>{town.rotation.y=k=='L'?-Math.PI/2:k=='R'?Math.PI/2:0;town.position.set(0,0,k=='L'||k=='R'?1:0);nearSide(k=='L'?1:k=='R'?-1:0)};
export function light(k,cx=0,cz=0,r=13){const L=LT[k];hemi.color.set(L.h[0]);hemi.groundColor.set(L.h[1]);hemi.intensity=L.h[2];sun.color.set(L.s[0]);sun.intensity=L.s[1];sun.position.set(cx+L.s[2][0]*2,L.s[2][1]*2,cz+L.s[2][2]*2);sun.target.position.set(cx,1,cz);const c=sun.shadow.camera;c.left=-r;c.right=r;c.top=r;c.bottom=-r;c.near=1;c.far=70;c.updateProjectionMatrix();
 scene.background=sky(...L.sky);scene.fog=new THREE.Fog(...L.fog);winMat.emissive.set(L.win);lampMat.color.set(L.win?0xfff0c8:0xf4efe4);LK=k;clouds.mat.color.set(L.c||0xffffff);
 const inn=k=='vault'||k=='room'||k=='void';town.visible=!inn;vault.visible=k=='vault';room.visible=k=='room';roomLamp.visible=k=='room'}
export let T=0;let LK='day',shake=0,over=[];export const setShake=x=>{shake=x};export const setFog=(c,a,b)=>{scene.fog=new THREE.Fog(c,a,b)};export const overlay=f=>over.push(()=>f(g2));
export function C(px,py,pz,tx,ty,tz,fov=40,roll=0){cam.fov=fov;cam.position.set(px,py,pz);cam.up.set(Math.sin(roll),Math.cos(roll),0);cam.lookAt(tx,ty,tz)}
const F0={eye:'open',lx:0,ly:0,brow:'flat',mouth:'smile'};
export const blink=s=>{const p=2.1+hash(s)*1.4,x=(T+hash(s+3)*p)%p;return x<.12};
export const talk=(a='open',b='smile')=>{const x=Math.sin(T*23)+.6*Math.sin(T*37+1);return x>.35?a:x>-.5?'open':b};
// put a person on stage. p:{x,z,y,ry,n,f,L:[fwd,out],R:[..],hx,hy,hz,lean,bob,walk}
export function P(name,p){const c=cast[name],o=c.o,s=o.s||1,id=name.charCodeAt(0)+name.length*7;c.g.visible=true;const n=p.n??o.n;
 const br=Math.sin(T*3.1+id)*.012;let wy=0;
 c.legs.forEach((L,j)=>L.forEach((m,i)=>{m.visible=i<n;m.position.y=.25+i*.5;m.position.z=0;m.rotation.x=0;if(p.walk){const a=Math.sin(p.walk+j*Math.PI)*.5;const h=n*.5;const dy=h-m.position.y;m.position.z=-Math.sin(a)*dy;m.position.y=h-Math.cos(a)*dy;m.rotation.x=a}}));
 if(p.walk)wy=Math.abs(Math.sin(p.walk))*.09;
 const stub=n==0?.16:0;c.feet.visible=n==0;c.feet.position.y=0;c.body.position.y=n*.5+stub+br+wy+(p.gap||0);c.body.scale.y=1+br*.4;c.body.rotation.set(p.lean||0,p.tw||0,p.tilt||0);
 c.g.position.set(p.x||0,(p.y||0)+(p.up||0),p.z||0);c.g.rotation.set(p.gx||0,p.ry||0,p.gz||0);
 const sw=p.walk?Math.sin(p.walk)*.7:0;const L=p.L||[sw,.08],Rr=p.R||[-sw,.08];
 c.arms[0].rotation.set(-L[0],0,-Math.max(L[1]*.8,-.16));c.arms[1].rotation.set(-Rr[0],0,Math.max(Rr[1]*.8,-.16));
 c.head.rotation.set((p.hx||0)+Math.sin(T*2.3+id)*.02,(p.hy||0)+Math.sin(T*1.4+id*2)*.03,(p.hz||0)+Math.sin(T*1.9+id)*.02);
 c.head.position.y=1.15;
 if(c.tails)c.tails.forEach((t,i)=>t.rotation.z=(i?1:-1)*(.12+Math.sin(T*6+i)*.07+(p.tail||0)));
 const f={...F0,...p.f};if(o.bc)f.bc=o.bc;f.x=[o.x,p.f?.x].filter(Boolean).join(' ');f.lx=Math.round((f.lx||0)*4)/4;f.ly=Math.round((f.ly||0)*4)/4;
 if((f.eye=='open'||f.eye=='half'||f.eye=='wide')&&!p.nob&&blink(id))f.eye='closed';
 c.face.material.map=faceTex(f);c.face.material.needsUpdate=c.face.material.map!==c._m;c._m=c.face.material.map;return c}
export function txt(s,x,y,size,fill,rot=0,sc=1,stroke='#2a1030',lw=.2){over.push(()=>{g2.save();g2.translate(x,y);g2.rotate(rot);g2.scale(sc,sc);g2.font='800 '+size+'px "Open Sans"';g2.textAlign='center';g2.textBaseline='middle';g2.lineJoin='round';g2.strokeStyle=stroke;g2.lineWidth=size*lw;g2.strokeText(s,0,0);g2.fillStyle=fill;g2.fillText(s,0,0);g2.restore()})}
export function bubble(s,x,y,size,k){if(k<=0)return;over.push(()=>{g2.save();g2.translate(x,y);g2.scale(k,k);g2.font='700 '+size+'px "Open Sans"';g2.textAlign='center';g2.textBaseline='middle';const bw=g2.measureText(s).width+84,bh=size*1.75;g2.shadowColor='rgba(0,0,0,.3)';g2.shadowBlur=14;g2.shadowOffsetY=6;g2.fillStyle='#fff';g2.beginPath();g2.roundRect(-bw/2,-bh/2,bw,bh,34);g2.moveTo(-22,bh/2-2);g2.lineTo(0,bh/2+28);g2.lineTo(22,bh/2-2);g2.fill();g2.shadowColor='transparent';g2.fillStyle='#1c1c1f';g2.fillText(s,0,2);g2.restore()})}
const m4=new THREE.Matrix4(),q4=new THREE.Quaternion(),e4=new THREE.Euler(),v3=new THREE.Vector3(),s3=new THREE.Vector3();
export function setI(I,i,x,y,z,rx,ry,rz,s){m4.compose(v3.set(x,y,z),q4.setFromEuler(e4.set(rx,ry,rz)),s3.setScalar(s));I.setMatrixAt(i,m4)}
export function poof(t0,x,y,z,sc=1){const d=T-t0;if(d<0||d>.6)return;puff.visible=true;for(let i=0;i<22;i++){const a=i/22*6.28,r=(.5+1.1*Math.pow(d/.6,.5)*(.7+hash(i)*.6))*sc;setI(puff,i,x+Math.cos(a)*r,y+(hash(i+9)-.2)*.6*sc+d*.5,z+Math.sin(a)*r*.6,0,0,a,(1-d/.6)*1.5*sc)}puff.instanceMatrix.needsUpdate=true}
export function conf(d,cx,cz,y0=9,r=6){if(d<0)return;confetti.visible=true;for(let i=0;i<220;i++){const v=1.8+hash(i)*1.6;let y=y0*hash(i+50)+3-d*v*1.4+2;if(y<0)y+=11;setI(confetti,i,cx+(hash(i+1)-.5)*2*r+Math.sin(T*2+i)*.3,y,cz+(hash(i+2)-.5)*r*1.6,T*5+i,T*3+i,i,1.7)}confetti.instanceMatrix.needsUpdate=true}
export const crowd=(arr,fn)=>arr.forEach((a,i)=>P(a[0],{x:a[1],z:a[2],ry:a[3]||0,...(fn?fn(i,a):{})}));
export const V=-100,B=100;   // x of the vault and the bedroom sets
export function hud(s,y=250,col='#fff',size=118,k=1){txt(s,540,y,size,col,0,k,'rgba(0,0,0,.9)',.14)}
/* ---- captions ---- */
const cln=x=>x.replace(/["“”,.!]/g,'').toLowerCase();
function caption(){let i=-1;for(let k=0;k<words.length;k++)if(T>=words[k].s-.03)i=k;if(i<0)return;const nx=words[i+1]?.s??words.at(-1).e+.3;if(T>Math.min(nx,words[i].e+.45))return;
 const k=.9+.1*cl((T-words[i].s+.03)/.08);g2.save();g2.translate(540,1320);g2.scale(k,k);g2.font='800 98px "Open Sans"';g2.textAlign='center';g2.textBaseline='middle';g2.lineJoin='round';const t=cln(words[i].w);g2.shadowColor='rgba(0,0,0,.75)';g2.shadowBlur=12;g2.shadowOffsetY=6;g2.strokeStyle='rgba(0,0,0,.85)';g2.lineWidth=13;g2.strokeText(t,0,0);g2.shadowColor='transparent';g2.fillStyle='#fff';g2.fillText(t,0,0);g2.restore()}
/* ---- frame ---- */
const bl=document.createElement('canvas');bl.width=135;bl.height=240;const bx=bl.getContext('2d');let vg;
function vignette(){bx.globalCompositeOperation='source-over';bx.filter='brightness(.82) contrast(2.6) blur(2px)';bx.drawImage(O,0,0,135,240);bx.filter='none';g2.globalCompositeOperation='screen';g2.globalAlpha=LK=='night'||LK=='room'?.42:.2;g2.imageSmoothingQuality='high';g2.filter='blur(14px)';g2.drawImage(bl,-10,-10,W+20,H+20);g2.filter='none';g2.globalAlpha=1;g2.globalCompositeOperation='source-over';
 if(!vg){vg=g2.createRadialGradient(540,900,760,540,960,1300);vg.addColorStop(0,'rgba(10,5,20,0)');vg.addColorStop(1,'rgba(10,5,20,.3)')}g2.fillStyle=vg;g2.fillRect(0,0,W,H)}

/* ---- run a story ---- */
const props=[];export const prop=g=>{props.push(g);g.visible=false;return g};   // register your own props: hidden again before every frame
let END=60;
export function run(st){const shots=st.shots;END=words.at(-1).e+(st.hold??1.3);const N=Math.round(END*FPS);
 window.draw=f=>{T=f/FPS;shake=0;over=[];for(const k in cast){const c=cast[k];c.g.visible=false;c.face.visible=true;if(c.hat)c.hat.position.copy(c.hat.userData.home??=c.hat.position.clone()),c.hat.rotation.set(0,0,0)}
  for(const o of[balloon,confetti,coins,puff,sack,post,...popb,...props])o.visible=false;post.scale.setScalar(1);st.reset?.();
  let i=shots.findIndex((s,j)=>T<(shots[j+1]?.[0]??1e9));const s=shots[i],e=shots[i+1]?.[0]??END;s[1](T-s[0],cl((T-s[0])/(e-s[0])));
  if(shake){cam.position.x+=Math.sin(T*91)*shake;cam.position.y+=Math.cos(T*77)*shake}
  cam.setViewOffset(W,H,0,130,W,H);cam.updateProjectionMatrix();R.render(scene,cam);g2.drawImage(R.domElement,0,0);vignette();
  if(!plain&&st.endText&&T>words.at(-1).e+.35)txt(st.endText,540,1320,(g2.font='800 100px "Open Sans"',Math.min(104,94000/g2.measureText(st.endText).width)),'#fff',0,pop(T,words.at(-1).e+.35,.22),'rgba(0,0,0,.9)',.14);
  if(!plain){over.forEach(q=>q());caption()}};
 let plain=false;
 window.thumb=()=>{const t=st.thumb;plain=true;draw(Math.round(t.at*FPS));plain=false;const L=t.lines,g=g2;let y=t.y??1370;g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';
  const q=g.createLinearGradient(0,y-330,0,y+420);q.addColorStop(0,'rgba(0,0,0,0)');q.addColorStop(.5,'rgba(0,0,0,.38)');q.addColorStop(1,'rgba(0,0,0,.1)');g.fillStyle=q;g.fillRect(0,y-330,W,H);
  L.forEach(([s,c])=>{g.font='900 200px Montserrat';const z=Math.min(250,200*930/g.measureText(s).width);g.font='900 '+z+'px Montserrat';y+=z*.5;g.save();g.translate(540,y);g.rotate(-.035);g.shadowColor='rgba(0,0,0,.55)';g.shadowBlur=26;g.shadowOffsetY=12;g.strokeStyle='#120a14';g.lineWidth=z*.24;g.strokeText(s,0,0);g.shadowColor='transparent';g.fillStyle=c||'#fff';g.fillText(s,0,0);g.restore();y+=z*.55});return O.toDataURL('image/jpeg',.9)};
 window.grab=f=>{draw(f);return O.toDataURL('image/jpeg',.93)};window.info={N,shots:shots.map(s=>s[0]),END};window.ready=true}
