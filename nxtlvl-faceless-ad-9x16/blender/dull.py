# The "before" clips on the phone: the same products, badly filmed. Flat light, messy table, no idea behind it.  blender -b -P dull.py -- <outdir> [samples]
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from products import *
A=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]; O=A[0]; SPP=int(A[1]) if len(A)>1 else 48
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.80,.84,.80,1); w.node_tree.nodes["Background"].inputs[1].default_value=.75
wall=mat("wall","#a9a697",.9); bump(wall,60,.15,.002); obj("wall",[(-4,1.1,-1),(4,1.1,-1),(4,1.1,4),(-4,1.1,4)],[(0,1,2,3)],wall)
tb=mat("table","#8a7a66",.55); bump(tb,7,.25,.002,8,(1,14,1)); obj("table",[(-4,-3,0),(4,-3,0),(4,1.1,0),(-4,1.1,0)],[(0,1,2,3)],tb); skirt=box(8,.02,.09,(0,1.08,.045),mat("sk","#c9c6ba",.6))
area((.3,-.4,3.2),(0,0,0),1.6,1.6,26,"#F4F8E6")
pl=mat("plastic","#d9dcd6",.35); cable=mat("cable","#2b2b2b",.5); paper=mat("pap","#e6e3da",.8)
def cup():
    c=mat("cupw","#d5d0c6",.35); k=.20; L=[lathe([(0,0),(.5*k,0),(.6*k,.08*k),(.78*k,.5*k),(.93*k,1.05*k),(1*k,1.62*k),(.95*k,1.655*k),(.86*k,1.05*k),(.5*k,.14*k),(0,.12*k)],c),lathe([(0,1.44*k),(.955*k,1.44*k)],mat("cf","#3b2a20",.3))]
    v=[];N,M=32,12
    for i in range(N+1):
        a=math.pi*(-.56+1.12*i/N); p=Vector((.93+.44*math.cos(a),0,.90+.44*math.sin(a))); nn=Vector((math.cos(a),0,math.sin(a)))
        for j in range(M): b=2*math.pi*j/M; v.append(tuple((p+nn*.08*math.cos(b)+Vector((0,.10*math.sin(b),0)))*k))
    L.append(obj("h",v,[(i*M+j,i*M+(j+1)%M,(i+1)*M+(j+1)%M,(i+1)*M+j) for i in range(N) for j in range(M)],c)); return L
def put(L,loc,rz): 
    for o in L: o.matrix_world=Matrix.Translation(Vector(loc))@Matrix.Rotation(rz,4,'Z')@o.matrix_world
cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cam); col.objects.link(co); sc.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=36
SH=[(lambda:model("strawberry_chocolate_cake",width=.52),(.06,.15,.012),.4,(-.18,-1.35,1.02),(.02,.1,.10),36,.03),
    (lambda:model("mid_century_lounge_chair",height=1.0),(.12,.25,0),-.9,(-.35,-2.7,1.25),(.0,.2,.45),38,-.05),
    (perfume,(-.06,.25,0),.5,(.14,-1.55,.78),(-.02,.2,.28),42,.04),
    (cup,(.05,.15,0),.5,(-.10,-1.45,.80),(.02,.1,.14),44,-.035)]
r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.samples=SPP; c.use_denoising=True; c.device='CPU'; c.max_bounces=6; r.resolution_x,r.resolution_y=430,930; sc.view_settings.view_transform='Standard'; r.image_settings.file_format='PNG'
ONLY=[int(x) for x in A[2].split(",")] if len(A)>2 else range(4)
for i,(mk,loc,rz,cp,ct,lens,roll) in enumerate(SH):
    if i not in ONLY: continue
    a=set(bpy.data.objects); L=mk(); bpy.context.view_layer.update(); put(L,loc,rz)
    if i==0: lathe([(0,.001),(.33,.001),(.36,.014),(.33,.010),(0,.008)],pl).location=(.06,.15,0); box(.16,.11,.02,(-.36,.32,.01),paper,(0,0,.3))
    if i==1: box(.5,.03,.9,(-.72,.95,.45),mat("dr","#b8b2a2",.6)); rod((.7,1.0,.0),(.7,1.0,.5),.012,cable)
    if i==2: box(.20,.14,.05,(.30,.45,.025),paper,(0,0,-.4)); rod((-.5,.2,.006),(-.2,.6,.006),.006,cable)
    if i==3: box(.24,.17,.012,(-.30,.35,.006),paper,(0,0,.35)); rod((.34,.1,.007),(.42,.5,.007),.007,mat("pen","#31437a",.4)); rod((-.5,.0,.005),(.5,.75,.005),.005,cable)
    co.location=cp; q=(Vector(ct)-Vector(cp)).to_track_quat('-Z','Y'); co.rotation_mode='QUATERNION'; co.rotation_quaternion=q@Matrix.Rotation(roll,3,'Z').to_quaternion(); cam.lens=lens; r.filepath=f"{O}/dull{i}.png"; bpy.ops.render.render(write_still=True)
    for o in set(bpy.data.objects)-a: bpy.data.objects.remove(o)
