"""Contact sheets: python sheet.py <frames dir> <out prefix> <cols> <width> <per sheet>"""
import sys,glob
from PIL import Image,ImageDraw
d,o,c,w,n=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]); fs=sorted(glob.glob(d+"/f_*.png")); h=w*16//9
for k in range(0,len(fs),n):
    g=fs[k:k+n]; im=Image.new("RGB",(c*w,-(-len(g)//c)*h))
    for i,f in enumerate(g): t=Image.open(f).convert("RGB").resize((w,h)); ImageDraw.Draw(t).text((3,2),f"{int(f[-8:-4])/30:.2f}",fill=(255,255,0)); im.paste(t,(i%c*w,i//c*h))
    im.save(f"{o}_{k//n}.jpg",quality=88)
print(len(fs),"frames")
