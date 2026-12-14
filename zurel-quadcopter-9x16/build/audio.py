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


# ---- times (the same beats as build/js/e_shots.js, v3 scenario)
T = dict(
    s1=Ls("under") - .25, one=wd("hook", "one"), weld=wd("hook", "weld"), under=wd("under", "under"), inw=wd("under", "in"),
    s2p=Ls("how") - .25, spin=wd("how", "drone") - .35,
    s2=Ls("req1") - .25, lift=wd("req1", "climb"), pushes=wd("push", "push"), double=wd("double", "double"), thrust=wd("double", "thrust"),
    s5=Ls("req2") - .3, twists=wd("req2", "steady"), cw=wd("cancel", "clockwise"), ccw=wd("cancel", "counter"),
    cancel=wd("twist", "cancel"), s7=Ls("req3") - .3, tilts=wd("tilt", "tilts") - .05,
    s8=Ls("back") - .25, dips=wd("back", "dips") - .08, carries=wd("back", "carries"),
    s9=Ls("turn") - .3, speeds=wd("turn", "speed"), slows=wd("turn", "diagonal"), rotates=wd("turn", "turns"), face=wd("turn", "face"),
    s10=Ls("req4") - .3, gust=wd("req4", "gust"), s11=wd("gyro", "feels") - .15, corrects=wd("gyro", "corrects"),
    thousands=wd("gyro", "thousands"), motors=wd("gyro", "motors"),
    vf=Ls("holds") - .3, shot=wd("holds", "shot"), sharp=wd("holds", "sharp"),
    s12=Ls("four") - .3, four=wd("four", "four"), onew=wd("four", "one"),
    s13=Ls("zurel") - .35, zurel=wd("zurel", "zurel"),
)
T["gyro"] = T["s11"] + .3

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
K = [(0, -60, 1), (T["spin"] - .2, -60, 1), (T["spin"] + .4, -22, .9), (T["s2"] - .5, -14, .7), (T["s2"] - .1, -8, .1),
     (T["s2"] + .3, -14, .8), (T["double"], -14, .8), (T["double"] + .8, -10, .4), (T["s5"] - .1, -9, .1), (T["s5"] + .4, -20, .6),
     (T["cw"], -18, .5), (T["ccw"] + .6, -11, .2), (T["s7"], -10, .1), (T["s8"] + .8, -10, .1), (T["s8"] + 1.25, -16, .8),
     (T["dips"] + .7, -16, .75), (T["dips"] + 1.25, -9, 0), (T["s9"] + .3, -10, .1), (T["gust"] - .45, -10, .1),
     (T["gust"] - .1, -15, .8), (T["gust"] + 1.1, -15, .75), (T["gust"] + 1.7, -8, 0), (T["s11"], -9, .1), (T["s11"] + .3, -18, .85),
     (T["vf"] - .1, -18, .85), (T["vf"] + .2, -15, .9), (T["s12"] - .2, -15, .9), (T["s12"] + .55, -15, .8), (T["s13"] - .35, -15, .75), (T["s13"], -10, .2),
     (T["s13"] + 2.5, -30, .9), (DUR, -60, 1)]
kt = np.array([k[0] for k in K]); lv = np.interp(t, kt, [k[1] for k in K]); lp = np.interp(t, kt, [k[2] for k in K])
bed = (dry * (1 - lp) + wet * lp) * db(lv)
bed *= db(14)   # the bed sits under the voice but stays audible in the pauses

# ---- the hook: wet steel after the storm, wind under the bridge (the drone is still off on its pad)
place("drips", 0, -6, start=2, length=T["s2p"] + .6, fade_in=.05, fade_out=1.2)
for k, tt in enumerate([.35, 1.15, 2.4, 3.3, 5.6, 6.7]):
    place("drop", tt, -20 - (k % 3) * 3, fade_out=.2)
place("gust1", -.55, -6, fade_out=.8)
place("gust2", T["s1"] - .3, -1, length=2.8, fade_in=.3, fade_out=.9)
for tt in (T["one"], T["under"], T["inw"]):           # the brief lines type in
    place("beep2", tt - .06, -24)
place("beepup", T["weld"] + .3, -19)                  # the target locks
# ---- whooshes on the cuts (peak on the cut)
cuts = [("whooshair", T["s1"], -12), ("whooshair", T["s2p"], -12), ("whooshdeep", T["s2"] - .6, -12), ("whooshdeep", T["s5"] - .6, -12),
        ("whooshdeep", T["s7"] - .6, -12), ("whoosh13", T["s8"] - .1, -14), ("whooshdeep", T["s9"] - .6, -12),
        ("whooshdeep", T["s10"] - .6, -11), ("whooshair", T["s11"], -13), ("swipe", T["vf"], -18), ("swooshwind", T["s12"] - .05, -10),
        ("whooshdeep3", T["s13"] - 2.6, -14)]
for n, tt, g in cuts:
    place(n, tt - .05, g, fade_out=.3)
# ---- the mission plan rows, then the slow-motion spin-up on the pad
for i in range(4):
    place("beep2", Ls("how") + .07 + i * .1, -23)
place("spinup", T["spin"] - .1, -9, start=.2, length=T["s2"] - T["spin"] + .3, fade_in=.15, fade_out=.4, af="asetrate=48000*0.8,aresample=48000")
place("whooshdeep", T["s8"] + .65, -16, fade_out=.6)
place("whooshdeep", T["s12"] + .05, -18, fade_out=.6)
# ---- step headers and data beats
for tt in (T["s2"], T["s5"], T["s7"], T["s10"]):
    place("beep1", tt + .02, -16)
place("spinup", T["double"] - .25, -5, start=.15, length=2.9, fade_out=.8)
place("beepup", T["thrust"] - .1, -18)
place("motor", T["s5"] + .1, -23, start=2, length=T["cw"] - T["s5"], fade_in=.6, fade_out=.5)
place("beep", T["cw"], -18); place("beep", T["ccw"], -18)
place("confirm", T["cancel"], -11)
place("whooshdeep3", T["carries"] - 1.3, -20, fade_out=1)
place("beep2", T["speeds"], -20); place("beep2", T["slows"], -20)
place("swooshwind", T["rotates"] - .05, -16)
place("beepup", T["rotates"] + 1.1, -19)              # heading 090, on target
# the gust: a long wind build, the hit, then the controller pulling it back
place("gust2", T["gust"] - .9, 1, length=2.6, fade_in=.4, fade_out=.9)
place("gust1", T["gust"] - .35, -1, fade_out=1.2)
place("impactsoft", T["gust"] - .02, -12, fade_out=1)
place("beepup", T["gust"] + 1.45, -20)
place("cricket", T["s11"] + .1, -14)
place("beep1", T["gyro"], -16)
place("data", T["corrects"] - .3, -14, fade_out=.3)
place("buzz", T["thousands"] + .5, -4, start=1, length=T["vf"] - T["thousands"] - .3, fade_in=.6, fade_out=.8, af="highpass=f=300")
for i in range(4):
    place("beep", T["motors"] - .3 + i * .08, -22)
# ---- the photo: focus scan, the shutter on "sharp", the capture tone
place("data", T["shot"] - .1, -24, length=.9, fade_out=.3, af="highpass=f=900")
place("shutter", T["sharp"] - .03, -6)
place("confirm", T["sharp"] + .2, -15)
# ---- the mission plan ticks off over the hero
for i in range(4):
    place("beep2", T["four"] + .05 + i * .2, -19)
place("impactsoft", T["onew"] - .05, -16, fade_out=1)
place("impact", T["zurel"] - .3, -9, fade_out=1.5)

# ---- voice on top, everything else ducks a little under it
vo = load(os.path.join(ROOT, "voice", "vo_v3_elevenlabs.mp3"))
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
