# The products in the ad: cake and chair (Poly Haven, CC0), perfume and strawberries (built here).
from kit import *
from mathutils import Matrix
def model(name,height=None,width=None):
    """Import a Poly Haven model as one clean mesh, standing on z=0, centred."""
    bpy.ops.import_scene.gltf(filepath=D+f"{name}/{name}.gltf"); im=[o for o in bpy.context.selected_objects if o.type=='MESH']; bpy.context.view_layer.update(); res=[]
    c=[o.matrix_world@Vector(c) for o in im for c in o.bound_box]; lo=Vector([min(p[i] for p in c) for i in range(3)]); hi=Vector([max(p[i] for p in c) for i in range(3)]); s=height/(hi.z-lo.z) if height else width/(hi.x-lo.x)
    M=Matrix.Scale(s,4)@Matrix.Translation(-Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z)))
    for o in im: o.data.transform(M@o.matrix_world); o.parent=None; o.matrix_world=Matrix(); res.append(o)
    return res
def block(w,d,h,z,r,m,seg=8):
    o=box(w,d,h,(0,0,z+h/2),m,bev=0); b=o.modifiers.new("b","BEVEL"); b.width=r; b.segments=seg; b.limit_method='ANGLE'; o.data.polygons.foreach_set("use_smooth",[True]*6); return o
def words(s,size,loc,m,ext=.0015):
    bpy.ops.object.text_add(); o=bpy.context.object; o.data.body=s; o.data.font=bpy.data.fonts.load(HERE+"/Bricolage-800.ttf",check_existing=True); o.data.size=size; o.data.align_x='CENTER'; o.data.align_y='CENTER'; o.data.extrude=ext; o.data.materials.append(m); o.location=loc; o.rotation_euler=(math.pi/2,0,0); bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); n=bpy.data.objects.new("words",me); col.objects.link(n); n.location=loc; n.rotation_euler=(math.pi/2,0,0); bpy.data.objects.remove(o); return n
def perfume():
    g=mat("pglass","#ffffff",.0,0,Transmission_Weight=1,IOR=1.46,Coat_Weight=.2); liq=mat("pliq","#FF9AB8",.0,0,Transmission_Weight=1,IOR=1.34); gold=mat("gold","#E8B36A",.16,1); cap=mat("pcap","#14052e",.08,0,Coat_Weight=1,Coat_Roughness=.02); ink=mat("pink2","#FFF4EC",.3,0,Emission_Color=lin("#FFF4EC"),Emission_Strength=.5)
    return [block(.44,.17,.46,0,.035,g),block(.36,.095,.33,.045,.02,liq,4),rod((0,0,.462),(0,0,.497),.066,gold,n=64),rod((0,0,.497),(0,0,.512),.078,gold,n=64),block(.17,.15,.17,.515,.022,cap),rod((0,0,.06),(0,0,.45),.004,mat("tube","#ffffff",.1,0,Transmission_Weight=.9)),words("nxtlvl",.082,(0,-.0875,.25),ink)]
def strawberry():
    red=mat("berry","#C4101C",.24,0,Coat_Weight=.8,Coat_Roughness=.08,Subsurface_Weight=.12); leaf=mat("leaf","#3E7A22",.5); seed=mat("seed","#E8B95A",.4)
    a=lathe([(0,-1),(.20,-.93),(.46,-.62),(.66,-.18),(.72,.18),(.60,.46),(.30,.58),(0,.55)],red,48); L=[a]; v=[];f=[]
    for j,(z,r) in enumerate(((-.72,.38),(-.45,.56),(-.16,.67),(.12,.72),(.36,.66))):
        for i in range(9):
            q=2*math.pi*(i+.5*(j%2))/9; n=len(v); c=Vector((math.cos(q)*r,math.sin(q)*r,z)); t=Vector((-math.sin(q),math.cos(q),0))*.032; u=Vector((0,0,.055)); o_=Vector((math.cos(q),math.sin(q),0))*.022; v+=[tuple(c+u),tuple(c+t),tuple(c-u),tuple(c-t),tuple(c+o_)]; f+=[(n,n+1,n+4),(n+1,n+2,n+4),(n+2,n+3,n+4),(n+3,n,n+4)]
    L.append(obj("seeds",v,f,seed)); v=[];f=[]
    for i in range(8):
        q=2*math.pi*i/8; d=Vector((math.cos(q),math.sin(q),0)); s=Vector((-d.y,d.x,0)); n=len(v); v+=[(0,0,.60),tuple(d*.32+s*.13+Vector((0,0,.64))),tuple(d*.72+Vector((0,0,.50+.12*(i%2)))),tuple(d*.32-s*.13+Vector((0,0,.64)))]; f.append((n,n+1,n+2,n+3))
    L.append(obj("leaf",v,f,leaf,False)); return L
