"""TOAST mix: the voice exactly as generated, no music, six Epidemic sounds downloaded fresh for this video. -14 LUFS, under -1 dBTP -> assets/final_mix.m4a"""
import pathlib, subprocess
import numpy as np
P = pathlib.Path(__file__).resolve().parent.parent; DUR = 7.6; SR = 48000; SFX_DB = -27
def load(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(P / f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def rmspk(a): return 20 * np.log10(np.sqrt(np.convolve(a ** 2, np.ones(2400) / 2400, "same")).max() + 1e-9)
S = {k: load(f"assets/sfx/{k}.mp3") for k in ("pop", "down", "tick", "rewind", "snip", "whoosh")}; out = np.zeros((int(DUR * SR), 2), np.float32)
def add(a, t, db, p=0., fi=.004, fo=.06):
    a = a.copy() * 10 ** ((SFX_DB + db - rmspk(a)) / 20); n = len(a); fi, fo = min(int(fi * SR), n // 2), min(int(fo * SR), n // 2); a[:fi] *= np.linspace(0, 1, fi); a[n - fo:] *= np.linspace(1, 0, fo) ** 1.5; i = max(0, int(t * SR)); a = np.stack([a * np.cos((p + 1) * np.pi / 4) * 2 ** .5, a * np.sin((p + 1) * np.pi / 4) * 2 ** .5], 1)[: len(out) - i]; out[i:i + len(a)] += a
c = lambda k, a, b: S[k][int(a * SR): int(b * SR)]
add(c("pop", .12, .60), 0., 4)                                  # frame one: the toast is already leaving
add(c("whoosh", .5, 1.9), .06, -7, 0, .2, .6)
add(c("rewind", .12, .62), 1.46, 1, 0, .01, .12)                # sucked back in
add(c("down", .10, .60), 1.80, 3, .15)                          # lever clunks down
add(c("tick", 4.50, 5.94), 1.92, -1, 0, .02, .02)               # the wait
add(c("snip", .30, .62), 3.24, 5)                               # cut
add(c("pop", .10, .80), 3.62, 8)                                # pop
add(c("whoosh", .7, 3.2), 3.70, -3, 0, .05, 1.2)
def slow(a, r): n = int(len(a) * r); return np.interp(np.arange(n) / r, np.arange(len(a)), a).astype(np.float32)
add(slow(c("whoosh", .5, 1.9), 1.35), 5.62, -7, -.25, .45, .8)  # slices turn over in slow motion
add(slow(c("whoosh", .3, 1.5), 1.15), 6.55, -4, .1, .7, .03)     # and drop back, running into the loop
i, d = np.arange(len(out)) / SR, np.zeros(len(out))      # sounds step back under the voice after the pop
for a, b in ((4.30, 5.45), (5.76, 7.38)): d = np.maximum(d, np.clip(np.minimum((i - a) / .12, (b - i) / .12) + 1, 0, 1))
out *= (10 ** (-6 * d / 20))[:, None].astype(np.float32)
v = load("assets/vo/vo.wav")[: len(out)]; mix = out.copy(); mix[: len(v)] += v[:, None]
def ff(a, args, dst): subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", *args, str(dst)], input=a.astype(np.float32).tobytes(), check=True)
r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=mix.tobytes(), capture_output=True).stderr.decode(); I = float(r[r.rindex("I:") + 2:].split()[0]); g = 10 ** ((-14 - I + .3) / 20)
ff(mix * g, ["-af", "alimiter=limit=0.80:level=false:attack=3:release=60", "-c:a", "aac", "-b:a", "256k"], P / "assets/final_mix.m4a")
print("input", I, "sfx rms peak", round(rmspk(out[:, 0] * g), 1), "voice rms peak", round(rmspk(v * g), 1))
