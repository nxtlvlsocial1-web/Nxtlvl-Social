"""CAR mix v5: the Eryn recording exactly as recorded, no music. A car engine whose revs follow the car on screen, and an effect for every event.
All sounds are Epidemic Sound, downloaded for this version. -14 LUFS, under -1 dBTP -> assets/final_mix.m4a (and plan/mix_check.json)"""
import pathlib, subprocess, json
import numpy as np
P = pathlib.Path(__file__).resolve().parent.parent; DUR = 605 / 30; SR = 48000; SFX_DB = -21.5; DUCK = 7.5; N = int(DUR * SR)
def load(f, ss=0, t=None): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), *(["-t", str(t)] if t else []), "-i", str(P / f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def rmspk(a): return 20 * np.log10(np.sqrt(np.convolve(a ** 2, np.ones(2400) / 2400, "same")).max() + 1e-9)
def band(a, lo=0, hi=24000):         # gentle filter
    f = np.fft.rfft(a); fr = np.fft.rfftfreq(len(a), 1 / SR) + 1e-6; g = 1 / np.sqrt(1 + (lo / fr) ** 4) / np.sqrt(1 + (fr / hi) ** 4); return np.fft.irfft(f * g, len(a)).astype(np.float32)
_c = {}
def c(k, a, b):
    if k not in _c: _c[k] = load(f"assets/sfx/{k}.mp3", 0, 45)
    return _c[k][int(a * SR): int(b * SR)]
out = np.zeros((N, 2), np.float32); LOG = []
def add(a, t, db, p=0., fi=.004, fo=.06, what=""):
    a = a.copy() * 10 ** ((SFX_DB + db - rmspk(a)) / 20); n = len(a); fi, fo = min(int(fi * SR), n // 2), min(int(fo * SR), n // 2); a[:fi] *= np.linspace(0, 1, fi); a[n - fo:] *= np.linspace(1, 0, fo) ** 1.5; i = max(0, int(t * SR)); a = np.stack([a * np.cos((p + 1) * np.pi / 4) * 2 ** .5, a * np.sin((p + 1) * np.pi / 4) * 2 ** .5], 1)[: N - i]; out[i:i + len(a)] += a; LOG.append((round(t, 2), what))
def speed(a, r): n = int(len(a) / r); return np.interp(np.arange(n) * r, np.arange(len(a)), a).astype(np.float32)      # r > 1: faster and higher
O = 333 / 30 - 125 / 30      # everything from the second drive on plays this much later than it was rendered (build/timeline.py)
C1, RW, RW1, HARD, RB, RB1, HARD2, TEACH, MUG, SNAP, GROW, C2, C3, C4, UP, DOWN = 1.0, 1.80, 2.167, 2.747, 3.033, 3.2, 3.447, 3.967, 5.667, 10.507, 10.667, 4.95 + O, 7.9 + O, 10.2 + O, 8.62 + O, 9.62 + O

# ---- the car: one steady stretch of a 1979 small car engine, played faster or slower with the car, plus a toy motor on top
E = load("assets/sfx/engine.mp3", 89, 9.5); x = int(.4 * SR); w = np.linspace(0, 1, x); E = np.concatenate([E[x:-x], E[-x:] * np.cos(w * np.pi / 2) + E[:x] * np.sin(w * np.pi / 2)])      # loops
T = np.arange(N) / SR; ip = lambda k: np.interp(T, [q[0] for q in k], [q[1] for q in k]).astype(np.float32); e_ = 1e-4
sh = lambda k: [(t + O, v) for t, v in k]
REV = ip([(0, 1.02), (.45, 1.30), (C1, 1.12), (1.27, 1.35), (RW - e_, 1.50), (RW, 1.5), (RW1 - e_, .95), (RW1, 1.02), (HARD - e_, 1.28), (HARD, 1.5), (RB - e_, 1.6), (RB, 1.4), (RB1 - e_, 1.0), (RB1, 1.12), (HARD2 - e_, 1.28), (HARD2, 1.5), (TEACH - e_, 1.65), (TEACH, .85), (4.67, .92), (5.32, 1.12), (MUG, 1.05), (6.8, .9), (8.8, 1.0), (9.05, 1.4), (9.8, 1.5), (9.82, .9), (GROW, .88), *sh([(4.2, .95), (4.6, 1.12), (4.95, 1.02), (5.3, 1.10), (5.75, 1.5), (6.35, 1.75), (6.8, 1.45), (7.2, 1.45), (7.9, 1.25), (8.2, 1.32), (8.62, 1.95), (8.9, 2.10), (9.62 - e_, 1.70), (9.62, 1.02), (9.95, 1.35), (10.2, 1.22), (10.55, 1.3), (11.2, 1.05), (11.5, 1.18), (12.6, .95), (13.1, .93), (13.4, 1.02)])])
LVL = ip([(0, 1), (C1 - .12, 0), (C1, -6), (C1 + .14, 1), (RW - .01, 1), (RW, -40), (RW1 - .01, -40), (RW1, 0), (HARD - e_, 1), (HARD, 2), (RB - .01, 2), (RB, -40), (RB1 - .01, -40), (RB1, 0), (HARD2 - e_, 1), (HARD2, 2), (TEACH - e_, 2), (TEACH, -9), (4.87, -5), (5.47, 0), (MUG, -6), (6.47, -16), (8.8, -24), (8.95, -5), (9.75, -5), (9.82, -26), (GROW, -14), (11.07, -5), *sh([(4.6, 0), (4.95 - .1, -5), (4.95 + .1, -5), (5.25, 0), (6.3, 3), (6.9, 1), (7.75, 1), (7.9, -7), (8.05, 0), (8.62, 3), (8.8, -3), (9.59, -4), (9.62, 0), (10.1, 1), (10.2, -6), (10.35, 0), (11.1, -2), (11.6, -4), (13.0, -3), (13.4, 1)])])
ph = np.cumsum(REV) % (len(E) - 1); i0 = ph.astype(int); eng = E[i0] + (E[i0 + 1] - E[i0]) * (ph - i0)
eng = band(eng, 170, 5200); eng = np.tanh(eng / np.abs(eng).max() * 2.6); eng = band(eng, 150, 6500).astype(np.float32)
M = c("motor", .5, 7.6); pm = np.cumsum(REV ** 1.1 * 1.25) % (len(M) - 1); toy = band(M[pm.astype(int)], 400, 9000)
car = eng * 10 ** (-20 / 20) / 10 ** (rmspk(eng) / 20) * 10 + toy * 10 ** (-9 / 20) / 10 ** (rmspk(toy) / 20); k = 10 ** (LVL / 20); k = np.convolve(k, np.ones(240) / 240, "same").astype(np.float32); car *= k
car *= 10 ** ((SFX_DB + 3.0) / 20) / 10 ** (rmspk(car) / 20); out += np.stack([car, car], 1)

snip = lambda t, db=0: add(c("snip", .20, .40), t - .07, db, 0, .01, .08, "scissors: cut")
def whip(t): add(c("pass", .75, 2.1), t - 1.33 + .75, 3.5, 0, .03, .3, "object whooshes past")
def birds(a, b, db=-13): add(band(c("birds", 13 + a, 13 + b), 1500), a, db, .3, .05, .05, "kitchen: birds outside")
def gravel(a, b, db, s=2.6): add(speed(c("gravel", s, s + (b - a) * 1.15), 1.15), a, db, 0, .04, .08, "tyres on sand")
# ---- 1. the hook: kitchen, mug, desert
add(c("vroom", 3.52, 4.7), 0, -1, 0, .004, .35, "vroom"); add(c("roll", 1.2, 2.25), 0., -4, 0, .004, .12, "wheels on wood"); birds(0, .97)
whip(C1); snip(C1, 1); add(c("hit", 0, .7), C1, -7, 0, .004, .5, "low hit")
gravel(C1 + .05, RW, -1); add(c("wind", 2.2, 3.0), C1, -7, 0, .08, .15, "desert wind")
# ---- 2. rewind, then the bad cut
add(c("rewind", 2.05, 2.55), RW - .02, 2, 0, .01, .06, "tape rewind"); add(speed(c("vroom", 3.7, 4.6), 2.2)[::-1], RW, -4, 0, .02, .03, "engine backwards")
add(c("pop", .02, .2), RW1 + .01, -2, 0, .002, .03, "timeline pops in"); [add(c("tick", 0, .015), t, -1 - (n % 2) * 2, -.3 + n * .15, .0005, .006, "playhead tick") for n, t in enumerate((2.29, 2.42, 2.55, 2.67))]
add(c("roll", 1.4, 1.98), RW1, -4, 0, .02, .01, "wheels on wood"); birds(RW1, HARD - .01)
add(c("glitch", 0., .42), HARD - .012, 4, what="glitch: visible cut"); add(c("buzz", 0, .35), HARD + .10, -1.5, 0, .004, .06, "wrong answer buzzer"); gravel(HARD + .02, RB, -1, 3.2); add(c("wind", 4.4, 4.64), HARD + .05, -8, 0, .05, .08, "desert wind")
add(speed(c("rewind", 2.05, 2.55), 2.6), RB - .01, 1, 0, .01, .04, "quick rewind"); [add(c("tick", 0, .015), t, -2, 0, .0005, .006, "playhead tick") for t in (3.24, 3.34)]; add(c("roll", 1.4, 1.64), RB1, -4, 0, .02, .01, "wheels on wood")
add(c("glitch", 0., .42), HARD2 - .012, 3, what="glitch: visible cut again"); gravel(HARD2 + .02, TEACH, -1, 3.2); add(c("wind", 4.4, 4.9), HARD2 + .02, -8, 0, .05, .08, "desert wind")
# ---- 3. clip 1: film until the mug covers the camera
add(c("roll", 2.6, 4.4), TEACH, -6, 0, .10, .15, "wheels on wood"); birds(TEACH, 5.47, -12); add(c("pop", .02, .2), 4.03, -3, 0, .002, .03, "Clip 1 badge")
add(c("riser", 1.75, 2.55), MUG - .80, -5, 0, .2, .03, "the mug comes closer"); add(speed(c("pass", .70, 1.9), 1 / 1.5), MUG - (1.33 - .70) * 1.5, 1, 0, .10, .5, "mug covers the camera")
# ---- 4. the two clips, side by side, then put together
add(c("pop", .02, .2), 6.63, 1, -.4, .002, .03, "clip 1 card"); add(c("pop", .02, .2), 7.31, 1, .4, .002, .03, "clip 2 card"); add(c("clink", 3.88, 4.28), 7.47, -3, .4, .003, .2, "mug on clip 2"); add(c("clink", 3.88, 4.28), 7.99, -1, -.4, .003, .2, "mug on clip 1")
add(c("tick", 0, .015), 8.48, 0, 0, .0005, .006, "same mug: marked"); add(band(c("wind", 2.2, 3.1), 300), 8.9, -7, .4, .1, .1, "clip 2: desert"); add(band(c("gravel", 3., 3.85), 400), 8.92, -3, .4, .05, .05, "clip 2: tyres on sand"); add(speed(c("rewind", 2.05, 2.55), 1.35), 9.79, 0, .3, .01, .05, "clip 2 back to its start")
add(c("pass", .95, 1.75), SNAP - .40, 1, 0, .05, .25, "cards slide together"); add(c("click", .06, .33), SNAP - .03, 4, what="snap"); add(c("hit", 0, .6), SNAP, -3, 0, .004, .4, "snap: low hit"); add(c("clink", 3.88, 4.2), SNAP + .01, -1, 0, .003, .15, "snap: mug")
add(c("pop", .02, .2), GROW, -1, 0, .002, .03, "play"); add(speed(c("pass", .9, 1.7), 1.3), GROW + .02, 0, 0, .1, .25, "grows to full screen")
# ---- 5. the joined clip: kitchen, mug, desert in one go
add(c("roll", 2.9, 4.0), GROW + .1, -5, 0, .15, .15, "wheels on wood"); birds(GROW + .1, C2 - .15, -12)
add(c("riser", 1.75, 2.55), C2 - .80, -4, 0, .2, .03, "build-up to the cut"); whip(C2); snip(C2, 1); add(c("ding", 1.78, 2.6), C2 + .10, 0, 0, .003, .4, "looks like one: ding")
add(c("wind", 2.0, 5.0), C2 + .05, -5, 0, .3, .10, "desert wind"); gravel(C2 + .25, C3 - .02, 0, 2.6); add(c("vroom", 3.55, 4.5), 13.25, 0, 0, .05, .4, "vroom")
add(c("hawk", .5, 1.25), 13.57, -2, -.45, .02, .2, "hawk"); add(c("riser", 1.95, 2.55), C3 - .60, -4, 0, .2, .03, "build-up to the cut")
whip(C3); add(c("rock", .55, 1.3), C3 - .36, 0, 0, .05, .2, "rock slides past"); snip(C3, 1)
# ---- 6. moon
add(c("hit", 0, 1.4), C3 + .04, 0, 0, .004, .9, "moon: low boom"); add(c("space", 1.2, 3.55), C3 + .02, -3, 0, .15, .08, "space"); add(c("shimmer", 0, 1.2), C3 + .12, -3, .3, .01, .6, "earth: shimmer")
add(c("rev", .0, .5), UP - .26, -2, 0, .06, .1, "revs up the ramp"); add(c("boing", 0, .23), UP + .01, -2, 0, .002, .08, "take-off"); add(speed(c("pass", .9, 1.7), .8), UP - .1, -4, .1, .12, .4, "take-off whoosh")
add(c("comm", 0, .5), UP + .45, -4, .4, .004, .1, "radio beep")
add(c("land", 0., .30), DOWN - .01, 5, .05, what="landing"); add(c("hit", 0, .35), DOWN, -3, 0, .004, .25, "landing thump"); add(speed(c("spring", 6.2, 6.9), 1.4), DOWN + .04, -3, 0, .01, .2, "suspension"); add(c("pebble", 0, .5), DOWN + .06, -4, -.3, .004, .2, "moon stones"); add(speed(c("squeal", .38, .85), 1.25), DOWN + .10, -5, 0, .02, .12, "tyres grab")
# ---- 7. home: your hand works too, comment CAR
add(c("pass", .75, 2.1), C4 - 1.33 + .75, -1.5, 0, .03, .12, "mug whooshes past"); snip(C4, 0); add(c("roll", 1.6, 3.4), C4 + .05, -5, 0, .10, .5, "wheels on wood"); birds(C4 + .1, DUR, -11)
[add(c("pop", .02, .2), 17.19 + n * .12, 1 - n * .5, -.3 + n * .2, .002, .03, "hand, door, wall, tree") for n in range(4)]
add(c("toaster", .04, .5), 17.52, 1, .3, .003, .1, "toaster pops")
add(c("type", 0, .98), 17.64, -3, -.15, .003, .1, "typing the comment"); add(c("pop", .02, .2), 17.98, -1, 0, .002, .03, "CAR pops in"); add(speed(c("horn", 0, .55), 1.5), 19.79, -2, 0, .003, .04, "beep beep")
add(c("roll", 1.0, 1.95), DUR - .95, -5, 0, .45, .004, "wheels on wood")

d = np.zeros(N)      # everything steps back while the voice speaks
for a, b in [(q["s"] + .04, q["e"] - .02) for q in json.loads((P / "plan/phrases.json").read_text())]: d = np.maximum(d, np.clip(np.minimum((T - a) / .10, (b - T) / .10) + 1, 0, 1))
out *= (10 ** (-DUCK * d / 20))[:, None].astype(np.float32)
q = int(.004 * SR); out[:q] *= np.linspace(0, 1, q)[:, None]; out[-q:] *= np.linspace(1, 0, q)[:, None]      # no click where the reel loops
v = load("assets/vo/vo.wav")[:N]; mix = out.copy(); mix[: len(v)] += v[:, None]
def ff(a, args, dst): subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", *args, str(dst)], input=a.astype(np.float32).tobytes(), check=True)
r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=mix.tobytes(), capture_output=True).stderr.decode(); I = float(r[r.rindex("I:") + 2:].split()[0]); g = 10 ** ((-14 - I + .3) / 20)
ff(mix * g, ["-af", "alimiter=limit=0.80:level=false:attack=3:release=60", "-c:a", "aac", "-b:a", "256k"], P / "assets/final_mix.m4a")
# checks: how far each spoken word sits above the effects (300 Hz - 5 kHz, what a phone plays), and how loud the effects are between the words
db = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9); vb, sb = band(np.pad(v, (0, N - len(v))) * g, 300, 5000), band(out.mean(1) * g, 300, 5000)
print("gain", round(20 * np.log10(g), 1)); print("words", " ".join(f"{q['w']}{db(vb[int(q['s']*SR):int(q['e']*SR)]) - db(sb[int(q['s']*SR):int(q['e']*SR)]):+.0f}" for q in json.loads((P / "plan/heard.json").read_text())))
print("gaps", [(a, b, round(db(sb[int(a * SR):int(b * SR)]), 1)) for a, b in ((3.82, 3.97), (6.5, 6.58), (9.41, 9.46), (10.95, 11.9), (13.62, 13.78), (16.12, 16.32), (19.8, 20.15))]); cb = band(car * g, 300, 5000); print("car alone, gaps", [round(db(cb[int(a * SR):int(b * SR)]), 1) for a, b in ((0, .1), (10.95, 11.9), (16.12, 16.32))]); print("voice", round(rmspk(vb), 1), "| events", len(LOG))
