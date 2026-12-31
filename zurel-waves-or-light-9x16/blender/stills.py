"""python stills.py -- OUT_DIR WIDTH SAMPLES NAME [NAME ...]: look frames, saved as linear EXR and a graded PNG"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *; import drone as D, world as W


def place(kind, p, yaw=0, pitch=0, roll=0, spin=.5, drops=2600, spl=2600, seed=3, **k):
    d = D.build(kind, spin, **k); bpy.context.view_layer.update()
    if drops: D.droplets(d["root"], drops, seed)
    if spl: W.splash(d["root"], spl, seed + 5)
    d["root"].rotation_euler = (math.radians(roll), math.radians(pitch), math.radians(yaw)); d["root"].location = p; bpy.context.view_layer.update(); return d


def storm(flash_, at, spread=24, lvl=.012, gain=.62):
    W.sky(lvl, flash_, at, spread, rot=.6, gain=gain); W.dam(); W.fog((330, 420, 260), (20, 0, 20), .0011, .75); W.fog((90, 150, 60), (-22, 0, W.BASE + 32), .040, .4, noise_=(.05, .40, .68), falloff=((-40, 0, W.BASE + 4), (34, 60, 22), 1.0), name="spray")


def reveal():   # lightning cracks behind the dam: they were already there
    storm(.46, (-1, .16, .62), 20, .022); W.bolt((-420, 130, 600), (-330, 40, 40), 5, .20, 2600); W.bolt((-560, -80, 640), (-470, -110, 60), 11, .13, 1200, 2)
    W.light("AREA", (-2.2, 1.7, 2.3), 190, (0, .05, .1), 1.1, (.70, .83, 1)); W.light("AREA", (-1.7, -2.4, 1.2), 100, (0, 0, 0), .9, (.55, .74, 1)); W.light("AREA", (2.6, -1.9, 1.5), 12, (.2, 0, 0), 1.2, (.7, .84, 1))
    place("fiber", (.58, -.06, -.10), 8, 3, 2, .3); place("radio", (-.55, .36, .33), -8, 3, -2, 1.1, seed=9)
    cam = (2.08, .06, -.34); look = (-.4, .02, .24); W.camera(cam, look, 27, 5.6, (.66, -.06, -.10)); W.rain(cam, look, .7, 16, 8500, .19, .00055, half=(.36, .64)); S.view_settings.exposure = .4


def frozen():   # time stops: rain hanging in the air round the logo
    storm(1.3, (-.5, 1, .3), 30, .04)
    W.light("AREA", (-1.4, .75, 1.0), 110, (0, 0, 0), .7, (.72, .85, 1)); W.light("AREA", (-.9, 2.8, 1.5), 60, (0, 0, .1), 2.4, (.55, .76, 1)); W.light("AREA", (-.5, 1.6, .25), 30, (0, 0, 0), .6, (.5, .72, 1)); W.light("AREA", (.3, -.9, 1.3), 9, (0, 0, .03), .6, (.75, .87, 1))
    place("fiber", (-.02, .0, .0), 14, 6, 4, 1.35, 4200, 5200); cam = (.30, -.47, .27); look = (.0, .0, .045); W.camera(cam, look, 28, 7, (.0, -.05, .04)); W.rain(cam, look, .13, 1.7, 3000, 0, .0019, half=(.36, .64), avoid=[((0, 0, 0), (.30, .30, .06))], bright=.05); S.view_settings.exposure = .4


def mouth():   # the dive: down the face, between the falling water, into the lit tunnel
    storm(.5, (-1, .2, .7), 24, .02); W.shift((-W.PX, 0, -W.PZ)); W.tunnel(80, x0=0, dim=5.0); W.fog((26, 26, 14), (8, 0, 3), .012, .5, noise_=(.3, .35, .7), falloff=((2, 0, 2), (9, 11, 7), 1.0), name="mist")
    W.light("AREA", (-1.0, 0, 3.6), 260, (5, 0, 2.0), 1.6, (.72, .86, 1)); W.light("AREA", (9, 5, 7), 90, (5, 0, 2), 1.4, (.6, .78, 1)); place("fiber", (6.4, .16, 2.40), 180 - 5, 14, 9, .4, 1800, 1500); place("radio", (5.0, -.72, 1.95), 180 + 4, 15, -7, .9, 1500, 1200, seed=9)
    cam = (7.9, -.12, 3.02); look = (0, -.05, 2.05); W.camera(cam, look, 21, 5, (6.2, .2, 2.35)); W.rain(cam, look, .6, 9, 4200, .26, .0005, half=(.36, .64), wind=(.3, .1)); S.view_settings.exposure = .35


def radio():   # deep in the concrete, the waves scatter and the first drone hangs there, lost
    W.sky(0, 0); W.tunnel(90, x0=14, dim=.30); W.fog((110, 4.6, 5.0), (-30, 0, 2.5), .012, .5, noise_=(.8, .25, .75)); c = (0, .1, 1.6)
    place("radio", (0, .1, 1.60), 14, -6, 8, .8, 1800, 0); W.rings([kit.MC["tunc"], kit.MC["tunf"]], c, .55, .35, 5.2, es=9)
    for r, a, b in ((.36, .5, .5), (.62, .25, .9)): W.wave(c, r, a, broken=b, es=1.6)
    cam = (1.55, -.42, 1.16); look = (-.55, .09, 1.74); W.camera(cam, look, 24, 2.8, (.1, .1, 1.58)); W.light("AREA", (-1.4, .5, 3.1), 16, (0, 0, 1.6), .5, (.6, .78, 1)); W.light("AREA", (1.4, -1.6, 2.4), 4, c, .5, (.7, .84, 1)); S.view_settings.exposure = .5


def strand():   # the second drone glides past, the glass strand glowing behind it with rain on it
    W.sky(0, 0); W.tunnel(80, x0=3.0, dim=.34); W.fog((90, 4.6, 5.0), (-36, 0, 2.5), .010, .5, noise_=(.8, .25, .75)); d = place("fiber", (-.50, .10, 1.62), 180 + 13, 6, -8, .4, 2600, 0); q = d["root"].matrix_world @ d["exit"]
    pts = W.spline([q, q + V((.12, -.012, -.022)), (-.10, .02, 1.505), (.12, -.045, 1.43), (.30, -.15, 1.375), (.62, -.36, 1.33)], 40); W.strand(pts, .00045, 6, 60); W.light("AREA", (-2.6, .9, 2.9), 60, (-.6, 0, 1.6), .7, (.72, .85, 1)); W.light("AREA", (-2.2, -1.5, 1.6), 20, (-.6, 0, 1.6), .6, (.5, .72, 1)); W.light("AREA", (1.0, .9, 2.4), 9, (-.5, 0, 1.6), .7, (.72, .85, 1))
    cam = (.62, .05, 1.505); look = (-.5, .02, 1.585); W.camera(cam, look, 27, 9, (-.18, .0, 1.5)); S.view_settings.exposure = .5


def glass():   # inside the strand, riding with the light
    W.sky(0, 0); W.glass_core(t=1.0); cam = W.path(8) + V((0, .12, -.20)); W.camera(cam, W.path(24), 15, None); S.view_settings.exposure = .3


def final():   # out of the mist, the storm behind it
    storm(.36, (-1, .10, .78), 24, .022); W.bolt((-330, 60, 620), (-300, 26, 40), 21, .20, 2600); W.bolt((-380, -120, 620), (-340, -70, 60), 15, .12, 1200, 2); z = -34
    d = place("fiber", (0, 0, z), 6, -4, 3, .6, 3200, 3200); W.light("AREA", (-2.0, 1.2, z + 2.2), 210, (0, 0, z), 1.0, (.70, .83, 1)); W.light("AREA", (-1.6, -2.0, z + .6), 100, (0, 0, z), .9, (.5, .72, 1)); W.light("AREA", (1.6, -1.2, z + .7), 9, (0, 0, z), .8, (.7, .84, 1)); W.light("AREA", (1.2, .5, z - 1.4), 5, (0, 0, z), .8, (.4, .66, 1))
    q = d["root"].matrix_world @ d["exit"]; W.strand(W.spline([q, q + V((-.2, .0, -.03)), q + V((-1.2, .25, -.6)), q + V((-3.5, .3, -2.4)), q + V((-8, -.4, -5))], 40), .0006, 14, 30)
    W.fog((14, 16, 5), (-2, 0, z - 2.6), .24, .5, noise_=(.5, .38, .64), falloff=((-1.5, 0, z - 3.0), (4.5, 6, 1.9), 1.0), name="low"); cam = (1.05, .05, z - .28); look = (-.6, 0, z + .24); W.camera(cam, look, 23, 6.3, (.12, 0, z)); W.rain(cam, look, .6, 16, 8000, .19, .00055, half=(.36, .64)); S.view_settings.exposure = .4


def cityshot():   # the same light, under a whole city and out across the sea
    import city as Y; W.sky(.030, .30, (-1, .25, .22), 26, rot=.6, gain=.62); Y.city(); Y.network(); W.bolt((-3000, 640, 1500), (-2800, 520, 0), 9, 5.0, 900); W.bolt((-4200, -500, 1700), (-4000, -380, 0), 19, 4.0, 500, 1)
    cam = (1010, 5, 255); look = (-300, 0, 30); W.camera(cam, look, 25, None, roll=.05); W.rain(cam, look, .8, 14, 3500, .22, .0006, half=(.36, .64)); W.haze(3400, (.052, .072, .100), 1.6); S.view_settings.exposure = .5


NAMES = dict(cityshot=cityshot, reveal=reveal, frozen=frozen, mouth=mouth, radio=radio, strand=strand, glass=glass, final=final)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; out, w, spp = a[0], int(a[1]), int(a[2]); os.makedirs(out, exist_ok=True)
    for n in a[3:]:
        t = time.time(); kit.MC.clear(); kit.reset(w, w * 16 // 9, spp); S = kit.S; S.cycles.volume_step_rate = 1; S.cycles.volume_max_steps = 256; S.cycles.volume_bounces = 1; S.cycles.transparent_max_bounces = 24; S.cycles.max_bounces = 12; S.cycles.transmission_bounces = 10; NAMES[n](); t1 = time.time(); S.render.filepath = os.path.join(out, n + ".png"); bpy.ops.render.render(write_still=True); print("DONE", n, "build %.0fs render %.0fs" % (t1 - t, time.time() - t1), flush=True)
