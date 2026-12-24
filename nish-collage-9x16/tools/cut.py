# cut.py NAME[:x0,y0,x1,y1] ...: BiRefNet matte -> cut/NAME.png (full size, edge colours cleaned)
import sys,os,numpy as np,onnxruntime as ort,cv2
o=ort.SessionOptions(); o.intra_op_num_threads=int(os.environ.get('T','2')); S=ort.InferenceSession('../m/birefnet-general-lite.onnx',o,providers=['CPUExecutionProvider'])
M=np.float32([.485,.456,.406]); D=np.float32([.229,.224,.225])
def matte(rgb):
    x=((cv2.resize(rgb,(1024,1024),interpolation=cv2.INTER_AREA).astype(np.float32)/255-M)/D).transpose(2,0,1)[None]
    y=S.run(None,{S.get_inputs()[0].name:x})[-1][0,0]; y=1/(1+np.exp(-y)) if y.min()<0 or y.max()>1 else y
    y=cv2.resize(y,(rgb.shape[1],rgb.shape[0]),interpolation=cv2.INTER_CUBIC).clip(0,1)
    g=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY).astype(np.float32)/255   # guided filter: snap the edge to the photo
    r=6; e=1e-4; b=lambda a:cv2.blur(a,(2*r+1,)*2); mg,my=b(g),b(y); a=(b(g*y)-mg*my)/(b(g*g)-mg*mg+e); c=my-a*mg
    q=(b(a)*g+b(c)).clip(0,1); return np.where((y>.02)&(y<.98),(q-.08)/.84,y).clip(0,1)
def clean(rgb,a):   # pull inside colours out to the edge
    f=rgb.astype(np.float32); w=(a>.95).astype(np.float32); n=f*w[...,None]; 
    for s in (3,9,25): 
        k=cv2.GaussianBlur(n,(0,0),s); d=cv2.GaussianBlur(w,(0,0),s)[...,None]; fill=k/np.maximum(d,1e-4); m=(w<.5)&(d[...,0]>.02); n[m]=fill[m]; w[m]=1
    t=(1-((a-.75)/.24).clip(0,1))[...,None]; return (f*(1-t)+np.where(w[...,None]>0,n,f)*t).clip(0,255).astype(np.uint8)
for j in sys.argv[1:]:
    n,_,c=j.partition(':'); im=cv2.imread(f'raw/{n}.jpg')[...,::-1].copy()
    if c: x0,y0,x1,y1=[float(v) for v in c.split(',')]; h,w=im.shape[:2]; im=im[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
    a=matte(im); out=np.dstack([clean(im,a),(a*255).astype(np.uint8)]); ys,xs=np.where(a>.1)
    if len(ys): out=out[ys.min():ys.max()+1,xs.min():xs.max()+1]
    cv2.imwrite(f'cut/{n}.png',cv2.cvtColor(out,cv2.COLOR_RGBA2BGRA)); print(n,out.shape,flush=True)
