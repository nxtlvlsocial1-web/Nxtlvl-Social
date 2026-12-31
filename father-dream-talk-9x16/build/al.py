import torch,torchaudio,re,json,subprocess,numpy as np,sys
torch.set_num_threads(2)
B=torchaudio.pipelines.MMS_FA; model=B.get_model(with_star=False); D=B.get_dict(star=None)
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","cut.wav","-ac","1","-ar","16000","-af","dynaudnorm=f=250:g=11","-f","f32le","-"],capture_output=True).stdout,np.float32)
K=json.load(open('keep.json')); ed=[];t=0
for n in('main','end'):
    for a,b in K[n]: ed.append((t,t+b-a)); t+=b-a
ch=[];c=list(ed[0])
for e in ed[1:]:
    if e[1]-c[0]>11 or (c[1]-c[0]>7.5): ch.append(c); c=list(e)
    else: c[1]=e[1]
ch.append(c)
NUM={'99%':'naintinain parsent','12':'baarah'}
def norm(w): return re.sub('[^a-z ]','',NUM.get(w.strip('*.,'),w).lower())
def emis(a,b):
    y=np.concatenate([np.zeros(1600,np.float32),x[int(a*16000):int(b*16000)],np.zeros(1600,np.float32)])
    with torch.inference_mode(): e,_=model(torch.tensor(y)[None])
    return e, len(y)/16000/e.shape[1]
def align(e,words):
    tk=[[D[c] for c in w.replace(' ','')] for w in words]; fl=[q for w in tk for q in w]
    a,s=torchaudio.functional.forced_align(e,torch.tensor([fl]),blank=0); sp=torchaudio.functional.merge_tokens(a[0],s[0].exp())
    o=[];i=0
    for w in tk: q=sp[i:i+len(w)]; i+=len(w); o.append((q[0].start,q[-1].end,sum(z.score*(z.end-z.start) for z in q)/sum(z.end-z.start for z in q)))
    return o
