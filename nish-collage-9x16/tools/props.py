# props.py OUT hills|chhatri|arch W H SAMPLES : alpha PNG props for the collage
import bpy,sys,math,random
import numpy as np
from mathutils import noise,Vector
OUT,WHAT,W,H,SPP=sys.argv[-5],sys.argv[-4],*map(int,sys.argv[-3:]); T='/tmp/claude-0/s/561563916566/scratchpad/col/tex/'
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=SPP; S.cycles.use_denoising=True
S.render.film_transparent=True; S.render.resolution_x=W; S.render.resolution_y=H; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.render.image_settings.color_mode='RGBA'
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']
def tex(m,f,scale,cs='sRGB'):
    N,L=m.node_tree.nodes,m.node_tree.links; t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(T+f); t.image.colorspace_settings.name=cs; t.projection='BOX'; t.projection_blend=.3
    c=N.new('ShaderNodeTexCoord'); p=N.new('ShaderNodeMapping'); p.inputs['Scale'].default_value=(scale,)*3; L.new(c.outputs['Object'],p.inputs[0]); L.new(p.outputs[0],t.inputs[0]); return t
def mat(name,tx,scale,rough=.5,tint=(1,1,1),bump=.2):
    m=bpy.data.materials.new(name); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=rough
    t=tex(m,f'{tx}/{tx}_2K-JPG_Color.jpg',scale); x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(*tint,1); L.new(t.outputs[0],x.inputs[6]); L.new(x.outputs[2],b.inputs['Base Color'])
    d=tex(m,f'{tx}/{tx}_2K-JPG_Displacement.jpg',scale,'Non-Color'); u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; L.new(d.outputs[0],u.inputs['Height']); L.new(u.outputs[0],b.inputs['Normal']); return m
def sun(rx,rz,e,c,a=3):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=c; l.angle=math.radians(a); o=bpy.data.objects.new('s',l); o.rotation_euler=(math.radians(rx),0,math.radians(rz)); S.collection.objects.link(o)
def cam(loc,look,lens=70,ortho=None):
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); S.camera=o
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
def mesh(n,V,F,m,smooth=True):
    d=bpy.data.meshes.new(n); d.from_pydata([tuple(v) for v in V],[],F); d.materials.append(m); o=bpy.data.objects.new(n,d); S.collection.objects.link(o)
    if smooth: d.shade_smooth()
    return o
if WHAT.startswith('hill'):
    seed=int(WHAT[4:] or 1); random.seed(seed); bg.inputs[0].default_value=(.35,.5,.62,1); bg.inputs[1].default_value=.5
    sun(58,-60,4.2,(.95,1,.88)); sun(75,150,1.6,(.5,.8,1))
    n=300; X=np.linspace(-5,5,n); Y=np.linspace(-2.2,2.2,n//2); V=[]
    for y in Y:
        for x in X:
            e=max(0,1-(y/2.2)**2); prof=.95*math.exp(-((x-(-2.6 if seed%2 else 2.3))/2.1)**2)+.62*math.exp(-((x-(2.6 if seed%2 else -2.4))/1.7)**2)+.42
            z=prof*e**.6*1.5+.13*noise.fractal(Vector((x*.9,y*.9,seed*7.)),1,2,5)+.035*noise.noise(Vector((x*5,y*5,seed)))
            V.append((x,y,z))
    F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(Y)-1) for i in range(n-1)]
    g=mat('moss','Moss002',.55,.95,(.62,.85,.5),.9); o=mesh('hill',V,F,g)
    gm=bpy.data.materials.new('blade'); gm.use_nodes=True; b=gm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.075,.17,.025,1); b.inputs['Roughness'].default_value=.55; o.data.materials.append(gm)
    ps=o.modifiers.new('g','PARTICLE_SYSTEM').particle_system.settings; ps.type='HAIR'; ps.count=26000; ps.hair_length=.085; ps.hair_step=3; ps.child_type='INTERPOLATED'; ps.rendered_child_count=7; ps.root_radius=.5; ps.radius_scale=.012; ps.material=2; ps.length_random=.6; ps.brownian_factor=.02; ps.roughness_2=.03; ps.clump_factor=.35
    cam((0,-16,1.6),(0,0,.95),lens=60,ortho=9.4)
else:
    bg.inputs[0].default_value=(.75,.68,.9,1); bg.inputs[1].default_value=.75; sun(55,-48,4.2,(1,.86,.76),4); sun(70,140,1.0,(.8,.7,1),8)
    M=mat('marble','Marble012',.35,.32,(1.25,1.12,1.10),.04); G=bpy.data.materials.new('g'); G.use_nodes=True; b=G.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.95,.62,.22,1); b.inputs['Metallic'].default_value=1; b.inputs['Roughness'].default_value=.22
    def lathe(P,m,n=72,flute=0,loc=(0,0,0),k=0):
        V=[];F=[]
        for r,z in P:
            for i in range(n):
                a=i/n*2*math.pi; q=r*(1+flute*abs(math.cos(a*k/2))) if k else r; V.append((loc[0]+q*math.cos(a),loc[1]+q*math.sin(a),loc[2]+z))
        for j in range(len(P)-1):
            for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
        return mesh('l',V,F,m)
    def cusp(w,h,foil=9,rise=1.0):   # Mughal multifoil opening, from left springing to right springing
        P=[]; 
        for i in range(foil):
            a0=math.pi-math.pi*i/foil; a1=math.pi-math.pi*(i+1)/foil
            f=lambda a:np.array([w*math.cos(a),h+rise*w*(math.sin(a)**.8)*(1+.22*max(0,1-abs(math.cos(a))*2.4))])
            p,q=f(a0),f(a1); c=(p+q)/2; r=np.linalg.norm(q-p)/2; n0=math.atan2(*(p-c)[::-1])
            for t in np.linspace(0,1,9)[:-1]:
                an=n0-math.pi*t; P.append(c+r*np.array([math.cos(an),math.sin(an)*1.0]))
        P.append(f(a1)); return P
    def panel(x0,x1,top,w,h,rise,d,m,xf,bw=.0):
        P=cusp(w,h,rise=rise); cu=bpy.data.curves.new('p','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=d/2; cu.bevel_depth=.012; 
        L=[(x0,0),(-w,0)]+[tuple(p) for p in P]+[(w,0),(x1,0),(x1,top),(x0,top)]
        s=cu.splines.new('POLY'); s.points.add(len(L)-1); s.use_cyclic_u=True
        for p,q in zip(s.points,L): p.co=(q[0],q[1],0,1)
        cu.materials.append(m); o=bpy.data.objects.new('p',cu); o.matrix_world=xf; S.collection.objects.link(o)
    from mathutils import Matrix
    col=[(0.0,0),(.17,0),(.17,.1),(.13,.13),(.15,.18),(.10,.24),(.085,.35),(.075,1.25),(.09,1.3),(.075,1.34),(.12,1.42),(.15,1.5),(.15,1.56),(0,1.56)]
    if WHAT=='chhatri':
        N=8; R=1.25
        for i in range(N):
            a=(i+.5)/N*2*math.pi; lathe(col,M,40,loc=(R*math.cos(a),R*math.sin(a),0))
            am=(i+1)/N*2*math.pi; ap=R*math.cos(math.pi/N); xf=Matrix.Translation((ap*math.cos(am),ap*math.sin(am),1.2))@Matrix.Rotation(am+math.pi/2,4,'Z')@Matrix.Rotation(math.pi/2,4,'X'); hw=R*math.sin(math.pi/N)
            panel(-hw,hw,.95,hw-.1,.12,.9,.09,M,xf)
        lathe([(1.3,2.1),(1.72,1.98),(1.78,2.0),(1.76,2.06),(1.34,2.26),(1.3,2.34),(1.22,2.36)],M,8*9)
        dome=[(1.16,2.36),(1.2,2.5)]+[(1.2*math.cos(t)**.8*(1+.13*math.sin(2*t))*(1-.10*math.sin(t)**6),2.5+1.28*math.sin(t)**1.05+.30*max(0,math.sin(t)-.86)*7*.5) for t in np.linspace(.04,1.45,30)]
        lathe(dome,M,192,.035,k=24); z=2.5+1.27+.13
        lathe([(.34,z-.06),(.30,z),(.12,z+.05),(.09,z+.1),(.16,z+.18),(.16,z+.24),(.05,z+.33),(.05,z+.38),(.10,z+.45),(.06,z+.53),(.02,z+.62),(.004,z+.85)],G,40)
        lathe([(0,-.32),(1.75,-.32),(1.75,-.2),(1.62,-.17),(1.62,-.06),(1.52,0),(0,0)],M,8*9); cam((0,-20,2.6),(0,0,1.95),ortho=5.6)
S.cycles.device='CPU'; S.render.threads_mode='FIXED'; S.render.threads=4; S.render.filepath=OUT; bpy.ops.render.render(write_still=True)
