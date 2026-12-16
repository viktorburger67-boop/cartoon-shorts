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
def flute(f,d):
    t=tt(d);v=1+.005*np.sin(2*np.pi*5.2*t)*np.minimum(1,t/.15);e=np.minimum(1,t/.035)*np.minimum(1,np.maximum(0,(d-t))/.05)
    return (np.sin(2*np.pi*f*t*v)+.28*np.sin(4*np.pi*f*t*v)+.10*np.sin(6*np.pi*f*t)+.05*noise(d,f*.9,f*2.2))*e*.8
def lute(f,d=.6):
    return pluck(f,d,.62)+.35*pluck(f*2.003,d,.4)
def drum(f=95,d=.22):
    t=tt(d);return np.sin(2*np.pi*(f*t+14*(1-np.exp(-t*30))/30*4))*np.exp(-t*14)+.25*noise(d,200,1600)*np.exp(-t*40)
# castle dance: lute + recorder + hand drum, 4/4, G major with a flat seventh, 126 bpm
q=60/126/2;bar=8*q;ch=[(43,55,59,62),(41,53,57,60),(48,52,55,60),(43,55,59,62),(40,52,55,59),(41,53,57,60),(45,52,57,60),(38,54,57,62)]
mel=[[79,0,83,81,79,0,74,0],[77,0,81,79,77,0,72,0],[76,79,84,0,83,0,79,0],[74,0,79,0,0,0,0,0],[83,0,83,84,86,0,83,0],[84,0,81,0,77,79,81,0],[79,0,76,0,72,74,76,0],[78,0,74,0,81,0,0,0]]
I=lambda n:S[n-1]
LAND,HIT,SNAP=6.95,12.98,45.02
stop=[(LAND-.35,I(4)+.5),(HIT-.45,I(7)+.25),(I(11)-.08,I(12)-.1),(I(13)-.15,I(14)-.1),(I(16)+1.9,I(18)-.08),(SNAP-.1,I(25)+.95)]
quiet=lambda t:any(a<=t<b for a,b in stop)
b=0;t0=0
while t0<D:
    c=ch[b%8];think=I(19)-.1<=t0<I(23)-.2
    for k in range(8):
        t=t0+k*q
        if t>=D or quiet(t):continue
        if k in(0,4):put(M,t,lute(hz(c[0]),.7),.5)
        if k in(0,3,4):put(M,t,drum(),.42)
        if k in(2,6):put(M,t,noise(.08,1800,8000)*np.exp(-tt(.08)*55),.2);put(M,t,drum(170,.14),.2)
        put(M,t,lute(hz(c[1+(k*2+k//3)%3]+12),.3),.12)
        n=mel[b%8][k]
        if n and not think:put(M,t,flute(hz(n),q*1.85),.22)
        if n and think:put(M,t,lute(hz(n+12),.6),.2)
    t0+=bar;b+=1
M=sosfilt(sf(2,90,'high'),M)
# opening bonk
put(X,0,whoosh(.4,500,4000),1);put(X,.34,thud(120,.4),1.2);put(X,.34,clang(700,.5),.55);put(X,.42,slide(700,1700,.6),.3);put(X,1.0,pop(),.35)
put(X,I(2)-.05,slide(1300,700,.6),.2);put(X,I(2)+.78,clang(1200,.25),.3);put(X,I(2)+.85,slide(400,800,.5),.28)
for k in range(8):put(X,I(2)+.2+k*.21,pop(620,.06),.22)
put(X,I(2)+1.9,boing(),.4);put(X,I(2)+1.9,thud(90,.3),.9);put(X,I(2)+2.0,whoosh(.4),.7)
put(X,I(3)+.1,whoosh(.8,150,900),.6);put(X,I(3)+.9,pop(300,.2),1);put(X,I(3)+.95,slide(1800,350,LAND-I(3)-.95),.42);put(X,LAND-.5,whoosh(.55,300,3500),1.1)
put(X,LAND,thud(50,.8),1.8);put(X,LAND,clang(260,1.2),1.3);put(X,LAND+.1,boing(),.4);put(X,I(4),slide(500,900,.3),.3);put(X,I(4)+.45,ting(1318,.5),.35)
for k in range(11):put(X,I(5)-.05+k*.2,thud(75,.2),.6)
put(X,I(5)+.9,accord(hz(43),.5)+accord(hz(50),.5),.35)
put(X,I(6)-.05,whoosh(1.3,120,1500),1.1)
for k in range(6):put(X,I(6)+k*.2,thud(80,.2),.65)
put(X,I(6)+.3,pop(700),.5);put(X,HIT,clang(190,1.6),1.7);put(X,HIT,thud(42,1),1.9);put(X,HIT+.05,clang(380,1.2),.6)
put(X,HIT+.42,noise(.6,300,5000)*np.exp(-tt(.6)*7),1);put(X,HIT+.45,thud(110,.3),1);put(X,HIT+.62,thud(90,.3),.7);put(X,HIT+.85,ting(1975),.45)
for k in range(4):put(X,HIT+.9+k*.16,ting(2300+k*150,.3),.14)
for k in range(5):put(X,I(8)-.05+k*.37,pop(820,.05),.35)
put(X,I(8)+1.1,ting(1568),.5);put(X,I(8)+1.25,ting(2093),.35)
put(X,I(9)-.05,noise(.9,80,400)*np.sin(np.pi*tt(.9)/.9),1.5);put(X,I(9)+.8,thud(52,.7),1.4);put(X,I(9)+.85,splash(.6),.4);put(X,I(9)+1.65,thud(80,.3),.8);put(X,I(9)+1.75,accord(hz(45),.5)*np.linspace(1,.3,int(.5*R)),.7)
for k in range(3):put(X,I(10)-.08+k*.13,pop(260+60*k,.1),.8)
put(X,I(10)+.36,accord(hz(38),.5)*(1+.6*np.sin(2*np.pi*24*tt(.5))),.9)
put(X,I(11),slide(300,160,.45),.45);put(X,I(11)+.42,slide(160,240,.25),.2)
put(X,I(12)-.1,noise(1.9,150,900)*(.5+.5*np.sign(np.sin(2*np.pi*5*tt(1.9)))),.5)
for k in range(3):put(X,I(12)+.15+k*.62,ting(1175+k*200,.5),.4);put(X,I(12)+.45+k*.5,thud(95,.25),.8)
for k in range(9):put(X,23.46+k*.1,clang(1500+60*k,.16),.45);put(X,23.49+k*.1,pop(520+40*k,.07),.6)
put(X,24.62,slide(180,520,.35),.35);put(X,24.95,ting(1568),.4);put(X,I(13)-.12,pop(),1);put(X,I(13)+.02,slide(600,300,.5),.3)
for k in range(4):put(X,I(14)-.05+k*.35,thud(60,.35),1.2)
put(X,I(15),thud(60,.6),1.2);put(X,I(15)+.1,whoosh(1.0,300,3000),.8)
for k in range(6):put(X,I(16)+.95+k*.185,noise(.15,1800,7000)*np.sin(np.pi*tt(.15)/.15),.75)
put(X,I(17)-.03,ting(1568,1.2),.9);put(X,I(17)+.05,ting(2349,1.2),.6);put(X,I(18),clang(660,1.4),.7);put(X,I(18)+.05,ting(1175,1.2),.7);put(X,I(18)+.2,ting(1760,1),.5)
for k in range(11):put(X,I(19)-.05+k*.125,ting(2000+300*(k*7%5),.25),.22)
put(X,I(20)-.05,splash(1.0),.9);put(X,I(20)+.55,thud(60,.5),1);put(X,I(20)+.6,ting(1318),.5)
for k in range(5):put(X,I(20)+1.1+k*.2,whoosh(.18,900,4000),.7)
put(X,I(21)+.35,pop(),.7);put(X,I(21)-.05,clang(300,.6),.5)
for k in range(9):put(X,I(22)-.05+k*.17,thud(85+5*(k%3),.2),.7)
for k in range(5):put(X,I(22)+.1+k*.25,ting(1900+200*(k%3),.25),.2)
for k in range(5):put(X,I(23)-.05+k*.17,pop(620,.06),.3)
put(X,I(23)+.85,slide(200,330,.9),.45);put(X,I(23)+1.0,noise(.9,100,500)*np.sin(np.pi*tt(.9)/.9),.8)
put(X,I(24)-.05,slide(220,480,SNAP-I(24)),.5);put(X,SNAP,thud(130,.3),1.2);put(X,SNAP,noise(.12,1000,8000)*np.exp(-tt(.12)*40),1.2);put(X,SNAP+.05,slide(900,1700,.35),.35)
dr=I(25)-.08+.38;put(X,dr-.3,whoosh(.35,200,2000),.8);put(X,dr,clang(200,1.3),1.4);put(X,dr,thud(42,.9),1.9);put(X,dr+.06,slide(400,1900,.85),.45);put(X,dr+.15,boing(),.4)
put(X,I(26)+.3,pop(500,.1),.5);put(X,D-.55,whoosh(.5,500,4000),.9)
X=X+noise(D,400,1800)*.006*(1+np.sin(2*np.pi*tt(D)*.3))
v=wavfile.read('vo_t.wav')[1]/32768.;v=np.pad(v,(0,max(0,N-len(v))))[:N]
def g(x):
    e=np.sqrt(np.convolve(x*x,np.ones(4800)/4800,'same'));return np.sqrt((e[e>e.max()*.05]**2).mean())
L=g(v);M*=L*.24/g(M);X*=L*.8/g(X);X=np.tanh(X/(.9*abs(v).max()))*.9*abs(v).max()
wavfile.write('mix.wav',R,(np.clip((v+M+X)*.9/abs(v+M+X).max(),-1,1)*32767).astype(np.int16))
