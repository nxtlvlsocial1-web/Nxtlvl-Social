"""Music bed (made here from scratch) plus sound effects, 25 s, 120 bpm. Usage: python mix.py <project>"""
import sys, subprocess, numpy as np, soundfile as sf
P=sys.argv[1]; SR=48000; D=25; N=SR*D; rng=np.random.default_rng(3); tt=np.arange(N)/SR
L=np.zeros((N,2)); FX=np.zeros((N,2))
def put(buf,x,t,g=1,pan=0):
    i=int(t*SR)
    if i>=N: return
    x=x[:N-i]; buf[i:i+len(x),0]+=x*g*np.cos((pan+1)*np.pi/4)*1.2; buf[i:i+len(x),1]+=x*g*np.sin((pan+1)*np.pi/4)*1.2
def lp(x,fc):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(f/fc)**4)**.5,len(x))
m=lambda n:440*2**((n-69)/12)
def pad(notes,d,fc):
    t=np.arange(int(d*SR))/SR; x=np.zeros_like(t)
    for n in notes:
        for c in(-.07,0,.06):
            f=m(n+c); ph=rng.random(); x+=sum(np.sin(2*np.pi*(f*k*t+ph*k))/k for k in range(1,9))
    return lp(x,fc)*np.minimum(1,t/.25)*np.minimum(1,(d-t)/.35)/len(notes)/3
def pluck(n,d=.5,fc=2600):
    t=np.arange(int(d*SR))/SR; f=m(n); return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)*np.exp(-t*9)+.18*np.sin(6*np.pi*f*t)*np.exp(-t*16))*np.exp(-t*7)*np.minimum(1,t/.004)
def kick():
    t=np.arange(int(.34*SR))/SR; return np.sin(2*np.pi*(46*t+ 90*(1-np.exp(-t*34))/34))*np.exp(-t*10)
def hat(d=.05):
    t=np.arange(int(d*SR))/SR; x=rng.standard_normal(len(t)); return (x-lp(x,7000))*np.exp(-t*80)
def clap():
    t=np.arange(int(.18*SR))/SR; x=rng.standard_normal(len(t)); x=lp(x,5200)-lp(x,900); return x*np.exp(-t*24)
def bass(n,d):
    t=np.arange(int(d*SR))/SR; f=m(n); return lp(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t),420)*np.minimum(1,t/.01)*np.minimum(1,(d-t)/.04)
CH=[[57,60,64,71],[53,57,60,67],[60,64,67,71],[55,59,62,69]]  # Am9 F C G
def bar(t0,i,lvl,d=2.0,stop=99):
    c=CH[i%4]; d=min(d,stop-t0); put(L,pad(c,d+.3,500+lvl*1500),t0,.16+.05*lvl)
    if lvl>0:
        for k in range(8):
            t=t0+k*.25
            if t<stop: put(L,pluck([c[0],c[2],c[3],c[1]][k%4]+12),t,.05+.03*lvl,(-.5,.5)[k%2])
    if lvl>1:
        for k in range(4):
            if t0+k*.5<stop: put(L,kick(),t0+k*.5,.5)
            if t0+k*.5+.25<stop: put(L,hat(),t0+k*.5+.25,.09,.3)
        put(L,bass(c[0]-24,min(.9,d)),t0,.28); 
        if d>1: put(L,bass(c[0]-24,min(.9,d-1)),t0+1,.28)
    if lvl>2:
        for k in(1,3):
            if t0+k*.5<stop: put(L,clap(),t0+k*.5,.3)
put(L,pad(CH[0],2.15,900),0,.2); [put(L,pluck(n),t,.1) for n,t in((69,0),(72,.5),(76,1.0),(71,1.5))]
put(L,pad(CH[0],4.0,330),3.0,.2)                      # dull feed: muffled
for t in np.arange(3,6.6,.5): put(L,lp(kick(),160),t,.25)
bar(7,0,1); bar(9,1,2); bar(11,2,3); bar(13,3,3,1.0); bar(14,0,2); bar(16,1,3); bar(18,2,3); bar(20,3,1,.8,20.75)
put(L,pad([57,64,69,72,76],4.1,1900),20.9,.3); [put(L,pluck(n,1.2),t,.1,p) for n,t,p in((81,21.55,0),(76,21.8,-.4),(84,22.05,.4),(88,22.6,0))]
put(L,bass(33,1.6),20.9,.3)
# duck under the kick hits is left out: this is a draft bed
def fx(name,t,g,pan=0,end=None,rate=1):
    raw=subprocess.run(["ffmpeg","-v","error","-i",f"{P}/assets/sfx/{name}.mp3","-af",f"asetrate=48000*{rate},aresample=48000" if rate!=1 else "anull","-ar","48000","-ac","1","-f","f32le","-"],capture_output=True).stdout
    x=np.frombuffer(raw,np.float32).astype(float); x=x/(np.abs(x).max()+1e-9)
    if end is not None:                                 # make the sound finish at t (risers)
        n=int(end*SR); x=x[-n:] if len(x)>n else x; t=t-len(x)/SR
        if t<0: x=x[int(-t*SR):]; t=0
    f=int(.02*SR); x[-f:]*=np.linspace(1,0,f); put(FX,x,t,g,pan)
fx("whoosh-short",.3,.35,-.5); fx("chime",.62,.16,-.5); fx("whoosh-short",1.02,.35,0); fx("chime",1.32,.16,0,rate=1.12); fx("whoosh-short",1.8,.35,.5); fx("impact-bass-2",2.08,.5,.3); 
fx("whoosh",2.95,.45)
for t in(4.15,4.9,6.35): fx("whoosh-short",t,.3,rate=.85)
fx("riser",6.98,.45,end=1.6); fx("impact-bass-1",7.0,.75); fx("chime",7.03,.2)
fx("click",8,.35); fx("click",8.5,.35); fx("whoosh",8.95,.4); fx("ping",9.5,.16); fx("pop",10.0,.35); fx("pop",10.16,.3,rate=1.15)
fx("whoosh-cinematic",10.7,.4); fx("impact-bass-2",11.0,.6); fx("pop",12.0,.35); fx("ping",13.6,.3)
for i,t in enumerate((14.3,15.05,15.85,16.6)): fx("whoosh-short",t-.2,.28,(-.4,.4)[i%2]); fx(("key-press","pop","click","pop")[i],t,.3)
for k in range(9): fx("key-press",14.4+k*.07,.1,rate=1+.05*(k%3))
fx("whoosh",17.1,.45); fx("whoosh-cinematic",20.0,.55); fx("impact-bass-1",20.85,.75); fx("chime",21.55,.34)
mix=L*.72+FX*.62
mix[int(2.3*SR):int(2.93*SR)]*=.25                      # the quiet before the star moves on
mix[int(6.9*SR):int(6.985*SR)]*=.08
mix*=np.minimum(1,(D-tt)/.6)[:,None]; mix=np.tanh(mix*1.15)
sf.write("/tmp/ad_raw.wav",mix,SR)
subprocess.run(["ffmpeg","-v","error","-y","-i","/tmp/ad_raw.wav","-af","loudnorm=I=-15:TP=-1.5:LRA=9","-ar","48000",f"{P}/assets/audio/mix.wav"],check=True)
