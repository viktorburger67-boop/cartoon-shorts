"""python3 voice.py <workdir>   needs <workdir>/voice.mp3 and narration.txt -> v2.wav + words.json
Aligns every word (pocketsphinx), shortens pauses, and sets the pace so the Short lands at 48-57 s."""
import sys,re,json,subprocess,os
import numpy as np
from scipy.io import wavfile
from pocketsphinx import Decoder
d=sys.argv[1].rstrip('/')
TXT=open(d+'/narration.txt').read().split()
EX=json.load(open(d+'/say.json')) if os.path.exists(d+'/say.json') else {}   # {"isaac":"AY Z AH K"} for unknown names
raw=subprocess.run(["ffmpeg","-v","error","-i",d+"/voice.mp3","-ar","16000","-ac","1","-f","s16le","-"],capture_output=True,check=True).stdout
D=Decoder(lm=None,loglevel="FATAL",beam=1e-100,wbeam=1e-80,pbeam=1e-100);parts=[];miss=[]
for i,w in enumerate(TXT):
    for p in w.lower().replace("’","'").split("-"):
        p=re.sub(r"[^a-z']","",p).strip("'")
        if not p: continue
        if D.lookup_word(p) is None or p in EX:
            if p in EX: D.add_word(p,EX[p],True)
            else: miss.append(p)
        parts.append((i,p))
if miss: sys.exit('Add these words to say.json with ARPAbet sounds: '+', '.join(sorted(set(miss))))
D.set_align_text(" ".join(p for _,p in parts));D.start_utt();D.process_raw(raw,full_utt=True);D.end_utt()
seg=[(s.start_frame/100,(s.end_frame+1)/100) for s in D.seg() if not s.word.startswith(("<","[")) and s.word!="(NULL)"]
assert len(seg)==len(parts),(len(seg),len(parts))
A=[[None,None] for _ in TXT]
for (i,_),(a,b) in zip(parts,seg):
    if A[i][0] is None:A[i][0]=a
    A[i][1]=b
subprocess.run(["ffmpeg","-v","error","-y","-i",d+"/voice.mp3","-ar","48000","-ac","1",d+"/v0.wav"],check=True)
sr,x=wavfile.read(d+"/v0.wav");x=x.astype(np.float32)/32768
err=subprocess.run(["ffmpeg","-hide_banner","-i",d+"/v0.wav","-af","silencedetect=n=-38dB:d=0.12","-f","null","-"],capture_output=True,text=True).stderr
s=[float(v) for v in re.findall(r"silence_start: (-?[\d.]+)",err)];e=[float(v) for v in re.findall(r"silence_end: ([\d.]+)",err)]
dots=[A[i][1] for i,w in enumerate(TXT) if w.rstrip('"”').endswith('...')]   # dramatic pauses stay longer
keep=[];cuts=[];cur=0
for a,b in zip(s,e):
    if a<=0.02:cur=max(0,b-.03);cuts.append((0,cur));continue
    if b>len(x)/sr-.1:continue
    cap=.34 if any(abs(a-q)<.4 for q in dots) else .2
    if b-a>cap:c0=a+cap*.55;c1=b-cap*.45;keep.append((cur,c0));cuts.append((c0,c1));cur=c1
keep.append((cur,min(len(x)/sr,A[-1][1]+.35)))
L=sum(b-a for a,b in keep);SP=float(os.environ.get('SPEED',0)) or min(1.15,max(1.0,L/55 if L>55 else 1.04));out=[];f=int(.006*sr)
for a,b in keep:
    q=x[int(a*sr):int(b*sr)].copy();r=np.linspace(0,1,f);q[:f]*=r;q[-f:]*=r[::-1];out.append(q)
wavfile.write(d+"/v1.wav",sr,(np.concatenate(out)*32767).astype(np.int16))
subprocess.run(["ffmpeg","-v","error","-y","-i",d+"/v1.wav","-af",f"atempo={SP}","-ar","48000",d+"/v2.wav"],check=True)
def m(t):
    o=0
    for a,b in cuts:
        if t>=b:o+=b-a
        elif t>a:o+=t-a
    return (t-o)/SP
W=[{"w":w,"s":round(m(a),3),"e":round(max(m(b),m(a)+.05),3)} for w,(a,b) in zip(TXT,A)]
json.dump(W,open(d+"/words.json","w"))
print(f"voice {L/SP:.1f} s, pace x{SP:.2f}");line=""
for i,q in enumerate(W):
    line+=f"{i}:{q['w']}@{q['s']:.2f} "
    if q['w'][-1] in '.!?"':print(line);line=""
