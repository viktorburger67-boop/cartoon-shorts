// 2D cartoon rig. Units: standing man is ~555 tall, feet at (0,0), y down is positive.
const{sin,cos,PI,min,max,abs,hypot,atan2}=Math;const INK='#17111f',LW=7.5;let g,SIL=false;
export const setCtx=(c,s=false)=>{g=c;SIL=s};
export const shade=(c,y0,y1)=>{const a=g.createLinearGradient(0,y0,0,y1);a.addColorStop(0,mix(c,'#ffe9c8',.14));a.addColorStop(.45,c);a.addColorStop(1,mix(c,'#2c1450',.34));return a};
const hx=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16));export const mix=(a,b,t)=>{const A=hx(a),B=hx(b);return'#'+A.map((v,i)=>Math.round(v+(B[i]-v)*t).toString(16).padStart(2,'0')).join('')};
export function fs(f,lw=LW){if(SIL){g.fillStyle=g.strokeStyle='#000';g.lineWidth=lw;g.fill();g.stroke();return}g.lineJoin=g.lineCap='round';g.fillStyle=f;g.fill();if(lw){g.strokeStyle=INK;g.lineWidth=lw;g.stroke()}}
export const P=(a,cl=true)=>{g.beginPath();g.moveTo(a[0],a[1]);for(let i=2;i<a.length;){if(a[i]==='q'){g.quadraticCurveTo(a[i+1],a[i+2],a[i+3],a[i+4]);i+=5}else if(a[i]==='c'){g.bezierCurveTo(a[i+1],a[i+2],a[i+3],a[i+4],a[i+5],a[i+6]);i+=7}else{g.lineTo(a[i],a[i+1]);i+=2}}if(cl)g.closePath()};
export const L=(a,w=LW,c=INK)=>{if(SIL)return;P(a,false);g.lineCap=g.lineJoin='round';g.strokeStyle=c;g.lineWidth=w;g.stroke()};
export const E=(x,y,a,b=a,r=0)=>{g.beginPath();g.ellipse(x,y,a,b,r,0,7)};
const ik=(a,b,l1,l2,s)=>{const dx=b[0]-a[0],dy=b[1]-a[1];let d=hypot(dx,dy);const m=(l1+l2)*.999;if(d>m){b=[a[0]+dx/d*m,a[1]+dy/d*m];d=m}d=max(d,abs(l1-l2)+1);const q=(l1*l1+d*d-l2*l2)/(2*d),h=Math.sqrt(max(0,l1*l1-q*q)),ux=dx/hypot(dx,dy),uy=dy/hypot(dx,dy);return[[a[0]+ux*q-uy*h*s,a[1]+uy*q+ux*h*s],b]};
const ikb=(S,T,l,i,o)=>{if(o)return ik(S,T,l,l,o);const A=ik(S,T,l,l,1),B=ik(S,T,l,l,-1),v=q=>i*q[0][0]+.55*q[0][1];return v(A)>v(B)?A:B};
function seg(a,b,w0,w1,f,lw=LW){const t=atan2(b[1]-a[1],b[0]-a[0])+PI/2,c=cos(t),s=sin(t);P([a[0]+c*w0,a[1]+s*w0,b[0]+c*w1,b[1]+s*w1,b[0]-c*w1,b[1]-s*w1,a[0]-c*w0,a[1]-s*w0]);fs(f,lw)}
export const limb=(a,k,b,w,f)=>{g.lineCap=g.lineJoin='round';for(const[ww,c]of[[w*2+LW*1.9,INK],[w*2,f]]){g.strokeStyle=SIL?'#000':c;g.lineWidth=ww;g.beginPath();g.moveTo(...a);g.lineTo(...k);g.lineTo(...b);g.stroke()}};
const WH='#fbf8ff';
export function hand(p,ang,grip){g.save();g.translate(...p);g.rotate(ang);if(grip){g.beginPath();g.roundRect(-17,-15,35,31,13);fs(WH,6);for(const y of[-7,1,9])L([2,y,17,y],3.4);E(-8,-13,10,8,.4);fs(WH,5)}else{P([-13,-6,'q',-17,12,-11,26,'q',-2,37,9,30,'q',18,22,15,4,'q',14,-11,0,-13,'q',-11,-13,-13,-6]);fs(WH,6);P([11,0,'q',24,6,21,17,'q',15,22,9,14]);fs(WH,5);L([-3,18,-3,29],3);L([4,18,4,28],3)}g.restore()}
export const T=(s,x,y,z,c='#fff',st=0,w=900)=>{g.save();g.font=`${w} ${z}px MB`;g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';if(st&&!SIL){g.strokeStyle=INK;g.lineWidth=st;g.strokeText(s,x,y)}g.fillStyle=SIL?'#000':c;g.fillText(s,x,y);g.restore()};
export const sv=(x,y,r,s,f)=>{g.save();g.translate(x,y);if(r)g.rotate(r);if(Array.isArray(s))g.scale(...s);else if(s!=1)g.scale(s,s);f();g.restore()};
export const alpha=(a,f)=>{g.save();g.globalAlpha=a;f();g.restore()};
export const clip=(f)=>{g.save();g.clip();if(!SIL)f();g.restore()};
export const RR=(x,y,w,h,r)=>{g.beginPath();g.roundRect(x,y,w,h,r)};
export const sil=()=>SIL;
// ------------------------------------------------ faces
export function face(c,s,t){const d=(s.look||0)*9,y=-2,e=s.eyes||'dot';if(SIL)return;
 const bl=(t*.37+(s.seed||0)*.31)%1<.035&&e!='shock';
 if(c.mask){P([-90,-22,'q',-60,-40,-30,-32,'q',0,-18,30,-32,'q',60,-40,90,-22,'q',92,8,74,22,'q',34,34,10,10,'q',0,0,-10,10,'q',-34,34,-74,22,'q',-92,8,-90,-22]);fs(c.mask,5)}
 const brow=(x,a,h=0)=>{if(c.mask)return;g.save();g.translate(x+d,y-36-h);g.rotate(a);P([-17,3,'q',0,-8,18,1,'q',0,-1,-17,3]);fs(INK,3.5);g.restore()};
 for(const i of[-1,1]){const x=i*29+d*1.2;
  if(c.lash&&e!='happy'&&e!='calm')for(const q of[0,1])L([x+i*(13+q*4),y-11+q*7,x+i*(24+q*4),y-20+q*9],4.5);
  if(c.mask&&(e=='calm'||e=='happy'||e=='squint'||bl)){E(x,y,20,15);fs('#fbf8ff',0)}
  if(e=='shock'){E(x,y,19,20);fs('#fff',5);E(x+d*.5,y,4.6);fs(INK,0);brow(x-d,i*.22,6)}
  else if(e=='big'){E(x,y,17,18);fs('#fff',5);E(x+d*.8,y+1,7);fs(INK,0);E(x+d*.8+2.5,y-2,2.3);fs('#fff',0);brow(x-d,i*.12,2)}
  else if(e=='calm'||bl){L([x-17,y,'q',x,y+11,x+17,y],6);L([x-8,y+6,x-10,y+11],3.5);L([x+8,y+6,x+10,y+11],3.5);if(e=='calm')brow(x-d,0,-5)}
  else if(e=='half'){E(x,y,16,15);fs('#fff',5);E(x+d*.7,y+3,6);fs(INK,0);g.save();E(x,y,18,17);g.clip();P([x-22,y-20,x+22,y-20,x+22,y-1,x-22,y-1]);fs('#dcd5ee',0);g.restore();L([x-17,y-1,x+17,y-1],6);brow(x-d,0,-6)}
  else if(e=='squint'){L(i<0?[x-13,y-11,x+11,y,x-13,y+11]:[x+13,y-11,x-11,y,x+13,y+11],7);brow(x-d,i*.25,0)}
  else if(e=='angry'){E(x,y,16,16);fs('#fff',5);E(x+d*.6,y+2,6);fs(INK,0);g.save();g.translate(x,y-18);g.rotate(i*-.34);P([-24,-4,'q',0,-11,24,-4,24,6,-24,7]);fs(INK,3);g.restore()}
  else if(e=='happy')L([x-16,y+6,'q',x,y-17,x+16,y+6],7);
  else if(e=='sly'){E(x,y,16,14);fs('#fff',5);E(x+10*(s.look||1),y+2,6);fs(INK,0);g.save();E(x,y,18,16);g.clip();P([x-22,y-20,x+22,y-20,x+22,y-3+i*3,x-22,y-3-i*3]);fs('#dcd5ee',0);g.restore();L([x-17,y-3-i*3,x+17,y-3+i*3],6);brow(x-d,i*-.22,-4)}
  else if(e=='coin'){E(x,y,20,21);fs('#ffd23f',5);E(x,y,13,14);fs('#ffe98a',3.5);L([x,y-7,x,y+7],4,'#b9770f')}
  else{E(x,y,5.5,7);fs(INK,0);brow(x-d,0,-4)}}
 if(s.sweat)for(const[x,yy,q]of[[78,-58,0],[66,-84,.4]]){const a=(t*1.5+q)%1;g.save();g.globalAlpha*=1-a*.7;P([x,yy-16+a*30,'q',x+13,yy+5+a*30,x,yy+9+a*30,'q',x-12,yy+5+a*30,x,yy-16+a*30]);fs('#bfeaff',4);g.restore()}
 mouth(s,d*1.3,c.my||40,d,c)}
function mouth(s,mx,my,d,c){const m=s.mouth||'flat';if(SIL||my>150)return;
 if(m=='flat')L([mx-11,my,mx+11,my],5.5);if(m=='smile')L([mx-16,my-3,'q',mx,my+12,mx+16,my-3],6);if(m=='frown')L([mx-14,my+5,'q',mx,my-8,mx+14,my+5],6);if(m=='smirk')L([mx-12,my+2,'q',mx+6,my+8,mx+18,my-6],6);
 if(m=='o'){E(mx,my+3,11,14);fs('#4b1026',5.5)}if(m=='O'){E(mx,my+4,19,26);fs('#4b1026',6);g.save();E(mx,my+4,17,24);g.clip();E(mx,my+25,17,13);fs('#e6536c',0);g.restore()}
 if(m=='grit'){RR(mx-23,my-9,46,22,9);fs('#fff',5.5);L([mx-21,my+2,mx+21,my+2],3);for(const x of[-11,0,11])L([mx+x,my-8,mx+x,my+12],3)}
 if(m=='laugh'){P([mx-29,my-9,'q',mx,my-3,mx+29,my-9,'q',mx+23,my+29,mx,my+29,'q',mx-23,my+29,mx-29,my-9]);fs('#7c1330',6);g.save();g.clip();P([mx-29,my-11,mx+29,my-11,mx+29,my+1,mx-29,my+1]);fs('#fff',0);E(mx,my+27,16,10);fs('#f0687e',0);g.restore();if(!c.beard)for(const i of[-1,1]){E(i*56+d,20,11,7);fs('rgba(240,120,140,.45)',0)}}
 if(m=='wob')L([mx-20,my+2,'q',mx-13,my-8,mx-6,my+2,'q',mx,my+10,mx+7,my+2,'q',mx+13,my-8,mx+20,my+2],5.5)}
const HR=92,skin=(a,b)=>{const q=g.createRadialGradient(a,b,10,0,0,HR*1.12);q.addColorStop(0,'#ffffff');q.addColorStop(.62,'#f6f1ff');q.addColorStop(1,'#bdb3e2');return q};
export const ball=()=>{E(0,0,HR,HR);fs(skin(-22,-34))};
// helpers for hair and hats
const chinBeard=(c,len=0)=>{P([-91,14,'q',-78,36,-58,28,'q',-30,16,0,26,'q',30,16,58,28,'q',78,36,91,14,'c',96,78,52,116+len,0,118+len,'c',-52,116+len,-96,78,-91,14]);fs(shade(c,10,120+len));for(const x of[-56,-28,28,56])L([x,48,'q',x*.86,80+len*.5,x*.5,100+len],4,mix(c,'#1a0a20',.35))};
const beardMouth=(s)=>{const m=s.mouth;if(SIL)return;if(m=='laugh'||m=='O'||m=='o'){P([-21,52,'q',0,56,21,52,'q',16,m=='O'?98:84,0,m=='O'?98:84,'q',-16,m=='O'?98:84,-21,52]);fs('#7c1330',5)}else if(m=='grit'){RR(-21,54,42,18,7);fs('#fff',5);L([-7,54,-7,72],3);L([7,54,7,72],3)}else if(m=='smirk'||m=='smile')L([-13,62,'q',4,74,19,57],6,'#3a1420');else if(m=='frown')L([-14,70,'q',0,56,14,70],6,'#3a1420');else L([-12,64,12,64],6,'#3a1420')};
const tache=(c,w=1,y=0)=>{for(const i of[-1,1]){P([0,24+y,'c',i*16*w,12+y,i*40*w,18+y,i*54*w,30+y,'c',i*64*w,40+y,i*78*w,34+y,i*78*w,18+y,'c',i*90*w,40+y,i*70*w,56+y,i*48*w,48+y,'c',i*28*w,44+y,i*12*w,40+y,0,37+y]);fs(c,4.5)}};
const peak=(c)=>{P([-84,-46,'q',0,-24,84,-46,'q',66,-20,0,-18,'q',-66,-20,-84,-46]);fs(c,6)};
const ears=(c,d=1)=>{for(const i of[-1,1]){P([i*88,-30,'q',i*108,6,i*90,40,'q',i*74,20,i*80,-24]);fs(c,5)}};
// ------------------------------------------------ heads: k -> {b: behind the face, f: in front of it}
const H={
 bui:{f(c,s,t){ears('#7a4a2c');P([-96,0,'c',-124,-50,-104,-116,-60,-108,'c',-50,-150,-6,-140,4,-114,'c',30,-146,84,-128,74,-96,'c',112,-88,116,-36,96,0,'q',88,-34,58,-38,'q',40,-66,14,-50,'q',-14,-30,-34,-52,'q',-82,-46,-96,0]);fs(shade('#9a5c34',-146,0));L([-70,-66,'q',-58,-92,-30,-94],5,'#d08a54');for(const[x,y,r]of[[-52,30,9],[60,20,7],[46,-30,6]]){E(x,y,r,r*.8);fs('#d8d0dc',3)}L([66,-44,122,-84],11);L([66,-44,122,-84],5,'#ffb03c');if(s.bucket){P([-84,-54,84,-54,70,-170,-70,-170]);fs(shade('#b87848',-170,-54),8);L([-80,-84,80,-84],9,'#5a3428');L([-74,-140,74,-140],9,'#5a3428')}s.lumps&&lumpF()}},
 bos:{f(c,s,t){ears('#8a7f9c');P([-94,8,'q',-112,-20,-100,-50,'q',-84,-34,-80,0]);fs('#b9b0cc',5);P([94,8,'q',112,-20,100,-50,'q',84,-34,80,0]);fs('#b9b0cc',5);for(const i of[-1,1])for(let k=0;k<6;k++){const a=-PI/2+i*(.18+k*.27);sv(cos(a)*96,sin(a)*94,a+PI/2+i*1.0,1,()=>{E(0,0,26,11);fs(k%2?'#f5c23c':'#ffd862',5)})}E(0,-98,12);fs('#e2364a',5);tache('#8a7f9c',.8,4);for(const i of[-1,1]){sv(i*32+(s.look||0)*9,-44,i*(s.eyes=='angry'?.3:-.06),1,()=>{P([-26,6,'q',-24,-12,0,-12,'q',24,-12,26,6,'q',0,-2,-26,6]);fs('#8a7f9c',4.5)})}}},
 leg:{f(c,s,t){const w=(s.swing||0)*8;P([-18,-118,'c',-110,-130,-120+w,-196,-60+w,-214,'c',0,-232,80+w,-226,104+w,-196,'c',126+w,-160,80,-124,18,-118]);fs(shade('#e2364a',-226,-110));for(let i=-3;i<4;i++)L([i*7,-126,i*27+w,-200+abs(i)*5],4,'#9c1f3a');P([-98,40,'c',-112,-60,-80,-124,0,-124,'c',80,-124,112,-60,98,40,'q',92,76,70,74,'q',62,40,72,-10,'q',50,-48,0,-48,'q',-50,-48,-72,-10,'q',-62,40,-70,74,'q',-92,76,-98,40]);fs(shade('#f0b53c',-124,70));L([-84,-34,'q',0,-70,84,-34],8,'#b5701c');E(0,-92,12);fs('#e2364a',5);L([-60,-84,'q',-40,-106,-16,-108],5,'#fff0b0')}},
 gla:{f(c,s,t){chinBeard('#2b2340',-6);beardMouth(s);ears('#2b2340');P([-97,-22,'q',-100,-112,0,-112,'q',100,-112,97,-22,'q',60,-56,0,-56,'q',-60,-56,-97,-22]);fs(shade('#2b2340',-112,-20));L([-98,-40,'q',0,-84,98,-40],20);L([-98,-40,'q',0,-84,98,-40],12,'#e2364a');P([92,-40,150,-64+8*sin(t*6),142,-40,158,-22+8*sin(t*6),96,-30]);fs('#e2364a',6);L([46,8,64,30],4,'#d88a9a')}},
 dom:{b(){E(10,-110,50,42);fs(shade('#5a2a3c',-150,-70));P([-70,60,'q',-110,130,-84,170,'q',-60,140,-56,90]);fs(shade('#5a2a3c',60,170),6)},f(c,s,t){P([-96,6,'c',-116,-90,-60,-114,0,-112,'c',60,-114,116,-90,96,6,'q',92,-30,70,-40,'q',40,-76,0,-58,'q',-40,-76,-70,-40,'q',-92,-30,-96,6]);fs(shade('#7a3a4c',-114,0));L([-92,-44,'q',0,-100,92,-44],13);L([-92,-44,'q',0,-100,92,-44],6,'#ffd862');for(const i of[-1,1]){E(i*93,42,8);fs('#ffd862',4);E(i*93,58,6,9);fs('#3fb0c4',4)}}},
 kid:{f(c,s,t){ears('#d9802c');P([-95,0,'q',-112,-112,0,-112,'q',112,-112,95,0,'q',86,-36,66,-42,50,-20,34,-48,14,-24,-4,-50,-24,-24,-40,-48,-58,-22,-68,-42,'q',-86,-36,-95,0]);fs(shade('#f0a03c',-112,0));L([-66,-62,'q',-50,-90,-20,-92],5,'#ffd08a');for(const i of[-1,1])for(const[x,y]of[[48,22],[60,28],[52,36]]){E(i*x+(s.look||0)*9,y,3);fs('#d88a78',0)}}},
 // --- today
 sca:{b(){E(0,-116,40,36);fs(shade('#5a3fa0',-150,-80))},f(c,s,t){P([-95,14,'c',-116,-90,-56,-114,0,-112,'c',56,-114,116,-90,95,14,'q',96,-30,56,-50,'q',10,-70,-30,-44,'q',-90,-30,-95,14]);fs(shade('#7a56c8',-114,10));L([-70,-60,'q',-40,-92,10,-92],5,'#b49af0');if(!s.gogdown){L([-94,-50,'q',0,-100,94,-50],14);L([-94,-50,'q',0,-100,94,-50],7,'#2b3a7a');for(const i of[-1,1]){E(i*32,-74,28,22,i*.1);fs('#bff0ff',7);L([i*32-12,-80,i*32-2,-88],4,'#fff')}}for(const i of[-1,1]){E(i*93,42,7);fs('#ffcf4a',4)}}},
 scb:{f(c,s,t){ears('#d9702c');chinBeard('#e0803c',4);tache('#ea9450',.9,2);beardMouth(s);for(const i of[-1,1]){RR(i*31+(s.look||0)*9-27,-26,54,46,12);g.strokeStyle=SIL?'#000':'#22223c';g.lineWidth=8;g.stroke()}L([-5+(s.look||0)*9,-6,5+(s.look||0)*9,-6],6,'#22223c');P([-70,-66,'q',-40,-120,0,-100,'q',44,-124,70,-66,'q',30,-84,0,-80,'q',-34,-84,-70,-66]);fs(shade('#e0803c',-120,-60),6);L([-46,-70,'q',-30,-86,-10,-84],4,'#fff')}},
 scc:{f(c,s,t){ears('#22223c');tache('#f4f0fb',.7,2);P([-128,-34,'q',-96,-48,-92,-50,'c',-92,-128,-50,-140,0,-140,'c',50,-140,92,-128,92,-50,'q',96,-48,128,-34,'q',0,-62,-128,-34]);fs(shade('#ffc62e',-140,-34));P([-18,-138,'q',0,-146,18,-138,14,-60,-14,-60]);fs('#ffe27a',6);L([-64,-76,'q',-58,-112,-34,-122],6,'#fff3b0');for(const i of[-1,1]){L([i*44-10,24,i*44+10,30],3.5,'#b8a8cc')}}},
};

// ------------------------------------------------ wardrobe
// top, leg, sl (sleeve), tr (cuff), boot, w (width), ht (height), lw/aw (leg / arm thickness), coat / skirt / cape, sh (shirt under a coat), belt
const C={
 bui:{top:'#e0724c',leg:'#f3eefc',sl:null,boot:'#8a5238',w:.9,ht:.96,skirt:[58,62,'#e0724c','#fff3da'],belt:'#7a4a30',patch:1,my:44},
 bos:{top:'#fbf4ea',leg:'#f3eefc',sl:'#fbf4ea',tr:'#8a3fa8',boot:'#8a5238',w:1.34,ht:1.0,skirt:[140,104,'#fbf4ea','#8a3fa8'],toga:1,my:54,beard:1},
 leg:{top:'#c22f3c',leg:'#f3eefc',sl:'#c22f3c',tr:'#f0b53c',boot:'#7a4a30',w:1,ht:1.02,skirt:[58,66,'#c22f3c','#f0b53c'],armor:1,belt:'#7a4a30',cape:['#a3263a','#f0b53c']},
 gla:{top:'#f3eefc',leg:'#f3eefc',sl:null,boot:'#7a4a30',w:1.46,ht:1.06,skirt:[60,84,'#8a5238','#f0b53c'],strapX:1,belt:'#f0b53c',my:200,beard:1,aw:27,lw:23},
 dom:{top:'#2f9a8f',leg:'#f4ead8',sl:'#2f9a8f',tr:'#ffd862',boot:'#8a5238',w:.86,ht:1,skirt:[138,70,'#2f9a8f','#ffd862'],lash:1,sash:'#ffd862',my:46},
 kid:{top:'#f0c24c',leg:'#f3eefc',sl:'#f0c24c',tr:'#e0724c',boot:'#8a5238',w:.74,ht:.6,skirt:[44,56,'#f0c24c','#e0724c'],hs:.9,belt:'#7a4a30',my:42},
 sca:{top:'#ffffff',leg:'#3a3f74',sl:'#ffffff',tr:'#d6e6f6',boot:'#e2506a',w:.86,ht:1,coat:[92,62,20,'#9fb4d8'],sh:'#ff7a9a',lash:1,my:44},
 scb:{top:'#ffffff',leg:'#6b5348',sl:'#ffffff',tr:'#d6e6f6',boot:'#3d2a3a',w:1.02,ht:1.1,coat:[92,62,20,'#9fb4d8'],sh:'#3fa0b8',bow:'#ffb03c',my:200,beard:1},
 scc:{top:'#ffffff',leg:'#4a4a66',sl:'#ffffff',tr:'#d6e6f6',boot:'#3d2a3a',w:1.2,ht:.86,coat:[84,62,20,'#9fb4d8'],sh:'#58b35b',my:50},
};
export const wardrobe=C;
function stampAt(x,y,r,q){g.save();g.translate(x,y);g.rotate(r);g.scale(q,q);RR(-15,-18,30,36,3);fs('#fffaf0',3.5);RR(-10,-13,20,26,2);fs(['#3fa0d8','#e2364a','#4fa84e'][abs(Math.round(x+y))%3],0);E(0,-2,5);fs('#fff',0);g.restore()}
/* state s: dir, lean, drop, hipx, rot, sq, fat (0..1 belly), hl,hr (hands from the hip, y negative = up), gl,gr grip, fl,fr feet, hrot, look, eyes, mouth, sweat, swing, cape, hang (feet hang down), nohead */
export function person(k,s,t){const c=C[k],w=c.w,ht=c.ht,fat=s.fat||0;g.save();if(s.dir==-1)g.scale(-1,1);if(s.rot){g.translate(0,-270*ht);g.rotate(s.rot);g.translate(0,270*ht)}const sq=s.sq||0;g.scale(1-sq*.6,1+sq);
 const br=1.5*sin(t*3+(s.seed||0)),hip=[s.hipx||0,-182*ht+(s.drop||0)],le=s.lean||0,up=178*ht,ch=[hip[0]+sin(le)*up,hip[1]-cos(le)*up+br],nk=[hip[0]+sin(le)*(up+14),hip[1]-cos(le)*(up+14)+br];
 const fl=s.fl||[-34*w,0],fr=s.fr||[34*w,0],lg=100*ht,sw=s.swing||0;
 const foot=(f,i)=>{g.save();g.translate(f[0],f[1]);g.rotate(f[2]||0);const q=ht<.7?.8:1;g.scale(q,q);P([-19,-50,'q',-21,-8,-20,0,36,0,'q',42,-23,16,-27,20,-50]);fs(shade(c.boot,-50,0),6.5);L([-20,-5,37,-5],5,'#17111f');P([-23,-60,23,-60,22,-44,-22,-44]);fs(mix(c.boot,'#ffd9a0',.22),6);g.restore()};
 const legs=()=>{for(const[f,x,b]of[[fl,-19*w,s.bl||-1],[fr,19*w,s.br||-1]]){const a=[hip[0]+x,hip[1]+10],[kn,e]=ik(a,[f[0],f[1]-40],lg*.71,lg*.71,b);limb(a,kn,e,c.lw||16,SIL?'#000':mix(c.leg,'#2c1450',.12));if(k=='kni'){E(kn[0],kn[1],17);fs('#c3cde6',5)}foot(f)}};
 if(c.cape){const q=(s.cape||0)*80,b=hip[1]+96;P([ch[0]-36*w,ch[1]+8,'q',hip[0]-80*w-q*.5,hip[1],hip[0]-84*w-q,b-abs(q)*.3,'q',hip[0]-30-q*.8,b+14+sw*8,hip[0]+84*w-q*.5,b,'q',hip[0]+66*w,hip[1],ch[0]+36*w,ch[1]+8]);fs(shade(c.cape[0],ch[1],b))}
 if(c.coat){const b=hip[1]+c.coat[0],q=(s.cape||0)*60;P([ch[0]-40*w,ch[1]+30,'q',hip[0]-c.coat[1]*w-q*.4,hip[1],hip[0]-(c.coat[1]+4)*w-q,b-abs(q)*.2,hip[0]+(c.coat[1]+2)*w-q*.4,b,'q',hip[0]+56*w,hip[1],ch[0]+38*w,ch[1]+30]);fs(shade(mix(c.top,'#2c1450',.36),ch[1],b))}
 if(c.collar){P([ch[0]-40,ch[1]+10,ch[0]-84,ch[1]-58,'q',ch[0],ch[1]-40,ch[0]+84,ch[1]-58,ch[0]+40,ch[1]+10]);fs(shade(c.collar,ch[1]-60,ch[1]+10))}
 const hl=s.hl||[-66*w,18],hr=s.hr||[66*w,18],al=96*max(ht,.78),aw=c.aw||19;
 const arm=(i)=>{const h=i<0?hl:hr,S=[ch[0]+i*38*w,ch[1]+22],Tt=[hip[0]+h[0],hip[1]+h[1]],[el,e]=ikb(S,Tt,al*.95,i,i<0?s.el:s.er),sl=c.sl;
   if(sl){limb(S,el,e,11,SIL?'#000':WH);const m=[el[0]+(e[0]-el[0])*.5,el[1]+(e[1]-el[1])*.5];limb(S,el,m,aw,SIL?'#000':mix(sl,'#2c1450',.10));
    if(c.st)for(const u of[.3,.75]){const p=[S[0]+(el[0]-S[0])*u,S[1]+(el[1]-S[1])*u],a=atan2(el[1]-S[1],el[0]-S[0])+PI/2;L([p[0]-cos(a)*16,p[1]-sin(a)*16,p[0]+cos(a)*16,p[1]+sin(a)*16],9,c.st)}
    if(c.garter){const p=[S[0]+(el[0]-S[0])*.6,S[1]+(el[1]-S[1])*.6],a=atan2(el[1]-S[1],el[0]-S[0])+PI/2;L([p[0]-cos(a)*18,p[1]-sin(a)*18,p[0]+cos(a)*18,p[1]+sin(a)*18],10,c.garter)}
    const a=atan2(e[1]-el[1],e[0]-el[0]);g.save();g.translate(...m);g.rotate(a);RR(-8,-aw-6,19,2*aw+12,6);fs(c.tr||sl,6);g.restore();
    if(k=='kni'){E(el[0],el[1],16);fs('#c3cde6',5);g.save();g.translate(S[0],S[1]-2);P([-32,14,'q',-34,-28,0,-30,'q',34,-28,32,14,'q',0,0,-32,14]);fs(shade('#c3cde6',-30,14),6);L([-30,10,'q',0,-4,30,10],4.5,'#f2bb45');g.restore()}}
   else{limb(S,el,e,aw,SIL?'#000':'#f3eefc');const a=atan2(e[1]-el[1],e[0]-el[0]);g.save();g.translate(el[0]+(e[0]-el[0])*.7,el[1]+(e[1]-el[1])*.7);g.rotate(a);RR(-12,-aw-4,24,2*aw+8,6);fs('#7a4a30',6);L([-3,-aw,-3,aw],3.5,'#e2a33a');g.restore()}
   hand(e,atan2(e[1]-el[1],e[0]-el[0])-(((i<0?s.gl:s.gr))?0:PI/2),i<0?s.gl:s.gr);return e};
 const order=s.back||[],res={};for(const i of order)res[i]=arm(i);legs();
 if(c.skirt){const[sl,so,sc,st]=c.skirt,b=hip[1]+sl*ht,q=sw*10;P([hip[0]-34*w,hip[1]-10,'q',hip[0]-so*.7,hip[1]+sl*.4,hip[0]-so+q,b,'q',hip[0]+q,b+16,hip[0]+so+q,b,'q',hip[0]+so*.7,hip[1]+sl*.4,hip[0]+34*w,hip[1]-10]);fs(shade(sc,hip[1],b));if(!SIL){L([hip[0]-so+4+q,b-11,'q',hip[0]+q,b+5,hip[0]+so-4+q,b-11],8,st);for(const x of[-.5,0,.5])L([hip[0]+x*40,hip[1]+16,hip[0]+x*so*1.3+q,b-18],4,mix(sc,'#1a0a20',.3));}}
 // torso
 const tw=46*w,bel=1+.06*(w>1.2)+fat*1.15,hw=(w>1.2?56:48)*w,hy=hip[1]+(c.coat?26:34),my=(ch[1]+hip[1])/2+20+fat*26,TP=[ch[0]-tw,ch[1]+8,'q',ch[0],ch[1]-16,ch[0]+tw,ch[1]+8,'q',(ch[0]+hip[0])/2+hw*(1+(bel-1)*2),my,hip[0]+hw*(1+fat*.5),hy+fat*26,'q',hip[0],hy+10+fat*46,hip[0]-hw*(1+fat*.5),hy+fat*26,'q',(ch[0]+hip[0])/2-hw*(1+(bel-1)*2),my,ch[0]-tw,ch[1]+8];
 const tor=()=>{P(TP);fs(shade(c.coat?c.sh:c.top,ch[1],hy));if(SIL)return;g.save();P(TP);g.clip();
  if(k=='kni'){const q=fat*70;P([ch[0]-26-q,ch[1]-12,ch[0]+26+q,ch[1]-12,hip[0]+38+q,hy+60,hip[0]-38-q,hy+60]);fs(shade('#d8344a',ch[1],hy),6);const y=(ch[1]+hip[1])/2-4+fat*20,z=1+fat*.6;sv((ch[0]+hip[0])/2,y,0,z,()=>{P([-18,10,-22,-14,-10,-4,0,-20,10,-4,22,-14,18,10]);fs('#ffd23f',4.5);L([-15,17,15,17],6,'#ffd23f')});for(const i of[-1,1])L([ch[0]+i*(34+q),ch[1]+6,hip[0]+i*(46+q),hy],4,'#7585b3')}
  if(c.fur||c.vest){P([ch[0]-13,ch[1]-10,ch[0]+13,ch[1]-10,hip[0]+20,hy+20,hip[0]-20,hy+20]);fs(c.vest?c.sl:'#f1ecfb',6);for(const i of[-1,1])L([ch[0]+i*38*w,ch[1]+40,'q',ch[0]+i*40*w,hip[1]-40,hip[0]+i*36*w,hy],4,mix(c.top,'#1a0a20',.35))}
  if(c.vestc){P([ch[0]-60,ch[1]-10,ch[0]-16,ch[1]-10,ch[0],ch[1]+76,ch[0]+16,ch[1]-10,ch[0]+60,ch[1]-10,hip[0]+70,hy+20,hip[0]-70,hy+20]);fs(shade(c.vestc,ch[1],hy),6);for(let i=0;i<3;i++){E(ch[0],ch[1]+92+i*24,4.5);fs('#ffc93f',3)}L([hip[0]-44,hip[1]-34,hip[0]-20,hip[1]-30],4.5,'#17305f');L([hip[0]+44,hip[1]-34,hip[0]+20,hip[1]-30],4.5,'#17305f')}
  if(c.checks){for(let i=-3;i<4;i++){L([ch[0]+i*15,ch[1],hip[0]+i*15,hy],3,c.checks)}for(let i=0;i<10;i++)L([ch[0]-60,ch[1]+i*22,ch[0]+60,ch[1]+i*22],3,c.checks);P([ch[0]-17,ch[1]-10,ch[0]+17,ch[1]-10,ch[0],ch[1]+42]);fs('#fff',5);for(let i=0;i<3;i++){E(hip[0],ch[1]+66+i*28,5);fs('#ffc93f',3.5)}}
  if(c.stripe){for(let i=0;i<8;i++)L([ch[0]-70,ch[1]+14+i*26,hip[0]+70,ch[1]+14+i*26],11,c.stripe)}if(c.patch){P([ch[0]-17,ch[1]-10,ch[0]+17,ch[1]-10,ch[0],ch[1]+26]);fs('#f3eefc',5);P([hip[0]-34,hip[1]-52,hip[0]-8,hip[1]-56,hip[0]-6,hip[1]-30,hip[0]-32,hip[1]-27]);fs('#f0b878',4);for(const[x,y]of[[24,-90],[30,-40],[-20,-100]]){E(hip[0]+x,hip[1]+y,7,5);fs('#d8d0dc',3)}}
  if(c.armor){for(let i=0;i<5;i++){P([ch[0]-70,ch[1]+6+i*27,'q',ch[0],ch[1]+20+i*27,ch[0]+70,ch[1]+6+i*27,ch[0]+70,ch[1]+36+i*27,'q',ch[0],ch[1]+50+i*27,ch[0]-70,ch[1]+36+i*27]);fs(i%2?'#dfe6f7':'#c3cde6',5)}L([ch[0],ch[1]-6,hip[0],hy],7,'#f0b53c')}
  if(c.strapX){L([ch[0]-60,ch[1]-4,hip[0]+60,hy],24);L([ch[0]-60,ch[1]-4,hip[0]+60,hy],15,'#8a5238');L([ch[0]-40,ch[1]+66,'q',ch[0]-20,ch[1]+78,ch[0]-4,ch[1]+64],4,'#b9b0cc');L([ch[0]+40,ch[1]+66,'q',ch[0]+20,ch[1]+78,ch[0]+4,ch[1]+64],4,'#b9b0cc')}
  if(c.deco)c.deco(ch,hip,hy);if(c.chain){L([hip[0]-34,hip[1]-44,'q',hip[0],hip[1]-16,hip[0]+30,hip[1]-46],5,'#ffc93f');for(let i=0;i<3;i++){E(ch[0],ch[1]+62+i*28,5);fs('#ffc93f',3.5)}P([ch[0]-17,ch[1]-10,ch[0]+17,ch[1]-10,ch[0],ch[1]+40]);fs('#fff',5)}
  if(k=='que'){P([ch[0]-18,ch[1]-8,ch[0]+18,ch[1]-8,ch[0],ch[1]+40]);fs(WH,5);for(let i=0;i<4;i++)L([ch[0]-13,ch[1]+56+i*20,ch[0]+13,ch[1]+66+i*20],4,'#ffd23f')}
  if(k=='kin'){for(let i=0;i<3;i++){E(ch[0],ch[1]+86+i*26,6);fs('#e2364a',4)}}
  if(k=='dri'){L([ch[0],ch[1],hip[0],hy],4,'#cfc4b0')}
  if(c.buttons){L([ch[0],ch[1]-6,hip[0],hy],4.5,'#17305f');for(const i of[-1,1])for(let j=0;j<4;j++){E(ch[0]+i*18,ch[1]+26+j*30,5.5);fs('#ffc93f',3.5)}}
  if(c.susp){for(const i of[-1,1])L([ch[0]+i*28*w,ch[1]-6,hip[0]+i*26*w,hy],11,c.susp);L([ch[0],ch[1],ch[0],hip[1]-30],3.5,'#b9a684')}
  if(k=='thf'){P([ch[0]-18,ch[1]-8,ch[0]+18,ch[1]-8,ch[0],ch[1]+44]);fs('#f7efe0',5);for(let i=0;i<3;i++)L([ch[0]-11,ch[1]+56+i*20,ch[0]+11,ch[1]+68+i*20],4,'#e08a3c')}
  if(c.lash&&c.skirt&&!c.btn2){P([ch[0]-20,ch[1]-10,ch[0]+20,ch[1]-10,ch[0],ch[1]+30]);fs('#fff6ea',5)}
  if(c.btn2)for(let j=0;j<3;j++){E(ch[0],ch[1]+26+j*24,5);fs('#ffc93f',3)}
  g.restore()};tor();
 if(c.coat)for(const i of[-1,1]){const[cl,co,ci,ct]=c.coat,lo=hip[1]+cl,q=-(s.cape||0)*40,out=co*w,inn=ci;P([ch[0]+i*15,ch[1]-2,ch[0]+i*tw,ch[1]+8,'q',(ch[0]+hip[0])/2+i*hw*(bel*1.04),my,hip[0]+i*out+q,lo,hip[0]+i*(inn+10)+q,lo+3,'q',hip[0]+i*inn*1.1,hip[1]-30,ch[0]+i*15,ch[1]-2]);fs(shade(c.top,ch[1],lo));if(!SIL){const tr=c.trim;L([ch[0]+i*18,ch[1]+6,'q',hip[0]+i*inn*1.1+i*8,hip[1]-30,hip[0]+i*(inn+16)+q,lo-6],tr?(k=='kin'?13:8):5,ct);L([hip[0]+i*(inn+14)+q,lo-7,hip[0]+i*(out-6)+q,lo-10],tr?(k=='kin'?13:8):4,ct);if(!tr){P([ch[0]+i*15,ch[1],ch[0]+i*34,ch[1]+4,ch[0]+i*34,ch[1]+44,ch[0]+i*20,ch[1]+64]);fs(mix(c.top,'#ffffff',.16),4.5);L([hip[0]+i*(inn+18),hip[1]+18,hip[0]+i*(out-12),hip[1]+14],4.5,mix(c.top,'#1a0a20',.4))}}}
 if(c.skirt&&c.apron&&!SIL){const sl=c.skirt[0],b=hip[1]+sl*ht,q=sw*10;if(c.apron){P([hip[0]-24,hip[1]+26,hip[0]+24,hip[1]+26,'q',hip[0]+40,hip[1]+60,hip[0]+30+q,b-26,'q',hip[0]+q,b-8,hip[0]-30+q,b-26,'q',hip[0]-40,hip[1]+60,hip[0]-24,hip[1]+26]);fs(c.apron,5.5)}}
 if(k=='kni'&&!SIL&&fat<.3){P([hip[0]-34,hip[1]+8,hip[0]+34,hip[1]+8,hip[0]+38,hip[1]+60,hip[0],hip[1]+74,hip[0]-38,hip[1]+60]);if(!s.sit){fs(shade('#d8344a',hip[1],hip[1]+70),6);L([hip[0]-34,hip[1]+54,hip[0],hip[1]+66,hip[0]+34,hip[1]+54],5,'#ffd23f')}}
 if(c.belt&&!SIL&&fat<.3){const by=hip[1]+2,q=hw*.96;P([hip[0]-q,by-11,hip[0]+q,by-11,hip[0]+q,by+10,hip[0]-q,by+10]);if(!c.coat)fs(c.belt,5.5);else{P([hip[0]-26,by-10,hip[0]+26,by-10,hip[0]+26,by+10,hip[0]-26,by+10]);fs(c.belt,5.5)}RR(hip[0]-13,by-14,26,27,4);fs('#f6c24a',5);g.beginPath();g.rect(hip[0]-5,by-6,10,11);fs('#5a3428',3)}
 if(c.sash&&!SIL){P([hip[0]-38*w,hip[1]-22,hip[0]+38*w,hip[1]-22,hip[0]+40*w,hip[1]+2,hip[0]-40*w,hip[1]+2]);fs(c.sash,5.5)}
 if(c.strap&&!SIL){L([ch[0]-34*w,ch[1]+6,hip[0]+42*w,hip[1]+12],17);L([ch[0]-34*w,ch[1]+6,hip[0]+42*w,hip[1]+12],9,c.strap);RR(hip[0]+18,hip[1]+4,62,54,9);fs(shade(c.strap,hip[1],hip[1]+60),6);P([hip[0]+18,hip[1]+10,hip[0]+80,hip[1]+10,hip[0]+72,hip[1]+34,hip[0]+26,hip[1]+34]);fs(mix(c.strap,'#ffffff',.15),5);RR(hip[0]+42,hip[1]+28,14,12,3);fs('#ffc93f',4)}
 if(c.fur){P([ch[0]-tw-10,ch[1]+18,'q',ch[0]-tw,ch[1]-18,ch[0],ch[1]-14,'q',ch[0]+tw,ch[1]-18,ch[0]+tw+10,ch[1]+18,'q',ch[0]+tw*.7,ch[1]+38,ch[0]+tw*.45,ch[1]+20,'q',ch[0]+tw*.2,ch[1]+44,ch[0],ch[1]+24,'q',ch[0]-tw*.2,ch[1]+44,ch[0]-tw*.45,ch[1]+20,'q',ch[0]-tw*.7,ch[1]+38,ch[0]-tw-10,ch[1]+18]);fs(c.fur,6)}
 if(c.toga&&!SIL){P([ch[0]+30,ch[1]-8,ch[0]+tw+8,ch[1]+10,'q',ch[0]+30,hip[1]-40,hip[0]-hw-10,hip[1]+30,hip[0]-hw-4,hip[1]-18,'q',ch[0]-10,ch[1]+60,ch[0]+30,ch[1]-8]);fs('#8a3fa8',6);L([ch[0]+44,ch[1]+6,'q',ch[0]+10,hip[1]-50,hip[0]-hw,hip[1]+6],5,'#f5c23c')}
 if(c.ermine){P([ch[0]-tw-14,ch[1]+40,'q',ch[0]-tw,ch[1]-22,ch[0],ch[1]-16,'q',ch[0]+tw,ch[1]-22,ch[0]+tw+14,ch[1]+40,'q',ch[0],ch[1]+78,ch[0]-tw-14,ch[1]+40]);fs('#fbf6ff',6);for(const[x,y]of[[-50,34],[-24,50],[2,54],[28,50],[52,34],[-38,14],[40,14]])L([ch[0]+x,ch[1]+y-5,ch[0]+x,ch[1]+y+5],6)}
 if(c.scarf&&!SIL){P([ch[0]-36,ch[1]-8,'q',ch[0],ch[1]+14,ch[0]+36,ch[1]-8,'q',ch[0]+40,ch[1]+16,ch[0],ch[1]+26,'q',ch[0]-40,ch[1]+16,ch[0]-36,ch[1]-8]);fs(c.scarf,6);P([ch[0]-22,ch[1]+14,'q',ch[0]-70,ch[1]+10+sw*14,ch[0]-104,ch[1]+30+sw*22,'q',ch[0]-80,ch[1]+40,ch[0]-92,ch[1]+56+sw*18,'q',ch[0]-50,ch[1]+44,ch[0]-16,ch[1]+28]);fs(c.scarf,6)}
 if(c.bow&&!SIL){for(const i of[-1,1]){P([ch[0],ch[1]+14,ch[0]+i*26,ch[1]+2,ch[0]+i*26,ch[1]+28]);fs(c.bow,5)}E(ch[0],ch[1]+15,6);fs(c.bow,4.5)}
 if(s.stamps&&!SIL)for(const[x,y,r,q]of s.stamps)stampAt(hip[0]+x,hip[1]+y,r,q);
 s.over&&s.over(hip,ch);
 const hd=()=>{g.save();g.translate(nk[0]+(s.hx||0)+sin(le)*64,nk[1]-cos(le)*66+(s.hy||0));g.rotate(le*.35+(s.hrot||0));const hs=c.hs||(ht<.9?.93:1);g.scale(hs,hs);const h=H[c.head||k];h.b&&h.b(c,s,t);ball();face(c,s,t);h.f&&h.f(c,s,t);s.face&&s.face();g.restore()};
 hd();for(const i of[-1,1])if(!order.includes(i)&&s.skip!==i)res[i]=arm(i);g.restore();const f=s.dir==-1?-1:1;const ff=q=>[f*q[0],q[1]];if(f<0){res[-1]=[-res[-1][0],res[-1][1]];res[1]=[-res[1][0],res[1][1]]}return{l:res[-1],r:res[1],hip:ff(hip),ch:ff(ch),hd:ff([nk[0]+sin(le)*64,nk[1]-66])}}
export const stamp=stampAt;

// ------------------------------------------------ shared fx
export const drop=(x,y,r,a,c='#bfeeff')=>{g.save();g.translate(x,y);g.rotate(a);P([0,-r*1.7,'q',r*1.1,-r*.1,r*.75,r*.5,'q',0,r*1.3,-r*.75,r*.5,'q',-r*1.1,-r*.1,0,-r*1.7]);fs(c,max(2.5,r*.28));g.restore()};
export function splash(x,y,s,u,c='#e9fffd',n=13,seed=1){if(u<=.07||u>=1||SIL)return;g.save();g.translate(x,y);g.scale(s,s);g.globalAlpha=min(1,(1-u)*2.2);for(let i=0;i<n;i++){const r=abs(sin(seed*9.1+i*57.3)),a=-PI*(.08+.84*(i+.5)/n),v=(170+230*r),px=cos(a)*v*u*1.5,py=sin(a)*v*u*1.9+560*u*u;drop(px,py,(9+17*r)*(1-u*.5),atan2(sin(a)*v*1.9+1120*u,cos(a)*v*1.5)-PI/2+PI,c)}g.restore()}
export function arrow(x,y,r,s,c='#63e04f'){g.save();g.translate(x,y);g.rotate(r);g.scale(s,s);P([-15,0,-15,74,-40,74,0,130,40,74,15,74,15,0]);fs(c,9);L([-6,8,-6,78],5,'rgba(255,255,255,.65)');g.restore()}
export function cloudT(x,y,s,f){if(SIL)return;g.save();g.translate(x,y);g.scale(s,s);for(const p of[-1,1]){g.beginPath();for(const[a,b,r]of[[-86,0,46],[-44,-34,54],[16,-42,58],[72,-14,50],[60,26,44],[0,36,50],[-56,28,44]]){g.moveTo(a+r,b);g.arc(a,b,r,0,7)}if(p<0){g.strokeStyle=INK;g.lineWidth=15;g.stroke()}else{g.fillStyle='#fff6e2';g.fill()}}for(const[a,b,r]of[[-92,82,15],[-112,116,9]]){E(a,b,r);fs('#fff6e2',6)}f();g.restore()}

const lumpF=()=>{if(SIL)return;for(const[x,y,r]of[[-60,-30,20],[40,-60,24],[66,34,17],[-40,56,15],[4,-88,18]]){E(x,y,r,r*.85);fs('#fffdf6',5)}};
