"""python3 snd.py : music + sound effects -> mix.wav. Keep the synth functions; change kit, key, tempo, melody, stops and the cue list for every episode."""
import numpy as np,json
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
R=48000;T=json.load(open('tl.json'));S=[s[0] for s in T['S']];E=[s[1] for s in T['S']];D=T['D'];N=int(D*R);rng=np.random.RandomState(3)
sf=lambda o,f,b:butter(o,f,b,fs=R,output='sos')
M=np.zeros(N);X=np.zeros(N)
def put(B,t,x,g=1.):
    i=int(t*R)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];B[i:i+len(x)]+=x*g
tt=lambda d:np.arange(int(d*R))/R
def noise(d,lo,hi):return sosfilt(sf(2,[lo,hi],'band'),rng.randn(int(d*R)))
def whoosh(d=.45,lo=300,hi=3000):
    t=tt(d);return noise(d,lo,hi)*np.sin(np.pi*t/d)**2*1.6
def splash(d=1.1):
    t=tt(d);return (noise(d,250,7000)*np.exp(-t*4.2)+.9*noise(d,90,500)*np.exp(-t*6))*(1-np.exp(-t*90))*1.3
def thud(f=70,d=.5):
    t=tt(d);return np.sin(2*np.pi*(f*t+f*.35*(1-np.exp(-t*22))/22*8))*np.exp(-t*9)+.5*noise(d,80,900)*np.exp(-t*38)
def clang(f=520,d=.7):
    t=tt(d);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(6+3*i))/(1+i) for i,k in enumerate((1,2.76,5.4,8.9)))*.6+.4*noise(d,1500,8000)*np.exp(-t*60)
def ting(f=1568,d=.9):
    t=tt(d);return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.5*t)+.3*np.sin(2*np.pi*f*2.01*t))*np.exp(-t*5)*.5
def pop(f=420,d=.14):
    t=tt(d);return np.sin(2*np.pi*(f*t+f*3*t*t))*np.exp(-t*26)
def boing(d=.5):
    t=tt(d);return np.sin(2*np.pi*(180*t+40*np.sin(t*55)/9+120*t*t))*np.exp(-t*6)
def slide(a,b,d):
    t=tt(d);f=a*(b/a)**(t/d);return np.sin(2*np.pi*np.cumsum(f)/R)*np.sin(np.pi*np.minimum(1,t/d))**.5*.6
def pluck(f,d=.5,br=.5):
    t=tt(d);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(5+2.4*k))*br**(k-1) for k in range(1,7))
def accord(f,d):
    t=tt(d);v=1+.0035*np.sin(2*np.pi*5.5*t);e=np.minimum(1,t/.03)*np.minimum(1,(d-t)/.06)
    return sum(np.sin(2*np.pi*f*k*t*v+k)*(.75 if k%2 else .45)/k for k in range(1,9))*e*.5
hz=lambda m:440*2**((m-69)/12)
# Roman market dance: harp, pan pipes, castanets and a frame drum; E dorian, 4/4, 122 bpm
def harp(f,d=.8):
    return pluck(f,d,.34)+.25*pluck(f*2.002,d,.3)
def pan(f,d):
    t=tt(d);v=1+.004*np.sin(2*np.pi*5.6*t)*np.minimum(1,t/.12);e=np.minimum(1,t/.03)*np.minimum(1,np.maximum(0,d-t)/.05)
    return (np.sin(2*np.pi*f*t*v)+.18*np.sin(6*np.pi*f*t*v)+.22*noise(d,f*.95,f*1.9)*np.exp(-t*7)+.06*noise(d,f*1.5,f*4))*e*.85
def cast(g0=1):
    t=tt(.07);return (np.sin(2*np.pi*1900*t)+.6*np.sin(2*np.pi*2650*t)+.4*noise(.07,1800,7000))*np.exp(-t*85)*g0
def fdrum(f=82,d=.3):
    t=tt(d);return np.sin(2*np.pi*(f*t+9*(1-np.exp(-t*25))/25*5))*np.exp(-t*10)+.16*noise(d,300,1800)*np.exp(-t*45)
q=60/122/2;bar=8*q
ch=[(40,52,55,59),(40,52,55,59),(45,52,57,61),(45,52,57,61),(43,50,55,59),(38,50,54,57),(40,52,55,59),(47,54,57,59)]
mel=[[76,0,79,78,76,0,71,0],[74,76,0,79,83,0,0,0],[81,0,85,83,81,0,76,0],[78,79,81,0,76,0,0,0],[83,0,86,83,79,0,74,76],[78,0,81,78,74,0,73,74],[76,0,71,74,76,0,79,0],[78,76,75,0,71,0,74,75]]
I=lambda n:S[n-1]
HIT=.33;H2=I(2)-.1+.2;TR=I(6)-.1+.85+.35;SL=I(12)-.1+.28;H3=I(18)-.1+.55;LJ=I(24)+.35;FZ=I(26)-.1;ST=I(28)-.06+1.15;WR=I(22)-.1+.62;LD=I(17)-.1
stop=[(H2-.3,I(3)-.1),(TR-.2,TR+.45),(I(8)-.1,I(10)-.15),(SL-.2,I(14)-.1),(H3-.35,I(19)-.1),(LJ-.2,LJ+.5),(ST-.15,I(29)-.1),(D-.35,D)]
quiet=lambda t:any(a<=t<b for a,b in stop)
b=0;t0=0
while t0<D:
    c=ch[b%8];soft=I(22)-.1<=t0<I(28)+.5
    for k in range(8):
        t=t0+k*q
        if t>=D or quiet(t):continue
        if k in(0,4):put(M,t,harp(hz(c[0]),.9),.5)
        if not soft:
            if k in(0,3,6):put(M,t,fdrum(82 if k!=3 else 110),.4)
            if k in(2,4,5,7):put(M,t,cast(),.15)
        put(M,t,harp(hz(c[1+[0,1,2,1,0,2,1,2][k]]+12),.4),.15)
        n=mel[b%8][k]
        if n and not soft:put(M,t,pan(hz(n),q*1.8),.26)
        if n and soft and k%2==0:put(M,t,harp(hz(n+12),1.0),.24)
    t0+=bar;b+=1
M=sosfilt(sf(2,75,'high'),M)
rumble=lambda d:noise(d,60,420)*np.sin(np.pi*np.minimum(1,tt(d)/d))**.5
def crk(d):
    o=np.zeros(int((d+.07)*R))
    for i in range(7):
        z=noise(.05,700,5000)*np.exp(-tt(.05)*60);k=int(i*d/7*R);o[k:k+len(z)]+=z
    return o
def heal(t0,d,g0=1):
    put(X,t0,slide(500,1500,d),.26*g0)
    for k in range(int(d/.09)):put(X,t0+k*.09,ting(1300+110*k,.3),.16*g0)
    put(X,t0+d,ting(2349,1),.5*g0)
put(X,HIT-.3,whoosh(.33,300,3500),1.1);put(X,HIT,thud(60,.6),1.8);put(X,HIT,clang(240,.9),.7);put(X,HIT+.02,crk(.3),1.2);put(X,HIT+.15,slide(700,380,.3),.22)
heal(HIT+.5,.6,.9);put(X,HIT+1.15,pop(520),.5)
put(X,H2-.28,rumble(.3),1.1);put(X,H2,thud(42,.9),2);put(X,H2,clang(170,1.1),.9);put(X,H2+.02,crk(.35),1.5);put(X,H2+.12,boing(),.3)
put(X,I(3)-.1,whoosh(.3,300,1800),.6);put(X,I(3)-.05,noise(1.0,1800,8000)*np.minimum(1,tt(1.0)/.1)*np.minimum(1,(1.0-tt(1.0))/.15),.45)
for k in range(8):put(X,I(3)+k*.11,pop(700+90*(k*3%5),.05),.3)
heal(I(4)+.05,.95);put(X,I(4)+1.1,pop(300,.2),.6);put(X,I(4)+1.2,slide(600,900,.25),.25)
put(X,I(5)-.05,noise(.45,900,5000)*np.sin(np.pi*tt(.45)/.45),.7);put(X,I(5)+.35,thud(95,.25),.8)
for k in range(3):put(X,I(5)-.1+.35+k*.3,pop(440+120*k),.8)
for k in range(8):put(X,I(6)-.05+k*.11,noise(.05,900,3000)*np.exp(-tt(.05)*50),.45)
put(X,TR-.35,slide(1100,320,.35),.35);put(X,TR,thud(55,.6),1.7);put(X,TR,clang(420,.7),.7);put(X,TR+.05,splash(.6),.5);put(X,TR+.12,boing(),.4);put(X,TR+.15,pop(),.7)
for k in range(4):put(X,TR+.35+k*.15,ting(2100+150*k,.25),.13)
for k in range(5):put(X,I(7)-.05+k*.26,splash(.35),.35);put(X,I(7)+.05+k*.26,pop(210+30*(k%3),.12),.7)
for k in range(6):put(X,10.95+.08+k*.13,pop(480+70*k),.8);put(X,10.95+.08+k*.13,ting(1200+120*k,.2),.15)
for k in range(5):put(X,I(8)-.08+k*.35,thud(52,.35),1.4)
put(X,I(8)+.1,noise(1.1,2500,8000)*np.sin(np.pi*tt(1.1)/1.1),.35)
put(X,I(9),accord(hz(40),.5)+accord(hz(46),.5),.4);put(X,I(9),whoosh(1.0,300,2500),1.0);put(X,I(9)+.65,thud(80,.3),1)
put(X,I(10)-.1,whoosh(.3,1200,6000),.6)
for k in range(3):put(X,I(10)-.1+.5+k*.09,accord(hz(45),.16),.35)
for k in range(5):put(X,I(10)+.1+k*.32,pop(340,.06),.35)
put(X,SL-.25,whoosh(.26,300,3000),1);put(X,SL,thud(50,.7),1.9);put(X,SL,clang(250,.5),.5);put(X,SL+.2,slide(300,700,.18),.2)
put(X,I(13)-.05,crk(.5),1.0);put(X,I(13)+.12,slide(500,300,.3),.25)
for k in range(3):put(X,I(13)+.25+k*.15,pop(900,.04),.3)
cd=I(15)-.12-(I(14)-.1);put(X,I(14)+.3,rumble(cd-.3),1.5)
for k in range(11):put(X,I(14)+.45+k*.24,thud(62+9*(k*5%7),.28),.95);put(X,I(14)+.5+k*.24,crk(.14),.7)
put(X,I(14)+.4,slide(900,500,.35),.22)
for k in range(13):put(X,I(15)+.1+k*.22,ting(700+60*k,.2),.22)
put(X,I(15)-.12+1.35,noise(.35,200,7000)*np.exp(-tt(.35)*9),1.2);put(X,I(15)-.12+1.36,thud(48,.8),1.5)
for k in range(4):put(X,I(15)-.12+.88*k,whoosh(.35,300,2000),.6)
put(X,I(15)+3.05,ting(1568,1),.5);put(X,I(15)+3.15,ting(1975,1),.35);put(X,I(15)+2.7,clang(2400,.08),.5)
for k in range(5):put(X,I(16)-.05+k*.36,splash(.3),.3)
for k in range(8):put(X,LD+.15+k*.08,pop(260+40*k,.09),.6);put(X,LD+.2+k*.08,splash(.25),.25)
put(X,H3-.3,whoosh(.33,300,3500),1.1);put(X,H3,thud(48,.8),1.9);put(X,H3,clang(260,1),.8);put(X,H3+.02,crk(.35),1.3)
wd=I(20)-.1-(I(19)-.06);put(X,I(19)-.06,noise(wd,500,4500)*(.7+.3*np.sin(2*np.pi*11*tt(wd)))*np.minimum(1,tt(wd)/.05),.75)
for k in range(6):put(X,I(19)+k*.2,pop(520+130*(k*3%4),.07),.45)
for k in range(14):put(X,I(20)-.1+k*.06,noise(.05,1500,7000)*np.exp(-tt(.05)*45),.7);put(X,I(20)-.1+k*.06,pop(380+25*k,.04),.3)
put(X,I(21)-.08,slide(900,300,.3),.3);put(X,I(21)+.22,pop(260,.16),.9);put(X,I(21)+.35,ting(1318),.5);put(X,I(21)+.45,ting(1760),.45);put(X,I(21)+.55,ting(2349),.4)
put(X,I(22)-.08,pop(),.7);put(X,WR,accord(hz(43),.3)+accord(hz(49),.3),.5);put(X,WR+.02,thud(90,.25),.9);put(X,WR+.32,ting(1568),.6);put(X,WR+.42,ting(2093),.5)
put(X,I(23)-.05,crk(.8),1.0);put(X,I(23)-.05,rumble(.9),.7);put(X,I(24)-.1,crk(.5),1.1);put(X,LJ-.02,thud(55,.6),1.6);put(X,LJ,crk(.3),1.6);put(X,LJ+.12,pop(),.7)
put(X,I(25)-.1,noise(.95,350,3000)*np.sin(np.pi*tt(.95)/.95),.8)
for k in range(7):put(X,I(25)+k*.12,pop(420+90*(k*3%5),.07),.45)
fd=I(27)-.04-FZ;put(X,FZ+.1,noise(fd,4500,11000)*np.minimum(1,tt(fd)/.1)*np.minimum(1,(fd-tt(fd))/.3),.4)
for k in range(14):put(X,FZ+.1+k*.075,pop(900+140*(k*5%7),.04),.3)
put(X,I(27)-.04,noise(1.5,250,1800)*np.sin(np.pi*tt(1.5)/1.5),.6)
for k in range(5):put(X,I(27)+.1+k*.28,slide(420+60*k,640+60*k,.2),.2)
for k in range(13):put(X,I(28)-.02+k*.085,clang(1900+190*(k*3%7),.14),.26);put(X,I(28)+k*.085,ting(1500+60*k,.2),.12)
put(X,ST,thud(60,.5),1.6);put(X,ST,clang(520,.9),.6);put(X,ST+.08,ting(1760,1.1),.55);put(X,ST+.16,ting(2637,1),.35)
put(X,I(29)-.05,whoosh(.3,300,2000),.5);put(X,I(29)+.4,ting(1568,1),.5);put(X,I(29)+.5,ting(1975,1),.4);put(X,I(29)+.52,slide(600,1000,.3),.25)
for k in range(4):put(X,I(30)-.05+k*.1,pop(500+80*k,.08),.6)
for k in range(3):put(X,I(30)+.32+k*.14,pop(230+50*k,.12),.8)
put(X,I(30)+.75,ting(1318,.8),.4);put(X,I(30)+.85,ting(1760,.8),.35)
tr=lambda m,d:accord(hz(m),d)+.8*accord(hz(m+4),d)+.7*accord(hz(m+7),d)
for dt,m,d in((0,64,.14),(.17,64,.14),(.34,71,.6)):put(X,I(31)+dt,tr(m,d),.5)
put(X,I(31)-.02,pop(),.8);put(X,I(32)+.04,pop(),.8);put(X,I(32)-.02,splash(.9),1.2);put(X,I(32)+.0,thud(70,.4),1.2)
for k in range(5):put(X,I(32)+.35+k*.25,splash(.3),.4);put(X,I(32)+.3+k*.25,pop(240+60*(k%3),.1),.6)
put(X,I(32)+.5,boing(),.35);put(X,I(33)-.08,whoosh(.4,300,2500),.6);put(X,D-.35,whoosh(.34,300,3500),.9)
X=X+noise(D,400,1800)*.005*(1+np.sin(2*np.pi*tt(D)*.3))
v=wavfile.read('vo_t.wav')[1]/32768.;v=np.pad(v,(0,max(0,N-len(v))))[:N]
def g(x):
    e=np.sqrt(np.convolve(x*x,np.ones(4800)/4800,'same'));return np.sqrt((e[e>e.max()*.05]**2).mean())
L=g(v);M*=L*.24/g(M);X*=L*.8/g(X);X=np.tanh(X/(.9*abs(v).max()))*.9*abs(v).max()
wavfile.write('mix.wav',R,(np.clip((v+M+X)*.9/abs(v+M+X).max(),-1,1)*32767).astype(np.int16))
