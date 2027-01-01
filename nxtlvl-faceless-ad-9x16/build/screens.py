"""What the phone shows, 30 fps from 4.5 s: dull clips being swiped, then the coloured rings. python screens.py <outdir>"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
O=sys.argv[1]; os.makedirs(O,exist_ok=True); W,H=360,776; T0,T1,FPS=4.5,13.8,30
NEON=["#0A0039","#1300CA","#7D02FC","#D901ED","#FD219C","#FE8985","#FEC49D"]; pal=np.array([[int(c[i:i+2],16) for i in(1,3,5)] for c in NEON],float)
import json
from PIL import ImageFont, ImageEnhance
HD=os.path.dirname(os.path.abspath(__file__))+"/.."; fnt=fnt0=lambda z,w:(lambda f:(f.set_variation_by_axes([w]),f)[1])(ImageFont.truetype(HD+"/assets/fonts/montserrat.ttf",z))
CAP=[("new cake in the shop","3"),("chair available now","5"),("perfume, dm for price","2"),("our coffee","4")]
def clip(k):                                            # the product, badly filmed: flat colour, tilted, a caption nobody reads
    im=Image.open(HD+f"/blender/pics/dull{k}.jpg"); im=ImageEnhance.Color(im).enhance(.55); im=ImageEnhance.Contrast(im).enhance(.82); return ImageEnhance.Brightness(im).enhance(1.12)
UI={}
def ui(im,k,t):                                          # drawn once at 3x so the icons are smooth
    if k not in UI: UI[k]=icons(k)
    im.paste(UI[k],(0,0),UI[k]); d=ImageDraw.Draw(im); d.rectangle((0,750,int(W*min(.12,.10*max(0,t))),753),fill=(255,255,255)); return im
def icons(k):
    Z=3; im=Image.new("RGBA",(W*Z,H*Z),(0,0,0,0)); d0=ImageDraw.Draw(im); sc=lambda q:[tuple(v*Z for v in c) for c in q] if isinstance(q,list) else tuple(v*Z for v in q)
    class D:
        def __getattr__(s,n): return lambda q,*a,**b:getattr(d0,n)(sc(q),*[v*Z if not isinstance(v,str) else v for v in a],**{**b,**({'width':b['width']*Z} if 'width' in b else {})})
    d=D(); fnt=lambda z,w:fnt0(z*Z,w); w=(255,255,255,225); cap,n=CAP[k]; d.rectangle((0,660,W,H),fill=(0,0,0,70))
    d.ellipse((18,668,46,696),fill=(190,190,186,255)); d.text((54,672),"yourbrand",font=fnt(17,700),fill=w); d.text((18,706),cap,font=fnt(17,500),fill=w)
    x,y=326,470; d.polygon([(x,y+13),(x-14,y-2),(x-13,y-10),(x-6,y-12),(x,y-6),(x+6,y-12),(x+13,y-10),(x+14,y-2)],outline=w,width=3); d.text((x,y+27),n,font=fnt(15,700),fill=w,anchor="mm")
    y=540; d.rounded_rectangle((x-14,y-12,x+14,y+9),7,outline=w,width=3); d.polygon([(x-6,y+8),(x-8,y+16),(x+3,y+9)],fill=w); d.text((x,y+29),"0",font=fnt(15,700),fill=w,anchor="mm")
    y=612; d.polygon([(x-14,y-10),(x+15,y-12),(x-1,y+13),(x-4,y+1)],outline=w,width=3)
    d.rectangle((0,750,W,753),fill=(255,255,255,70)); return im.resize((W,H),Image.LANCZOS)
def live(k,t):                                          # a shaky hand holds the phone that filmed it
    f=D_[k]; x=26+9*np.sin(t*2.1+k)+4*np.sin(t*5.3+k*2); y=60+12*np.sin(t*1.7+k*1.3)+4*np.sin(t*6.1); z=1+.02*np.sin(t*1.3+k); w_,h_=W*z,H*z; return ui(f.transform((W,H),Image.AFFINE,(z,0,x,0,z,y),Image.BICUBIC),k,t-([4.6]+SW)[k])
D_=[clip(k) for k in range(4)]; SW=[5.3,5.95,6.5]
C=[live(k,([4.6]+SW)[k]+.6) for k in range(4)]; [c.save(f"{O}/clip{k}.png") for k,c in enumerate(C)]
SW=[5.3,5.95,6.5]
def feed(t):
    p=sum(1-(1-min(1,max(0,(t-s)/.28)))**3 for s in SW); k=min(3,int(p)); f=p-k; im=Image.new("RGB",(W,H)); im.paste(live(k,t),(0,int(-f*H)))
    if f>0 and k<3: im.paste(live(k+1,t),(0,int((1-f)*H)))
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
# the script page: the real script of this ad, typed in 0.75 s. Frames start at 13.5 s.
PW_,PH_=720,936; B=lambda z:fnt(z,700); LN=[("SCENE 1",1),("None of this is real.",0),("No camera. No actors.",0),("No shoot.",0),("SCENE 2",1),("You're still watching.",0),("Send us your idea.",0)]
TIPS=[]
def page(q):
    im=Image.new("RGB",(PW_,PH_),(246,241,248)); d=ImageDraw.Draw(im); tot=sum(len(l) for l,_ in LN); left=int(round(q*tot)); tip=(70,112); last=False
    for j,(l,h) in enumerate(LN):
        y=70+j*116; 
        if left<=0: break
        g=l[:left]; left-=len(l); f=B(44 if h else 52)
        if h: d.rounded_rectangle((52,y-4,70+d.textlength(g,f)+18,y+62),16,fill=(106,16,245) if j==0 else (253,33,156)); d.text((70,y+2),g,font=f,fill=(255,255,255))
        else: d.text((58,y),g,font=f,fill=(24,8,48))
        tip=(62+d.textlength(g,f)+(18 if h else 4),y+56)
    TIPS.append([tip[0]/PW_-.5,.5-tip[1]/PH_]); return im
for i in range(31): page(min(1,max(0,(i/30-.06)/.76))).save(f"{O}/p_{i+1:04d}.png")
json.dump(TIPS,open(f"{O}/tips.json","w"))
