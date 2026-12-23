"""Reel 5 sound: the client's voiceover over real recorded sound effects (CC0, assets/sfx/CREDITS.md). No music.

python build/audio.py      (from the project root, after build/timing.py and build/generate.py)

A low city air bed (and a real street recording, city.mp3, when one is in assets/sfx) sits under the whole film, with
the car's electric whir under the car shots. The signal falls from orbit on a reversed deep swell and hits the glass;
each tower bounce clicks and the delay readout chirps with it. "Wrong street" and "wrong turn" land on glitch hits.
"Stops trusting the sky" cuts the GPS with a buzz; wheel ticks, the turn and the camera matches each get their own small
sound, and "together, they hold" lands on a confirm and a soft impact. Air whooshes mark the cuts; a soft impact lands
the logo. Writes assets/audio/mix.wav at -14 LUFS, true peak under -1.5 dBTP.
"""
import json
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "build")
SFX = os.path.join(ROOT, "assets", "sfx")
sys.path.insert(0, B)
import generate as G  # noqa: E402  (the beat times the picture uses)

SR = 48000
T, SH, DUR, END_T, LN = G.T, G.SH, G.DUR, G.END_T, G.LN
N = int(DUR * SR) + SR
t = np.arange(N) / SR


def has(name):
    return os.path.exists(os.path.join(SFX, name + ".mp3"))


def load(path, af=None):
    cmd = ["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR)]
    if af:
        cmd += ["-af", af]
    cmd += ["-f", "f32le", "-"]
    return np.frombuffer(subprocess.check_output(cmd), dtype=np.float32).astype(np.float64)


def db(x):
    return 10 ** (x / 20)


bus = np.zeros(N)


def place(name, tt, gain_db=0.0, start=0.0, length=None, fade_in=0.0, fade_out=0.05, af=None, rev=False, out=None):
    x = load(os.path.join(SFX, name + ".mp3"), af)
    x = x[int(start * SR):]
    if length:
        x = x[:int(length * SR)]
    x = x.copy()
    if rev:
        x = x[::-1].copy()
    if fade_in > 0:
        k = min(len(x), int(fade_in * SR)); x[:k] *= np.linspace(0, 1, k)
    if fade_out > 0:
        k = min(len(x), int(fade_out * SR)); x[-k:] *= np.linspace(1, 0, k)
    i0 = int(tt * SR)
    if i0 < 0:
        x = x[-i0:]; i0 = 0
    n = min(len(x), N - i0)
    (bus if out is None else out)[i0:i0 + n] += x[:n] * db(gain_db)


def loop(name, af, xf=0.6, skip=0.2):
    """The recording looped end to end with crossfades, as long as the film."""
    src = load(os.path.join(SFX, name + ".mp3"), af)
    src = src[int(skip * SR):len(src) - int(skip * SR)]
    k = min(int(xf * SR), len(src) // 3)
    y = np.zeros(N + len(src)); pos = 0
    while pos < N:
        seg = src.copy(); seg[:k] *= np.linspace(0, 1, k); seg[-k:] *= np.linspace(1, 0, k)
        y[pos:pos + len(seg)] += seg
        pos += len(seg) - k
    return y[:N] / (np.sqrt(np.mean(y[:N] ** 2)) + 1e-9)


def env(keys):
    return np.interp(t, [k[0] for k in keys], [k[1] for k in keys])


a = lambda k: SH[k][0]  # noqa: E731

# ---- the city: low air under everything, a real street recording when there is one, quieter up high
air = loop("gust1", "highpass=f=40,lowpass=f=700", xf=1.2) * .06
air *= db(env([(0, -20), (a("S2"), -24), (a("S4"), -20), (a("S6"), -16), (a("S7"), -24), (a("S13"), -18), (END_T, -22),
                (END_T + 1.5, -34), (DUR + 1, -34)]))
city = np.zeros(N)
if has("city"):
    city = loop("city", "highpass=f=70,lowpass=f=9000", xf=1.5) * .19
    # close on the street for the car shots, distant from the air
    city *= db(env([(0, -26), (a("S2"), -20), (a("S3"), -22), (a("S4"), -21), (a("S6"), -28), (a("S7"), -19),
                    (a("S11"), -21), (a("S12"), -28), (a("S13"), -24), (END_T, -30), (END_T + 1, -40), (DUR + 1, -40)]))

# ---- the car's electric whir when the camera is on it
whir = loop("motor", "highpass=f=60,lowpass=f=1800,asetrate=48000*0.8,aresample=48000", xf=1.0) * .06
whir *= db(env([(0, -60), (a("S2") - .05, -60), (a("S2"), -24), (a("S2") + 1.6, -30), (a("S3"), -60),
                (a("S7"), -60), (a("S7") + .05, -23), (a("S8"), -20), (a("S9"), -26), (a("S10"), -22), (a("S11"), -24),
                (a("S12"), -60), (DUR + 1, -60)]))

# ---- the opening and the cuts
place("whooshdeep", 0.0, -14, fade_out=.8)
place("beep1", 0.04, -22)
for k, g in (("S2", -17), ("S3", -16), ("S5", -17), ("S7", -16), ("S8", -18), ("S9", -18), ("S10", -17), ("S11", -18)):
    place("whooshair", a(k) - .12, g, fade_out=.3)
place("swooshwind", a("S4") - .2, -15, fade_out=.4)
place("swooshwind", a("S6") - .2, -15, fade_out=.4)
place("swooshwind", a("S12") - .2, -16, fade_out=.4)
place("whooshdeep3", a("S13") - .3, -16, fade_out=1.0)

# ---- "GPS lies." and the receiver callout
place("glitchhit", T["lies"] + .22, -15, length=.45, fade_out=.2)
place("beepup", a("S2") + .15, -19)

# ---- the signal falls from orbit and hits the glass, then bounces tower to tower
H = T["hits"]
place("whooshdeep", H[0] - 1.6, -15, rev=True, fade_in=.2, length=1.7, fade_out=.05)
place("impactsoft", H[0] - .02, -12, fade_out=1.0, af="highpass=f=300")
place("cricket", H[0], -15)
for i, h in enumerate(H[1:4]):
    place("cricket", h - .01, -16 - i, af=f"asetrate=48000*{1.0 + .12 * i:.2f},aresample=48000")
    place("beep2", h + .02, -24, length=.3, fade_out=.12, af="asetrate=48000*1.3,aresample=48000,highpass=f=400")
    place("whoosh13", h - .2, -22, fade_out=.2)
place("buzz", H[4] - .02, -19, start=1.0, length=.4, af="highpass=f=200", fade_out=.15)
for k in (0, .16):
    place("beep1", T["itslate"] + k, -19, af="asetrate=48000*0.85,aresample=48000")

# ---- wrong street, wrong turn
for k in ("wstreet", "wturn"):
    place("glitchhit", LN[k][0] - .03, -10, length=.55, fade_out=.2)
    place("impactsoft", LN[k][0] - .02, -12, fade_out=1.0, af="lowpass=f=2500")
    place("buzz", LN[k][0] + .02, -21, start=1.0, length=.3, af="highpass=f=200", fade_out=.12)

# ---- the car stops trusting the sky
place("buzz", T["sky"] - .03, -14, start=.4, length=.6, af="highpass=f=150", fade_out=.25)
place("swipe", T["sky"] + .18, -16)
place("impactsoft", T["sky"] - .02, -13, fade_out=1.0)

# ---- wheels, turn, cameras: each sensor gets its own small sound
place("tick", T["wheels"] - .02, -16, length=1.5, fade_out=.4, af="highpass=f=800")
for k in ("wheels", "turn", "matches"):
    place("beep1", T[k] - .02, -21, af="asetrate=48000*1.1,aresample=48000")
place("data", T["matches"] + .1, -26, length=1.6, fade_in=.1, fade_out=.4, af="highpass=f=900")
for i in range(6):
    place("cricket", T["matches"] + .2 + i * .17, -25 - i % 2 * 2, af="asetrate=48000*1.4,aresample=48000")

# ---- each drifts on its own; together they hold
place("data", T["drift"], -24, length=1.3, fade_in=.3, fade_out=.3, af="highpass=f=500,asetrate=48000*0.9,aresample=48000")
place("confirm", T["holdw"] - .02, -13)
place("impactsoft", T["together"] - .02, -11, fade_out=1.2)

# ---- the dot stops jumping, street by street
place("beepup", a("S12") + .15, -18)
for k in (0.0, 0.9, 1.8):
    place("beep2", a("S12") + .8 + k, -27, length=.25, fade_out=.1)

# ---- the close and the logo
place("whooshdeep", END_T - .55, -15, fade_out=.8)
place("impactsoft", END_T + .02, -9, fade_out=1.5)

# ---- voice on top, everything else ducks a little under it
vo = load(os.path.join(ROOT, "voice", "vo.mp3"))
v = np.zeros(N); v[:min(N, len(vo))] = vo[:N]
e = np.convolve(np.abs(v), np.ones(int(.12 * SR)) / int(.12 * SR), mode="same")
duck = np.interp(e, [0, .01, .05], [1, .75, .6])
fx = (air + city + whir + bus) * duck
mix = v * db(4) + fx * db(-3)
mix = mix[:int(DUR * SR)]
fade = int(.6 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
tmp = os.path.join(B, "_premix.wav")
sf.write(tmp, np.stack([mix, mix], 1).astype(np.float32), SR)
out = os.path.join(ROOT, "assets", "audio", "mix.wav")
m = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-af", af, "-ar", "48000", out], check=True)
os.remove(tmp)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print(out, re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1], "LUFS, peak", re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1], "dBTP",
      "city bed" if has("city") else "no city bed yet")
