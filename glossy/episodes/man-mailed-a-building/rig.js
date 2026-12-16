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
function face(c,s,t){const d=(s.look||0)*9,y=-2,e=s.eyes||'dot';if(SIL)return;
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
const ball=()=>{E(0,0,HR,HR);fs(skin(-22,-34))};
// helpers for hair and hats
const chinBeard=(c,len=0)=>{P([-91,14,'q',-78,36,-58,28,'q',-30,16,0,26,'q',30,16,58,28,'q',78,36,91,14,'c',96,78,52,116+len,0,118+len,'c',-52,116+len,-96,78,-91,14]);fs(shade(c,10,120+len));for(const x of[-56,-28,28,56])L([x,48,'q',x*.86,80+len*.5,x*.5,100+len],4,mix(c,'#1a0a20',.35))};
const beardMouth=(s)=>{const m=s.mouth;if(SIL)return;if(m=='laugh'||m=='O'||m=='o'){P([-21,52,'q',0,56,21,52,'q',16,m=='O'?98:84,0,m=='O'?98:84,'q',-16,m=='O'?98:84,-21,52]);fs('#7c1330',5)}else if(m=='grit'){RR(-21,54,42,18,7);fs('#fff',5);L([-7,54,-7,72],3);L([7,54,7,72],3)}else if(m=='smirk'||m=='smile')L([-13,62,'q',4,74,19,57],6,'#3a1420');else if(m=='frown')L([-14,70,'q',0,56,14,70],6,'#3a1420');else L([-12,64,12,64],6,'#3a1420')};
const tache=(c,w=1,y=0)=>{for(const i of[-1,1]){P([0,24+y,'c',i*16*w,12+y,i*40*w,18+y,i*54*w,30+y,'c',i*64*w,40+y,i*78*w,34+y,i*78*w,18+y,'c',i*90*w,40+y,i*70*w,56+y,i*48*w,48+y,'c',i*28*w,44+y,i*12*w,40+y,0,37+y]);fs(c,4.5)}};
const peak=(c)=>{P([-84,-46,'q',0,-24,84,-46,'q',66,-20,0,-18,'q',-66,-20,-84,-46]);fs(c,6)};
const ears=(c,d=1)=>{for(const i of[-1,1]){P([i*88,-30,'q',i*108,6,i*90,40,'q',i*74,20,i*80,-24]);fs(c,5)}};
// ------------------------------------------------ heads: k -> {b: behind the face, f: in front of it}
const H={
 kni:{f(c,s,t){tache('#8a8296',.92,4);
  for(const i of[-1,1]){P([i*97,-24,'q',i*112,30,i*78,78,'q',i*62,60,i*66,26,'q',i*78,6,i*76,-30]);fs(shade('#b4c0dd',-30,80),6);E(i*86,2,6);fs('#f2bb45',3.5)}
  const w=(s.swing||0);P([4,-122,'c',-10,-190,60,-214,118+w*10,-190+w*8,'c',172+w*14,-168,170+w*16,-120,186+w*18,-84+w*8,'c',140,-96,150,-136,104,-140,'c',70,-146,44,-140,30,-116]);fs(shade('#e2364a',-210,-90));L([30,-146,'c',66,-186,126,-170,152+w*14,-118],4,'#9c1f3a');
  P([-100,-22,'q',-108,-124,0,-126,'q',108,-124,100,-22,'q',52,-46,0,-46,'q',-52,-46,-100,-22]);fs(shade('#c3cde6',-126,-20));
  P([-94,-52,'q',-90,-104,0,-110,'q',90,-104,94,-52,'q',46,-80,0,-80,'q',-46,-80,-94,-52]);fs(shade('#94a2c8',-112,-50),6);for(const x of[-54,-28,0,28,54])L([x,-96+abs(x)*.16,x*1.05,-84+abs(x)*.24],6,'#2c2c4a');
  L([-98,-26,'q',-52,-50,0,-50,'q',52,-50,98,-26],7,'#f2bb45');E(0,-122,15,11);fs('#f2bb45',6);L([-74,-60,'q',-60,-86,-40,-94],5,'rgba(255,255,255,.8)')}},
 thf:{b(){P([-100,36,'c',-136,-70,-96,-128,-20,-132,'c',20,-152,70,-170,96,-156,'c',76,-140,84,-118,88,-100,'c',132,-50,122,10,102,40,'q',70,116,0,116,'q',-70,116,-100,36]);fs(shade('#2c5f5a',-140,110))},
  f(){P([-101,44,'c',-134,-64,-96,-126,-20,-130,'c',20,-150,70,-168,96,-154,'c',76,-138,84,-118,88,-98,'c',132,-50,122,14,101,46,'q',92,30,84,14,'c',88,-52,44,-74,0,-74,'c',-44,-74,-88,-52,-84,14,'q',-92,30,-101,44]);fs(shade('#357a6f',-140,50));L([-86,-60,'q',-58,-104,-10,-110],4.5,'#5fb3a0');L([84,-98,'q',62,-112,40,-112],4,'#1b4340')}},
 b1:{f(c,s,t){chinBeard('#d9702c',34);tache('#f08f45',.9,2);beardMouth(s);P([-98,-16,'q',-104,-118,0,-120,'q',104,-118,98,-16,'q',50,-46,0,-46,'q',-50,-46,-98,-16]);fs(shade('#7a4b34',-120,-16));L([0,-118,0,-48],5,'#53301f');L([-96,-22,'q',-50,-52,0,-52,'q',50,-52,96,-22],8,'#d9a05a');for(const i of[-1,1]){P([i*70,-98,'c',i*110,-120,i*130,-158,i*112,-190,'c',i*150,-168,i*156,-106,i*92,-70]);fs(shade('#fff3da',-190,-70))}}},
 b2:{f(c,s,t){chinBeard('#8f3f22',12);tache('#b5552f',1,2);beardMouth(s);P([-98,-10,'q',-120,-70,-84,-96,'q',-60,-134,-20,-116,'q',10,-140,40,-114,'q',84,-128,90,-88,'q',122,-60,98,-10,'q',80,-44,50,-46,'q',20,-34,0,-46,'q',-30,-32,-54,-46,'q',-80,-42,-98,-10]);fs(shade('#b5552f',-130,-10));L([-100,-34,'q',0,-76,100,-34],15);L([-100,-34,'q',0,-76,100,-34],7,'#4fa84e')}},
 b3:{f(c,s,t){P([-97,0,'q',-112,40,-84,52,'q',-74,20,-80,-10]);fs('#f5a342',5);P([97,0,'q',112,40,84,52,'q',74,20,80,-10]);fs('#f5a342',5);for(const i of[-1,1])for(const[x,y]of[[46,20],[58,26],[50,34]]){E(i*x+(s.look||0)*9,y,3);fs('#d88a78',0)}P([-112,-22,'q',-104,-40,-92,-40,'q',-96,-128,0,-130,'q',96,-128,92,-40,'q',104,-40,112,-22,'q',0,-48,-112,-22]);fs(shade('#8f9ab8',-130,-20));for(const x of[-60,0,60]){E(x,-60-(x?0:4),6);fs('#d7def0',4)}L([-66,-66,'q',-54,-104,-20,-112],6,'rgba(255,255,255,.7)');P([94,-62,'q',130,-92,150,-74,'q',158,-60,140,-56,'q',120,-60,98,-38]);fs('#8f9ab8',6)}},
 que:{b(c,s,t){const w=(s.swing||0)*7;P([-84,-40,'c',-160,-20,-150,90,-118+w,150,'q',-92,190,-70,150,'q',-60,110,0,108,'q',60,110,70,150,'q',92,190,118+w,150,'c',150,90,160,-20,84,-40]);fs(shade('#3a1f4f',-40,170));L([-118,30,'q',-124,100,-96,146],5,'#7a4a98');L([118,30,'q',124,100,96,146],5,'#7a4a98')},
  f(c,s,t){P([-96,-6,'c',-108,-70,-70,-112,-34,-108,'c',-50,-160,40,-170,36,-110,'c',84,-110,108,-60,96,-6,'q',84,-54,30,-70,'q',-10,-40,-60,-46,'q',-86,-36,-96,-6]);fs(shade('#47265f',-150,0));L([-74,-58,'q',-40,-86,14,-82],5,'#8f5cb3');
   sv(6,-126,.16,1,()=>{P([-44,14,-54,-34,-26,-14,0,-52,26,-14,54,-34,44,14,'q',0,24,-44,14]);fs(shade('#ffd23f',-50,20));for(const[x,y,q]of[[0,0,'#e2364a'],[-27,2,'#3fc0c9'],[27,2,'#3fc0c9']]){E(x,y,6.5,8);fs(q,4)}});
   for(const i of[-1,1]){E(i*92,44,7);fs('#ffd23f',4);P([i*92-8,54,i*92+8,54,i*92,78]);fs('#3fc0c9',4)}}},
 kin:{f(c,s,t){chinBeard('#f4f0fb',44);tache('#ffffff',1.02,2);beardMouth(s);P([-88,-46,-110,-138,-62,-100,-34,-156,0,-108,34,-156,62,-100,110,-138,88,-46,'q',0,-76,-88,-46]);fs(shade('#ffc93f',-150,-40));for(const[x,y]of[[-110,-140],[-34,-158],[34,-158],[110,-140]]){E(x,y,10);fs('#e2364a',5)}for(const[x,y,q]of[[0,-78,'#e2364a'],[-46,-74,'#3fa0d8'],[46,-74,'#3fa0d8']]){E(x,y,9,11);fs(q,4.5)}L([-90,-44,'q',0,-74,90,-44],13);L([-90,-44,'q',0,-74,90,-44],6,'#fff3d0')}},
 vi1:{b(){P([-94,-10,'c',-130,60,-100,120,-64,118,'q',0,100,64,118,'c',100,120,130,60,94,-10]);fs(shade('#c9752e',-20,120))},f(){P([-98,30,'c',-116,-80,-66,-114,0,-114,'c',66,-114,116,-80,98,30,'q',80,-40,40,-52,'q',0,-62,-40,-52,'q',-80,-40,-98,30]);fs(shade('#f2e6ee',-110,30));L([-92,-10,'q',-70,-64,0,-74,'q',70,-64,92,-10],5,'#e0608a')}},
 vi2:{f(c,s,t){tache('#6b4a3a',.8,2);P([-96,-10,'q',-100,20,-84,34,'q',-74,10,-78,-16]);fs('#6b4a3a',5);P([96,-10,'q',100,20,84,34,'q',74,10,78,-16]);fs('#6b4a3a',5);P([-142,-30,'q',-110,-58,-74,-60,'q',-74,-134,0,-136,'q',74,-134,74,-60,'q',110,-58,142,-30,'q',70,-14,0,-14,'q',-70,-14,-142,-30]);fs(shade('#f0c75a',-136,-14));L([-76,-62,'q',0,-44,76,-62],13);L([-76,-62,'q',0,-44,76,-62],7,'#d8424c');for(const x of[-50,-16,20,54])L([x*.8,-124+abs(x)*.3,x,-70],3.5,'#bf8f2c')}},
 // --- 1916
 coz:{f(c,s,t){ears('#4a2c22');tache('#3a221c',1,2);P([-128,-30,'q',-104,-50,-86,-50,'c',-90,-128,-50,-142,0,-142,'c',50,-142,90,-128,86,-50,'q',104,-50,128,-30,'q',70,-14,0,-14,'q',-70,-14,-128,-30]);fs(shade('#6f4530',-142,-14));L([-86,-52,'q',0,-34,86,-52],18);L([-86,-52,'q',0,-34,86,-52],11,'#e2a33a');L([-58,-88,'q',-46,-118,-16,-124],6,'rgba(255,230,200,.6)')}},
 pos:{f(c,s,t){ears('#b9b3c9');P([-90,-30,'q',-70,-70,-40,-60,'q',0,-76,40,-60,'q',70,-70,90,-30,'q',60,-100,0,-96,'q',-60,-100,-90,-30]);fs('#b9b3c9',5);L([-96,-34,'q',0,-62,96,-34],13);L([-96,-34,'q',0,-62,96,-34],6,'#2b4d8f');P([-92,-36,'q',0,-66,92,-36,'q',84,-16,64,-12,'q',0,-32,-64,-12,'q',-84,-16,-92,-36]);alpha(.86,()=>fs('#3fae6c',6));L([-60,-26,'q',-20,-38,20,-38],4,'rgba(255,255,255,.6)')}},
 mai:{f(c,s,t){ears(c.hair);if(c.ta)tache(c.hair,.85,2);P([-90,-40,'c',-128,-80,-116,-128,-70,-132,'q',0,-152,70,-132,'c',116,-128,128,-80,90,-40,'q',0,-66,-90,-40]);fs(shade('#2f55a8',-140,-40));L([-90,-44,'q',0,-70,90,-44],20);L([-90,-44,'q',0,-70,90,-44],12,'#1f3870');peak('#22223c');P([0,-112,16,-98,12,-78,0,-70,-12,-78,-16,-98]);fs('#ffc93f',5);L([-96,-104,'q',-80,-122,-46,-124],5,'rgba(255,255,255,.5)')}},
 dri:{f(c,s,t){P([-98,-14,'q',-104,-120,0,-122,'q',104,-120,98,-14,'q',110,30,84,64,'q',70,40,76,-10,'q',50,-44,0,-44,'q',-50,-44,-76,-10,'q',-70,40,-84,64,'q',-110,30,-98,-14]);fs(shade('#8a5a36',-120,60));L([-96,-48,'q',0,-82,96,-48],17);L([-96,-48,'q',0,-82,96,-48],9,'#3a2430');for(const i of[-1,1]){E(i*34,-72,28,24);fs('#d9a43a',6);E(i*34,-72,19,16);fs('#bfeaff',4);L([i*34-9,-77,i*34-1,-82],4,'#fff')}}},
 gov:{f(c,s,t){for(const i of[-1,1]){P([i*92,-20,'c',i*126,20,i*118,80,i*80,92,'c',i*52,90,i*56,50,i*66,30,'q',i*76,6,i*72,-24]);fs(shade('#f4f0fb',-20,90))}P([-120,-34,'q',-96,-50,-76,-50,-84,-196,'q',0,-216,84,-196,76,-50,'q',96,-50,120,-34,'q',66,-18,0,-18,'q',-66,-18,-120,-34]);fs(shade('#2b2a44',-200,-18));L([-77,-62,'q',0,-44,77,-62],24);L([-77,-62,'q',0,-44,77,-62],16,'#d8424c');L([-62,-96,-66,-178],6,'rgba(255,255,255,.4)');E(0,-196,83,12);fs('#3b3a5c',5);const m=s.eyes=='angry';E(44,-2,27);g.strokeStyle=SIL?'#000':'#e2a33a';g.lineWidth=5;g.stroke();L([66,14,78,60],3,'#e2a33a')}},
 lad:{b(){P([-92,-20,'c',-124,30,-108,86,-70,90,'q',0,70,70,90,'c',108,86,124,30,92,-20]);fs(shade('#7a4028',-20,90))},f(c,s,t){P([-95,-4,'q',-98,-70,-30,-74,'q',0,-40,60,-44,'q',92,-40,95,-4,'q',110,-110,0,-110,'q',-110,-110,-95,-4]);fs(shade('#7a4028',-110,0));P([-150,-40,'q',-110,-80,-70,-78,'q',-60,-128,0,-130,'q',60,-128,70,-78,'q',110,-80,150,-40,'q',70,-62,0,-62,'q',-70,-62,-150,-40]);fs(shade('#e7c98c',-130,-40));for(const[x,y,q]of[[-56,-88,'#e2506a'],[-26,-104,'#fff3d0'],[4,-92,'#e2506a'],[34,-104,'#8f6bd0']]){for(let i=0;i<5;i++){E(x+cos(i*1.257)*11,y+sin(i*1.257)*11,8);fs(q,3.5)}E(x,y,6);fs('#ffc93f',3)}}},
 dad:{f(c,s,t){ears('#3a2a22');chinBeard('#4a342a',-4);beardMouth(s);P([-100,-30,'c',-112,-96,-60,-122,0,-120,'c',70,-124,118,-90,100,-30,'q',0,-62,-100,-30]);fs(shade('#8f6a52',-120,-30));peak('#6b4a3a')}},
 gir:{b(c,s,t){const w=(s.swing||0)*12;for(const i of[-1,1]){P([i*80,-16,'c',i*130,-30+w*i,i*160,20,i*138,84+w,'c',i*120,70,i*110,50,i*84,36]);fs(shade('#e0872c',-20,90));P([i*88,2,i*112,-14,i*112,26]);fs('#e2364a',5)}},f(c,s,t){for(const i of[-1,1])for(const[x,y]of[[46,20],[58,26],[50,34]]){E(i*x+(s.look||0)*9,y,3);fs('#d88a78',0)}P([-95,0,'c',-112,-84,-54,-112,0,-110,'c',54,-112,112,-84,95,0,'q',84,-40,60,-50,'q',50,-24,26,-44,'q',6,-22,-14,-46,'q',-40,-22,-54,-48,'q',-84,-40,-95,0]);fs(shade('#f09a3c',-110,0));sv(6,-112,0,1,()=>{for(const i of[-1,1]){P([0,0,'q',i*40,-40,i*54,-6,'q',i*44,32,0,8]);fs('#e2364a',5.5)}E(0,2,10);fs('#ff6a78',5)})}},
 old:{f(c,s,t){chinBeard('#ece4f4',26);tache('#fff',.95,2);beardMouth(s);P([-156,-58,'q',-110,-34,-78,-54,'c',-84,-120,-64,-148,-34,-146,'q',0,-124,34,-146,'c',64,-148,84,-120,78,-54,'q',110,-34,156,-58,'q',120,-6,0,-8,'q',-120,-6,-156,-58]);fs(shade('#c98f54',-146,-6));L([-78,-58,'q',0,-36,78,-58],15);L([-78,-58,'q',0,-36,78,-58],8,'#7a3f2a')}},
};

// ------------------------------------------------ wardrobe
// top, leg, sl (sleeve), tr (cuff), boot, w (width), ht (height), lw/aw (leg / arm thickness), coat / skirt / cape, sh (shirt under a coat), belt
const C={
 kni:{top:'#aab8da',leg:'#8f9dc4',sl:'#b4c0dd',tr:'#f2bb45',boot:'#6f7da6',w:1.12,ht:1.04,aw:21,lw:20,belt:'#5a3428',my:58,beard:1},
 thf:{top:'#357a6f',leg:'#2b3348',sl:'#f7efe0',st:'#2b3348',boot:'#4b2f2a',w:.84,ht:1,cape:['#2c5f5a','#e08a3c'],mask:'#22203a',belt:'#8a5a36'},
 b1:{top:'#b5442f',leg:'#5b4636',sl:null,boot:'#4b2f2a',w:.98,ht:1.2,fur:'#f3dcb4',belt:'#4b2f2a',my:200,beard:1},
 b2:{top:'#4f8a4a',leg:'#4a3f5c',sl:null,boot:'#4b2f2a',w:1.5,ht:.98,fur:'#e6c08a',belt:'#4b2f2a',my:200,beard:1,aw:23,lw:22},
 b3:{top:'#3f78b8',leg:'#6b5348',sl:'#f0d9a8',tr:'#3f78b8',boot:'#4b2f2a',w:.78,ht:.72,fur:'#f3dcb4',belt:'#4b2f2a',hs:.95},
 que:{top:'#8a3fa8',leg:'#33234a',sl:'#8a3fa8',tr:'#ffd23f',boot:'#3a2340',w:.84,ht:1.04,coat:[118,66,18,'#ffd23f'],sh:'#2f2342',belt:'#ffd23f',mask:'#ffd23f',lash:1,my:44,collar:'#6b2c88'},
 kin:{top:'#c92f45',leg:'#6b2c88',sl:'#c92f45',tr:'#fbf6ff',boot:'#5d3526',w:1.36,ht:.98,coat:[128,74,26,'#fbf6ff'],sh:'#ffd98a',belt:'#ffd23f',my:200,beard:1,ermine:1},
 vi1:{top:'#e0608a',leg:'#f4ead8',sl:'#f7efe0',boot:'#6b4433',w:.86,ht:.88,skirt:[128,66,'#e0608a','#fbe3ea'],lash:1,apron:'#fff6ea'},
 vi2:{top:'#6aa84f',leg:'#8a6a4c',sl:'#f4e3c0',boot:'#5d3526',w:1,ht:.92,belt:'#7a4a30',vest:1,my:52},
 coz:{top:'#b98a52',leg:'#6b4a3a',sl:'#b98a52',tr:'#f7efe0',boot:'#33242e',w:.98,ht:1.06,coat:[78,58,20,'#8f6538'],sh:'#2f8f84',checks:'#1f6b66',bow:'#e2364a',my:56,beard:1},
 pos:{top:'#f7efe0',leg:'#4a4a66',sl:'#f7efe0',garter:'#d8424c',boot:'#33242e',w:.92,ht:.94,vestc:'#2b4d8f',bow:'#e2a33a',lash:0},
 mai:{top:'#2f55a8',leg:'#24407e',sl:'#2f55a8',tr:'#ffc93f',boot:'#22223c',w:1.0,ht:1,buttons:1,strap:'#a5673f',belt:'#22223c',hair:'#5d3526',ta:1,my:54},
 ma2:{top:'#3a66c0',leg:'#24407e',sl:'#3a66c0',tr:'#ffc93f',boot:'#22223c',w:.82,ht:1.1,buttons:1,strap:'#a5673f',belt:'#22223c',hair:'#e0722c',head:'mai'},
 dri:{top:'#d9b27a',leg:'#5b4636',sl:'#d9b27a',tr:'#8a5a36',boot:'#4b2f2a',w:1,ht:1,coat:[96,64,22,'#b58a50'],sh:'#f7efe0',scarf:'#e2364a',belt:'#4b2f2a',my:38},
 gov:{top:'#34324f',leg:'#4a4866',sl:'#34324f',tr:'#f7efe0',boot:'#17111f',w:1.22,ht:1.02,coat:[104,64,26,'#55527a'],sh:'#d8424c',bow:'#f7efe0',chain:1,my:42},
 lad:{top:'#7d4aa0',leg:'#f4ead8',sl:'#f7efe0',tr:'#7d4aa0',boot:'#4b2f2a',w:.84,ht:1,skirt:[168,82,'#7d4aa0','#b98ad0'],lash:1,sash:'#f2bb45',my:42},
 dad:{top:'#f4e3c0',leg:'#4d6b96',sl:'#f4e3c0',boot:'#5d3526',w:1.12,ht:1.04,susp:'#7a3f2a',my:200,beard:1},
 gir:{top:'#e2364a',leg:'#fbf3e4',sl:'#e2364a',tr:'#fff3d0',boot:'#33242e',w:.74,ht:.6,skirt:[84,84,'#e2364a','#fff3d0'],lash:1,hs:.9,btn2:1},
 old:{top:'#5c7fa8',leg:'#6b5348',sl:'#d8674c',boot:'#4b2f2a',w:1.1,ht:.96,susp:'#4b2f2a',my:200,beard:1},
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
  if(c.chain){L([hip[0]-34,hip[1]-44,'q',hip[0],hip[1]-16,hip[0]+30,hip[1]-46],5,'#ffc93f');for(let i=0;i<3;i++){E(ch[0],ch[1]+62+i*28,5);fs('#ffc93f',3.5)}P([ch[0]-17,ch[1]-10,ch[0]+17,ch[1]-10,ch[0],ch[1]+40]);fs('#fff',5)}
  if(k=='que'){P([ch[0]-18,ch[1]-8,ch[0]+18,ch[1]-8,ch[0],ch[1]+40]);fs(WH,5);for(let i=0;i<4;i++)L([ch[0]-13,ch[1]+56+i*20,ch[0]+13,ch[1]+66+i*20],4,'#ffd23f')}
  if(k=='kin'){for(let i=0;i<3;i++){E(ch[0],ch[1]+86+i*26,6);fs('#e2364a',4)}}
  if(k=='dri'){L([ch[0],ch[1],hip[0],hy],4,'#cfc4b0')}
  if(c.buttons){L([ch[0],ch[1]-6,hip[0],hy],4.5,'#17305f');for(const i of[-1,1])for(let j=0;j<4;j++){E(ch[0]+i*18,ch[1]+26+j*30,5.5);fs('#ffc93f',3.5)}}
  if(c.susp){for(const i of[-1,1])L([ch[0]+i*28*w,ch[1]-6,hip[0]+i*26*w,hy],11,c.susp);L([ch[0],ch[1],ch[0],hip[1]-30],3.5,'#b9a684')}
  if(k=='thf'){P([ch[0]-18,ch[1]-8,ch[0]+18,ch[1]-8,ch[0],ch[1]+44]);fs('#f7efe0',5);for(let i=0;i<3;i++)L([ch[0]-11,ch[1]+56+i*20,ch[0]+11,ch[1]+68+i*20],4,'#e08a3c')}
  if(c.lash&&c.skirt&&!c.btn2){P([ch[0]-20,ch[1]-10,ch[0]+20,ch[1]-10,ch[0],ch[1]+30]);fs('#fff6ea',5)}
  if(c.btn2)for(let j=0;j<3;j++){E(ch[0],ch[1]+26+j*24,5);fs('#ffc93f',3)}
  g.restore()};tor();
 if(c.coat)for(const i of[-1,1]){const[cl,co,ci,ct]=c.coat,lo=hip[1]+cl,q=-(s.cape||0)*40,out=co*w,inn=ci;P([ch[0]+i*15,ch[1]-2,ch[0]+i*tw,ch[1]+8,'q',(ch[0]+hip[0])/2+i*hw*(bel*1.04),my,hip[0]+i*out+q,lo,hip[0]+i*(inn+10)+q,lo+3,'q',hip[0]+i*inn*1.1,hip[1]-30,ch[0]+i*15,ch[1]-2]);fs(shade(c.top,ch[1],lo));if(!SIL){const tr=k=='que'||k=='kin';L([ch[0]+i*18,ch[1]+6,'q',hip[0]+i*inn*1.1+i*8,hip[1]-30,hip[0]+i*(inn+16)+q,lo-6],tr?(k=='kin'?13:8):5,ct);L([hip[0]+i*(inn+14)+q,lo-7,hip[0]+i*(out-6)+q,lo-10],tr?(k=='kin'?13:8):4,ct);if(!tr){P([ch[0]+i*15,ch[1],ch[0]+i*34,ch[1]+4,ch[0]+i*34,ch[1]+44,ch[0]+i*20,ch[1]+64]);fs(mix(c.top,'#ffffff',.16),4.5);L([hip[0]+i*(inn+18),hip[1]+18,hip[0]+i*(out-12),hip[1]+14],4.5,mix(c.top,'#1a0a20',.4))}}}
 if(c.skirt&&c.apron&&!SIL){const sl=c.skirt[0],b=hip[1]+sl*ht,q=sw*10;if(c.apron){P([hip[0]-24,hip[1]+26,hip[0]+24,hip[1]+26,'q',hip[0]+40,hip[1]+60,hip[0]+30+q,b-26,'q',hip[0]+q,b-8,hip[0]-30+q,b-26,'q',hip[0]-40,hip[1]+60,hip[0]-24,hip[1]+26]);fs(c.apron,5.5)}}
 if(k=='kni'&&!SIL&&fat<.3){P([hip[0]-34,hip[1]+8,hip[0]+34,hip[1]+8,hip[0]+38,hip[1]+60,hip[0],hip[1]+74,hip[0]-38,hip[1]+60]);if(!s.sit){fs(shade('#d8344a',hip[1],hip[1]+70),6);L([hip[0]-34,hip[1]+54,hip[0],hip[1]+66,hip[0]+34,hip[1]+54],5,'#ffd23f')}}
 if(c.belt&&!SIL&&fat<.3){const by=hip[1]+2,q=hw*.96;P([hip[0]-q,by-11,hip[0]+q,by-11,hip[0]+q,by+10,hip[0]-q,by+10]);if(!c.coat)fs(c.belt,5.5);else{P([hip[0]-26,by-10,hip[0]+26,by-10,hip[0]+26,by+10,hip[0]-26,by+10]);fs(c.belt,5.5)}RR(hip[0]-13,by-14,26,27,4);fs('#f6c24a',5);g.beginPath();g.rect(hip[0]-5,by-6,10,11);fs('#5a3428',3)}
 if(c.sash&&!SIL){P([hip[0]-38*w,hip[1]-22,hip[0]+38*w,hip[1]-22,hip[0]+40*w,hip[1]+2,hip[0]-40*w,hip[1]+2]);fs(c.sash,5.5)}
 if(c.strap&&!SIL){L([ch[0]-34*w,ch[1]+6,hip[0]+42*w,hip[1]+12],17);L([ch[0]-34*w,ch[1]+6,hip[0]+42*w,hip[1]+12],9,c.strap);RR(hip[0]+18,hip[1]+4,62,54,9);fs(shade(c.strap,hip[1],hip[1]+60),6);P([hip[0]+18,hip[1]+10,hip[0]+80,hip[1]+10,hip[0]+72,hip[1]+34,hip[0]+26,hip[1]+34]);fs(mix(c.strap,'#ffffff',.15),5);RR(hip[0]+42,hip[1]+28,14,12,3);fs('#ffc93f',4)}
 if(c.fur){P([ch[0]-tw-10,ch[1]+18,'q',ch[0]-tw,ch[1]-18,ch[0],ch[1]-14,'q',ch[0]+tw,ch[1]-18,ch[0]+tw+10,ch[1]+18,'q',ch[0]+tw*.7,ch[1]+38,ch[0]+tw*.45,ch[1]+20,'q',ch[0]+tw*.2,ch[1]+44,ch[0],ch[1]+24,'q',ch[0]-tw*.2,ch[1]+44,ch[0]-tw*.45,ch[1]+20,'q',ch[0]-tw*.7,ch[1]+38,ch[0]-tw-10,ch[1]+18]);fs(c.fur,6)}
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
