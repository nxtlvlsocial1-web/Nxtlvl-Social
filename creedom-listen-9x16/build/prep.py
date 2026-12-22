"""LISTEN reel assets: real app cards cropped from the owner's HDR recording (tone-mapped to the app's true colours),
and the lip-sync / voice-ribbon envelope measured from the voiceover. -> assets/img/app_*.png, plan/voice.json"""
import json, pathlib, subprocess, sys
import numpy as np
P = pathlib.Path(__file__).resolve().parent.parent
VF = ("zscale=tin=smpte2084:pin=bt2020:min=bt2020nc:rin=tv:t=linear:npl=101:p=bt709,format=gbrpf32le,tonemap=clip,"
      "zscale=t=iec61966-2-1:p=bt709:m=gbr:r=full,format=rgb24")
CROPS = {"prompt": (7, 96, 1428, 1176, 360), "up0": (5, 50, 1846, 1220, 470), "up1": (7, 50, 1846, 1220, 470), "score": (250, 50, 640, 1220, 540),
         "row_hook": (257, 100, 640, 1130, 224), "row_prev": (257, 100, 938, 1130, 224), "row_second": (257, 100, 1236, 1130, 224), "fix": (257, 178, 1518, 1036, 242)}
def crops():
    ps = [subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(P / "assets/rec/rec1.mp4"), "-frames:v", "1", "-vf", f"{VF},crop={w}:{h}:{x}:{y}", str(P / f"assets/img/app_{n}.png")])
          for n, (t, x, y, w, h) in CROPS.items()]
    [p.wait() for p in ps]
def voice():
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(P / "assets/vo/listen_vo.wav"), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    n = int(len(a) / 16000 * 30) + 2; amp, wide = [], []
    for k in range(n):
        s = a[max(0, int(k * 16000 / 30) - 400): int(k * 16000 / 30) + 400]
        if len(s) < 200: amp.append(0); wide.append(.5); continue
        amp.append(float(np.sqrt((s ** 2).mean()))); f = np.abs(np.fft.rfft(s * np.hanning(len(s)), 1024)); q = np.fft.rfftfreq(1024, 1 / 16000)
        wide.append(float((f * q)[q < 4000].sum() / (f[q < 4000].sum() + 1e-6)))
    amp = np.clip(np.array(amp) / np.percentile(amp, 96), 0, 1) ** .8; wide = np.clip((np.array(wide) - 500) / 1300, 0, 1)
    k3 = np.array([.25, .5, .25]); amp, wide = np.convolve(amp, k3, "same"), np.convolve(wide, k3, "same")
    (P / "plan/voice.json").write_text(json.dumps({"amp": [round(float(x), 2) for x in amp], "wide": [round(float(x), 2) for x in wide]}))
if "voice" not in sys.argv: crops()
voice()
