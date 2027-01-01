from PIL import Image,ImageDraw,ImageFilter
import numpy as np
def clean(i,lo=70,hi=215):
    a=np.asarray(i.getchannel('A')).astype('float32');a=np.clip((a-lo)/(hi-lo),0,1)*255;i.putalpha(Image.fromarray(a.astype('uint8')));return i
def crop(i):return i.crop(i.getchannel('A').point(lambda v:255 if v>60 else 0).getbbox())
def erase(i,polys):
    m=Image.new('L',i.size,255);d=ImageDraw.Draw(m)
    for p in polys:d.polygon(p,fill=0)
    m=m.filter(ImageFilter.GaussianBlur(1.2));a=np.minimum(np.asarray(i.getchannel('A')),np.asarray(m));i.putalpha(Image.fromarray(a));return i
O=lambda n:Image.open(f'cut/{n}.png').convert('RGBA')
i=O('head');w,h=i.size;i=erase(i,[[(432,1521),(560,1470),(735,1392),(w,1392),(w,h),(432,h)],[(0,1562),(w,1562),(w,h),(0,h)]]);crop(clean(i)).save('cut/head2.png')
i=O('camera');bg=Image.new('RGBA',i.size,(0,0,0,0));d=ImageDraw.Draw(bg);s=i.size[0]/390;d.ellipse([20*s,166*s,66*s,228*s],fill=(14,13,12,255));bg.alpha_composite(i);crop(clean(bg)).save('cut/camera2.png')
i=O('b1');w,h=i.size;i=i.crop((0,0,w,int(h*.868)));crop(clean(i,120,235)).save('cut/b12.png')
i=O('b2');w,h=i.size;i=i.crop((0,0,w,int(h*.836)));crop(clean(i)).save('cut/b22.png')
i=O('b3');w,h=i.size;i=i.crop((0,0,w,int(h*.94)));crop(clean(i)).save('cut/b32.png')
i=O('hand');i=erase(i,[[(0,0),(150,0),(146,150),(112,196),(58,262),(44,285),(0,300)]]);i=clean(i,40,200);crop(i).save('cut/hand2.png')
for n in('b4','tablet','lock','mask','scribe','s4'):crop(clean(O(n))).save(f'cut/{n}2.png')
n=['head2','camera2','s42','scribe2','mask2','b12','b22','b32','b42','tablet2','hand2','lock2'];sh=Image.new('RGB',(4*400,3*420),'#8fb');
for k,x in enumerate(n):
    t=O(x);print(x,t.size,end=' ');t.thumbnail((390,410));sh.paste(t,(k%4*400,k//4*420),t)
sh.save('x/cut2.png')
