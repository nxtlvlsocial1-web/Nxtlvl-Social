import bpy,sys,numpy as np
for f in sys.argv[sys.argv.index("--")+1:]:
    i=bpy.data.images.load(f); w,h=i.size; x=np.empty(w*h*4,np.float32); i.pixels.foreach_get(x); x=x.reshape(h,w,4)[...,:3]; print("DONE",f[-14:],"ceiling",np.median(x[int(h*.7):int(h*.9)],(0,1)).round(4),"p95",np.percentile(x[int(h*.6):int(h*.9)],95,(0,1)).round(4),"strip",np.median(x[int(h*.512):int(h*.522)],(0,1)).round(4),"deck",np.median(x[int(h*.3):int(h*.45)],(0,1)).round(4))
