"""CAR reel voice v4: lays the lines of the continuous takes (vo_takes.py) on the picture -> assets/vo/vo.wav, plan/phrases.json.
Speed and pitch stay exactly as spoken. The level is ridden only lightly: v3 evened it out so hard that it sounded flat."""
import json, pathlib, subprocess, numpy as np, soundfile as sf
P = pathlib.Path(__file__).resolve().parent.parent; SR = 24000
T = {k: sf.read(P / f"assets/vo/take_{k}.wav", dtype="float32")[0] for k in (1, 2, 3)}
# (line, take, from, to, second it starts at, text)
CUT = [("a", 1, 0.00, 1.78, 0.04, "Make two clips look like one."),
       ("b", 2, 1.45, 2.78, 1.76, "No, not like this!"),
       ("c", 1, 3.09, 5.61, 3.16, "Film clip one until the mug covers the camera."),
       ("d", 2, 5.44, 7.80, 6.02, "Then start clip two behind that same mug."),
       ("e", 3, 8.19, 9.46, 8.4, "Now put them together"),
       ("f", 3, 9.58, 11.24, 10.7, "and it looks like one shot!"),
       ("g", 3, 11.38, 13.74, 12.86, "Do it again, and you're on the moon!"),
       ("h", 1, 12.30, 13.52, 15.8, "Even your hand works."),
       ("i", 2, 13.30, 15.36, 17.02, "Comment car, and I'll send you the full list!")]
def level(a, share=.4, up=5, down=2.5):
    w = int(.12 * SR); env = 10 * np.log10(np.convolve(a ** 2, np.hanning(w) / np.hanning(w).sum(), "same") + 1e-10)
    top = np.percentile(env[env > env.max() - 25], 75); on = env > env.max() - 24; i = np.arange(len(a))
    g = np.interp(i, i[on], np.clip((top - env) * share, -down, up)[on]); k = int(.1 * SR)
    g = np.convolve(np.pad(g, k, "edge"), np.hanning(k) / np.hanning(k).sum(), "same")[k:-k]
    return a * 10 ** (g / 20), top
y = np.zeros(int(569 / 30 * SR), np.float32); ph = []
for l, k, s, e, at, tx in CUT:
    a = T[k][int(s * SR):int(e * SR)].copy(); q = np.sqrt(np.convolve(a ** 2, np.ones(240) / 240, 'same')); nz = np.where(q > q.max() * .025)[0]; a = a[max(nz[0] - 480, 0):nz[-1] + 1200]
    a, top = level(a); a = a * 10 ** ((-20 - top) / 20 * .85)
    n = int(.012 * SR); a[:n] *= np.linspace(0, 1, n); m = int(.05 * SR); a[-m:] *= np.linspace(1, 0, m) ** 1.5
    i = int(at * SR); a = a[:len(y) - i]; assert not ph or at >= ph[-1]["e"] - .02, l; y[i:i + len(a)] += a
    ph.append({"line": l, "text": tx, "s": round(at, 3), "e": round(at + len(a) / SR, 3)})
sf.write(P / "assets/vo/raw.wav", y / max(1, np.abs(y).max() / .9), SR); (P / "plan/phrases.json").write_text(json.dumps(ph, indent=0))
F = "highpass=f=75,equalizer=f=220:t=q:w=1:g=1,treble=g=1:f=7000,acompressor=threshold=-18dB:ratio=1.8:attack=12:release=140"
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(P / "assets/vo/raw.wav"), "-af", F + ",ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
g = -16 - float(r.split("I:")[-1].split("LUFS")[0])
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(P / "assets/vo/raw.wav"), "-af", F + f",volume={g}dB,alimiter=limit=.8:level=0", "-ar", "48000", "-ac", "1", str(P / "assets/vo/vo.wav")], check=True)
for p in ph: print(p["s"], p["e"], p["text"])
