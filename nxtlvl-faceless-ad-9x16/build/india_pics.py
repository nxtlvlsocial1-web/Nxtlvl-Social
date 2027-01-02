"""Textures drawn here for the India film: rangoli, saree silk, number plate, script page. python build/india_pics.py"""
import os, json, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H=os.path.dirname(os.path.abspath(__file__))+"/.."; P=H+"/blender/pics/"; SC=H+"/blender/screens/"; os.makedirs(P,exist_ok=True); os.makedirs(SC,exist_ok=True)
F=lambda z:ImageFont.truetype(H+"/blender/Bricolage-800.ttf",z); rng=np.random.default_rng(5)
# ---------- rangoli: coloured powder, sixteen-fold ----------
N=2000; im=Image.new("RGBA",(N,N),(0,0,0,0)); d=ImageDraw.Draw(im); C=N/2
WHT,PNK,ORG,YEL,VIO,MAG=(255,246,236,255),(253,33,156,255),(255,122,20,255),(255,196,40,255),(120,40,255,255),(190,0,140,255)
def petal(r0,r1,w,a,col,k=1.0):
    q=[]; 
    for i in range(41):
        u=i/40; q.append((r0+(r1-r0)*u,w*math.sin(math.pi*u**k)))
    pts=[(r,y) for r,y in q]+[(r,-y) for r,y in q[::-1]]; ca,sa=math.cos(a),math.sin(a); return [(C+r*ca-y*sa,C+r*sa+y*ca) for r,y in pts],col
def ring(r,w,col): d.ellipse((C-r,C-r,C+r,C+r),outline=col,width=w)
def draw(x): d.polygon(x[0],fill=x[1])
def dots(r,n,s,col,off=0):
    for i in range(n): a=2*math.pi*(i+off)/n; x,y=C+r*math.cos(a),C+r*math.sin(a); d.ellipse((x-s,y-s,x+s,y+s),fill=col)
for i in range(16): draw(petal(640,985,92,2*math.pi*i/16,WHT,.8)); draw(petal(655,960,74,2*math.pi*i/16,VIO,.8)); draw(petal(660,890,44,2*math.pi*i/16,PNK,.8)); draw(petal(665,800,18,2*math.pi*i/16,WHT,.8))
dots(950,16,17,YEL,.5); dots(890,16,11,WHT,.5)
d.ellipse((C-672,C-672,C+672,C+672),fill=WHT); d.ellipse((C-655,C-655,C+655,C+655),fill=ORG); d.ellipse((C-590,C-590,C+590,C+590),fill=WHT); d.ellipse((C-576,C-576,C+576,C+576),fill=MAG); dots(622,48,13,WHT)
for i in range(16): draw(petal(300,574,66,2*math.pi*(i+.5)/16,WHT,.85)); draw(petal(310,556,52,2*math.pi*(i+.5)/16,YEL,.85)); draw(petal(320,500,26,2*math.pi*(i+.5)/16,ORG,.85))
d.ellipse((C-345,C-345,C+345,C+345),fill=WHT); d.ellipse((C-330,C-330,C+330,C+330),fill=VIO); dots(300,32,10,WHT)
for i in range(8): draw(petal(40,285,70,2*math.pi*i/8,WHT,.9)); draw(petal(50,268,55,2*math.pi*i/8,PNK,.9)); draw(petal(60,210,24,2*math.pi*i/8,YEL,.9))
d.ellipse((C-92,C-92,C+92,C+92),fill=WHT); d.ellipse((C-78,C-78,C+78,C+78),fill=ORG)
a=np.asarray(im).astype(float); n1=rng.normal(0,1,(N,N)); gx,gy=(np.asarray(Image.fromarray(rng.normal(0,1,(N//8,N//8)).astype(np.float32)).resize((N,N),Image.BICUBIC))*3.2 for _ in(0,1))      # hand-laid edges, powder grain
yy,xx=np.mgrid[0:N,0:N]; a=a[np.clip(yy+gy,0,N-1).astype(int),np.clip(xx+gx,0,N-1).astype(int)]; a[...,:3]*=(1+.10*n1)[...,None]; a[...,3]*=(n1>-2.1); Image.fromarray(a.clip(0,255).astype(np.uint8)).save(P+"rangoli.png")
# ---------- saree silk: small gold motifs on the field, a woven zari border along the bottom ----------
W=1536; m=Image.new("L",(W,W),0); d=ImageDraw.Draw(m)
def buti(x,y,s):
    for i in range(6): a=math.pi/3*i; d.ellipse((x+s*.62*math.cos(a)-s*.3,y+s*.62*math.sin(a)-s*.3,x+s*.62*math.cos(a)+s*.3,y+s*.62*math.sin(a)+s*.3),fill=235)
    d.ellipse((x-s*.24,y-s*.24,x+s*.24,y+s*.24),fill=0)
for j in range(8):
    for i in range(8): buti(96+192*i+(96 if j%2 else 0),70+132*j,24)
B=1100; d.rectangle((0,B-20,W,W),fill=0); d.rectangle((0,B,W,B+18),fill=255); d.rectangle((0,B+36,W,B+300),fill=210); d.rectangle((0,B+318,W,B+336),fill=255); d.rectangle((0,B+360,W,W),fill=245)
for i in range(16):
    x=48+96*i; d.polygon([(x-44,B+290),(x,B+70),(x+44,B+290)],fill=0); d.polygon([(x-26,B+286),(x,B+140),(x+26,B+286)],fill=255); d.ellipse((x-9,B+218,x+9,B+250),fill=0); d.ellipse((x+38,B+62,x+58,B+82),fill=0)
g=np.asarray(m.filter(ImageFilter.GaussianBlur(1))).astype(float)*(.86+.14*np.sin(np.arange(W)*1.9))[None]; Image.fromarray(g.clip(0,255).astype(np.uint8)).save(P+"zari.png")
# ---------- number plate ----------
m=Image.new("RGB",(640,300),(250,200,30)); d=ImageDraw.Draw(m); d.rounded_rectangle((10,10,630,290),26,outline=(20,14,10),width=10); d.text((320,98),"NXTLVL",font=F(118),fill=(20,14,10),anchor="mm"); d.text((320,212),"AI",font=F(104),fill=(20,14,10),anchor="mm"); m.save(P+"plate.png")
# ---------- the script page, typed in 0.75 s: this ad's own script ----------
PW_,PH_=720,936; LN=[("SHOT 1",1),("This chai isn't real.",0),("SHOT 2",1),("These jhumkas",0),("aren't real.",0),("SHOT 3",1),("Even this auto.",0)]; TIPS=[]
def page(q):
    im=Image.new("RGB",(PW_,PH_),(246,241,248)); d=ImageDraw.Draw(im); left=int(round(q*sum(len(l) for l,_ in LN))); tip=(70,112)
    for j,(l,h) in enumerate(LN):
        y=70+j*116
        if left<=0: break
        g=l[:left]; left-=len(l); f=F(42 if h else 58)
        if h: d.rounded_rectangle((52,y-4,70+d.textlength(g,f)+18,y+62),16,fill=(106,16,245) if j%4==0 else (253,33,156)); d.text((70,y+2),g,font=f,fill=(255,255,255))
        else: d.text((58,y-6),g,font=f,fill=(24,8,48))
        tip=(62+d.textlength(g,f)+(18 if h else 4),y+56)
    TIPS.append([tip[0]/PW_-.5,.5-tip[1]/PH_]); return im
for i in range(31): page(min(1,max(0,(i/30-.06)/.76))).save(f"{SC}p_{i+1:04d}.png")
json.dump(TIPS,open(f"{SC}tips.json","w")); print("pictures done")
