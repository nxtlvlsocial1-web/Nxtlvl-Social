"""DEPARTURES mix: the voice exactly as generated, no music, Epidemic SFX (downloaded fresh for this video). Flap rattles follow the
board's own flips. Every effect is levelled to SFX_DB (RMS peak), then nudged. Output -14 LUFS, under -1 dBTP -> assets/final_mix.m4a"""
import json, pathlib, subprocess
import numpy as np
P = pathlib.Path(__file__).resolve().parent.parent; DUR = 31.0; SR = 48000; SFX_DB = -30
def load(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(P / f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
def rmspk(a): return 20 * np.log10(np.sqrt(np.convolve(a ** 2, np.ones(2400) / 2400, "same")).max() + 1e-9)
def pan(a, p): return np.stack([a * np.cos((p + 1) * np.pi / 4) * 2 ** .5, a * np.sin((p + 1) * np.pi / 4) * 2 ** .5], 1)
S = {k: load(f"assets/sfx/{k}.mp3") for k in ("flaps", "flick", "ding", "hall", "print", "whoosh", "hit")}; out = np.zeros((int(DUR * SR), 2), np.float32)
def add(a, t, db, p=0., fi=.01, fo=.06):
    a = a * 10 ** ((SFX_DB + db - rmspk(a)) / 20); n = len(a); fi, fo = min(int(fi * SR), n // 2), min(int(fo * SR), n // 2); a[:fi] *= np.linspace(0, 1, fi); a[n - fo:] *= np.linspace(1, 0, fo) ** 1.5; i = int(t * SR); a = pan(a, p)[: len(out) - i]; out[i:i + len(a)] += a
# board rattles: (start, end, level) = when the letters are really flipping
off = .3
for s, e, g in [(.30, 1.12, 1), (1.74, 2.20, -1), (2.26, 3.06, 1), (3.86, 4.66, 1), (5.44, 6.24, 1), (8.42, 9.58, 2), (10.02, 11.24, 1), (12.42, 13.06, 0), (13.48, 14.66, 1), (14.48, 15.04, 0), (15.86, 16.50, 0), (16.84, 18.24, 1), (18.08, 18.64, 0), (19.50, 20.14, 0), (20.72, 21.84, 1), (21.68, 22.24, 0), (22.48, 23.62, 2), (24.18, 25.34, 1), (25.22, 26.34, 1), (26.46, 27.40, 1)]:
    ln = e - s; off = off if off + ln < 12.4 else .4; add(S["flaps"][int(off * SR): int((off + ln) * SR)].copy(), s, g, 0, .02, .09); add(S["flick"].copy(), e - .06, -3); off += ln + .11
for t, g in ((1.06, 3), (2.96, 1), (4.56, 1), (25.24, 2)): add(S["hit"][: int(1.1 * SR)].copy(), t - .02, g, 0, .002, .6)          # a hook gets cancelled
for t, g in ((11.02, 1), (14.92, -1), (18.52, -1), (22.12, -1), (26.22, 0)): add(S["ding"][: int(1.6 * SR)].copy(), t - .12, g, .15, .005, .5)     # boarding
for t, p in ((2.44, -.3), (4.02, .3), (5.72, 0), (12.50, -.3), (15.86, .3), (19.46, -.3), (26.94, 0)): add(S["whoosh"][: int(.62 * SR)].copy(), t, -4, p, .05, .25)     # camera moves
add(S["print"][int(.0 * SR): int(1.42 * SR)].copy(), 27.72, 2, 0, .01, .1)
h = S["hall"][int(40 * SR): int((40 + DUR) * SR)].copy(); add(h, 0, -13, 0, .02, .5)
v = load("assets/vo/vo.wav")[: len(out)]; mix = out.copy(); mix[: len(v)] += v[:, None]
raw = P / "assets/music"; raw.mkdir(exist_ok=True)
def ff(a, args, dst): subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", *args, str(dst)], input=a.astype(np.float32).tobytes(), check=True)
r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=mix.tobytes(), capture_output=True).stderr.decode(); I = float(r[r.rindex("I:") + 2:].split()[0]); g = 10 ** ((-14 - I + .3) / 20)
ff(mix * g, ["-af", "alimiter=limit=0.80:level=false:attack=3:release=60", "-c:a", "aac", "-b:a", "256k"], P / "assets/final_mix.m4a"); ff(out * g, ["-c:a", "pcm_s16le"], raw / "sfx_only.wav")
print("input", I, "sfx rms peak", round(rmspk(out[:, 0] * g), 1), "voice rms peak", round(rmspk(v * g), 1))
