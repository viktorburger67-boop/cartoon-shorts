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
# shanty, 6/8, D minor
q=60/118/1.5;bar=6*q;ch=[(50,53,57),(48,52,55),(50,53,57),(45,52,57),(46,53,58),(48,52,55),(50,53,57),(45,49,52)]
mel=[[74,0,74,77,0,76],[72,0,76,79,0,76],[74,0,77,81,0,79],[76,0,73,69,0,0],[70,0,74,77,0,74],[72,0,76,79,0,76],[77,0,76,74,0,73],[74,0,0,74,0,0]]
stop=[(S[1]-.05+.40,S[2]+.35),(S[9]-.35,S[10]-.08),(S[21]+1.2,S[24]+.5)]
quiet=lambda t:any(a<=t<b for a,b in stop)
b=0;t0=0
while t0<D:
    c=ch[b%8];think=S[25]-.2<=t0<S[31]-.2
    for k in range(6):
        t=t0+k*q
        if t>=D or quiet(t):continue
        if k in(0,3):put(M,t,pluck(hz(c[0 if k==0 else 2]-12),.5,.6),.55);put(M,t,thud(62,.25),.34)
        if k in(2,5):put(M,t,noise(.07,2500,9000)*np.exp(-tt(.07)*60),.18)
        if k in(1,2,4,5):
            for n in c:put(M,t,pluck(hz(n+12),.2,.4),.10)
        n=mel[b%8][k]
        if n and not think:put(M,t,accord(hz(n),q*(1.8 if k in(0,3) else .95)),.20)
        if n and think:put(M,t,pluck(hz(n+12),.5,.25),.16)
    t0+=bar;b+=1
M=sosfilt(sf(2,90,'high'),M)
I=lambda n:S[n-1]
put(X,0,splash(),.9);put(X,.8,splash(.8),.45);put(X,I(2)-.05,whoosh(.6,120,1200),1.2);put(X,I(2)+.35,splash(1.3),1.5);put(X,I(2)+.4,thud(48,.7),1)
for n in(3,5,7,25):put(X,I(n)+.02,ting(),.5)
put(X,I(4)+.06,slide(1500,500,.36),.28);put(X,I(4)+.1,whoosh(.35,500,5000),1.1);put(X,I(4)+.44,thud(55,.8),1.5);put(X,I(4)+.44,noise(.6,300,5000)*np.exp(-tt(.6)*8),.8)
put(X,I(6),splash(.8),.8);put(X,I(6)+.1,whoosh(.8,200,2200),1)
for k in range(4):put(X,I(6)+.25+k*.2,pop(900,.05)+.5*noise(.05,1500,6000)[:int(.05*R)]*np.exp(-tt(.05)*70),.5)
put(X,I(6)+.95,splash(),1);put(X,I(8)+.5,ting(1175),.45)
t=I(9)
while t<I(10)-.25:put(X,t,pop(620,.06),.3);t+=.185
put(X,I(10)-.2,slide(400,1100,.35),.35);put(X,I(10)+.28,splash(.9),1.4);put(X,I(10)+.28,thud(90,.3),1);put(X,I(11)+.05,ting(700,.5),.4)
for bt in(0,.52,1.04,1.5):put(X,I(12)-.04+bt,clang(),.8);put(X,I(12)-.04+bt,thud(100,.25),.8)
put(X,I(13)-.05,noise(.8,90,420)*np.sin(np.pi*tt(.8)/.8),1.5);put(X,I(14)-.05,slide(500,1500,.7),.35);put(X,I(14),whoosh(.8),1.3);put(X,I(14)+.85,thud(80),1)
put(X,I(15)+1.15,thud(50,.6),1);put(X,I(16)+.02,splash(.9),1.2);put(X,I(17)-.03,clang(190,1.1),1.4);put(X,I(17)-.03,thud(45,.8),1.8);put(X,I(17)+.1,boing(),.45);put(X,I(17)+.5,boing(),.25)
put(X,I(18),thud(60,.7),1.3);put(X,I(18),accord(hz(50),.5)+accord(hz(56),.5),.5);put(X,I(19)+.8,whoosh(.4),.7);put(X,I(20)+.9,pop(),.7);put(X,I(20)+1.2,ting(1318),.4)
for k,d in enumerate((1.05,1.29,1.53)):put(X,I(21)+d,pop(480+120*k),.9)
h=E[21]-.22;d=h-I(22)+.1;u=tt(d)/d;put(X,I(22)-.1,noise(d,60,700)*u**1.5,2.4);put(X,h-.2,whoosh(.5,150,2500),1.5);put(X,h+.1,splash(1.5),1.9);put(X,h+.1,thud(42,1),1.7)
for n,f in((23,90),(24,80)):put(X,I(n),thud(f,.35),.9)
put(X,I(28)+.05,whoosh(.6,200,1500),.8);put(X,I(28)+1.0,splash(.7),.8);put(X,I(28)+.95,pop(),.5);put(X,I(29),whoosh(.9,150,900),.8);put(X,I(30),pop(),.7);put(X,I(31)+.75,thud(120,.25),.8)
for k in range(3):put(X,I(32)+k*.6,whoosh(.45,400,2600),1)
put(X,I(34),splash(),.8)
sea=noise(D,120,900)*(.6+.4*np.sin(2*np.pi*tt(D)*.21));X=X+sea*.05
v=wavfile.read('vo_t.wav')[1]/32768.;v=np.pad(v,(0,max(0,N-len(v))))[:N]
def g(x):
    e=np.sqrt(np.convolve(x*x,np.ones(4800)/4800,'same'));return np.sqrt((e[e>e.max()*.05]**2).mean())
L=g(v);M*=L*.24/g(M);X*=L*.8/g(X);X=np.tanh(X/(.9*abs(v).max()))*.9*abs(v).max()
wavfile.write('mix.wav',R,(np.clip((v+M+X)*.9/abs(v+M+X).max(),-1,1)*32767).astype(np.int16))
