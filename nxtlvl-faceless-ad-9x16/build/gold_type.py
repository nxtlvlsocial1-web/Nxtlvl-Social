"""Headline lettering made like jewellery: polished gold rim, engraved groove, a row of tiny beads, and a pearl or ruby enamel face.
python build/gold_type.py  ->  assets/type/*.png (one picture per word, 1.5x size) + assets/type/type.json (widths, heights, baselines)
Set in Rozha One (Indian Type Foundry, OFL). Shading: the distance to the letter's edge gives a height, the height gives a normal, the normal looks up a metal reflection."""
import os, sys, json, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
H=os.path.dirname(os.path.abspath(__file__))+"/.."; O=H+"/assets/type/"; os.makedirs(O,exist_ok=True); K=3; OUT=1.5      # K: working size, OUT: saved size (x the size on screen)
h2=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)],float)/255
def ramp(x,stops):
    p=[s[0] for s in stops]; c=np.array([h2(s[1]) for s in stops]); return np.stack([np.interp(x,p,c[:,i]) for i in range(3)],-1)
GOLD=[(-1,"#3A1604"),(-.62,"#7A3A08"),(-.30,"#C77A16"),(-.06,"#7C3D08"),(.02,"#F2B23A"),(.26,"#FFD873"),(.46,"#FFF6D2"),(.60,"#FFE08A"),(.80,"#E39A22"),(1,"#FFEFB8")]
def normals(h,k=1): gy,gx=np.gradient(cv2.GaussianBlur(h.astype(np.float32),(0,0),K*.35)); n=np.dstack([-gx*k,-gy*k,np.ones_like(h)]); return n/np.linalg.norm(n,axis=2,keepdims=True)
def metal(n,yy): return ramp(np.clip(-n[...,1]*.86-n[...,0]*.34+.16*np.sin(yy*5+n[...,0]*2.2)*(1-n[...,2]),-1,1)+.12*(n[...,2]>.995),GOLD)
def over(a,rgb,al): al=np.clip(al,0,1)[...,None]; A=al+a[...,3:]*(1-al); a[...,:3]=np.where(A>1e-5,(rgb*al+a[...,:3]*a[...,3:]*(1-al))/np.maximum(A,1e-5),0); a[...,3:]=A
sm=lambda e0,e1,x:np.clip((x-e0)/(e1-e0),0,1)**2*(3-2*np.clip((x-e0)/(e1-e0),0,1))
def jewel(mask,size,face):
    """mask: float 0-1 at K times size; size: type size in screen pixels (details scale with it)"""
    u=K*size/150; m8=(mask>.5).astype(np.uint8); sd=cv2.distanceTransform(m8,cv2.DIST_L2,5)-cv2.distanceTransform(1-m8,cv2.DIST_L2,5)+(mask-.5)*.9*((mask>.02)&(mask<.98))
    hh,ww=mask.shape; yy=np.linspace(-1,1,hh)[:,None]*np.ones((1,ww)); im=np.zeros((hh,ww,4)); aa=K*.5; OUTR=2.6*u
    body=sm(-OUTR-aa,-OUTR+aa,sd)
    sh=cv2.GaussianBlur(np.roll(body,int(13*u),0).astype(np.float32),(0,0),9*u); over(im,np.ones((hh,ww,3))*h2("#12022E"),sh*.62)
    dep=int(7*u)                                                         # the thickness of the letter, seen from slightly above
    for i in range(dep,0,-1): over(im,np.ones((hh,ww,3))*(h2("#4A1E05")*(1-i/dep)+h2("#1E0730")*(i/dep))*(.9+.5*(i%int(2.4*u+1)==0)),np.roll(body,i,0))
    w=7.0*u; q=np.clip((sd+OUTR)/w,0,1); rim=np.sqrt(np.clip(1-(2*q-1)**2,0,1))*w*.52; n=normals(rim); over(im,metal(n,yy),body)           # half-round polished rim
    e0=w-OUTR; fm=sm(e0-aa,e0+aa,sd)                                                                                                          # inside the rim
    inner=np.clip(sd-e0,0,None)
    if face=="pearl": f=ramp(yy,[(-1,"#FFFFFF"),(-.1,"#FFF6E4"),(.35,"#FBE3C4"),(1,"#F1C79A")])
    elif face=="ruby": f=ramp(yy,[(-1,"#FF3D86"),(-.25,"#E3105F"),(.35,"#B00048"),(1,"#7A0036")])
    else: f=ramp(yy,[(-1,"#FFF3C4"),(-.2,"#FFD565"),(.3,"#F6AE2B"),(1,"#D9801A")])
    dome=np.sqrt(np.clip(1-(1-np.clip(inner/(13*u),0,1))**2,0,1))*13*u*.34; nf=normals(dome); lt=np.clip(-nf[...,0]*.45-nf[...,1]*.8+nf[...,2]*.35,0,1); f=f*(.74+.52*lt)[...,None]+(np.clip(lt-.80,0,1)*2.4)[...,None]*(1 if face!="gold" else .6)
    f*=(1-.55*np.exp(-(inner/(2.0*u))**2))[...,None]; over(im,np.clip(f,0,1),fm)                                                                # dark engraved groove along the rim
    # beads: small gold grains set along the inside, only where the stroke is wide enough to hold them
    lev=e0+4.6*u; r=1.9*u; wide=cv2.dilate((sd>lev+4.2*u).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(11*u)|1,)*2)); cs,_=cv2.findContours((sd>lev).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
    R=int(r*1.7)+2; gy,gx=np.mgrid[-R:R+1,-R:R+1]; rr=np.hypot(gx,gy)/r; nz=np.sqrt(np.clip(1-rr**2,0,1)); nb=np.dstack([gx/r,gy/r,nz]); bc=np.clip(ramp(np.clip(-nb[...,1]*.8-nb[...,0]*.35+.15,-1,1),GOLD if face!="gold" else [(-1,"#4A0018"),(0,"#C00048"),(.4,"#FF4C8C"),(.7,"#FFE1EC"),(1,"#FF7AAA")]),0,1); ba=np.clip((1-rr)*r/1.2,0,1); bs=np.exp(-np.clip(rr-.6,0,None)**2*6)*.55
    for c in cs:
        c=c[:,0].astype(float)
        if len(c)<12*u: continue
        s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[c,c[:1]],axis=0).T))]; cnt=max(3,int(s[-1]/(5.4*u))); at=np.linspace(0,s[-1],cnt,endpoint=False); X=np.interp(at,s,np.r_[c[:,0],c[0,0]]); Y=np.interp(at,s,np.r_[c[:,1],c[0,1]])
        for x,y in zip(X.round().astype(int),Y.round().astype(int)):
            if not(R<x<ww-R-1 and R<y<hh-R-1) or not wide[y,x]: continue
            t=im[y-R:y+R+1,x-R:x+R+1]; over(t,np.zeros((2*R+1,2*R+1,3))+h2("#4A1605" if face!="gold" else "#6A2A04"),bs*.8); over(t,bc,ba)
    return im
def save(im,name,size=None):
    p=np.dstack([im[...,:3]*im[...,3:],im[...,3]]).astype(np.float32); p=cv2.resize(p,None,fx=OUT/K,fy=OUT/K,interpolation=cv2.INTER_AREA); a=p[...,3:]; c=np.where(a>1e-4,p[...,:3]/np.maximum(a,1e-4),0); Image.fromarray((np.dstack([c,a]).clip(0,1)*255+.5).astype(np.uint8)).save(O+name+".png",optimize=True); return p.shape[1]/OUT,p.shape[0]/OUT
def word(s,size,face):
    f=ImageFont.truetype(H+"/blender/Rozha-One.ttf",size*K); pad=int(size*K*.22); tr=size*K*.012; adv=sum(f.getlength(c) for c in s)+tr*(len(s)-1); m=Image.new("L",(int(f.getlength(s)+tr*len(s))+2*pad,int(size*K*1.15)+2*pad),0); d=ImageDraw.Draw(m); x=pad
    for i,c in enumerate(s): d.text((x,pad+size*K*.92),c,font=f,fill=255,anchor="ls"); x+=(f.getlength(s[:i+2])-f.getlength(s[:i+1]) if i+1<len(s) else 0)+tr+(f.getlength(c)-f.getlength(c) if 0 else 0); x=pad+f.getlength(s[:i+1])+tr*(i+1)
    return jewel(np.asarray(m,float)/255,size,face),pad/K
def flourish():
    """a lotus between two curling vines, under the headline"""
    W,Hh=560*K,90*K; m=Image.new("L",(W,Hh),0); d=ImageDraw.Draw(m); cx,cy=W/2,Hh*.60
    def leaf(x,y,a,l,w,c=0): p=[(l*t,w*math.sin(math.pi*t**.8)*s+c*l*math.sin(math.pi*t)) for s in(1,-1) for t in(np.linspace(0,1,24) if s==1 else np.linspace(1,0,24))]; ca,sa=math.cos(a),math.sin(a); d.polygon([(x+ca*u-sa*v,y+sa*u+ca*v) for u,v in p],fill=255)
    for a,l in((-90,40),(-128,36),(-52,36),(-160,32),(-20,32)): leaf(cx,cy+6*K,math.radians(a),l*K,7.5*K)
    for s in(1,-1):
        pts=[(cx+s*(40+4.2*i)*K,cy+(7*math.sin(i*.155))*K*(1-i/90)) for i in range(52)]
        for i,(x,y) in enumerate(pts): r=(3.6-.045*i)*K*.62+.5*K; d.ellipse((x-r,y-r,x+r,y+r),fill=255)
        for i,sg in((6,-1),(13,1),(20,-1),(27,1),(34,-1),(41,1)): leaf(*pts[i],math.radians(sg*48 if s==1 else 180-sg*48),(19-.2*i)*K,4.6*K,.10*sg*s)
        x,y=pts[-1]; d.ellipse((x-4*K,y-4*K,x+4*K,y+4*K),fill=255)
    return jewel(np.asarray(m,float)/255,70,"gold")
def boxed():
    """the sign inside the empty product box: three stacked lines on one transparent picture"""
    L=[("Your",150,"pearl"),("product",126,"pearl"),("here",92,"pearl")]; c=np.zeros((int(430*K),int(620*K),4)); y=0
    for s,z,f in L:
        im,pad=word(s,z,f); h,w=im.shape[:2]; x=(c.shape[1]-w)//2; y0=int(y*K); t=c[y0:y0+h,x:x+w]; over(t,im[:t.shape[0],:,:3],im[:t.shape[0],:,3]); y+=z*.97
    save(c,"box")
if __name__=="__main__":
    WORDS=json.load(open(H+"/build/words.json")); only=sys.argv[1:]; J={}
    from concurrent.futures import ProcessPoolExecutor as E
    def one(a): i,(s,size,face)=a; im,pad=word(s,size,face); return f"w{i:02d}",dict(zip(("w","h"),save(im,f"w{i:02d}")),pad=pad,text=s,size=size)
    import multiprocessing as mp; globals()["one"]=one
    with mp.get_context("fork").Pool(4) as p: J=dict(p.map(one,list(enumerate(WORDS))))
    boxed(); os.replace(O+"box.png",H+"/blender/pics/box.png"); w,h=save(flourish(),"flourish"); J["flourish"]={"w":w,"h":h}; json.dump(J,open(O+"type.json","w")); print("type done",len(J))
