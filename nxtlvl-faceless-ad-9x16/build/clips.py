"""Pictures on the timeline: two video tracks with frames of this film, one sound track. python clips.py <folder with 0.55 1.75 2.72 10.9 and cake pngs>"""
import sys,os,numpy as np
from PIL import Image,ImageDraw
I=sys.argv[1]; O=os.path.dirname(os.path.abspath(__file__))+"/../blender/pics"; H=180; rng=np.random.default_rng(4)
def strip(src,wd,n,cy,zoom):
    W=int((wd-.022)/.178*H); im=Image.open(f"{I}/{src}.png").convert("RGB"); w,h=im.size; out=Image.new("RGB",(W,H),(10,2,30)); tw=W/n; cw=w*zoom; ch=cw*H/tw
    a=im.crop((int(w/2-cw/2),int(h*cy-ch/2),int(w/2+cw/2),int(h*cy+ch/2))).resize((int(tw)-3,H),Image.LANCZOS)
    for k in range(n): out.paste(a,(int(k*tw)+1,0))
    return out
def wave(wd,a,b):
    W=int((wd-.022)/.178*H); im=Image.new("RGB",(W,H),a); d=ImageDraw.Draw(im); n=W//11; e=np.abs(np.sin(np.arange(n)*.55+wd*9))*.6+.4*rng.random(n)
    for k in range(n): h=8+e[k]*62; d.rounded_rectangle((k*11+3,H/2-h,k*11+9,H/2+h),3,fill=b)
    return im
C={"00":strip("t_0.55",.28,2,.56,.72),"01":strip("t_1.75",.30,2,.63,.62),"02":strip("t_2.72",.30,2,.32,.8),"10":strip("t_10.9",.46,2,.55,.95),"11":strip("t_cake",.44,2,.58,.95),
 "20":wave(.22,(106,16,245),(233,210,255)),"21":wave(.32,(253,33,156),(255,226,241)),"22":wave(.34,(30,34,224),(205,214,255))}
for k,v in C.items(): v.save(f"{O}/clip_{k}.jpg",quality=92)
