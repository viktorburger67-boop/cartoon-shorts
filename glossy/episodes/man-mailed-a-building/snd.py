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
def piano(f,d=.5,g=1):
    return (pluck(f,d,.55)+.8*pluck(f*1.006,d,.5)+.35*pluck(f*.5,d,.3))*.6*g
def woodb(f=900,d=.09):
    t=tt(d);return np.sin(2*np.pi*f*t)*np.exp(-t*55)+.4*np.sin(2*np.pi*f*1.5*t)*np.exp(-t*70)
# honky-tonk rag: upright piano, wood block, brushes; B flat major, 112 bpm, syncopated sixteenths
q=60/112/4;bar=8*q;ch=[(46,53,58,62),(46,53,58,62),(39,55,58,63),(39,55,60,63),(48,55,58,64),(41,57,60,63),(46,53,58,62),(41,57,60,63)]
mel=[[70,0,74,77,0,74,77,0],[82,0,81,82,0,77,74,0],[75,0,79,82,0,79,82,0],[84,0,82,79,0,75,79,0],[76,0,79,82,0,79,84,0],[81,0,79,77,0,75,72,0],[74,77,0,82,0,77,74,70],[72,0,77,0,81,79,77,75]]
I=lambda n:S[n-1]
HITB=.36;P50=I(9)-.1+.55;GOV=I(21)-.12+1.12
stop=[(I(3)-.3,I(4)-.1),(I(8)+1.0,I(8)+1.5),(I(10)+.1,I(11)-.1),(I(12)-.25,I(13)-.05),(I(14)-.25,I(15)-.1),(33.02,I(19)-.1),(GOV-.25,I(22)-.1),(I(25)+1.7,I(26)+.0),(I(27)+1.0,I(28)-.05)]
quiet=lambda t:any(a<=t<b for a,b in stop)
b=0;t0=0
while t0<D:
    c=ch[b%8];think=I(26)-.1<=t0<I(28)-.1 or I(9)-.2<=t0<I(11)-.2
    for k in range(8):
        t=t0+k*q
        if t>=D or quiet(t):continue
        if k in(0,4):put(M,t,piano(hz(c[0]-(12 if k==4 else 0)+(12 if c[0]<41 else 0)),.45),.5);put(M,t,thud(64,.18),.28)
        if k in(2,6):
            for n in c[1:]:put(M,t,piano(hz(n),.22),.16)
            put(M,t,noise(.07,2500,9000)*np.exp(-tt(.07)*60),.16)
        if k in(3,6,7):put(M,t,woodb(820 if k!=6 else 1100),.14)
        n=mel[b%8][k]
        if n and not think:put(M,t,piano(hz(n),.42),.36);put(M,t,piano(hz(n+12),.3),.12)
        if n and think and k%2==0:put(M,t,piano(hz(n+12),.6),.22)
    t0+=bar;b+=1
M=sosfilt(sf(2,90,'high'),M)
put(X,HITB-.3,whoosh(.35,400,4000),1);put(X,HITB,thud(70,.5),1.5);put(X,HITB,noise(.3,200,3000)*np.exp(-tt(.3)*14),.8);put(X,HITB+.06,slide(380,220,.5),.3);put(X,1.2,ting(1568,.5),.3)
for k in range(5):put(X,.7+k*.3,noise(.08,300,1200)*np.exp(-tt(.08)*30),.4)
put(X,I(2),slide(300,460,.5),.35);put(X,I(3)-.05,thud(48,.9),1.8);put(X,I(3)-.04,noise(.9,250,5000)*np.exp(-tt(.9)*4.5),1.1)
for k in range(9):put(X,I(3)+.05+k*.085,clang(900+170*((k*5)%4),.12),.35);put(X,I(3)+.06+k*.085,thud(150+20*(k%3),.1),.5)
for k in range(14):put(X,I(4)-.08+1.35*(k/14)**.8,pop(420+45*k,.07),.4)
put(X,I(4)+1.25,ting(1760),.5);put(X,I(6),pop(),.9);put(X,I(6)+1.2,slide(700,260,.35),.35);put(X,I(6)+1.3,thud(90,.3),1);put(X,I(6)+1.32,noise(.35,300,2500)*np.exp(-tt(.35)*9),.7)
put(X,7.95,whoosh(.4,900,5000),.9)
for k in range(4):put(X,8.35+k*.3,ting(1175*[1,1.26,1.5,2][k],.6),.35)
put(X,I(7)-.02,pop(380),.8);put(X,I(7)+.3,pop(560),.8)
for k in range(9):put(X,I(7)+.3+k*.16,woodb(500+30*k),.4)
for k in range(8):put(X,11.9+k*.115,woodb(700 if k%2 else 560,.08),.55)
put(X,12.45,pop(),.8);put(X,12.95,whoosh(.5,1500,7000),.7);put(X,13.0,thud(60,.5),1.3);put(X,13.0,ting(880),.5)
for k in range(4):put(X,13.05+k*.14,ting(1568+200*k,.4),.4)
put(X,I(8)-.1,whoosh(.25,1200,6000),.6);put(X,I(8)+1.0,ting(1975,1),.7);put(X,I(8)+1.02,pop(700),.6)
put(X,I(9)-.02,pop(),.7);put(X,P50-.4,slide(1100,420,.38),.3);put(X,P50,thud(58,.6),1.6);put(X,P50+.03,boing(),.4);put(X,P50+.3,ting(1318),.5)
for k in range(7):put(X,I(10)-.1+(k+1)*.22,pop(440+70*k),.7)
for k in range(10):put(X,I(11)+.02+k*.155,clang(720+40*k,.14),.4);put(X,I(11)+.02+k*.155,thud(130+8*k,.14),.8)
for n,g0 in((12,1),(14,1.25)):
    h=I(n)+(.04 if n==12 else .03);put(X,h-.12,whoosh(.14,500,4000),.8*g0);put(X,h,thud(55,.7),1.9*g0);put(X,h,clang(230,.5),.7*g0);put(X,h+.22,slide(300,700,.18),.2)
for k in range(4):put(X,I(13)-.06+k*.12,thud(100+12*k,.18),.9)
for k in range(17):put(X,I(15)-.05+k*.105,thud(90+(k*37)%60,.16),.75)
put(X,I(15),slide(220,900,1.6),.25);put(X,27.35,thud(60,.4),.9);put(X,27.5,slide(700,320,1.0),.25)
for k in range(3):put(X,27.6+k*.42,noise(.2,200,900)*np.sin(np.pi*tt(.2)/.2),.8)
tw=lambda d:sum(accord(hz(m),d) for m in(70,73,77))*.6
put(X,I(16)-.1,tw(.28),.7);put(X,I(16)+.26,tw(.55),.8)
for k in range(9):put(X,I(16)-.1+k*.125,noise(.09,500,3500)*np.exp(-tt(.09)*32),.6)
put(X,I(17)-.1,noise(1.7,60,260)*(.6+.4*np.sin(2*np.pi*13*tt(1.7))),1.2)
for k in range(2):put(X,I(17)+.15+k*.2,accord(hz(57),.14)+accord(hz(62),.14),.6)
put(X,I(18)-.05,slide(1500,320,1.1),.42);put(X,I(18),noise(1.1,80,500)*np.linspace(.3,1,int(1.1*R)),1.2)
for k in range(5):put(X,I(18)+.3+k*.16,thud(95,.16),.7)
put(X,33.12,thud(40,1),2);put(X,33.12,noise(1,200,6000)*np.exp(-tt(1)*4),1.3);put(X,33.2,clang(240,.9),.8);put(X,33.3,noise(1.0,400,2500)*np.sin(np.pi*tt(1.0)/1.0)*(.6+.4*rng.rand(int(R))),.5);put(X,33.75,ting(1318,.4),.25)
k=0;t=I(19)-.12
while t<I(21)-.3:put(X,t+.02,clang(1600,.3),.5);put(X,t+.06,ting(2093,.4),.4);put(X,t+.1,slide(900,380,.32),.3);t+=1/1.9
put(X,I(21)-.1,tw(.3),.5);put(X,GOV-.32,whoosh(.35,300,3000),.9);put(X,GOV,thud(46,.8),1.9);put(X,GOV,noise(.25,800,6000)*np.exp(-tt(.25)*18),.9)
put(X,I(22),pop(),.8);put(X,I(22)+.65,whoosh(.35,800,5000),1);put(X,I(22)+.95,thud(90,.3),.9);put(X,I(22)+.95,accord(hz(46),.45)+accord(hz(52),.45),.5)
put(X,I(23)-.08,slide(200,800,.4),.4);put(X,I(23)+.0,noise(.5,90,500)*np.sin(np.pi*tt(.5)/.5),1.2);put(X,I(23)+.1,splash(.8),.4)
for k,m in enumerate((82,86,89,94)):put(X,I(23)+.15+k*.09,ting(hz(m),.8),.4)
put(X,I(24)+.35,thud(130,.2),.7)
for k in range(6):put(X,I(25)+.45+k*.22,thud(140 if k%2 else 110,.14),.9);put(X,I(25)+.45+k*.22,noise(.09,400,2500)*np.exp(-tt(.09)*30),.5)
put(X,I(25)+.5,boing(),.4);put(X,I(25)+1.3,ting(740,.6),.4)
put(X,I(26),pop(),.9)
for k in range(4):put(X,I(26)+1.05+k*.13,pop(640,.06),.45)
put(X,I(26)+1.5,slide(500,1200,.3),.35);put(X,I(26)+1.5,thud(100,.25),.8)
for k in range(4):put(X,I(27)-.1+(k+1)*.27,thud(120+14*k,.18),1.2);put(X,I(27)-.1+(k+1)*.27,pop(500+90*k),.6)
put(X,I(27)+1.05,ting(1760,.7),.5);put(X,I(28),pop(480),.8);put(X,I(28)+.2,pop(640),.8);put(X,I(28)+.3,slide(330,420,.8),.2);put(X,I(29),pop(760),.8)
put(X,D-.5,whoosh(.5,400,4000),.8)
X=X+noise(D,300,1500)*.006*(1+np.sin(2*np.pi*tt(D)*.23))
v=wavfile.read('vo_t.wav')[1]/32768.;v=np.pad(v,(0,max(0,N-len(v))))[:N]
def g(x):
    e=np.sqrt(np.convolve(x*x,np.ones(4800)/4800,'same'));return np.sqrt((e[e>e.max()*.05]**2).mean())
L=g(v);M*=L*.24/g(M);X*=L*.8/g(X);X=np.tanh(X/(.9*abs(v).max()))*.9*abs(v).max()
wavfile.write('mix.wav',R,(np.clip((v+M+X)*.9/abs(v+M+X).max(),-1,1)*32767).astype(np.int16))
