# shared Blender helpers: materials, shapes, glass star, fluted wall
import bpy, math, sys, random, os
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__)); D=HERE+"/look/dl/"
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection; random.seed(4)
def lin(h): 
    h=h.lstrip('#'); f=lambda c:(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4); return tuple(f(int(h[i:i+2],16)/255) for i in(0,2,4))+(1,)
def mat(name,base,rough=.5,metal=0,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=lin(base) if isinstance(base,str) else base; b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    for a,v in k.items(): b.inputs[a.replace("_"," ")].default_value=v
    return m
def nd(m,t,**k):
    n=m.node_tree.nodes.new(t); [setattr(n,a,v) for a,v in k.items()]; return n
def link(m,a,b): m.node_tree.links.new(a,b)
def bump(m,scale,strength,dist=.002,detail=6,stretch=None):
    b=m.node_tree.nodes["Principled BSDF"]; t=nd(m,"ShaderNodeTexCoord"); mp=nd(m,"ShaderNodeMapping"); n=nd(m,"ShaderNodeTexNoise"); u=nd(m,"ShaderNodeBump"); n.inputs["Scale"].default_value=scale; n.inputs["Detail"].default_value=detail; u.inputs["Strength"].default_value=strength; u.inputs["Distance"].default_value=dist
    if stretch: mp.inputs["Scale"].default_value=stretch
    link(m,t.outputs["Object"],mp.inputs[0]); link(m,mp.outputs[0],n.inputs["Vector"]); link(m,n.outputs["Fac"],u.inputs["Height"]); link(m,u.outputs[0],b.inputs["Normal"]); return n
def obj(name,v,f,m,smooth=True,bev=0):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new(name,me); col.objects.link(o); o.data.materials.append(m)
    if smooth: me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    if bev: b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=3; b.limit_method='ANGLE'
    return o
def box(w,d,h,loc,m,rot=(0,0,0),bev=.004):
    v=[(x*w/2,y*d/2,z*h/2) for x in(-1,1) for y in(-1,1) for z in(-1,1)]; f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=obj("box",v,f,m,False,bev); o.location=loc; o.rotation_euler=rot; return o
def rod(a,b,r,m,r2=None,n=24):
    a,b=Vector(a),Vector(b); d=b-a; bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=r,radius2=r2 or r,depth=d.length,location=(a+b)/2); o=bpy.context.object; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); o.data.materials.append(m); bpy.ops.object.shade_smooth_by_angle(angle=.7); return o
def plank(a,b,w,t,m,bev=.004):
    a,b=Vector(a),Vector(b); d=b-a; o=box(w,t,d.length,(a+b)/2,m,bev=bev); o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); return o
def lathe(p,m,n=128):
    v=[];f=[]; 
    for r,z in p: v+=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for i in range(n)]
    for j in range(len(p)-1): f+=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n)]
    o=obj("lathe",v,f,m); s=o.modifiers.new("s","SUBSURF"); s.levels=s.render_levels=1; return o
def area(loc,to,sx,sy,w,c,cam=False,spread=None):
    l=bpy.data.lights.new("a","AREA"); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=w; l.color=lin(c)[:3]
    if spread: l.spread=spread
    o=bpy.data.objects.new("a",l); col.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=cam; return o
def star(loc,R,rot,strength=5):
    def geo(R,h,N=256,M=28):
        v=[(0,0,h*R)];f=[]
        for j in range(1,M+1):
            r=j/M
            for i in range(N):
                a=2*math.pi*i/N; c,q=math.cos(a),math.sin(a); v.append((math.copysign(abs(c)**3.7,c)*r*R,math.copysign(abs(q)**3.7,q)*r*R,h*R*(1-r)**.72*(.35+.65*(1-r))))
        top=len(v); rim0=1+(M-1)*N
        v.append((0,0,-h*R)); 
        for j in range(1,M):
            for i in range(N): x,y,z=v[1+(j-1)*N+i]; v.append((x,y,-z))
        T=lambda j,i:0 if j==0 else 1+(j-1)*N+i%N
        B=lambda j,i:top if j==0 else (rim0+i%N if j==M else top+1+(j-1)*N+i%N)
        for j in range(M):
            for i in range(N):
                f.append((T(j,i),T(j+1,i),T(j+1,i+1)) if j==0 else (T(j,i),T(j+1,i),T(j+1,i+1),T(j,i+1))); f.append((B(j,i),B(j+1,i+1),B(j+1,i)) if j==0 else (B(j,i),B(j,i+1),B(j+1,i+1),B(j+1,i)))
        return v,f
    g=mat("glass","#d4a0ff",.015,0,Transmission_Weight=1,IOR=1.46,Coat_Weight=.3); e=mat("core","#6a1cff",.3,0,Emission_Color=lin("#6a14ff"),Emission_Strength=strength)
    o=obj("star",*geo(R,.34),g); i=obj("starcore",*geo(R*.70,.24),e)
    for q in(o,i): q.location=loc; q.rotation_euler=rot
    l=bpy.data.lights.new("p","POINT"); l.energy=strength*R*(1.6 if R>.05 else .03); l.color=lin("#9A3EFB")[:3]; l.shadow_soft_size=R*.4; lo=bpy.data.objects.new("p",l); col.objects.link(lo); lo.location=Vector(loc)+Vector((0,-R*.9,0)); return o,i,lo
def tex(m,folder,scale,rlo=0,rhi=1,tint=None):
    b=m.node_tree.nodes["Principled BSDF"]; t=nd(m,"ShaderNodeTexCoord"); mp=nd(m,"ShaderNodeMapping"); mp.inputs["Scale"].default_value=(scale,)*3; link(m,t.outputs["Object"],mp.inputs[0])
    def im(f,non): n=nd(m,"ShaderNodeTexImage"); n.image=bpy.data.images.load(D+folder+"/"+f); n.image.colorspace_settings.name="Non-Color" if non else "sRGB"; link(m,mp.outputs[0],n.inputs[0]); return n
    d=im("diff.jpg",0); mx=nd(m,"ShaderNodeMix",data_type='RGBA',blend_type='MULTIPLY'); mx.inputs["Factor"].default_value=1; mx.inputs[7].default_value=tint or (1,1,1,1); link(m,d.outputs[0],mx.inputs[6]); link(m,mx.outputs[2],b.inputs["Base Color"])
    r=im("rough.jpg",1); mr=nd(m,"ShaderNodeMapRange"); mr.inputs["To Min"].default_value=rlo; mr.inputs["To Max"].default_value=rhi
    wet=nd(m,"ShaderNodeTexNoise"); wet.inputs["Scale"].default_value=.9; wet.inputs["Detail"].default_value=4; link(m,t.outputs["Object"],wet.inputs["Vector"]); rp=nd(m,"ShaderNodeValToRGB"); rp.color_ramp.elements[0].position=.44; rp.color_ramp.elements[1].position=.60; link(m,wet.outputs["Fac"],rp.inputs[0]); mu=nd(m,"ShaderNodeMath",operation='MULTIPLY'); ad=nd(m,"ShaderNodeMath",operation='ADD'); ad.inputs[1].default_value=.018
    link(m,r.outputs[0],mr.inputs[0]); link(m,mr.outputs[0],mu.inputs[0]); link(m,rp.outputs[0],mu.inputs[1]); link(m,mu.outputs[0],ad.inputs[0]); link(m,ad.outputs[0],b.inputs["Roughness"])
    nn=im("nor.jpg",1); nm=nd(m,"ShaderNodeNormalMap"); nm.inputs[0].default_value=.5; link(m,nn.outputs[0],nm.inputs["Color"]); link(m,nm.outputs[0],b.inputs["Normal"])
def flutes(y,per,W=7,H=6,amp=.34,tilt=.3,zc=1.6):
    # the book's "Ribs" as a real fluted wall
    n=int(W/per)*16; v=[];f=[]
    for k in range(n+1):
        x=-W/2+W*k/n; p=(x/per)%1; d=math.sqrt(max(0,1-(2*p-1)**2)); v+=[(x,-per*amp*d*1.3,-H/2),(x,-per*amp*d*1.3,H/2)]
    f=[(2*k,2*k+2,2*k+3,2*k+1) for k in range(n)]
    m=mat("wall","#8d84a0",.36,0,Coat_Weight=.15); bump(m,60,.12,.0015); o=obj("wall",v,f,m); o.location=(0,y,zc); o.rotation_euler=(0,tilt,0); return o
