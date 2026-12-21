"""Reel 4 sound: the client's voiceover over real recorded sound effects (CC0, assets/sfx/CREDITS.md). No music.

python3 build/audio.py      (from the project root, after build/timing.py and build/generate.py)

A soft radar ping sounds on every pulse the picture fires. Under it, a data chatter stands for the echoes: it grows as
the echoes pile up and drops a step each time a filter throws a layer away, gone after the third "Gone." Each "Gone."
lands on a glitch hit and a soft impact; the lock on the aircraft chirps and confirms. Air whooshes mark the big cuts,
a low wind bed sits under the diorama, and a soft impact lands the logo.
Writes assets/audio/mix.wav at -14 LUFS, true peak under -1.5 dBTP.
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
T, SH, DUR, END_T = G.T, G.SH, G.DUR, G.END_T
PULSES = G.TRK["pulses"]
N = int(DUR * SR) + SR
t = np.arange(N) / SR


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
    return y[:N]


def env(keys):
    kt = np.array([k[0] for k in keys])
    return np.interp(t, kt, [k[1] for k in keys])


a = lambda k: SH[k][0]  # noqa: E731

# ---- wind bed under the diorama: low-passed gusts end to end, settling for the end card
wind = np.zeros(N)
g1 = load(os.path.join(SFX, "gust1.mp3"), "highpass=f=50,lowpass=f=800")
g2 = load(os.path.join(SFX, "gust2.mp3"), "highpass=f=50,lowpass=f=800")
pos, k = 0, 0
while pos < N:
    seg = (g1, g2)[k % 2].copy()
    f = min(len(seg) // 3, int(1.2 * SR))
    seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    n = min(len(seg), N - pos)
    wind[pos:pos + n] += seg[:n] * .5
    pos += len(seg) - f
    k += 1
wind *= db(env([(0, -24), (a("E"), -20), (a("F"), -24), (a("K1"), -18), (a("K2"), -24), (END_T, -26), (END_T + 1.5, -34),
                 (DUR + 1, -34)]))

# ---- the echoes: a data chatter that piles up and steps down with each filter (follows the on-screen count)
chat = loop("data", "highpass=f=900,lowpass=f=9000")
chat /= np.sqrt(np.mean(chat ** 2)) + 1e-9
ce = env([(0, -60), (T["echo"], -60), (T["echo"] + .4, -36), (T["thou"], -30), (T["thou"] + 1.4, -25), (T["kg"] - .02, -25),
          (T["kg"] + .05, -33), (T["kw"] - .02, -33), (T["kw"] + .05, -41), (T["ks"] - .02, -41), (T["ks"] + .08, -70),
          (DUR + 1, -70)])
chat = chat * .1 * db(ce)

# ---- a soft ping on every pulse (quieter when they come fast), a click when the first echo comes back
for i, tp in enumerate(PULSES):
    gap = min(PULSES[i + 1] - tp if i + 1 < len(PULSES) else 1.0, tp - PULSES[i - 1] if i else 1.0)
    g = -20 if gap > .55 else -27
    if tp > T["ks"]:
        g -= 3
    place("beep2", tp - .01, g, length=.35, fade_out=.15, af="asetrate=48000*1.35,aresample=48000,highpass=f=400")
place("cricket", T["echo"] + .35, -17)

# ---- the opening: a reversed deep swell into the first frame's question, the cuts
place("whooshdeep", 0.0, -14, start=0.0, fade_out=.8)
place("beep1", 0.05, -20)
for k, g in (("B", -16), ("D", -15), ("H", -14), ("I", -17), ("J", -16), ("L2", -15), ("M1", -14), ("N", -16)):
    place("whooshair", a(k) - .12, g, fade_out=.3)
place("swooshwind", a("E") - .2, -16, fade_out=.4)
place("swipe", a("K1") - .1, -18)
place("swooshwind", a("M3") - .2, -16, fade_out=.4)
place("whooshdeep3", a("O") - .3, -15, fade_out=1.0)

# ---- "So it starts throwing them away." and the three filters: Gone. Gone. Gone.
place("swipe", T["throw"] + .3, -16, rev=True, fade_in=.1)
for k in ("kg", "kw", "ks"):
    place("glitchhit", T[k] - .03, -10, length=.55, fade_out=.2)
    place("impactsoft", T[k] - .02, -11, fade_out=1.0, af="lowpass=f=2500")
    place("buzz", T[k] + .02, -20, start=1.0, length=.3, af="highpass=f=200", fade_out=.12)

# ---- what is left: fast, solid, there every time; the lock
for k in ("fast", "solid", "there", "every"):
    place("beep1", T[k] - .02, -21, af="asetrate=48000*1.1,aresample=48000")
place("impactsoft", T["target"] - .03, -10, fade_out=1.2)
place("beepup", T["lock"] - .02, -12)
place("confirm", T["lock"] + .3, -13)

# ---- the close and the logo
place("whooshdeep", END_T - .55, -15, fade_out=.8)
place("impactsoft", END_T + .02, -9, fade_out=1.5)

# ---- voice on top, everything else ducks a little under it
vo = load(os.path.join(ROOT, "voice", "vo.mp3"))
v = np.zeros(N); v[:min(N, len(vo))] = vo[:N]
e = np.convolve(np.abs(v), np.ones(int(.12 * SR)) / int(.12 * SR), mode="same")
duck = np.interp(e, [0, .01, .05], [1, .75, .6])
fx = (wind + chat + bus) * duck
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
print(out, re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1], "LUFS, peak", re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1], "dBTP")
