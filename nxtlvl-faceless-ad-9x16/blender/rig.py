# Shared rig for the ad scenes: command line, easing, shapes, and the bake-and-render step.
#   blender -b -P india.py -- <outdir> <first> <last> <pct> <samples> [step] [gpu|cpu] [threads]     env FRAMES=12,40 renders single frames
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from products import *
import json, bmesh, numpy as np
from mathutils import Matrix, Quaternion, Euler
A=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]
OUT,F0,F1,PCT,SPP=A[0],int(A[1]),int(A[2]),int(A[3]),int(A[4]); STEP=int(A[5]) if len(A)>5 else 1; DEV=A[6] if len(A)>6 else "cpu"; TH=int(A[7]) if len(A)>7 else 0
FPS=30; V=lambda *a:Vector(a); I4=Quaternion()
cl=lambda x,a=0.,b=1.:max(a,min(b,x)); ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(cl((x-a)/(b-a))); mix=lambda a,b,k:a+(b-a)*k
out3=lambda k:1-(1-cl(k))**3; in3=lambda k:cl(k)**3
def spring(x,f=2.3,d=5.5): return 0 if x<=0 else 1-math.exp(-d*x)*math.cos(2*math.pi*f*x)      # pops past 1, then settles
def path(keys,calm=False):
    T=[k[0] for k in keys]; P=[Vector(k[1]) for k in keys]; n=len(T); M=[]
    for i in range(n):
        if i in(0,n-1): M.append(P[0]*0)
        else: M.append((P[i+1]-P[i-1])/(T[i+1]-T[i-1]))
    if calm:                                                                              # never swing past a key
        for i in range(1,n-1):
            for d in range(3):
                a=(P[i][d]-P[i-1][d])/(T[i]-T[i-1]); b=(P[i+1][d]-P[i][d])/(T[i+1]-T[i]); M[i][d]=0 if a*b<=0 else math.copysign(min(abs(M[i][d]),3*min(abs(a),abs(b))),a)
    def f(t):
        if t<=T[0]: return P[0].copy()
        if t>=T[-1]: return P[-1].copy()
        i=max(j for j in range(n) if T[j]<=t); h=T[i+1]-T[i]; u=(t-T[i])/h
        return P[i]*(2*u**3-3*u*u+1)+M[i]*h*(u**3-2*u*u+u)+P[i+1]*(-2*u**3+3*u*u)+M[i+1]*h*(u**3-u*u)
    return f
# ---------- what moves: every object gets fn(t) -> (loc, quat, scale, visible) ----------
ANIM=[]; VALS=[]
def anim(o,fn): ANIM.append((o,fn)); o.rotation_mode='QUATERNION'; return o
def val(idb,dpath,fn,idx=None): VALS.append((idb,dpath,fn,idx))
# ---------- shapes ----------
def rr(w,h,r,n=12):
    p=[]
    for cx,cz,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)): p+=[(cx+r*math.cos(math.radians(a0+90*i/n)),cz+r*math.sin(math.radians(a0+90*i/n))) for i in range(n+1)]
    return p
def card(w,h,t,r,m,bev=.004):
    p=rr(w,h,r); n=len(p); v=[(x,-t/2,z) for x,z in p]+[(x,t/2,z) for x,z in p]; f=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    o=obj("card",v,f,m,False); b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=3; b.limit_method='ANGLE'; o.data.polygons.foreach_set("use_smooth",[i>1 for i in range(n+2)]); return o
def face(w,h,r,m,y=0,flip=False):
    p=rr(w,h,r); o=obj("face",[(x,y,z) for x,z in p],[tuple(range(len(p)))[::-1]],m,False); uv=o.data.uv_layers.new(name="u")
    for lp in o.data.loops: c=o.data.vertices[lp.vertex_index].co; uv.data[lp.index].uv=(c.x/w+.5,c.z/h+.5)
    return o
def ball(r,m,sub=4):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=r); o=bpy.context.object; o.data.materials.append(m); o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons)); return o
def hang(o,parent,loc=(0,0,0),rot=(0,0,0)): o.parent=parent; o.location=loc; o.rotation_euler=rot; return o
def empty(name): e=bpy.data.objects.new(name,None); col.objects.link(e); return e
def emis(name,c,s): return mat(name,c,.4,0,Emission_Color=lin(c),Emission_Strength=s)
def bs(m): return m.node_tree.nodes["Principled BSDF"].inputs
# ---------- bake and render ----------
def render(CUTS=()):
    """Write every fn(t) to keyframes, then render. CUTS are hard cuts in seconds: nothing may smear across them."""
    fr_=list(range(F0-1,F1+2)); ts=[f/FPS for f in fr_]; n=len(fr_); cix=[int(round(c*FPS))-fr_[0] for c in CUTS]; cix=[i for i in cix if 0<i<n]
    def curves(idb,tracks):
        idb.animation_data_create(); ac=idb.animation_data.action or bpy.data.actions.new("a"); idb.animation_data.action=ac
        for dp,ix,ys,const in tracks:
            fc=ac.fcurves.new(dp,index=ix); xs=list(fr_); yy=[float(y) for y in ys]; md=[0 if const else 1]*n
            if not const:
                for i in sorted(cix,reverse=True): md[i-1]=0; xs.insert(i,fr_[i]-.5); yy.insert(i,float(ys[i])); md.insert(i,1)
            m_=len(xs); fc.keyframe_points.add(m_); xy=np.empty(2*m_,np.float32); xy[0::2]=xs; xy[1::2]=yy; fc.keyframe_points.foreach_set("co",xy); fc.keyframe_points.foreach_set("interpolation",md); fc.update()
        if hasattr(ac,"slots") and ac.slots and not idb.animation_data.action_slot: idb.animation_data.action_slot=ac.slots[0]
    HV={}
    for b,d,fn,_ in VALS:
        if d=="hide_render": HV.setdefault(b.name,[]).append(fn)
    for o,fn in ANIM:
        if o.type in("MESH","CURVE"): HV.setdefault(o.name,[]).append(lambda t,fn=fn:not fn(t)[3])
    for o,fn in ANIM:
        L=np.empty((n,3));Q=np.empty((n,4));Sx=np.empty((n,3));H=np.empty(n); pq=None
        for i,t in enumerate(ts):
            p,q,s,v=fn(t); q=q.copy(); 
            if pq and pq.dot(q)<0: q.negate()
            pq=q; L[i]=p; Q[i]=q; Sx[i]=(s,s,s) if isinstance(s,(int,float)) else tuple(s); H[i]=0 if v else 1
        for i in range(1,n):                                                                  # no streaks when something appears or leaves
            if i in cix: continue
            if H[i-1]>H[i]: L[i-1],Q[i-1],Sx[i-1]=L[i],Q[i],Sx[i]
            if H[i-1]<H[i]: L[i],Q[i],Sx[i]=L[i-1],Q[i-1],Sx[i-1]
        tr=[("location",j,L[:,j],0) for j in range(3)]+[("rotation_quaternion",j,Q[:,j],0) for j in range(4)]+[("scale",j,Sx[:,j],0) for j in range(3)]
        curves(o,tr)
    for name,fs in HV.items():
        ys=[float(any(f(t) for f in fs)) for t in ts]; o=bpy.data.objects[name]
        if min(ys)==1: o.hide_render=True; o.animation_data_clear()
        else: curves(o,[("hide_render",0,ys,1)])
    for idb,dp,fn,ix in VALS:
        if dp=="hide_render": continue
        ys=[float(fn(t)) for t in ts]; owner=idb.id_data; full=(idb.path_from_id(dp) if idb!=owner else dp)
        curves(owner,[(full,ix or 0,ys,dp=="hide_render")])
    r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.samples=SPP; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.max_bounces=7; c.transmission_bounces=6; c.diffuse_bounces=2; c.glossy_bounces=3; c.sample_clamp_indirect=4; c.sample_clamp_direct=30; c.caustics_refractive=c.caustics_reflective=False; c.seed=0; c.use_animated_seed=True
    if DEV=="gpu":
        pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type='OPTIX'; pr.get_devices(); [setattr(d,"use",d.type=='OPTIX') for d in pr.devices]; c.device='GPU'; c.denoiser='OPTIX'; print("GPU",[d.name for d in pr.devices if d.use])
    else: c.device='CPU'; c.denoiser='OPENIMAGEDENOISE'
    if TH: r.threads_mode='FIXED'; r.threads=TH
    r.use_persistent_data=True; r.use_motion_blur=True; r.motion_blur_shutter=.45; r.fps=FPS; r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,PCT; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'
    r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; r.image_settings.compression=30; r.filepath=OUT+"/f_####"; r.use_overwrite=False; r.use_placeholder=False; sc.frame_start,sc.frame_end,sc.frame_step=F0,F1,STEP
    print("BUILT",len(ANIM),len(VALS),"objects",len(bpy.data.objects),flush=True)
    if SPP>0:
        if os.environ.get("FRAMES"):
            for f in map(int,os.environ["FRAMES"].split(",")): sc.frame_set(f); r.filepath=OUT+f"/f_{f:04d}.png"; bpy.ops.render.render(write_still=True)
        else: bpy.ops.render.render(animation=True)
        print("DONE",flush=True)
