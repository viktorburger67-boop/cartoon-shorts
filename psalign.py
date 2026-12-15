"""usage: psalign.py story.json voice.mp3 words.json  - exact forced alignment with pocketsphinx (needs: pip install pocketsphinx)"""
import json,re,subprocess,sys
from pocketsphinx import Decoder
story,voice,out=sys.argv[1:4]
ws=" ".join(s["text"] for s in json.load(open(story))["shots"]).split()
raw=subprocess.run(["ffmpeg","-loglevel","error","-i",voice,"-ar","16000","-ac","1","-f","s16le","-"],capture_output=True,check=True).stdout
EX={"max's":"M AE K S IH Z","squints":"S K W IH N T S","challengers":"CH AE L AH N JH ER Z","bullseye":"B UH L Z AY","thunk":"TH AH NG K","sleepiest":"S L IY P IY AH S T","nia":"N IY AH","nia's":"N IY AH Z","gus":"G AH S","lumpy":"L AH M P IY","cliffhanger":"K L IH F HH AE NG ER","goodnight":"G UH D N AY T"}
d=Decoder(lm=None,loglevel="FATAL",beam=1e-100,wbeam=1e-80,pbeam=1e-100)
parts=[]
for i,w in enumerate(ws):
    for p in w.lower().replace("’","'").split("-"):
        p=re.sub(r"[^a-z']","",p)
        if p:
            if d.lookup_word(p) is None:
                if p not in EX: sys.exit("missing word: "+p)
                d.add_word(p,EX[p],True)
            parts.append((i,p))
d.set_align_text(" ".join(p for _,p in parts))
d.start_utt(); d.process_raw(raw,full_utt=True); d.end_utt()
seg=[(re.sub(r"\(\d+\)","",s.word),s.start_frame/100,(s.end_frame+1)/100) for s in d.seg() if not s.word.startswith(("<","["))and s.word!="(NULL)"]
assert [s[0] for s in seg]==[p for _,p in parts],(len(seg),len(parts),seg[-3:])
res=[dict(text=w,start=None,end=None) for w in ws]
for (i,_),(_,a,b) in zip(parts,seg):
    if res[i]["start"] is None: res[i]["start"]=a
    res[i]["end"]=b
json.dump(res,open(out,"w"),indent=0); print("aligned",len(res),res[0],res[-1])
