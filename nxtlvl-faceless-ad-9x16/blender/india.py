# The ad for Indian brands, 28 s at 30 fps, photoreal. Hard cuts on the beat for the hook, then one take.
#   blender -b -P india.py -- <outdir> <first> <last> <pct> <samples> [step] [gpu|cpu] [threads]
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rig import *
R_=random.Random(11); rnd=R_.uniform; PI=math.pi; TAU=2*PI; AX=lambda x,y,z:Vector((x,y,z)).normalized()
# ---------- timing ----------
JH,AU,PH0,STAGE=1.9,3.4,5.05,7.5; OUTP=(5.85,6.1,6.35); STAR0=9.95; SWAP=(11.0,11.75,12.5); PF=13.45; HERO=(13.5,14.25,15.0,15.75); D0=16.5; STN=(16.5,17.5,18.5,19.5); RING=20.5; PULL=22.5; LAND=23.35; BACK=24.45
CUTS=(JH,AU,PH0,STAGE)
def seg(t,*w):                                                   # piecewise-constant per shot: [(from, value)...]
    v=w[0][1]
    for a,x in w:
        if t>=a-1e-4: v=x
    return v
# ---------- room ----------
fl=mat("floor","#555555"); tex(fl,"concrete_floor_worn_001",.42,.25,.75,(.36,.34,.42,1)); obj("floor",[(-7,-8,0),(7,-8,0),(7,3.2,0),(-7,3.2,0)],[(0,1,2,3)],fl)
flutes(2.3,.21,10,6)
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; e=w.node_tree.nodes.new("ShaderNodeTexEnvironment"); e.image=bpy.data.images.load(D+"studio.hdr"); bg=w.node_tree.nodes["Background"]; w.node_tree.links.new(e.outputs[0],bg.inputs[0])
def wall(t): return seg(t,(0,1.15),(JH,1.15),(AU,1.2),(PH0,1.0),(STAGE,.75+.35*ss(8.2,9.2,t)),(PF,1.1-.50*ss(PULL,LAND-.1,t)-.20*ss(LAND,LAND+.9,t)))
HUE=[(0,0),(1.88,0),(1.9,1),(3.38,1),(3.4,0),(5.0,0),(5.3,2),(7.48,2),(7.5,0),(10.8,0),(11.0,1),(11.65,1),(11.9,2),(12.4,2),(12.65,0),(13.3,0),(13.6,1),(16.3,1),(16.7,0),(17.4,0),(17.7,2),(18.4,2),(18.7,1),(19.4,1),(19.7,0),(28.0,0)]
def hue(t):
    for (a,x),(b,y) in zip(HUE,HUE[1:]):
        if a<=t<=b: k=ss(a,b,t); return [(1-k)*(x==i)+k*(y==i) for i in range(3)]
    return [1,0,0]
def lamp(o,e0,cols,gain=wall):
    C=[lin(c)[:3] for c in cols]; val(o.data,"energy",lambda t:e0*gain(t))
    for i in range(3): val(o.data,"color",lambda t,i=i:sum(h*C[j][i] for j,h in enumerate(hue(t))),i)
lamp(area((-.3,1.0,1.75),(-.3,2.3,1.35),3.4,.16,1,"#C45CFF"),42,("#C45CFF","#FF2C9C","#6A5CFF"))
lamp(area((.9,.9,.55),(.5,2.3,1.0),2.6,.2,1,"#8A10F0"),56,("#8A10F0","#9A00F0","#2A18F8"))
lamp(area((-1.9,.8,2.3),(-1.2,2.3,1.9),1.2,.5,1,"#9410FF"),22,("#9410FF","#7010FF","#5010FF"))
lamp(area((2.0,.9,2.4),(1.4,2.3,1.9),.9,.4,1,"#9410FF"),12,("#9410FF","#FF6A70","#9410FF"))
val(bg.inputs[1],"default_value",lambda t:seg(t,(0,.13),(JH,.75),(AU,.16),(PH0,.10),(STAGE,.06),(10.9,.10),(PF,.018),(17.4,.05),(LAND,.02)))
side=lambda t:max(.28,wall(t)); lamp(area((-2.1,-1.6,1.9),(-.4,.0,.8),.5,1.5,1,"#B040FF"),36,("#B040FF","#E020F0","#8A5CFF"),side); lamp(area((2.1,-1.4,1.0),(.1,0,.8),.4,1.4,1,"#D070FF"),15,("#D070FF","#FF9A8C","#D070FF"),side)
top=area((-.2,1.5,2.6),(0,0,.7),1.6,.3,1,"#FFC890"); val(top.data,"energy",lambda t:seg(t,(0,95),(JH,110),(AU,130),(PH0,60),(STAGE,30),(PF,34*side(t))))
ov=area((-.4,.5,3.4),(0,-.25,0),1.5,1.5,1,'#FFE2BE'); ov.visible_glossy=False; val(ov.data,'energy',lambda t:150*(STAGE-.001<=t<9)*(1-.8*ss(8.1,8.7,t)))
key=area((1.7,-2.3,3.3),(0,-.1,.85),.8,1.1,1,"#FFEFE0"); val(key.data,"energy",lambda t:seg(t,(0,300),(JH,250),(AU,330),(PH0,190),(STAGE,120),(10.9,190),(PF,118*(1-.55*ss(PULL,PULL+.6,t)+.25*ss(BACK-.2,BACK+.3,t)))))
# ---------- shared materials ----------
def glossy(n,c,r=.18,**k): return mat(n,c,r,0,Coat_Weight=.7,Coat_Roughness=.05,**k)
pink=glossy("pink","#FD219C"); peach=glossy("peach","#FE8985"); vio=glossy("vio","#6A10F5"); lav=glossy("lav","#C77CFA"); wht=glossy("wht","#F6EDFB",.25); ink=glossy("ink","#14052e",.3); blu=glossy("blu","#1E22E0"); steel=mat("steel","#8d8a94",.25,1); black=mat("blackmetal","#15131a",.32,.9)
gold=mat("gold","#FFC45C",.20,1); bump(gold,260,.10,.0004,3); brass=mat("brass","#D79B3C",.24,1); bump(brass,26,.10,.001,5); ti=mat("ti","#4a4454",.28,1); bump(ti,120,.04,.0015); gl=mat("glassf","#020204",.12,0,Specular_IOR_Level=.3)
def speck(m,c0,c1,scale,strength,dist,p=(.35,.65),detail=6):                              # two-tone colour that follows the bumps
    nz=bump(m,scale,strength,dist,detail); cr=nd(m,"ShaderNodeValToRGB"); E=cr.color_ramp.elements; E[0].position,E[1].position=p; E[0].color=lin(c0); E[1].color=lin(c1); link(m,nz.outputs["Fac"],cr.inputs[0]); link(m,cr.outputs[0],bs(m)["Base Color"]); return m
clay=speck(mat("terracotta","#B4552B",.82),"#A2471C","#C2622F",70,.30,.0016,(.25,.75))
def beads(P,m,seg_=10,name="beads"):                                                     # many little spheres in one mesh: [(centre, radius or (rx,ry,rz))]
    v=[];f=[]; rows=max(5,seg_//2+1)
    for c,r in P:
        rx,ry,rz=(r,r,r) if isinstance(r,(int,float)) else r; n=len(v)
        for j in range(rows):
            th=PI*j/(rows-1); v+=[(c[0]+rx*math.sin(th)*math.cos(TAU*i/seg_),c[1]+ry*math.sin(th)*math.sin(TAU*i/seg_),c[2]+rz*math.cos(th)) for i in range(seg_)]
        f+=[(n+j*seg_+i,n+(j+1)*seg_+i,n+(j+1)*seg_+(i+1)%seg_,n+j*seg_+(i+1)%seg_) for j in range(rows-1) for i in range(seg_)]
    return obj(name,v,f,m)
def child_vis(e,fn):
    for c in e.children_recursive: val(c,"hide_render",lambda t:not fn(t)[3])
def group(build):
    a=set(bpy.data.objects); build(); return [o for o in bpy.data.objects if o not in a]
def under(objs,name):
    e=empty(name); [hang(o,e,tuple(o.location),tuple(o.rotation_euler)) if o.rotation_mode!='QUATERNION' else setattr(o,"parent",e) for o in objs if o.parent is None]; return e
# ---------- marigolds ----------
def flowermesh(m,N=130,seed=1):
    r=random.Random(seed); v=[];f=[]
    for i in range(N):
        u=(i+.5)/N; th=math.radians(6+100*u**.62); a=i*2.39996; d=Vector((math.sin(th)*math.cos(a),math.sin(th)*math.sin(a),math.cos(th)*.78)); s=Vector((-math.sin(a),math.cos(a),0)); up=d.cross(s); W=.20+.16*u; L0,L1=.25,.86+.14*r.random(); n=len(v)
        for j in range(4):
            k=j/3; c=d*(L0+(L1-L0)*k)+Vector((0,0,-.10*k*k*u)); wd=W*(.45+.9*k-.25*k*k)
            for q in(-1,-.34,.34,1): v.append(tuple(c+s*wd*q*.5*1.5+up*(.05*abs(q)*k+(.045*r.uniform(-1,1) if j==3 else 0))+d*(.05*r.uniform(-1,1) if j==3 else 0)))
        f+=[(n+j*4+i2,n+j*4+i2+1,n+(j+1)*4+i2+1,n+(j+1)*4+i2) for j in range(3) for i2 in range(3)]
    o=obj("marigold",v,f,m); o.hide_render=True; return o
def petalmat(n,c,c2):
    m=mat(n,c,.62,0,Subsurface_Weight=.25,Subsurface_Scale=.02,Sheen_Weight=.2); return m
mO=petalmat("mar_o","#FF6A00","#FF8A10"); mY=petalmat("mar_y","#FFB400","#FFC830"); FL=[flowermesh(mO,130,1),flowermesh(mO,130,2),flowermesh(mY,130,3),flowermesh(mY,130,4)]
leafm=mat("leaf","#2F6B1E",.45,0,Subsurface_Weight=.1,Coat_Weight=.25,Coat_Roughness=.2)
def flower(i,loc,r,rot=None,parent=None):
    o=FL[i%4].copy(); o.hide_render=False; col.objects.link(o); o.location=loc; o.scale=(r,)*3; o.rotation_euler=rot or (rnd(-.5,.5),rnd(-.5,.5),rnd(0,6)); 
    if parent: o.parent=parent
    return o
def strand(pts,r,parent,bunch=4,out=V(0,-1,0)):                                          # flowers strung close along a line, orange and yellow in turns
    i=0; out_=[]
    for a,b in zip(pts,pts[1:]):
        L=(b-a).length; n=max(1,int(round(L/(r*1.15))))
        for k in range(n):
            o=flower(0,a.lerp(b,(k+.5)/n)+V(rnd(-1,1),rnd(-1,1),rnd(-1,1))*r*.10,r*rnd(.92,1.08),parent=parent); o.data=FL[(i//bunch%2)*2+i%2].data; d=(b-a).normalized(); o.rotation_mode='QUATERNION'; o.rotation_quaternion=(out+V(rnd(-1,1),rnd(-1,1),rnd(-1,1))*.5).normalized().to_track_quat('Z','Y')@Quaternion((0,0,1),rnd(0,6)); i+=1; out_.append(o)
    return out_
def mango(loc,L,parent,ang=0):                                                           # a mango leaf, folded along the middle
    v=[];f=[]
    for j in range(9):
        u=j/8; w_=.17*L*math.sin(PI*min(1,u*.93+.05))**.8; z=-L*u; y=.05*L*math.sin(u*3); v+=[(-w_,y-.05*L,z),(0,y,z),(w_,y-.05*L,z)]
    f=[(3*j+i,3*j+i+1,3*j+4+i,3*j+3+i) for j in range(8) for i in(0,1)]; o=obj("mango",v,f,leafm); o.modifiers.new("s","SUBSURF").render_levels=1; o.location=loc; o.rotation_euler=(rnd(-.1,.1),ang,rnd(-.3,.3)); o.parent=parent; return o
def catenary(a,b,sag,n=14): return [a.lerp(b,i/n)+V(0,0,-sag*4*(i/n)*(1-i/n)) for i in range(n+1)]
def toran(name,hooks,sag,r,drop,y_=0):                                                   # door garland: swags, hanging strands, mango leaves
    e=empty(name)
    for a,b in zip(hooks,hooks[1:]): strand(catenary(a,b,sag),r,e)
    for k,h in enumerate(hooks):
        L=drop[k]; 
        if L>0: strand([h+V(0,-.01,0),h+V(0,-.01,-L)],r*.92,e,3); mango(h+V(-.02,-.01,-L-.01),r*3.4,e,.25); mango(h+V(.02,-.01,-L-.01),r*3.4,e,-.25); mango(h+V(0,-.03,-L-.01),r*3.8,e,0)
    return e
# loose petals
PV=[]; 
for j in range(5):
    for i in range(4): u=j/4; q=i/3*2-1; PV.append((q*.42*math.sin(PI*min(1,u*.85+.12))**.7,(u-.5)*1.3,.22*(q*q)+.25*(u-.5)**2))
def petalobj(m): o=obj("petal",PV,[(j*4+i,j*4+i+1,(j+1)*4+i+1,(j+1)*4+i) for j in range(4) for i in range(3)],m); o.hide_render=True; return o
PT=[petalobj(mO),petalobj(mY),petalobj(mat("rose","#D8104E",.5,0,Subsurface_Weight=.2,Subsurface_Scale=.02))]
def petals(n,t0,t1,fn,size=(.014,.024),seed=1,kinds=(0,0,1,1)):                          # fn(i, x, r) -> position; x = seconds since this petal started, r = its own random numbers
    rb=random.Random(seed)
    for i in range(n):
        o=PT[kinds[i%len(kinds)]].copy(); o.hide_render=False; col.objects.link(o); r=[rb.random() for _ in range(8)]; ax=AX(rb.gauss(0,1),rb.gauss(0,1),rb.gauss(0,1)); s=rb.uniform(*size); sp=rb.uniform(2,5.5)
        def f(t,r=r,ax=ax,s=s,sp=sp,i=i):
            p=fn(i,t-t0,r); return (p or V(0,0,-9)),Quaternion(ax,r[0]*6+sp*(t-t0)),max(.0001,s*min(1,(t1-t)/.15+.001)),p is not None and t0<=t<t1
        anim(o,f)
def falling(w_,z0,speed=.42,y0=-1.2,y1=.9):                                              # endless slow rain of petals inside a box
    def f(i,x,r): z=(z0-(r[1]*z0+x*speed*(.7+.6*r[2])))%z0; return V((r[3]-.5)*w_+.10*math.sin(x*1.6+r[4]*6),y0+(y1-y0)*r[5]+.06*math.cos(x*1.3+r[6]*6),z)
    return f
# ---------- diyas ----------
flame=mat("flame","#FFB040",.5,0,Emission_Color=lin("#FF9A2C"),Emission_Strength=26); oil=mat("oil","#D98A1E",.05,0,Coat_Weight=1)
def diyamesh():
    N,M=40,7; prof=[(0,0),(.5,0),(.62,.05),(.95,.34),(1,.40),(.93,.40),(.60,.16),(0,.12)]; v=[];f=[]
    for r,z in prof:
        for i in range(N): a=TAU*i/N; k=1+.42*max(0,math.cos(a))**7*(r>.7); v.append((r*k*math.cos(a),r*math.sin(a)*(1-.12*max(0,math.cos(a))**3),z+.07*max(0,math.cos(a))**7*(r>.7)))
    f=[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(M) for i in range(N)]; return obj("diya",v,f,clay)
DY=diyamesh(); DY.hide_render=True; OL=lathe([(0,.27),(.80,.27)],oil,32); OL.hide_render=True; FM=lathe([(0,0),(.10,.04),(.15,.14),(.13,.28),(.07,.46),(0,.66)],flame,16); FM.hide_render=True
def diya(loc,r,yaw,lit,vis,power=0,name="dy"):
    e=empty(name); anim(e,lambda t:(Vector(loc),Quaternion((0,0,1),yaw),r,vis(t))); parts=[]
    for src in(DY,OL): o=src.copy(); o.hide_render=False; col.objects.link(o); o.parent=e; val(o,"hide_render",lambda t:not vis(t))
    o=FM.copy(); o.hide_render=False; col.objects.link(o); o.parent=e; ph=rnd(0,6); K=lambda t:min(1.15,spring(t-lit,2.2,6))*(1+.10*math.sin(t*17+ph)+.07*math.sin(t*29+ph*2))
    anim(o,lambda t:(V(1.22,0,.40),Quaternion((0,1,0),.12*math.sin(t*7+ph)),V(1,1,max(.01,K(t))),vis(t) and t>lit)); 
    if power:
        l=bpy.data.lights.new("dl","POINT"); l.color=lin("#FF9438")[:3]; l.shadow_soft_size=.03; lo=bpy.data.objects.new("dl",l); col.objects.link(lo); lo.location=Vector(loc)+V(math.cos(yaw)*1.22*r,math.sin(yaw)*1.22*r,.95*r); val(l,"energy",lambda t:power*max(0,K(t))*(vis(t) and t>lit))
    return e
# ---------- shot 1: chai being poured into a kulhad ----------
chai=mat("chai","#C4803F",.07,0,Subsurface_Weight=.45,Subsurface_Scale=.03,Coat_Weight=.8,Coat_Roughness=.03); foam=mat("foam","#EBC193",.12,0,Coat_Weight=1,Subsurface_Weight=.3,Subsurface_Scale=.01)
KH=.30; kp=[(0,0),(.066,0),(.074,.004),(.078,.016),(.083,.05),(.092,.10),(.104,.17),(.116,.24),(.121,.275),(.124,.288),(.1235,.298),(.118,.300),(.113,.293),(.108,.24),(.096,.17),(.082,.08),(.07,.03),(0,.026)]
def ridged(p): return [(r+(.0016*math.sin(z*210) if i<9 and z>.02 else 0),z) for i,(r,z) in enumerate(p)]
def fine(p,k=5): return [(a[0]+(b[0]-a[0])*j/k,a[1]+(b[1]-a[1])*j/k) for a,b in zip(p,p[1:]) for j in range(k)]+[p[-1]]
def liquid(z,r):                                                                         # a surface with moving rings where the stream lands
    N,M=96,46; v=[(0,0,0)]+[(r*j/M*math.cos(TAU*i/N),r*j/M*math.sin(TAU*i/N),.004*max(0,(j/M-.93)/.07)**2) for j in range(1,M+1) for i in range(N)]; f=[(0,1+i,1+(i+1)%N) for i in range(N)]+[(1+(j-1)*N+i,1+j*N+i,1+j*N+(i+1)%N,1+(j-1)*N+(i+1)%N) for j in range(1,M) for i in range(N)]; return obj("liq",v,f,chai)
def painted(m,pic,uvn=None,fac=1.0):
    nt=m.node_tree; L=nt.links.new; b=bs(m)["Base Color"]; it=nt.nodes.new("ShaderNodeTexImage"); it.image=bpy.data.images.load(HERE+"/pics/"+pic,check_existing=True); it.extension='CLIP'; u=nt.nodes.new("ShaderNodeUVMap"); u.uv_map=uvn; L(u.outputs[0],it.inputs[0]); mx=nt.nodes.new("ShaderNodeMixRGB"); mu=nt.nodes.new("ShaderNodeMath"); mu.operation='MULTIPLY'; mu.inputs[1].default_value=fac; L(it.outputs[1],mu.inputs[0]); L(mu.outputs[0],mx.inputs[0])
    if b.links: L(b.links[0].from_socket,mx.inputs[1])
    else: mx.inputs[1].default_value=b.default_value
    L(it.outputs[0],mx.inputs[2]); L(mx.outputs[0],b)
clayP=clay.copy(); painted(clayP,"clay_paint.png","paint",.90)
def cup():
    o=lathe(ridged(fine(kp)),clayP,160); uv=o.data.uv_layers.new(name="paint"); me=o.data
    for p in me.polygons:
        a=[(math.atan2(me.vertices[v].co.y,me.vertices[v].co.x)/TAU)%1 for v in p.vertices]; w=max(a)-min(a)>.5; out=p.normal.x*p.center.x+p.normal.y*p.center.y>0
        for li,v,a_ in zip(p.loop_indices,p.vertices,a): uv.data[li].uv=((a_+(1 if w and a_<.5 else 0))*.9995,(me.vertices[v].co.z-.135)/.128) if out else (-1,-1)
    return o
def kulhad(name): 
    e=empty(name); hang(cup(),e); q=liquid(0,.1085); hang(q,e,(0,0,.243)); return e,q
TB=.62; chw=mat("wood","#4a2a18",.3,0,Coat_Weight=.5,Coat_Roughness=.12); nz=bump(chw,7,.15,.0012,8,(1,14,1)); cr=nd(chw,"ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=lin("#1d0e07"); cr.color_ramp.elements[1].color=lin("#6e4024"); link(chw,nz.outputs["Fac"],cr.inputs[0]); link(chw,cr.outputs[0],bs(chw)["Base Color"])
s1=lambda t:t<JH; kE,kL=kulhad("kulhad")
wv=kL.modifiers.new("w","WAVE"); wv.use_x=wv.use_y=True; wv.height=.0032; wv.width=.016; wv.narrowness=120; wv.speed=.0045; wv.time_offset=-90; wv.use_normal=False
def table():
    hang_=[lathe([(0,0),(.60,0),(.615,-.006),(.62,-.02),(.615,-.05),(.58,-.06),(0,-.06)],chw,96)]; hang_[0].location=(0,.06,TB)
    tray=lathe([(0,.004),(.24,.004),(.262,.008),(.285,.026),(.292,.027),(.296,.022),(.27,.0),(0,0)],brass,128); tray.location=(0,.02,TB)
    for i,(x,y,r) in enumerate(((-.195,-.06,.052),(.185,-.085,.046),(-.26,.11,.056),(.245,.10,.058),(.30,-.02,.04),(-.12,.26,.05),(.16,.27,.05))): flower(i+(1 if i in(1,2) else 2),(x,y,TB+.052+.012*(i in(0,1))),r,(rnd(-.3,.1),rnd(-.2,.2),rnd(0,6)))
    cin=speck(mat("cin","#7A3E1C",.7),"#4f240e","#9a5a2c",30,.4,.002)
    for a,y in((.5,-.155),(.62,-.18)): o=rod((-.10,y,TB+.017),(.07,y+.03,TB+.017),.0105,cin); 
    cardm=speck(mat("card","#8FA052",.6),"#6d8038","#b3bf74",40,.5,.002)
    beads([((.10+rnd(-.05,.05),-.16+rnd(-.03,.03),TB+.016),(.014,.0085,.0085)) for _ in range(9)],cardm,14); 
tb=group(table); [val(o,"hide_render",lambda t:not s1(t)) for o in tb if not o.hide_render]
# the stream: a rope of chai whose bulges run down it, and the splash where it lands
PX=-.022; PR=.16
def stream():
    N,M=28,220; v=[]
    for j in range(M+1):
        z=j/M*1.28; r=.0092+.0045*(z/1.28)**1.5+.0016*math.sin(z/PR*TAU)+.0010*math.sin(z/PR*TAU*3+1); ox=.0026*math.sin(z/PR*TAU+2); oy=.002*math.cos(z/PR*TAU*2)
        v+=[(ox+r*math.cos(TAU*i/N)*(1+.18*math.sin(z/PR*TAU)),oy+r*math.sin(TAU*i/N),z) for i in range(N)]
    return obj("stream",v,[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(M) for i in range(N)],chai)
so_=stream(); anim(so_,lambda t:(V(PX,0,TB+.235-((t*1.55)%PR)),Quaternion((0,0,1),t*2),1,s1(t)))
val(kL,"hide_render",lambda t:False)
fb=[((PX*.9+.026*(1+.5*R_.random())*math.cos(a),.026*(1+.5*R_.random())*math.sin(a),0),rnd(.0022,.0058)) for a in [i*TAU/46 for i in range(46)]]+[(((.101-.004*R_.random())*math.cos(a),(.101-.004*R_.random())*math.sin(a),0),rnd(.0018,.0045)) for a in [i*TAU/120+rnd(-.03,.03) for i in range(120)]]+[((rnd(-.06,.06),rnd(-.06,.06),0),rnd(.0015,.003)) for _ in range(40)]
fo=beads(fb,foam,12,"foam"); hang(fo,kE,(0,0,.2435)); fo.rotation_mode='QUATERNION'; anim(fo,lambda t:(V(0,0,.2435),Quaternion((0,0,1),.5*t),1,True))
dr=mat("drop","#C98748",.04,0,Coat_Weight=1,Subsurface_Weight=.2,Subsurface_Scale=.01)
for i in range(70):                                                                      # droplets kicked up, one after the other, all the time
    o=ball(1,dr,2); T=.32; off=i*1.95/70-.15; a=rnd(0,TAU); vr=rnd(.10,.34); vz=rnd(.55,1.25); r=rnd(.0016,.0052)
    def f(t,off=off,a=a,vr=vr,vz=vz,r=r):
        x=t-off; z=vz*x-4.4*x*x; return V(PX+(.012+vr*x)*math.cos(a),(.012+vr*x)*math.sin(a),TB+.247+z),I4,V(r,r,r*1.25),s1(t) and x>0 and z>-.004-.2*((.012+vr*x)>.125)
    anim(o,f)
# steam: soft moving noise on sheets that face the camera
def steammat(n,k):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; o=N("ShaderNodeOutputMaterial"); tr=N("ShaderNodeBsdfTransparent"); em=N("ShaderNodeEmission"); mx=N("ShaderNodeMixShader"); em.inputs[0].default_value=lin("#FFE3D0"); em.inputs[1].default_value=.75
    tc=N("ShaderNodeTexCoord"); mp=N("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(3.2,1,1.15); n_=N("ShaderNodeTexNoise"); n_.noise_dimensions='4D'; n_.inputs["Scale"].default_value=1.6; n_.inputs["Detail"].default_value=3; n_.inputs["Distortion"].default_value=1.1; L(tc.outputs["UV"],mp.inputs[0]); L(mp.outputs[0],n_.inputs["Vector"])
    val(mp.inputs["Location"],"default_value",lambda t:-t*.55,1); val(n_.inputs["W"],"default_value",lambda t:t*.45+k)
    rp=N("ShaderNodeMapRange"); rp.inputs["From Min"].default_value=.50; rp.inputs["From Max"].default_value=.78; L(n_.outputs["Fac"],rp.inputs[0]); sx=N("ShaderNodeSeparateXYZ"); L(tc.outputs["UV"],sx.inputs[0])
    def ramp(src,stops):
        r=N("ShaderNodeValToRGB"); E=r.color_ramp.elements; E[0].position,E[0].color=stops[0][0],(stops[0][1],)*3+(1,); E[1].position,E[1].color=stops[-1][0],(stops[-1][1],)*3+(1,)
        for p_,c_ in stops[1:-1]: q=E.new(p_); q.color=(c_,)*3+(1,)
        r.color_ramp.interpolation='EASE'; L(src,r.inputs[0]); return r.outputs[0]
    a=ramp(sx.outputs[0],[(0,0),(.35,1),(.65,1),(1,0)]); b=ramp(sx.outputs[1],[(0,0),(.12,1),(.45,.6),(1,0)]); m1=N("ShaderNodeMath"); m1.operation='MULTIPLY'; m2=N("ShaderNodeMath"); m2.operation='MULTIPLY'; m3=N("ShaderNodeMath"); m3.operation='MULTIPLY'; m3.inputs[1].default_value=.5
    L(a,m1.inputs[0]); L(b,m1.inputs[1]); L(m1.outputs[0],m2.inputs[0]); L(rp.outputs[0],m2.inputs[1]); L(m2.outputs[0],m3.inputs[0]); L(m3.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); return m
for k in range(3):
    o=obj("steam",[(-.15,0,0),(.15,0,0),(.15,0,.62),(-.15,0,.62)],[(0,1,2,3)],steammat(f"st{k}",k*5.3),False); uv=o.data.uv_layers.new(name="u"); [setattr(uv.data[i],"uv",q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; o.visible_shadow=False
    anim(o,lambda t,k=k:(V((k-1)*.045,-.03+.05*k,TB+.25),Quaternion((0,0,1),(k-1)*.3),1,s1(t)))
# ---------- shot 2: a pair of jhumkas in front of a silk saree ----------
def silk(name,base,gold_="#E9A93C",rot=False):
    m=mat(name,base,.50,0,Sheen_Weight=1,Sheen_Roughness=.35,Anisotropic=.5); it=nd(m,"ShaderNodeTexImage"); it.image=bpy.data.images.load(HERE+"/pics/zari.png",check_existing=True); it.image.colorspace_settings.name="Non-Color"; mx=nd(m,"ShaderNodeMix",data_type='RGBA'); mx.inputs[6].default_value=lin(base); mx.inputs[7].default_value=lin(gold_); link(m,it.outputs[0],mx.inputs[0]); link(m,mx.outputs[2],bs(m)["Base Color"]); link(m,it.outputs[0],bs(m)["Metallic"]); bu=nd(m,"ShaderNodeBump"); bu.inputs["Strength"].default_value=.35; bu.inputs["Distance"].default_value=.002; link(m,it.outputs[0],bu.inputs["Height"]); link(m,bu.outputs[0],bs(m)["Normal"]); return m
silkP=silk("silk_pink","#B3063F")
def drape(W_,H_,m,nx=220,nz=40):
    v=[];uv=[]
    for j in range(nz+1):
        for i in range(nx+1):
            u=i/nx; z=j/nz; x=(u-.5)*W_; ph=u*34+1.3*math.sin(u*9)+.9*z; y=.055*math.sin(ph)+.022*math.sin(ph*2.1+2)+.05*math.sin(u*7+z*2); v.append((x+.035*math.cos(ph),y,z*H_)); uv.append((z*H_*.95,1-(u*1.75-.35)))
    f=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)]; o=obj("drape",v,f,m); l=o.data.uv_layers.new(name="u"); [setattr(l.data[lp.index],"uv",uv[lp.vertex_index]) for lp in o.data.loops]; return o
dp=drape(2.0,2.0,silkP); anim(dp,lambda t:(V(.02*(t-JH),.52,.25),I4,1,JH<=t<AU))
pearl=mat("pearl","#FFF3E6",.16,0,Coat_Weight=.8,Coat_Roughness=.06,Sheen_Weight=.3,Subsurface_Weight=.15,Subsurface_Scale=.004); ruby=mat("ruby","#C4002F",.04,0,Coat_Weight=1,Transmission_Weight=.55,IOR=1.76); em_=mat("emerald","#00794A",.04,0,Coat_Weight=1,Transmission_Weight=.5,IOR=1.58)
def jhumka(name):
    e=empty(name); R=.115
    bell=[(0,.112),(.014,.112),(.020,.104),(.034,.098),(.058,.084),(.082,.060),(.100,.030),(.110,.006),(.1155,-.004),(.1155,-.010),(.110,-.012),(.104,-.004),(.092,.028),(.070,.056),(.04,.078),(0,.09)]
    hang(lathe(fine(bell,2),gold,128),e); rad=lambda z:np.interp(z,[-.004,.006,.030,.060,.084,.098],[.1155,.110,.100,.082,.058,.034])
    g=[]; 
    for z,n,r in((.0,64,.0036),(.0125,60,.0026),(.046,46,.0030),(.052,44,.0020),(.078,32,.0030),(.095,22,.0032)): q=rad(z)+.001; g+=[((q*math.cos(TAU*i/n),q*math.sin(TAU*i/n),z),r) for i in range(n)]
    for i in range(20):                                                                  # raised drops and dots between the rows
        a=TAU*i/20; q=rad(.029)+.0005; g+=[((q*math.cos(a),q*math.sin(a),.030),(.0062,.0062,.0095)),((rad(.020)*math.cos(a+PI/20),rad(.020)*math.sin(a+PI/20),.020),.0035),((rad(.038)*math.cos(a+PI/20),rad(.038)*math.sin(a+PI/20),.038),.0028)]
    for i in range(14): a=TAU*i/14; q=rad(.065); g.append(((q*math.cos(a),q*math.sin(a),.065),(.0058,.0058,.0075)))
    hang(beads(g,gold,12),e); hang(beads([((rad(.030)*1.045*math.cos(TAU*i/20),rad(.030)*1.045*math.sin(TAU*i/20),.030),(.0036,.0036,.0058)) for i in range(20)],ruby,12),e)
    P=[];G=[]
    for i in range(30):
        a=TAU*i/30; x,y=.112*math.cos(a),.112*math.sin(a); k=i%2; G+=[((x,y,-.015),.0026),((x,y,-.0215),.0022)]; P.append(((x,y,-.0315),.0082)); G+=[((x,y,-.0415),.0024)]; 
        if k==0: P.append(((x,y,-.0500),.0062)); G+=[((x,y,-.0585),.0026),((x,y,-.0650),(.0020,.0020,.0050))]
    hang(beads(P,pearl,16),e); hang(beads(G,gold,8),e)
    hang(beads([((0,0,.118),.010),((0,0,.132),.0062),((0,0,.143),.0085)],gold,18),e)
    for z,ax_ in((.156,0),(.170,1)): bpy.ops.mesh.primitive_torus_add(major_radius=.0105,minor_radius=.0022,major_segments=40,minor_segments=12); o=bpy.context.object; o.data.materials.append(gold); o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons)); hang(o,e,(0,0,z),(PI/2,0,PI/2*ax_))
    st=lathe([(0,.012),(.018,.012),(.030,.009),(.044,.008),(.050,.003),(.050,-.004),(0,-.004)],gold,96); hang(st,e,(0,-.0,.228),(PI/2,0,0)); hang(beads([((.0455*math.cos(TAU*i/22),-.008,.228+.0455*math.sin(TAU*i/22)),.0048) for i in range(22)],pearl,14),e); hang(beads([((.029*math.cos(TAU*i/12),-.011,.228+.029*math.sin(TAU*i/12)),(.0052,.004,.0052)) for i in range(12)],em_,14),e); hang(beads([((0,-.012,.228),(.0165,.009,.0165))],ruby,32),e); hang(beads([((.0195*math.cos(TAU*i/26),-.0135,.228+.0195*math.sin(TAU*i/26)),.0022) for i in range(26)],gold,10),e); return e
J1=jhumka("j1"); J2=jhumka("j2")
def swing(t,ph,a0): x=t-JH; return a0*math.exp(-x*.75)*math.cos(x*6.4+ph)
def jF(e,x0,ph,a0,mini=None):
    def f(t):
        if JH<=t<AU:
            a=swing(t,ph,a0); q=Quaternion((0,1,0),a)@Quaternion((1,0,0),.35*swing(t,ph+1,a0))@Quaternion((0,0,1),.55*swing(t,ph+2,1)*.6); H=V(x0,-.05*(x0>0),1.285+.035*(x0<0)); return H-q@V(0,0,.24),q,1,True
        if mini: return mini(t)
        return V(0,0,-9),I4,1,False
    return f
# glints that travel over the gold
gm=emis("glint","#FFF6E0",30)
for i in range(16):
    v=[]; 
    for k in range(8): r=(1,.07)[k%2]; v.append((r*math.cos(k*PI/4),0,r*math.sin(k*PI/4)))
    o=obj("glint",v+[(0,0,0)],[(8,k,(k+1)%8) for k in range(8)],gm,False); o.visible_shadow=False; t0=JH+.05+i*.088; x0=(-.145,.145)[i%2]; a=rnd(-1.0,1.0); z=rnd(1.0,1.11) if i%3 else 1.27; s=rnd(.016,.034)
    anim(o,lambda t,t0=t0,x0=x0,a=a,z=z,s=s:(V(x0+.10*math.sin(a)*(z<1.2)+swing(t,0,-.08),-.05-.11*math.cos(a)*(z<1.2)-.02,z),Quaternion((0,1,0),.4+t),max(.0001,s*math.sin(PI*cl((t-t0)/.22))),t0<t<t0+.22))
# ---------- shot 3: the auto ----------
SCN=[]                                                                                   # (lower edge of each look) filled in below
def scanmat(m,clayc="#7b7782"):
    """Above the first height nothing, then grey clay, then the finished paint: lets the auto be built in front of the camera."""
    nt=m.node_tree; L=nt.links.new; N=nt.nodes.new; out=nt.nodes["Material Output"]; pb=nt.nodes["Principled BSDF"]; g=N("ShaderNodeNewGeometry"); sx=N("ShaderNodeSeparateXYZ"); L(g.outputs["Position"],sx.inputs[0]); cb=N("ShaderNodeBsdfPrincipled"); cb.inputs["Base Color"].default_value=lin(clayc); cb.inputs["Roughness"].default_value=.7; tr=N("ShaderNodeBsdfTransparent"); em=N("ShaderNodeEmission"); em.inputs[0].default_value=lin("#FFB347"); em.inputs[1].default_value=9
    def step(fn,wd=.012):
        v=N("ShaderNodeValue"); d=N("ShaderNodeMath"); d.operation='SUBTRACT'; L(v.outputs[0],d.inputs[0]); L(sx.outputs[2],d.inputs[1]); r=N("ShaderNodeMapRange"); r.inputs["From Min"].default_value=0; r.inputs["From Max"].default_value=wd; L(d.outputs[0],r.inputs[0]); val(v.outputs[0],"default_value",fn); a=N("ShaderNodeMath"); a.operation='COMPARE'; a.inputs[1].default_value=0; a.inputs[2].default_value=.011; L(d.outputs[0],a.inputs[0]); return r.outputs[0],a.outputs[0]
    c0,e0=step(scanA); p0,e1=step(scanB); m1=N("ShaderNodeMixShader"); L(p0,m1.inputs[0]); L(cb.outputs[0],m1.inputs[1]); L(pb.outputs[0],m1.inputs[2]); m2=N("ShaderNodeMixShader"); L(c0,m2.inputs[0]); L(tr.outputs[0],m2.inputs[1]); L(m1.outputs[0],m2.inputs[2]); mx=N("ShaderNodeMath"); mx.operation='MAXIMUM'; L(e0,mx.inputs[0]); L(e1,mx.inputs[1]); m3=N("ShaderNodeMixShader"); L(mx.outputs[0],m3.inputs[0]); L(m2.outputs[0],m3.inputs[1]); L(em.outputs[0],m3.inputs[2]); L(m3.outputs[0],out.inputs[0]); return m
scanA=lambda t:9 if t<17 else mix(-.1,1.6,ss(STN[2]-.05,STN[2]+.40,t))                   # clay climbs in on "Animation"
scanB=lambda t:9 if t<17 else mix(-.1,1.6,ss(STN[3]-.05,STN[3]+.45,t))                   # paint climbs in on "Editing"
yel=mat("a_yellow","#FFB000",.28,0,Coat_Weight=1,Coat_Roughness=.05); blk=mat("a_black","#121014",.38,0,Coat_Weight=.35,Coat_Roughness=.2); bump(blk,90,.12,.002); rub=mat("a_rub","#0c0b0d",.7); hub=mat("a_hub","#c9c6cf",.22,1); chrome=mat("a_chrome","#d8d6dd",.10,1); seat=mat("a_seat","#8E1238",.45,0,Coat_Weight=.3); glas=mat("a_glass","#9fb8d8",.03,0,Alpha=.16,Specular_IOR_Level=1); glas.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value=1
hl=mat("a_light","#FFF2D8",.1,0,Emission_Color=lin("#FFE2B0"),Emission_Strength=1); val(bs(hl)["Emission Strength"],"default_value",lambda t:seg(t,(0,14),(17,.3+13*ss(20.45,20.6,t)))); plate=mat("a_plate","#ffffff",.4)
im=nd(plate,"ShaderNodeTexImage"); im.image=bpy.data.images.load(HERE+"/pics/plate.png"); link(plate,im.outputs[0],bs(plate)["Base Color"])
def truckart(m):
    """two painted belts that follow the body: z picks the belt, x+y runs along it"""
    nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; tc=N("ShaderNodeTexCoord"); sx=N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sx.inputs[0]); M=lambda op,a,b:(lambda n:[setattr(n,"operation",op),[L(q,n.inputs[i]) if hasattr(q,"links") else setattr(n.inputs[i],"default_value",q) for i,q in enumerate((a,b))],n.outputs[0]][-1])(N("ShaderNodeMath"))
    al=M('MULTIPLY',M('ADD',sx.outputs[1],M('MULTIPLY',M('ABSOLUTE',sx.outputs[0],0),.0)),1/.30); alx=M('MULTIPLY',sx.outputs[0],1/.30); ge=N("ShaderNodeNewGeometry"); ob=N("ShaderNodeVectorTransform"); ob.vector_type='NORMAL'; ob.convert_from='WORLD'; ob.convert_to='OBJECT'; L(ge.outputs["Normal"],ob.inputs[0]); nx=N("ShaderNodeSeparateXYZ"); L(ob.outputs[0],nx.inputs[0]); side=M('GREATER_THAN',M('ABSOLUTE',nx.outputs[0],0),.32)
    u=M('ADD',M('MULTIPLY',al,side),M('MULTIPLY',alx,M('SUBTRACT',1,side))); z0,h=BELT; v=M('DIVIDE',M('SUBTRACT',sx.outputs[2],z0),h); cb=N("ShaderNodeCombineXYZ"); L(u,cb.inputs[0]); L(v,cb.inputs[1]); it=N("ShaderNodeTexImage"); it.image=bpy.data.images.load(HERE+"/pics/truck.png"); L(cb.outputs[0],it.inputs[0])
    k=M('MULTIPLY',M('GREATER_THAN',v,0),M('LESS_THAN',v,1)); k=M('MULTIPLY',k,side); mx=N("ShaderNodeMixRGB"); b=bs(m)["Base Color"]; mx.inputs[1].default_value=b.default_value; L(k,mx.inputs[0]); L(it.outputs[0],mx.inputs[2]); L(mx.outputs[0],b)
BELT=(.20,.075); bod=yel.copy(); bod.name="a_body"; truckart(bod); ink=mat("a_ink","#84001C",.35,0,Coat_Weight=1)
MM={"body":bod,"Canopy":blk,"conopy_trim":blk,"Metal_trim":chrome,"Tyres":rub,"Driver_controls":blk,"Windscreens":glas,"Visor":yel,"upholstery":seat,"headlight_glass":hl}
AS=1/32.42                                                                               # the auto is one unit tall, standing on z=0, facing -y
def auto(name):
    bpy.ops.import_scene.gltf(filepath=HERE+"/models/auto.glb"); im=[o for o in bpy.context.selected_objects if o.type=='MESH']; bpy.context.view_layer.update(); e=empty(name); W=[]; M=Matrix.Rotation(PI,4,'Z')@Matrix.Scale(AS,4)@Matrix.Translation(V(0,-5.9,4.5991))
    for o in im:
        mn=o.data.materials[0].name.split(".")[0]; c=[o.matrix_world@Vector(q) for q in o.bound_box]; flat=mn=="conopy_trim" and len(o.data.polygons)<10; o.data.transform(M@o.matrix_world); o.parent=None; o.matrix_world=Matrix()
        b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b,verts=b.verts,dist=.0012); b.to_mesh(o.data); b.free(); o.data.materials.clear(); o.data.materials.append(MM[mn]); o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons)); o.data.polygons.foreach_set("material_index",[0]*len(o.data.polygons))
        if flat: bpy.data.objects.remove(o); continue
        if mn in("Canopy","body","Tyres"): s=o.modifiers.new("s","SUBSURF"); s.levels=s.render_levels=2
        if mn=="Tyres" and len(o.data.polygons) in(384,672):                             # the three road wheels turn about their own axle
            P=[v.co for v in o.data.vertices]; ce=V((min(p.x for p in P)+max(p.x for p in P))/2,(min(p.y for p in P)+max(p.y for p in P))/2,(min(p.z for p in P)+max(p.z for p in P))/2); o.data.transform(Matrix.Translation(-ce)); o.data.materials.append(hub)
            for p in o.data.polygons: c_=p.center; p.material_index=1 if math.hypot(c_.y,c_.z)<.072 else 0
            W.append((o,ce))
        o.parent=e
        if mn=='Visor': vz=o
    pl=card(.262,.125,.012,.014,plate,.003); hang(pl,e,(-.195,-.560,.335),(0,0,-.06)); hang(face(.25,.117,.012,plate,-.0068),pl)
    g1=strand(catenary(V(-.33,-.60,.535),V(.33,-.60,.535),.075,16),.034,e,3); g2=[]
    for x in(-.325,.325): flower(1,(x,-.61,.535),.055,(PI/2,0,0),e); g2+=strand([V(x,-.60,.51),V(x,-.60,.43)],.031,e,3)
    from mathutils.bvhtree import BVHTree; P=[q.co for q in vz.data.vertices]; tree=BVHTree.FromPolygons([tuple(p) for p in P],[tuple(p.vertices) for p in vz.data.polygons]); zc=(min(p.z for p in P)+max(p.z for p in P))/2
    print("VISOR",[round(f(p[i] for p in P),3) for i in range(3) for f in(min,max)],flush=True)
    o=words("HORN OK PLEASE",VSZ,(0,0,0),ink,.0); o.rotation_euler=(0,0,0); o.location=(0,0,0); o.parent=e
    for q in o.data.vertices:
        x,z=q.co.x*1.16,q.co.y*.92+zc+VDZ; h=tree.ray_cast(V(x,-3,z),V(0,1,0)); q.co=V(x,(h[0].y if h[0] else -9)-.004,z) if h[0] else V(x,-.30,z)
    return e,W
VSZ,VDZ=.046,-.001
au,AW=auto("auto")
for m in(yel,bod,ink,blk,rub,hub,chrome,seat): scanmat(m)
AP=path([(AU,(1.15,1.75,0)),(AU+.32,(.50,.85,0)),(AU+.62,(.02,.16,0)),(AU+.95,(-.06,.02,0)),(PH0,(-.07,.0,0)),(PH0+1,(-.07,0,0))],True)
def auYaw(t): x=t-AU; return mix(-1.25,.50,out3(x/.85))+.10*math.exp(-max(0,x-.55)*5)*math.sin((x-.55)*19)*(x>.55)
AC=V(0,-.35,.84); ASZ=.76
def autoF(t):
    if AU<=t<PH0: x=t-AU; lean=.10*math.exp(-max(0,x-.50)*6)*math.cos((x-.5)*17)*(x>.5); return AP(t)+V(0,0,.012*abs(math.sin(x*21))*(x<.6)),Quaternion((0,0,1),auYaw(t))@Quaternion((0,1,0),lean)@Quaternion((1,0,0),-.5*lean),1.02,True
    if PH0<=t<STAGE: p,q,s,v=popout(2,t); return p-V(0,0,.5*s),q,s,v
    if STN[1]<=t<LAND:
        g=ss(PULL,LAND-.12,t); hop=.085*abs(math.sin(PI*(t-STN[2])*2))*(STN[2]+.05<t<STN[3]); dip=.02*math.sin(t*2); yaw=.62+.30*math.sin((t-17.5)*1.1)+(t>RING)*.0+in3(g)*9; 
        return AC+V(0,0,-.5*ASZ*(1-g)+hop+dip*.5+.25*g),Quaternion((0,0,1),yaw)@Quaternion((1,0,0),-.10*math.sin(TAU*(t-STN[2])*2)*(hop>0)),max(.001,ASZ*(1-g)*(1+.05*math.exp(-max(0,t-RING)*6)*math.sin((t-RING)*22)*(t>RING))),STN[2]-.05<=t<LAND-.1
    return V(0,0,-9),I4,1,False
anim(au,autoF); child_vis(au,autoF)
roll=lambda t:(-(AP(t)-AP(AU)).length/.118 if t<PH0 else -t*9)
for o,ce in AW: o.rotation_mode='QUATERNION'; anim(o,lambda t,ce=ce:(ce,Quaternion((1,0,0),roll(t)),1,autoF(t)[3]))
# petals torn up behind the auto, and a burst when it stops
def wake(i,x,r):
    s=r[0]*.75; y=x-s
    if y<0: return None
    p=AP(AU+s); return p+V((r[1]-.5)*.7+.30*math.sin(y*3+r[2]*6)*y,.35+(r[3]-.3)*.8*y,.04+(.9+1.1*r[4])*y*math.exp(-y*.9)+.25*r[5]*y)
petals(150,AU,PH0,wake,(.024,.044),3)
def burst(c,sx=1.,up=1.): return lambda i,x,r:None if x<0 else Vector(c)+V((r[0]-.5)*2.2*sx*out3(x/.9),(r[1]-.6)*1.1*out3(x/.9),up*(.2+1.0*r[2])*out3(x/.8)-.35*x*x)
petals(70,AU+.62,PH0,burst((-.05,-.45,.05),1.0,.9),(.022,.042),4)
# the same auto as a glowing wire drawing, for "Design"
bpy.context.view_layer.update(); wm=emis("wire","#B98CFF",1.7); nt=wm.node_tree; o_=nt.nodes["Material Output"]; pb=nt.nodes["Principled BSDF"]; tr=nt.nodes.new("ShaderNodeBsdfTransparent"); mx=nt.nodes.new("ShaderNodeMixShader"); gg=nt.nodes.new("ShaderNodeNewGeometry"); sx=nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(gg.outputs["Position"],sx.inputs[0]); lt=nt.nodes.new("ShaderNodeMath"); lt.operation='LESS_THAN'; nt.links.new(sx.outputs[2],lt.inputs[0]); val(lt.inputs[1],"default_value",lambda t:mix(0,1.6,ss(STN[1]-.02,STN[1]+.55,t))); nt.links.new(lt.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(pb.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o_.inputs[0])
wi=empty("wire")
for c in list(au.children):
    if c.name.startswith("marigold") or not c.type=='MESH' or len(c.data.polygons)<9: continue
    o=c.copy(); o.data=c.data.copy(); o.animation_data_clear(); col.objects.link(o); o.parent=wi; o.data.materials.clear(); o.data.materials.append(wm); o.data.polygons.foreach_set("material_index",[0]*len(o.data.polygons)); [o.modifiers.remove(q) for q in list(o.modifiers)]; w_=o.modifiers.new("w","WIREFRAME"); w_.thickness=.0030; w_.use_even_offset=False
    for tt_,ce in AW:
        if tt_ is c: o.location=ce
def wireF(t): p=AC+V(0,0,-.5*ASZ+.01*math.sin(t*2)); return p,Quaternion((0,0,1),.62+.30*math.sin((t-17.5)*1.1)),ASZ*mix(1,1.012,ss(STN[2],STN[2]+.3,t)),STN[1]-.03<=t<STN[2]+.38
anim(wi,wireF); child_vis(wi,wireF)
# ---------- shot 4: all of it was inside a phone ----------
PC=V(0,-.05,.86); PW,PH=.62,1.30; T_=PW*.107; ph=empty("phone")
hang(card(PW,PH,T_,PW*.161,ti,.009),ph); hang(face(PW*.954,PH*.978,PW*.144,gl,-T_/2-.002),ph)
sm=mat("scr","#000000",.14,0,Specular_IOR_Level=.25); it=nd(sm,"ShaderNodeTexImage"); im=bpy.data.images.load(HERE+"/screens/s_0001.jpg"); im.source='SEQUENCE'; it.image=im; u=it.image_user; u.frame_duration=78; u.frame_start=int(round(PH0*FPS))-3; u.frame_offset=0; u.use_auto_refresh=True; link(sm,it.outputs[0],bs(sm)["Emission Color"]); bs(sm)["Emission Strength"].default_value=1.15; hang(face(PW*.92,PH*.962,PW*.129,sm,-T_/2-.004),ph)
def phoneF(t):
    x=t-PH0; o=in3((t-STAGE+.22)/.22); return PC+V(0,.10*o,.022*math.sin(x*1.9)+.9*o),Euler((-.03+.03*math.sin(x*1.3),0,-.34*ss(.12,.75,x)+.30*ss(.7,2.3,x)+2.6*o)).to_quaternion(),max(.001,1-.6*o),PH0<=t<STAGE
anim(ph,phoneF); child_vis(ph,phoneF)
OFF=(V(-.40,-.55,.40),V(.42,-.50,.90),V(-.02,-.72,.22)); SIZ=(.84,1.15,.38)
def popout(i,t):                                                                         # each thing flies out of the screen and hangs in the air around the phone
    x=t-OUTP[i]; k=out3(x/.55); o=in3((t-STAGE+.20)/.20); a=.8*x; st=V((-.02,.03,0)[i],-.10,(.75,1.0,.8)[i]); en=V(OFF[i].x,OFF[i].y,OFF[i].z+(.0,.0,.06)[i]); p=st.lerp(en,k)+V(0,-.22*math.sin(PI*min(1,k)),.14*math.sin(PI*min(1,k))+.016*math.sin(t*2.1+i*2)*k); p=p+V((-1,1,0)[i]*.5*o,-.9*o,.1*o)
    yaw=(.3,0,-.55)[i]+(2.6,2.2,-3.6)[i]*(1-out3(x/.9))+(.25,.35,.30)[i]*x; til=(.34,0,.10)[i]; return p,Quaternion((1,0,0),til)@Quaternion((0,1,0),(-.22+.06*math.sin(t*2),.14*math.sin(t*3.1),.05*math.sin(t*2.4))[i])@Quaternion((0,0,1),yaw),max(.001,SIZ[i]*spring(x+.02,1.7,6.5)*(1+.3*o)),x>-.02 and t<STAGE
def kF(t):
    if t<JH: return V(0,0,TB),Quaternion((0,0,1),.05*t),1,True
    if PH0<=t<STAGE: p,q,s,v=popout(0,t); return p-q@V(0,0,.15*s),q,s,v
    return V(0,0,-9),I4,1,False
anim(kE,kF); child_vis(kE,kF)
anim(J1,jF(J1,-.135,0,.22)); child_vis(J1,jF(J1,-.135,0,.22)); f2=jF(J2,.135,.5,.20,lambda t:(lambda r:(r[0]-r[1]@V(0,0,.10*r[2]),r[1],r[2],r[3]))(popout(1,t)) if PH0<=t<STAGE else (V(0,0,-9),I4,1,False)); anim(J2,f2); child_vis(J2,f2)
petals(64,OUTP[0],STAGE,lambda i,x,r:V(0,-.15,.86)+V(math.cos(r[0]*6.28+x*.5)*(.25+.55*r[1])*out3(x/.8),-.55*r[2]*out3(x/.8),(r[3]-.45)*1.3*out3(x/.8)-.10*x),(.014,.024),5)
# ---------- the stage: rangoli, diyas, garlands ----------
rg=mat("rangoli","#ffffff",.85); it=nd(rg,"ShaderNodeTexImage"); it.image=bpy.data.images.load(HERE+"/pics/rangoli.png"); link(rg,it.outputs[0],bs(rg)["Base Color"]); link(rg,it.outputs[0],bs(rg)["Emission Color"]); val(bs(rg)["Emission Strength"],"default_value",lambda t:.30+1.1*math.exp(-max(0,t-STAGE-.25)*1.4) if t<PF else .22)
nt=rg.node_tree; N=nt.nodes.new; L=nt.links.new; tc=N("ShaderNodeTexCoord"); vm=N("ShaderNodeVectorMath"); vm.operation='LENGTH'; L(tc.outputs["Object"],vm.inputs[0]); nz=N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=16; ad=N("ShaderNodeMath"); ad.operation='MULTIPLY_ADD'; L(nz.outputs["Fac"],ad.inputs[0]); ad.inputs[1].default_value=.10; L(vm.outputs["Value"],ad.inputs[2]); lt=N("ShaderNodeMath"); lt.operation='LESS_THAN'; L(ad.outputs[0],lt.inputs[0]); val(lt.inputs[1],"default_value",lambda t:mix(.02,1.15,out3((t-STAGE)/1.0))); mu=N("ShaderNodeMath"); mu.operation='MULTIPLY'; L(lt.outputs[0],mu.inputs[0]); L(it.outputs["Alpha"],mu.inputs[1]); L(mu.outputs[0],bs(rg)["Alpha"])
SY=-.30; stg=lambda t:STAGE<=t<PF or STN[0]<=t
ro=obj("rangoli",[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)],rg,False); uv=ro.data.uv_layers.new(name="u"); [setattr(uv.data[i],"uv",q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; anim(ro,lambda t:(V(0,SY,.004),Quaternion((0,0,1),.10*(t-STAGE)),.74,stg(t)))
for i in range(12):
    a=TAU*(i+.5)/12-PI/2; diya((.84*math.cos(a),SY+.84*math.sin(a),0),.062,a+PI,STAGE+.35+.07*min(i,11-i)*2,stg,.9 if i in(0,2,9,11) else 0)
hk=[V(-.80,.62,2.42),V(-.27,.66,2.48),V(.27,.66,2.48),V(.80,.62,2.42)]; to_=toran("toran",hk,.13,.040,(1.15,.34,.34,1.15)); gar=lambda t:(STAGE+.0<=t<PF) or t>=LAND-.05
def torF(t): sw=.5*math.exp(-max(0,t-STAGE)*1.2); return V(.015*math.sin(t*1.2),0,(.0 if t<PF else -.16+.6*(1-out3((t-LAND)/.7)))),Quaternion((0,1,0),.006*math.sin(t*1.1)),1 if t<PF else 1.14,gar(t)
anim(to_,torF); child_vis(to_,torF)
petals(46,STAGE+.5,PF,falling(1.9,2.3),(.013,.022),6); petals(40,STN[0],28.2,falling(2.0,2.4,.34),(.012,.021),7)
# the empty place for your product: a box of light, turning
PB=V(0,SY,.86); ed=emis("edge","#FF9E3A",5); val(bs(ed)["Emission Strength"],"default_value",lambda t:(5.0+1.6*math.sin(t*6))*ss(8.25,8.7,t)+22*math.exp(-max(0,t-STAR0-.55)*5)*(t>STAR0+.55)); veil=mat("veil","#E9C8FF",.05,0,Alpha=.07,Emission_Color=lin("#C77CFA"),Emission_Strength=.25)
bx=empty("box"); w_,h_=.50,.66; C8=[V(x*w_/2,y*w_/2,z*h_/2) for x in(-1,1) for y in(-1,1) for z in(-1,1)]
def dashed(a,b):
    d=b-a; n=max(3,int(d.length/.062)); 
    for i in range(n): hang(rod(a+d*((i+.16)/n),a+d*((i+.84)/n),.0052,ed,n=10),bx).location=a+d*((i+.5)/n)
for i in range(8):
    for j in range(i+1,8):
        if abs(sum(abs(C8[i][k]-C8[j][k])>1e-6 for k in range(3))-1)<1e-6: dashed(C8[i],C8[j])
for o in list(bx.children): q=(0 if abs(o.location.z)<h_/2-1e-4 else 1); d=o.location; ax=('z' if abs(abs(d.x)-w_/2)<1e-4 and abs(abs(d.y)-w_/2)<1e-4 else('y' if abs(abs(d.x)-w_/2)<1e-4 else 'x')); o.rotation_mode='XYZ'; o.rotation_euler={'z':(0,0,0),'y':(PI/2,0,0),'x':(0,PI/2,0)}[ax]
hang(box(w_*.985,w_*.985,h_*.985,(0,0,0),veil,bev=0),bx)
tx=emis("yp","#FFFFFF",1.6)
sg=mat("sign","#000000",.5); it=nd(sg,"ShaderNodeTexImage"); it.image=bpy.data.images.load(HERE+"/pics/box.png"); link(sg,it.outputs[0],bs(sg)["Emission Color"]); bs(sg)["Emission Strength"].default_value=2.3; link(sg,it.outputs[1],bs(sg)["Alpha"]); hang(face(.64,.64*430/620,.002,sg),bx,(0,-.05,.0))
def boxF(t):
    k=spring(t-8.25,1.7,6); o=in3((t-SWAP[0]+.14)/.14); return PB+V(0,0,-.35*(1-min(1,k))+.02*math.sin(t*1.8)),Quaternion((0,0,1),.42*math.sin((t-8.6)*1.15)+2.6*(1-out3((t-8.25)/.8))+3*o),max(.001,1.22*k*(1-o)),8.25<t<SWAP[0]+.01
anim(bx,boxF); child_vis(bx,boxF)
# ---------- "video ads for Indian brands": mithai, a perfume, silk sarees ----------
lad=speck(mat("laddoo","#E08A12",.34,0,Coat_Weight=.5,Coat_Roughness=.15,Subsurface_Weight=.2,Subsurface_Scale=.02),"#FFA81E","#FFDC78",9,0,.001)
pis=mat("pista","#7FA83A",.5); varq=mat("varq","#F3F3F6",.18,1); bump(varq,30,.6,.004)
def laddoos():
    hang_=lathe([(0,-.02),(.30,-.02),(.325,-.012),(.40,.045),(.412,.047),(.415,.04),(.335,-.03),(.30,-.034),(0,-.034)],brass,128); R=.098; P=[(0,0)]+[(2*R*math.cos(PI/3*i+.2),2*R*math.sin(PI/3*i+.2)) for i in range(6)]; L2=[(R*1.155*math.cos(TAU/3*i+.72),R*1.155*math.sin(TAU/3*i+.72)) for i in range(3)]; C=[(x,y,R-.02) for x,y in P]+[(x,y,R-.02+R*1.63) for x,y in L2]+[(0,0,R-.02+R*3.2)]
    rb=random.Random(4); q=[((0,0,0),.93)]
    for n in range(700): z=1-2*(n+.5)/700; a=n*2.39996; d=AX(math.sqrt(1-z*z)*math.cos(a)+rb.uniform(-.07,.07),math.sqrt(1-z*z)*math.sin(a)+rb.uniform(-.07,.07),z+rb.uniform(-.07,.07)); q.append((tuple(d*rb.uniform(.90,.99)),rb.uniform(.050,.082)))
    L0=beads(q,lad,10,"boondi"); L0.hide_render=True
    for k,c in enumerate(C):
        o=L0.copy(); o.hide_render=False; col.objects.link(o); o.location=c; o.scale=(R*1.0,)*3; o.rotation_euler=(k,k*2,k*3)
        for j in range(4): d=AX(rnd(-.5,.5),rnd(-.9,.2),rnd(.6,1)); q=beads([((0,0,0),(.016,.005,.0035))],pis,10); q.location=Vector(c)+d*R*1.0; q.rotation_euler=(rnd(-.6,.6),rnd(-.4,.4),rnd(0,3))
        if k>6: v=[(x*.05+rnd(-.006,.006),y*.045+rnd(-.006,.006),0) for x in(-1,-.3,.4,1) for y in(-1,0,1)]; v=[tuple(Vector((x,y,0))+V(0,0,math.sqrt(max(0,(R*1.015)**2-x*x-y*y)))) for x,y,_ in v]; q=obj("varq",v,[(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j) for i in range(3) for j in range(2)],varq); q.location=c; q.rotation_euler=(.35*(-1)**k,.2,k)
S3_=[silk("sk1","#0E5B4A"),silkP,silk("sk2","#5A12B8"),silk("sk3","#D9480F")]
def sarees():
    z=0
    for k,m in enumerate(S3_):
        for l in range(3):
            h=(.052,.010,.052)[l]; w_=.64-.006*l; o=block(w_,.50,h*.98,z,.024 if l!=1 else .004,m if l!=1 else gold,8); o.rotation_euler=(0,0,(k%2*2-1)*.05+rnd(-.008,.008)); uv=o.data.uv_layers.new(name="u")
            for p in o.data.polygons:
                for li in p.loop_indices: c=o.data.vertices[o.data.loops[li].vertex_index].co; uv.data[li].uv=(c.y*1.15+.5,1-(c.x/w_+.5)*1.02+.02) if abs(p.normal.z)>.5 else (.03,.95)
            z+=h
        z+=.003
    v=[];uv=[]; NX,NY=90,44                                                              # one end falls over the front and shows its woven border
    for j in range(NY+1):
        u=j/NY*.62; 
        for i in range(NX+1):
            x=(i/NX-.5)*.44; f_=.007*math.sin(i/NX*38+1.2*math.sin(j*.11))*min(1,.35+u*2); 
            if u<.30: p=(x*1.0,.05-u,z+.008+f_*.5)
            elif u<.36: a=(u-.30)/.06*PI/2; p=(x*1.0,-.25-.030*math.sin(a),z+.008-.030*(1-math.cos(a))+f_*.5)
            else: k=u-.36; p=(x*(1+.25*k)+.02*math.sin(k*9),-.282-f_*1.6-.05*k,z-.022-k)
            v.append(p); uv.append((i/NX*.55,.02+(.62-u)*1.05))
    pa=obj("pallu",v,[(j*(NX+1)+i,j*(NX+1)+i+1,(j+1)*(NX+1)+i+1,(j+1)*(NX+1)+i) for j in range(NY) for i in range(NX)],silkP); l=pa.data.uv_layers.new(name="u"); [setattr(l.data[lp.index],"uv",uv[lp.vertex_index]) for lp in pa.data.loops]; pa.rotation_euler=(0,0,.05); pa.location=(-.03,0,0)
    [flower(i,(x,.12+.03*i,z+.03),.060,(0,0,i)) for i,x in enumerate((.10,.21))]
def scent():
    perfume(); [flower(i,(x,y,.03),r) for i,(x,y,r) in enumerate(((-.30,-.10,.085),(.31,-.12,.075),(-.20,.20,.08),(.24,.18,.085),(.13,-.22,.05)))]
def show(objs,i,S_,base,tilt,yaw,drift):
    e=under([o for o in objs if not o.hide_render],f"prod{i}"); t0=SWAP[i]; t1=SWAP[i+1] if i<2 else PF-.03
    def f(t):
        x=t-t0; k=spring(x+.05,2.0,6.5); o=in3((t-t1+.14)/.16); return V(0,SY,base+.015*math.sin(t*1.9)-.05*o),Quaternion((1,0,0),tilt+.03*math.sin(t*1.4))@Quaternion((0,0,1),yaw+drift*x-3.0*(1-out3((x+.05)/.55))+2.6*o),max(.001,S_*k*(1-o)),-.05<x<t1-t0+.02
    anim(e,f); child_vis(e,f)
show(group(laddoos),0,1.28,.58,.34,.2,.5); show(group(scent),1,1.36,.46,.12,.42,-.75); show(group(sarees),2,1.22,.56,.46,-.42,.6)
for i,t0 in enumerate(SWAP): petals(46,t0,min(t0+1.4,PF),lambda i_,x,r:V(0,SY,.8)+V(math.cos(r[0]*6.28)*(.35+.75*r[1])*out3(x/.5),(r[2]-.6)*.9*out3(x/.5),(r[3]-.35)*1.5*out3(x/.5)-.55*x*x),(.016,.028),20+i,((0,0,1,1),(0,2,1,2),(1,2,0,1))[i])
# ---------- the star from the logo: shows up when we say our name, and lands in the logo at the end ----------
LC=V(0,-.3,1.12); LS=1.28/790; STARL=LC+V((734-395)*LS,-.01,(144-59)*LS)
starP=path([(STAR0,(1.15,-1.3,2.1)),(10.12,(.42,-.95,1.45)),(10.30,(-.45,-.75,.95)),(10.45,(-.1,.25,.75)),(10.58,(.35,-.4,.95)),(10.72,PB),(11.0,PB),(LAND-.30,(0,-.45,.95)),(LAND-.1,(0,-.9,1.02)),(LAND+.45,STARL),(28.0,STARL)])
def starS(t):
    if t<12: return .15*ss(STAR0,STAR0+.1,t)*(1-ss(10.95,11.02,t))*(1+.5*ss(10.6,10.9,t))
    return mix(.30*ss(LAND-.30,LAND-.05,t),57*LS,ss(LAND,LAND+.5,t))
face_q=Matrix.Rotation(PI/2,3,'X').to_quaternion()
def starQ(t): return Quaternion((0,1,0),(5.0*max(0,t-STAR0) if t<12 else -TAU*out3((t-LAND+.1)/.9)*(t>LAND-.1)))@Quaternion((0,0,1),.45*math.sin(t*.9)*(1-ss(LAND,LAND+.5,t)))@face_q
so,sc_,sl=star((0,0,0),1.,(0,0,0),1.9); stv=lambda t:STAR0<=t<11.03 or t>=LAND-.3
for q in(so,sc_): anim(q,lambda t:(starP(t),starQ(t),max(.0001,starS(t)),stv(t))); q.location=(0,0,0)
sl.location=(0,0,0); anim(sl,lambda t:(starP(t)+V(0,-.16,0),I4,1,True)); sl.data.shadow_soft_size=.06; val(sl.data,"energy",lambda t:(5*min(1,starS(t)/.1)+50*math.exp(-max(0,t-LAND)*11)*(t>=LAND))*stv(t))
spm=[emis("spk",c,s) for c,s in(("#B070FF",14),("#FFB347",12),("#F3DCFF",16))]; sp0=[ball(1,m,2) for m in spm]; [setattr(o,"hide_render",True) for o in sp0]; SPK=[(STAR0+.012*k,0) for k in range(62)]+[(h+.03*R_.random(),1) for h in(10.72,LAND) for _ in range(34)]+[(LAND-.1+.02*k,0) for k in range(26)]
for i,(te,b) in enumerate(SPK):
    o=sp0[i%3].copy(); o.hide_render=False; col.objects.link(o); P0=starP(te); d=AX(R_.gauss(0,1),R_.gauss(0,1),R_.gauss(0,1))*(rnd(.35,.95) if b else rnd(.03,.14)); L_=rnd(.5,1.1) if b else rnd(.3,.7); r=rnd(.003,.008)
    anim(o,lambda t,te=te,P0=P0,d=d,L_=L_,r=r:(P0+d*out3((t-te)/L_*.9)+V(0,0,-.18*max(0,t-te)**2),I4,r*max(0,1-(t-te)/L_),te<=t<te+L_))
def tri(s,t,m):
    p=[(-.42*s,-.5*s),(.52*s,0),(-.42*s,.5*s)]; v=[(x,-t/2,z) for x,z in p]+[(x,t/2,z) for x,z in p]; o=obj("tri",v,[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],m,False); b=o.modifiers.new("b","BEVEL"); b.width=.016; b.segments=4; return o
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
def station(i,build):                                                                    # the page fills the screen; the other tools lie in front of the auto; then all four circle it
    e=empty(f"st{i}"); build(e); T0=STN[i]; T1=STN[i+1] if i<3 else RING-.05
    def f(t):
        x=t-T0; o=in3((t-T1+.13)/.16)
        if t<(RING-.18+.05*i) and t<T1+.03:
            sgn=(-1,1)[i%2]; k=spring(x+.10,2.1,7); P,s=((V(0,-.45,.90),1.1),(V(0,-1.0,.40),.46),(V(0,-1.0,.50),.56),(V(0,-1.05,.36),.50))[i]; return P+V(0,0,.012*math.sin(t*2)-.5*(1-min(1,k))*(i>0)),Euler((.02-.15*(i>0),sgn*.9*o,(sgn*(-.26+.34*x)+(1-min(1.05,k))*1.5*sgn)*(1 if i==0 else .5))).to_quaternion(),max(.001,s*k*(1-o)),-.09<x<T1-T0+.03
        g=ss(PULL,LAND-.12,t); a=i*PI/2+.8*(t-RING)+.75+in3((t-PULL)/(LAND-PULL))*7; h=(1+.10*math.sin(PI*cl((t-PULL)/.3)))*(1-g**1.5)
        return V(.50*h*math.cos(a),-.62-.15*math.sin(a)*(1-g),.86+.06*g+.56*h*math.sin(a)),Euler((0,0,.18*math.sin(t*1.4+i))).to_quaternion(),max(.001,.27*spring(t-RING+.18-.05*i,2.1,6)*(1-g)),RING-.18+.05*i<t<LAND-.1
    anim(e,f); child_vis(e,f); return e
loc=lambda i,t:(t-STN[i]) if t<RING-.18+.05*i else 1.15
def b_script(e):
    paper=mat("paper","#f4eef6",.55); hang(card(.80,1.04,.022,.05,paper,.006),e); pg=mat("page","#000000",.5); it=nd(pg,"ShaderNodeTexImage"); im=bpy.data.images.load(HERE+"/screens/p_0001.png"); im.source='SEQUENCE'; it.image=im; u=it.image_user; u.frame_duration=31; u.frame_start=int(STN[0]*FPS)-2; u.frame_offset=0; u.use_auto_refresh=True; link(pg,it.outputs[0],bs(pg)["Base Color"]); link(pg,it.outputs[0],bs(pg)["Emission Color"]); bs(pg)["Emission Strength"].default_value=.28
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
            def f(t,r=r,j=j,x=x): q=loc(3,t)-.05-.05*j-.04*r; k=min(1.04,spring(q,1.7,8)); cut=.035*ss(.52,.60,loc(3,t))*(-1 if j==0 else 1)*(r==1); return V(x+(1-k)*(1.1,-1.1,1.1)[r]+cut-(.0),-.045-.05*(1-k),.27-.26*r),I4,1,q>0
            anim(o,f); [val(q_,"hide_render",lambda t,f=f:not(f(t)[3] and -.09<t-STN[3]<99 and (t<LAND-.1 or t>BACK+.22))) for q_ in(o,*o.children)]
    o=hang(card(.014,.94,.03,.005,emis("head","#ffffff",6),.002),e); anim(o,lambda t:(V(mix(-.46,.44,(lambda k:k*k*(3-2*k))(cl((loc(3,t)-.15)/.75))),-.10,0),I4,1,True)); tr=hang(tri(.09,.03,wht),e); anim(tr,lambda t:(V(mix(-.46,.44,(lambda k:k*k*(3-2*k))(cl((loc(3,t)-.15)/.75))),-.10,.49),Quaternion((0,1,0),math.pi/2),1,True))
def b_anim(e):
    X=(-.40,-.13,.14,.41); TOP=(-.30,)*4; TB=(0,.32,.62,.90); Hh=(.72,.50,.62); BR=.062
    def pos(x):
        x=cl(x,0,.9); i=0 if x<TB[1] else(1 if x<TB[2] else 2); k=(x-TB[i])/(TB[i+1]-TB[i]); return V(mix(X[i],X[i+1],k),-.02,mix(TOP[i],TOP[i+1],k)+BR+4*Hh[i]*k*(1-k)),k
    o=hang(ball(BR,emis("bl","#FFB347",2.2),4),e)
    def f(t): x=loc(2,t); p,k=pos(x); q=max(math.exp(-(k/.09)**2),math.exp(-((1-k)/.09)**2)); return p+V(0,0,-BR*.34*q),I4,V(1+.24*q,1+.24*q,1-.36*q),True
    anim(o,f)
    for j in range(24):                                                             # the path it has drawn
        x=.9*j/23; p,_=pos(x); d=hang(ball(.015,lav,2),e); anim(d,lambda t,x=x,p=p:(p+V(0,.05,0),I4,max(.001,ss(0,.06,loc(2,t)-x-.05)),True))
    for j in range(4):                                                              # blocks rise to meet the ball and dip when it lands
        d=hang(card(.235,1.,.20,.03,(vio,pink,blu,peach)[j],.012),e); H=TOP[j]+.62; km=emis(f'key{j}',('#C77CFA','#FD219C','#6A7CFF','#FE8985')[j],1.); val(bs(km)['Emission Strength'],'default_value',lambda t,j=j:.25+6*math.exp(-max(0,loc(2,t)-TB[j])*1.6)*(loc(2,t)>=TB[j]-.02)); kd=hang(card(.075,.075,.03,.008,km,.006),e,(X[j],-.115,-.46),(0,math.pi/4,0))
        def g(t,j=j,H=H): x=loc(2,t)-TB[j]; k=min(1.03,spring(loc(2,t)+.02-.03*j,1.6,8)); dip=.045*math.exp(-max(0,x)*9)*math.cos(max(0,x)*26)*(x>=0); h=max(.02,(H-dip)*k); return V(X[j],0,-.62+h/2),I4,V(1,1,h),True
        anim(d,g)
_ba=b_anim
def b_anim(e): _ba(e); hang(card(1.10,.014,.014,.006,emis("line","#E9D2FF",1.2),.002),e,(0,-.112,-.46))
SE=[station(i,b) for i,b in enumerate((b_script,b_design,b_anim,b_edit))]
# ---------- logo ----------
J=json.load(open(HERE+"/logo.json")); lm=mat("logo","#ffffff",.22,0,Coat_Weight=.6,Coat_Roughness=.06,Emission_Color=lin("#FBF6FF"),Emission_Strength=3.2)
for n,c in enumerate(sorted(J["contours"],key=lambda c:min(p[0] for p in c["pts"]))):
    xs=[p[0] for p in c["pts"]]; zs=[p[1] for p in c["pts"]]; cx,cz=(min(xs)+max(xs))/2,(min(zs)+max(zs))/2
    cu=bpy.data.curves.new("l","CURVE"); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=.030; cu.bevel_depth=.0035; cu.bevel_resolution=2; cu.offset=-.0035; s=cu.splines.new("POLY"); s.points.add(len(xs)-1); s.use_cyclic_u=True
    for p,(x,z) in zip(s.points,c["pts"]): p.co=((x-cx)*LS,(cz-z)*LS,0,1)
    o=bpy.data.objects.new("l",cu); col.objects.link(o); cu.materials.append(lm); L=LC+V((cx-395)*LS,0,(144-cz)*LS); t0=LAND+.18+.075*n
    def f(t,L=L,t0=t0): k=min(1.08,spring(t-t0,1.5,6.5)); return L+V(0,.5*(1-k),-.42*(1-k)),Quaternion((1,0,0),math.pi/2-1.5*(1-min(1,out3((t-t0)/.55)))),max(.001,min(1,(t-t0)/.12)),t>t0
    anim(o,f)
# ---------- garlands and diyas round the end card ----------
for i,(x,y) in enumerate(((-.62,-.55),(-.40,-.75),(.40,-.75),(.62,-.55),(-.16,-.88),(.16,-.88))): diya((x,y,0),.068,-PI/2+rnd(-.3,.3),LAND+.35+.09*i,lambda t:t>LAND+.2,.8 if i in(0,3) else 0)
# ---------- camera ----------
def K(*k): return path(list(k),True)
SHOTS=[(0,K((0,(.10,-.60,1.16)),(.45,(.085,-.66,1.17)),(JH,(-.16,-1.42,1.20))),K((0,(-.012,0,.895)),(.45,(-.01,0,.895)),(JH,(0,0,.865))),K((0,(-.02,-.06,.87)),(JH,(0,-.10,.87))),lambda t:7.5),
 (JH,K((JH,(-.28,-1.60,1.00)),(AU,(.15,-1.66,1.07))),K((JH,(-.015,0,1.115)),(AU,(0,0,1.11))),K((JH,(0,-.10,1.06)),(AU,(0,-.10,1.06))),lambda t:5.6),
 (AU,K((AU,(-.35,-3.1,.34)),(AU+.6,(.10,-3.85,.50)),(PH0,(.34,-3.75,.62))),K((AU,(.32,.6,.66)),(AU+.5,(.06,.1,.74)),(PH0,(-.02,0,.74))),K((AU,(.7,.8,.5)),(AU+.5,(0,-.45,.5)),(PH0,(0,-.5,.5))),lambda t:2.6),
 (PH0,K((PH0,(0,-.98,.88)),(PH0+.16,(0,-1.1,.88)),(PH0+.85,(.10,-4.25,1.02)),(STAGE,(-.14,-4.0,1.0))),K((PH0,(0,0,.88)),(PH0+.85,(0,-.1,.99)),(STAGE,(0,-.1,.99))),K((PH0,(0,-.08,.88)),(STAGE,(0,-.25,.9))),lambda t:2.8),
 (STAGE,K((STAGE,(0,-1.55,4.3)),(8.05,(.25,-3.1,3.7)),(8.95,(.10,-5.0,1.25)),(10.9,(-.28,-4.7,1.02)),(12.8,(.25,-4.7,1.0)),(13.6,(.25,-4.95,1.0)),(15.0,(-.18,-4.75,1.0)),(16.5,(0,-5.0,1.0)),(17.5,(.14,-4.6,.98)),(18.5,(-.14,-4.5,.95)),(19.5,(.14,-4.5,.95)),(20.6,(0,-5.0,1.0)),(22.5,(.12,-4.6,1.0)),(23.3,(0,-4.4,1.0)),(24.2,(0,-5.15,1.0)),(28.0,(0,-4.95,1.0))),K((STAGE,(0,SY-.02,0)),(8.05,(0,SY,.30)),(8.95,(0,-.3,.93)),(16.5,(0,-.3,.92)),(20.5,(0,-.3,.93)),(23.3,(0,-.3,1.0)),(24.2,(0,-.3,.93)),(28.0,(0,-.3,.93))),K((STAGE,(0,SY,0)),(8.3,(0,SY-.2,.3)),(8.95,(0,SY-.25,.86)),(13.3,(0,-.55,.8)),(13.6,(0,-.62,.9)),(16.3,(0,-.62,.9)),(16.6,(0,-.5,.9)),(17.6,(0,-.7,.8)),(28.0,(0,-.32,1))),lambda t:mix(2.0,2.7,ss(13.3,13.6,t)))]
def shot(t): return [s for s in SHOTS if max(t,0)>=s[0]-1e-4][-1]
camP=lambda t:shot(t)[1](max(t,0)); foc=lambda t:shot(t)[3](max(t,0))
def shake(t): s=sum(a*math.exp(-(t-h)*9)*(t>=h) for h,a in((JH,.004),(AU+.60,.028),(PH0,.016),(STAGE,.02),(10.72,.018),(LAND,.035),*[(s,.014) for s in(*SWAP,*STN)]))+(.0016 if t<JH else 0); return V(math.sin(t*71),0,math.cos(t*83))*s
def cam_pose(t):
    p=camP(t)+shake(t); q=(shot(t)[2](max(t,0))+shake(t)*.4-p).to_track_quat('-Z','Y'); roll_=sum(a*math.exp(-((t-h)/.12)**2) for h,a in zip(STN,(.05,-.05,.05,-.05)))+(.05*math.sin((t-AU)*2.2) if AU<=t<PH0 else 0); return p,q@Quaternion((0,0,1),roll_),1,True
cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cam); col.objects.link(co); sc.camera=co; cam.lens=56; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.clip_start=.02; cam.dof.use_dof=True; cam.dof.aperture_blades=8; anim(co,cam_pose); val(cam.dof,"focus_distance",lambda t:(foc(t)-camP(t)).length); val(cam.dof,"aperture_fstop",lambda t:shot(t)[4](t))
render(CUTS)
