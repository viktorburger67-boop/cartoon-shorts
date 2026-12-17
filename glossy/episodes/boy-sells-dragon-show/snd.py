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
# circus polka: tuba oom-pah, xylophone, steam calliope; F major, 2/4, 148 bpm
def tuba(f,d=.28):
    t=tt(d);return sum(np.sin(2*np.pi*f*k*t)*a for k,a in((1,1),(2,.55),(3,.3),(4,.12)))*np.minimum(1,t/.015)*np.exp(-t*6)
def xylo(f,d=.3):
    t=tt(d);return (np.sin(2*np.pi*f*t)*np.exp(-t*13)+.35*np.sin(2*np.pi*f*3.9*t)*np.exp(-t*28))+.12*noise(d,1500,6000)*np.exp(-t*90)
def calli(f,d):
    t=tt(d);v=1+.004*np.sin(2*np.pi*6.5*t);e=np.minimum(1,t/.02)*np.minimum(1,np.maximum(0,d-t)/.04);return (np.sin(2*np.pi*f*t*v)+.35*np.sin(6*np.pi*f*t*v)+.08*noise(d,f,f*3))*e*.6
q=60/148/2;bar=8*q
ch=[(41,57,60,65),(41,57,60,65),(48,58,60,64),(48,58,60,64),(46,58,62,65),(41,57,60,65),(43,59,62,65),(48,58,60,64)]
mel=[[72,69,72,77,0,76,77,0],[81,77,72,77,0,0,72,73],[74,70,74,79,0,78,79,0],[82,79,76,72,0,0,0,0],[74,77,82,0,81,82,79,0],[77,72,69,72,77,0,0,0],[79,78,79,83,0,81,79,0],[77,76,74,72,0,74,76,0]]
I=lambda n:S[n-1]
GL1=I(13)-.1+.62;GL2=I(13)-.1+1.28;ROAR=I(16)-.08;RK=I(20)-.08+.2;LAND=I(23)+.82;UP=I(27)-.1+1.0;REV=I(29)-.1+.32;GOLD=I(35)-.1+.42
stop=[(I(3)-.3,I(4)-.1),(ROAR-.35,I(18)-.1),(I(19)-.1,I(21)-.1),(28.2+.9,LAND+.5),(I(24)-.1,UP+.1),(REV-.45,REV+.3),(I(33)-.1,I(34)+.1)]
quiet=lambda t:any(a<=t<b for a,b in stop)
b=0;t0=0
while t0<D:
    c=ch[b%8];soft=I(30)-.1<=t0<I(34)-.2
    for k in range(8):
        t=t0+k*q
        if t>=D or quiet(t):continue
        if not soft:
            if k in(0,4):put(M,t,tuba(hz(c[0] if k==0 else c[0]-5)),.5);put(M,t,thud(62,.16),.22)
            if k in(2,6):
                for n in c[1:]:put(M,t,calli(hz(n),.09),.13)
                put(M,t,noise(.06,2500,9000)*np.exp(-tt(.06)*60),.16)
        elif k%4==0:put(M,t,pluck(hz(c[0]+12),.9,.4),.3);put(M,t+q*2,pluck(hz(c[2]+12),.7,.4),.16)
        n=mel[b%8][k]
        if n and not soft:put(M,t,xylo(hz(n+12)),.34);put(M,t,calli(hz(n),q*1.5),.16)
        if n and soft and k%2==0:put(M,t,ting(hz(n),1.1),.16)
    t0+=bar;b+=1
M=sosfilt(sf(2,80,'high'),M)
moo=lambda d,a=120,b2=92:(lambda t,f:sum(np.sin(2*np.pi*np.cumsum(f)*k/R)/k**.8 for k in range(1,7))*np.sin(np.pi*np.minimum(1,t/d))**.6*.4)(tt(d),np.linspace(a,b2,int(d*R))*(1+.012*np.sin(2*np.pi*6*tt(d))))
# crate jumps
for a0,a1 in((0,I(2)-.15),(I(38)-.1,D-.1)):
    t=a0+(.1 if a0==0 else .1)
    while t<a1:put(X,t,thud(95,.25),1.1);put(X,t,clang(340,.2),.25);put(X,t+.16,pop(300,.1),.4);t+=.33
put(X,.0,whoosh(.3,500,4000),.8);put(X,.45,moo(.5,150,110),.35)
for k in range(12):put(X,k*.17,noise(.1,900,4000)*np.exp(-tt(.1)*25),.13)
put(X,I(2)-.1,whoosh(.2,1200,6000),.6);put(X,I(2)+.1,slide(700,420,.3),.25)
put(X,I(3)-.06,whoosh(.2,200,2000),.8);put(X,I(3)+.09,thud(52,.6),1.8);put(X,I(3)+.09,noise(.4,200,3000)*np.exp(-tt(.4)*9),.9);put(X,I(3)+.3,moo(.75),1.0)
for k in range(5):put(X,I(4)-.1+k*.11,thud(120,.12),.6)
put(X,I(4)+.32,slide(1200,500,.22),.3)
for k in range(9):put(X,I(4)+.35+k*.07,clang(1900+300*(k%2),.1),.28)
put(X,I(5)+.12,pop(),.9);put(X,I(5)+.2,ting(1568),.35);put(X,I(5)+.8,pop(700),.4)
put(X,I(6)-.06,pop(380),.8)
for k in range(4):put(X,I(6)+.1+k*.42,pop(460+110*k),1);put(X,I(6)+.1+k*.42-.14,noise(.14,2500,7000)*np.sin(np.pi*tt(.14)/.14),.4)
put(X,I(8)-.06,pop(380),.8)
for k in range(22):put(X,I(8)+k*.083,clang(1500+137*((k*7)%9),.16),.28)
for k in range(8):put(X,I(8)+k*.2,thud(100,.14),.5)
tr=lambda m,d:accord(hz(m),d)+.8*accord(hz(m+4),d)+.7*accord(hz(m+7),d)
for dt,m,d in((0,65,.14),(.18,65,.14),(.34,65,.14),(.5,72,.5)):put(X,I(10)+dt,tr(m,d),.55)
for k in range(9):put(X,I(11)+.1+k*.16,thud(80,.15),.5)
for k in range(9):put(X,I(12)-.08+k*.334/2*1,thud(58,.22),1.0 if k%2==0 else .6)
for h in(GL1,GL2):put(X,h-.2,whoosh(.22,400,3500),.9);put(X,h,splash(.45),.8);put(X,h,thud(105,.3),1.4);put(X,h+.04,boing(.35),.3)
put(X,GL1+.1,moo(.35,170,150),.4)
for k in range(7):put(X,I(14)-.05+k*.155,noise(.08,700,3800)*np.exp(-tt(.08)*28),1.1);put(X,I(14)-.02+k*.155,pop(260,.06),.4)
put(X,I(14)+.95,accord(hz(40),.5)*(1+.7*np.sin(2*np.pi*23*tt(.5))),1.0);put(X,I(14)+.95,pop(180,.2),.8)
put(X,I(15)-.1,whoosh(.35,200,1800),.6);put(X,I(15)+.2,ting(1175,.5),.25)
rd=I(18)-ROAR-.35;rt=tt(rd);roar=(sum(np.sin(2*np.pi*np.cumsum(88*k*(1+.12*np.sin(2*np.pi*27*rt)+.25*np.exp(-rt*2)))/R)/k**.6 for k in range(1,8))*.35+noise(rd,120,1700)*(1+.6*np.sin(2*np.pi*31*rt)))*np.minimum(1,rt/.04)*np.minimum(1,(rd-rt)/.5)
put(X,ROAR,roar,1.25);put(X,ROAR,thud(45,.9),1.4);put(X,I(17)-.1,whoosh(1.5,250,2600),1.2)
for k in range(5):put(X,I(17)+.1+k*.25,pop(500+90*k,.08),.35)
for i in range(9):f=I(18)-.1+.12+i*.135;put(X,f+.24,thud(112-5*i,.22),1.05);put(X,f+.26,pop(360+50*i,.06),.45)
put(X,I(18)+1.28,ting(1318,.5),.4)
put(X,I(19)-.06,thud(48,.8),1.5);put(X,I(19)+.35,ting(1760,1),.6);put(X,I(19)+.42,ting(2349,.9),.35)
put(X,RK-.15,whoosh(.18,400,3000),.8);put(X,RK,clang(330,.6),1.0);put(X,RK,thud(75,.35),1.4);put(X,RK+.45,noise(.45,1500,8000)*np.linspace(.2,1,int(.45*R)),.5)
fl=28.2+.8-(I(21)-.06);put(X,I(21)-.06,noise(fl,90,1500)*np.minimum(1,tt(fl)/.06)*(.75+.25*np.sin(2*np.pi*19*tt(fl))),1.35);put(X,I(21)-.06,thud(42,1),1.7);put(X,I(21)-.02,slide(260,1500,1.0),.35)
for k in range(4):put(X,28.2+k*.25,clang(1250,.12),.5)
for k in range(3):put(X,28.98+k*.1,pop(220-30*k,.1),.9)
put(X,29.12,moo(.4,200,150),.5);put(X,29.15,slide(1600,260,LAND-29.2),.42)
put(X,LAND-.3,whoosh(.32,300,3000),1.0);put(X,LAND,splash(1.3),1.9);put(X,LAND,thud(46,.9),1.9);put(X,LAND+.12,boing(),.4);put(X,LAND+.5,moo(.45,130,105),.4)
put(X,I(24)-.08,thud(60,.5),1.2);put(X,I(24),accord(hz(41),.9)+accord(hz(47),.9),.35);put(X,I(24)+.1,noise(.9,2500,8000)*np.sin(np.pi*tt(.9)/.9),.35)
put(X,I(25)-.1,slide(420,240,.5),.35);put(X,I(25)+.9,slide(300,180,.3),.2)
for k in range(5):put(X,I(26)-.05+k*.22,noise(.09,1800,5000)*np.sin(np.pi*tt(.09)/.09),.25)
put(X,I(26)+.45,pop(240,.08),.4)
put(X,I(27)-.1,whoosh(.95,150,1200),.9);put(X,UP,slide(160,420,.5),.5);put(X,UP,noise(.35,200,900)*np.sin(np.pi*tt(.35)/.35),.9);put(X,UP+.45,thud(60,.4),1.2)
for k in range(3):put(X,I(28)-.08+k*.32,whoosh(.28,200,1500),.9)
put(X,I(28)+.1,pop(),.5)
put(X,REV-.28,whoosh(.3,300,3000),1.0);put(X,REV,thud(50,.8),1.8);put(X,REV,clang(260,1.0),.5);put(X,REV+.02,noise(.5,600,6000)*np.exp(-tt(.5)*6),.8)
for k,m in enumerate((77,81,84,89)):put(X,REV+.08+k*.08,ting(hz(m),.9),.45)
put(X,REV+.3,noise(.45,200,2600)*np.sin(np.pi*tt(.45)/.45),1.0)
for k in range(14):put(X,I(30)-.05+k*.105,pop(700+12*k,.04),.3)
put(X,41.5,whoosh(.4,200,1400),.5);put(X,41.9,ting(880,1.2),.35);put(X,42.4,ting(784,1.2),.3)
put(X,I(32)-.05,whoosh(.3,300,2200),.6);put(X,I(32)+.45,ting(1568,1),.45);put(X,I(32)+.55,ting(2093,1),.3)
for k in range(5):put(X,I(33)+.0+k*.2,noise(.07,700,3000)*np.exp(-tt(.07)*30),.5)
put(X,I(33)+.72,pop(300,.08),.5)
put(X,I(34)+.05,whoosh(.35,200,2000),.9);put(X,I(34)+.28,thud(85,.35),1.2);put(X,I(34)+.3,boing(),.35);put(X,I(34)+.4,moo(.4,190,170),.45)
for k in range(6):put(X,I(34)+.2+k*.2,ting(hz(77+[0,4,7,12,7,16][k]),.6),.2)
put(X,GOLD-.38,slide(1500,500,.36),.3);put(X,GOLD,thud(46,.9),1.8);put(X,GOLD,noise(.8,250,5000)*np.exp(-tt(.8)*5),.8)
for k in range(20):put(X,GOLD+k*.05,clang(1400+151*((k*7)%9),.2),.32)
for k in range(5):put(X,I(36)-.08+k*.2,noise(.1,1200,5000)*np.exp(-tt(.1)*26),.8);put(X,I(36)-.08+k*.2,pop(420+60*k,.06),.4)
put(X,I(37)-.02,ting(1760,1),.5);put(X,I(37)+.15,moo(.4,140,110),.4);put(X,D-.5,whoosh(.45,500,4000),.8)
X=X+noise(D,400,1800)*.005*(1+np.sin(2*np.pi*tt(D)*.3))
v=wavfile.read('vo_t.wav')[1]/32768.;v=np.pad(v,(0,max(0,N-len(v))))[:N]
def g(x):
    e=np.sqrt(np.convolve(x*x,np.ones(4800)/4800,'same'));return np.sqrt((e[e>e.max()*.05]**2).mean())
L=g(v);M*=L*.24/g(M);X*=L*.8/g(X);X=np.tanh(X/(.9*abs(v).max()))*.9*abs(v).max()
wavfile.write('mix.wav',R,(np.clip((v+M+X)*.9/abs(v+M+X).max(),-1,1)*32767).astype(np.int16))
