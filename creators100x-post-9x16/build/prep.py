"""POST reel: the loudness envelope of the voice, frame by frame (the lights breathe with it). -> plan/voice.json"""
import json, pathlib, subprocess
import numpy as np
P = pathlib.Path(__file__).resolve().parent.parent
def voice():
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(P / "assets/vo/post_vo.wav"), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    n = int(len(a) / 16000 * 30) + 2; amp, wide = [], []
    for k in range(n):
        s = a[max(0, int(k * 16000 / 30) - 400): int(k * 16000 / 30) + 400]
        if len(s) < 200: amp.append(0); wide.append(.5); continue
        amp.append(float(np.sqrt((s ** 2).mean()))); f = np.abs(np.fft.rfft(s * np.hanning(len(s)), 1024)); q = np.fft.rfftfreq(1024, 1 / 16000)
        wide.append(float((f * q)[q < 4000].sum() / (f[q < 4000].sum() + 1e-6)))
    amp = np.clip(np.array(amp) / np.percentile(amp, 96), 0, 1) ** .8; wide = np.clip((np.array(wide) - 500) / 1300, 0, 1)
    k3 = np.array([.25, .5, .25]); amp, wide = np.convolve(amp, k3, "same"), np.convolve(wide, k3, "same")
    (P / "plan/voice.json").write_text(json.dumps({"amp": [round(float(x), 2) for x in amp], "wide": [round(float(x), 2) for x in wide]}))
voice()
