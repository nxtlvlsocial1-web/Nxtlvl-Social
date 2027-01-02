"""What the phone shows while the film says "you're still watching": the film itself as an ad in a feed. Also the clip pictures for the edit timeline.
python build/india_feed.py FRAMES (f_0000.png ... with 0-151, 345, 365 and 392)"""
import os, sys, glob
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
H=os.path.dirname(os.path.abspath(__file__))+"/.."; I=sys.argv[1]; O=H+"/blender/screens/"; W,HH=360,776; Z=3
F=lambda z:ImageFont.truetype(H+"/blender/Rozha-One.ttf",z)
fr=lambda f:ImageEnhance.Brightness(Image.open(f"{I}/f_{f:04d}.png").convert("RGB")).enhance(1.18)
def ui():
    im=Image.new("RGBA",(W*Z,HH*Z),(0,0,0,0)); d=ImageDraw.Draw(im); w=(255,255,255,240); z=lambda *q:tuple(int(v*Z) for v in q)
    for y in range(int(150*Z)): d.line((0,(HH-150)*Z+y,W*Z,(HH-150)*Z+y),fill=(10,2,30,int(150*y/(150*Z))))
    d.ellipse(z(18,660,50,692),fill=(106,16,245,255)); d.text(z(34,676),"n",font=F(22*Z),fill=w,anchor="mm"); d.text(z(60,667),"nxtlvl",font=F(17*Z),fill=w,anchor="lm"); d.text(z(60,686),"Sponsored",font=F(13*Z),fill=(255,255,255,200),anchor="lm")
    x,y=328,440; d.polygon([z(x,y+13),z(x-14,y-2),z(x-13,y-10),z(x-6,y-12),z(x,y-6),z(x+6,y-12),z(x+13,y-10),z(x+14,y-2)],fill=(253,33,156,255))
    y=500; d.rounded_rectangle(z(x-14,y-12,x+14,y+9),7*Z,outline=w,width=3*Z); d.polygon([z(x-6,y+8),z(x-8,y+17),z(x+3,y+9)],fill=w)
    y=560; d.polygon([z(x-14,y-10),z(x+15,y-12),z(x-1,y+13),z(x-4,y+1)],outline=w,width=3*Z)
    d.rounded_rectangle(z(18,722,W-18,727),2*Z,fill=(255,255,255,90)); return im.resize((W,HH),Image.LANCZOS)
U=ui(); SEQ=[146]*6+[151]*2+list(range(4,26))+list(range(60,80))+list(range(104,152))      # holds on the auto, then the three shots again
SEQ=[146+min(5,i//2) for i in range(10)]+list(range(3,25))+list(range(59,79))+list(range(108,131))
for i in range(75):
    im=fr(SEQ[i]); w=int(im.width*HH/im.height); im=im.resize((w,HH),Image.LANCZOS).crop(((w-W)//2,0,(w-W)//2+W,HH)); im.paste(U,(0,0),U); d=ImageDraw.Draw(im); x=18+(W-36)*(5.05+i/30)/28; d.rounded_rectangle((18,722,x,727),2,fill=(255,255,255)); d.ellipse((x-6,718,x+6,731),fill=(255,181,71)); [im.save(f"{O}s_{k:04d}.jpg",quality=92) for k in((1,2,3,4) if i==0 else (i+4,))]
for n,f,(a,b,c) in(("00",24,(.05,.30,.9)),("01",78,(.1,.20,.8)),("02",130,(.05,.34,.9)),("10",345,(.05,.34,.9)),("11",365,(.1,.34,.8))):          # timeline clips: picture, frame, crop (left, top, width)
    im=fr(f); T=f"{H}/blender/pics/clip_{n}.jpg"; w,h=Image.open(T).size; cw=int(im.width*c); im.crop((int(a*im.width),int(b*im.height),int(a*im.width)+cw,int(b*im.height)+int(cw*h/w))).resize((w,h),Image.LANCZOS).save(T,quality=92)
print("feed done")
