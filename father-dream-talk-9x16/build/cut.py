"""Find speech on the cleaned voice; everything between phrases goes. Writes keep lists (source seconds)."""
import json,subprocess,numpy as np
SR=16000
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-af','highpass=f=120,lowpass=f=6000','-f','f32le','-'],capture_output=True).stdout,np.float32)
from faster_whisper.vad import get_speech_timestamps,VadOptions
out={}
for n in ('main','end'):
    x=load(f'dn/{n}.wav'); h=160; m=len(x)//h
    e=20*np.log10(np.sqrt((x[:m*h].reshape(m,h)**2).mean(1))+1e-7)
    k=np.ones(3)/3; e=np.convolve(e,k,'same')
    sp=np.percentile(e,90)                       # loud speech level
    loc=np.array([np.percentile(e[max(0,i-300):i+300],92) for i in range(0,m,50)]).repeat(50)[:m]
    thr=np.clip(np.minimum(loc,sp+3)-27,-62,-38)   # follows him when he speaks softly
    on=e>thr
    vad=np.zeros(m,bool)
    for s in get_speech_timestamps(x,VadOptions(threshold=.35,min_speech_duration_ms=60,min_silence_duration_ms=80,speech_pad_ms=60)): vad[s['start']//h:s['end']//h+1]=True
    a=on&vad
    segs=[];i=0
    while i<m:
        if a[i]:
            j=i
            while j<m and a[j]: j+=1
            segs.append([i/100,j/100]); i=j
        else: i+=1
    mg=[]
    for s in segs:
        if mg and s[0]-mg[-1][1]<.17: mg[-1][1]=s[1]
        else: mg.append(s)
    mg=[s for s in mg if s[1]-s[0]>=.09]
    keep=[]
    for s in mg:
        a0,b0=max(0,s[0]-.05),min(m/100,s[1]+.09)
        if keep and a0<=keep[-1][1]+.02: keep[-1][1]=b0
        else: keep.append([round(a0,3),round(b0,3)])
    out[n]=keep; T=sum(b-a for a,b in keep)
    lost=[(round(i/100,1)) for i in range(m) if vad[i] and not any(p<=i/100<=q for p,q in keep)]
    print(n,'src',round(m/100,1),'kept',round(T,1),'pieces',len(keep),'median piece',round(float(np.median([b-a for a,b in keep])),2),'speech level',round(sp,1),'vad-but-cut s',len(lost)/100)
    g=[b[0]-a[1] for a,b in zip(keep,keep[1:])]; print('  gaps removed: median',round(float(np.median(g)),2) if g else 0,'max',round(max(g),1) if g else 0, 'shortest pieces',sorted(round(b-a,2) for a,b in keep)[:12])
json.dump(out,open('keep.json','w'))
