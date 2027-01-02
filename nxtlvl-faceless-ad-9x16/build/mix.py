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
# ---- Indian voices, made here from sine waves and strings: tabla, sitar, tanpura drone, ankle bells
def tabla(k,g=1):
    t=np.arange(int((.5 if k=="ge" else .26)*SR))/SR
    if k=="ge": f=70+46*np.exp(-t*16)+10*np.sin(2*np.pi*2.2*t)*np.exp(-t*3); return g*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*8)*np.minimum(1,t/.002)
    f0=392 if k!="tin" else 294; x=sum(a*np.sin(2*np.pi*f0*r*t)*np.exp(-t*d) for r,a,d in((1,1,15),(2.0,.55,19),(3.01,.36,26),(4.02,.2,34))); n=rng.standard_normal(len(t)); return g*(x*.55+(n-lp(n,2600))*np.exp(-t*190)*.5)*np.minimum(1,t/.0008)
def sitar(n,d=1.1,bend=0):
    N_=int(d*SR); f=m(n); L_=int(SR/f); b=rng.uniform(-1,1,L_); b=np.convolve(b,np.ones(3)/3,"same"); reps=N_//L_+2; out=np.zeros(reps*L_)
    for r in range(reps): out[r*L_:(r+1)*L_]=b; b=.997*(.5*b+.5*np.roll(b,1))
    x=out[:N_]; x=x+.35*np.tanh(3.2*(x-lp(x,1500)));                                                              # the buzz of the bridge
    if bend: p=np.arange(N_)+0.; w=np.cumsum(2**(bend*np.exp(-np.arange(N_)/SR*9)/12)); x=np.interp(w,p,x)
    t=np.arange(N_)/SR; return lp(x,5200)*np.exp(-t*2.2)*np.minimum(1,(d-t)/.05)
def bells(d=.9,k=14,g=1):
    x=np.zeros(int(d*SR)); 
    for _ in range(k):
        t0=int(rng.uniform(0,.35)**1.3*SR); t=np.arange(len(x)-t0)/SR; f=rng.uniform(3600,7800); x[t0:]+=rng.uniform(.3,1)*(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.51*t))*np.exp(-t*rng.uniform(9,20))
    return g*x/3
def pour(d):
    t=np.arange(int(d*SR))/SR; n=rng.standard_normal(len(t)); x=(lp(n,1500)-lp(n,300))*.5*(1+.4*np.sin(2*np.pi*9*t+np.sin(2*np.pi*3.1*t)*2))
    for _ in range(int(d*34)):
        t0=int(rng.uniform(0,d-.09)*SR); q=np.arange(int(.08*SR))/SR; f=rng.uniform(420,900)+500*t0/SR/d; x[t0:t0+len(q)]+=.5*np.sin(2*np.pi*(f*q+900*q*q))*np.exp(-q*48)
    return x*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.25)
def putt(d):
    t=np.arange(int(d*SR))/SR; x=np.zeros_like(t); p=0
    while p<d-.05: q=np.arange(int(.045*SR))/SR; i=int(p*SR); x[i:i+len(q)]+=np.sin(2*np.pi*88*q)*np.exp(-q*70)+.4*lp(rng.standard_normal(len(q)),900)*np.exp(-q*90); p+=.052+.02*min(1,p/d)
    return x
def horn(d=.16):
    t=np.arange(int(d*SR))/SR; return lp(sum(np.sign(np.sin(2*np.pi*f*t)) for f in(415,523)),2600)*.4*np.minimum(1,t/.008)*np.minimum(1,(d-t)/.03)
THEKA=[(0,"ge",1),(0,"na",.9),(.25,"na",.5),(.5,"tin",.75),(.625,"na",.35),(.75,"na",.6),(1,"na",.8),(1.125,"na",.3),(1.25,"ge",.85),(1.25,"tin",.5),(1.5,"ge",.7),(1.5,"na",.85),(1.75,"na",.55),(1.875,"na",.4)]
RIFF=[[(0,76),(.5,74),(.75,72),(1,69),(1.5,72)],[(0,72),(.5,69),(.75,67),(1,69),(1.5,65)],[(0,67),(.25,69),(.5,72),(1,76),(1.5,74)],[(0,74),(.5,72),(.75,74),(1,71),(1.5,67)]]
def bar(t0,i,lvl,d=2.0,stop=99):
    c=CH[i%4]; d=min(d,stop-t0); put(L,pad(c,d+.3,500+lvl*1300),t0,.15+.04*lvl)
    for a,n in RIFF[i%4]:
        if t0+a<stop: put(L,sitar(n,1.0,-1 if a==0 else 0),t0+a,.10+.035*lvl,.22)
    if lvl>1:
        for a,k,g in THEKA:
            if t0+a<stop: put(L,tabla(k,g),t0+a,.42 if k=="ge" else .20,-.15 if k=="ge" else .12)
        put(L,bass(c[0]-24,min(.9,d)),t0,.24)
        if d>1: put(L,bass(c[0]-24,min(.9,d-1)),t0+1,.24)
    if lvl>2:
        for k in range(4):
            if t0+k*.5<stop: put(L,kick(),t0+k*.5,.40)
            if t0+k*.5+.25<stop: put(L,hat(),t0+k*.5+.25,.07,.3)
        for k in(1,3):
            if t0+k*.5<stop: put(L,clap(),t0+k*.5,.2); put(L,bells(.4,5),t0+k*.5,.05,-.4)
def dhol(t,g=.7): put(L,kick(),t,g); put(L,tabla("ge"),t,g); put(L,tabla("na"),t,g*.6)
# opening: a drone, a sitar phrase and one drum hit per object; then the drop at 7.5 (120 bpm grid)
put(L,pad([45,52,57,64],7.4,900),0,.20); [dhol(t) for t in(0,1.9,3.4)]; dhol(5.05,.8)
for t,n,b in((.02,69,0),(.5,72,0),(1.0,76,-2),(1.92,76,0),(2.4,74,0),(2.9,72,-1),(3.42,74,0),(3.9,72,0),(4.4,69,-2)): put(L,sitar(n,1.3,b),t,.17,.2)
for a in np.arange(.5,5,.5): put(L,tabla("na" if (a*2)%2 else "tin",.7),a,.16,.15)
for a in(6.0,6.25,6.5,6.75,7.0,7.125,7.25,7.375): put(L,tabla("na",.5+.5*(a-6)/1.4),a,.24,.1)
bar(7.5,0,2); bar(9.5,1,3); bar(11.5,2,3); bar(13.5,3,3); bar(15.5,0,3); bar(17.5,1,3); bar(19.5,2,3); bar(21.5,3,3,1.0,22.5); bar(22.5,3,1,.8,23.3)
put(L,pad([57,64,69,72,76],4.7,1900),23.35,.28); dhol(23.35,.8); put(L,bass(33,1.8),23.35,.32)
for t,n in((23.4,69),(23.65,72),(23.9,76),(24.4,81),(25.4,79),(25.9,76),(26.4,81)): put(L,sitar(n,1.8,-1 if n==81 else 0),t,.15,.2)
def fx(name,t,g,pan=0,end=None,rate=1):
    raw=subprocess.run(["ffmpeg","-v","error","-i",f"{P}/assets/sfx/{name}.mp3","-af",f"asetrate=48000*{rate},aresample=48000" if rate!=1 else "anull","-ar","48000","-ac","1","-f","f32le","-"],capture_output=True).stdout
    x=np.frombuffer(raw,np.float32).astype(float); x=x/(np.abs(x).max()+1e-9)
    if end is not None:                                 # make the sound finish at t (risers)
        n=int(end*SR); x=x[-n:] if len(x)>n else x; t=t-len(x)/SR
        if t<0: x=x[int(-t*SR):]; t=0
    f=int(.02*SR); x[-f:]*=np.linspace(1,0,f); put(FX,x,t,g,pan)
put(FX,pour(1.95),0,.42,-.1); fx("click-soft",.02,.25)
fx("whoosh-short",1.74,.4); [put(FX,bells(.9,16),t,g,p) for t,g,p in((1.9,.55,-.2),(2.45,.3,.3),(2.95,.25,-.3))]
put(FX,putt(.95),3.3,.55,.35); put(FX,horn(),4.06,.40,.1); put(FX,horn(.22),4.27,.40,.1); fx("whoosh",3.3,.35,.4); fx("drop",4.02,.3)
fx("whoosh-cinematic",4.85,.5); fx("impact-bass-1",5.05,.7); fx("swipe",5.1,.3)
for i,t in enumerate((5.85,6.1,6.35)): fx("whoosh-short",t-.14,.34,(-.4,.4,0)[i],rate=1+.08*i); fx("pop",t,.34,(-.4,.4,0)[i],rate=.9+.12*i)
put(FX,bells(.7,10),6.1,.25,.4); put(FX,horn(.12),6.42,.2)
fx("riser",7.5,.45,end=1.3); fx("impact-bass-1",7.5,.75); fx("chime",7.53,.22)
for i in range(12): fx("click-soft",7.55+.06*i,.15,(-.5,.5)[i%2],rate=.8+.06*i)                       # the rangoli opens, petal by petal
put(FX,bells(1.0,18),7.9,.22); fx("whooshair",8.0,.35); [fx("click-soft",8.3+.05*k,.14,rate=1+.05*k) for k in range(8)]; fx("ping",8.72,.18)
fx("whoosh",9.9,.35,-.3); fx("chime",10.3,.24,rate=1.1)
for t,r in((11.0,1),(11.75,1.12),(12.5,1.25)): fx("whoosh-short",t-.16,.34,rate=r); fx("pop",t,.34,rate=r); fx("ping",t+.03,.2,rate=r)
fx("glass-3",11.77,.10); fx("whoosh-cinematic",13.25,.4); fx("impact-bass-2",13.5,.5); fx("chime",13.55,.2)                          # our reels arrive
for i,t in enumerate((14.25,15.0,15.75)): fx("whooshair",t-.22,.3,(.3,-.3,.3)[i],rate=1+.06*i); fx("click-soft",t,.3)
fx("whoosh",16.3,.35)
for k in range(9): fx("key-press",16.55+k*.07,.14,rate=1+.05*(k%3))                    # script
fx("swipe",17.5,.35); [fx("click-soft",17.6+.05*k,.16,rate=1+.08*k) for k in range(5)]  # swatches fan out
fx("whoosh-short",18.4,.28); [(fx("pop",t,.28,rate=r),fx("drop",t,.2,rate=r)) for t,r in((18.5,.85),(19.0,1.05))]  # the auto hops
fx("whoosh-short",19.4,.28); [fx("click",19.6+.07*k,.24,(-.4,.4)[k%2],rate=.9+.05*k) for k in range(6)]  # clips snap in
fx("whooshair",20.35,.35); fx("impact-bass-2",20.5,.42); put(FX,horn(.12),20.55,.30); put(FX,horn(.18),20.72,.30); fx("chime",21.5,.16)
fx("whoosh-cinematic",22.45,.5); fx("riser",23.35,.4,end=.85); fx("impact-bass-1",23.35,.8); put(FX,bells(1.2,20),23.4,.35); fx("chime",24,.34)
for i in range(5): fx("pop",24.47+.1*i,.22,(-.5,-.25,0,.25,.5)[i],rate=.85+.09*i)                          # end card screens
vo,_=sf.read(f"{P}/assets/audio/vo.wav"); vo=vo[:N]                                   # the voice sits on top: music and effects step back under it
e=np.sqrt(np.convolve(vo**2,np.ones(int(.05*SR))/int(.05*SR),"same")); on=(e>.01).astype(float); k=np.ones(int(.22*SR))/int(.22*SR); duck=np.clip(np.convolve(on,k,"same")*1.6,0,1)[:,None]
bed=L*.72*(1-.76*duck)+FX*.62*(1-.66*duck); mix=bed.copy()
mix[int(7.4*SR):int(7.485*SR)]*=.08
mix*=np.minimum(1,(D-tt)/.6)[:,None]; mix=np.tanh(mix*1.15)*.9+vo[:,None]*VG; b=np.tanh(bed*1.15)*.9
z=on>0; db=lambda x:20*np.log10(np.sqrt((x**2).mean())); print(f"voice {db(vo[z]*VG):.1f} dB over bed {db(b[z]):.1f} dB while speaking, bed alone {db(b[~z]):.1f} dB")
sf.write("/dev/shm/ad_raw.wav",mix,SR)
subprocess.run(["ffmpeg","-v","error","-y","-i","/dev/shm/ad_raw.wav","-af","loudnorm=I=-15.6:TP=-1.5:LRA=9,volume=1.6dB,alimiter=limit=0.82:level=0","-ar","48000",f"{P}/assets/audio/mix.wav"],check=True)
