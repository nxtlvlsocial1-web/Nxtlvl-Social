import sys,json,subprocess,numpy as np
from faster_whisper import WhisperModel
W,NW=int(sys.argv[1]),int(sys.argv[2])
K=json.load(open('keep.json')); ed=[];t=0
for n in ('main','end'):
    for a,b in K[n]: ed.append((t,t+b-a,n,a)); t+=b-a
# chunks of whole phrases, 6 to 11 s
ch=[];c=[ed[0][0],ed[0][1]]
for e in ed[1:]:
    if e[1]-c[0]>11 or (c[1]-c[0]>7.5): ch.append(c); c=[e[0],e[1]]
    else: c[1]=e[1]
ch.append(c)
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","cut.wav","-ac","1","-ar","16000","-af","acompressor=threshold=-30dB:ratio=3:attack=5:release=120:makeup=4,volume=7dB,alimiter=limit=0.9","-f","f32le","-"],capture_output=True).stdout,np.float32)
m=WhisperModel("lv3",device="cpu",compute_type="int8",cpu_threads=2)
P="नमस्कार साथियों, आज इस मौके पर सोचा कि कुछ बचपन की यादें आप सबसे साझा करूँ। फिल्म, पापा, सपना, स्कूल, गाँव।"
out=[]
for i,(a,b) in enumerate(ch):
    if i%NW!=W: continue
    y=np.concatenate([np.zeros(4800,np.float32),x[int(a*16000):int(b*16000)],np.zeros(8000,np.float32)])
    seg,_=m.transcribe(y,language="hi",word_timestamps=True,beam_size=5,condition_on_previous_text=False,no_repeat_ngram_size=4)
    ws=[];lp=[]
    for s in seg:
        lp.append(s.avg_logprob); ws+=[[w.word.strip(),round(w.start+a-.3,2),round(w.end+a-.3,2),round(w.probability,2)] for w in s.words]
    out.append({"i":i,"a":round(a,2),"b":round(b,2),"lp":lp,"words":ws}); json.dump(out,open(f"tc{W}.json","w"),ensure_ascii=False)
    print(f"{i}/{len(ch)} [{a:.1f}-{b:.1f}] {np.mean(lp):.2f} "+" ".join(w[0] for w in ws),flush=True)
print("DONE",flush=True)
