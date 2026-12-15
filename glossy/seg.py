"""python3 seg.py voice.mp3 lines.txt [speed=1.1]
lines.txt: the narration, ONE spoken phrase per line, split wherever the narrator pauses (after . ? ! and most commas).
Finds the spoken parts, matches them to the lines, speeds the voice up a little, tightens the pauses.
Writes vo_t.wav (final voice) and tl.json: S = [start,end] of every line, C = caption chunks, D = length, e = loudness per frame.
If the counts differ it prints the pauses with their lengths: split or join lines in lines.txt, or pass a 4th argument (minimum pause in s)."""
import numpy as np,json,subprocess,sys
from scipy.io import wavfile
src,lf=sys.argv[1:3];sp=float(sys.argv[3]) if len(sys.argv)>3 else 1.1;gapmin=float(sys.argv[4]) if len(sys.argv)>4 else .135
X=[l.strip() for l in open(lf) if l.strip()]
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-ac','1','-ar','48000','vo.wav'],check=True);subprocess.run(['ffmpeg','-v','error','-y','-i','vo.wav','-af',f'atempo={sp}','vof.wav'],check=True)
def segs(f,g):
    r,x=wavfile.read(f);x=x/32768;h=480;n=len(x)//h;db=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-6);out=[];s=None;last=0
    for i,o in enumerate(db>db.max()-32):
        if o:
            if s is None:s=i
            last=i
        elif s is not None and i-last>g*100:out.append((s/100,last/100));s=None
    if s is not None:out.append((s/100,last/100))
    return r,x,[q for q in out if q[1]-q[0]>.08]
r,_,G=segs('vo.wav',gapmin)
if len(sys.argv)<=4 and len(G)!=len(X): # try other minimum pauses, nearest first
    for g in sorted(np.arange(.06,.45,.01),key=lambda g:abs(g-gapmin)):
        Q=segs('vo.wav',g)[2]
        if len(Q)==len(X):G=Q;print('minimum pause',round(g,2));break
if len(G)!=len(X):
    print(f'MISMATCH: {len(G)} spoken parts, {len(X)} lines')
    for i,(a,b) in enumerate(G):print(i+1,f'{a:.2f}-{b:.2f}',f'len {b-a:.2f}',f'pause after {G[i+1][0]-b:.2f}' if i+1<len(G) else '','|',X[i] if i<len(X) else '')
    sys.exit(1)
r,v=wavfile.read('vof.wav');v=v/32768.;G=[(a/sp,b/sp) for a,b in G];out=[];t=0;S=[]
for i,(a,b) in enumerate(G):
    t+=.02 if i==0 else (.26 if X[i-1][-1] in '.?!"' else .12);c=v[max(0,int((a-.045)*r)):int((b+.06)*r)].copy();n=int(.012*r);c[:n]*=np.linspace(0,1,n);c[-n:]*=np.linspace(1,0,n);S.append((t+.045,t+.045+b-a));out.append((t,c));t+=len(c)/r
D=float(np.ceil((t+.12)*30)/30);m=np.zeros(int(D*r))
for s,c in out:i=int(s*r);c=c[:len(m)-i];m[i:i+len(c)]+=c
wavfile.write('vo_t.wav',r,(m*32767).astype(np.int16));C=[]
for (a,b),x in zip(S,X):
    ch=[];cur=''
    for w in x.split():
        if cur and len(cur)+1+len(w)>13:ch.append(cur);cur=w
        else:cur=(cur+' '+w).strip()
    ch.append(cur);L=[len(c)+1.5 for c in ch];u=0
    for c,l in zip(ch,L):C.append([round(a+(b-a)*u/sum(L)-.03,3),c]);u+=l
e=np.sqrt((m[:len(m)//1600*1600].reshape(-1,1600)**2).mean(1));e/=np.percentile(e,92)
json.dump(dict(S=S,C=C,D=D,e=[round(float(min(1,q)),2) for q in e]),open('tl.json','w'));print('OK',round(D,2),'s',round(D*30),'frames')
for i,(s,x) in enumerate(zip(S,X)):print(i+1,round(s[0],2),x)
