"""Cut the chosen takes onto the beats -> assets/audio/vo.wav, and print when each word is said. python build/voice_cut.py VOICEDIR PROJECT"""
import sys, json, subprocess, numpy as np, soundfile as sf
V, P = sys.argv[1:3]; SR = 48000; T = json.load(open(V + "/takes.json")); out = np.zeros(28 * SR)
CUES = [  # take, from, to (s in the take), where it starts in the ad
    ("a1_1", .14, 1.11, .05), ("a2_3", .14, .73, 1.24), ("a2_3", .98, 1.58, 1.94), ("a2_3", 1.74, 2.19, 2.64),
    ("b1_3", .12, .91, 3.55), ("b2_1", .34, 1.88, 4.85), ("c1_3", .36, 1.41, 7.85), ("c1_3", 1.60, 4.02, 9.12),
    ("c2_3", .17, .83, 13.62), ("c2_3", 1.27, 2.73, 14.55),
    ("d1_0", .14, .52, 16.54), ("d1_0", .93, 1.41, 17.54), ("d1_0", 1.86, 2.17, 18.54), ("d1_0", 2.42, 2.98, 19.52),
    ("d2_2", .11, 1.46, 20.62), ("e1_0", .15, 1.08, 24.78), ("e1_0", 1.35, 2.22, 25.95)]
for k, a, b, at in CUES:
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{V}/{k}.wav", "-af", "aresample=48000:resampler=swr:filter_size=64", "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
    i, j = max(0, int((a - .04) * SR)), min(len(x), int((b + .09) * SR)); y = x[i:j].copy()
    f, g = int(.02 * SR), int(.07 * SR); y[:f] *= np.linspace(0, 1, f); y[-g:] *= np.linspace(1, 0, g) ** 1.5
    act = np.abs(y) > .015; y *= 10 ** (-20 / 20) / np.sqrt((y[act] ** 2).mean())     # every piece equally loud
    s = int((at - (a - i / SR)) * SR); y = y[max(0, -s):]; s = max(0, s); out[s:s + len(y)] += y
    ws = [w for w in T[k]["words"] if a - .15 <= (w[1] + w[2]) / 2 <= b + .1]
    print(f"{at:6.2f}-{at + b - a:5.2f}", k, " ".join(f"{w[0]}@{max(at, at + w[1] - a):.2f}" for w in ws))
sf.write("/dev/shm/vo_raw.wav", out, SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/dev/shm/vo_raw.wav", "-af", "highpass=f=75,equalizer=f=260:t=q:w=1.1:g=-1.5,equalizer=f=3600:t=q:w=1:g=2.5,acompressor=threshold=-22dB:ratio=3:attack=6:release=90:makeup=2,alimiter=limit=0.8:level=0", "-c:a", "pcm_s16le", P + "/assets/audio/vo.wav"], check=True)
