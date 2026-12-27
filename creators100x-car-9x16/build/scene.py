"""CAR reel (Creators 100X, creators funnel): hide a cut behind an object. Photoreal 3D, Blender 4.5 Cycles.
One car, one camera move, three sets: K kitchen, D desert, M moon. Each run renders the frames that belong to its set (--world K|D|M).
  blender -b --factory-startup -P build/scene.py -- --out frames --device OPTIX [--frames 1-402] [--step 1] [--scale 1] [--samples 96]
Every frame is a pure function of its time and finished frames are skipped, so a stopped render carries on.
Car, mug, toaster, moon and earth are modelled here. Plants, rocks, board, wood, sand and light: Poly Haven (CC0), fetched by build/get.py."""
import argparse, math, os, random, sys, time
import bpy, bmesh
from mathutils import Vector, Matrix, noise
ap=argparse.ArgumentParser(); ap.add_argument("--out",required=True); ap.add_argument("--frames",default="1-402"); ap.add_argument("--step",type=int,default=1); ap.add_argument("--scale",type=float,default=1.); ap.add_argument("--samples",type=int,default=96); ap.add_argument("--thr",type=float,default=.02); ap.add_argument("--device",default="CPU"); ap.add_argument("--fast",action="store_true"); ap.add_argument("--cover",action="store_true"); ap.add_argument("--world",default="K")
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

# ---------- the car and the mug
def mug(loc,c="f3ede1",band="c4512d",rot=0,s=1.):
    k=N("glaze"); O=k.n("TexCoord").outputs["Object"]; z=k.n("SeparateXYZ"); k.l(O,z.inputs[0]); no=k.n("TexNoise",Scale=30.,Detail=4.); k.l(O,no.inputs["Vector"]); m=k.n("Math",operation="MULTIPLY_ADD"); m.inputs[1].default_value=.010; k.l(no.outputs[0],m.inputs[0]); k.l(z.outputs[2],m.inputs[2]); g=k.n("MapRange"); g.inputs["From Min"].default_value=.0350; g.inputs["From Max"].default_value=.0366; k.l(m.outputs[0],g.inputs[0]); k.l(k.mix(g.outputs[0],srgb(band),srgb(c)),k.b.inputs["Base Color"]); k.b.inputs["Roughness"].default_value=.16; k.b.inputs["Coat Weight"].default_value=.6
    b=k.n("Bump",Strength=.15,Distance=.002); n2=k.n("TexNoise",Scale=40.); k.l(O,n2.inputs["Vector"]); k.l(n2.outputs[0],b.inputs["Height"]); k.l(b.outputs[0],k.b.inputs["Normal"])
    e=empty(loc,(0,0,rot),s); R=.041; H=.096; lathe([(0,.004),(R-.012,.004),(R-.010,0),(R-.006,0),(R-.001,.006),(R,.014),(R,H-.003),(R-.0008,H-.0008),(R-.0022,H),(R-.0036,H-.0008),(R-.0044,H-.003),(R-.0046,.012),(R-.010,.008),(0,.008)],k.m,parent=e)
    cu=bpy.data.curves.new("h","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.0052; cu.bevel_resolution=8; sp=cu.splines.new("BEZIER"); P=[((R-.002,0,.078),(.016,0,.004)),((R+.027,0,.050),(0,0,-.020)),((R-.002,0,.022),(-.016,0,-.002))]; sp.bezier_points.add(2)
    for q,(p,h) in zip(sp.bezier_points,P): q.co=p; q.handle_left=Vector(p)-Vector(h); q.handle_right=Vector(p)+Vector(h)
    sp.resolution_u=24; cu.materials.append(k.m); o=bpy.data.objects.new("h",cu); o.parent=e; o.scale=(1,1.35,1); col.objects.link(o); return e
def paint(name,c,wear=.5):
    k=N(name); O=k.n("TexCoord").outputs["Object"]; g=k.n("NewGeometry"); n=k.n("TexNoise",Scale=260.,Detail=8.,Roughness=.7); k.l(O,n.inputs["Vector"]); p=k.n("Math",operation="ADD"); k.l(g.outputs["Pointiness"],p.inputs[0]); q=k.n("Math",operation="MULTIPLY"); q.inputs[1].default_value=.25; k.l(n.outputs[0],q.inputs[0]); k.l(q.outputs[0],p.inputs[1]); f=k.n("MapRange"); f.inputs["From Min"].default_value=.70+.1*(1-wear); f.inputs["From Max"].default_value=.73+.1*(1-wear); k.l(p.outputs[0],f.inputs[0])
    k.l(k.mix(f.outputs[0],srgb(c),(.42,.41,.40)),k.b.inputs["Base Color"]); k.l(f.outputs[0],k.b.inputs["Metallic"]); n2=k.n("TexNoise",Scale=35.,Detail=8.); k.l(O,n2.inputs["Vector"]); r=k.n("MapRange"); r.inputs["From Min"].default_value=.3; r.inputs["From Max"].default_value=.7; r.inputs["To Min"].default_value=.16; r.inputs["To Max"].default_value=.36; k.l(n2.outputs[0],r.inputs[0]); k.l(r.outputs[0],k.b.inputs["Roughness"]); k.b.inputs["Coat Weight"].default_value=.7; k.b.inputs["Coat Roughness"].default_value=.08; return k.m
WHEELS=[]
def truck(loc,rot=0,c="e8a21c",lights=0.,pickup=True,cream="f1e6cf"):      # nose points to -x, about 13 cm long
    e=empty(loc,(0,0,rot)); PA=paint("paint",c); CR=paint("cream",cream,.3); GL=mat("glass",(.010,.013,.016),.05,coat=1); W=.052; r=.0135; ax=(-.037,.036)
    if pickup: low=[(-.062,.012),(.063,.012),(.063,.036),(-.058,.036),(-.063,.031)]; lr=[.003,.003,.002,.010,.006]; cab=[(-.026,.034),(.016,.034),(.015,.064),(-.014,.064)]; cr=[.002,.002,.008,.011]
    else: low=[(-.059,.012),(.059,.012),(.061,.028),(.046,.0375),(-.030,.0375),(-.060,.0315)]; lr=[.004,.004,.008,.012,.012,.007]; cab=[(-.027,.034),(.046,.034),(.026,.060),(-.010,.060)]; cr=[.002,.002,.016,.013]
    b=prism(rnd(low,lr),W,PA,bev=0,parent=e)
    for x in ax: k=cyl(r+.0022,.2,None,(x,0,r),(rad(90),0,0),0,parent=e); cut(b,k)
    if pickup: k=box((.040,.044,.05),None,(.0405,0,.047),bev=.001,parent=e); cut(b,k)
    v=b.modifiers.new("bv","BEVEL"); v.width=.0032; v.segments=5; v.limit_method="ANGLE"; v.angle_limit=rad(50); apply(b); [setattr(p,"use_smooth",True) for p in b.data.polygons]; b.data.set_sharp_from_angle(angle=rad(38))
    prism(rnd(cab,cr),W-.008,PA if pickup else CR,bev=.005,seg=6,parent=e)
    def shrink(P,s,dz=0): cx=sum(p[0] for p in P)/len(P); cz=sum(p[1] for p in P)/len(P); return [(cx+(x-cx)*s,cz+(z-cz)*s+dz) for x,z in P]
    for s in (-1,1):
        if pickup: prism(rnd(shrink([(-.0215,.040),(.012,.040),(.011,.060),(-.0125,.060)],.90),.003),.0012,GL,bev=.0004,seg=2,loc=(0,s*((W-.008)/2),0),parent=e)
        else:
            for P in ([(-.021,.039),(.006,.039),(.006,.056),(-.0085,.056)],[(.009,.039),(.036,.039),(.024,.056),(.009,.056)]): prism(rnd(P,.003),.0012,GL,bev=.0004,seg=2,loc=(0,s*((W-.008)/2),0),parent=e)
        for x in ax:
            wh=empty((x,s*(W/2-.0035),r),parent=e); WHEELS.append(wh)
            t=lathe([(r-.0065,-.0045),(r-.0018,-.0052),(r-.0002,-.0036),(r,-.002),(r,.002),(r-.0002,.0036),(r-.0018,.0052),(r-.0065,.0045)],RUBBER,(0,0,0),rot=(rad(90),0,0),parent=wh); lathe([(0,.0066),(.002,.0064),(.0032,.0050),(.0062,.0046),(.0074,.0054),(.0078,.0040),(.0078,-.0040),(0,-.0040)],CHROME,(0,0,0),rot=(rad(90*(-1 if s>0 else 1)),0,0),parent=wh)
            for q in range(5): cyl(.00105,.0012,BLACK,(.0051*math.cos(q*1.2566),s*.0048,.0051*math.sin(q*1.2566)),(rad(90),0,0),0,10,parent=wh)
            pts=[]                                      # wing over the wheel
            for q in range(25): an=math.pi*(q/24); pts.append((x+(r+.0055)*math.cos(an),r+(r+.0055)*math.sin(an)))
            for q in range(24,-1,-1): an=math.pi*(q/24); pts.append((x+(r+.0024)*math.cos(an),r+(r+.0024)*math.sin(an)))
            prism(pts,.010,PA,bev=.0014,seg=3,loc=(0,s*(W/2-.001),0),parent=e)
        F=-.0632 if pickup else -.0588; hz=.0262 if pickup else .0255
        lathe([(0,0),(.0068,0),(.0070,.0015),(.0062,.0035),(.0056,.0030)],CHROME,(F+.0012,s*.0165,hz),rot=(0,rad(-90),0),parent=e); LE=mat("lens",(1.,.80,.48) if lights else (.85,.85,.80),.12,emit=lights,coat=1); lathe([(0,.0044),(.003,.0040),(.0056,.0024),(.0056,0),(0,0)],LE,(F+.0012,s*.0165,hz),rot=(0,rad(-90),0),parent=e)
        box((.003,.006,.0045),mat("tail",(.6,.01,.01),.2,coat=1),(.0632 if pickup else .0592,s*.020,.026),bev=.001,parent=e)
    w0=[(-.0268,.0375),(-.0152,.0605)] if pickup else [(-.0258,.0372),(-.0118,.0568)]; p,q=Vector(w0[0]),Vector(w0[1]); mid=(p+q)/2; L=(q-p).length; an=math.atan2(q.x-p.x,q.y-p.y); box((.0014,W-.019,L*.86),GL,(mid.x-.0004,0,mid.y),(0,an,0),bev=.0006,seg=2,parent=e)
    box((.0025,.020,.0115),BLACK,(F+.0002,0,.0245),bev=.001,parent=e); [box((.0022,.0011,.0100),CHROME,(F-.0008,-.0084+k*.0028,.0245),bev=.0004,seg=2,parent=e) for k in range(7)]
    for x in ((-.0665,.0665) if pickup else (-.0625,.0625)): box((.0045,W+.003,.0062),CHROME,(x,0,.0145),bev=.002,parent=e)
    box((.10,.030,.006),BLACK,(0,0,.013),bev=.001,parent=e); [cyl(.0016,.050,BLACK,(x,0,r),(rad(90),0,0),0,parent=e) for x in ax]; return e
# ================================================================ the edit (seconds), cut to the voice: plan/phrases.json
END=NF/FPS; C1,RW,RW1,HARD,TEACH,C2,C3,C4=.83,1.62,2.0,2.58,3.1,4.95,7.9,10.2
#   0      kitchen, straight into the mug | C1 desert | RW rewind | RW1 same drive again | HARD a cut in the open (the bad one)
#   TEACH  wide: wait for the mug | C2 cut behind it, desert | C3 cut behind the rock, moon | C4 cut behind the mug, kitchen, into frame 1
def world_at(t): return "K" if t<C1 else "D" if t<RW else ("D" if back_t(t)>=C1 else "K") if t<RW1 else "K" if t<HARD else "D" if t<TEACH else "K" if t<C2 else "D" if t<C3 else "M" if t<C4 else "K"
def back_t(t): return RW+(.02-RW)*((t-RW)/(RW1-RW))**.85      # the rewind plays the first shot backwards
ss=lambda x,a0,b0:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a0)/(b0-a0)))); lerp=lambda a0,b0,q:a0+(b0-a0)*q
def spline(tab,u,v0=None,v1=None):       # smooth curve through (time, tuple) knots
    n=len(tab); P=[Vector(q[1]) for q in tab]; tm=[q[0] for q in tab]; Z=Vector([0]*len(P[0])); u=min(max(u,tm[0]),tm[-1])
    k=next((i for i in range(n-1) if u<tm[i+1]),n-2); h=tm[k+1]-tm[k]; x=(u-tm[k])/h
    d=lambda i:(P[i+1]-P[i-1])/(tm[i+1]-tm[i-1]) if 0<i<n-1 else (P[1]-P[0])/(tm[1]-tm[0]) if i==0 else (P[-1]-P[-2])/(tm[-1]-tm[-2])
    return (2*x**3-3*x*x+1)*P[k]+(x**3-2*x*x+x)*h*d(k)+(-2*x**3+3*x*x)*P[k+1]+(x**3-x*x)*h*d(k+1)
S1=lambda tab:(lambda t:spline([(a0,(b0,0)) for a0,b0 in tab],t)[0])
X0=-.46; MUG2=-1.62; ROCK=1.95; MUG3=1.50; RAMP,LAND=.52,1.10; TW,TL=8.62,9.62     # moon: where and when the car leaves the ground
XA=S1([(0,X0),(.45,-.235),(C1,0),(1.1,.22),(RW,.66)]); XH=S1([(RW1,X0),(HARD,-.17)]); XH2=S1([(HARD,.86),(TEACH,1.24)])
XT=S1([(TEACH,-.40),(3.8,-.30),(4.45,-.09),(C2-.10,-.010),(C2+.10,.010),(5.35,.14),(5.8,.46),(6.5,.98),(7.3,1.54),(C3,ROCK)])
XM=S1([(C3,0),(8.25,.24),(TW,RAMP),(TL,LAND),(C4,MUG3)]); XF=S1([(C4,MUG2),(10.55,-1.38),(11.2,-1.06),(12.2,-.81),(12.9,-.64),(END,X0)])
def carx(t): return XA(t) if t<RW else XA(back_t(t)) if t<RW1 else XH(t) if t<HARD else XH2(t) if t<TEACH else XT(t) if t<C3 else XM(t) if t<C4 else XF(t)
CRT=[(-.35,.62,.16),(.42,.34,.10),(.80,.80,.26),(1.32,.42,.13),(1.85,.75,.22),(.10,1.4,.40),(1.3,1.8,.5),(.62,-.30,.05),(1.72,.24,.06),(-.1,.22,.045)]
def hD(x,y):
    p=Vector((x,y,0)); d=max(0,y-.18); z=.010*noise.noise(p*7)+.0028*math.sin((x*.35+y+.03*noise.noise(p*9))*190)*(.4+.6*max(0,noise.noise(p*5)+.4))+.10*min(d,1.2)*(1+noise.noise(p*2.2))
    return z*(.18+.82*min(1,abs(y)/.09)**2)
def hM(x,y):
    p=Vector((x,y,7)); z=.011*noise.noise(p*6)+.004*noise.noise(p*23)+.09*max(0,y-.5)*(.6+noise.noise(p*1.7))
    for cx,cy,r in CRT:
        q=math.hypot(x-cx,y-cy)/r
        if q<1.8: z+=r*(.30*(min(q,1)**2-1)*(q<1)+.12*math.exp(-((q-1)/.22)**2))
    z*=.12+.88*min(1,abs(y)/.08)**2; k=(x-RAMP+.085)/.13
    if 0<k: z+=.024*(k*k*(3-2*k) if k<1 else max(0,1-(x-RAMP-.045)/.02))*(1-ss(abs(y),.045,.10))
    return z
def sit(h,x):              # the car stands on its four wheels: height and pitch from the ground under them
    b,f_=[max(h(x+d+e,y) for y in (-.0225,.0225) for e in (-.004,0,.004)) for d in (-.036,.036)]; return (b+f_)/2-.0006,-math.degrees(math.atan2(f_-b,.072))
def carpose(t):          # position, pitch
    x=carx(t); w=world_at(t); z=0.; p=0.
    if w=="K": z=.0002*math.sin(x*160); p=.25*math.sin(x*70)
    if w=="D": z,p=sit(hD,x)
    if w=="M":
        z,p=sit(hM,x)
        if TW<t<TL: q=(t-TW)/(TL-TW); z0,p0=sit(hM,RAMP); z1,p1=sit(hM,LAND); z=lerp(z0,z1,q)+4*.088*q*(1-q); p=lerp(p0,9,ss(q,.05,.95))
        if t>=TL: e=t-TL; z+=.006*math.exp(-e*7)*abs(math.sin(e*17)); p+=(9-p)*math.exp(-e*8)*math.cos(e*20)
    return x,z,p
# camera, measured from the car: position (x,y,z), look-at (x,y,z), lens. CAN is the pass: the object covers the whole frame there
CAN=(0,-.55,.055,0,0,.058,50); OBJ_Y=-.55+.118
G0=(.17,-.60,.085,.012,0,.052,46); GH=(.13,-.62,.080,.015,0,.050,47)
KA=[(0,G0),(.40,(.10,-.57,.066,.008,0,.055,48)),(C1-.14,CAN),(C1+.14,CAN),(1.25,(.13,-.50,.052,.015,0,.055,46)),(RW,(.24,-.47,.06,.01,0,.052,46))]
KH=[(RW1,GH),(HARD,GH)]; KH2=[(HARD,(-.05,-.74,.12,.052,0,.052,47)),(TEACH,(-.06,-.72,.115,.052,0,.052,47))]
KT=[(C2-.16,CAN),(C2+.16,CAN),(5.55,(.12,-.52,.05,.01,0,.054,47)),(6.35,(.37,-.40,.060,.0,0,.045,44)),(7.0,(.30,-.46,.075,.0,0,.047,46)),(C3-.20,CAN),(C3,CAN)]
KM=[(C3,CAN),(C3+.12,CAN),(8.5,(.10,-.72,.050,.02,0,.096,42)),(9.2,(.02,-.80,.052,.02,0,.118,41)),(9.75,(.05,-.70,.055,.01,0,.085,45)),(C4-.13,CAN),(C4,CAN)]
KF=[(C4,CAN),(C4+.12,CAN),(10.75,(-.16,-.58,.080,.0,0,.050,46)),(11.7,(-.10,-.64,.125,.0,0,.040,46)),(12.6,(.09,-.63,.110,.006,0,.044,46)),(END,G0)]
WIDE=((-.16,-1.50,.225),(-.115,0,.070),50)
def camera(t):
    c=back_t(t) if RW<=t<RW1 else t; x,z,_=carpose(t); tab=KA if c<RW else KH if t<HARD else KH2 if t<TEACH else KT if t<C3 else KM if t<C4 else KF
    v=spline(tab,c); P=Vector((x+v[0],v[1],v[2])); L=Vector((x+v[3],v[4],v[5])); ln=v[6]*1.13; F=Vector((x,-.026,.03+z))
    if TEACH<=t<C2: k=ss(t,3.72,C2-.13); P=Vector(WIDE[0]).lerp(P,k); L=Vector(WIDE[1]).lerp(L,k); P.z+=.02*math.sin(k*math.pi); ln=lerp(WIDE[2],ln,k); F=Vector((0,OBJ_Y-.04,.05)).lerp(F,ss(t,3.72,4.5))
    if world_at(t)=="M" and TW-.1<t<TL+.3: L.z+=.45*max(0,z-.004)
    return P,L,ln,F
grains=[(random.uniform(0,1),random.choice((-1,1)),random.gauss(0,.05),random.uniform(.10,.55),random.uniform(.15,1.),random.random()*6,random.gauss(0,12),.0008+.0036*random.random()**2.6) for _ in range(900)]
# ================================================================ the sets
W=a.world
def tracks(m):           # two wheel lines pressed into the ground, only behind the car (value keyed below)
    k=N.__new__(N); k.m=m; k.t=m.node_tree; k.b=k.t.nodes["Principled BSDF"]; g=k.n("NewGeometry"); sx=k.n("SeparateXYZ"); k.l(g.outputs["Position"],sx.inputs[0]); v=k.t.nodes.new("ShaderNodeValue"); v.name="CARX"
    def M(op,A,B=None):
        x=k.n("Math",operation=op)
        for i,V in enumerate((A,B)):
            if V is None: continue
            if isinstance(V,(int,float)): x.inputs[i].default_value=V
            else: k.l(V,x.inputs[i])
        return x.outputs[0]
    no=k.n("TexNoise",Scale=220.); k.l(g.outputs["Position"],no.inputs["Vector"]); d=M("ADD",M("ABSOLUTE",M("SUBTRACT",M("ABSOLUTE",sx.outputs[1]),.0225)),M("MULTIPLY",M("SUBTRACT",no.outputs[0],.5),.004))
    f=M("MULTIPLY",M("SUBTRACT",1.,M("SMOOTH_MIN",1.,M("MULTIPLY",d,210.))),M("LESS_THAN",sx.outputs[0],v.outputs[0])); f=M("MAXIMUM",f,0.)
    if W=="M": f=M("MULTIPLY",f,M("MAXIMUM",M("LESS_THAN",sx.outputs[0],RAMP-.03),M("GREATER_THAN",sx.outputs[0],LAND-.05)))
    old=k.b.inputs["Base Color"].links[0].from_socket; h=k.n("HueSaturation",Value=.60); k.l(old,h.inputs["Color"]); x=k.t.nodes.new("ShaderNodeMix"); x.data_type="RGBA"; k.l(f,x.inputs[0]); k.l(old,x.inputs[6]); k.l(h.outputs[0],x.inputs[7]); k.l(x.outputs[2],k.b.inputs["Base Color"])
    on=k.b.inputs["Normal"].links[0].from_socket; b=k.n("Bump",Strength=.8,Distance=.003,invert=True); k.l(f,b.inputs["Height"]); k.l(on,b.inputs["Normal"]); k.l(b.outputs[0],k.b.inputs["Normal"]); return v
def rock(x,y,s,r,z=0,m=None):
    e=asset("namaqualand_boulder_02",["namaqualand_boulder_02_LOD1"],(x,y,z),(0,0,rad(r)),s)
    if m:
        for o in e.children: o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(m)
    return e
VAL=None
def ground(x0,x1,m,fn,sub,y0=-1.0,y1=3.0):
    bm=bmesh.new(); nx=int((x1-x0)*sub); ys=[]; y=y0
    while y<y1: ys.append(y); y+=(1/sub)*(1+max(0,abs(y)-.35)*2.4)
    R=[[bm.verts.new((x0+(x1-x0)*i/nx,y,fn(x0+(x1-x0)*i/nx,y))) for i in range(nx+1)] for y in ys]
    for A,B in zip(R,R[1:]):
        for i in range(nx): bm.faces.new((A[i],A[i+1],B[i+1],B[i]))
    return obj(bm,m,name="ground")
OCC=[]
def boulder(x,m):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=6,radius=1)
    for v in bm.verts:
        d=v.co.normalized(); w=Vector([math.copysign(abs(c)**.62,c) for c in d]); n=noise.noise(d*1.3+Vector((4,2,9)))*.16+noise.noise(d*3.1)*.09+abs(noise.noise(d*6.3))*.055+noise.noise(d*15)*.018+noise.noise(d*41)*.006; w*=1+n; v.co=Vector((w.x*.078,w.y*.046,w.z*.088))
    o=obj(bm,m,(x,OBJ_Y+.012,.052),(0,0,rad(6))); OCC.append(o); return o
def themug(x,lit=1.): e=mug((x,OBJ_Y,-.0005),rot=rad(38)); OCC.append(e); return e
if W=="K":
    kitchen(0,wash=.8); toaster((-1.10,.27,0),rot=rad(-12),glow=.0); asset("potted_plant_04",loc=(.27,.40,0),s=1.15); asset("wooden_cutting_board",loc=(-.24,.545,.225),rot=(rad(80),rad(90),0)); asset("potted_plant_04",loc=(-.60,.41,0),rot=(0,0,2.),s=1.05)
    asset("ceramic_vase_03",loc=(-1.47,.40,0),rot=(0,0,.5),s=.85); asset("croissant",loc=(-.80,.20,0),rot=(0,0,rad(22))); asset("food_lime_01",loc=(-1.33,.17,0)); asset("food_lime_01",loc=(-1.255,.21,.031),rot=(rad(88),0,.6)); asset("wooden_cutting_board",loc=(-1.86,.545,.225),rot=(rad(80),rad(90),0))
    BK=mat("card",(.05,.045,.04),.9); CY=-1.75
    for x in range(-5,3): box((.42,.02,4.),BK,(x*1.05+.20,CY,2.),bev=0)                          # unseen windows along the counter: patches of sun the car drives through
    box((9,.02,1.62),BK,(-.5,CY,.80),bev=0); box((9,.02,1.4),BK,(-.5,CY,3.25),bev=0)
    for x in range(-5,3): box((.03,.03,1.6),BK,(x*1.05+.72,CY,2.),bev=0)
    for o in col.objects:
        if o.type=="MESH" and o.data.materials and o.data.materials[0]==BK: o.visible_camera=False; o.visible_glossy=False; o.visible_diffuse=False
    sun((.45,.68,-.55),5.4,(1.,.80,.56),.8); area((-.65,-1.25,1.25),(-.65,.1,.05),3.2,.8,20,(1.,.94,.85)); area((-2.4,-.2,.9),(-1.4,0,.1),.8,.9,12,(1.,.93,.82)); area((1.1,-.5,.9),(.2,0,.1),.8,.9,9,(.78,.88,1.))
    themug(0); themug(MUG2)
if W=="D":
    world("goegap",.85,200); SA=texmat("sand","sandy_gravel",.5,0,tint=srgb("d29a55"),rough=(.75,1),sat=1.6,val=.55)
    ground(-.9,3.4,SA,hD,150); VAL=tracks(SA)
    for x,y,s,r in ((.17,.36,.10,20),(-.14,.5,.13,200),(.32,.75,.22,100),(.62,.30,.07,70),(.95,.62,.20,300),(1.22,.27,.055,150),(1.38,.48,.13,10),(1.72,.36,.09,230),(2.1,.70,.24,60),(2.35,.34,.10,120),(1.05,-.20,.022,40),(.50,.17,.026,80),(1.55,.15,.03,190)): rock(x,y,s,r,min(hD(x+d*s*.45,y+e*s*.45) for d in (-1,0,1) for e in (-1,0,1))-.03*s)
    sun((.80,.50,-.44),4.4,(1.,.82,.60),1.); themug(0); boulder(ROCK,texmat("redrock","sandy_gravel",.16,20,tint=srgb("9c5a30"),rough=(.75,1),sat=1.3,val=.55,nstr=1.6))
if W=="M":
    world(None,.0,c=(0,0,0)); RG=texmat("regolith","sandy_gravel",.42,0,tint=srgb("8d8c8a"),rough=(.85,1),sat=.0,val=.62)
    ground(-.9,2.9,RG,hM,150); VAL=tracks(RG); GR=texmat("moonrock","sandy_gravel",.30,0,tint=srgb("77767a"),rough=(.8,1),sat=0.,val=.50)
    for x,y,s,r in ((-.20,.42,.10,200),(.25,.24,.035,20),(.66,.36,.08,100),(1.0,.55,.14,300),(1.55,.36,.08,30),(1.14,.20,.03,80),(1.9,.5,.13,140),(.42,.9,.20,60)): rock(x,y,s,r,min(hM(x+d*s*.45,y+e*s*.45) for d in (-1,0,1) for e in (-1,0,1))-.03*s,GR)
    boulder(0,GR); themug(MUG3)
    sun((.70,.42,-.27),8.5,(1.,.97,.92),.5); area((.6,-1.6,.9),(.6,0,.05),2.6,.8,3.2,(.70,.80,1.)); 
    k=N("earth"); O=k.n("TexCoord").outputs["Object"]; n=k.n("TexNoise",Scale=2.1,Detail=9.,Roughness=.58); k.l(O,n.inputs["Vector"]); land=k.ramp(n.outputs[0],[(.50,srgb("0b3a78")),(.535,srgb("1f6aa5")),(.545,srgb("4f7a3a")),(.66,srgb("b59a62"))]); n2=k.n("TexNoise",Scale=3.4,Detail=10.,Roughness=.62,Distortion=1.1); k.l(O,n2.inputs["Vector"]); cl=k.ramp(n2.outputs[0],[(.50,(0,0,0)),(.66,(1,1,1))]); k.l(k.mix(cl,land,(.95,.96,.98)),k.b.inputs["Base Color"]); k.b.inputs["Roughness"].default_value=.6
    fr=k.n("LayerWeight",Blend=.32); e_=k.ramp(fr.outputs["Facing"],[(.35,(0,0,0)),(1.,(.10,.32,.85))]); k.l(e_,k.b.inputs["Emission Color"]); k.b.inputs["Emission Strength"].default_value=.22
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=96,v_segments=48,radius=1); E_=obj(bm,k.m,(1.45,7.0,1.95),(.4,.3,1.),name="earth"); E_.scale=(.62,)*3
    ST=mat("star",(1.,.97,.92),.5,emit=26); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); o0=obj(bm,ST); me=o0.data; bpy.data.objects.remove(o0); random.seed(5)
    for _ in range(420): o=bpy.data.objects.new("st",me); o.location=(random.uniform(-5,8),random.uniform(9,11),random.uniform(.0,7.5)); q=.0022+.0075*random.random()**5; o.scale=(q,)*3; col.objects.link(o)
bpy.context.view_layer.update()
# ================================================================ the car, keyed
CAR=truck((0,0,0),math.pi,"d02a1c",pickup=False); CAM=cam((0,-1,.1),(0,0,.05),50,4.); CAM.rotation_mode="QUATERNION"; CAM.data.dof.aperture_fstop={"K":4.,"D":4.,"M":30.}[W]
def key(o,path,vals):   # two keys a frame, so blur never smears across a cut
    ad=o.animation_data or o.animation_data_create(); ad.action=ad.action or bpy.data.actions.new("a"); n=len(vals[0][1]) if hasattr(vals[0][1],"__len__") else 0
    for i in range(max(1,n)):
        fc=ad.action.fcurves.new(path,index=i); fc.keyframe_points.add(len(vals)); fc.keyframe_points.foreach_set("co",[q for f,v in vals for q in (f,v[i] if n else v)]); fc.keyframe_points.foreach_set("interpolation",[1]*len(vals)); fc.update()
    if ad.action_slot is None: ad.action_slot=ad.action.slots[0]
SEGS=[0,C1,RW,RW1,HARD,TEACH,C2,C3,C4,END]
T=[]
for f in range(1,NF+1):
    t=(f-1)/FPS; nx=next((q for q in SEGS if q>t+1e-6),END); T+=[(f,t),(f+.5,min(t+.5/FPS,nx-1e-5) if RW<=t<RW1 or nx-t>1e-4 else t)]
MINE=[f for f in range(1,NF+1) if world_at((f-1)/FPS)==W]
prev=None; cv=[]
for f,t in T:
    P,L,ln,F_=camera(t); q=(L-P).to_track_quat("-Z","Y")
    if RW<=t<RW1: P.x+=.0015*math.sin(t*190); P.z+=.0012*math.cos(t*230)
    if world_at(t)=="M" and t>=TL: e=math.exp(-(t-TL)*8)*.004; P.z+=e*math.sin((t-TL)*55)
    if prev and prev.dot(q)<0: q.negate()
    prev=q.copy(); cv.append((f,P,q,ln,(F_-P).length))
key(CAM,"location",[(c[0],c[1]) for c in cv]); key(CAM,"rotation_quaternion",[(c[0],c[2]) for c in cv]); key(CAM.data,"lens",[(c[0],c[3]) for c in cv]); key(CAM.data,"dof.focus_distance",[(c[0],c[4]) for c in cv])
cp=[(f,carpose(t)) for f,t in T]; key(CAR,"location",[(f,(x,0.,z)) for f,(x,z,p) in cp]); key(CAR,"rotation_euler",[(f,(0.,rad(-p),math.pi)) for f,(x,z,p) in cp])
for w in WHEELS: key(w,"rotation_euler",[(f,(0.,-x/.0135,0.)) for f,(x,z,p) in cp])
if VAL: key(VAL.id_data,'nodes["CARX"].outputs[0].default_value',[(f,x-.045) for f,(x,z,p) in cp])
if W in "DM":            # grit thrown up by the back wheels
    n0=set(col.objects); crumbs(len(grains),lambda i:(0,0,0)); GO=sorted(set(col.objects)-n0,key=lambda o:o.name); mm=GO[0].data.materials[0]; mm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(*srgb("b87f42" if W=="D" else "7d7c7e"),1); g_=5.5 if W=="D" else .62
    wins=[(C1,RW),(HARD,TEACH),(C2,C3)] if W=="D" else [(C3,C4)]
    def grain(c,t):
        u,s,vy,vz,vx,r,w,sz=c; win=next(((a0,b0) for a0,b0 in wins if a0<=t<b0),None)
        if win is None: return (0,0,-1.),(0,0,0),0.
        life=.55 if W=="D" else 1.9; a0,b0=win; k=math.floor((t-a0+life)/life-u); t0=a0+(k+u)*life-life
        if t0<a0-.35 or t<t0: return (0,0,-1.),(0,0,0),0.
        burst=W=="M" and u>.55
        if burst: t0=TL+(u-.55)*.10
        if burst and t<t0 or (W=="M" and not burst and TW-.02<t0<TL): return (0,0,-1.),(0,0,0),0.
        e=t-t0; tq=max(t0,a0); x0=carx(tq)-.036-(tq-t0)*.7; sp=max(.0,(carx(min(tq+.02,b0-1e-4))-carx(tq))/.02) if tq+.02<b0 else .5
        if burst: x0=LAND+(.036 if r>3 else -.036); vx0=(r-3)*.10*vx; vz0=vz*.55
        else: vx0=sp*.42-vx*.28*min(1,sp*2); vz0=vz*min(1,sp*1.7)*(1. if W=="D" else .42)
        z=.003+vz0*e-g_*e*e/2; 
        return (x0+vx0*e,s*.022+vy*e*(1 if not burst else 2.4),max(z,.0006)),(r+w*e,r*2,r),sz if z>-.004 else 0.
    fin=[(f,min(t,END-1e-3)) for f,t in T]
    for c_,o in zip(grains,GO):
        vs=[(f,grain(c_,t)) for f,t in fin]; key(o,"location",[(f,v[0]) for f,v in vs]); key(o,"rotation_euler",[(f,v[1]) for f,v in vs]); key(o,"scale",[(f,(v[2],v[2]*.8,v[2]*.7)) for f,v in vs])
if os.environ.get("COV"):      # how much of the frame the passing object covers around each cut
    bpy.context.view_layer.update()
    def under(o):
        while o: 
            if o in OCC: return True
            o=o.parent
        return False
    CAR_ALL=lambda o: (o is not None) and (o==CAR or CAR_ALL(o.parent))
    for f in MINE:
        t=(f-1)/FPS
        if min(abs(t-c0) for c0 in (C1,C2,C3,C4))>.22: continue
        sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); fr=CAM.data.view_frame(scene=sc); n=h=0; mw=CAM.matrix_world; r_=sc.render; asp=1080/1920
        hh=18/CAM.data.lens; 
        for i in range(13):
            for j in range(23):
                d=mw.to_3x3()@Vector(((i/6-1)*hh*asp,(j/11-1)*hh,-1)).normalized(); ok,_,_,_,o,_=sc.ray_cast(dg,mw.translation,d); n+=1; h+=ok and under(o)
        print("COV",W,f,round(t,3),"covered",round(100*h/n),"%",flush=True)
    sys.exit()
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
def keep(src,dst):      # Windows may hold a fresh file for a moment (virus scan, indexing): wait and try again
    for k in range(40):
        try: return os.replace(src,dst)
        except PermissionError: time.sleep(.25)
    os.replace(src,dst)
F=[]
for x in a.frames.split(","): lo,_,hi=x.partition("-"); F+=list(range(int(lo),int(hi or lo)+1,a.step))
F=[f for f in F if f in MINE] if not a.cover else F
print("READY",round(time.time()-T0,1),"s",len(F),"frames",flush=True)
for f in F:
    fp=os.path.join(os.path.abspath(a.out),f"f_{f:04d}.png")
    if os.path.exists(fp): continue
    t1=time.time(); sc.frame_set(f); r.filepath=fp[:-4]+".part.png"; bpy.ops.render.render(write_still=True); keep(r.filepath,fp); print("FRAME",f,round(time.time()-t1,1),flush=True)
