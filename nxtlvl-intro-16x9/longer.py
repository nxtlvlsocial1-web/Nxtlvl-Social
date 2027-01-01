# music.wav is 44 s on a grid of 2 s bars. The longer film repeats whole bars of it: 0-16, 8-12, 34-38, 16-44 = 52 s. Each join sits 2 ms before the beat and melts over 10 ms.
import numpy as np, wave, sys, os
H=os.path.dirname(os.path.abspath(__file__)); w=wave.open(H+'/music.wav'); n,sw,sr,c=w.getnframes(),w.getsampwidth(),w.getframerate(),w.getnchannels(); b=np.frombuffer(w.readframes(n),np.uint8).reshape(-1,3)
x=((b[:,0].astype(np.int32)|(b[:,1].astype(np.int32)<<8)|(b[:,2].astype(np.int32)<<16))<<8>>8).reshape(-1,c)/8388608.
S=[(0,16),(8,12),(34,38),(16,44)]; f=int(.010*sr); e=int(.002*sr); out=np.zeros((int(52*sr),c)); at=0
for i,(a,z) in enumerate(S):
    p=0 if i==0 else f+e; q=0 if i==len(S)-1 else e; s=x[int(a*sr)-p:int(z*sr)-q].copy(); k=np.linspace(0,1,f)[:,None]
    if i: s[:f]*=k
    if q: s[-f:]*=1-k
    o=at-p; out[o:o+len(s)]+=s; at+=int((z-a)*sr)
v=np.clip(np.round(out*8388608),-8388608,8388607).astype(np.int32).reshape(-1); r=np.stack([v&255,(v>>8)&255,(v>>16)&255],1).astype(np.uint8); o=wave.open(H+'/music52.wav','wb'); o.setnchannels(c); o.setsampwidth(3); o.setframerate(sr); o.writeframes(r.tobytes()); o.close()
# how the joins compare with ordinary bar lines: loudest step in the signal, and how alike the harmony is on both sides
m=out.mean(1); 
def chroma(a,b):
    s=m[int(a*sr):int(b*sr)]; F=np.abs(np.fft.rfft(s*np.hanning(len(s)))); fr=np.fft.rfftfreq(len(s),1/sr); g=(fr>110)&(fr<1760); q=np.zeros(12); np.add.at(q,np.round(12*np.log2(fr[g]/433.4)).astype(int)%12,F[g]**2); return q/np.linalg.norm(q)
for t in (8,12,14,16,20,24,28,32): d=np.abs(np.diff(m[int((t-.02)*sr):int((t+.0)*sr)])).max(); print(t,'step %.3f'%d,'rms before/after %.3f %.3f'%(np.sqrt((m[int((t-.5)*sr):int(t*sr)]**2).mean()),np.sqrt((m[int(t*sr):int((t+.5)*sr)]**2).mean())),'chord',np.argsort(-chroma(t-2,t))[:4],'->',np.argsort(-chroma(t,t+2))[:4])
