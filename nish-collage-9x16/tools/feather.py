# one peacock tail feather: the real photographed eye, with drawn barbs and shaft. -> cut/peafeather.png (tip up, shaft base at the bottom centre)
import cv2,numpy as np
rng=np.random.default_rng(4); SS=2; W,H=760,2300; C=np.zeros((H*SS,W*SS,4),np.float32)
src=cv2.imread('raw/feather_13.jpg').astype(np.float32)/255
cx=W/2; ey=430.   # eye centre
def over(col,a):
    global C; a=a[...,None]; C[...,:3]=C[...,:3]*(1-a)+col*a; C[...,3:]=C[...,3:]*(1-a)+a
def curve(s,side,L,spread,lift):   # a barb leaving the shaft at y=s
    t=np.linspace(0,1,40); a0=np.radians(spread); 
    ang=a0*(1-lift*t**1.2); dx=np.cumsum(np.sin(ang))/40*L; dy=np.cumsum(np.cos(ang))/40*L
    return np.stack([cx+side*dx,s-dy],1)
layer=np.zeros((H*SS,W*SS,3),np.float32); al=np.zeros((H*SS,W*SS),np.float32)
def barb(P,w0,base,sheen):
    n=len(P)-1; ph=rng.uniform(0,6); 
    for i in range(n):
        t=i/n; f=.5+.5*np.sin(ph+t*rng.uniform(40,46)); c=base*(1-.55*t)+sheen*(.25+.75*f)*(1-.35*t); c=np.clip(c*rng.uniform(.8,1.15),0,1)
        p=tuple(int(v*SS*16) for v in P[i]); q=tuple(int(v*SS*16) for v in P[i+1]); w=max(1,int(round(w0*SS*(1-.55*t))))
        cv2.line(layer,p,q,tuple(float(v) for v in c),w,cv2.LINE_AA,4); cv2.line(al,p,q,1.,w,cv2.LINE_AA,4)
bz=np.array([.07,.13,.09]); gr=np.array([.34,.68,.24]); gd=np.array([.42,.58,.10]); tq=np.array([.62,.60,.10])
# loose barbs down the shaft
for s in np.arange(H-60,ey+150,-7.5):
    u=(s-ey)/(H-ey)
    for side in(-1,1):
        L=rng.uniform(.86,1.1)*(330-120*u)*(1 if u<.75 else (1-u)/.25*.7+.3); m=rng.uniform(0,1)
        barb(curve(s+rng.uniform(-3,3),side,L,rng.uniform(56,72)-14*(1-u),rng.uniform(.35,.6)),rng.uniform(1.6,2.6),bz,(gd*(1-m)+gr*m)*.8)
# dense barbs that wrap the eye and make the fringe
for k,s in enumerate(np.linspace(ey+215,ey+40,150)):
    f=k/150
    for side in(-1,1):
        L=430-60*f+rng.uniform(-35,35); m=rng.uniform(0,1); P=curve(s,side,L,62-52*f,rng.uniform(.75,1.0)-.2*f)
        barb(P,rng.uniform(1.7,2.7),bz,gr*m+tq*(1-m)*.9+gd*.1)
for k in range(230):   # the crown: barbs running straight on out of the eye
    x0=rng.uniform(-1,1); th=np.radians(x0*46+rng.uniform(-3,3)); m=rng.uniform(0,1); L=rng.uniform(150,205)*(1-.12*x0*x0); t=np.linspace(0,1,26)
    bx=cx+150*np.sin(np.radians(x0*62)); by=ey-165*np.cos(np.radians(x0*62)); g=th+np.sign(x0)*.25*t+rng.uniform(-.12,.12)*t*t
    barb(np.stack([bx+np.cumsum(np.sin(g))/26*L,by-np.cumsum(np.cos(g))/26*L],1),rng.uniform(1.7,2.7),bz,gr*m*1.1+gd*(1-m)*.9)
col=np.where(al[...,None]>1e-3,layer/np.maximum(al[...,None],1e-3),0); over(np.clip(col,0,1),np.clip(al,0,1))
# shaft
t=np.linspace(0,1,200); 
for i in range(199):
    y0=H-1-(H-1-(ey+60))*t[i]; y1=H-1-(H-1-(ey+60))*t[i+1]; w=int((9-6.5*t[i])*SS); a=np.zeros(C.shape[:2],np.uint8) if i==0 else a
    cv2.line(a,(int(cx*SS),int(y0*SS)),(int(cx*SS),int(y1*SS)),255,w,cv2.LINE_AA)
xx=(np.arange(W*SS)-cx*SS)/SS; sh=np.array([.66,.76,.80])[None,None]*np.clip(1-np.abs(xx+1)/9,.35,1)[None,:,None]; over(np.broadcast_to(sh,C[...,:3].shape),a.astype(np.float32)/255*.9)
# the real eye: centre and axis in the photo, turned tip up
pc=np.array([1168.,990.]); ang=np.radians(90-4); k=.98*SS     # photo right = up
R=np.array([[0,1],[-1,0]])   # photo(x right)->canvas(up)
dst=lambda p:[(cx*SS)+((p[1]-pc[1]))*k,(ey*SS)-((p[0]-pc[0]))*k]
A=np.float32([[1000,900],[1300,900],[1000,1100]]); M=cv2.getAffineTransform(A,np.float32([dst(p) for p in A]))
E=cv2.warpAffine(src,M,(W*SS,H*SS),flags=cv2.INTER_CUBIC)
Y,X=np.mgrid[0:H*SS,0:W*SS].astype(np.float32); X=(X/SS-cx); Y=(Y/SS-ey)
r=np.hypot(X/198,np.where(Y>0,Y/255,Y/245)*(1+.0*X)); th=np.arctan2(X,-Y); jag=.035*np.sin(th*90)+.03*np.sin(th*53+1)
pinch=np.where(Y>0,1+.55*(np.clip(Y/255,0,1))**2*np.abs(X/198)*2,1); m=1-np.clip((r*pinch+jag-.80)/.17,0,1); m=m*m*(3-2*m); over(np.clip(E*1.12,0,1),m)
out=cv2.resize(C,(W,H),interpolation=cv2.INTER_AREA); a=out[...,3:]; out[...,:3]=np.where(a>1e-3,out[...,:3]/np.maximum(a,1e-3),0); cv2.imwrite('cut/peafeather.png',(out.clip(0,1)*255).astype(np.uint8))
bg=np.full((H,W,3),(.75,.70,.88)); o=out[...,:3]*a+bg*(1-a); cv2.imwrite('pf.png',(np.hstack([o[:1150],np.pad(o[1150:],((0,0),(0,0),(0,0)))])*255).astype(np.uint8))
