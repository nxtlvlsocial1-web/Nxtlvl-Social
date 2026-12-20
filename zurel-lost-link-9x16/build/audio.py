"""Reel 3 sound: the client's voiceover over real recorded sound effects (CC0, assets/sfx/CREDITS.md). No music.

python3 build/audio.py      (from the project root, after build/timing.py)

A real small-quadcopter hover recording runs under the picture, louder on the close shots and quieter on the wide ones,
muffled in the flashback; the props spin up for the takeoff and spin down after the landing. A light wind bed sits under
everything and opens up at height. The link drop is a glitch and a dull buzz, the flashback a reversed whoosh, the
plan rows click in, the wait has a soft clock and a ping for each listening ring, the climb swells the motors, the turn
and the chase whoosh, the landing settles with a soft thud, the reconnect chirps, and a soft impact lands the logo.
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
T, SH, DUR = G.T, G.SH, G.DUR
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


def loop(name, af, xf=1.0, skip=1.0):
    """The recording looped end to end with crossfades, as long as the film."""
    src = load(os.path.join(SFX, name + ".mp3"), af)[int(skip * SR):-int(skip * SR)]
    k = int(xf * SR)
    y = np.zeros(N + len(src)); pos = 0
    while pos < N:
        seg = src.copy(); seg[:k] *= np.linspace(0, 1, k); seg[-k:] *= np.linspace(1, 0, k)
        y[pos:pos + len(seg)] += seg
        pos += len(seg) - k
    return y[:N]


def env(keys):
    kt = np.array([k[0] for k in keys])
    return np.interp(t, kt, [k[1] for k in keys]), np.interp(t, kt, [k[2] for k in keys])


# ---- the drone: a real hover recording, bright when close, muffled when far or remembered; (time, level dB, muffle)
dry = loop("hover", "highpass=f=90,lowpass=f=7000")
wet = loop("hover", "highpass=f=60,lowpass=f=700")
rms = np.sqrt(np.mean(dry ** 2)) + 1e-9
dry, wet = dry / rms * .1, wet / rms * .1
a = lambda k: SH[k][0]  # noqa: E731
K = [(0, -8, .05), (a("B") - .02, -8, .05), (a("B"), -24, .85), (a("C") - .02, -24, .85), (a("C"), -9, .1),
     (a("D") - .02, -9, .1), (a("D"), -60, 1), (T["took"] - 2.2, -60, 1), (T["took"] - 1.6, -22, .8), (a("E") - .02, -20, .8),
     (a("E"), -14, .2), (a("E") + 3, -10, .05), (a("F") - .02, -10, .05), (a("F"), -17, .3), (T["climb0"], -15, .25),
     (T["climb0"] + 1.2, -10, .15), (T["climb1"], -12, .2), (a("G") - .02, -13, .25), (a("G"), -9, .05), (a("H") - .02, -9, .05),
     (a("H"), -10, .1), (a("I") - .02, -10, .1), (a("I"), -12, .1), (T["touch"] - .4, -7, 0), (T["touch"], -8, 0),
     (T["touch"] + .35, -60, .6), (a("J") - .02, -60, 1), (a("J"), -22, .7), (a("K") - .02, -22, .7), (a("K"), -60, 1),
     (DUR + 1, -60, 1)]
lv, mf = env(K)
drone = (dry * (1 - mf) + wet * mf * 1.6) * db(lv)

# ---- wind bed: low-passed gusts end to end, opening up at height (F, H) and settling for the end card
wind = np.zeros(N)
g1 = load(os.path.join(SFX, "gust1.mp3"), "highpass=f=60,lowpass=f=1000")
g2 = load(os.path.join(SFX, "gust2.mp3"), "highpass=f=60,lowpass=f=1000")
pos, k = 0, 0
while pos < N:
    seg = (g1, g2)[k % 2].copy()
    f = min(len(seg) // 3, int(1.2 * SR))
    seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    n = min(len(seg), N - pos)
    wind[pos:pos + n] += seg[:n] * .5
    pos += len(seg) - f
    k += 1
wl, _ = env([(0, -17, 0), (a("B"), -26, 0), (a("C"), -17, 0), (a("D"), -30, 0), (a("E"), -18, 0), (a("F"), -16, 0),
             (T["climb1"], -12, 0), (a("G"), -15, 0), (a("H"), -11, 0), (a("I"), -18, 0), (a("J"), -15, 0), (a("K"), -14, 0),
             (G.END_T, -16, 0), (G.END_T + 1.5, -26, 0), (DUR + 1, -26, 0)])
wind *= db(wl)

# ---- the hook: the link drops (a short glitch, a dull double buzz, a falling tone)
brk0 = T["drop"] + .3
place("data", 0.0, -24, length=T["drop"], af="highpass=f=1500", fade_out=.05)         # the link chattering, then gone
place("glitchhit", T["drop"] - .02, -12, length=.5, fade_out=.2)
place("buzz", brk0 - .05, -13, start=1.0, length=.45, af="highpass=f=200", fade_out=.15)
place("buzz", brk0 + .5, -16, start=1.0, length=.4, af="highpass=f=200", fade_out=.15)
place("beepup", brk0 + .05, -14, af="areverse,asetrate=48000*0.7,aresample=48000")
# ---- the screen: no signal, two low blips; the orbit
for k in range(2):
    place("beep2", a("B") + .35 + k * .45, -21, af="asetrate=48000*0.6,aresample=48000")
place("whooshair", a("B") - .12, -16, fade_out=.3)
place("whooshair", a("C") - .12, -15, fade_out=.3)
place("beep1", T["now"] - .25, -20)
# ---- the flashback: a reversed deep whoosh in, the pin, the plan rows click in, it folds into the drone, a whoosh out
place("whooshdeep", a("D") - .55, -8, rev=True, fade_in=.05, fade_out=.08)
place("beep1", a("D") + .3, -18, af="asetrate=48000*1.2,aresample=48000")
place("spinup", T["took"] - 2.6, -12, start=2.0, length=3.2, fade_in=.3, fade_out=.6, af="lowpass=f=2500")
place("swipe", T["told"] - .08, -18)
for i in range(4):
    place("cricket", T["told"] + .25 + i * .22, -16)
place("swipe", T["took"] + .05, -16, rev=True, fade_in=.1)
place("confirm", T["took"] + .5, -17)
place("whooshdeep", a("E") - .4, -12, fade_out=.5)
# ---- step tags
for k in ("s1", "s2", "s3", "s4"):
    place("beep1", T[k] - .08, -18)
# ---- 01 wait: a soft clock, a ping for each listening ring
ticks = load(os.path.join(SFX, "tick.mp3"))
i0, i1 = int(T["wait"] * SR), int((a("F") - .05) * SR)
tk = np.tile(ticks, int((i1 - i0) / len(ticks)) + 2)[:i1 - i0]
tk *= np.interp(np.arange(i1 - i0) / SR, [0, .4, (i1 - i0) / SR - .3, (i1 - i0) / SR], [0, 1, 1, 0])
bus[i0:i1] += tk * db(-2)
tt = T["wait"] + .02
while tt < a("F") - .3:
    place("beep2", tt, -24, af="asetrate=48000*1.25,aresample=48000")
    tt += 1.5
# ---- 02 climb: the motors swell, a rising whir, a confirm when it is above the trees
place("swooshwind", a("F") - .2, -15, fade_out=.4)
place("motor", T["climb0"] - .2, -27, length=T["climb1"] - T["climb0"] + .6, fade_in=1.0, fade_out=.6, af="highpass=f=300")
place("confirm", T["climb1"] + .02, -15)
# ---- 03 return: the turn, then the chase
place("whooshair", a("G") - .12, -15, fade_out=.3)
place("whoosh13", T["yaw0"] + .1, -15, fade_out=.2)
place("beep1", T["yaw1"] - .25, -19)
place("swooshwind", a("H") - .25, -11, fade_out=.6)
place("beep2", T["spot"] - .2, -19)
place("whooshdeep3", T["flies"] - .3, -18, fade_out=.8)
# ---- 04 land: the cut, the descent, a soft settle on the pad, the props spin down
place("whooshair", a("I") - .12, -16, fade_out=.3)
place("impactsoft", T["touch"] - .04, -12, fade_out=1.0, af="lowpass=f=1800")
place("spinup", T["touch"] + .02, -14, start=4.0, length=2.0, rev=True, fade_in=.05, fade_out=.8, af="lowpass=f=3000")
place("confirm", T["touch"] + .1, -16)
# ---- the link comes back
place("swipe", a("J") - .1, -17)
place("data", T["reconnect"] - .05, -20, length=.5, af="highpass=f=1200", fade_out=.15)
place("beepup", T["reconnect"] + .35, -12)
place("confirm", T["pilot"] - .03, -14)
# ---- the landing line and the logo
place("whooshdeep3", a("K") - .3, -14, fade_out=1.0)
place("whooshdeep", G.END_T - .6, -16, fade_out=.8)
place("impactsoft", T["zurel"] - .12, -9, fade_out=1.5)

# ---- voice on top, everything else ducks a little under it
vo = load(os.path.join(ROOT, "voice", "vo.mp3"))
v = np.zeros(N); v[:min(N, len(vo))] = vo[:N]
e = np.convolve(np.abs(v), np.ones(int(.12 * SR)) / int(.12 * SR), mode="same")
duck = np.interp(e, [0, .01, .05], [1, .75, .6])
fx = (drone + wind + bus) * duck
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
