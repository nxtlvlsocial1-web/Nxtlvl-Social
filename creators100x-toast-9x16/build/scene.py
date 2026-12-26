"""TOAST reel (Creators 100X, creators funnel): photoreal 3D picture, Blender 4.5 Cycles.
  blender -b --factory-startup -P build/scene.py -- --out frames --device OPTIX [--frames 1-402] [--step 1] [--scale 1] [--samples 96]
Every frame is a pure function of its time and finished frames are skipped, so a stopped render carries on.
Toaster, toast and crumbs are modelled here. Plant, cutting board, wood and window light: Poly Haven (CC0), fetched by build/get.py."""
import argparse, math, os, random, sys, time
import bpy, bmesh
from mathutils import Vector, Matrix, noise
ap=argparse.ArgumentParser(); ap.add_argument("--out",required=True); ap.add_argument("--frames",default="1-402"); ap.add_argument("--step",type=int,default=1); ap.add_argument("--scale",type=float,default=1.); ap.add_argument("--samples",type=int,default=96); ap.add_argument("--thr",type=float,default=.02); ap.add_argument("--device",default="CPU"); ap.add_argument("--fast",action="store_true"); ap.add_argument("--cover",action="store_true")
a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]); FPS,NF=30,402; os.makedirs(a.out,exist_ok=True)
S=os.path.dirname(os.path.abspath(__file__)); D=S+"/dl/"; random.seed(7); T0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection; rad=math.radians
def srgb(h): return tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in (0,2,4)))

# ---------- materials
class N:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.b=s.t.nodes["Principled BSDF"]
    def n(s,k,**i):
        x=s.t.nodes.new("ShaderNode"+k)
        for p,v in i.items():
            q=p.replace("_"," ")
            if q in x.inputs: 
                if hasattr(v,"links") or isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,x.inputs[q])
                else: x.inputs[q].default_value=v
            else: setattr(x,p,v)
        return x
    def l(s,o,i): s.t.links.new(o,i)
    def ramp(s,f,stops):
        r=s.n("ValToRGB"); s.l(f,r.inputs[0]); e=r.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for q,(p,c) in zip(e,stops): q.position=p; q.color=(*c,1)
        return r.outputs[0]
    def mix(s,f,A,B):
        x=s.t.nodes.new("ShaderNodeMix"); x.data_type="RGBA"
        for i,v in ((0,f),(6,A),(7,B)):
            if isinstance(v,bpy.types.NodeSocket): s.l(v,x.inputs[i])
            else: x.inputs[i].default_value=v if i==0 else (*v,1)
        return x.outputs[2]
def mat(name,c,rough=.4,metal=0,coat=0,emit=0,smudge=.0,scale=14,trans=0,sss=0,bump=0,bscale=300,bd=.0004):
    k=N(name); b=k.b; b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal; b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=.06; b.inputs["Transmission Weight"].default_value=trans; b.inputs["Subsurface Weight"].default_value=sss; b.inputs["Subsurface Scale"].default_value=.004
    if emit: b.inputs["Emission Color"].default_value=(*c,1); b.inputs["Emission Strength"].default_value=emit
    tc=k.n("TexCoord").outputs["Object"]
    if smudge: x=k.n("TexNoise",Scale=scale,Detail=8.,Distortion=1.); k.l(tc,x.inputs["Vector"]); r=k.n("MapRange"); r.inputs["From Min"].default_value=.35; r.inputs["From Max"].default_value=.7; r.inputs["To Min"].default_value=max(.02,rough-smudge); r.inputs["To Max"].default_value=rough+smudge; k.l(x.outputs[0],r.inputs[0]); k.l(r.outputs[0],b.inputs["Roughness"])
    if bump: x=k.n("TexNoise",Scale=bscale,Detail=6.); k.l(tc,x.inputs["Vector"]); q=k.n("Bump",Strength=bump,Distance=bd); k.l(x.outputs[0],q.inputs["Height"]); k.l(q.outputs[0],b.inputs["Normal"])
    return k.m
def img(p,data=False):
    i=bpy.data.images.load(p,check_existing=True)
    if data: i.colorspace_settings.name="Non-Color"
    return i
def texmat(name,t,size,rot=0,tint=None,rough=None,nstr=1.,sat=1.,val=1.,coat=0):
    k=N(name); m=k.n("Mapping"); m.inputs["Scale"].default_value=(1/size,)*3; m.inputs["Rotation"].default_value=(0,0,rad(rot)); k.l(k.n("TexCoord").outputs["Object"],m.inputs[0])
    def tx(suf,data):
        x=k.n("TexImage"); x.image=img(D+f"tex/{t}_{suf}.jpg",data); x.projection="BOX"; x.projection_blend=.1; k.l(m.outputs[0],x.inputs[0]); return x.outputs[0]
    h=k.n("HueSaturation",Saturation=sat,Value=val); k.l(tx("diffuse",0),h.inputs["Color"]); c=h.outputs[0]
    if tint: c=k.mix(.5,c,tint)
    k.l(c,k.b.inputs["Base Color"]); r=tx("rough",1)
    if rough: q=k.n("MapRange"); q.inputs["To Min"].default_value=rough[0]; q.inputs["To Max"].default_value=rough[1]; k.l(r,q.inputs[0]); r=q.outputs[0]
    k.l(r,k.b.inputs["Roughness"]); nm=k.n("NormalMap",Strength=nstr); k.l(tx("nor_gl",1),nm.inputs["Color"]); k.l(nm.outputs[0],k.b.inputs["Normal"]); k.b.inputs["Coat Weight"].default_value=coat; k.b.inputs["Coat Roughness"].default_value=.15; return k.m
CHROME=mat("chrome",(.78,.78,.79),.09,1,smudge=.05,scale=9); BLACK=mat("black",(.012,.012,.013),.42,smudge=.1); RUBBER=mat("rubber",(.016,.016,.017),.72,bump=.4,bscale=900)

# ---------- meshes
def obj(bm,m,loc=(0,0,0),rot=(0,0,0),smooth=True,parent=None,name="o"):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if m: me.materials.append(m)
    for p in me.polygons: p.use_smooth=smooth
    o=bpy.data.objects.new(name,me); o.location=loc; o.rotation_euler=rot; o.parent=parent; col.objects.link(o)
    if smooth: me.set_sharp_from_angle(angle=rad(38))
    return o
def box(sz,m,loc=(0,0,0),rot=(0,0,0),bev=.002,seg=4,parent=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=Vector([v.co[i]*sz[i] for i in range(3)])
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,profile=.5,affect="EDGES")
    return obj(bm,m,loc,rot,True,parent)
def cyl(r,d,m,loc=(0,0,0),rot=(0,0,0),bev=.001,seg=64,r2=None,parent=None):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=d)
    if bev: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>1],offset=bev,segments=4,profile=.5,affect="EDGES")
    return obj(bm,m,loc,rot,True,parent)
def lathe(prof,m,loc=(0,0,0),seg=96,parent=None,rot=(0,0,0)):
    bm=bmesh.new(); R=[]
    for r,z in prof: R.append([bm.verts.new((r*math.cos(6.28318530718*k/seg),r*math.sin(6.28318530718*k/seg),z)) for k in range(seg)])
    for A,B in zip(R,R[1:]):
        for k in range(seg): bm.faces.new((A[k],A[(k+1)%seg],B[(k+1)%seg],B[k]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); return obj(bm,m,loc,rot,True,parent)
def rnd(pts,r,n=8):      # polygon with rounded corners; r a number or one per point
    out=[]; L=len(pts)
    for i in range(L):
        p=Vector(pts[i]); q=r[i] if hasattr(r,"__len__") else r; A=(Vector(pts[i-1])-p); B=(Vector(pts[(i+1)%L])-p); d=min(q,A.length*.48,B.length*.48)
        if d<1e-6: out.append(tuple(p)); continue
        a0=p+A.normalized()*d; b0=p+B.normalized()*d
        for k in range(n+1): t=k/n; out.append(tuple((1-t)**2*a0+2*t*(1-t)*p+t*t*b0))
    return out
def prism(pts,w,m,axis="y",bev=.002,seg=4,loc=(0,0,0),parent=None,rot=(0,0,0)):   # pts in the plane, extruded across the axis
    pts=[q for i,q in enumerate(pts) if (Vector(q)-Vector(pts[i-1])).length>1e-5]; bm=bmesh.new(); f=(lambda p,s:(p[0],s,p[1])) if axis=="y" else (lambda p,s:(s,p[0],p[1])); A=[bm.verts.new(f(p,-w/2)) for p in pts]; B=[bm.verts.new(f(p,w/2)) for p in pts]; n=len(pts); fa=bm.faces.new(A); fb=bm.faces.new(B[::-1])
    for k in range(n): bm.faces.new((A[k],B[k],B[(k+1)%n],A[(k+1)%n]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    if bev: bmesh.ops.bevel(bm,geom=list(set(fa.edges[:]+fb.edges[:])),offset=bev,segments=seg,profile=.5,affect="EDGES")
    return obj(bm,m,loc,rot,True,parent)
def cut(o,c):
    md=o.modifiers.new("b","BOOLEAN"); md.object=c; md.operation="DIFFERENCE"; md.solver="EXACT"; c.hide_render=True; c.hide_viewport=False; c.display_type="WIRE"
def apply(o):
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; return o
def empty(loc=(0,0,0),rot=(0,0,0),sc_=1,parent=None):
    e=bpy.data.objects.new("e",None); e.location=loc; e.rotation_euler=rot; e.scale=(sc_,)*3; e.parent=parent; col.objects.link(e); return e
def asset(n,names=None,loc=(0,0,0),rot=(0,0,0),s=1.):
    with bpy.data.libraries.load(D+f"{n}/{n}.blend") as (A,B): B.objects=[o for o in A.objects if names is None or o in names]
    e=empty(loc,rot,s)
    for o in B.objects:
        if o and o.type=="MESH": col.objects.link(o); o.parent=e; o.location=(0,0,o.location.z) if n!="cardboard_box_01" else (0,0,0)
    return e
def plane(w,d,m,loc=(0,0,0),rot=(0,0,0),sub=0):
    bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=max(1,sub),y_segments=max(1,sub),size=.5)
    for v in bm.verts: v.co.x*=w; v.co.y*=d
    return obj(bm,m,loc,rot)

# ---------- light, camera, world
def area(loc,at,w,h,e,c=(1,1,1),spread=180):
    l=bpy.data.lights.new("a","AREA"); l.shape="RECTANGLE"; l.size=w; l.size_y=h; l.energy=e; l.color=c; l.spread=rad(spread); o=bpy.data.objects.new("a",l); o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); col.objects.link(o); return o
def spot(loc,at,e,c,ang=40,r=.004,blend=.6):
    l=bpy.data.lights.new("s","SPOT"); l.energy=e; l.color=c; l.spot_size=rad(ang); l.spot_blend=blend; l.shadow_soft_size=r; o=bpy.data.objects.new("s",l); o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); col.objects.link(o); return o
def sun(d,e,c,ang=1.5):
    l=bpy.data.lights.new("u","SUN"); l.energy=e; l.color=c; l.angle=rad(ang); o=bpy.data.objects.new("u",l); o.rotation_euler=Vector(d).to_track_quat("-Z","Y").to_euler(); col.objects.link(o)
def world(h=None,s=1.,rot=0,c=(.05,.05,.055)):
    w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; t=w.node_tree; b=t.nodes["Background"]; b.inputs[1].default_value=s; b.inputs[0].default_value=(*c,1)
    if h: e=t.nodes.new("ShaderNodeTexEnvironment"); e.image=img(D+f"hdri/{h}.hdr"); m=t.nodes.new("ShaderNodeMapping"); m.inputs["Rotation"].default_value=(0,0,rad(rot)); q=t.nodes.new("ShaderNodeTexCoord"); t.links.new(q.outputs["Generated"],m.inputs[0]); t.links.new(m.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],b.inputs[0])
def cam(loc,at,lens=50,f=2.8,focus=None,roll=0):
    c=bpy.data.cameras.new("c"); c.lens=lens; c.sensor_fit="VERTICAL"; c.sensor_height=36; c.clip_start=.002; c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.aperture_blades=9
    o=bpy.data.objects.new("c",c); o.location=loc; o.rotation_euler=((Vector(at)-Vector(loc)).to_track_quat("-Z","Y")@Matrix.Rotation(rad(roll),3,"Z").to_quaternion()).to_euler(); col.objects.link(o); c.dof.focus_distance=(Vector(focus or at)-Vector(loc)).length; sc.camera=o; return o

# ---------- props
def tiles(loc,w=2.4,h=1.6,tw=.10,th=.10,c="efe9dc"):
    k=N("tiles"); tc=k.n("TexCoord"); br=k.n("TexBrick",offset=0.,Scale=1.,Mortar_Size=.0016,Mortar_Smooth=.25,Brick_Width=tw,Row_Height=th); k.l(tc.outputs["Object"],br.inputs["Vector"]); A=srgb(c); br.inputs["Color1"].default_value=(*A,1); br.inputs["Color2"].default_value=(*[x*.80 for x in A],1); br.inputs["Mortar"].default_value=(.42,.39,.34,1); k.l(br.outputs[0],k.b.inputs["Base Color"]); k.b.inputs["Roughness"].default_value=.14
    no=k.n("TexNoise",Scale=14.,Detail=3.); k.l(tc.outputs["Object"],no.inputs["Vector"]); b1=k.n("Bump",Strength=.35,Distance=.004); k.l(no.outputs[0],b1.inputs["Height"]); b2=k.n("Bump",Strength=.9,Distance=.0015,invert=True); k.l(br.outputs["Fac"],b2.inputs["Height"]); k.l(b1.outputs[0],b2.inputs["Normal"]); k.l(b2.outputs[0],k.b.inputs["Normal"]); return plane(w,h,k.m,loc,(rad(90),0,0))
def toastmat():
    k=N("toast"); tc=k.n("TexCoord"); O=tc.outputs["Object"]; sx=k.n("SeparateXYZ"); k.l(tc.outputs["Normal"],sx.inputs[0]); ab=k.n("Math",operation="ABSOLUTE"); k.l(sx.outputs[1],ab.inputs[0]); fc=k.n("MapRange",interpolation_type="SMOOTHSTEP"); fc.inputs["From Min"].default_value=.45; fc.inputs["From Max"].default_value=.93; k.l(ab.outputs[0],fc.inputs[0])
    n1=k.n("TexNoise",Scale=26.,Detail=9.,Roughness=.62,Distortion=.4); k.l(O,n1.inputs["Vector"]); face=k.ramp(n1.outputs[0],[(.30,srgb("7d431a")),(.44,srgb("b9702d")),(.56,srgb("d99a4e")),(.72,srgb("efc583"))])
    vo=k.n("TexVoronoi",Scale=250.,Randomness=1.); w=k.n("VectorMath",operation="ADD"); n3=k.n("TexNoise",Scale=120.); k.l(O,n3.inputs["Vector"]); sc3=k.n("VectorMath",operation="SCALE"); sc3.inputs["Scale"].default_value=.006; k.l(n3.outputs[1],sc3.inputs[0]); k.l(O,w.inputs[0]); k.l(sc3.outputs[0],w.inputs[1]); k.l(w.outputs[0],vo.inputs["Vector"])
    pore=k.ramp(vo.outputs[0],[(.05,(0,0,0)),(.45,(1,1,1))]); f2=k.mix(.45,face,face); mu=k.t.nodes.new("ShaderNodeMix"); mu.data_type="RGBA"; mu.blend_type="MULTIPLY"; mu.inputs[0].default_value=.30; k.l(face,mu.inputs[6]); k.l(pore,mu.inputs[7])
    n2=k.n("TexNoise",Scale=60.,Detail=6.); k.l(O,n2.inputs["Vector"]); crust=k.ramp(n2.outputs[0],[(.35,srgb("4a220c")),(.65,srgb("8a4a1c"))]); k.l(k.mix(fc.outputs[0],crust,mu.outputs[2]),k.b.inputs["Base Color"]); k.b.inputs["Roughness"].default_value=.78; k.b.inputs["Subsurface Weight"].default_value=.12; k.b.inputs["Subsurface Scale"].default_value=.003
    b1=k.n("Bump",Strength=.8,Distance=.0011); k.l(pore,b1.inputs["Height"]); nf=k.n("TexNoise",Scale=700.,Detail=5.); k.l(O,nf.inputs["Vector"]); b2=k.n("Bump",Strength=.5,Distance=.0005); k.l(nf.outputs[0],b2.inputs["Height"]); k.l(b1.outputs[0],b2.inputs["Normal"]); k.l(b2.outputs[0],k.b.inputs["Normal"]); return k.m
_t=[None,None]
def toast(loc,rot):
    if not _t[0]:
        _t[1]=toastmat(); pts=[(-.050,-.055),(.050,-.055),(.050,.018),(.061,.032),(.058,.052),(.036,.062),(0,.0655),(-.036,.062),(-.058,.052),(-.061,.032),(-.050,.018)]; o=prism(rnd(pts,[.010,.010,.02,.016,.018,.03,.03,.03,.018,.016,.02],6),.0145,_t[1],bev=.003)
        r=o.modifiers.new("r","REMESH"); r.mode="VOXEL"; r.voxel_size=.0011; r.use_smooth_shade=True; s=o.modifiers.new("s","SMOOTH"); s.iterations=5
        for sz,st in ((.018,.0024),(.0045,.0011)): t=bpy.data.textures.new("d","CLOUDS"); t.noise_scale=sz; t.noise_depth=3; d=o.modifiers.new("d","DISPLACE"); d.texture=t; d.strength=st; d.mid_level=.5
        apply(o); _t[0]=o.data; bpy.data.objects.remove(o)
    o=bpy.data.objects.new("toast",_t[0]); o.location=loc; o.rotation_euler=rot; col.objects.link(o); return o
def crumbs(n,fn,lo=.0006,hi=.0026):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)
    for v in bm.verts: v.co*=1+.55*noise.noise(v.co*1.7)+.2*noise.noise(v.co*4)
    ms=mat("crumb",srgb("c07a35"),.8,bump=.6,bscale=2,bd=.2); o0=obj(bm,ms); me=o0.data; bpy.data.objects.remove(o0)
    for i in range(n):
        p=fn(i); o=bpy.data.objects.new("cr",me); o.location=p; o.rotation_euler=[random.random()*6 for _ in "xyz"]; q=lo+(hi-lo)*random.random()**2.6; o.scale=(q,q*random.uniform(.5,1),q*random.uniform(.5,1)); col.objects.link(o)
def toaster(loc=(0,0,0),rot=0,c="8fc3b4",glow=1.):
    e=empty(loc,(0,0,rot)); EN=mat("enamel",srgb(c),.22,coat=.8,smudge=.05); H,W,Dp=.178,.285,.168
    pts=[(-Dp/2,-.06),(Dp/2,-.06),(Dp/2-.006,H),(-Dp/2+.006,H)]; body=prism(rnd(pts,[.03,.03,.046,.046],14),W,EN,"x",bev=.022,seg=8,parent=e)
    bm=bmesh.new(); bm.from_mesh(body.data); g=bm.verts[:]+bm.edges[:]+bm.faces[:]; x=bmesh.ops.bisect_plane(bm,geom=g,plane_co=(0,0,.016),plane_no=(0,0,1),clear_inner=True); bmesh.ops.contextual_create(bm,geom=[q for q in x["geom_cut"] if isinstance(q,bmesh.types.BMEdge)]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bm.to_mesh(body.data); bm.free()
    for y in (-.030,.030): c_=box((.150,.026,.15),None,(0,y,H-.05),bev=.004,parent=e); cut(body,c_)
    DK=mat("inner",(.03,.028,.026),.6,.6)
    apply(body); body.data.materials.append(DK)
    for p in body.data.polygons:
        q=p.center
        if abs(q.x)<.0752 and (abs(abs(q.y)-.030)<.0131) and q.z<H-.0008: p.material_index=1
    HOT=mat("hot",(1.,.16,.025),.5,emit=26*glow)
    for y in (-.030,.030):
        ring=[(x,yy) for x,yy in rnd([(-.079,-.017),(.079,-.017),(.079,.017),(-.079,.017)],.006,6)]; bm=bmesh.new(); n=len(ring); inn=rnd([(-.0752,-.0132),(.0752,-.0132),(.0752,.0132),(-.0752,.0132)],.004,6); lv=[[bm.verts.new((x,yy+y,z)) for x,yy in P] for P,z in ((ring,H-.002),(ring,H+.0022),(inn,H+.0022),(inn,H-.006))]
        for A,B in zip(lv,lv[1:]): [bm.faces.new((A[k],A[(k+1)%n],B[(k+1)%n],B[k])) for k in range(n)]
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bmesh.ops.bevel(bm,geom=[g for g in bm.edges if abs(g.verts[0].co.z-g.verts[1].co.z)<1e-6],offset=.0008,segments=2,affect="EDGES"); obj(bm,CHROME,parent=e)
        for s in (-1,1):
            for z in (.06,.085,.11,.135): cyl(.0009,.146,HOT,(0,y+s*.0118,z),(0,rad(90),0),0,12,parent=e)
    q=(W/2+.002,Dp/2+.002); prism(rnd([(-q[0],-q[1]),(q[0],-q[1]),(q[0],q[1]),(-q[0],q[1])],.032,14),.018,CHROME,bev=.0035,seg=5,loc=(0,0,.019),rot=(rad(90),0,0),parent=e)
    for x in (-.11,.11):
        for y in (-.055,.055): cyl(.011,.012,BLACK,(x,y,.006),bev=.002,parent=e)
    X=W/2; box((.004,.013,.092),BLACK,(X-.001,0,.108),bev=.0015,parent=e); lz=.150; box((.026,.040,.013),CHROME,(X+.014,0,lz),bev=.005,parent=e).name="LEVER"; cyl(.017,.012,CHROME,(X+.004,-.048,.072),(0,rad(90),0),.003,parent=e); box((.004,.0025,.013),BLACK,(X+.0105,-.048,.079),bev=.0008,parent=e)
    for k in range(3): cyl(.0055,.005,CHROME,(X+.001,-.048,.104+k*.017),(0,rad(90),0),.0014,parent=e)
    if glow>.5: g_=area((0,0,.10),(0,0,1),.14,.07,.9,(1.,.32,.08)); g_.parent=e; g_.name="GLOW"
    return e
# ---------- sets
def kitchen(key=30,wall=.62,table=True,sidex=-1,wash=1.):
    world("kiara_interior",.35*wash,60); WD=texmat("counter","oak_wood_planks",.75,0,rough=(.22,.55),sat=.92,val=.95,coat=.15); box((8.2,2.2,.04),WD,(0,-.47,-.02),bev=.004); tiles((0,wall,.76),w=8.)
    area((sidex*1.15,-.10,.95),(0,0,.12),.9,1.1,key,(1.,.93,.82)); area((sidex*-1.2,-.9,.8),(0,0,.1),1.2,1.2,key*.10,(.75,.86,1.))
def back(plant=(.30,.42),board=(-.27,.53)):
    if plant: asset("potted_plant_04",loc=(*plant,0),s=1.15)
    if board: asset("wooden_cutting_board",loc=(*board,.225),rot=(rad(80),rad(90),0),s=1.)

# ================================================================ timing (seconds), cut to the voice: plan/phrases.json
RW,WAIT,POP,END=1.50,1.92,3.74,7.6; G=9.81; V=(2.10,1.85); P0=.08; R0=-24.
ss=lambda x,a0,b0:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a0)/(b0-a0)))); lerp=lambda a0,b0,q:a0+(b0-a0)*q
FLY=5.6                                                     # from here on: the long flight to the plate
seg=lambda t:0 if t<RW else 1 if t<WAIT else 2 if t<POP else 3 if t<FLY else 4
apex=[v/G for v in V]; PE=[2*x-P0 for x in apex]            # falling, a slice passes the height of frame 1 again: the loop point
def phys(t,s,i):        # seconds since the pop, in the toast's own (real) time
    up=P0+.057*t
    if s==0: return up
    if s==1: return (P0+.057*RW)*(1-ss(t,RW,WAIT)**1.3)
    if s==2: return 0.
    x=t-POP; return .11*(1-math.exp(-x/.075))+(PE[i]-.11)*x/(END-POP)
REST=((-.012,-.048,(8,-13,33)),(.030,.044,(-7,11,18)))      # drift and tilt of each slice at the top of its flight
def slicepose(t,s,i):
    p=phys(t,s,i); h=max(0,V[i]*p-G*p*p/2); k=ss(p,.055,.20)
    if s==3: k*=1-ss(p,apex[i]+.03,PE[i])*(1-ss(P0,.055,.20)/max(k,1e-6))
    x0,y0=((.0,-.030),(.0,.030))[i]; c,q=math.cos(rad(R0)),math.sin(rad(R0)); bx,by=x0*c-y0*q,x0*q+y0*c; dx,dy,r=REST[i]
    rot=Matrix.Rotation(rad(R0+r[2]*k),4,"Z")@Matrix.Rotation(rad(r[1]*k),4,"Y")@Matrix.Rotation(rad(r[0]*k),4,"X")
    if s==3: sp=2*math.pi*ss(p,.085,PE[i]-.004); rot=rot@(Matrix.Rotation(sp,4,"X") if i==0 else Matrix.Rotation(-sp,4,"Y"))
    return Vector((lerp(bx,dx,k),lerp(by,dy,k),.112+h)),rot.to_quaternion()
# camera: position, look-at, lens, focus point
def camera(t,s):
    A0=((.17,-.95,.37),(.006,0,.118),50,(-.01,-.04,.27)); A1=((.05,-1.02,.42),(.006,0,.126),50,(-.012,-.04,.33)); W0=((.10,-1.24,.33),(.0,0,.090),50,(0,-.09,.10)); W1=((.10,-1.17,.325),(.0,0,.088),50,(0,-.09,.10)); C0=((.34,-.72,.115),(.004,0,.150),39,(.0,-.03,.28)); C1=((.27,-.80,.17),(.004,0,.146),41,(.0,-.03,.31))
    mix=lambda a0,b0,q:tuple(Vector(x).lerp(Vector(y),q) if not isinstance(x,(int,float)) else lerp(x,y,q) for x,y in zip(a0,b0))
    if s==0: return mix(A0,A1,t/RW)
    if s==1: return mix(A1,W0,ss(t,RW,WAIT))
    if s==2: return mix(W0,W1,(t-WAIT)/(POP-WAIT))
    q=(t-POP)/(END-POP); return mix(C0,C1,q/.28) if q<.0 else mix(mix(C0,C1,min(1,q/.30)),A0,ss(q,.22,1.))
random.seed(21); CR=[(random.uniform(-.062,.062),random.choice((-.03,.03))+random.gauss(0,.006),random.uniform(.95,2.35),random.gauss(0,.17),random.gauss(0,.15),random.random()*6,random.gauss(0,14),.0006+.0024*random.random()**2.4) for _ in range(230)]
def crumbpose(c,p):
    x0,y0,vz,vx,vy,r,w,sz=c; C_,Q_=math.cos(rad(R0)),math.sin(rad(R0)); x,y=x0+vx*p,y0+vy*p; z=.172+vz*p-G*p*p/2; on=abs(x)<.142 and abs(y)<.084
    if p>.02 and z<(.1795 if on else .0008): z=.1795 if on else .0008
    return (x*C_-y*Q_,x*Q_+y*C_,z),(r+w*p,r*1.7+w*.7*p,r*.4),(sz if p>.012 else 0.)

# ---------------------------------------------------------------- the long flight (u = seconds since FLY)
PX,PY=2.42,-.07; HIT=(5.02,4.70); BUT=3.30                   # the plate; when each slice lands on it; when the butter lands on slice 0
def spline(tab,u):       # smooth curve through (time, value or tuple) knots, no overshoot at the ends
    n=len(tab)
    if u<=tab[0][0]: return Vector(tab[0][1])
    if u>=tab[-1][0]: return Vector(tab[-1][1])
    k=next(i for i in range(n-1) if u<tab[i+1][0]); t0,t1=tab[k][0],tab[k+1][0]; P=[Vector(q[1]) for q in tab]; tm=[q[0] for q in tab]; h=t1-t0; x=(u-t0)/h
    d=lambda i:(P[i+1]-P[i-1])/(tm[i+1]-tm[i-1]) if 0<i<n-1 else Vector([0]*len(P[0]))
    return (2*x**3-3*x*x+1)*P[k]+(x**3-2*x*x+x)*h*d(k)+(-2*x**3+3*x*x)*P[k+1]+(x**3-x*x)*h*d(k+1)
SP=[(0,.0),(.35,.25),(.75,1.7),(1.7,1.35),(2.5,.62),(3.3,.5),(3.7,1.75),(4.0,1.5),(4.35,.55),(4.7,.3),(5.3,.2)]      # speed: whoosh out, slow for the butter, on to the plate
def dist(u,_c={}):
    if not _c:
        acc=0.; _c[0]=0.
        for k in range(1,1401): acc+=max(0,spline([(q,(v,0)) for q,v in SP],k/200)[0])/200; _c[k]=acc
    k=max(0,min(1399.999,u*200)); i=int(k); return _c[i]+(_c[i+1]-_c[i])*(k-i)
ZT=[(0,.34),(.6,.385),(1.5,.43),(2.6,.36),(3.3,.335),(3.75,.325),(4.35,.205)]
FQ=Matrix.Rotation(rad(90),4,"X")                             # lying flat, face up
def flypose(t,i):
    u=t-FLY; h=HIT[i]; w=min(u,h); x0=(-.03,.135)[i]; y0=(-.06,.05)[i]; g=dist(min(u,HIT[0]))/dist(HIT[0]); x=lerp(-.03,PX+.006,g)
    if i==1: x=lerp(x+.155+.02*ss(w,3.3,4.),PX-.010,ss(w,3.95,h))
    y=lerp(y0,PY+(-.004,.004)[i],ss(w,1.,h))+(0,.075)[i]*ss(w,.3,1.5)*(1-ss(w,3.4,h)); rest=(.0365,.0195)[i]
    zf=lambda q:spline([(a0,(b0,0)) for a0,b0 in ZT],q)[0]+(0,.055)[i]*(1-ss(q,3.6,4.2))+.007*math.sin(q*2.1+i)
    f0=h-.62; z=zf(w)
    if i==0: z-=.012*math.exp(-max(0,w-BUT)*5)*math.sin(max(0,w-BUT)*16)*(w>BUT)
    if w>f0: q=(w-f0)/.62; z=lerp(zf(f0),rest,q*q)
    if u>h: e=u-h; z=rest+(.016*math.sin(min(1,e/.20)*math.pi) if e<.20 else .004*math.sin(min(1,(e-.20)/.11)*math.pi))
    turn=(2*math.pi*2*(1-ss(w,.0,2.75)) if i==0 else -2*math.pi*3*(1-ss(w,0,h-.25)))
    wob=(1-ss(w,h-.5,h)); yaw=rad(((-24,14)[i])+(40,-70)[i]*(1-ss(w,0,h))); rot=Matrix.Rotation(yaw,4,"Z")@Matrix.Rotation(turn,4,"X" if i==0 else "Y")@Matrix.Rotation(rad((11,8)[i])*wob*math.sin(w*2.3+i),4,"Y")@Matrix.Rotation(rad(13 if i==0 else 6)*wob*math.cos(w*1.9),4,"X")
    if u>h: rot=rot@Matrix.Rotation(rad((2.2,1.6)[i])*math.exp(-(u-h)*9)*math.sin((u-h)*34),4,"Y")
    if i==0: rot=rot@Matrix.Rotation(rad(3.5)*ss(u,h-.1,h+.05),4,"Y")
    return Vector((x,y,z)),(rot@FQ).to_quaternion()
def pose(t,s,i):
    if s<4: return slicepose(t,s,i)
    b=ss(t,FLY,FLY+.75); l,q=flypose(t,i)
    if b<1: l0,q0=slicepose(t,3,i); q=q0.slerp(q,b); l=l0.lerp(l,b)
    return l,q
DX=None
def butterpose(t):       # waits on the dish, jumps, turns once in the air, lands on the toast and rides along
    global DX
    up=.0072+.0052; on=lambda q:(lambda l,r:(l+r@Vector((.004,up,.002)),r@Matrix.Rotation(rad(-90),4,"X").to_quaternion()@Matrix.Rotation(rad(24),4,"Z").to_quaternion()))(*pose(q,4,0))
    if DX is None: DX=on(FLY+BUT)[0].x-.055
    u=t-FLY; j=BUT-.92; home=Vector((DX,-.045,.0665))
    if u>=BUT: return on(t)
    if u<j: return home,Matrix.Rotation(rad(8),4,"Z").to_quaternion()
    x=(u-j)/.92; tl,tq=on(FLY+BUT); p=home.lerp(tl,x); p.z=lerp(home.z,tl.z,x)+4*.185*x*(1-x); r=Matrix.Rotation(rad(8),4,"Z").to_quaternion()@Matrix.Rotation(-2*math.pi*ss(x,.05,.92),4,"Y").to_quaternion(); return p,r.slerp(tq,ss(x,.75,1.))
melt=lambda t:ss(t-FLY,HIT[0]+.1,HIT[0]+2.6)
CP=[(.0,(.20,-.86,-.05)),(.9,(-.10,-.90,.03)),(1.8,(-.02,-.84,.02)),(2.7,(.12,-.64,.17)),(3.4,(.10,-.60,.20)),(4.1,(.08,-.95,.20)),(4.6,(.08,-.95,.24))]      # camera, measured from the toast it follows
CL=[(.0,(.02,.05,-.14)),(.9,(.055,.03,-.075)),(1.8,(.05,.03,-.07)),(2.7,(.0,.0,-.05)),(3.4,(.0,.0,-.045)),(4.1,(.06,.0,-.12)),(4.6,(.05,.0,-.15))]
def camfly(t):
    u=t-FLY; T_=flypose(FLY+min(max(0,u-.05),HIT[0]),0)[0]; k=ss(u,3.7,4.65); P=T_+spline(CP,u); L=T_+spline(CL,u); q=max(0,u-4.6)
    E0=Vector((PX+.20,PY-.60,.36)); E1=Vector((PX+.11,PY-.49,.315)); m=ss(u,4.4,7.9); P=P.lerp(E0.lerp(E1,m),k); L=L.lerp(Vector((PX+.002,PY-.01,-.030)),k); F_=T_.lerp(Vector((PX,PY-.04,.045)),k)
    b=ss(t,FLY-.001,FLY+.7); P0_,L0_,ln,f0=camera(t,3); return tuple(Vector(P0_).lerp(P,b)),tuple(Vector(L0_).lerp(L,b)),lerp(ln,46,b),tuple(Vector(f0).lerp(F_,b))
view=lambda t,s:camera(t,s) if s<4 else camfly(t)
# ================================================================ the set
kitchen(24,wash=.9); back((.285,.40),(-.25,.545)); toaster(rot=rad(R0))
WX=-1.4; BK=mat("card",(.05,.045,.04),.9)                  # an unseen window: its bars throw the light patch on the tiles
for y,w in ((-2.55,1.6),(-.05,1.6)): box((.02,w,3.),BK,(WX,y,1.7),bev=0)
for z,h in ((.62,1.2),(2.75,1.2)): box((.02,1.2,h),BK,(WX,-1.30,z),bev=0)
for z in (1.49,1.82): box((.03,1.,.035),BK,(WX,-1.30,z),bev=0)
box((.03,.035,1.),BK,(WX,-1.30,1.7),bev=0)
for o in col.objects:
    if o.type=="MESH" and o.data.materials and o.data.materials[0]==BK: o.visible_camera=False; o.visible_glossy=False
sun((.55,.62,-.55),5.2,(1.,.80,.56),.7)
crumbs(40,lambda i:(random.uniform(-.24,.28),random.uniform(-.25,-.12),.001),.0006,.0018)
# along the counter
CER=mat("ceramic",srgb("f3efe6"),.16,coat=.6,smudge=.04); BUTM=mat("butter",srgb("f6d469"),.30,coat=.25,sss=.35,bump=.25,bscale=60,bd=.0006); BUTM.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value=.008
butterpose(FLY)
asset("ceramic_vase_03",loc=(.72,.40,0),rot=(0,0,.4),s=.95); asset("croissant",loc=(1.02,.23,.0),rot=(0,0,rad(25))); asset("croissant",loc=(1.20,.30,.0),rot=(0,0,rad(-32))); asset("wooden_cutting_board",loc=(1.62,.545,.225),rot=(rad(80),rad(90),0))
asset("food_lime_01",loc=(1.86,.20,.0),rot=(0,0,1)); asset("food_lime_01",loc=(1.95,.27,.031),rot=(rad(88),0,.6)); asset("potted_plant_04",loc=(2.74,.36,0),rot=(0,0,2.2),s=1.05); asset("potted_plant_04",loc=(.98,-.42,-.02),rot=(0,0,1.),s=1.1); asset("ceramic_vase_03",loc=(2.16,.44,0),rot=(0,0,1.4),s=.72)
dish=lathe([(0,.004),(.052,.004),(.060,.0),(.066,.003),(.092,.012),(.094,.0135),(.092,.0150),(.066,.0075),(0,.0065)],CER,(DX+.01,-.045,0)); box((.094,.056,.050),BUTM,(DX+.012,-.045,.0325),(0,0,rad(8)),.0035,parent=None)
lathe([(0,.004),(.060,.004),(.068,.0),(.074,.003),(.118,.0155),(.121,.0175),(.118,.0190),(.078,.0098),(.070,.0088),(0,.0088)],CER,(PX,PY,0))
PAT=box((.036,.034,.0095),BUTM,bev=.0024,seg=5); PAT.rotation_mode="QUATERNION"
OIL=mat("melted",srgb("e8a02a"),.05,coat=1.); OIL.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=.6; bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=64,v_segments=16,radius=1)
for v in bm.verts: r_=1+.34*noise.noise(Vector((v.co.x*1.6,v.co.y*1.6,3.)))+.16*noise.noise(Vector((v.co.x*3,v.co.y*4,8.))); v.co.x*=r_; v.co.y*=r_
POOL=obj(bm,OIL,name="pool"); POOL.rotation_mode="QUATERNION"; POOL.visible_shadow=False
random.seed(33); TR=[(random.gauss(0,.05),random.gauss(0,.04),random.gauss(0,.03),random.uniform(.0,4.6),random.uniform(.5,1.5),random.random()*6,random.gauss(0,9),.0006+.0020*random.random()**2.2) for _ in range(110)]
def trail(c,t):          # crumbs that shake loose along the way and drop behind
    x,y,z,t0,sp,r,w,sz=c; u=t-FLY; e=u-t0; l=flypose(FLY+min(t0,HIT[0]),0)[0]
    if e<0: return tuple(l),(r,r,r),0.
    v=.30*min(1,t0)*sp; q=(l.x+x+v*(1-math.exp(-e*1.5))/1.5,l.y+y,max(.0008,l.z+z+.05*e-.55*e*e)); return q,(r+w*min(e,.9),r*1.7,r),sz
SB=[(random.random()*6.283,random.uniform(.05,.22),random.uniform(.25,.75),random.random()*6,random.gauss(0,10),.0006+.0016*random.random()**2) for _ in range(60)]
def splash(c,t):         # crumbs that jump when the toast lands
    a0,v,vz,r,w,sz=c; e=(t-FLY-HIT[0])
    if e<0: return (PX,PY,.02),(0,0,0),0.
    e*=.55; q=.045+v*e*1.6; z=max(.0008 if q>.12 else .016,.03+vz*e-3.2*e*e); return (PX+q*math.cos(a0),PY+q*math.sin(a0),z),(r+w*min(e,.4),r,r),sz
n0=set(col.objects); crumbs(len(TR),lambda i:(0,0,0)); CT=sorted(set(col.objects)-n0,key=lambda o:o.name); n0=set(col.objects); crumbs(len(SB),lambda i:(0,0,0)); CS=sorted(set(col.objects)-n0,key=lambda o:o.name)
for y,w in ((-4.2,2.2),(-.35,2.0)): box((.02,w,4.),BK,(PX-1.15,y+.62,2.55),bev=0).name="BAR2"      # a second window, so the plate gets its own patch of sun
for z,h in ((.72,.42),(2.95,2.4)): box((.02,1.4,h),BK,(PX-1.15,-1.55,z),bev=0).name="BAR2"
box((.03,1.4,.035),BK,(PX-1.15,-1.55,1.38),bev=0).name="BAR2"; box((.03,.035,1.1),BK,(PX-1.15,-1.44,1.4),bev=0).name="BAR2"
for o in col.objects:
    if o.name.startswith("BAR2"): o.visible_camera=False; o.visible_glossy=False; o.visible_diffuse=False
K2=area((PX-.95,-.35,1.0),(PX,PY,.05),.9,.9,0,(1.,.93,.82)); K3=area((1.1,-.75,1.1),(1.1,0,.2),1.8,.7,0,(1.,.94,.85))
n0=set(col.objects); crumbs(len(CR),lambda i:(0,0,0)); CO=sorted(set(col.objects)-n0,key=lambda o:o.name); TO=[toast((0,0,0),(0,0,0)) for _ in V]
for o in TO: o.rotation_mode="QUATERNION"
CAM=cam((0,-1,.3),(0,0,.1),50,3.2); CAM.rotation_mode="QUATERNION"; FO=empty(); LEV=bpy.data.objects["LEVER"]; GL=bpy.data.objects["GLOW"]; HOT=bpy.data.materials["hot"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
def lever(t,s): up,dn=.150,.066; return (up if s==0 else lerp(up,dn,ss(t,RW+.12,WAIT)) if s==1 else dn if s==2 else lerp(dn,up,min(1,(t-POP)/.05))+.006*math.exp(-(t-POP)*9)*math.sin((t-POP)*70))
def heat(t,s): return .35 if s==0 else lerp(.35,1.,ss(t,RW,WAIT)) if s==1 else 1. if s==2 else .35+.65*math.exp(-(t-POP)*1.2)
def key(o,path,vals):   # two keys a frame, so blur never smears across a cut
    ad=o.animation_data or o.animation_data_create(); ad.action=ad.action or bpy.data.actions.new("a")
    n=len(vals[0][1]) if hasattr(vals[0][1],"__len__") else 0
    for i in range(max(1,n)):
        fc=ad.action.fcurves.new(path,index=i); fc.keyframe_points.add(len(vals)); fc.keyframe_points.foreach_set("co",[q for f,v in vals for q in (f,v[i] if n else v)]); fc.keyframe_points.foreach_set("interpolation",[1]*len(vals)); fc.update()
    if ad.action_slot is None: ad.action_slot=ad.action.slots[0]
T=[]
for f in range(1,NF+1):
    t=(f-1)/FPS; s=seg(t+1e-6); T+=[(f,t,s),(f+.5,t+.5/FPS,s)]
prev=None; cv=[]
for f,t,s in T:
    P,L,ln,fo=view(t,s); P=Vector(P); L=Vector(L)
    if s>=3: x=t-POP; e=math.exp(-x*7)*.0055; P+=Vector((math.sin(x*61)*e,0,math.cos(x*47)*e)); L+=Vector((0,0,math.sin(x*53)*e))
    q=(L-P).to_track_quat("-Z","Y"); 
    if prev and prev.dot(q)<0: q.negate()
    prev=q.copy(); cv.append((f,P,q,ln,(Vector(fo)-P).length))
key(CAM,"location",[(c[0],c[1]) for c in cv]); key(CAM,"rotation_quaternion",[(c[0],c[2]) for c in cv]); key(CAM.data,"lens",[(c[0],c[3]) for c in cv]); key(CAM.data,"dof.focus_distance",[(c[0],c[4]) for c in cv])
for i,o in enumerate(TO):
    vs=[]; pq=None
    for f,t,s in T:
        l,q=pose(t,s,i)
        if pq and pq.dot(q)<0: q.negate()
        pq=q.copy(); vs.append((f,l,q))
    key(o,"location",[(v[0],v[1]) for v in vs]); key(o,"rotation_quaternion",[(v[0],v[2]) for v in vs])
for c,o in zip(CR,CO):
    vs=[(f,crumbpose(c,phys(t,s,0))) for f,t,s in T]; key(o,"location",[(f,v[0]) for f,v in vs]); key(o,"rotation_euler",[(f,v[1]) for f,v in vs]); key(o,"scale",[(f,(v[2],v[2]*.8,v[2]*.65)) for f,v in vs])
key(LEV,"location",[(f,(LEV.location.x,0.,lever(t,s))) for f,t,s in T]); key(GL.data,"energy",[(f,.55*heat(t,s)) for f,t,s in T])
key(bpy.data.materials["hot"].node_tree,'nodes["Principled BSDF"].inputs["Emission Strength"].default_value',[(f,26*heat(t,s)) for f,t,s in T])

vs=[]; vp=[]; pq=None
for f,t,s in T:
    l,q=butterpose(t) if s==4 else butterpose(FLY)
    if pq and pq.dot(q)<0: q.negate()
    pq=q.copy(); m=melt(t); vs.append((f,l-q@Vector((0,0,.0030*m)),q,(1+.12*m,1+.12*m,1-.45*m))); z=q@Vector((0,0,-.0056)); vp.append((f,l+z,q,(.019+.021*m,.018+.019*m,.0005+.0008*m) if t-FLY>HIT[0]+.1 else (1e-5,)*3))
for o,v_ in ((PAT,vs),(POOL,vp)): key(o,"location",[(v[0],v[1]) for v in v_]); key(o,"rotation_quaternion",[(v[0],v[2]) for v in v_]); key(o,"scale",[(v[0],v[3]) for v in v_])
for C_,O_,fn in ((TR,CT,trail),(SB,CS,splash)):
    for c,o in zip(C_,O_):
        vs=[(f,fn(c,max(t,FLY))) for f,t,s in T]; key(o,"location",[(f,v[0]) for f,v in vs]); key(o,"rotation_euler",[(f,v[1]) for f,v in vs]); key(o,"scale",[(f,(v[2],v[2]*.8,v[2]*.65)) for f,v in vs])
key(K2.data,"energy",[(f,13*ss(t,FLY+1.,FLY+3.)) for f,t,s in T]); key(K3.data,"energy",[(f,11*ss(t,FLY+.1,FLY+1.)*(1-.6*ss(t,FLY+4.,FLY+5.))) for f,t,s in T])
if a.cover:      # one still, more wall above the toast for the title
    for o in (CAM,CAM.data): o.animation_data_clear()
    for o in col.objects: o.hide_render=o.hide_render or o.name.startswith('wooden_cutting_board')
    P,L=Vector((.12,-1.10,.36)),Vector((.004,0,.258)); CAM.location=P; CAM.rotation_quaternion=(L-P).to_track_quat("-Z","Y"); CAM.data.lens=50; CAM.data.dof.focus_distance=(Vector((-.01,-.05,.30))-P).length
# ================================================================ render
r=sc.render; r.engine="CYCLES"; r.fps=FPS; r.resolution_x,r.resolution_y=1080,1920; r.resolution_percentage=round(a.scale*100); r.image_settings.file_format="PNG"; r.image_settings.compression=30; c=sc.cycles
if a.device!="CPU":
    pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type=a.device; pr.get_devices(); [setattr(d,"use",d.type==a.device) for d in pr.devices]; c.device="GPU"
c.samples=a.samples; c.use_adaptive_sampling=True; c.adaptive_threshold=a.thr; c.use_denoising=True; c.denoiser="OPTIX" if a.device=="OPTIX" else "OPENIMAGEDENOISE"
if not a.fast and a.device=="OPTIX": c.denoiser="OPENIMAGEDENOISE"; c.denoising_use_gpu=True
c.max_bounces=5 if a.fast else 8; c.diffuse_bounces=2 if a.fast else 4; c.sample_clamp_indirect=5; c.caustics_reflective=c.caustics_refractive=False; c.seed=3; r.use_persistent_data=True
r.use_motion_blur=not a.cover; r.motion_blur_position="START"; r.motion_blur_shutter=.45
sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure=.15
if os.environ.get("HIT"):      # does anything pass through anything else during the flight?
    from mathutils.bvhtree import BVHTree as BT
    raw={o.name:([v.co.copy() for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons]) for o in (*TO,PAT)}
    tree=lambda o:BT.FromPolygons([o.matrix_world@v for v in raw[o.name][0]],raw[o.name][1])
    for f in range(169,320):
        sc.frame_set(f); A_,B_,P_=tree(TO[0]),tree(TO[1]),tree(PAT); n=(len(A_.overlap(B_)),len(A_.overlap(P_)),len(B_.overlap(P_)))
        if any(n): print("HIT",f,"slices",n[0],"butter-toast",n[1],"butter-other",n[2])
    sys.exit()
if os.environ.get("TRK"):      # where both slices, the butter and the plate sit on screen (0-1, y from the top)
    from bpy_extras.object_utils import world_to_camera_view as wv
    for f in range(168,331,int(os.environ['TRK'])):
        sc.frame_set(f); print("TRK",f,*[("%s %.2f %.2f"%(n,v.x,1-v.y)) for n,v in ((n,wv(sc,CAM,o.matrix_world.translation if o else Vector((PX,PY,.01)))) for n,o in (("A",TO[0]),("B",TO[1]),("but",PAT),("plate",None)))])
    sys.exit()
if os.environ.get("DBG"):
    for f in (40,75,113,120): sc.frame_set(f); print("DBG",f,LEV.name,[round(v,3) for v in LEV.matrix_world.translation],LEV.animation_data.action_slot,GL.data.energy)
    print("DBG",[(o.name,[round(v,3) for v in o.location]) for o in col.objects if "LEV" in o.name]); sys.exit()
def keep(src,dst):      # Windows may hold a fresh file for a moment (virus scan, indexing): wait and try again
    for k in range(40):
        try: return os.replace(src,dst)
        except PermissionError: time.sleep(.25)
    os.replace(src,dst)
F=[]
for x in a.frames.split(","): lo,_,hi=x.partition("-"); F+=list(range(int(lo),int(hi or lo)+1,a.step))
print("READY",round(time.time()-T0,1),"s",len(F),"frames",flush=True)
for f in F:
    fp=os.path.join(os.path.abspath(a.out),f"f_{f:04d}.png")
    if os.path.exists(fp): continue
    t1=time.time(); sc.frame_set(f); r.filepath=fp[:-4]+".part.png"; bpy.ops.render.render(write_still=True); keep(r.filepath,fp); print("FRAME",f,round(time.time()-t1,1),flush=True)
