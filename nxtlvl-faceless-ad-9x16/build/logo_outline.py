"""Trace the logo letters into outlines for Blender: python logo_outline.py assets/img/logo-letters.png blender/logo.json"""
import sys, json, cv2, numpy as np
im=cv2.imread(sys.argv[1],cv2.IMREAD_UNCHANGED); a=im[:,:,3] if im.shape[2]==4 else cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
h,w=a.shape; k=4; a=cv2.resize(a,(w*k,h*k),interpolation=cv2.INTER_CUBIC); a=cv2.GaussianBlur(a,(0,0),2.2); m=(a>127).astype(np.uint8)
cs,hi=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); out=[]
for i,c in enumerate(cs):
    if cv2.contourArea(c)<400: continue
    p=c[:,0].astype(float)/k; n=len(p); g=np.hanning(9); g/=g.sum(); q=np.stack([np.convolve(np.r_[p[-4:,d],p[:,d],p[:4,d]],g,"valid") for d in(0,1)],1)
    q=cv2.approxPolyDP(q.astype(np.float32).reshape(-1,1,2),.12,True)[:,0]
    out.append({"hole":int(hi[0][i][3]>=0),"parent":int(hi[0][i][3]),"id":i,"pts":[[round(float(x),2),round(float(y),2)] for x,y in q]})
json.dump({"w":w,"h":h,"contours":out},open(sys.argv[2],"w"),separators=(",",":")); print(w,h,[(o["id"],o["hole"],len(o["pts"])) for o in out])
