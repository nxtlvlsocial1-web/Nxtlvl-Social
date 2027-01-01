"""Music bed (made here from scratch) plus sound effects, 28 s, 120 bpm. Usage: python mix.py <project>"""
import sys, subprocess, numpy as np, soundfile as sf
P=sys.argv[1]; SR=48000; D=28; VG=2.0; N=SR*D; rng=np.random.default_rng(3); tt=np.arange(N)/SR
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
# 120 bpm with the grid starting on the drop at 7.5: cup colours, tools and the logo all sit on it
put(L,pad(CH[0],3.3,800),0,.22); [put(L,kick(),t,.6) for t in(0,.6,1.2,1.9,2.6)]; put(L,bass(33,1.1),0,.3)
for t,n in((1.2,29),(1.9,31),(2.6,33)): put(L,bass(n,.6),t,.34)
put(L,pad(CH[0],3.6,330),4.0,.2)                      # dull feed: muffled
for t in np.arange(4.5,7.2,.5): put(L,lp(kick(),160),t,.3)
bar(7.5,0,2); bar(9.5,1,3); bar(11.5,2,3); bar(13.5,3,3); bar(15.5,0,3); bar(17.5,1,3); bar(19.5,2,3); bar(21.5,3,3,1.0,22.5); bar(22.5,3,1,.8,23.3)
put(L,pad([57,64,69,72,76],4.7,1900),23.35,.3); [put(L,pluck(n,1.2),t,.1,p) for n,t,p in((81,24,0),(76,24.25,-.4),(84,24.5,.4),(88,25,0))]
put(L,bass(33,1.8),23.35,.34)
# duck under the kick hits is left out: this is a draft bed
def fx(name,t,g,pan=0,end=None,rate=1):
    raw=subprocess.run(["ffmpeg","-v","error","-i",f"{P}/assets/sfx/{name}.mp3","-af",f"asetrate=48000*{rate},aresample=48000" if rate!=1 else "anull","-ar","48000","-ac","1","-f","f32le","-"],capture_output=True).stdout
    x=np.frombuffer(raw,np.float32).astype(float); x=x/(np.abs(x).max()+1e-9)
    if end is not None:                                 # make the sound finish at t (risers)
        n=int(end*SR); x=x[-n:] if len(x)>n else x; t=t-len(x)/SR
        if t<0: x=x[int(-t*SR):]; t=0
    f=int(.02*SR); x[-f:]*=np.linspace(1,0,f); put(FX,x,t,g,pan)
fx("shutter",0,.45); fx("whooshdeep",.5,.4)                          # shutter, then the pull back
for t,g,p in((1.2,"glass-1",-.5),(1.9,"wood-crash",0),(2.6,"glass-2",.5)):
    fx("whoosh-short",t-.2,.35,p); fx("impact-bass-1",t,.62,p*.4); fx(g,t,.85,p)
fx("glass-fall",2.95,.3,.2)
fx("glass-rebuild",4.55,.5,end=1.25); fx("riser",4.55,.28,end=1.1); fx("impactsoft",4.58,.5); fx("whooshair",4.7,.25)
for i,t in enumerate((5.3,5.95,6.5)): fx("swipe",t-.06,.5,(-.3,.3,-.3)[i],rate=1+.06*i); fx("click-soft",t,.3)
fx("riser",7.5,.45,end=1.3); fx("impact-bass-1",7.5,.75); fx("chime",7.53,.2); fx("whoosh",7.68,.4); fx("impactsoft",8.0,.3)
fx("whoosh-cinematic",8.75,.34); fx("chime",9.3,.24,rate=1.1); fx("impact-bass-2",9.3,.5)
for i in range(9): fx("drop",9.55+.17*i,.22,(-.3,.2,0)[i%3],rate=.85+.07*(i%4))
for i in range(7): fx("click-soft",9.5+.11*i,.12,(-.6,.6)[i%2],rate=.8+.1*(i%3))      # beans
for t,r in((10.2,1),(10.6,1.1)): fx("pop",t,.3,rate=r)
for t,r in((11.0,1),(11.75,1.12),(12.5,1.25)): fx("whoosh-short",t-.16,.34,rate=r); fx("pop",t,.34,rate=r); fx("ping",t+.03,.2,rate=r)
fx("whoosh-cinematic",13.25,.4); fx("impact-bass-2",13.5,.5); fx("chime",13.55,.2)                          # our reels arrive
for i,t in enumerate((14.25,15.0,15.75)): fx("whooshair",t-.22,.3,(.3,-.3,.3)[i],rate=1+.06*i); fx("click-soft",t,.3)
for i in range(5): fx("pop",24.47+.1*i,.22,(-.5,-.25,0,.25,.5)[i],rate=.85+.09*i)                          # end card screens
fx("whoosh",16.3,.35)
for k in range(9): fx("key-press",16.55+k*.07,.14,rate=1+.05*(k%3))                    # script
fx("swipe",17.55,.35); [fx("click-soft",17.66+.05*k,.16,rate=1+.08*k) for k in range(5)]  # swatches fan out
fx("whoosh-short",18.4,.28); [fx("click",18.62+.07*k,.24,(-.4,.4)[k%2],rate=.9+.05*k) for k in range(6)]  # clips snap in
fx("whoosh-short",19.4,.28); [fx("pop",t,.3,rate=r) for t,r in((19.6,.8),(19.87,.95),(20.1,1.1),(20.3,1.25))]  # ball
fx("whooshair",20.35,.35); fx("impact-bass-2",20.55,.42); fx("chime",21.5,.16)
fx("whoosh-cinematic",22.45,.5); fx("riser",23.35,.4,end=.85); fx("impact-bass-1",23.35,.8); fx("glass-3",23.35,.3); fx("chime",24,.34)
for i in range(6): fx("click-soft",23.55+.06*i,.14,rate=1+.06*i)
vo,_=sf.read(f"{P}/assets/audio/vo.wav"); vo=vo[:N]                                   # the voice sits on top: music and effects step back under it
e=np.sqrt(np.convolve(vo**2,np.ones(int(.05*SR))/int(.05*SR),"same")); on=(e>.01).astype(float); k=np.ones(int(.22*SR))/int(.22*SR); duck=np.clip(np.convolve(on,k,"same")*1.6,0,1)[:,None]
bed=L*.72*(1-.76*duck)+FX*.62*(1-.66*duck); mix=bed.copy()
mix[int(3.35*SR):int(3.5*SR)]*=.3                       # a breath before the pieces move
mix[int(7.4*SR):int(7.485*SR)]*=.08
mix*=np.minimum(1,(D-tt)/.6)[:,None]; mix=np.tanh(mix*1.15)*.9+vo[:,None]*VG; b=np.tanh(bed*1.15)*.9
z=on>0; db=lambda x:20*np.log10(np.sqrt((x**2).mean())); print(f"voice {db(vo[z]*VG):.1f} dB over bed {db(b[z]):.1f} dB while speaking, bed alone {db(b[~z]):.1f} dB")
sf.write("/dev/shm/ad_raw.wav",mix,SR)
subprocess.run(["ffmpeg","-v","error","-y","-i","/dev/shm/ad_raw.wav","-af","loudnorm=I=-15.6:TP=-1.5:LRA=9,volume=1.6dB,alimiter=limit=0.82:level=0","-ar","48000",f"{P}/assets/audio/mix.wav"],check=True)
