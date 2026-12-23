"""Reel 5 sound: the client's voiceover over real recorded sound effects (CC0, assets/sfx/CREDITS.md). No music.

python build/audio.py      (from the project root, after build/timing.py and build/generate.py)

A busy city street (stereo) runs under the whole film and an electric car drives under the car shots: both are the
owner's Epidemic Sound recordings in assets/sfx/licensed (not in git). Without them the CC0 street and motor stand in. The signal falls from orbit on a reversed deep swell and hits the glass;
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


def load2(path, af, start=0.0):
    """Stereo, cut to the film's length."""
    cmd = ["ffmpeg", "-loglevel", "error", "-ss", str(start), "-t", str(N / SR + 1), "-i", path, "-ac", "2", "-ar", str(SR),
           "-af", af, "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.check_output(cmd), dtype=np.float32).astype(np.float64).reshape(-1, 2)
    y = np.zeros((N, 2)); y[:min(N, len(x))] = x[:N]
    return y / (np.sqrt(np.mean(y ** 2)) + 1e-9)


def shots(levels, floor=-60, ramp=.10):
    """A gain curve in dB that holds one level per shot and crosses over around each cut."""
    ks = sorted(SH, key=lambda k: SH[k][0]); keys = [(0, levels.get(ks[0], floor))]
    for p, k in zip(ks, ks[1:]):
        keys += [(a(k) - ramp, levels.get(p, floor)), (a(k) + ramp / 2, levels.get(k, floor))]
    return keys


LIC = os.path.join(SFX, "licensed")
CITY, CAR = os.path.join(LIC, "busy_city.mp3"), os.path.join(LIC, "electric_car.mp3")
if not os.path.exists(CITY):
    CITY = os.path.join(SFX, "city.mp3")
if not os.path.exists(CAR):
    CAR = os.path.join(SFX, "motor.mp3")
VOX = -17.0  # the voice's level in this mix, dB RMS: the levels below are set against it

# ---- the city: its first car horn opens the film; full at street level, further away from the air
near = load2(CITY, "highpass=f=90,equalizer=f=250:t=q:w=1:g=-3,equalizer=f=2600:t=q:w=1.2:g=-2")
far = load2(CITY, "highpass=f=90,lowpass=f=1500,equalizer=f=250:t=q:w=1:g=-3")
hi = dict(S1=1, S3=.8, S4=.7, S6=1, S12=1, S13=.5)  # how much of the distant version each shot from above takes
w = np.interp(t, *zip(*shots(hi, 0)))[:, None]
city = far * w + near * (1 - w)
lv = shots(dict(S1=-14, S2=-14, S3=-14, S4=-13, S5=-11, S6=-14, S7=-11, S8=-16, S9=-11, S10=-10, S11=-12, S12=-13, S13=-13))
lv = [(0, -14), (1.2, -16)] + [k for k in lv if k[0] > 1.5 and k[0] < END_T - .5] + [
    (END_T - .4, -13), (END_T + .3, -24), (DUR + 1, -30)]
city = city * db(VOX + env(lv))[:, None]

# ---- the electric car: the road-and-motor body, and the motor's rising whine, which is what a phone speaker can play
body = load2(CAR, "highpass=f=70,lowpass=f=2500,equalizer=f=90:t=q:w=1:g=-6,equalizer=f=700:t=q:w=.8:g=9", 12)
body *= db(VOX + env(shots(dict(S2=-20, S5=-15, S7=-14, S8=-10, S9=-12, S10=-15, S11=-11, S13=-15))))[:, None]
body *= db(np.interp(t, [a("S13") + .3, END_T - .6, END_T], [0, -14, -60]))[:, None]  # it drives off as we rise
whine = np.zeros((N, 2))


def pull(tt, start, length, gain, sp=1.0, pan=0.0, fi=.25, fo=.5):
    """A piece of the recording's pull-away (its first nine seconds), the whine on its own."""
    x = load(CAR, "highpass=f=900,highpass=f=900,lowpass=f=9000")[int(start * SR):int((start + length * sp) * SR)]
    x = np.interp(np.arange(0, len(x) - 1, sp), np.arange(len(x)), x)
    x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9)
    p = min(len(x), int(fi * SR)); q = min(len(x), int(fo * SR))
    x[:p] *= np.linspace(0, 1, p); x[-q:] *= np.linspace(1, 0, q)
    i = int(tt * SR); n = min(len(x), N - i)
    whine[i:i + n] += (x[:n] * db(VOX + gain))[:, None] * np.array([1 - max(0, pan), 1 + min(0, pan)])


pull(a("S5"), 1.6, 2.4, -24)
pull(a("S7"), 1.4, 2.26, -22)
pull(a("S8") - .1, 2.4, 1.6, -19)
pull(a("S9") - .05, 3.6, 1.3, -21, pan=.3)
pull(a("S11") - .1, 2.6, 3.0, -20, pan=-.25)
pull(a("S13"), 1.8, 2.3, -23, fo=1.4)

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
v *= db(np.interp(t, [LN["fall"][0] - .4, LN["fall"][0] - .2], [3, 0]))  # the first two lines were read quieter than the rest
e = np.convolve(np.abs(v), np.ones(int(.12 * SR)) / int(.12 * SR), mode="same")
duck = np.interp(e, [0, .01, .05], [1, .75, .6])
soft = np.interp(e, [0, .01, .05], [1, .85, .72])[:, None]  # the street and the car dip less than the effects
bed = (city + body + whine) * soft
mix = (v * db(4) + (air + bus) * duck * db(-3))[:, None] + bed
if "--stems" in sys.argv:
    for nm, x in (("voice", (v * db(4))[:, None] * np.ones(2)), ("city", city * soft), ("car", (body + whine) * soft),
                  ("fx", ((air + bus) * duck * db(-3))[:, None] * np.ones(2))):
        sf.write(os.path.join(B, f"_stem_{nm}.wav"), x[:int(DUR * SR)].astype(np.float32), SR)
mix = mix[:int(DUR * SR)]
fade = int(.6 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
tmp = os.path.join(B, "_premix.wav")
sf.write(tmp, mix.astype(np.float32), SR)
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
      os.path.relpath(CITY, ROOT), os.path.relpath(CAR, ROOT))
