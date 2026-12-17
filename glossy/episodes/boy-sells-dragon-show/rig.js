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
 boy:{f(c,s,t){ears('#2b2033');P([-96,6,'c',-122,-30,-128,-84,-88,-96,'c',-96,-138,-40,-150,-18,-124,'c',4,-158,60,-146,58,-116,'c',104,-124,126,-70,100,-40,'q',110,-10,96,6,'q',90,-30,62,-34,'q',60,-60,34,-52,'q',14,-30,-6,-50,'q',-26,-30,-46,-48,'q',-72,-44,-74,-22,'q',-90,-20,-96,6]);fs(shade('#3a2a48',-150,0));for(const[x,y]of[[-62,-92],[-14,-100],[38,-98],[76,-72]])L([x-14,y+8,'q',x,y-18,x+14,y+4],4.5,'#7a5f96');for(const i of[-1,1])for(const[x,y]of[[48,22],[60,28],[52,36]]){E(i*x+(s.look||0)*9,y,3);fs('#d88a78',0)}
  if(c.hat&&!s.nohat){const r=s.hatr||0;sv(26,-118-(s.haty||0),.2+r,1,()=>{P([-50,0,-58,-96,'q',0,-112,58,-96,50,0]);fs(shade('#3c2a66',-104,0));P([-52,-26,52,-26,50,0,-50,0]);fs('#f5b83a',5.5);P([-86,-2,'q',0,-20,86,-2,'q',80,18,0,16,'q',-80,18,-86,-2]);fs(shade('#4a367e',-12,16));L([-40,-84,-36,-40],5,'rgba(255,255,255,.45)')})}}},
 tea:{b(){E(0,-118,44,40);fs(shade('#b5482c',-156,-80))},f(c,s,t){P([-95,4,'c',-114,-92,-54,-116,0,-114,'c',54,-116,114,-92,95,4,'q',88,-44,44,-58,'q',-20,-60,-60,-34,'q',-88,-20,-95,4]);fs(shade('#c9563a',-116,0));L([-70,-64,'q',-36,-96,16,-92],5,'#f09a78');L([-20,-150,54,-96],7,'#f5c04a');for(const i of[-1,1]){E(i*31+(s.look||0)*9,-2,27);g.strokeStyle=SIL?'#000':'#2f8f84';g.lineWidth=6;g.stroke()}L([-5+(s.look||0)*9,-4,5+(s.look||0)*9,-4],5,'#2f8f84');for(const i of[-1,1]){E(i*93,42,7);fs('#f5c04a',4)}}},
 gra:{b(){E(4,-124,46,40);fs(shade('#c9bfe0',-160,-84));for(const r of[14,27])L([4-r,-124,'q',4,-124-r*1.3,4+r,-124],4,'#9a8dbb')},f(c,s,t){P([-96,8,'c',-120,-40,-110,-100,-62,-104,'q',-30,-130,4,-112,'q',44,-130,68,-102,'c',112,-96,120,-40,96,8,'q',92,-34,58,-46,'q',24,-72,0,-60,'q',-28,-72,-58,-46,'q',-92,-34,-96,8]);fs(shade('#dcd3ee',-124,0));L([-74,-60,'q',-56,-88,-28,-92],4.5,'#fff');for(const i of[-1,1]){E(i*31+(s.look||0)*9,2,25,21);g.strokeStyle=SIL?'#000':'#e2506a';g.lineWidth=6;g.stroke();L([i*56,26,i*66,32],3.5,'#b8a8cc');L([i*55,33,i*64,41],3.5,'#b8a8cc')}L([-7+(s.look||0)*9,0,7+(s.look||0)*9,0],5,'#e2506a')}},
 quu:{b(c,s,t){for(const i of[-1,1])for(const y of[6,44,80]){E(i*(98-y*.1),y,23,20);fs(shade('#f7f1ff',y-20,y+24),6)}},f(c,s,t){const w=(s.swing||0)*8;P([-94,6,'c',-130,-60,-120+w*.4,-150,-92+w,-190,'c',-84+w,-262,-30+w,-268,0+w,-252,'c',40+w,-272,90+w,-250,92+w,-188,'c',124+w*.4,-140,130,-60,94,6,'q',88,-46,42,-58,'q',0,-76,-42,-58,'q',-88,-46,-94,6]);fs(shade('#fbf6ff',-262,0));for(const[y,k]of[[-96,1],[-146,1.06],[-196,.9]])L([-78*k+w*.5,y+10,'q',w*.6,y-26,78*k+w*.5,y+10],5,'#cdbfe6');sv(w,-246,.04,.72,()=>{P([-70,14,-84,-60,-38,-22,0,-84,38,-22,84,-60,70,14,'q',0,32,-70,14]);fs(shade('#ffc93f',-80,20));for(const[x,y,q]of[[0,-2,'#e2364a'],[-42,2,'#3fc0c9'],[42,2,'#3fc0c9'],[-84,-62,'#e2364a'],[0,-88,'#3fc0c9'],[84,-62,'#e2364a']]){E(x,y,9);fs(q,4.5)}});for(const i of[-1,1]){E(i*64+(s.look||0)*6,30,12,8);fs('rgba(240,110,150,.5)',0)}E(56+(s.look||0)*6,18,3.4);fs(INK,0);for(const i of[-1,1]){E(i*92,40,7);fs('#ffc93f',4);E(i*92,58,9,11);fs('#2fb58a',4)}s.cream&&creamF(s.cream)}},
 sol:{f(c,s,t){ears(c.hair);if(c.ta)tache(c.hair,.9,2);P([-72,-40,-66,-196,'q',0,-222,66,-196,72,-40,'q',0,-66,-72,-40]);fs(shade('#2b3a7a',-210,-40));L([-69,-160,'q',0,-184,69,-160],9,'#ffc93f');P([0,-150,26,-128,18,-92,0,-78,-18,-92,-26,-128]);fs('#ffc93f',6);E(0,-116,9);fs('#e2506a',4);P([-6,-208,'c',-40,-240,-30,-286,6,-292,'c',40,-280,36,-236,10,-206]);fs(shade('#ff8ab0',-290,-206),6);L([-76,-50,'q',0,-78,76,-50],17);L([-76,-50,'q',0,-78,76,-50],9,'#ffc93f');P([-86,-46,'q',0,-26,86,-46,'q',70,-14,0,-12,'q',-70,-14,-86,-46]);fs('#22223c',6);for(const i of[-1,1])L([i*80,-40,'q',i*92,30,i*40,90],5,'#ffc93f')}},
 bak:{f(c,s,t){ears('#7a4028');tache('#7a4028',.95,2);const w=(s.swing||0)*8;P([-84,-40,-84,-84,'c',-150+w,-96,-140+w,-176,-84+w,-166,'c',-70+w,-214,70+w,-214,84+w,-166,'c',140+w,-176,150+w,-96,84,-84,84,-40,'q',0,-66,-84,-40]);fs(shade('#fffaf2',-200,-40));for(const x of[-40,0,40])L([x,-92,x+w*.5,-140],4,'#d5c6dc');L([-84,-84,'q',0,-108,84,-84],5)}},
 gar:{b(){for(const i of[-1,1]){P([i*76,0,'q',i*120,30,i*108,110,'q',i*92,140,i*78,110,'q',i*82,60,i*60,30]);fs(shade('#e8a52e',0,130));P([i*80,100,i*112,96,i*108,118,i*80,120]);fs('#3fb4c9',5)}},f(){P([-95,0,'q',-96,-70,-30,-72,'q',0,-40,50,-46,'q',92,-40,95,0,'q',108,-110,0,-110,'q',-108,-110,-95,0]);fs(shade('#f2b53c',-110,0));P([-148,-38,'q',-110,-74,-74,-72,'q',-70,-132,0,-134,'q',70,-132,74,-72,'q',110,-74,148,-38,'q',70,-58,0,-58,'q',-70,-58,-148,-38]);fs(shade('#8fd06a',-134,-38));L([-74,-74,'q',0,-94,74,-74],15);L([-74,-74,'q',0,-94,74,-74],8,'#fff3da')}},
 pun:{f(c,s,t){for(let i=0;i<6;i++){const a=-1.25+i*.5,x=sin(a)*84,y=-cos(a)*84;P([x-26*cos(a),y-26*sin(a),sin(a)*190+8*sin(t*5+i),-cos(a)*178,x+26*cos(a),y+26*sin(a)]);fs(shade(i%2?'#ff5a9a':'#ff86b4',-190,-40),6.5)}P([-95,-6,'q',-100,-96,0,-98,'q',100,-96,95,-6,'q',60,-60,0,-58,'q',-60,-60,-95,-6]);fs(shade('#ff5a9a',-100,0));for(const i of[-1,1])for(const y of[26,44]){E(i*92,y,6);fs('#ffc93f',3.5)}}},
 big:{f(c,s,t){chinBeard('#2b2340',30);tache('#3a3058',1,2);beardMouth(s);E(0,0,92);g.save();E(0,-4,94,90);if(!SIL)g.clip();P([-110,-40,'q',0,-70,110,-40,110,-120,-110,-120]);if(!SIL){fs('#e8574a',7);for(const x of[-60,-20,20,60])L([x,-100,x*1.1,-48],8,'#fff3da')}g.restore();P([88,-52,'q',130,-70,136,-40,'q',110,-40,92,-36]);fs('#e8574a',6);L([-92,-38,'q',0,-70,92,-38],12);L([-92,-38,'q',0,-70,92,-38],5,'#fff3da')}},
};

// ------------------------------------------------ wardrobe
// top, leg, sl (sleeve), tr (cuff), boot, w (width), ht (height), lw/aw (leg / arm thickness), coat / skirt / cape, sh (shirt under a coat), belt
const C={
 boy:{top:'#f5b931',leg:'#3f78c8',sl:'#f5b931',tr:'#fff3d0',boot:'#d8404c',w:.84,ht:.8,hs:.98,stripe:'#e8892a',my:42},
 rin:{top:'#e2364a',leg:'#f4ead8',sl:'#e2364a',tr:'#f5b83a',boot:'#2b2340',w:.86,ht:.8,hs:.98,coat:[84,62,20,'#f5b83a'],sh:'#f5b931',trim:1,bow:'#3fb4c9',hat:1,head:'boy',my:42},
 tea:{top:'#2f9f94',leg:'#f4ead8',sl:'#2f9f94',tr:'#fff3da',boot:'#5a2a4a',w:.84,ht:1.04,skirt:[132,62,'#6a3fa0','#b58ae0'],lash:1,my:46},
 gra:{top:'#5fae5a',leg:'#f4ead8',sl:'#5fae5a',tr:'#fff3da',boot:'#7a3f5a',w:.96,ht:.74,skirt:[110,84,'#4a8fd0','#fff3da'],lash:1,fur:'#ff8fb0',hs:.97,my:44},
 quu:{top:'#1f9a7a',leg:'#f4ead8',sl:'#1f9a7a',tr:'#ffc93f',boot:'#4b2465',w:.96,ht:1.08,skirt:[176,150,'#1f9a7a','#ffc93f'],lash:1,sash:'#ffc93f',collar:'#fff6ff',my:46},
 sol:{top:'#f7f1e6',leg:'#2b3a7a',sl:'#f7f1e6',tr:'#e2506a',boot:'#22223c',w:.94,ht:1,buttons:1,belt:'#e2506a',hair:'#5d3526',ta:1,my:54},
 so2:{top:'#f7f1e6',leg:'#2b3a7a',sl:'#f7f1e6',tr:'#e2506a',boot:'#22223c',w:.8,ht:1.08,buttons:1,belt:'#e2506a',hair:'#d9702c',head:'sol'},
 bak:{top:'#fffaf2',leg:'#5c7fa8',sl:'#fffaf2',tr:'#8fc4ea',boot:'#4b2f2a',w:1.3,ht:.94,scarf:'#e2506a',my:54,belt:'#8fc4ea'},
 gar:{top:'#ff9ab0',leg:'#4d7ac0',sl:'#ff9ab0',boot:'#f2b53c',w:.88,ht:.94,susp:'#4d7ac0',lash:1},
 pun:{top:'#3a2d5c',leg:'#2fa08c',sl:'#3a2d5c',tr:'#ffc93f',boot:'#e2506a',w:.8,ht:1.04,stripe:'#8a5cc8',lash:1},
 big:{top:'#58a8d8',leg:'#6b5348',sl:'#58a8d8',boot:'#4b2f2a',w:1.5,ht:1.02,susp:'#5a3060',my:200,beard:1,aw:24,lw:22},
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
  if(c.stripe){for(let i=0;i<8;i++)L([ch[0]-70,ch[1]+14+i*26,hip[0]+70,ch[1]+14+i*26],11,c.stripe)}if(c.deco)c.deco(ch,hip,hy);if(c.chain){L([hip[0]-34,hip[1]-44,'q',hip[0],hip[1]-16,hip[0]+30,hip[1]-46],5,'#ffc93f');for(let i=0;i<3;i++){E(ch[0],ch[1]+62+i*28,5);fs('#ffc93f',3.5)}P([ch[0]-17,ch[1]-10,ch[0]+17,ch[1]-10,ch[0],ch[1]+40]);fs('#fff',5)}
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

// ================================================ this episode: the cow, the dragon
const creamF=(u)=>{if(SIL)return;for(const[x,y,r]of[[-70,-40,30],[-30,-64,34],[20,-58,36],[64,-34,30],[-84,20,22],[84,30,20],[-40,66,20],[30,72,24]]){const q=r*u;E(x,y,q,q*.9);fs('#fff6fb',6)}for(const[x,y,r]of[[-60,-44,24],[-24,-60,28],[24,-56,28],[60,-38,22]]){E(x,y,r*u,r*.8*u);fs('#fff',0)}for(const[x,h]of[[-82,50],[78,42]])P([x-9,-30,x+9,-30,x+7,-30+h*u,'q',x,-16+h*u,x-7,-30+h*u]),fs('#fff6fb',4);E(10,-96,13);fs('#e2364a',5)};
export const wingC=(s=1,eat=0)=>{// cardboard wing, root at 0,0, pointing up-left
 g.save();g.scale(s,s);if(eat>0&&!SIL){g.beginPath();g.rect(-400,-400,800*1,400+60);g.clip()}P([0,0,'q',-40,-90,-150,-170,'q',-176,-190,-196,-160,'q',-150,-130,-176,-104,'q',-190,-90,-212,-96,'q',-196,-56,-158,-58,'q',-170,-30,-190,-30,'q',-150,12,-104,-6,'q',-60,20,0,0]);fs(shade('#d9a05c',-190,10));L([-18,-18,-150,-140],5,'#a5703a');L([-26,-12,-168,-82],5,'#a5703a');L([-26,-4,-150,-30],5,'#a5703a');P([-60,-70,-30,-92,-18,-74,-48,-52]);fs('#fff3d0',4);for(const[x,y]of[[-120,-120],[-110,-60],[-146,-96]]){E(x,y,11);fs('#58c28a',4)}g.restore()};
export const cow=(x,y,s=1,o={},t=0)=>sv(x,y,o.r||0,Array.isArray(s)?s:[s,s],()=>{const W='#fffaf6',B='#5a3a5c',ph=o.walk,b=o.still?0:3*sin(t*4);
 // tail
 const tw=14*sin(t*6);L([-196,-200,'q',-250,-190+tw,-236+tw,-110],20);L([-196,-200,'q',-250,-190+tw,-236+tw,-110],9,W);E(-236+tw,-96,15,22,.1);fs(B,6);
 const wing=(w,far)=>{if(!w)return;sv(far?66:-30,-232+b,(o.flap?.5*sin(t*22):0)+(far?.62:.1),far?[.95,.95]:[1,1],()=>wingC(1.05*w))};wing(o.w2??o.wing,1);
 for(const[i,f]of[[-150,0],[-96,1],[84,0],[138,1]]){const q=ph!=null?30*sin(ph+f*PI+(i>0?1.2:0)):(o.dang?14*sin(t*13+i):0),u=ph!=null?max(0,cos(ph+f*PI+(i>0?1.2:0)))*22:0,c=f?W:'#dccfe6';L([i,-96,i+q*.4,-60,i+q,-26-u],46);L([i,-96,i+q*.4,-60,i+q,-26-u],32,c);P([i+q-20,-30-u,i+q+20,-30-u,i+q+23,0-u,i+q-23,0-u]);fs(B,6)}
 P([-60,-70,'q',-48,-40,-20,-44,'q',8,-40,20,-70]);fs('#ff9fb4',6);
 const body=()=>P([-196,-190+b,'c',-206,-250+b,-150,-256+b,-100,-252+b,'q',0,-238+b,90,-250+b,'c',170,-254+b,188,-210+b,182,-160,'c',180,-90,130,-70,70,-72,'q',-40,-56,-130,-72,'c',-200,-84,-198,-140,-196,-190+b]);body();fs(shade(W,-250,-60),8.5);if(!SIL){g.save();body();g.clip();for(const[a,c,p,q,r]of[[-150,-226,70,46,.3],[-50,-110,62,38,-.3],[70,-230,56,40,.1],[-196,-100,40,34,0],[150,-110,40,34,.4]]){E(a,c+b,p,q,r);fs(B,0)}g.restore();body();g.strokeStyle=INK;g.lineWidth=8.5;g.stroke()}
 wing(o.wing,0);
 if(o.rocket){L([-70,-250,-70,-84],22);L([-70,-250,-70,-84],13,'#f5b83a');L([50,-250,50,-84],22);L([50,-250,50,-84],13,'#f5b83a');rocketS(-14,-168,.94,t,o.fire||0)}
 // neck + head
 const hx=o.hx??176,hy=(o.hy??-286)+b;P([110,-240+b,'q',120,-280,hx-40,hy+20,hx+46,hy+50,'q',190,-190,176,-130,'q',130,-160,110,-240+b]);fs(shade(W,-290,-120),7.5);
 sv(hx,hy,(o.hr||0),1.02,()=>{for(const i of[-1,1]){P([i*54,-72,'q',i*62,-118,i*92,-126,'q',i*96,-92,i*78,-58]);fs('#ffe2a8',6);const e=.12*sin(t*5+i);sv(i*84,-38,i*(.25+e),[i,1],()=>{P([0,-12,'q',44,-44,78,-10,'q',60,26,0,18]);fs(B,6.5);P([12,-4,'q',44,-24,60,-6,'q',44,12,12,10]);fs('#ffb3c4',0)})}
  ball();if(!SIL){g.save();E(0,0,88);g.clip();E(-46,-28,48,56,.2);fs(B,0);g.restore();E(0,0,92);g.strokeStyle=INK;g.lineWidth=LW;g.stroke();E(-30,-4,22,24);fs('#fbf8ff',0)}
  if(o.party){P([-34,-84,6,-178,40,-86,'q',0,-70,-34,-84]);fs(shade('#3fb4c9',-178,-84),6.5);for(const[a,c]of[[-10,-104],[16,-118],[4,-142]]){E(a,c,6);fs('#ffcf4a',0)}E(6,-180,14);fs('#ff7a9a',5)}
  const ch=o.chew?7*sin(t*16):0;E(2+ch*.6,50+abs(ch)*.4,64,42);fs(shade('#ffb3c4',10,90),7);for(const i of[-1,1]){E(2+i*25,36,7,9);fs('#8f3f5c',0)}
  face({my:200},{eyes:o.eyes||'half',look:o.look||0,sweat:o.sweat,seed:3},t);const m=o.mouth||'flat';if(!SIL){if(m=='O'){E(4,64,15,18);fs('#7c1330',5)}else if(m=='smile')L([-18,60,'q',4,78,26,58],6);else if(m=='grass'){L([-20+ch,64,28+ch,62],6);L([24+ch,62,'q',60,66,66+ch,44],6);L([24+ch,62,'q',60,66,66+ch,44],3,'#58b35b')}else L([-16+ch,64,24+ch,64],6)}
  if(o.gog){L([-92,-16,'q',0,-34,92,-16],16);L([-92,-16,'q',0,-34,92,-16],9,'#7a4a30');for(const i of[-1,1]){E(i*31,-6,31,29);fs('rgba(160,225,255,.45)',9);E(i*31,-6,31,29);if(!SIL){g.strokeStyle='#f5b83a';g.lineWidth=5;g.stroke()}L([i*31-14,-14,i*31-2,-22],5,'#fff')}}
  if(o.cream)creamF(o.cream);o.head&&o.head()});
 if(!o.nobell){L([hx-70,hy+84,'q',hx-20,hy+112,hx+36,hy+88],17);L([hx-70,hy+84,'q',hx-20,hy+112,hx+36,hy+88],10,'#e2364a');sv(hx-16,hy+104,.12*sin(t*7),1,()=>{P([-18,0,18,0,24,38,-24,38]);fs(shade('#ffc93f',0,38),6);E(0,44,7);fs('#b9770f',4)})}
});
export const rocketS=(x,y,s=1,t=0,fire=0,r=0)=>sv(x,y,r,s,()=>{if(fire){for(const[c,k]of[['#ff6a2a',1],['#ffb02e',.68],['#fff0a0',.36]]){const f=1+.25*sin(t*40+k*9);P([-130,-34*k,'q',-200*k-60,-60*k,-130-230*k*f*fire,0,'q',-200*k-60,60*k,-130,34*k]);fs(c,k==1?7:0)}}for(const i of[-1,1]){P([-80,i*30,-150,i*78,-140,i*24]);fs('#3fb4c9',7)}P([-136,-40,110,-40,'q',180,-30,206,0,'q',180,30,110,40,-136,40]);fs(shade('#e2364a',-40,40),8);P([110,-40,'q',180,-30,206,0,'q',180,30,110,40]);fs('#ffe27a',7);for(const a of[-60,0,56]){L([a,-38,a,38],13,'#fff3da')}P([-150,-30,-130,-44,-130,44,-150,30]);fs('#4b2465',6);L([-110,-24,90,-24],6,'rgba(255,255,255,.5)')});
// the dragon lady. origin at her feet, about 900 units tall. o: coat, glass, hat, eyes, mouth, hl, hr, look, sit, wing, hrot, tear
export const dragon=(x,y,s=1,o={},t=0)=>sv(x,y,o.r||0,Array.isArray(s)?s:[s,s],()=>{const G1='#43c69a',G2='#fff0b8',SP='#ff8a5a',b=4*sin(t*2.6),tw=sin(t*3)*22;
 const tail=()=>{const T0=[90,-60,'c',260,-10,360+tw,-60,330+tw,-190,'c',320+tw,-260,390+tw,-280,392+tw,-230,'c',440+tw,-90,330,40,90,10];P(T0);fs(shade(G1,-280,30),9);for(const[a,c,r]of[[200,-62,-.1],[280+tw*.6,-112,.5],[318+tw,-190,1]])sv(a,c,r-.5,1,()=>{P([-22,6,4,-44,24,10]);fs(SP,6)});sv(366+tw,-262,.2,1,()=>{P([-34,10,0,-70,34,10,0,-6]);fs(SP,7)})};tail();
 if(!o.coat)for(const i of[-1,1])sv(i*96,-470+b,i*(.12+.14*sin(t*(o.flap?16:3))),[i,1],()=>{P([0,0,'q',60,-130,190,-170,'q',170,-110,206,-70,'q',160,-60,172,-10,'q',120,-20,110,30,'q',60,10,0,50]);fs(shade('#ffb06a',-170,40),8);L([8,0,'q',90,-90,186,-164],5,'#d8703c');L([10,16,160,-14],5,'#d8703c')});
 for(const i of[-1,1]){P([i*40,-120,i*118,-120,i*122,-30,'q',i*150,-30,i*152,0,i*28,0,i*34,-40]);fs(shade(G1,-120,0),8.5);for(const q of[60,90,120]){E(i*q+i*8,-6,9,11);fs('#fff3da',4)}}
 const bod=()=>P([-70,-560+b,'c',-110,-420,-180,-340,-176,-200,'c',-176,-90,-90,-64,0,-64,'c',90,-64,176,-90,176,-200,'c',180,-340,110,-420,70,-560+b]);bod();fs(shade(G1,-560,-60),9);
 if(!SIL&&!o.coat){g.save();bod();g.clip();P([-40,-560+b,'c',-60,-420,-116,-320,-112,-190,'c',-110,-100,-50,-76,0,-76,'c',50,-76,110,-100,112,-190,'c',116,-320,60,-420,40,-560+b]);fs(G2,6);for(let i=0;i<7;i++)L([-104+i*6,-130-i*56,'q',0,-108-i*56,104-i*6,-130-i*56],5,'#e2c070');for(const[a,c]of[[-146,-230],[-136,-300],[146,-250],[130,-330]]){E(a,c,13,10);fs('#2fa07c',0)}g.restore()}
 if(o.coat){P([-86,-520+b,'c',-150,-400,-206,-300,-206,-70,'q',0,-40,206,-70,'c',206,-300,150,-400,86,-520+b]);fs(shade('#d9a866',-520,-50),9);L([0,-470,0,-56],6);for(let i=0;i<4;i++)for(const q of[-34,34]){E(q,-400+i*84,11);fs('#7a4a30',5)}L([-186,-250,186,-250],30);L([-186,-250,186,-250],19,'#a9773c');P([-60,-520+b,-120,-590,0,-500,120,-590,60,-520+b,0,-440]);fs('#c08c4c',7)}
 else if(!o.nopearl){for(let i=0;i<9;i++){const a=i/8*PI;E(-cos(a)*84,-520+b+sin(a)*58,15);fs('#fff',5)}}
 const arm=(i,h)=>{const S=[i*96,-452+b],T0=h||[i*190,-230],m=[(S[0]+T0[0])/2+i*34,(S[1]+T0[1])/2+26],c=o.coat?'#d9a866':G1;limb(S,m,T0,27,SIL?'#000':c);if(o.coat){const a=atan2(T0[1]-m[1],T0[0]-m[0]);sv(T0[0]-cos(a)*16,T0[1]-sin(a)*16,a,1,()=>{RR(-12,-34,22,68,6);fs('#c08c4c',6)})}sv(T0[0],T0[1],0,1.5,()=>{E(0,0,21,20);fs(shade(G1,-20,20),5.5);for(const q of[-12,0,12])L([q,8,q,19],3.5)})};
 arm(-1,o.hl);if(!o.front)arm(1,o.hr);
 // head
 sv((o.hx||0),-650+b+(o.hy||0),o.hrot||0,1.62,()=>{for(const i of[-1,1]){P([i*40,-72,'c',i*44,-120,i*84,-130,i*86,-160,'c',i*112,-120,i*92,-82,i*70,-58]);fs(shade('#fff0c8',-160,-60),6);P([i*84,-26,'q',i*136,-64,i*150,-28,'q',i*140,14,i*84,14]);fs(shade(G1,-60,20),6);P([i*96,-16,'q',i*126,-38,i*134,-24,'q',i*126,-4,i*96,4]);fs(SP,0)}
  P([-100,-14,'c',-100,-90,-50,-104,0,-104,'c',50,-104,100,-90,100,-14,'c',100,60,60,96,0,96,'c',-60,96,-100,60,-100,-14]);fs(shade('#4fd0a4',-104,96));if(!SIL)for(const[a,c]of[[-70,-50],[72,-44],[0,-84]]){E(a,c,10,7);fs('#2fa07c',0)}
  E(0,44,76,44);fs(shade('#aeeccb',0,90),6);for(const i of[-1,1]){E(i*24,28,6,8);fs(INK,0)}if(!o.coat&&!SIL)for(const i of[-1,1]){E(i*72,30,15,10);fs('rgba(255,120,130,.5)',0)}
  if(o.glass!=null&&o.glass<1){for(const i of[-1,1])sv(i*35,-14+o.glass*190,o.glass*i*.6,1,()=>{E(0,0,30,24);fs('#2b2340',6);L([-14,-4,-2,-12],5,'rgba(255,255,255,.7)')});L([-8,-16+o.glass*190,8,-16+o.glass*190],6)}
  if(!o.coat||o.glass>=1||o.glass>.2)g.save(),g.translate(0,-12),g.scale(1.15,1.15),face({my:200,lash:1},{eyes:o.eyes||'big',look:o.look||0,seed:5},t),g.restore();
  const m=o.mouth||'smile';if(!SIL){if(m=='laugh'){P([-42,48,'q',0,60,42,48,'q',34,92,0,92,'q',-34,92,-42,48]);fs('#7c1330',6);for(const q of[-24,24]){P([q-7,52,q+7,52,q,66]);fs('#fff',3)}}else if(m=='o'){E(0,62,12,15);fs('#7c1330',5)}else if(m=='wob')L([-26,60,'q',-14,50,-4,60,'q',6,70,14,60,'q',22,50,30,58],6);else if(m=='flat')L([-20,60,20,60],6);else if(m=='frown')L([-28,66,'q',0,46,28,66],6);else{L([-30,54,'q',0,74,30,54],6)}}
  if(o.tache)sv(0,18,0,.8,()=>tache('#5d3526',1,6));
  if(o.tear)for(const i of[-1,1])for(const q of[0,.5]){const u=(t*1.3+q)%1;drop(i*(46+30*u),10+70*u,9,0)}
  if(o.hat!==0)sv(0,-76-(o.haty||0),(o.hatr||0)-.05,1,()=>{P([-62,0,'c',-66,-70,-30,-80,0,-62,'c',30,-80,66,-70,62,0]);fs(shade('#8f50b8',-76,0),6.5);P([-64,-22,'q',0,-6,64,-22,62,0,-62,0]);fs('#ffcf4a',5);P([-112,0,'q',0,-28,112,0,'q',90,24,0,20,'q',-90,24,-112,0]);fs(shade('#8f50b8',-14,24),6.5);if(!o.coat){for(let i=0;i<5;i++){E(46+cos(i*1.257)*12,-26+sin(i*1.257)*12,10);fs('#ff8ab0',4)}E(46,-26,8);fs('#ffcf4a',3.5)}})});
 if(o.front)arm(1,o.hr)});
