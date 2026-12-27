"""CAR mix: the voice exactly as generated, no music, eight Epidemic sounds downloaded fresh for this video. -14 LUFS, under -1 dBTP -> assets/final_mix.m4a"""
import pathlib, subprocess
import numpy as np
P = pathlib.Path(__file__).resolve().parent.parent; DUR = 13.4; SR = 48000; SFX_DB = -27
def load(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(P / f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def rmspk(a): return 20 * np.log10(np.sqrt(np.convolve(a ** 2, np.ones(2400) / 2400, "same")).max() + 1e-9)
S = {k: load(f"assets/sfx/{k}.mp3") for k in ("roll", "pass", "rewind", "glitch", "wind", "space", "land", "click")}; out = np.zeros((int(DUR * SR), 2), np.float32)
def add(a, t, db, p=0., fi=.004, fo=.06):
    a = a.copy() * 10 ** ((SFX_DB + db - rmspk(a)) / 20); n = len(a); fi, fo = min(int(fi * SR), n // 2), min(int(fo * SR), n // 2); a[:fi] *= np.linspace(0, 1, fi); a[n - fo:] *= np.linspace(1, 0, fo) ** 1.5; i = max(0, int(t * SR)); a = np.stack([a * np.cos((p + 1) * np.pi / 4) * 2 ** .5, a * np.sin((p + 1) * np.pi / 4) * 2 ** .5], 1)[: len(out) - i]; out[i:i + len(a)] += a
c = lambda k, a, b: S[k][int(a * SR): int(b * SR)]
def slow(a, r): n = int(len(a) * r); return np.interp(np.arange(n) / r, np.arange(len(a)), a).astype(np.float32)
C1, RW, RW1, HARD, TEACH, C2, C3, C4 = .83, 1.62, 2.0, 2.58, 3.1, 4.95, 7.9, 10.2
P_ = 1.33                                                        # the pass-by sound is loudest here
add(c("roll", 1.2, 2.1), 0., 0, 0, .004, .12)                    # frame one: already rolling
add(c("pass", .75, 2.1), C1 - P_ + .75, 4, 0, .03, .3)           # past the mug
add(c("wind", 2.2, 3.1), C1, -4, 0, .08, .15)
add(c("rewind", 2.05, 2.55), RW - .02, 1, 0, .01, .06)
add(c("roll", 1.4, 1.98), RW1, 0, 0, .02, .01)
add(c("glitch", 0., .42), HARD - .012, 5)                         # the visible cut
add(c("wind", 4.4, 4.95), HARD + .05, -5, 0, .05, .12)
add(c("roll", 2.6, 4.4), TEACH, -3, 0, .10, .15)                 # slow drive up to the mug
add(slow(c("pass", .70, 1.9), 1.5), C2 - (P_ - .70) * 1.5, 2, 0, .10, .5)
add(c("click", .06, .33), C2 - .04, 4)                           # cut, behind the mug
add(c("wind", 2.0, 5.0), C2 + .05, -2, 0, .3, .10)
add(c("roll", 4.0, 5.0), 6.55, -3, .15, .2, .2)
add(c("pass", .75, 2.1), C3 - P_ + .75, 4, 0, .03, .3)           # past the rock
add(c("space", 1.2, 3.55), C3 + .02, -1, 0, .15, .08)
add(slow(c("pass", .9, 1.7), 1.25), 8.52, -7, .1, .12, .4)       # up it goes
add(c("land", 0., .30), 9.61, 4, .1)                             # and down
add(c("pass", .75, 2.1), C4 - P_ + .75, 4, 0, .03, .3)           # past the mug, home
add(c("roll", 1.6, 3.4), C4 + .05, -3, 0, .10, .5)
add(c("roll", 1.0, 2.0), 12.42, -3, 0, .45, .004)                # rolls straight into frame one
i, d = np.arange(len(out)) / SR, np.zeros(len(out))      # sounds step back under the voice after the pop
for a, b in ((.10, 1.40), (1.78, 2.50), (3.25, 4.10), (4.55, 5.72), (6.05, 7.18), (8.25, 9.08), (10.22, 11.12), (11.65, 13.12)): d = np.maximum(d, np.clip(np.minimum((i - a) / .12, (b - i) / .12) + 1, 0, 1))
out *= (10 ** (-6 * d / 20))[:, None].astype(np.float32)
v = load("assets/vo/vo.wav")[: len(out)]; mix = out.copy(); mix[: len(v)] += v[:, None]
def ff(a, args, dst): subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", *args, str(dst)], input=a.astype(np.float32).tobytes(), check=True)
r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=mix.tobytes(), capture_output=True).stderr.decode(); I = float(r[r.rindex("I:") + 2:].split()[0]); g = 10 ** ((-14 - I + .3) / 20)
ff(mix * g, ["-af", "alimiter=limit=0.80:level=false:attack=3:release=60", "-c:a", "aac", "-b:a", "256k"], P / "assets/final_mix.m4a")
print("input", I, "sfx rms peak", round(rmspk(out[:, 0] * g), 1), "voice rms peak", round(rmspk(v * g), 1))
