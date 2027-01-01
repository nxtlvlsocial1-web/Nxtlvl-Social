# photoreal look tests. python real.py set|cup out.png pct samples
import bpy, math, sys, random, os
from mathutils import Vector
A=sys.argv[1:]; WHICH,OUT,PCT,SPP=A[0],A[1],int(A[2]),int(A[3]); HERE=os.path.dirname(os.path.abspath(__file__)); D=HERE+"/dl/"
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
    g=mat("glass","#d4a0ff",.015,0,Transmission_Weight=1,IOR=1.46,Coat_Weight=.3); e=mat("core","#5a10e8",.3,0,Emission_Color=lin("#9a12ff"),Emission_Strength=strength)
    o=obj("star",*geo(R,.34),g); i=obj("starcore",*geo(R*.5,.24),e)
    for q in(o,i): q.location=loc; q.rotation_euler=rot
    l=bpy.data.lights.new("p","POINT"); l.energy=strength*R*(1.6 if R>.05 else .03); l.color=lin("#9A3EFB")[:3]; l.shadow_soft_size=R*.4; lo=bpy.data.objects.new("p",l); col.objects.link(lo); lo.location=Vector(loc)+Vector((0,-R*.9,0))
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
# world
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; e=w.node_tree.nodes.new("ShaderNodeTexEnvironment"); e.image=bpy.data.images.load(D+"studio.hdr"); w.node_tree.links.new(e.outputs[0],w.node_tree.nodes["Background"].inputs[0]); w.node_tree.nodes["Background"].inputs[1].default_value=.018
cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cam); col.objects.link(co); sc.camera=co; cam.dof.use_dof=True; cam.dof.aperture_blades=8
def look(loc,to,lens,f,foc): co.location=loc; co.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.lens=lens; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.dof.aperture_fstop=f; cam.dof.focus_distance=(Vector(foc)-Vector(loc)).length
black=mat("blackmetal","#15131a",.32,.9); steel=mat("steel","#8d8a94",.25,1); bump(black,220,.05,.0005)
if WHICH=="set":
    fl=mat("floor","#555555"); tex(fl,"concrete_floor_worn_001",.42,.25,.75,(.36,.34,.42,1)); o=obj("floor",[(-5,-7,0),(5,-7,0),(5,3.2,0),(-5,3.2,0)],[(0,1,2,3)],fl)
    flutes(2.3,.21)
    # violet fold on the wall: lavender core, violet, deep
    area((-.3,1.0,1.75),(-.3,2.3,1.35),2.6,.16,34,"#C45CFF"); area((.9,.9,.55),(.5,2.3,1.0),1.8,.2,46,"#8A10F0"); area((-1.7,.8,2.3),(-1.0,2.3,1.9),.9,.5,13,"#9410FF"); area((1.9,.9,2.4),(1.3,2.3,1.9),.7,.4,7,"#9410FF")
    wood=mat("wood","#5a3520",.38,0,Coat_Weight=.35,Coat_Roughness=.2); nz=bump(wood,9,.12,.0015,8,(14,14,1)); cr=nd(wood,"ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=lin("#2c170c"); cr.color_ramp.elements[1].color=lin("#7c4c2c"); link(wood,nz.outputs["Fac"],cr.inputs[0]); link(wood,cr.outputs[0],wood.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    canvas=mat("canvas","#17141c",.9,0,Sheen_Weight=.5); wv=nd(canvas,"ShaderNodeTexMagic"); bump(canvas,520,.5,.0012,2)
    # director's chair, empty
    R=Vector((.05,.05,0)); ang=-.38; rt=lambda p:(R.x+p[0]*math.cos(ang)-p[1]*math.sin(ang),R.y+p[0]*math.sin(ang)+p[1]*math.cos(ang),p[2])
    W,DP,sh,ah,bh=.29,.215,.455,.66,.90
    for y in(-DP,DP): plank(rt((-W,y,.045)),rt((W,y,sh-.01)),.036,.02,wood); plank(rt((W,y+.022,.045)),rt((-W,y+.022,sh-.01)),.036,.02,wood); 
    for x in(-W,W):
        plank(rt((x,-DP-.05,.022)),rt((x,DP+.06,.022)),.04,.03,wood,.008); plank(rt((x,-DP-.02,sh)),rt((x,DP+.03,sh)),.034,.03,wood); plank(rt((x,-DP-.045,ah)),rt((x,DP+.03,ah)),.026,.055,wood,.01) ; plank(rt((x,-DP+.01,sh)),rt((x,-DP+.01,ah)),.026,.03,wood); plank(rt((x,DP,sh)),rt((x,DP+.045,bh)),.026,.032,wood)
        for y in(-DP+.01,DP): rod(rt((x*1.07,y,sh+.0)),rt((x*1.11,y,sh+.0)),.008,steel)
    def cloth(p00,p10,p01,p11,sag,t=.004,nx=24,ny=12,ax=2):
        v=[];f=[]; P=[Vector(rt(p)) for p in(p00,p10,p01,p11)]; nn=((P[1]-P[0]).cross(P[2]-P[0])).normalized()
        for j in range(ny+1):
            for i in range(nx+1):
                a,b=i/nx,j/ny; q=(P[0]*(1-a)+P[1]*a)*(1-b)+(P[2]*(1-a)+P[3]*a)*b; v.append(tuple(q-nn*(sag*4*a*(1-a)+.0025*math.sin(a*38+b*9)*math.sin(b*3.14))))
        f=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; o=obj("cloth",v,f,canvas); s=o.modifiers.new("t","SOLIDIFY"); s.thickness=t; return o
    cloth((-W,-DP,sh+.016),(W,-DP,sh+.016),(-W,DP,sh+.016),(W,DP,sh+.016),.026); cloth((-W-.005,DP+.018,bh-.17),(W+.005,DP+.018,bh-.17),(-W-.005,DP+.03,bh+.0),(W+.005,DP+.03,bh+.0),-.018)
    # scanned film camera on a wooden tripod
    bpy.ops.import_scene.gltf(filepath=D+"vintage_video_camera/vintage_video_camera.gltf"); im=[o for o in bpy.context.selected_objects if o.type=='MESH']; bpy.context.view_layer.update()
    lo=Vector([min((o.matrix_world@Vector(c))[i] for o in im for c in o.bound_box) for i in range(3)]); hi=Vector([max((o.matrix_world@Vector(c))[i] for o in im for c in o.bound_box) for i in range(3)]); print("CAMBB",lo,hi)
    piv=bpy.data.objects.new("piv",None); col.objects.link(piv); piv.location=((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z); bpy.context.view_layer.update()
    for o in [o for o in bpy.context.selected_objects if o.parent is None]: m0=o.matrix_world.copy(); o.parent=piv; o.matrix_parent_inverse=piv.matrix_world.inverted()
    T=Vector((-.52,.28,1.0)); piv.location=T; piv.scale=(.34/(hi.z-lo.z),)*3; piv.rotation_euler=(0,0,.55)
    rod(T-Vector((0,0,.03)),T,.06,black); rod(T-Vector((0,0,.10)),T-Vector((0,0,.03)),.035,steel); rod(T-Vector((0,0,.14)),T-Vector((0,0,.09)),.055,black); rod(T+Vector((.03,.05,-.06)),T+Vector((.12,.34,-.20)),.008,black); rod(T+Vector((.12,.34,-.20)),T+Vector((.15,.43,-.245)),.014,black)
    for i in range(3):
        a=i*2.094+.35; d=Vector((math.sin(a),math.cos(a),0)); s=Vector((d.y,-d.x,0)); top=T-Vector((0,0,.12)); ft=Vector((T.x,T.y,.02))+d*.33; mid=top.lerp(ft,.56)
        for k in(-1,1): plank(top+d*.03+s*k*.026,mid+s*k*.022,.02,.018,wood)
        plank(top.lerp(ft,.42),ft,.024,.02,wood); rod(mid-s*.04,mid+s*.04,.02,black); rod(ft,ft-Vector((0,0,.02)),.011,steel,.003)
    # softbox
    B=Vector((.50,.45,1.50)); aim=(Vector((.05,-.2,.7))-B).normalized(); q=aim.to_track_quat('Z','Y'); wf=.30; hf=.30
    diff=mat("diff","#ffffff",.6,0,Emission_Color=lin("#FBE9FD"),Emission_Strength=9); soft=mat("soft","#0d0c10",.75)
    P=lambda x,y,z:tuple(B+q@Vector((x,y,z))); fr=[(-wf,-hf),(wf,-hf),(wf,hf),(-wf,hf)]
    obj("df",[P(x*.96,y*.96,.0) for x,y in fr],[(0,1,2,3)],diff); obj("sb",[P(x,y,.03) for x,y in fr]+[P(x*.24,y*.24,-.26) for x,y in fr],[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],soft,False).modifiers.new("s","SOLIDIFY").thickness=.006
    rod(P(0,0,-.40),P(0,0,-.24),.06,black); hx=Vector(P(0,0,-.34)); rod((hx.x,hx.y,.0+.25),(hx.x,hx.y,hx.z),.013,steel); rod((hx.x,hx.y,.2),(hx.x,hx.y,.9),.018,black)
    for i in range(3): a=i*2.094+.4; rod((hx.x,hx.y,.42),(hx.x+math.sin(a)*.36,hx.y+math.cos(a)*.36,.015),.010,black)
    area(tuple(B+aim*.06),tuple(B+aim),.55,.55,34,"#FFF0F4"); area((-1.9,-1.6,1.9),(-.4,.2,.7),.5,1.3,34,"#B040FF"); area((1.9,-1.2,.9),(.1,.1,.5),.4,1.2,12,"#D070FF"); area((-.4,1.5,2.4),(0,0,.6),1.4,.3,34,"#DC9CFF")
    star((.03,-.42,1.17),.155,(math.pi/2+.1,.0,.35),5)
    look((.0,-5.1,1.00),(0,0,.84),56,2.6,(0,-.1,.8))
else:
    st=mat("ledge","#2a2730"); tex(st,"concrete_floor_worn_001",2.2,.2,.6,(.16,.14,.2,1)); o=obj("ledge",[(-2,-1.2,0),(2,-1.2,0),(2,.5,0),(-2,.5,0)],[(0,1,2,3)],st)
    flutes(.55,.05,2.4,2.4,.34,.3,.15)
    area((-.05,.3,.30),(-.05,.55,.21),.55,.035,.75,"#C45CFF"); area((.28,.28,.06),(.15,.55,.13),.5,.05,1.9,"#8A10F0"); area((-.42,.25,.42),(-.2,.55,.30),.25,.12,.6,"#9410FF"); area((.42,.28,.40),(.3,.55,.3),.2,.1,.3,"#9410FF")
    # phone
    def rr(W,H,r,n=14):
        p=[]
        for cx,cz,a0 in((W/2-r,H/2-r,0),(-W/2+r,H/2-r,90),(-W/2+r,-H/2+r,180),(W/2-r,-H/2+r,270)): p+=[(cx+r*math.cos(math.radians(a0+90*i/n)),cz+r*math.sin(math.radians(a0+90*i/n))) for i in range(n+1)]
        return p
    tilt=-.14; yaw=-.30; C=Vector((0,.07,.092))
    from mathutils import Euler
    E=Euler((tilt,0,yaw)).to_matrix()
    W,H,T=.0776,.163,.0083; p=rr(W,H,.0125); n=len(p); ti=mat("ti","#4a4454",.28,1); bump(ti,900,.04,.0002)
    v=[(x,-T/2,z) for x,z in p]+[(x,T/2,z) for x,z in p]; f=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    ph=obj("phone",v,f,ti,False,.0012); ph.location=C; ph.rotation_euler=(tilt,0,yaw)
    p2=rr(W-.0036,H-.0036,.0112); gl=mat("glassf","#020204",.03,0,Coat_Weight=1); g=obj("gl",[(x,-T/2-.0004,z) for x,z in p2],[tuple(range(len(p2)))[::-1]],gl); g.location=C; g.rotation_euler=(tilt,0,yaw)
    sm=mat("scr","#000000",.04,0,Coat_Weight=1,Coat_Roughness=.02); bs=sm.node_tree.nodes["Principled BSDF"]; it=nd(sm,"ShaderNodeTexImage"); it.image=bpy.data.images.load(HERE+"/screen.png"); link(sm,it.outputs[0],bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value=1.5
    w3,h3=W-.0062,H-.0062; p3=rr(w3,h3,.0100); s=obj("scr",[(x,-T/2-.0006,z) for x,z in p3],[tuple(range(len(p3)))[::-1]],sm); s.location=C; s.rotation_euler=(tilt,0,yaw); uv=s.data.uv_layers.new(name="u")
    for lp in s.data.loops: c=s.data.vertices[lp.vertex_index].co; uv.data[lp.index].uv=(c.x/w3+.5,c.z/h3+.5)
    # cup, tilted, leaving the screen
    cer=mat("ceramic","#efe7ea",.16,0,Coat_Weight=.6,Coat_Roughness=.05,Subsurface_Weight=.12,Subsurface_Scale=.01); bump(cer,45,.03,.0006)
    cof=mat("coffee","#2a0f05",.05,0,Coat_Weight=1); nz=bump(cof,30,.03,.0004); cr=nd(cof,"ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=.42; cr.color_ramp.elements[0].color=lin("#1c0a04"); cr.color_ramp.elements[1].position=.72; cr.color_ramp.elements[1].color=lin("#9a5a26"); link(cof,nz.outputs["Fac"],cr.inputs[0]); link(cof,cr.outputs[0],cof.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    k=.0315; prof=[(0,0),(.50,0),(.56,.02),(.60,.08),(.78,.5),(.93,1.05),(1,1.62),(1.0,1.66),(.975,1.675),(.95,1.655),(.93,1.6),(.86,1.05),(.71,.5),(.5,.14),(0,.12)]
    cup=lathe([(r*k,z*k) for r,z in prof],cer); cf=lathe([(0,1.42*k),(.5*k,1.42*k),(.88*k,1.42*k),(.903*k,1.435*k)],cof); sau=lathe([(r*k,z*k) for r,z in[(0,-.10),(.6,-.10),(.66,-.07),(1.1,.0),(1.62,.14),(1.66,.165),(1.62,.185),(1.1,.06),(.7,.0),(0,.0)]],cer)
    hv=[];hf=[];N=40;M=16
    for i in range(N+1):
        a=math.pi*(-.56+1.12*i/N); c=Vector((.80+.50*math.cos(a)-.05*(abs(a)/1.76)**4,0,.92+.44*math.sin(a))); t=Vector((-math.sin(a),0,math.cos(a))); nn=Vector((math.cos(a),0,math.sin(a))); rr2=.085+.012*abs(a/1.76)**3
        for j in range(M): b=2*math.pi*j/M; q=c+nn*rr2*math.cos(b)*.8+Vector((0,1,0))*rr2*1.25*math.sin(b); hv.append(tuple(q*k))
    hf=[(i*M+j,i*M+(j+1)%M,(i+1)*M+(j+1)%M,(i+1)*M+j) for i in range(N) for j in range(M)]; hd=obj("h",hv,hf,cer)
    CP=Vector((.002,-.020,.050)); 
    for o in(cup,cf,sau,hd): o.location=CP; o.rotation_euler=(.34,-.13,-.35)
    # beans
    bm=mat("bean","#3a1a0b",.33,0,Coat_Weight=.25,Coat_Roughness=.25); nb=bump(bm,260,.25,.0006,5); cr=nd(bm,"ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=lin("#2a1107"); cr.color_ramp.elements[1].color=lin("#6a3416"); link(bm,nb.outputs["Fac"],cr.inputs[0]); link(bm,cr.outputs[0],bm.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    bv=[];bf=[];N,M=64,40
    for j in range(M+1):
        for i in range(N):
            th=math.pi*j/M; a=2*math.pi*i/N; x=math.sin(th)*math.cos(a)*.72; y=math.cos(th)*1.08; z=math.sin(th)*math.sin(a); z*=(.34 if z>0 else .62)
            if z>=-.02: 
                u=x-.05*math.sin(y*2.6); z-=.17*math.exp(-(u/.075)**2)*max(0,1-abs(y)/1.02)**.4; z+=.05*math.exp(-((abs(u)-.17)/.1)**2)
            bv.append((x,y,z))
    bf=[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(M) for i in range(N)]; b0=obj("bean",bv,bf,bm); b0.scale=(.0056,)*3
    pos=[(-.058,-.02,.112),(.060,-.03,.128),(-.050,.00,.158),(.066,.02,.072),(-.066,-.05,.060),(.040,-.09,.030),(-.030,-.11,.150),(.054,.01,.176),(-.016,-.05,.139),(-.075,.03,.19),(.022,-.13,.105),(-.048,-.10,.012)]
    for i,pp in enumerate(pos): o=b0 if i==0 else b0.copy(); (i and col.objects.link(o)); o.location=pp; o.rotation_euler=(random.uniform(0,6),random.uniform(0,6),random.uniform(0,6)); s=.0056*random.uniform(.9,1.15); o.scale=(s,)*3
    for pp in((.075,-.06,.0035),(-.082,-.045,.0035),(.05,-.10,.0035)): o=b0.copy(); col.objects.link(o); o.location=pp; o.rotation_euler=(random.choice((.1,3.1)),.1,random.uniform(0,6))
    area((.22,-.16,.30),(.0,.0,.08),.14,.2,1.9,"#FFE9DA"); area((-.26,-.10,.16),(0,0,.08),.05,.26,1.0,"#E020F0"); area((.05,.24,.34),(0,0,.1),.2,.05,1.6,"#DC9CFF"); area((0,-.4,.02),(0,0,.06),.3,.06,.12,"#9A3EFB")
    star((.052,-.005,.196),.0165,(math.pi/2+.1,0,.3),5)
    look((.0,-.66,.125),(0,0,.099),88,5.0,(.0,-.045,.10))
r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=SPP; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=10; c.transmission_bounces=8; c.sample_clamp_indirect=6; c.caustics_refractive=False; c.caustics_reflective=False
r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,PCT; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'; sc.view_settings.exposure=0
r.threads_mode='FIXED'; r.threads=int(A[4]) if len(A)>4 else 2
# lens glow
sc.use_nodes=True; nt=sc.node_tree; rl=nt.nodes.new("CompositorNodeRLayers"); g=nt.nodes.new("CompositorNodeGlare"); cp=nt.nodes.new("CompositorNodeComposite")
try: g.glare_type='BLOOM'; g.inputs["Threshold"].default_value=1.2; g.inputs["Strength"].default_value=.35; g.inputs["Size"].default_value=.6
except Exception as ex: print("glare",ex)
nt.links.new(rl.outputs["Image"],g.inputs["Image"]); nt.links.new(g.outputs["Image"],cp.inputs["Image"])
r.filepath=OUT; r.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True); print("DONE")
