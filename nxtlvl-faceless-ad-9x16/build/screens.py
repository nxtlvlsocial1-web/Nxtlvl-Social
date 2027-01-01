"""What the phone shows, 30 fps from 4.5 s: dull clips being swiped, then the coloured rings. python screens.py <outdir>"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
O=sys.argv[1]; os.makedirs(O,exist_ok=True); W,H=360,776; T0,T1,FPS=4.5,13.8,30
NEON=["#0A0039","#1300CA","#7D02FC","#D901ED","#FD219C","#FE8985","#FEC49D"]; pal=np.array([[int(c[i:i+2],16) for i in(1,3,5)] for c in NEON],float)
def clip(k):
    rng=np.random.default_rng(k+3); y=np.linspace(0,1,H)[:,None]; base=[92,78,104,84][k]; a=np.repeat(base+(38*(1-y) if k%2 else 30*y),W,1)
    im=Image.fromarray(np.stack([a*.99,a,a*1.03],2).clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
    if k==0: d.rectangle((0,500,W,H),fill=(70,70,73)); d.rounded_rectangle((120,360,236,505),14,fill=(128,128,132)); d.arc((214,390,276,470),-90,90,fill=(128,128,132),width=13); d.ellipse((120,346,236,376),fill=(106,106,110))   # the plain cup
    if k==1: [d.rectangle((40+i*74,620-h,92+i*74,620),fill=(128,128,131)) for i,h in enumerate((90,150,120,210))]; d.line((20,622,340,622),fill=(140,140,143),width=3)
    if k==2: d.rounded_rectangle((60,250,300,520),10,fill=(132,132,136)); [d.rectangle((84,290+i*34,84+w,302+i*34),fill=(98,98,102)) for i,w in enumerate((190,160,180,120,170))]
    if k==3: d.polygon([(0,560),(120,360),(210,480),(280,400),(W,560)],fill=(112,112,116)); d.rectangle((0,560,W,H),fill=(74,74,77))
    im=im.filter(ImageFilter.GaussianBlur(.8)); d=ImageDraw.Draw(im)
    for i in range(3): d.ellipse((312,440+i*56,338,466+i*56),outline=(176,176,180),width=3)
    d.rounded_rectangle((20,690,190,702),6,fill=(170,170,174)); d.rounded_rectangle((20,714,140,724),5,fill=(146,146,150)); return im
C=[clip(k) for k in range(4)]; [c.save(f"{O}/clip{k}.png") for k,c in enumerate(C)]
SW=[5.3,5.95,6.5]
def feed(t):
    p=sum(1-(1-min(1,max(0,(t-s)/.28)))**3 for s in SW); k=min(3,int(p)); f=p-k; im=Image.new("RGB",(W,H)); im.paste(C[k],(0,int(-f*H)))
    if f>0 and k<3: im.paste(C[k+1],(0,int((1-f)*H)))
    return np.asarray(im).astype(float)
yy,xx=np.mgrid[0:H,0:W]; X=(xx-W/2)/W; Y=(yy-H*.62)/W
def rings(t):
    r=np.sqrt(X**2+(Y*.94)**2)/1.28; n=12; u=r*n-(t-7.5)*1.5; b=np.floor(u); f=u-b; k=np.clip((b+(t-7.5)*1.5+.5)/n,0,1)   # bands drift outwards
    k=(1-k)*(len(pal)-1); i=np.clip(k.astype(int),0,5); g=(k-i)[...,None]; c=pal[i]*(1-g)+pal[i+1]*g
    sh=1-.34*np.exp(-f*7)+.10*np.exp(-(1-f)*9); return (c*sh[...,None]).clip(0,255)
n=int(round((T1-T0)*FPS))
for i in range(n):
    t=T0+i/FPS; a=feed(min(t,7.49)) if t<7.9 else None
    if t>=7.45:
        q=rings(t); R=np.sqrt(X**2+Y**2); e=max(0,(t-7.45)/.4); m=np.clip((e*1.9-R)/.06,0,1)[...,None]; rim=np.exp(-((e*1.9-R)/.05)**2)[...,None]*(1 if e<1 else 0)
        a=(a if a is not None else q)*(1-m)+q*m+rim*np.array([235,190,255]); 
    Image.fromarray(a.clip(0,255).astype(np.uint8)).save(f"{O}/s_{i+1:04d}.png")
print(n,"screens")
