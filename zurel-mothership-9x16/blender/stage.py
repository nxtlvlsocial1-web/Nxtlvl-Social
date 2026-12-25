"""The finished sky plates as a stage: a dome shaped by each plate's own depth (so it has parallax), the same plate lighting the scene, lightning as separate layers."""
from kit import *
import kit
SKY = os.path.join(AS, "sky"); SUN = dict(storm=(-.80, .50, .085), dawn=(.62, .72, .16))
TINT = dict(storm=((.070, .125, .225), (.47, .43, .45), (.055, .06, .065), (.05, .055, .06)), dawn=((.60, .61, .64), (1.1, 1, .92), (0, 0, 0), (0, 0, 0)))   # how much of each light layer, per look
def smooth(a, b, x): x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x)
def img(n, cs="Linear Rec.709"):
    p = os.path.join(SKY, n + ".exr"); p = p if os.path.exists(p) else os.path.join(SKY, "blank.png"); i = bpy.data.images.load(p, check_existing=True)
    try: i.colorspace_settings.name = cs
    except Exception: pass
    return i


def blur(z, n):   # soft depth: no torn edges where a cloud meets the sky
    for _ in range(n): z = (np.roll(z, 1, 1) + np.roll(z, -1, 1) + 2 * z) / 4; p = np.pad(z, ((1, 1), (0, 0)), 'edge'); z = (p[:-2] + p[2:] + 2 * z) / 4
    z[:, -1] = z[:, 0]; return z


class Stage:
    def __init__(s, look, sun=1.0, level=1.0, near=.12):
        s.look, s.vals, s.bolts = look, [], []; d = img(look + "_depth"); w, h = d.size; px = np.empty(w * h * 4, np.float32); d.pixels.foreach_get(px); z = px.reshape(h, w, 4)[..., 0]; z = np.clip(z, near, 4) if w > 8 else np.full((64, 128), 4.0, np.float32); h, w = z.shape
        for _ in range(2): z = np.minimum(z, (np.roll(z, 1, 1) + np.roll(z, -1, 1) + z) / 3)
        nu, nv = 960, 480; u = np.arange(nu + 1) / nu; v = (np.arange(nv + 1) / nv); zz = z[np.ix_(np.clip((v * h).astype(int), 0, h - 1), (u * w).astype(int) % w)] * 1000; zz = np.exp(blur(np.log(zz), 14)); az = (.5 - u) * 2 * pi; el = (v - .5) * pi; X = np.cos(el)[:, None] * np.cos(az)[None] * zz; Y = np.cos(el)[:, None] * np.sin(az)[None] * zz; Z = np.sin(el)[:, None] * zz; P_ = np.stack([X, Y, Z], -1).reshape(-1, 3); uv = np.stack(np.meshgrid(u, v), -1).reshape(-1, 2); a = np.arange(nv)[:, None] * (nu + 1) + np.arange(nu)[None]; F = np.stack([a, a + 1, a + nu + 2, a + nu + 1], -1).reshape(-1, 4)
        me = bpy.data.meshes.new("dome"); me.vertices.add(len(P_)); me.vertices.foreach_set("co", P_.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); me.update(calc_edges=True); l = me.uv_layers.new(name="uv"); l.data.foreach_set("uv", uv[F.ravel()].astype(np.float32).ravel()); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
        m = bpy.data.materials.new("sky"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission"); nt.links.new(e.outputs[0], o.inputs[0]); nt.links.new(s.mix(nt, "ShaderNodeTexImage", "", level), e.inputs[0]); me.materials.append(m); s.dome = add(bpy.data.objects.new("dome", me))
        for k in ("diffuse", "glossy", "transmission", "volume_scatter", "shadow"): setattr(s.dome, "visible_" + k, False)
        w = kit.S.world; nt = w.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputWorld"); b = nt.nodes.new("ShaderNodeBackground"); nt.links.new(b.outputs[0], o.inputs[0]); nt.links.new(s.mix(nt, "ShaderNodeTexEnvironment", "", level), b.inputs[0]); w.cycles.sampling_method = "MANUAL"; w.cycles.sample_map_resolution = 512
        l = bpy.data.lights.new("sun", "SUN"); l.energy = 5.0 * sun; l.color = (1, .55, .28) if look == "storm" else (1, .74, .50); l.angle = .02; s.sun = add(bpy.data.objects.new("sun", l)); s.sun.rotation_euler = V(SUN[look]).to_track_quat("Z", "Y").to_euler()
        s.fl = [s.lamp((-300, 200, 40), 1.0), s.lamp((210, -260, 60), 1.0)]
    def lamp(s, p, e, r=25, col=(.62, .76, 1)): l = bpy.data.lights.new("f", "POINT"); l.energy = 0; l.color = col; l.shadow_soft_size = r; o = add(bpy.data.objects.new("f", l)); o.location = p; return o
    def bolt(s, view, side=0, dist=1500, seed=1, which=0, w=1.15):   # a fork of lightning far behind the subject; lit only while its flash is
        import storm as T
        v = V((view[0], view[1], 0)).normalized(); l = V((-v.y, v.x, 0)); c = v * dist + l * side * dist; r = random.Random(seed); m = bpy.data.materials.new('bolt'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); mx = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (.55, .70, 1, 1); ge = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = .50 * dist, .92 * dist, 1, 0; nt.links.new(ge.outputs['Position'], sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0]); MC['g_bolt'] = m; pa = empty(); T.bolt(c + V((r.uniform(-90, 90), r.uniform(-90, 90), 1500)), c + V((r.uniform(-160, 160), r.uniform(-160, 160), -260)), seed, w, 60, pa); del MC['g_bolt']
        ln = [np.array([q.co[:3] for q in (sp.bezier_points if sp.type == 'BEZIER' else sp.points)]) for o in pa.children for sp in o.data.splines]; P_ = np.concatenate([np.concatenate([x[:-1] + (x[1:] - x[:-1]) * k / 10 for k in range(10)]) for x in ln]); k_ = (dist - 30) / (P_ @ np.array(v)); sx = (P_ @ np.array(l)) * k_ - side * dist; P_[:, 2] *= k_; hh, ww = 512, 512; ext = 1000; g = np.histogram2d(P_[:, 2], sx, bins=(hh, ww), range=((-500, 1500), (-ext, ext)))[0]; g = np.minimum(g, 3); y_, x_ = np.meshgrid(np.fft.fftfreq(hh), np.fft.rfftfreq(ww), indexing='ij'); gl = lambda k: np.fft.irfft2(np.fft.rfft2(g) * np.exp(-2 * (np.pi * k) ** 2 * (x_ ** 2 + y_ ** 2)), (hh, ww)); a = .55 * gl(3) / gl(3).max() + .45 * gl(14) / gl(14).max(); a *= np.clip((1500 - np.linspace(-500, 1500, hh)) / 500, 0, 1)[:, None] * np.clip((np.linspace(-500, 1500, hh) + 420) / 300, 0, 1)[:, None] * np.clip((1 - np.abs(np.linspace(-1, 1, ww))) * 5, 0, 1)[None]; im = bpy.data.images.new('halo', ww, hh, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.repeat(np.clip(a, 0, 1)[..., None], 4, 2).astype(np.float32).ravel())   # the air glowing round it
        hm = bpy.data.materials.new('halo'); hm.use_nodes = True; nt = hm.node_tree; nt.nodes.clear(); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); ad = nt.nodes.new('ShaderNodeAddShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); eh = nt.nodes.new('ShaderNodeEmission'); eh.inputs[0].default_value = (.42, .58, 1, 1); ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = im; mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(ti.outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], eh.inputs[1]); nt.links.new(tr.outputs[0], ad.inputs[0]); nt.links.new(eh.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], o_.inputs[0]); q0, q1 = c - l * ext - v * 30, c + l * ext - v * 30; h_ = mesh('halo', [(q0.x, q0.y, -500), (q1.x, q1.y, -500), (q1.x, q1.y, 1500), (q0.x, q0.y, 1500)], [(0, 1, 2, 3)], hm, pa, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); mu.inputs[1].default_value = 0
        for o in pa.children: o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        s.halo = getattr(s, 'halo', []) + [mu.inputs[1]]; s.bolts.append((pa, em.inputs[1], which))
    def mix(s, nt, kind, uvn, level):
        out = None; vs = []
        for k, lay in enumerate(("sky", "sun", "fl1", "fl2")):
            t = nt.nodes.new(kind); t.image = img(f"{s.look}_{lay}"); tn = nt.nodes.new("ShaderNodeVectorMath"); tn.operation = "MULTIPLY"; tn.inputs[1].default_value = TINT[s.look][k]; nt.links.new(t.outputs[0], tn.inputs[0]); mu = nt.nodes.new("ShaderNodeVectorMath"); mu.operation = "SCALE"; nt.links.new(tn.outputs[0], mu.inputs[0]); mu.inputs[3].default_value = level if k < 2 else 0; vs.append(mu.inputs[3])
            if out is None: out = mu.outputs[0]
            else: ad = nt.nodes.new("ShaderNodeVectorMath"); nt.links.new(out, ad.inputs[0]); nt.links.new(mu.outputs[0], ad.inputs[1]); out = ad.outputs[0]
        s.vals.append(vs); return out
    def set(s, base=None, f1=0.0, f2=0.0, drift=0.0, key=2.2e5):
        for vs in s.vals:
            if base is not None: vs[0].default_value = vs[1].default_value = base
            vs[2].default_value = f1; vs[3].default_value = f2
        s.fl[0].data.energy = f1 * key * 2; s.fl[1].data.energy = f2 * key; s.dome.location = (-drift, 0, 0)
        for (pa, e, k), hl in zip(s.bolts, getattr(s, 'halo', [])):
            x = (f1, f2)[k]; e.default_value = 26 * x; hl.default_value = .55 * x
            for o in pa.children: o.hide_render = x < .12


def strike(t, t0, seed=0):   # how bright a lightning flash is at time t: two or three quick pulses, then a fade
    r = random.Random(seed); v = 0
    for d, a in ((0, .7), (r.uniform(.07, .11), .35), (r.uniform(.16, .24), 1.0), (r.uniform(.33, .42), .5)):
        x = t - t0 - d; v += a * (min(1, x / .02) * math.exp(-x / .075)) if x > 0 else 0
    return v


class Wisps:   # scraps of cloud tearing past the camera
    def __init__(s, n, col, size=(10, 26), spread=((-60, 60), (-24, 24), (-14, 14)), speed=70, alpha=.35, seed=1, keep=lambda p: True):
        r = random.Random(seed); m = bpy.data.materials.new("wisp"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); mx = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1); s.em = e.inputs[1]; tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeVectorMath"); mp.operation = "SUBTRACT"; mp.inputs[1].default_value = (.5, .5, 0); nt.links.new(tc.outputs["UV"], mp.inputs[0]); le = nt.nodes.new("ShaderNodeVectorMath"); le.operation = "LENGTH"; nt.links.new(mp.outputs[0], le.inputs[0]); f = nt.nodes.new("ShaderNodeMapRange"); f.interpolation_type = "SMOOTHERSTEP"; f.inputs[1].default_value = .5; f.inputs[2].default_value = .05; nt.links.new(le.outputs["Value"], f.inputs[0]); oi = nt.nodes.new("ShaderNodeObjectInfo"); ad = nt.nodes.new("ShaderNodeVectorMath"); nt.links.new(tc.outputs["UV"], ad.inputs[0]); cr = nt.nodes.new("ShaderNodeCombineXYZ"); q = nt.nodes.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = 40; nt.links.new(oi.outputs["Random"], q.inputs[0]); nt.links.new(q.outputs[0], cr.inputs[2]); nt.links.new(cr.outputs[0], ad.inputs[1]); n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 2.6; n1.inputs["Detail"].default_value = 6; n1.inputs["Roughness"].default_value = .6; nt.links.new(ad.outputs[0], n1.inputs["Vector"]); g = nt.nodes.new("ShaderNodeMapRange"); g.inputs[1].default_value = .42; g.inputs[2].default_value = .75; nt.links.new(n1.outputs["Fac"], g.inputs[0]); mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; nt.links.new(f.outputs[0], mu.inputs[0]); nt.links.new(g.outputs[0], mu.inputs[1]); al = nt.nodes.new("ShaderNodeMath"); al.operation = "MULTIPLY"; al.inputs[1].default_value = alpha; nt.links.new(mu.outputs[0], al.inputs[0]); s.al = al.inputs[1]; nt.links.new(al.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); s.q = []; (a, b), yr, zr = spread; s.a, s.L, s.v = a, b - a, speed
        me = None
        while len(s.q) < n:
            p = V((r.uniform(a, b), r.uniform(*yr), r.uniform(*zr)))
            if not keep(p): continue
            if me is None: ob = mesh("wisp", [(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); me = ob.data
            else: ob = add(bpy.data.objects.new("wisp", me))
            k = r.uniform(*size); ob.scale = (k * r.uniform(1, 2.2), k, 1); s.q.append((ob, p, r.uniform(0, 6)))
            for w in ("diffuse", "glossy", "shadow"): setattr(ob, "visible_" + w, False)
    def set(s, t, cam, em=1.0, alpha=None):
        s.em.default_value = em
        if alpha is not None: s.al.default_value = alpha
        for ob, p, ro in s.q: ob.location = (s.a + (p.x - s.a - s.v * t) % s.L, p.y, p.z); d = (cam - ob.location); ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); ob.hide_render = d.length < 1.2


class Rain:
    def __init__(s, n=260, seed=3, box=((-14, 14), (-9, 9), (-9, 9)), speed=48):
        r = random.Random(seed); m = bpy.data.materials.new("rain"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); mx = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (.62, .74, .9, 1); s.em = e.inputs[1]; mx.inputs[0].default_value = .30; nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); s.box = box; s.v = speed; s.e = empty(); v, f = [], []
        (x0, x1), (y0, y1), (z0, z1) = box
        for i in range(n):
            p = V((r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(z0, z1))); L_ = r.uniform(.5, 1.1); w = r.uniform(.0018, .0032); d = V((-1, 0, -.16)).normalized() * L_; k = len(v)
            for a in (0, 2.094, 4.189): u = V((0, math.cos(a), math.sin(a))) * w; v += [p + u, p + d + u * .3]
            f += [(k + 2 * j, k + 2 * ((j + 1) % 3), k + 2 * ((j + 1) % 3) + 1, k + 2 * j + 1) for j in range(3)]
        s.o = [mesh("rain", v, f, m, s.e) for _ in range(1)]; o2 = add(bpy.data.objects.new("rain", s.o[0].data), s.e); s.o.append(o2)
        for q in s.o: q.visible_shadow = q.visible_diffuse = q.visible_glossy = False
    def set(s, t, cam, em=.25): L_ = s.box[0][1] - s.box[0][0]; k = (t * s.v) % L_; s.em.default_value = em; s.e.location = cam; s.o[0].location = (-k, 0, -k * .16); s.o[1].location = (L_ - k, 0, (L_ - k) * .16)
