"""CAR reel voice v5: the owner's ElevenLabs recording (Eryn), exactly as recorded: no speed, pitch, tone or level changes inside it, one volume for the whole file.
Only the silences between the lines are longer or shorter, so each line meets its picture; line 2 comes first (the wrong way, then the right way). -> assets/vo/vo.wav, plan/phrases.json"""
import json, pathlib, subprocess, numpy as np
P = pathlib.Path(__file__).resolve().parent.parent; SR = 48000
y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(P / "assets/vo/eryn_v5.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
# (line, heard from, heard to, second it starts at, text)
CUT = [("b", 2.267, 4.077, 0.0, "No, not like this!"), ("a", 0.0, 1.99, 1.95, "Make two clips look like one!"), ("c", 4.518, 7.052, 3.98, "Film clip one until the mug covers the camera."),
       ("d", 7.403, 10.229, 6.58, "Then start clip two behind that same mug."), ("e", 10.574, 12.04, 9.46, "Now put them together"), ("f", 12.262, 13.932, 11.95, "and it looks like one shot!"),
       ("g", 14.198, 16.516, 13.78, "Do it again, and you're on the moon!"), ("h", 16.922, 18.108, 16.35, "Even your hand works."), ("i", 18.455, 20.68, 17.56, "Comment car, and I'll send you the full list!")]
o = np.zeros(int(605 / 30 * SR), np.float32); ph = []
for l, s, e, at, tx in CUT:
    pre = min(.06, s, at); a = y[int((s - pre) * SR):int((e + .08) * SR)].copy(); n = int(.02 * SR); m = int(.05 * SR); a[-m:] *= np.linspace(1, 0, m)
    if s: a[:n] *= np.linspace(0, 1, n)
    i = int((at - pre) * SR); a = a[:len(o) - i]; o[i:i + len(a)] += a; ph.append({"line": l, "text": tx, "s": at, "e": round(at + e - s, 3)})
for a, b in zip(ph, ph[1:]): assert b["s"] >= a["e"], b
o *= 10 ** (7 / 20); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_f32le", str(P / "assets/vo/vo.wav")], input=o.tobytes(), check=True)
(P / "plan/phrases.json").write_text(json.dumps(ph, indent=0))
for p in ph: print(p["s"], p["e"], p["text"])
