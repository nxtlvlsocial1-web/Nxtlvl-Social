"""The ZUREL reel's sound: the client's voiceover over real recorded sound effects (CC0, assets/sfx/CREDITS.md). No music.

python3 build/audio.py      (from the project root, after build/timing.py)

A real drone hover runs under the whole film; it dips and is low-passed in the slow-motion and macro shots and swells on
the hook and the end. Whooshes sit on the cuts, short beeps on chapter headers and data beats, a spin-up on "double its
speed", a data sweep on the signal pulses and a soft impact on the logo. Writes assets/audio/mix.wav at -14 LUFS,
true peak under -1.5 dBTP.
"""
import json
import os
import re
import subprocess

import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, "build")
SFX = os.path.join(ROOT, "assets", "sfx")
SR = 48000
CU = json.load(open(os.path.join(B, "cues.json")))
WORDS, LN, DUR = CU["words"], CU["lines"], CU["end"]
N = int(DUR * SR) + SR


def Ls(k):
    return LN[k][0]


def wd(k, txt):
    for w in WORDS:
        if w["line"] == k and re.sub(r"[^a-z0-9]", "", w["w"].lower()).startswith(txt):
            return w["s"]
    raise SystemExit(f"no word {txt!r} in {k}")


def load(path, af=None):
    cmd = ["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR)]
    if af:
        cmd += ["-af", af]
    cmd += ["-f", "f32le", "-"]
    return np.frombuffer(subprocess.check_output(cmd), dtype=np.float32).astype(np.float64)


def db(x):
    return 10 ** (x / 20)


bus = np.zeros(N)


def place(name, t, gain_db=0.0, start=0.0, length=None, fade_in=0.0, fade_out=0.05, af=None):
    x = load(os.path.join(SFX, name + ".mp3"), af)
    x = x[int(start * SR):]
    if length:
        x = x[:int(length * SR)]
    x = x.copy()
    if fade_in > 0:
        k = int(fade_in * SR); x[:k] *= np.linspace(0, 1, k)
    if fade_out > 0:
        k = min(len(x), int(fade_out * SR)); x[-k:] *= np.linspace(1, 0, k)
    i0 = int(t * SR)
    if i0 < 0:
        x = x[-i0:]; i0 = 0
    n = min(len(x), N - i0)
    bus[i0:i0 + n] += x[:n] * db(gain_db)


# ---- times (the same beats as build/js/e_shots.js)
T = dict(
    s1=Ls("nowings") - .15, wings=wd("nowings", "wings") - .1, rudder=wd("nowings", "rudder") - .12,
    flaps=wd("nowings", "flaps") - .12, props=wd("nowings", "propellers"),
    s2=Ls("push") - .25, pushes=wd("push", "pushes"), double=wd("double", "double"), thrust=wd("double", "thrust"),
    s4=Ls("hover") - .35, hovers=wd("hover", "hovers") - .1,
    s5=Ls("twist") - .3, twists=wd("twist", "twists"), cw=wd("cancel", "clockwise"), ccw=wd("cancel", "counter"),
    cancel=wd("cancel", "cancel"), s7=Ls("tilt") - .3, tilts=wd("tilt", "tilts") - .05,
    s8=Ls("back") - .25, dips=wd("back", "dips") - .08, push2=wd("back", "pushes"),
    s9=Ls("turn") - .3, speeds=wd("turn", "speeds"), slows=wd("turn", "slows"), rotates=wd("turn", "rotates"),
    s10=Ls("brain") - .3, ctrl=wd("brain", "controller"), s11=Ls("gyro") - .2, gyro=wd("gyro", "gyroscope"),
    wobble=wd("gyro", "wobble"), thousands=wd("gyro", "thousands"), corrects=wd("gyro", "corrects"), motors=wd("gyro", "motors"),
    s12=Ls("four") - .3, one=wd("four", "one"), s13=Ls("zurel") - .35, zurel=wd("zurel", "zurel"),
)

# ---- the hover bed: looped real DJI hover, a dry and a low-passed copy blended by shot
dry = load(os.path.join(SFX, "hover.mp3"), "highpass=f=70")
wet = load(os.path.join(SFX, "hover.mp3"), "highpass=f=60,lowpass=f=700")


def loop(x):
    xf = SR  # 1 s crossfade
    out = x.copy()
    while len(out) < N:
        a = out[-xf:] * np.linspace(1, 0, xf) + x[:xf] * np.linspace(0, 1, xf)
        out = np.concatenate([out[:-xf], a, x[xf:]])
    return out[:N]


dry, wet = loop(dry), loop(wet)
t = np.arange(N) / SR
# keys: (time, level dB, low-pass mix 0..1)
# slow-motion windows (the same as SLOMO in e_shots.js): the bed drops and goes muffled, then opens up as time snaps back
K = [(0, -13, .85), (1.0, -12, .8), (1.9, -6, 0), (T["s1"] - .2, -6, 0), (T["s1"] + .3, -16, .9), (T["s2"] + .3, -14, .8), (T["double"], -14, .8),
     (T["double"] + .8, -10, .4), (T["s4"] + .2, -9, .1), (T["s5"] - .1, -9, .1), (T["s5"] + .4, -20, .6),
     (T["cw"], -18, .5), (T["ccw"] + .6, -11, .2), (T["s7"], -10, .1), (T["s8"] + .8, -10, .1), (T["s8"] + 1.25, -16, .8), (T["dips"] + .7, -16, .75), (T["dips"] + 1.25, -9, 0),
     (T["s9"] + .3, -10, .1), (T["s10"] + .2, -18, .85),
     (T["s12"] - .2, -18, .85), (T["s12"] + .55, -15, .8), (T["s13"] - .35, -15, .75), (T["s13"], -10, .2), (T["s13"] + 2.5, -30, .9), (DUR, -60, 1)]
kt = np.array([k[0] for k in K]); lv = np.interp(t, kt, [k[1] for k in K]); lp = np.interp(t, kt, [k[2] for k in K])
bed = (dry * (1 - lp) + wet * lp) * db(lv)
bed *= db(14)   # the bed sits under the voice but stays audible in the pauses

# ---- wind on the hook
place("gust1", -.55, -2, fade_out=.8)
place("gust2", 1.4, 2, length=2.6, fade_in=.2, fade_out=.6)

# ---- whooshes on the cuts (peak on the cut)
cuts = [("whooshair", T["s1"], -9), ("whooshdeep", T["s2"] - .6, -12), ("swipe", T["s4"], -10), ("whooshdeep", T["s5"] - .6, -12),
        ("whooshdeep", T["s7"] - .6, -12), ("whoosh13", T["s8"] - .1, -14), ("whooshdeep", T["s9"] - .6, -12),
        ("whooshdeep", T["s10"] - .6, -11), ("swooshwind", T["s12"] - .05, -10), ("whooshdeep3", T["s13"] - 2.6, -14)]
for n, tt, g in cuts:
    place(n, tt - .05, g, fade_out=.3)
# the S1 macro moves between the ghosts
for tt in (T["rudder"] - .05, T["flaps"] - .05, T["props"] - .1):
    place("whooshair", tt - .05, -15)

# ---- slow-motion ramps: a spin-up as the hook snaps to real speed, a deep drop into each later slow-motion window
place("spinup", .75, -15, start=.4, length=1.6, fade_in=.3, fade_out=.5)
place("whooshdeep", T["s8"] + .65, -16, fade_out=.6)
place("whooshdeep", T["s12"] - .05 + .1, -18, fade_out=.6)

# ---- chapter headers and data beats
for tt in (T["s2"], T["s5"], T["s7"], T["s9"], T["s10"]):
    place("beep1", tt + .02, -16)
for tt in (T["wings"], T["rudder"], T["flaps"]):
    place("glitchhit", tt, -20, fade_out=.15)
for i in range(4):
    place("beep2", T["props"] - .5 + i * .14, -22)
place("spinup", T["double"] - .25, -5, start=.15, length=2.9, fade_out=.8)
place("beepup", T["thrust"] - .1, -18)
place("confirm", T["hovers"], -10)
place("motor", T["s5"] + .1, -23, start=2, length=T["cw"] - T["s5"], fade_in=.6, fade_out=.5)
place("beep", T["cw"], -18); place("beep", T["ccw"], -18)
place("confirm", T["cancel"], -11)
place("whooshdeep3", T["push2"] - 1.3, -20, fade_out=1)
place("beep2", T["speeds"], -20); place("beep2", T["slows"], -20)
place("swooshwind", T["rotates"] - .05, -16)
place("cricket", T["ctrl"] - .1, -14)
place("beep1", T["gyro"], -16)
place("gust2", T["wobble"] - .25, -4, length=1.2, fade_in=.1, fade_out=.5)
place("data", T["thousands"] - .4, -14, fade_out=.3)
place("buzz", T["thousands"] + .9, -4, start=1, length=T["s12"] - T["thousands"] - .6, fade_in=.6, fade_out=.8, af="highpass=f=300")
for i in range(4):
    place("beep", T["motors"] - .3 + i * .08, -22)
place("impactsoft", T["one"] - .05, -16, fade_out=1)
place("impact", T["zurel"] - .3, -9, fade_out=1.5)

# ---- voice on top, everything else ducks a little under it
vo = load(os.path.join(ROOT, "voice", "vo_elevenlabs.mp3"))
v = np.zeros(N); v[:min(N, len(vo))] = vo[:N]
env = np.convolve(np.abs(v), np.ones(int(.12 * SR)) / int(.12 * SR), mode="same")
duck = np.interp(env, [0, .01, .05], [1, .75, .6])
fx = (bed + bus) * duck
mix = v * db(4) + fx * db(-3)
mix = mix[:int(DUR * SR)]
fade = int(.6 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
tmp = os.path.join(B, "_premix.wav")
sf.write(tmp, np.stack([mix, mix], 1).astype(np.float32), SR)
out = os.path.join(ROOT, "assets", "audio", "mix.wav")
# two-pass loudness to -14 LUFS, true peak -1.5 dBTP
m = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-af", af, "-ar", "48000", out], check=True)
os.remove(tmp)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print(out, re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1], "LUFS, peak", re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1], "dBTP")
