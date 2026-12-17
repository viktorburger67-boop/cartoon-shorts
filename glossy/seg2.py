"""python3 seg2.py voice.mp3 lines.txt [speed=1.1]   (pip install pocketsphinx)
Like seg.py, but finds every line by forced alignment, so line breaks need no pause in the voice.
A line that starts with # was spoken but is CUT from the video (to bring the length under 54 s)."""
import numpy as np,json,subprocess,sys,re
from scipy.io import wavfile
from pocketsphinx import Decoder
src,lf=sys.argv[1:3];sp=float(sys.argv[3]) if len(sys.argv)>3 else 1.1
X=[l.strip() for l in open(lf) if l.strip()];cut=[x[0]=='#' for x in X];X=[x.lstrip('# ') for x in X]
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-ar','16000','-ac','1','-f','s16le','-'],capture_output=True,check=True).stdout
d=Decoder(lm=None,loglevel='FATAL',beam=1e-100,wbeam=1e-80,pbeam=1e-100);W=[]
for i,x in enumerate(X):
    for w in re.sub(r"[^a-z' ]",' ',x.lower()).split():
        w=w.strip("'")
        if d.lookup_word(w) is None:sys.exit('missing word '+w)
        W.append((i,w))
d.set_align_text(' '.join(w for _,w in W));d.start_utt();d.process_raw(raw,full_utt=True);d.end_utt()
sg=[(s.start_frame/100,(s.end_frame+1)/100) for s in d.seg() if not s.word.startswith(('<','[')) and s.word!='(NULL)'];assert len(sg)==len(W),(len(sg),len(W))
G=[(min(s[0] for s,w in zip(sg,W) if w[0]==i),max(s[1] for s,w in zip(sg,W) if w[0]==i)) for i in range(len(X))]
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-ac','1','-ar','48000','vo.wav'],check=True);subprocess.run(['ffmpeg','-v','error','-y','-i','vo.wav','-af',f'atempo={sp}','vof.wav'],check=True)
r,x=wavfile.read('vo.wav');x=x/32768;h=480;n=len(x)//h;db=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-6);on=db>db.max()-32
def trim(a,b): # tighten to the loud part
    i,j=int(a*100),min(int(b*100),n)
    while i<j and not on[i]:i+=1
    while j>i and not on[j-1]:j-=1
    while j<n and on[j] and j<b*100+12:j+=1
    return i/100,j/100
H=[trim(*g) for g in G];r,v=wavfile.read('vof.wav');v=v/32768.;out=[];t=0;S=[];Y=[];prev=None
for i,x in enumerate(X):
    if cut[i]:continue
    a,b=H[i];gap=(a-H[i-1][1]) if i else 1
    pa=.045 if gap>.1 else max(0,gap/2);nx=(H[i+1][0]-b) if i+1<len(X) else 1;pb=.06 if nx>.13 else max(0,nx/2)
    t+=.02 if prev is None else (0 if prev==i-1 and gap<.1 else .26 if X[prev][-1] in '.?!"' else .12)
    a/=sp;b/=sp;c=v[max(0,int((a-pa)*r)):int((b+pb)*r)].copy();k=int((.012 if pa>.02 else .003)*r);c[:k]*=np.linspace(0,1,k);k=int((.012 if pb>.02 else .003)*r);c[-k:]*=np.linspace(1,0,k)
    S.append((round(t+pa,3),round(t+pa+b-a,3)));Y.append(x);out.append((t,c));t+=len(c)/r;prev=i
D=float(np.ceil((t+.12)*30)/30);m=np.zeros(int(D*r))
for s,c in out:i=int(s*r);c=c[:len(m)-i];m[i:i+len(c)]+=c
wavfile.write('vo_t.wav',r,(m*32767).astype(np.int16));C=[]
for (a,b),x in zip(S,Y):
    ch=[];cur=''
    for w in x.split():
        if cur and len(cur)+1+len(w)>13:ch.append(cur);cur=w
        else:cur=(cur+' '+w).strip()
    ch.append(cur);L=[len(c)+1.5 for c in ch];u=0
    for c,l in zip(ch,L):C.append([round(a+(b-a)*u/sum(L)-.03,3),c]);u+=l
e=np.sqrt((m[:len(m)//1600*1600].reshape(-1,1600)**2).mean(1));e/=np.percentile(e,92)
json.dump(dict(S=S,C=C,D=D,e=[round(float(min(1,q)),2) for q in e]),open('tl.json','w'));print('OK',round(D,2),'s')
for i,(s,x) in enumerate(zip(S,Y)):print(i+1,s,x)
