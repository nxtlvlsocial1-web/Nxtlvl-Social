import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *; import aircraft as A, storm as T
a = sys.argv[sys.argv.index("--") + 1:]; out, W, spp = os.path.abspath(a[0]), int(a[1]), int(a[2]); kit.reset(W, W * 16 // 9, spp); S = kit.S; c = S.cycles; c.volume_bounces = 3; c.volume_step_rate = float(os.environ.get('SR', 1.5)); c.volume_max_steps = 256; S.view_settings.exposure = .6
s, bg = T.sky(amb=.42, glow_=1.7); T.field(); M = A.mothership(); M["root"].rotation_euler = (math.radians(-7), 0, 0); M["open"](0)
cam = bpy.data.cameras.new("c"); cam.clip_end = 9000; co = bpy.data.objects.new("c", cam); S.collection.objects.link(co); S.camera = co
key = T.flash((260, -260, 160), 5e5, 40); inn = T.flash((-620, 420, 20), 6e7, 60); B = T.bolt((-560, 330, 330), (-480, 250, -230), 5, 1.6)
VW = {"front": ((21, 8.5, -3.4), (1, -.8, .5), 40), "wing": ((1.6, 4.6, 1.72), (.2, 14, 1.35), 24), "chase": ((-36, -17, 9), (4, 1, .2), 46), "top": ((4, -4, 46), (0, 0, 0), 38)}
for k in a[3:]:
    p, t, f = VW[k]; co.location = p; co.rotation_euler = (V(t) - V(p)).to_track_quat("-Z", "Y").to_euler(); cam.lens = f; t0 = time.time(); S.render.filepath = f"{out}/{k}.png"; bpy.ops.render.render(write_still=True); print("TOOK", k, round(time.time() - t0, 1), flush=True)
