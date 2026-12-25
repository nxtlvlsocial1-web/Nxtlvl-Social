"""Sample stills for the object reels. run: python shots.py --shot toast_b --scale .33 --samples 24"""
import argparse, math, os, random, sys, time
import bpy, bmesh
from mathutils import Vector, Matrix, noise
ap=argparse.ArgumentParser(); ap.add_argument("--shot",required=True); ap.add_argument("--scale",type=float,default=.34); ap.add_argument("--samples",type=int,default=24); a=ap.parse_args()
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
    pts=[(-Dp/2,.016),(Dp/2,.016),(Dp/2-.006,H),(-Dp/2+.006,H)]; body=prism(rnd(pts,[.012,.012,.046,.046],14),W,EN,"x",bev=.022,seg=8,parent=e)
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
    X=W/2; box((.004,.013,.092),BLACK,(X-.001,0,.108),bev=.0015,parent=e); lz=.150; box((.026,.040,.013),CHROME,(X+.014,0,lz),bev=.005,parent=e); cyl(.017,.012,CHROME,(X+.004,-.048,.072),(0,rad(90),0),.003,parent=e); box((.004,.0025,.013),BLACK,(X+.0105,-.048,.079),bev=.0008,parent=e)
    for k in range(3): cyl(.0055,.005,CHROME,(X+.001,-.048,.104+k*.017),(0,rad(90),0),.0014,parent=e)
    if glow>.5: g_=area((0,0,.10),(0,0,1),.14,.07,.9,(1.,.32,.08)); g_.parent=e
    return e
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
            t=lathe([(r-.0065,-.0045),(r-.0018,-.0052),(r-.0002,-.0036),(r,-.002),(r,.002),(r-.0002,.0036),(r-.0018,.0052),(r-.0065,.0045)],RUBBER,(x,s*(W/2-.0035),r),rot=(rad(90),0,0),parent=e); lathe([(0,.0066),(.002,.0064),(.0032,.0050),(.0062,.0046),(.0074,.0054),(.0078,.0040),(.0078,-.0040),(0,-.0040)],CHROME,(x,s*(W/2-.0035),r),rot=(rad(90*(-1 if s>0 else 1)),0,0),parent=e)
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
def vol(sz,loc,dens,c=(.9,.86,.8),fn=None,scale=30.,lo=.42,hi=.75):
    o=box(sz,None,loc,bev=0); k=N("vol"); k.t.nodes.remove(k.b); v=k.n("VolumePrincipled"); v.inputs["Color"].default_value=(*c,1); v.inputs["Anisotropy"].default_value=.35; O=k.n("TexCoord").outputs["Object"]; n=k.n("TexNoise",Scale=scale,Detail=5.,Roughness=.6,Distortion=.6); k.l(O,n.inputs["Vector"]); m=k.n("MapRange",interpolation_type="SMOOTHSTEP"); m.inputs["From Min"].default_value=lo; m.inputs["From Max"].default_value=hi; k.l(n.outputs[0],m.inputs[0]); f=m.outputs[0]
    sx=k.n("SeparateXYZ"); k.l(O,sx.inputs[0]); 
    def M(op,A,B=None): 
        x=k.n("Math",operation=op)
        for i,V in enumerate((A,B)):
            if V is None: continue
            if isinstance(V,(int,float)): x.inputs[i].default_value=V
            else: k.l(V,x.inputs[i])
        return x.outputs[0]
    f=M("MULTIPLY",f,fn(M,sx.outputs) if fn else 1.); k.l(M("MULTIPLY",f,dens),v.inputs["Density"]); k.l(v.outputs[0],k.t.nodes["Material Output"].inputs["Volume"]); o.data.materials.append(k.m); return o

# ---------- sets
def kitchen(key=30,wall=.62,table=True,sidex=-1,wash=1.):
    world("kiara_interior",.35*wash,60); WD=texmat("counter","oak_wood_planks",.75,0,rough=(.22,.55),sat=.92,val=.95,coat=.15); box((2.4,1.15,.04),WD,(0,.05,-.02),bev=.004); tiles((0,wall,.76))
    area((sidex*1.15,-.10,.95),(0,0,.12),.9,1.1,key,(1.,.93,.82)); area((sidex*-1.2,-.9,.8),(0,0,.1),1.2,1.2,key*.10,(.75,.86,1.))
def back(plant=(.30,.42),board=(-.27,.53)):
    if plant: asset("potted_plant_04",loc=(*plant,0),s=1.15)
    if board: asset("wooden_cutting_board",loc=(*board,.225),rot=(rad(80),rad(90),0),s=1.)
def phone(loc,rot,screen,h=.165):
    e=empty(loc,rot); w=h*.487; t=.0078; box((w,t,h),mat("titan",(.35,.34,.33),.28,1),bev=.0038,seg=6,parent=e)
    pts=rnd([(-w/2+.0012,-h/2+.0012),(w/2-.0012,-h/2+.0012),(w/2-.0012,h/2-.0012),(-w/2+.0012,h/2-.0012)],.0125,12)
    # rounded corners: rebuild the case from the outline
    bpy.data.objects.remove(e.children[0]); prism(rnd([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],.014,12),t,mat("titan",(.35,.34,.33),.28,1),bev=.0016,seg=4,parent=e); prism(pts,.0006,mat("bez",(.004,.004,.005),.05,coat=1),bev=.0002,seg=2,loc=(0,-t/2,0),parent=e)
    k=N("scr"); x=k.n("TexImage"); x.image=img(screen); x.extension="EXTEND"; uv=k.n("TexCoord"); mp=k.n("Mapping"); sw,sh=w-.0052,h-.0052; k.l(uv.outputs["Object"],mp.inputs[0]); mp.inputs["Rotation"].default_value=(rad(-90),0,0); mp.inputs["Location"].default_value=(.5,.5,0); mp.inputs["Scale"].default_value=(1/sw,1/sh,1/sh); mp.vector_type="POINT"
    cb=k.n("CombineXYZ"); sp=k.n("SeparateXYZ"); k.l(uv.outputs["Object"],sp.inputs[0])
    for o_,i_,s_ in ((0,0,sw),(2,1,sh)): q=k.n("Math",operation="MULTIPLY_ADD"); q.inputs[1].default_value=1/s_; q.inputs[2].default_value=.5; k.l(sp.outputs[o_],q.inputs[0]); k.l(q.outputs[0],cb.inputs[i_])
    k.l(cb.outputs[0],x.inputs[0]); k.b.inputs["Base Color"].default_value=(.01,.01,.01,1); k.b.inputs["Roughness"].default_value=.06; k.l(x.outputs[0],k.b.inputs["Emission Color"]); k.b.inputs["Emission Strength"].default_value=1.05; k.b.inputs["Specular IOR Level"].default_value=.3
    prism(rnd([(-sw/2,-sh/2),(sw/2,-sh/2),(sw/2,sh/2),(-sw/2,sh/2)],.0112,12),.0003,k.m,bev=0,loc=(0,-t/2-.0004,0),parent=e); return e
def pop(k=1.):      # two slices in the air and the crumbs that came with them
    toast((-.012,-.030,.335),(rad(8),rad(-13),rad(9))); toast((.030,.030,.285),(rad(-7),rad(11),rad(-6)))
    def f(i): h=random.random()**1.3; return (random.gauss(0,.040+.05*h),random.gauss(0,.028+.045*h),.185+.27*h)
    crumbs(int(210*k),f); crumbs(40,lambda i:(random.uniform(-.24,.28),random.uniform(-.25,-.08),.001),.0006,.0018)
def desert():
    world("goegap",1.0,200); SA=texmat("sand","sandy_gravel",.5,0,tint=srgb("d9a878"),rough=(.75,1),sat=1.35,val=1.0); g=plane(3.,3.,SA,(0,1.,0),sub=420)
    for v in g.data.vertices:
        p=Vector((v.co.x,v.co.y+1.,0)); d=max(0,p.y-.18); v.co.z=.010*noise.noise(p*7)+.0028*math.sin((p.x*.35+p.y+.03*noise.noise(p*9))*190)*(.4+.6*max(0,noise.noise(p*5)+.4))+.10*min(d,1.2)*(1+noise.noise(p*2.2)); 
        if abs(p.y)<.09: v.co.z*=.25+.75*(abs(p.y)/.09)**2
    for q,(x,y,s,r) in enumerate([(.17,.36,.10,20),(-.14,.5,.13,200),(.32,.75,.22,100)]): asset("namaqualand_boulder_02",["namaqualand_boulder_02_LOD1"],(x,y,.012+.04*max(0,y-.2)),(0,0,rad(r)),s)
    sun((.75,.55,-.62),4.2,(1.,.82,.60),1.)
def cakeset(): 
    world(None,1,c=(.018,.020,.025)); box((2.4,1.6,.04),texmat("dark","wood_table_001",.8,90,rough=(.25,.6),val=.8),(0,.2,-.02),bev=.004); PL=mat("plate",srgb("ece6da"),.18,coat=.6); lathe([(0,.004),(.09,.004),(.10,.002),(.105,.002),(.150,.014),(.152,.016),(.150,.0175),(.104,.0065),(0,.0065)],PL); asset("strawberry_chocolate_cake",loc=(0,0,.0065),rot=(0,0,rad(20))); plane(4,3,mat("bg",srgb("3b4640"),.9),(0,1.35,1),(rad(90),0,0))
def boxset(): 
    world("small_empty_room_4",.55,120); plane(5,5,texmat("floor","laminate_floor_02",1.5,90,rough=(.25,.6),sat=1.05,val=.9,coat=.1),(0,.8,0)); plane(5,3,mat("wall",srgb("5f8f8a"),.85,bump=.2,bscale=160),(0,1.75,1.5),(rad(90),0,0)); box((5,.018,.11),mat("skirt",srgb("ece7dd"),.4),(0,1.735,.055),bev=.004); area((-1.9,-.5,1.7),(0,.1,.2),1.2,1.4,62,(1.,.92,.80)); area((1.8,-1.3,1.2),(0,0,.3),1.5,1.5,7,(.72,.85,1.))

n=a.shot
if n in ("toast_a","toast_b"):
    kitchen(27); back((.285,.40),(-.25,.545)); toaster(rot=rad(-24),glow=.35 if n=="toast_a" else 1.)
    if n=="toast_b": pop(); cam((.20,-1.02,.40),(.008,0,.192),52,2.8,(0,-.03,.32))
    else: cam((.20,-1.02,.40),(.008,0,.192),52,3.5,(0,-.08,.12))
elif n=="phone":
    kitchen(25); back(None,(-.29,.545)); toaster((.095,.17,0),rad(-24)); g=empty((.095,.17,0)); 
    for o in [o for o in list(col.objects)]: pass
    x0=set(col.objects); pop(.8)
    for o in set(col.objects)-x0:
        if o.parent is None and o.location.z>.01: o.location+=Vector((.085,.17,-.018))
    phone((-.040,-.17,.111),(rad(-9),0,rad(7)),S+"/screen.png",.215); box((.074,.055,.010),mat("stand",srgb("c98a4b"),.5),(-.040,-.165,.005),(0,0,rad(7)),bev=.004); cam((-.005,-.70,.205),(.004,0,.146),50,5.,(-.052,-.175,.11))
elif n in ("car_a","car_b","car_a2"):
    if n!="car_b": kitchen(22,wall=.60); back((-.21,.40),(.16,.53))
    else: desert()
    z=0 if n!="car_b" else .0025; mug((0,-.085,z-.0015),rot=rad(-62),s=1.); truck((-.058 if n=="car_a" else .060,0,z),math.pi,"c8301f",pickup=False); cam((0,-.68,.150),(0,0,.070),56,5.6,(0,-.05,.05))
elif n in ("truck_a","truck_b"):
    world("small_empty_room_4",.30 if n=="truck_a" else .10,40); plane(4,4,texmat("floor","laminate_floor_02",1.1,28,rough=(.18,.55),sat=1.1,val=.85,coat=.2),(0,0,0)); low=n=="truck_b"
    truck((0,0,0),rad(62),"e8a21c",lights=4. if low else 0.)
    for x,y,r,c,s in ((.10,.13,20,"c8432f",.032),(-.135,.09,50,"3d7fa6",.032),(.135,-.10,70,"5c9a57",.032),(.085,.145,45,"e9d9b4",.028)): box((s,s,s),mat("blk",srgb(c),.45,bump=.15,bscale=400),(x,y,s/2),(0,0,rad(r)),bev=.0025)
    cyl(.0037,.15,mat("pencil",srgb("e0b02c"),.35,coat=.4),(-.105,.055,.0037) if low else (-.11,-.105,.0037),(rad(90),0,rad(38)),.0005,6)
    if low:
        fx,fy=-math.cos(rad(62)),-math.sin(rad(62)); area((.10,1.7,.62),(0,0,.03),.9,.6,40,(1.,.66,.34)); plane(6,3,mat("rw",srgb("2f3a44"),.9),(0,1.95,1.5),(rad(90),0,0)); [plane(.36,.60,mat("win",(1.,.60,.27),.5,emit=9),(-.02+q*.42,1.93,.62),(rad(90),0,0)) for q in (-1,0,1)]; area((-1.3,-.2,.7),(0,0,.03),.5,.8,5,(.55,.72,1.))
        for s in (-1,1): p=Vector((fx*.066-fy*s*.0165,fy*.066+fx*s*.0165,.0262)); spot(p,p+Vector((fx,fy,-.13)),.30,(1.,.78,.46),46,.004)
        vol((.9,1.2,.16),(0,.12,.081),2.4,(1.,.90,.78),lambda M,o:M("POWER",M("SUBTRACT",.5,M("DIVIDE",o[2],.16)),1.6),16,.36,.8)
        crumbs(130,lambda i:(random.gauss(0,.10),random.gauss(.0,.12),abs(random.gauss(0,.03))+.001),.0002,.0008); cam((-.074,-.136,.0075),(-.002,.0,.043),24,8,(-.03,-.055,.03),roll=-5)
    else: area((.25,1.5,1.3),(0,0,0),.9,.8,34,(1.,.88,.70)); cam((-.01,-.10,.80),(0,.0,0),62,8,(0,0,.03))
elif n in ("cake_a","cake_b"):
    cakeset()
    if n=="cake_a": area((0,1.15,.62),(0,0,.1),.75,.9,9,(.80,.90,1.)); 
    else: area((-.85,.12,.52),(0,0,.05),.42,.62,20,(1.,.86,.66)); area((.9,.7,.5),(0,0,.05),.3,.6,2.2,(.6,.78,1.)); area((.7,-.6,.5),(0,0,.05),.8,.8,.9,(1,.9,.8))
    cam((0,-.78,.38),(0,-.004,.040),58,4,(0,-.085,.05))
elif n in ("box_a","box_b"):
    boxset()
    if n=="box_a": asset("cardboard_box_01",loc=(.02,.12,.52),rot=(rad(14),rad(-19),rad(32))); mug((-.27,-.16,0),rot=rad(200),s=1.1); asset("food_lime_01",loc=(.27,-.16,.03),rot=(rad(90),0,rad(30)))
    else:
        asset("cardboard_box_01",loc=(0,.12,.168),rot=(0,0,rad(32))); mug((-.27,-.16,.075),rot=rad(200),s=1.1).rotation_euler=(rad(15),rad(-22),rad(200)); asset("food_lime_01",loc=(.27,-.16,.15),rot=(rad(60),rad(30),rad(30)))
        vol((1.5,1.3,.30),(0,.10,.151),2.6,(.93,.88,.80),lambda M,o:M("MULTIPLY",M("MAXIMUM",0.,M("SUBTRACT",1.,M("ABSOLUTE",M("DIVIDE",M("SUBTRACT",M("SQRT",M("ADD",M("MULTIPLY",o[0],o[0]),M("MULTIPLY",o[1],o[1]))),.40),.17)))),M("POWER",M("MAXIMUM",0.,M("SUBTRACT",.5,M("DIVIDE",o[2],.30))),1.4)),11,.38,.72)
        def f(i): t=random.random()*6.283; r=.30+random.random()*.25; return (math.cos(t)*r,.1+math.sin(t)*r*.8,abs(random.gauss(0,.05))+.002)
        crumbs(170,f,.0008,.0032)
    cam((.03,-1.75,.50),(0,.05,.30),50,4,(0,-.1,.2))

r=sc.render; r.engine="CYCLES"; r.resolution_x,r.resolution_y=1080,1920; r.resolution_percentage=int(a.scale*100); r.image_settings.file_format="PNG"; r.filepath=f"{S}/out/{n}.png"; c=sc.cycles; c.device="CPU"; c.samples=a.samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.015; c.use_denoising=True; c.denoiser="OPENIMAGEDENOISE"; c.max_bounces=8; c.sample_clamp_indirect=6; c.caustics_reflective=c.caustics_refractive=False; c.volume_step_rate=2.; c.volume_max_steps=128
sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure={"cake_a":.6,"cake_b":.4}.get(n,.2)
bpy.ops.render.render(write_still=True); print("READY",n,round(time.time()-T0,1),"s")
