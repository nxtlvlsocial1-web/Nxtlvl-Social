"""Textures drawn here for the India film: rangoli, saree silk, number plate, script page. python build/india_pics.py"""
import os, json, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H=os.path.dirname(os.path.abspath(__file__))+"/.."; P=H+"/blender/pics/"; SC=H+"/blender/screens/"; os.makedirs(P,exist_ok=True); os.makedirs(SC,exist_ok=True)
F=lambda z:ImageFont.truetype(H+"/blender/Rozha-One.ttf",z); rng=np.random.default_rng(5)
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
# ---------- hand-painted borders: folk bands for the clay cup, truck art for the auto ----------
def brush(im,amp=2.2,sd=3):
    a=np.asarray(im); h,w=a.shape[:2]; r=np.random.default_rng(sd); g=[np.asarray(Image.fromarray(r.normal(0,1,(h//14+2,w//14+2)).astype(np.float32)).resize((w,h),Image.BICUBIC))*amp for _ in(0,1)]; yy,xx=np.mgrid[0:h,0:w]; return Image.fromarray(a[np.clip(yy+g[0],0,h-1).astype(int),(xx+g[1]).astype(int)%w])
def leafp(x,y,a,l,w,k=.8): ca,sa=math.cos(a),math.sin(a); q=[(l*t,w*math.sin(math.pi*t**k)) for t in np.linspace(0,1,22)]; return [(x+ca*u-sa*v,y+sa*u+ca*v) for u,v in q+[(u,-v) for u,v in q[::-1]]]
W_,H_=3600,620; im=Image.new("RGBA",(W_,H_),(0,0,0,0)); d=ImageDraw.Draw(im); CR,OC=(255,240,214,255),(255,186,60,255)
for y,w in((16,13),(52,6),(560,6),(590,13)): d.rectangle((0,y,W_,y+w),fill=CR)
for i in range(72): x=25+50*i; d.ellipse((x-9,82-9,x+9,82+9),fill=OC); d.polygon([(x-25,546),(x,508),(x+25,546)],fill=CR)
for i in range(12):                                                                       # lotus, and a paisley between each pair
    x=150+300*i; y=330
    for a in(-90,-122,-58,-152,-28): d.polygon(leafp(x,y+58,math.radians(a),132 if a==-90 else 118,25),fill=CR); d.polygon(leafp(x,y+44,math.radians(a),92 if a==-90 else 80,11),fill=(168,52,20,255))
    d.arc((x-74,y+14,x+74,y+104),15,165,fill=CR,width=9); [d.ellipse((x+k*26-6,y+112,x+k*26+6,y+124),fill=OC) for k in(-2,-1,0,1,2)]
    x+=150; [d.polygon(leafp(x,y+34,math.pi*k/4,62,13),fill=CR) for k in range(8)]; d.ellipse((x-15,y+19,x+15,y+49),fill=OC); d.polygon(leafp(x,y-40,-math.pi/2,62,15),fill=CR); d.ellipse((x-7,y-128,x+7,y-114),fill=OC)
brush(im,3.0).save(P+"clay_paint.png")
W_,H_=1600,400; im=Image.new("RGBA",(W_,H_),(176,16,44,255)); d=ImageDraw.Draw(im); IV,GR,BL,YE=(255,246,226,255),(10,122,74,255),(28,66,176,255),(255,196,30,255)
for y in(0,352): d.rectangle((0,y,W_,y+48),fill=IV)
for i in range(32): x=25+50*i; c=(BL,GR)[i%2]; d.polygon([(x-25,0),(x+25,0),(x,42)],fill=c); d.polygon([(x-25,400),(x+25,400),(x,358)],fill=c)
for i in range(4):
    x=200+400*i; y=200
    for k in range(12): d.polygon(leafp(x,y,math.pi*k/6,112,23),fill=(IV,YE)[k%2])
    d.ellipse((x-36,y-36,x+36,y+36),fill=(236,60,20,255)); d.ellipse((x-17,y-17,x+17,y+17),fill=YE)
    x+=200; [d.polygon(leafp(x+sg*6,y,(0 if sg>0 else math.pi)+b,88,21),fill=c) for sg in(1,-1) for b,c in((-.62,GR),(.62,GR),(0,YE))]; d.ellipse((x-17,y-17,x+17,y+17),fill=IV)
brush(im,1.6,8).save(P+"truck.png")
# ---------- number plate, hand-lettered like truck art ----------
def shade(d,xy,t,f,top,sh,k): [d.text((xy[0]+i,xy[1]+i),t,font=f,fill=sh,anchor="mm") for i in range(k,0,-1)]; d.text(xy,t,font=f,fill=top,anchor="mm",stroke_width=0)
m=Image.new("RGB",(1280,600),(255,202,26)); d=ImageDraw.Draw(m); d.rounded_rectangle((18,18,1262,582),50,outline=(150,10,36),width=20); d.rounded_rectangle((50,50,1230,550),34,outline=(10,112,66),width=8)
for x in(150,1130): [d.polygon(leafp(x,418,math.pi*k/4,62,15),fill=((196,16,50),(28,66,176))[k%2]) for k in range(8)]; d.ellipse((x-15,403,x+15,433),fill=(255,246,226))
shade(d,(640,196),"NXTLVL",F(262),(176,10,40),(40,10,20),9); shade(d,(640,420),"AI  0001",F(190),(20,52,150),(30,12,30),7); m.save(P+"plate.png")
# ---------- the script page, typed in 0.75 s: this ad's own script ----------
PW_,PH_=720,936; LN=[("SHOT 1",1),("This chai isn't real.",0),("SHOT 2",1),("These jhumkas",0),("aren't real.",0),("SHOT 3",1),("Even this auto.",0)]; TIPS=[]
PAPER=Image.new("RGB",(PW_,PH_),(255,246,228)); d=ImageDraw.Draw(PAPER); d.rounded_rectangle((16,16,PW_-16,PH_-16),24,outline=(196,140,40),width=5); d.rounded_rectangle((28,28,PW_-28,PH_-28),18,outline=(176,10,60),width=3)
for cx,cy,a0 in((28,28,0),(PW_-28,28,90),(PW_-28,PH_-28,180),(28,PH_-28,270)): [d.polygon(leafp(cx,cy,math.radians(a0+b),56,9),fill=(196,140,40) if k%2 else (176,10,60)) for k,b in enumerate((8,30,60,82))]
def page(q):
    im=PAPER.copy(); d=ImageDraw.Draw(im); left=int(round(q*sum(len(l) for l,_ in LN))); tip=(70,112)
    for j,(l,h) in enumerate(LN):
        y=70+j*116
        if left<=0: break
        g=l[:left]; left-=len(l); f=F(44 if h else 68)
        if h: d.rounded_rectangle((52,y-4,70+d.textlength(g,f)+18,y+62),16,fill=(176,10,60) if j%4==0 else (196,120,16)); d.text((70,y+2),g,font=f,fill=(255,255,255))
        else: d.text((62,y-14),g,font=f,fill=(64,10,40))
        tip=(62+d.textlength(g,f)+(18 if h else 4),y+56)
    TIPS.append([tip[0]/PW_-.5,.5-tip[1]/PH_]); return im
for i in range(31): page(min(1,max(0,(i/30-.06)/.76))).save(f"{SC}p_{i+1:04d}.png")
json.dump(TIPS,open(f"{SC}tips.json","w")); print("pictures done")
