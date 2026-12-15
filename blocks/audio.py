"""python3 audio.py <story-slug> <workdir>  -> <workdir>/final.wav
Original music + effects, described by stories/<slug>.audio.json. Every video must use a different kit/bpm/key/seed (see README)."""
import sys,json,subprocess,os
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,lfilter
slug,d=sys.argv[1],sys.argv[2].rstrip('/');here=os.path.dirname(os.path.abspath(__file__))
cfg=json.load(open(f"{here}/stories/{slug}.audio.json"));W=json.load(open(d+'/words.json'));w=lambda i:W[i]['s']
info=json.loads([l for l in subprocess.run(["node",here+"/render.mjs",slug,d,"info"],capture_output=True,text=True).stdout.splitlines() if l.startswith('{')][-1])
sr=48000;END=info['N']/30;N=int(END*sr);mc=cfg['music'];rng=np.random.default_rng(mc.get('seed',1));mus=np.zeros(N+sr*4);fx=np.zeros(N+sr*4)
def put(b,x,t,g=1.):
    i=int(t*sr)
    if i<0:x=x[-i:];i=0
    n=min(len(x),len(b)-i)
    if n>0:b[i:i+n]+=x[:n]*g
tt=lambda s:np.arange(int(s*sr))/sr
hz=lambda m:440*2**((m-69)/12)
def lp(x,f):b,a=butter(2,f/(sr/2));return lfilter(b,a,x)
def hp(x,f):b,a=butter(2,f/(sr/2),'high');return lfilter(b,a,x)
env=lambda t,a,s:np.minimum(t/a,1)*np.exp(-t/s)
fade=lambda t,d:np.minimum(1,np.maximum(0,(d-t)/.03))
pi2=2*np.pi
def harm(f,t,amps,dec=0):return sum(a*np.sin(pi2*f*(k+1)*t)*np.exp(-t*(k+1)*dec) for k,a in enumerate(amps))
# ---- instruments
def marimba(m,d=.5):t=tt(d);f=hz(m);return (np.sin(pi2*f*t)+.35*np.sin(pi2*4*f*t)*np.exp(-t/.05))*env(t,.002,.16)
def ukulele(m,d=.6):t=tt(d);return harm(hz(m),t,[1,.6,.35,.2,.12,.08],3)*env(t,.002,.22)
def chip(m,d=.22):t=tt(d);return .5*np.sign(np.sin(pi2*hz(m)*t))*env(t,.002,.12)*fade(t,d)
def epiano(m,d=.9):t=tt(d);f=hz(m);return np.sin(pi2*f*t+1.6*np.exp(-t/.25)*np.sin(pi2*f*t))*env(t,.004,.4)
def brass(m,d=.35):t=tt(d);x=harm(hz(m),t,[1,.8,.6,.45,.3,.2,.12]);return lp(x,2600)*np.minimum(1,t/.025)*np.exp(-t/.3)*fade(t,d)*.6
def strings(m,d=.28):t=tt(d);x=sum(harm(hz(m)*q,t,[1,.5,.33,.25,.2,.16]) for q in(.997,1.003));return lp(x,3200)*np.minimum(1,t/.02)*np.exp(-t/.2)*fade(t,d)*.4
def musicbox(m,d=1.5):t=tt(d);f=hz(m+12);return (np.sin(pi2*f*t)+.4*np.sin(pi2*3.01*f*t)*np.exp(-t/.12))*env(t,.002,.45)
def whistle(m,d=.4):t=tt(d);f=hz(m+12)*(1+.008*np.sin(pi2*5.5*t));return np.sin(np.cumsum(f)/sr*pi2)*np.minimum(1,t/.04)*fade(t,d)*np.exp(-t/.5)*.6
def guitar(m,d=.5):t=tt(d);return np.tanh(3*harm(hz(m),t,[1,.7,.5,.35,.2],2))*env(t,.003,.3)*.5
def synth(m,d=.35):t=tt(d);f=hz(m);x=sum(2*np.mod(f*q*t,1)-1 for q in(.995,1.005));return lp(x,1800)*env(t,.004,.2)*fade(t,d)*.5
LEAD=dict(marimba=marimba,ukulele=ukulele,chip=chip,epiano=epiano,brass=brass,strings=strings,musicbox=musicbox,whistle=whistle,guitar=guitar,synth=synth)
def bass_(m,d=.4):t=tt(d);f=hz(m);return np.tanh(1.6*(np.sin(pi2*f*t)+.4*np.sin(2*pi2*f*t)))*env(t,.004,.22)*fade(t,d)
def tuba(m,d=.4):t=tt(d);return lp(harm(hz(m),t,[1,.6,.4,.2]),700)*np.minimum(1,t/.02)*np.exp(-t/.25)*fade(t,d)
def pad(ms,d):
    t=tt(d);x=sum(np.sin(pi2*hz(m)*k*t*(1+q))/k**1.6 for m in ms for k in(1,2,3) for q in(-.002,.002));return x*np.minimum(1,t/.15)*np.minimum(1,(d-t)/.15)*.12
def kick():t=tt(.25);return np.sin(pi2*(48*t+9*(1-np.exp(-t*30))))*np.exp(-t/.09)
def hat(s=.015):t=tt(.08);return hp(rng.standard_normal(len(t)),7000)*np.exp(-t/s)
def snare():t=tt(.2);return hp(lp(rng.standard_normal(len(t)),6000),900)*np.exp(-t/.05)
def rim():t=tt(.05);return np.sin(pi2*1700*t)*np.exp(-t/.008)
def shaker():t=tt(.07);return hp(rng.standard_normal(len(t)),5000)*np.sin(np.pi*t/.07)
# ---- kits: lead sound, second sound, bass, drum patterns per 8 eighth-notes, swing
KITS={'toybox':('marimba','ukulele',bass_,'k...k...','..s...s.','hhhhhhhh',0),'island':('ukulele','whistle',bass_,'k..k..k.','....r...','ssssssss',.08),'arcade':('chip','synth',bass_,'k.k.k.k.','..s...s.','.h.h.h.h',0),
 'lofi':('epiano','musicbox',bass_,'k....k..','..s...s.','h.hhh.hh',.16),'funk':('guitar','brass',bass_,'k..k.k..','..s...s.','hhhhhhhh',.06),'circus':('brass','whistle',tuba,'k...k...','.s.s.s.s','........',0),
 'spy':('guitar','strings',bass_,'k.....k.','....r..r','h.h.h.h.',.1),'orchestra':('strings','musicbox',tuba,'k...k.k.','....s...','........',0),'space':('synth','musicbox',bass_,'k...k...','....s...','.h.h.h.h',0),'western':('whistle','guitar',tuba,'k...k...','..r...r.','s.sss.ss',.05)}
PROG={'happy':[[0,5,3,4],[0,3,4,0],[0,4,5,3],[3,4,0,5]],'wonder':[[0,2,3,4],[3,0,4,5]],'sad':[[5,3],[5,2,3,4]],'sneak':[[5,5,1,4]],'tense':[[5,3,1,4],[5,4,3,4]],'calm':[[0,3],[5,3]],'proud':[[0,4,3,4]]}
SC=[0,2,4,5,7,9,11];key=mc.get('key',60);beat=60/mc.get('bpm',120);lead,second,bs,kp,sp,hh,sw=KITS[mc['kit']];LI,SI=LEAD[lead],LEAD[second]
deg=lambda n:key+SC[n%7]+12*(n//7)
motif=[[int(rng.choice([0,2,4,2,4,7])) if rng.random()<.72 or s%4==0 else None for s in range(8)] for _ in range(2)]
def section(t0,t1,mood,g):
    if mood=='silence':return
    pr=PROG[mood];pr=pr[int(rng.integers(len(pr)))];k=0;t=t0;st=beat/2;full=mood in('happy','proud');soft=mood in('sad','calm','wonder')
    while t<t1-.06:
        r=pr[(k//8)%len(pr)];ch=[deg(r),deg(r+2),deg(r+4)];s=k%8;tm=t+(st*sw if s%2 else 0)
        if full:
            n=motif[(k//8)%2][s]
            if n is not None:put(mus,LI(deg(r+n)+12),tm,.34*g)
            if s%2:put(mus,SI(ch[1]),tm,.1*g);put(mus,SI(ch[2]),tm,.1*g)
            if s in(0,3,4,6):put(mus,bs(ch[0]-24),tm,(.5 if s==0 else .32)*g)
        elif mood=='tense':
            put(mus,bs(ch[0]-24+(1 if s==7 else 0),.2),tm,.42*g);put(mus,LI(ch[s%3]),tm,.2*g)
            if s==0:put(mus,pad(ch,min(st*8,t1-t)),t,.4*g)
        elif mood=='sneak':
            if s%2==0:put(mus,SI(ch[0]-12+[0,3,7,6][s//2]),tm,.4*g);put(mus,bs(ch[0]-24,.2),tm,.25*g)
            if s==7:put(mus,LI(ch[2]+12),tm,.2*g)
        elif soft:
            if s==0:put(mus,pad([x-(12 if mood=='calm' else 0) for x in ch],min(st*8,t1-t)),t,.5*g)
            if s%2==0 or (mood=='wonder'):put(mus,(SI if mood=='wonder' else LI)((ch+[ch[0]+12])[[0,2,1,3,2,1,0,2][s]]+(12 if mood=='wonder' else 0)),tm,.22*g)
        if full or mood=='tense':
            if kp[s]=='k':put(mus,kick(),tm,.6*g)
            if sp[s]=='s':put(mus,snare(),tm,.22*g)
            if sp[s]=='r':put(mus,rim(),tm,.3*g)
            if hh[s]=='h':put(mus,hat(),tm,.1*g)
            if hh[s]=='s':put(mus,shaker(),tm,.07*g)
        elif mood=='sneak' and s in(1,5):put(mus,hat(),tm,.12*g)
        k+=1;t+=st
se=mc['sections']
for i,(a,mood,*g) in enumerate(se):section(0 if i==0 else w(a)-.1,END-.2 if i==len(se)-1 else w(se[i+1][0])-.1,mood,g[0] if g else 1)
# ---- effects library
def sweep(f0,f1,d,q=.6):
    n=rng.standard_normal(int(d*sr));t=tt(d);o=np.zeros_like(n);y=z=0.;f=2*np.sin(np.pi*np.geomspace(f0,f1,len(n))/sr)
    for i in range(len(n)):y+=f[i]*z;h=n[i]-y-q*z;z+=f[i]*h;o[i]=z
    return o/np.abs(o).max()*np.sin(np.pi*t/d)**1.4
def glide(f0,f1,d,s=9.,wob=0):t=tt(d);f=f0*(f1/f0)**(t/d)*(1+wob*np.sin(pi2*22*t));return np.sin(pi2*np.cumsum(f)/sr)*np.exp(-t/s)*fade(t,d)*np.minimum(1,t/.004)
def thud():t=tt(.4);return np.sin(pi2*(42*t+7*(1-np.exp(-t*25))))*np.exp(-t/.12)+.35*lp(rng.standard_normal(len(t)),700)*np.exp(-t/.05)
def ding(m=88,d=1.):t=tt(d);f=hz(m);return (np.sin(pi2*f*t)+.5*np.sin(pi2*2.76*f*t)*np.exp(-t/.15))*env(t,.001,.3)
def bell():t=tt(2.2);return sum(a*np.sin(pi2*330*r*t)*np.exp(-t/s) for r,a,s in((.5,.5,1.2),(1,1,.9),(1.19,.5,.6),(2,.5,.5),(2.74,.3,.3)))*.5
def creak(d=.6):t=tt(d);f=95+60*t/d+12*np.sin(pi2*7*t);x=(np.mod(np.cumsum(f)/sr,1)<.08)*1.;x=hp(lp(x,2600),350);return x/np.abs(x).max()*np.sin(np.pi*t/d)**.6
def voices(d,f0,f1,n=9):
    t=tt(d);x=0
    for k in range(n):f=(f0+(f1-f0)*t/d)*(.8+.07*k)*(1+.02*np.sin(pi2*(5+k*.3)*t));x=x+2*np.mod(np.cumsum(f)/sr,1)-1
    b,a=butter(2,[500/(sr/2),1500/(sr/2)],'band');return lfilter(b,a,x)/n*np.sin(np.pi*t/d)**.5
def claps(d=1.3):
    x=np.zeros(int(d*sr))
    for _ in range(int(55*d)):put(x,snare(),rng.random()*(d-.2),.35)
    return x*np.minimum(1,(d-tt(d))/.4)
def coins(d=1.2):
    x=np.zeros(int((d+.4)*sr))
    for _ in range(40):put(x,ding(90+int(rng.integers(0,12)),.25),rng.random()*d,.4)
    return x
def wind(d=2.):return sweep(300,900,d,.5)
SFX=dict(whoosh=lambda:sweep(400,3500,.28),whoosh_big=lambda:sweep(2500,300,.45),pop=lambda:glide(500,1600,.09,.03)*1.,boing=lambda:glide(520,130,.35,.16,.12),boing_up=lambda:glide(160,620,.45,.25,.1),thud=thud,ding=ding,ding_low=lambda:ding(69,1.5),bell=bell,tick=lambda:rim(),creak=creak,
 gasp=lambda:voices(.5,300,520),crowd_angry=lambda:voices(1.5,180,165,11),cheer=lambda:np.pad(voices(1.3,330,380,12)*.8,(0,0))+claps(1.3),claps=claps,coins=coins,fall=lambda:glide(1100,300,.8),rise=lambda:glide(300,1100,.8),wind=wind,sting=lambda:pad([40,46,52,58],1.2)*np.exp(-tt(1.2)/.4)*2,twinkle=coins,buzz=lambda:np.sign(np.sin(pi2*110*tt(.35)))*.3*fade(tt(.35),.35),splash=lambda:lp(hp(rng.standard_normal(int(.7*sr)),500),5000)*np.exp(-tt(.7)/.18))
for s in info['shots'][1:]:put(fx,SFX['whoosh'](),s-.14,cfg.get('cut_whoosh',.16))
for name,i,off,g in cfg['sfx']:put(fx,SFX[name](),w(i)+off,g)
put(fx,SFX['ding_low'](),W[-1]['e']+.35,.3)
# ---- mix: music 13 dB under the voice, effects below the voice, -14.5 LUFS
_,v=wavfile.read(d+'/v2.wav');v=v.astype(float)/32768;vo=np.zeros(N);vo[:min(N,len(v))]=v[:N];mus=mus[:N];fx=fx[:N]
def rms(x):b=x[:len(x)//2400*2400].reshape(-1,2400);r=np.sqrt((b**2).mean(1));return np.sqrt((r[r>r.max()*.05]**2).mean())
V=rms(vo);y=mus.copy()
for dl,g in((.031,.22),(.047,.17),(.083,.1)):k=int(dl*sr);y[k:]+=mus[:-k]*g
mus=y*V*10**(mc.get('level',-13)/20)/rms(y);e=np.sqrt(lp(vo**2,4).clip(1e-12));duck=1-.35*np.clip(e/(V*.8),0,1);fx=np.tanh(fx*1.1);fx*=V*1.3/np.percentile(np.abs(fx),99.7);mus[-int(.5*sr):]*=np.linspace(1,0,int(.5*sr))
L=vo+mus*duck+fx;wavfile.write(d+'/mix.wav',sr,(L/np.abs(L).max()*.9*32767).astype(np.int16))
lo=lambda f:float([l for l in subprocess.run(["ffmpeg","-hide_banner","-i",f,"-af","loudnorm=print_format=summary","-f","null","-"],capture_output=True,text=True).stderr.splitlines() if 'Input Integrated' in l][0].split()[-2])
g=-14.5-lo(d+'/mix.wav')
for _ in range(3):
    subprocess.run(["ffmpeg","-v","error","-y","-i",d+"/mix.wav","-af",f"volume={g:.2f}dB,alimiter=limit=0.82:attack=3:release=60:level=0,aresample=48000",d+"/final.wav"],check=True);l=lo(d+'/final.wav')
    if abs(l+14.5)<.4:break
    g+=(-14.5-l)*1.2
print(f"length {END:.1f}s  loudness {l:.1f} LUFS  music {20*np.log10(rms(mus*duck)/V):.1f} dB vs voice  kit {mc['kit']}")
