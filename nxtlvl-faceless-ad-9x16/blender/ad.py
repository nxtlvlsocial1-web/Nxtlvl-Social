# The whole ad as one continuous photoreal take, 28 s at 30 fps.
#   blender -b -P ad.py -- <outdir> <first> <last> <pct> <samples> [step] [gpu|cpu] [threads]
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from products import *
import json, bmesh, numpy as np
from mathutils import Matrix, Quaternion, Euler
A=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]
OUT,F0,F1,PCT,SPP=A[0],int(A[1]),int(A[2]),int(A[3]),int(A[4]); STEP=int(A[5]) if len(A)>5 else 1; DEV=A[6] if len(A)>6 else "cpu"; TH=int(A[7]) if len(A)>7 else 0
FPS=30; V=lambda *a:Vector(a); I4=Quaternion(); R_=random.Random(11)
# ---------- timing ----------
HIT=dict(cam=1.2,chair=1.9,light=2.6); SWIRL=3.35; PHONE=4.6; SWIPE=(5.3,5.95,6.5); DIVE=7.5; CUP=7.72; WAKE=9.1; SWAP=(11.0,11.75,12.5); PF=13.45; HERO=(13.5,14.25,15.0,15.75); D0=16.5; STN=(16.5,17.5,18.5,19.5); RING=20.5; PULL=22.5; LAND=23.35; BACK=24.45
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
# ---------- room ----------
fl=mat("floor","#555555"); tex(fl,"concrete_floor_worn_001",.42,.25,.75,(.36,.34,.42,1)); obj("floor",[(-7,-8,0),(7,-8,0),(7,3.2,0),(-7,3.2,0)],[(0,1,2,3)],fl)
flutes(2.3,.21,10,6)
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; e=w.node_tree.nodes.new("ShaderNodeTexEnvironment"); e.image=bpy.data.images.load(D+"studio.hdr"); bg=w.node_tree.nodes["Background"]; w.node_tree.links.new(e.outputs[0],bg.inputs[0])
# wall light: [dark .. full], dims when the lamp is smashed, comes alive with colour when the star dives in
def wall(t):
    k=1.-.42*(1-ss(.6,1.1,t))-.80*ss(HIT["light"],HIT["light"]+.5,t); k+=.10*ss(PHONE-.1,PHONE+.4,t); k+=.62*ss(DIVE-.03,DIVE+.3,t); k-=.50*ss(PULL,LAND-.1,t); k-=.20*ss(LAND,LAND+.9,t)
    if HIT["light"]<t<HIT["light"]+.35: k*=1 if int(t*30)%3 else .45                                                   # lamp flicker
    return k
HUE=[(0,0),(7.45,0),(7.9,1),(10.85,1),(11.15,2),(11.65,2),(11.9,1),(12.4,1),(12.65,2),(13.3,2),(13.6,1),(16.3,1),(16.7,0),(17.4,0),(17.7,1),(18.4,1),(18.7,2),(19.4,2),(19.7,1),(20.4,1),(20.9,0),(28.0,0)]
def hue(t):
    for (a,x),(b,y) in zip(HUE,HUE[1:]):
        if a<=t<=b: k=ss(a,b,t); return [(1-k)*(x==i)+k*(y==i) for i in range(3)]
    return [1,0,0]
def lamp(o,e0,cols,gain=wall):
    C=[lin(c)[:3] for c in cols]; val(o.data,"energy",lambda t:e0*gain(t)); 
    for i in range(3): val(o.data,"color",lambda t,i=i:sum(h*C[j][i] for j,h in enumerate(hue(t))),i)
lamp(area((-.3,1.0,1.75),(-.3,2.3,1.35),3.4,.16,1,"#C45CFF"),42,("#C45CFF","#FF2C9C","#6A5CFF"))
lamp(area((.9,.9,.55),(.5,2.3,1.0),2.6,.2,1,"#8A10F0"),56,("#8A10F0","#9A00F0","#2A18F8"))
lamp(area((-1.9,.8,2.3),(-1.2,2.3,1.9),1.2,.5,1,"#9410FF"),22,("#9410FF","#7010FF","#5010FF"))
lamp(area((2.0,.9,2.4),(1.4,2.3,1.9),.9,.4,1,"#9410FF"),12,("#9410FF","#FF6A70","#9410FF"))
val(bg.inputs[1],"default_value",lambda t:.018*(.35+.65*wall(t)))
side=lambda t:max(.28,wall(t)); lamp(area((-2.1,-1.6,1.9),(-.4,.0,.8),.5,1.5,1,"#B040FF"),36,("#B040FF","#E020F0","#8A5CFF"),side); lamp(area((2.1,-1.4,1.0),(.1,0,.8),.4,1.4,1,"#D070FF"),15,("#D070FF","#FF9A8C","#D070FF"),side)
top=area((-.2,1.5,2.6),(0,0,.7),1.6,.3,1,"#DC9CFF"); val(top.data,"energy",lambda t:34*side(t))
key=area((1.7,-2.3,3.3),(0,-.1,.85),.8,1.1,1,"#FFEFE6"); val(key.data,"energy",lambda t:(330*(1-ss(.6,1.1,t))+18)*(t<HIT["light"])+ (6*ss(PHONE,PHONE+.5,t) if t<DIVE else 118*(1+.9*ss(12.45,12.6,t)*(1-ss(13.3,13.5,t)))*ss(DIVE,DIVE+.35,t)*(1-.55*ss(PULL,PULL+.6,t)+.25*ss(BACK-.2,BACK+.3,t))))
# ---------- the star's route ----------
CP=V(0,-.55,.66); HOV=V(0,-.55,1.02); LC=V(0,-.3,1.12); LS=1.28/790; STARL=LC+V((734-395)*LS,-.01,(144-59)*LS)
starP=path([(0,(1.7,-1.2,2.0)),(.85,(1.5,-1.0,1.9)),(HIT["cam"],(-.50,.12,1.15)),(1.5,(-1.0,-.7,1.6)),(HIT["chair"],(.06,-.05,.74)),(2.2,(.75,-.9,.75)),(HIT["light"],(.50,.25,1.48)),(2.95,(.18,-.5,1.3)),(3.3,HOV),(4.3,HOV+V(0,0,.0)),(PHONE,(0,-.2,1.0)),(6.7,(.9,-4.0,1.9)),(7.0,(.55,-3.2,1.55)),(DIVE,(0,.06,.92)),
  (7.9,(-.5,-.5,1.5)),(8.5,(.56,-.75,1.45)),(WAKE-.15,(.70,-.9,.42)),(WAKE+.12,(0,-1.25,.45)),(WAKE+.4,(-.72,-.8,.75)),(WAKE+.7,(-.1,.1,1.25)),(10.2,(.52,-.45,1.47)),(10.75,(.52,-.5,1.45)),(11.0,(.05,-1.15,.62)),(11.22,(-.55,-.7,1.1)),(11.5,(.45,-.3,1.50)),(11.75,(-.05,-1.15,.62)),(11.97,(.55,-.7,1.1)),(12.25,(-.40,-.3,1.50)),(12.5,(.05,-1.15,.62)),(12.72,(-.55,-.7,1.1)),(13.0,(.45,-.4,1.48)),(13.25,(.7,-.9,1.3)),(13.55,(.0,-1.25,1.62)),(14.25,(-.55,-1.1,.42)),(15.0,(.58,-1.1,1.38)),(15.75,(-.55,-1.1,.48)),(16.2,(.5,-1.0,1.25)),(D0,(0,-.5,.95)),(16.85,(-.9,-.6,1.5)),
  (17.25,(-1.1,-.6,.8)),(STN[1],(0,-.5,.95)),(17.85,(.95,-.6,1.5)),(18.25,(1.1,-.6,.8)),(STN[2],(0,-.5,.95)),(18.85,(-.9,-.6,1.5)),(19.25,(-1.1,-.6,.8)),(STN[3],(0,-.5,.95)),(19.85,(.95,-.6,1.5)),(20.2,(1.0,-.6,1.2)),(RING+.25,(0,-.3,.98)),(PULL,(0,-.3,.98)),(LAND-.12,(0,-.9,1.02)),(LAND+.45,STARL),(28.0,STARL)])
def starS(t):
    k=.155*(1+.07*math.sin(t*3)); k*=ss(PHONE+.0,PHONE-.22,t) if t<5 else (ss(6.68,6.8,t)*ss(DIVE+.02,DIVE-.05,t) if t<7.52 else ss(7.55,7.75,t))
    k*=1+.55*ss(RING,RING+.5,t)*(1-ss(PULL,LAND-.1,t))+1.0*ss(PULL+.3,LAND-.05,t)*(1-ss(LAND,LAND+.4,t)); k*=mix(1,.62,ss(8,9,t)*(1-ss(RING,RING+.3,t)))
    return mix(k,57*LS,ss(LAND,LAND+.5,t))
def spin(t): return .35*math.sin(t*1.3)*(1-ss(LAND,LAND+.5,t))+sum(2*math.pi*ss(a-.3,a+.3,t) for a in(*HIT.values(),WAKE,*SWAP,*STN))*.25-2*math.pi*out3((t-LAND+.1)/.9)*(t>LAND-.1)
face_q=Matrix.Rotation(math.pi/2,3,'X').to_quaternion()
def starQ(t): return Quaternion((0,1,0),spin(t))@Quaternion((0,0,1),.45*math.sin(t*.9)*(1-ss(LAND,LAND+.5,t)))@face_q
so,sc_,sl=star((0,0,0),1.,(0,0,0),1.9)
for q in(so,sc_): anim(q,lambda t:(starP(t),starQ(t),starS(t),starS(t)>.002)); q.location=(0,0,0)
sl.location=(0,0,0); anim(sl,lambda t:(starP(t)+V(0,-.16,0),I4,1,True)); sl.data.shadow_soft_size=.06
val(sl.data,"energy",lambda t:(1.6+6*ss(2.6,3.2,t)*(1-ss(7.5,8,t)))*min(1,starS(t)/.1)+sum(60*math.exp(-max(0,t-h)*11)*(t>=h) for h in(*HIT.values(),PHONE,DIVE,WAKE,*SWAP,LAND)))
# sparks shed along the route
SPK=[]; t=.95
while t<LAND+.5:
    if (starP(t+.02)-starP(t-.02)).length/.04>1.3: SPK.append((t,None))
    t+=.034
for h in(*HIT.values(),PHONE,WAKE,*SWAP,LAND): SPK+=[(h+R_.random()*.04,1) for _ in range(20)]
spm=[emis("spk",c,s) for c,s in(("#B070FF",14),("#FF7AD0",10),("#F3DCFF",16))]; sp0=[ball(1,m,2) for m in spm]; [setattr(o,"hide_render",True) for o in sp0]
for i,(te,b) in enumerate(SPK):
    o=sp0[i%3].copy(); o.hide_render=False; col.objects.link(o); P0=starP(te); d=V(R_.gauss(0,1),R_.gauss(0,1),R_.gauss(0,1)).normalized()*(R_.uniform(.35,.95) if b else R_.uniform(.03,.14)); L=R_.uniform(.5,1.1) if b else R_.uniform(.3,.7); r=R_.uniform(.003,.008)
    anim(o,lambda t,te=te,P0=P0,d=d,L=L,r=r:(P0+d*out3((t-te)/L*.9)+V(0,0,-.18*max(0,t-te)**2),I4,r*max(0,1-(t-te)/L),te<=t<te+L))
# ---------- the film set ----------
black=mat("blackmetal","#15131a",.32,.9); steel=mat("steel","#8d8a94",.25,1); bump(black,220,.05,.0005)
wood=mat("wood","#5a3520",.38,0,Coat_Weight=.35,Coat_Roughness=.2); nz=bump(wood,9,.12,.0015,8,(14,14,1)); cr=nd(wood,"ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=lin("#2c170c"); cr.color_ramp.elements[1].color=lin("#7c4c2c"); link(wood,nz.outputs["Fac"],cr.inputs[0]); link(wood,cr.outputs[0],wood.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
canvas=mat("canvas","#17141c",.9,0,Sheen_Weight=.5); bump(canvas,520,.5,.0012,2)
def group(build):
    a=set(bpy.data.objects); build(); return [o for o in bpy.data.objects if o not in a]
def chair():
    R=V(.05,.05,0); ang=-.38; rt=lambda p:(R.x+p[0]*math.cos(ang)-p[1]*math.sin(ang),R.y+p[0]*math.sin(ang)+p[1]*math.cos(ang),p[2]); W,DP,sh,ah,bh=.29,.215,.455,.66,.90
    for y in(-DP,DP): plank(rt((-W,y,.045)),rt((W,y,sh-.01)),.036,.02,wood); plank(rt((W,y+.022,.045)),rt((-W,y+.022,sh-.01)),.036,.02,wood)
    for x in(-W,W):
        plank(rt((x,-DP-.05,.022)),rt((x,DP+.06,.022)),.04,.03,wood,.008); plank(rt((x,-DP-.02,sh)),rt((x,DP+.03,sh)),.034,.03,wood); plank(rt((x,-DP-.045,ah)),rt((x,DP+.03,ah)),.026,.055,wood,.01); plank(rt((x,-DP+.01,sh)),rt((x,-DP+.01,ah)),.026,.03,wood); plank(rt((x,DP,sh)),rt((x,DP+.045,bh)),.026,.032,wood)
    def cloth(p00,p10,p01,p11,sag,t=.004,nx=24,ny=12):
        v=[]; P=[Vector(rt(p)) for p in(p00,p10,p01,p11)]; nn=((P[1]-P[0]).cross(P[2]-P[0])).normalized()
        for j in range(ny+1):
            for i in range(nx+1): a,b=i/nx,j/ny; q=(P[0]*(1-a)+P[1]*a)*(1-b)+(P[2]*(1-a)+P[3]*a)*b; v.append(tuple(q-nn*(sag*4*a*(1-a)+.0025*math.sin(a*38+b*9)*math.sin(b*3.14))))
        f=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; o=obj("cloth",v,f,canvas); o.modifiers.new("t","SOLIDIFY").thickness=t
    cloth((-W,-DP,sh+.016),(W,-DP,sh+.016),(-W,DP,sh+.016),(W,DP,sh+.016),.026); cloth((-W-.005,DP+.018,bh-.17),(W+.005,DP+.018,bh-.17),(-W-.005,DP+.03,bh),(W+.005,DP+.03,bh),-.018)
    w_=words('CAST',.105,rt((0,DP-.006,bh-.085)),mat('paint','#EDE6F2',.7)); w_.rotation_euler=(math.pi/2,0,ang)
T=V(-.52,.28,1.0)
def filmcam():
    bpy.ops.import_scene.gltf(filepath=D+"vintage_video_camera/vintage_video_camera.gltf"); im=[o for o in bpy.context.selected_objects if o.type=='MESH']; bpy.context.view_layer.update()
    c=[o.matrix_world@Vector(c) for o in im for c in o.bound_box]; lo=V(*[min(p[i] for p in c) for i in range(3)]); hi=V(*[max(p[i] for p in c) for i in range(3)])
    M=Matrix.Translation(T)@Matrix.Rotation(.42,4,'Z')@Matrix.Scale(.34/(hi.z-lo.z),4)@Matrix.Translation(-V((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
    for o in im: mw=M@o.matrix_world; o.parent=None; o.matrix_world=mw
def tripod():
    rod(T-V(0,0,.03),T,.06,black); rod(T-V(0,0,.10),T-V(0,0,.03),.035,steel); rod(T-V(0,0,.14),T-V(0,0,.09),.055,black); rod(T+V(.03,.05,-.06),T+V(.12,.34,-.20),.008,black); rod(T+V(.12,.34,-.20),T+V(.15,.43,-.245),.014,black)
    for i in range(3):
        a=i*2.094+.35; d=V(math.sin(a),math.cos(a),0); s=V(d.y,-d.x,0); top=T-V(0,0,.12); ft=V(T.x,T.y,.02)+d*.33; mid=top.lerp(ft,.56)
        for k in(-1,1): plank(top+d*.03+s*k*.026,mid+s*k*.022,.02,.018,wood)
        plank(top.lerp(ft,.42),ft,.024,.02,wood); rod(mid-s*.04,mid+s*.04,.02,black)
diff=mat("diff","#ffffff",.6,0); soft=mat("soft","#0d0c10",.75); LP=V(.50,.45,1.50); aim=(V(.05,-.2,.7)-LP).normalized(); lq=aim.to_track_quat('Z','Y')
# the lamp cloth: brighter in the middle, a faint weave, so it reads as fabric with a bulb behind it
di=diff.node_tree.nodes["Principled BSDF"]; tc=nd(diff,"ShaderNodeTexCoord"); gr=nd(diff,"ShaderNodeTexGradient",gradient_type='SPHERICAL'); mp=nd(diff,"ShaderNodeMapping"); link(diff,tc.outputs["UV"],mp.inputs[0]); mp.inputs["Location"].default_value=(-.5,-.5,0); mp.inputs["Scale"].default_value=(1,1,1)
link(diff,mp.outputs[0],gr.inputs[0]); rp=nd(diff,"ShaderNodeValToRGB"); rp.color_ramp.elements[0].position=.0; rp.color_ramp.elements[0].color=(.10,.05,.16,1); rp.color_ramp.elements[1].position=.85; rp.color_ramp.elements[1].color=(1,.93,.90,1); link(diff,gr.outputs[1],rp.inputs[0]); link(diff,rp.outputs[0],di.inputs["Emission Color"]); di.inputs["Base Color"].default_value=(.5,.45,.55,1)
val(bs(diff)["Emission Strength"],"default_value",lambda t:4.2*(1 if t<HIT["light"] else (.9 if int(t*30)%2 and t<HIT["light"]+.3 else .25*math.exp(-(t-HIT["light"])*3))))
def light():
    wf=hf=.30; P=lambda x,y,z:tuple(LP+lq@V(x,y,z)); fr=[(-wf,-hf),(wf,-hf),(wf,hf),(-wf,hf)]
    o=obj("df",[P(x*.96,y*.96,.0) for x,y in fr],[(0,1,2,3)],diff,False); uv=o.data.uv_layers.new(name="u"); [setattr(uv.data[i],"uv",c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))]; o.modifiers.new("s","SOLIDIFY").thickness=.004
    obj("sb",[P(x,y,.03) for x,y in fr]+[P(x*.24,y*.24,-.26) for x,y in fr],[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],soft,False).modifiers.new("s","SOLIDIFY").thickness=.008
    rod(P(0,0,-.40),P(0,0,-.24),.06,black); hx=Vector(P(0,0,-.34)); rod((hx.x,hx.y,.25),(hx.x,hx.y,hx.z),.013,steel); rod((hx.x,hx.y,.2),(hx.x,hx.y,.9),.018,black)
    for i in range(3): a=i*2.094+.4; rod((hx.x,hx.y,.42),(hx.x+math.sin(a)*.36,hx.y+math.cos(a)*.36,.015),.010,black)
la=area(tuple(LP+aim*.06),tuple(LP+aim),.55,.55,1,"#FFF0F4"); val(la.data,"energy",lambda t:34 if t<HIT["light"] else (26 if int(t*30)%2 and t<HIT["light"]+.3 else 0))
inner=emis("inner","#9A08FF",4); val(bs(inner)["Emission Strength"],"default_value",lambda t:2.3*(.45+.55*math.exp(-max(0,t-2.6)*1.2))+3*ss(3.6,4.4,t))
def shatter(objs,n,seed):
    """Cut the real models into solid pieces; the cut faces glow violet: inside, it was never real."""
    rng=random.Random(seed); dg=bpy.context.evaluated_depsgraph_get(); big=bmesh.new(); mats=[]; uvn="u"
    for o in objs:
        ev=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(ev,depsgraph=dg); me.transform(o.matrix_world); mp=[]
        for m in me.materials: 
            if m not in mats: mats.append(m)
            mp.append(mats.index(m))
        for p in me.polygons: p.material_index=mp[p.material_index] if mp else 0
        if me.uv_layers: me.uv_layers[0].name=uvn
        big.from_mesh(me); bpy.data.meshes.remove(me)
    for ed in big.edges: ed.smooth=len(ed.link_faces)==2 and ed.calc_face_angle(0)<.7
    for f in big.faces: f.smooth=True
    vs=[v.co.copy() for v in big.verts]; fs=[f.calc_center_median() for f in big.faces for _ in range(1+int(min(12,f.calc_area()*900)))]; pts=[rng.choice(fs)+V(rng.gauss(0,.015),rng.gauss(0,.015),rng.gauss(0,.015)) for _ in range(n)]; mats.append(inner); res=[]
    for i,p in enumerate(pts):
        bm=big.copy()
        for q in sorted((q for j,q in enumerate(pts) if j!=i),key=lambda q:(q-p).length):
            if not bm.verts or max((v.co-p).length for v in bm.verts)<(q-p).length/2: break
            g=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(p+q)/2,plane_no=(q-p).normalized(),clear_outer=True,dist=1e-5); ce=[x for x in g["geom_cut"] if isinstance(x,bmesh.types.BMEdge)]
            if ce:
                for f in bmesh.ops.holes_fill(bm,edges=ce,sides=0)["faces"]: f.material_index=len(mats)-1; f.smooth=False
        if len(bm.faces)<3: bm.free(); continue
        c=sum((v.co for v in bm.verts),V(0,0,0))/len(bm.verts); bmesh.ops.translate(bm,verts=bm.verts[:],vec=-c); me=bpy.data.meshes.new("frag"); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; o=bpy.data.objects.new("frag",me); col.objects.link(o); res.append((o,c))
    big.free(); return res
PC=V(0,0,.93); PW,PH=.58,1.22
def fly(objs,frs,th,power,seed):
    rng=random.Random(seed); hp=starP(th); dirn=(starP(th+.03)-starP(th-.03)).normalized()
    for o in objs: o.rotation_mode='QUATERNION'; L,Q,S=o.location.copy(),o.rotation_quaternion.copy(),o.scale.copy(); val(o,"hide_render",lambda t,th=th:t>=th)
    for i,(o,c) in enumerate(frs):
        away=(c-hp); k=1/(1+1.1*away.length); v=(away.normalized()+dirn*.45+V(rng.gauss(0,.28),-.35+rng.gauss(0,.25),.30+rng.gauss(0,.25)))*power*k*rng.uniform(.6,1.25); ax=V(rng.gauss(0,1),rng.gauss(0,1),rng.gauss(0,1)).normalized(); wv=rng.uniform(.8,2.6)
        tgt=PC+V(rng.uniform(-.5,.5)*PW,rng.uniform(-.02,.05),rng.uniform(-.5,.5)*PH); t0=SWIRL+rng.uniform(0,.35); size=max(o.dimensions); fs=min(.55,.10/max(size,.01))
        def f(t,c=c,v=v,ax=ax,wv=wv,tgt=tgt,t0=t0,fs=fs,th=th):
            tau=max(0,t-th); p=c+v*(.62*(1-math.exp(-tau*5))+.07*tau); p.z=max(.06,p.z-.02*tau*tau); q=Quaternion(ax,wv*(1-math.exp(-4*tau))+.30*tau)
            k=cl((t-t0)/(PHONE-.03-t0)); e=k*k*(3-2*k)*k**.4 if k>0 else 0
            if e>0: d=p-PC; r=math.hypot(d.x,d.y); a=math.atan2(d.y,d.x)+e*3.6*(1-e*.25); ring=V(PC.x+r*math.cos(a),PC.y+r*math.sin(a)*.8,p.z); p=ring.lerp(tgt,e**1.6); q=Quaternion(ax,wv+.3*tau+e*5)
            return p,q,mix(1,fs,e),th<=t<PHONE+.02
        anim(o,f)
g1=group(filmcam); g2=group(tripod); g3=group(chair); g4=group(light); bpy.context.view_layer.update()
if F0<=PHONE*FPS+2:
    fly(g1,shatter(g1,34,1),HIT["cam"],1.15,1); fly(g2,shatter(g2,20,2),HIT["cam"]+.03,.7,2); fly(g3,shatter(g3,40,3),HIT["chair"],1.1,3); fly(g4,shatter(g4,34,4),HIT["light"],1.05,4)
else:
    for o in g1+g2+g3+g4: o.hide_render=True
# ---------- phone ----------
ti=mat("ti","#4a4454",.28,1); bump(ti,120,.04,.0015); gl=mat("glassf","#020204",.12,0,Specular_IOR_Level=.3); ph=empty("phone"); T_=PW*.107
hang(card(PW,PH,T_,PW*.161,ti,.009),ph); hang(face(PW*.954,PH*.978,PW*.144,gl,-T_/2-.002),ph)
sm=mat("scr","#000000",.14,0,Specular_IOR_Level=.25); it=nd(sm,"ShaderNodeTexImage"); im=bpy.data.images.load(HERE+"/screens/s_0001.png"); im.source='SEQUENCE'; it.image=im; u=it.image_user; u.frame_duration=279; u.frame_start=int(4.5*FPS); u.frame_offset=0; u.use_auto_refresh=True; link(sm,it.outputs[0],bs(sm)["Emission Color"])
val(bs(sm)["Emission Strength"],"default_value",lambda t:.95 if t<DIVE else .95+.25*ss(DIVE,DIVE+.15,t)+2.5*math.exp(-(t-DIVE)*9)); hang(face(PW*.92,PH*.962,PW*.129,sm,-T_/2-.004),ph)
def phoneF(t):
    k=spring(t-PHONE+.05,2.0,6); sw=sum(math.exp(-((t-s-.10)/.11)**2) for s in SWIPE); g=ss(DIVE+.1,DIVE+.9,t); hitk=math.exp(-max(0,t-DIVE)*7)*(t>=DIVE)
    p=PC+V(.02*math.sin(t*1.1),.55*g-.02+.25*hitk,.03*math.sin(t*1.7)+.16*g); q=Euler((-.05-.16*sw+.05*math.sin(t*.9)-.30*hitk,0,-.26*math.cos((t-PHONE)*.85)+(6.283*(out3((t-PHONE+.1)/.75)-1) if t<PHONE+.7 else 0))).to_quaternion(); o=ss(PF-.25,PF+.05,t)
    return p+V(0,1.0*o,0),q,max(.001,(.2+.8*k)*(1-o)),PHONE-.05<=t<PF+.05
anim(ph,phoneF)
def child_vis(e,fn):
    for c in e.children_recursive: val(c,"hide_render",lambda t:not fn(t)[3])
child_vis(ph,phoneF)
for i,s in enumerate(SWIPE):                       # every swiped clip flies off the phone
    m=mat("cl","#000000",.25,0,Coat_Weight=.5); im=nd(m,"ShaderNodeTexImage"); im.image=bpy.data.images.load(HERE+f"/screens/clip{i}.png"); link(m,im.outputs[0],bs(m)["Base Color"]); link(m,im.outputs[0],bs(m)["Emission Color"]); bs(m)["Emission Strength"].default_value=.28
    e=empty("fling"); back=mat("bk","#3a3a40",.4); hang(card(PW*.90,PH*.95,.012,.07,back,.004),e); hang(face(PW*.90,PH*.95,.07,m,-.0075),e); sgn=(-1,1,-1)[i]
    def f(t,s=s,sgn=sgn):
        x=max(0,t-s-.04); k=out3(x/.25); return PC+V(sgn*(.18*k+1.0*x),-.10-1.1*x-.10*k,.55*k+2.1*x-1.3*x*x),Euler((-.5*k-1.6*x,sgn*(.35*k+1.3*x),sgn*.6*x)).to_quaternion(),mix(1,.72,k),s+.04<=t<s+1.5
    anim(e,f); child_vis(e,f)
# ---------- the cup: plain clay until the star sweeps round it ----------
K=.335
def wake(name,real,clay="#77767c"):
    """A dull clay skin that burns off upwards, with a glowing edge."""
    nt=real.node_tree; outn=nt.nodes["Material Output"]; pb=nt.nodes["Principled BSDF"]; cb=nt.nodes.new("ShaderNodeBsdfPrincipled"); cb.inputs["Base Color"].default_value=lin(clay); cb.inputs["Roughness"].default_value=.85
    g=nt.nodes.new("ShaderNodeNewGeometry"); sx=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Position"],sx.inputs[0]); n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=9; ad=nt.nodes.new("ShaderNodeMath"); ad.operation='MULTIPLY_ADD'; nt.links.new(n.outputs["Fac"],ad.inputs[0]); ad.inputs[1].default_value=.16; nt.links.new(sx.outputs[2],ad.inputs[2])
    v=nt.nodes.new("ShaderNodeValue"); d=nt.nodes.new("ShaderNodeMath"); d.operation='SUBTRACT'; nt.links.new(v.outputs[0],d.inputs[0]); nt.links.new(ad.outputs[0],d.inputs[1]); mr=nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=0; mr.inputs["From Max"].default_value=.02; nt.links.new(d.outputs[0],mr.inputs[0])
    mx=nt.nodes.new("ShaderNodeMixShader"); nt.links.new(mr.outputs[0],mx.inputs[0]); nt.links.new(cb.outputs[0],mx.inputs[1]); nt.links.new(pb.outputs[0],mx.inputs[2])
    em=nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value=lin("#C070FF"); em.inputs[1].default_value=14; rg=nt.nodes.new("ShaderNodeValToRGB"); E=rg.color_ramp.elements; E[0].position=.0; E[0].color=(0,0,0,1); E[1].position=1; E[1].color=(0,0,0,1); c=rg.color_ramp.elements.new(.5); c.color=(1,1,1,1); m2=nt.nodes.new("ShaderNodeMapRange"); m2.inputs["From Min"].default_value=-.035; m2.inputs["From Max"].default_value=.035; nt.links.new(d.outputs[0],m2.inputs[0]); nt.links.new(m2.outputs[0],rg.inputs[0])
    m3=nt.nodes.new("ShaderNodeMixShader"); nt.links.new(rg.outputs[0],m3.inputs[0]); nt.links.new(mx.outputs[0],m3.inputs[1]); nt.links.new(em.outputs[0],m3.inputs[2]); nt.links.new(m3.outputs[0],outn.inputs[0]); val(v.outputs[0],"default_value",lambda t:mix(.05,1.75,ss(WAKE-.1,WAKE+.65,t))); return real
cer=mat("ceramic","#f1e9ec",.14,0,Coat_Weight=.6,Coat_Roughness=.05); bump(cer,5,.03,.006); wake("c",cer)
CE=SWAP[0]; CC=()
cof=mat("coffee","#2a0f05",.05,0,Coat_Weight=1); nz=bump(cof,4,.10,.012); cr=nd(cof,"ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=.42; cr.color_ramp.elements[0].color=lin("#1c0a04"); cr.color_ramp.elements[1].position=.72; cr.color_ramp.elements[1].color=lin("#9a5a26"); link(cof,nz.outputs["Fac"],cr.inputs[0]); link(cof,cr.outputs[0],bs(cof)["Base Color"]); drop=mat("drop","#3a1607",.04,0,Coat_Weight=1); wake("k",cof,"#5c5b61")
k=K; cupE=empty("cup"); prof=[(0,0),(.50,0),(.56,.02),(.60,.08),(.78,.5),(.93,1.05),(1,1.62),(1.0,1.66),(.975,1.675),(.95,1.655),(.93,1.6),(.86,1.05),(.71,.5),(.5,.14),(0,.12)]
hang(lathe([(r*k,z*k) for r,z in prof],cer),cupE); hang(lathe([(0,1.42*k),(.5*k,1.42*k),(.88*k,1.42*k),(.903*k,1.435*k)],cof),cupE); hang(lathe([(r*k,z*k) for r,z in[(0,-.10),(.6,-.10),(.66,-.07),(1.1,.0),(1.62,.14),(1.66,.165),(1.62,.185),(1.1,.06),(.7,.0),(0,.0)]],cer),cupE)
hv=[];N=40;M=16
for i in range(N+1):
    a=math.pi*(-.56+1.12*i/N); c=V(.80+.50*math.cos(a)-.05*(abs(a)/1.76)**4,0,.92+.44*math.sin(a)); nn=V(math.cos(a),0,math.sin(a)); r2=.085+.012*abs(a/1.76)**3
    for j in range(M): b=2*math.pi*j/M; hv.append(tuple((c+nn*r2*math.cos(b)*.8+V(0,1,0)*r2*1.25*math.sin(b))*k))
hang(obj("h",hv,[(i*M+j,i*M+(j+1)%M,(i+1)*M+(j+1)%M,(i+1)*M+j) for i in range(N) for j in range(M)],cer),cupE)
def cupF(t):
    a=out3((t-CUP)/.7); b=math.sin((t-CUP)*1.5); hop=sum(math.sin(math.pi*cl((t-h+.10)/.34)) for h,_ in CC[:2]); turn=sum(out3((t-h+.10)/.5) for h,_ in CC[:2])*2*math.pi; wob=math.exp(-max(0,t-WAKE)*4)*math.sin((t-WAKE)*17)*(t>=WAKE); o=ss(CE-.16,CE+.02,t); turn+=3.2*in3((t-CE+.22)/.24)
    p=PC.lerp(CP+V(0,0,-.16),a)+V(0,-.35*math.sin(math.pi*a),.028*b+.05*wob+.07*hop); q=Euler((mix(1.1,.30,a)+.05*math.sin(t*1.1)+.07*wob,-.13+.05*b,mix(-3.2,-.45,a)+.22*(t-CUP-.7)*(t>CUP+.7)*.55)).to_quaternion()@Quaternion((0,0,1),turn)
    return p+V(0,0,-.1*o),q,max(.001,mix(.06,1,a)*(1-o)),CUP<=t<CE+.02
anim(cupE,cupF); child_vis(cupE,cupF)
mouth=lambda t:cupF(t)[0]+cupF(t)[1]@V(0,0,1.45*K)
bean=mat("bean","#3a1a0b",.33,0,Coat_Weight=.25,Coat_Roughness=.25); nb=bump(bean,24,.25,.006,5); cr=nd(bean,"ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=lin("#2a1107"); cr.color_ramp.elements[1].color=lin("#6a3416"); link(bean,nb.outputs["Fac"],cr.inputs[0]); link(bean,cr.outputs[0],bs(bean)["Base Color"])
bv=[];N,M=48,30
for j in range(M+1):
    for i in range(N):
        th=math.pi*j/M; a=2*math.pi*i/N; x=math.sin(th)*math.cos(a)*.72; y=math.cos(th)*1.08; z=math.sin(th)*math.sin(a); z*=(.34 if z>0 else .62)
        if z>=-.02: u_=x-.05*math.sin(y*2.6); z-=.17*math.exp(-(u_/.075)**2)*max(0,1-abs(y)/1.02)**.4; z+=.05*math.exp(-((abs(u_)-.17)/.1)**2)
        bv.append((x,y,z))
b0=obj("bean",bv,[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(M) for i in range(N)],bean); b0.hide_render=True; rb=random.Random(8)
for i in range(30):
    o=b0.copy(); o.hide_render=False; col.objects.link(o); a0=i*2.399; rad=rb.uniform(.58,.84); zz=rb.uniform(.28,1.62); sp=rb.uniform(.5,.95); ax=V(rb.gauss(0,1),rb.gauss(0,1),rb.gauss(0,1)).normalized(); s0=rb.uniform(.040,.058); ph0=rb.random()*6; M0=mouth(WAKE+.2)
    def f(t,a0=a0,rad=rad,zz=zz,sp=sp,ax=ax,s0=s0,ph0=ph0,M0=M0):
        x=t-WAKE-.18; e=out3(x/.9); a=a0+sp*x+1.6*e; c=V(CP.x+rad*math.cos(a),CP.y+.10+rad*.9*math.sin(a),zz+.03*math.sin(t*1.6+ph0)); o=in3((t-CE+.30)/.30); p=M0.lerp(c,e)+V(0,0,.35*math.sin(math.pi*min(1,e))*(1-e)); return p.lerp(V(0,-.5,.95),o),Quaternion(ax,ph0+2.2*e+.9*x),s0*min(1,e*3)*(1-.9*o),0<x and t<CE
    anim(o,f)
for i in range(30):                                 # coffee jumps when the star passes
    o=ball(1,drop,3); a=rb.random()*6.28; vz=rb.uniform(1.0,2.0); vr=rb.uniform(.08,.50); r=rb.uniform(.010,.034)*(1.25 if i<8 else 1); t0=WAKE+.12+rb.random()*.10; M0=mouth(t0); off=V(math.cos(a),math.sin(a),0)
    def f(t,off=off,vz=vz,vr=vr,r=r,t0=t0,M0=M0):
        x=max(0,t-t0)*.80; z=vz*x-1.55*x*x; L=2*vz/3.1+.12; st=1+.5*abs(vz-3.1*x)/2; return M0+off*(.10+vr*x)+V(0,0,z),I4,V(r/st**.5,r/st**.5,r*st)*min(1,max(0,t-t0)*12)*ss(L,L-.14,x),0<t-t0 and x<L
    anim(o,f)
# ---------- any product: cake, perfume, chair, each finished in its own world ----------
def show(objs,i,S_,base,tilt,yaw,drift):
    e=empty(f"prod{i}"); t0=SWAP[i]; t1=SWAP[i+1] if i<2 else PF-.03; [hang(o,e,tuple(o.location),tuple(o.rotation_euler)) for o in objs]
    def f(t):
        x=t-t0; k=spring(x+.05,2.0,6.5); o=in3((t-t1+.14)/.16); return V(0,-.50,base+.02*math.sin(t*1.9)-.05*o),Quaternion((1,0,0),tilt+.03*math.sin(t*1.4))@Quaternion((0,0,1),yaw+drift*x-3.0*(1-out3((x+.05)/.55))+2.6*o),max(.001,S_*k*(1-o)),-.05<x<t1-t0+.02
    anim(e,f); child_vis(e,f); return e
plate=lathe([(0,-.022),(.30,-.022),(.34,-.016),(.58,.022),(.60,.030),(.58,.036),(.34,.0),(0,.0)],mat("plate","#F6EDFB",.1,0,Coat_Weight=.7,Coat_Roughness=.04))
show(model("strawberry_chocolate_cake",width=.86)+[plate],0,1.,.62,.42,.5,.5); show(perfume(),1,1.42,.50,.10,.42,-.75); show(model("mid_century_lounge_chair",height=.98),2,1.,.42,.16,-.95,.7)
def orbit(parts,n,t0,t1,size,seed,rad=(.52,.80),zz=(.34,1.55)):
    rb=random.Random(seed)
    for i in range(n):
        a0=i*2.399; r_=rb.uniform(*rad); z=rb.uniform(*zz); sp=rb.uniform(.6,1.2); ax=V(rb.gauss(0,1),rb.gauss(0,1),rb.gauss(0,1)).normalized(); s0=rb.uniform(*size); ph0=rb.random()*6
        def f(t,a0=a0,r_=r_,z=z,sp=sp,ax=ax,s0=s0,ph0=ph0):
            x=t-t0; e=out3((x+.04)/.5); o=in3((t-t1+.14)/.16); a=a0+sp*x+1.3*e; c=V(CP.x+r_*math.cos(a),CP.y+.10+r_*.9*math.sin(a),z+.03*math.sin(t*1.7+ph0)); return V(0,-.5,.8).lerp(c,e*(1-.5*o)),Quaternion(ax,ph0+1.9*e+.8*x),max(.001,s0*min(1,e*2)*(1-o)),-.03<x and t<t1
        for p in parts: o=p.copy(); col.objects.link(o); anim(o,f)
    for p in parts: p.hide_render=True
orbit(strawberry(),13,SWAP[0],SWAP[1],(.055,.085),5); orbit([ball(1,mat("dew","#ffe3ee",.0,0,Transmission_Weight=1,IOR=1.33),4)],34,SWAP[1],SWAP[2],(.008,.042),6,(.42,.78))
# edit tools pop in around the finished cup
def glossy(n,c,r=.18,**k): return mat(n,c,r,0,Coat_Weight=.7,Coat_Roughness=.05,**k)
pink=glossy("pink","#FD219C"); peach=glossy("peach","#FE8985"); vio=glossy("vio","#6A10F5"); lav=glossy("lav","#C77CFA"); wht=glossy("wht","#F6EDFB",.25); ink=glossy("ink","#14052e",.3); blu=glossy("blu","#1E22E0")
fr=mat("frost","#e9d2ff",.16,0,Transmission_Weight=.9,IOR=1.3,Coat_Weight=.5)
def pop(e,t0,p,rot=(0,0,0),amp=.02,t1=PF-.42):
    def f(t): x=t-t0; o=in3((t-t1)/.3); return Vector(p)+V(amp*math.sin(t*1.3+t0),0,amp*1.3*math.sin(t*1.9+t0*3)),Euler((rot[0]+.08*math.sin(t*1.2),rot[1]+.10*math.sin(t*1.5+t0),rot[2]+(1-min(1,spring(x)))*2.4+.16*math.sin(t*.9+t0))).to_quaternion(),max(.001,spring(x)*(1-o)),0<x<t1-t0+.3
    anim(e,f); child_vis(e,f)
def tri(s,t,m):
    p=[(-.42*s,-.5*s),(.52*s,0),(-.42*s,.5*s)]; v=[(x,-t/2,z) for x,z in p]+[(x,t/2,z) for x,z in p]; o=obj("tri",v,[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],m,False); b=o.modifiers.new("b","BEVEL"); b.width=.016; b.segments=4; return o
e=empty("play"); hang(card(.27,.27,.07,.075,vio,.022),e); hang(tri(.125,.05,wht),e,(.006,-.048,0)); pop(e,10.05,(-.53,-.45,1.50),(0,.14,.35))
e=empty("wave"); hang(card(.40,.20,.05,.06,ink,.016),e)
for i in range(9): o=hang(card(.020,.13,.03,.0098,lav if i%2 else wht,.004),e,(-.144+i*.036,-.036,0)); o.rotation_mode='QUATERNION'; anim(o,lambda t,i=i:(V(-.144+i*.036,-.036,0),I4,V(1,1,.28+.72*abs(math.sin(t*(5+i%4)+i*1.7))),True))
pop(e,10.5,(.52,-.45,1.15),(0,-.10,-.30)); child_vis(e,lambda t:(0,0,0,10.5<t<PF-.12))
e=empty("cut"); 
for i,(x,w_,m) in enumerate(((-.135,.15,vio),(.022,.14,pink),(.15,.09,lav))): hang(card(w_,.13,.045,.022,m,.012),e,(x,0,0))
hang(card(.010,.21,.06,.004,emis("ph","#ffffff",4),.002),e,(.10,-.01,0)); pop(e,10.95,(-.50,-.45,1.16),(0,.12,.30))
# ---------- our own finished reels, playing on glass screens ----------
def reelmat(i,k=1.5):
    m=mat(f"reel{i}","#000000",.12,0,Specular_IOR_Level=.3); it=nd(m,"ShaderNodeTexImage"); im=bpy.data.images.load(HERE+f"/screens/r{i}_0001.jpg"); im.source='SEQUENCE'; it.image=im; u=it.image_user; u.frame_duration=444; u.frame_start=396; u.frame_offset=0; u.use_auto_refresh=True; link(m,it.outputs[0],bs(m)["Emission Color"]); bs(m)["Emission Strength"].default_value=k; return m
RM=[reelmat(i) for i in range(4)]; SW_,SH_=.72,1.28
def turn(t): return sum((lambda k:k*k*(3-2*k))(cl((t-h+.20)/.34)) for h in HERO[1:])
for i in range(4):
    e=empty(f"reel{i}"); hang(card(SW_+.03,SH_+.03,.035,.075,ti,.009),e); hang(face(SW_,SH_,.062,RM[i],-.0195),e)
    def f(t,i=i):
        u=i-turn(t); k=spring(t-PF-.05-.05*i,1.9,6); o=in3((t-D0+.20)/.22); c=max(-1.5,min(1.5,u)); p=V(.83*u/(1+.16*abs(u)),-.62+.42*min(2,abs(u)),.95-.45*(1-k)+.015*math.sin(t*1.7+i)); q=Euler((.03*math.sin(t*1.2),0,-.52*c+.05*math.sin(t*1.1)+(1-min(1,k))*1.2+1.8*o)).to_quaternion()
        return p.lerp(V(0,-.5,.95),o),q,max(.001,k*(1-.16*min(1,abs(u)))*(1-o)),PF<t<D0+.02 and abs(u)<2.6
    anim(e,f); child_vis(e,f)
# end card: the reels come back small in a row over the logo, and the last screen is still empty
plus=emis("plus","#FFFFFF",3.0); rim=emis("rim","#C77CFA",3.0); val(bs(rim)["Emission Strength"],"default_value",lambda t:2.2+1.6*math.sin((t-BACK)*4.2)); dark=mat("slot","#1a0638",.25,0,Coat_Weight=.6)
for n in range(5):
    e=empty(f"mini{n}"); w_,h_=.205,.364
    if n<4: hang(card(w_+.012,h_+.012,.014,.026,ti,.004),e); hang(face(w_,h_,.021,RM[n],-.0085),e)
    else: hang(card(w_+.018,h_+.018,.012,.028,rim,.004),e); hang(card(w_,h_,.016,.021,dark,.003),e); hang(card(.075,.014,.01,.005,plus,.002),e,(0,-.014,0)); hang(card(.014,.075,.01,.005,plus,.002),e,(0,-.014,0))
    def f(t,n=n):
        h=t-BACK-.10*n; k=spring(h,2.1,8.5) if h>0 else 0; w=(t-BACK-1.0-.14*n)%1.8; hop=math.sin(math.pi*cl(w/.34))*(t>BACK+1.0+.14*n)*(t<27.6); x=(-.48,-.24,0,.24,.48)[n]
        return V(x*min(1.03,k),-.45,LC.z+.49-.05*(abs(x)/.48)**2-.25*(1-min(1,k))+.008*math.sin(t*1.9+n)+(.030+.02*(n==4))*hop),Euler((0,0,.16*math.sin(t*1.1+n*.8))).to_quaternion(),max(.001,k*(1+.05*hop*(n==4))),h>0
    anim(e,f); child_vis(e,f)
# ---------- four jobs, one after the other, then together round the star ----------
def station(i,build):
    e=empty(f"st{i}"); build(e); T0=STN[i]; T1=STN[i+1] if i<3 else RING-.05
    def f(t):
        x=t-T0; o=in3((t-T1+.13)/.16)
        if t<(RING-.18+.05*i) and t<T1+.03: 
            sgn=(-1,1)[i%2]; return V(0,-.45,.90+.015*math.sin(t*2)),Euler((.02,sgn*.9*o,sgn*(-.26+.34*(x/1.0))+(1-min(1.05,spring(x+.10,2.1,7)))*1.5*sgn)).to_quaternion(),max(.001,1.1*spring(x+.10,2.1,7)*(1-o)),-.09<x<T1-T0+.03
        g=ss(PULL,LAND-.12,t); a=i*math.pi/2+1.25*(t-RING)+.55+in3((t-PULL)/(LAND-PULL))*7; rad=.50*(1+.10*math.sin(math.pi*cl((t-PULL)/.3)))*(1-g**1.5)
        p=V(rad*math.cos(a),-.30-.30*math.sin(a)*1.0*(1-g),.98+.60*rad/.50*math.sin(a)*.92); return p,Euler((0,0,.18*math.sin(t*1.4+i))).to_quaternion(),max(.001,.37*spring(t-RING+.18-.05*i,2.1,6)*(1-g)),RING-.18+.05*i<t<LAND-.1
    anim(e,f); child_vis(e,f); return e
loc=lambda i,t:(t-STN[i]) if t<RING-.18+.05*i else 1.15
def b_script(e):
    paper=mat("paper","#f4eef6",.55); hang(card(.80,1.04,.022,.05,paper,.006),e); pg=mat("page","#000000",.5); it=nd(pg,"ShaderNodeTexImage"); im=bpy.data.images.load(HERE+"/screens/p_0001.png"); im.source='SEQUENCE'; it.image=im; u=it.image_user; u.frame_duration=31; u.frame_start=int(STN[0]*FPS); u.frame_offset=0; u.use_auto_refresh=True; link(pg,it.outputs[0],bs(pg)["Base Color"]); link(pg,it.outputs[0],bs(pg)["Emission Color"]); bs(pg)["Emission Strength"].default_value=.28
    hang(face(.78,1.014,.042,pg,-.0125),e); TP=json.load(open(HERE+"/screens/tips.json"))
    pen=empty("pen"); pen.parent=e; 
    def tip(t): q=TP[int(cl(round(loc(0,t)*30),0,30))]; return V(q[0]*.78,-.03,q[1]*1.014)
    def put(a,b,r,m,r2=None): o=rod(a,b,r,m,r2); o.parent=pen; return o
    put((0,0,0),(.022,-.03,.055),.002,ink,.016); put((.022,-.03,.055),(.18,-.245,.45),.016,pink); put((.18,-.245,.45),(.195,-.266,.49),.017,steel); put((.195,-.266,.49),(.210,-.286,.53),.016,wht)
    pen.rotation_mode='QUATERNION'; anim(pen,lambda t:(tip(t) if t<RING else V(.12,-.03,-.35),Quaternion((0,1,0),.10*math.sin(t*26)*(loc(0,t)<.82)),1,True))
def b_design(e):
    cols=("#0D012E","#2E017E","#5F03D4","#9A3EFB","#FD219C","#FE8985","#FEC49D")
    for j,c in enumerate(cols):
        h=hang(empty("chip"),e); m=glossy("ch"+str(j),c,.22); o=hang(card(.30,.84,.016,.045,m,.006),h,(0,0,.44)); lab=hang(card(.24,.13,.004,.02,wht,.001),h,(0,-.010,.12))
        anim(h,lambda t,j=j:(V(0,-.020*j,-.44),Quaternion((0,1,0),(-.84+.28*j)*min(1.06,spring(loc(1,t)-.10-.02*j,1.5,6))),1,True))
    hang(rod((0,-.16,0),(0,.02,0),.022,steel),e,(0,-.07,-.38),(math.pi/2,0,0))
def b_edit(e):
    hang(card(1.02,.86,.03,.06,ink,.008),e); ROW=(((-.33,.28,vio),(-.02,.30,lav),(.31,.30,peach)),((-.24,.46,pink),(.24,.44,vio)),((-.36,.22,wht),(-.06,.32,blu),(.30,.34,pink)))
    for r,row in enumerate(ROW):
        for j,(x,wd,m) in enumerate(row):
            o=hang(card(wd,.20,.05,.03,m,.013),e); tm=mat(f'th{r}{j}','#000000',.25,0,Coat_Weight=.4); ti_=nd(tm,'ShaderNodeTexImage'); ti_.image=bpy.data.images.load(HERE+f'/pics/clip_{r}{j}.jpg'); link(tm,ti_.outputs[0],bs(tm)['Base Color']); link(tm,ti_.outputs[0],bs(tm)['Emission Color']); bs(tm)['Emission Strength'].default_value=.45; hang(face(wd-.022,.178,.020,tm,-.0262),o)
            def f(t,r=r,j=j,x=x): q=loc(2,t)-.05-.05*j-.04*r; k=min(1.04,spring(q,1.7,8)); cut=.035*ss(.52,.60,loc(2,t))*(-1 if j==0 else 1)*(r==1); return V(x+(1-k)*(1.1,-1.1,1.1)[r]+cut-(.0),-.045-.05*(1-k),.27-.26*r),I4,1,q>0
            anim(o,f); [val(q_,"hide_render",lambda t,f=f:not(f(t)[3] and -.09<t-STN[2]<(1.03 if t<RING-.18 else 99) and (t<LAND-.1 or t>BACK+.22))) for q_ in(o,*o.children)]
    o=hang(card(.014,.94,.03,.005,emis("head","#ffffff",6),.002),e); anim(o,lambda t:(V(mix(-.46,.44,(lambda k:k*k*(3-2*k))(cl((loc(2,t)-.15)/.75))),-.10,0),I4,1,True)); tr=hang(tri(.09,.03,wht),e); anim(tr,lambda t:(V(mix(-.46,.44,(lambda k:k*k*(3-2*k))(cl((loc(2,t)-.15)/.75))),-.10,.49),Quaternion((0,1,0),math.pi/2),1,True))
def b_anim(e):
    X=(-.40,-.13,.14,.41); TOP=(-.30,)*4; TB=(0,.32,.62,.90); Hh=(.72,.50,.62); BR=.115
    def pos(x):
        x=cl(x,0,.9); i=0 if x<TB[1] else(1 if x<TB[2] else 2); k=(x-TB[i])/(TB[i+1]-TB[i]); return V(mix(X[i],X[i+1],k),-.02,mix(TOP[i],TOP[i+1],k)+BR+4*Hh[i]*k*(1-k)),k
    o=hang(ball(BR,wht,5),e)
    def f(t): x=loc(3,t); p,k=pos(x); q=max(math.exp(-(k/.09)**2),math.exp(-((1-k)/.09)**2)); return p+V(0,0,-BR*.34*q),I4,V(1+.24*q,1+.24*q,1-.36*q),True
    anim(o,f)
    for j in range(24):                                                             # the path it has drawn
        x=.9*j/23; p,_=pos(x); d=hang(ball(.015,lav,2),e); anim(d,lambda t,x=x,p=p:(p+V(0,.05,0),I4,max(.001,ss(0,.06,loc(3,t)-x-.05)),True))
    for j in range(4):                                                              # blocks rise to meet the ball and dip when it lands
        d=hang(card(.235,1.,.20,.03,(vio,pink,blu,peach)[j],.012),e); H=TOP[j]+.62; km=emis(f'key{j}',('#C77CFA','#FD219C','#6A7CFF','#FE8985')[j],1.); val(bs(km)['Emission Strength'],'default_value',lambda t,j=j:.25+6*math.exp(-max(0,loc(3,t)-TB[j])*1.6)*(loc(3,t)>=TB[j]-.02)); kd=hang(card(.075,.075,.03,.008,km,.006),e,(X[j],-.115,-.46),(0,math.pi/4,0))
        def g(t,j=j,H=H): x=loc(3,t)-TB[j]; k=min(1.03,spring(loc(3,t)+.02-.03*j,1.6,8)); dip=.045*math.exp(-max(0,x)*9)*math.cos(max(0,x)*26)*(x>=0); h=max(.02,(H-dip)*k); return V(X[j],0,-.62+h/2),I4,V(1,1,h),True
        anim(d,g)
_ba=b_anim
def b_anim(e): _ba(e); hang(card(1.10,.014,.014,.006,emis("line","#E9D2FF",1.2),.002),e,(0,-.112,-.46))
SE=[station(i,b) for i,b in enumerate((b_script,b_design,b_edit,b_anim))]
# ---------- logo ----------
J=json.load(open(HERE+"/logo.json")); lm=mat("logo","#ffffff",.22,0,Coat_Weight=.6,Coat_Roughness=.06,Emission_Color=lin("#FBF6FF"),Emission_Strength=3.2)
for n,c in enumerate(sorted(J["contours"],key=lambda c:min(p[0] for p in c["pts"]))):
    xs=[p[0] for p in c["pts"]]; zs=[p[1] for p in c["pts"]]; cx,cz=(min(xs)+max(xs))/2,(min(zs)+max(zs))/2
    cu=bpy.data.curves.new("l","CURVE"); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=.030; cu.bevel_depth=.0035; cu.bevel_resolution=2; cu.offset=-.0035; s=cu.splines.new("POLY"); s.points.add(len(xs)-1); s.use_cyclic_u=True
    for p,(x,z) in zip(s.points,c["pts"]): p.co=((x-cx)*LS,(cz-z)*LS,0,1)
    o=bpy.data.objects.new("l",cu); col.objects.link(o); cu.materials.append(lm); L=LC+V((cx-395)*LS,0,(144-cz)*LS); t0=LAND+.18+.075*n
    def f(t,L=L,t0=t0): k=min(1.08,spring(t-t0,1.5,6.5)); return L+V(0,.5*(1-k),-.42*(1-k)),Quaternion((1,0,0),math.pi/2-1.5*(1-min(1,out3((t-t0)/.55)))),max(.001,min(1,(t-t0)/.12)),t>t0
    anim(o,f)
# ---------- camera: one take ----------
LZ=V(-.455,.05,1.12)
camP=path([(0,(-.27,-.74,1.25)),(.55,(-.25,-.86,1.24)),(1.08,(.0,-5.0,1.0)),(2.2,(.42,-4.95,1.05)),(3.2,(-.05,-4.75,1.0)),(4.4,(-.35,-4.3,.95)),(5.2,(-.14,-4.02,.92)),(6.8,(.24,-3.95,.92)),(7.34,(.10,-3.3,.94)),(7.6,(0,-3.0,.94)),(8.3,(-.45,-5.0,1.25)),(9.1,(.12,-5.05,1.12)),(10.2,(.50,-5.0,1.10)),(12.8,(-.35,-4.7,1.0)),(13.6,(.25,-4.95,1.0)),(15.0,(-.18,-4.75,1.0)),(16.5,(0,-5.0,1.0)),(17.5,(.14,-4.8,1.0)),(18.5,(-.14,-4.8,1.0)),(19.5,(.14,-4.8,1.0)),(20.6,(0,-5.1,1.0)),(22.5,(.12,-4.7,1.0)),(23.3,(0,-4.4,1.0)),(24.2,(0,-5.15,1.0)),(28.0,(0,-4.95,1.0))],True)
camT=path([(0,LZ+V(-.02,0,.115)),(.55,LZ+V(-.01,0,.12)),(1.08,(0,0,.90)),(3.2,(0,0,.95)),(4.6,(0,-.05,.84)),(7.0,(0,-.05,.84)),(7.45,(0,0,.90)),(8.3,(0,-.3,.90)),(16.5,(0,-.3,.92)),(20.5,(0,-.3,.93)),(23.3,(0,-.3,1.0)),(24.2,(0,-.3,.93)),(28.0,(0,-.3,.93))],True)
def shake(t):
    s=sum(a*math.exp(-(t-h)*9)*(t>=h) for h,a in((HIT["cam"],.030),(HIT["chair"],.030),(HIT["light"],.036),(PHONE,.020),(DIVE,.045),(WAKE,.02),(LAND,.035),*[(s,.016) for s in STN])); return V(math.sin(t*71),0,math.cos(t*83))*s
def cam_pose(t):
    p=camP(t)+shake(t); q=(camT(t)+shake(t)*.4-p).to_track_quat('-Z','Y'); roll=sum(a*math.exp(-((t-h)/.12)**2) for h,a in zip(STN,(.05,-.05,.05,-.05))); return p,q@Quaternion((0,0,1),roll),1,True
cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cam); col.objects.link(co); sc.camera=co; cam.lens=56; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.dof.use_dof=True; cam.dof.aperture_blades=8; anim(co,cam_pose)
foc=path([(0,LZ),(.6,LZ),(1.0,(0,0,.9)),(4.4,(0,-.1,.9)),(7.5,(0,-.05,.9)),(8.3,(0,-.8,.8)),(13.3,(0,-.85,.8)),(13.6,(0,-.62,.9)),(16.3,(0,-.62,.9)),(16.6,(0,-.5,.9)),(28.0,(0,-.32,1))]); val(cam.dof,"focus_distance",lambda t:(foc(t)-camP(t)).length); val(cam.dof,"aperture_fstop",lambda t:mix(6.5,2.6,ss(.5,1.0,t)) if t<8 else mix(2.6,2.0,ss(8,9,t))*mix(1,1.4,ss(13.3,13.6,t)))
# ---------- bake and render ----------
fr_=list(range(F0-1,F1+2)); ts=[f/FPS for f in fr_]; n=len(fr_)
def curves(idb,tracks):
    idb.animation_data_create(); ac=idb.animation_data.action or bpy.data.actions.new("a"); idb.animation_data.action=ac
    for dp,ix,ys,const in tracks:
        fc=ac.fcurves.new(dp,index=ix); fc.keyframe_points.add(n); xy=np.empty(2*n,np.float32); xy[0::2]=fr_; xy[1::2]=ys; fc.keyframe_points.foreach_set("co",xy); fc.keyframe_points.foreach_set("interpolation",[0 if const else 1]*n); fc.update()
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
