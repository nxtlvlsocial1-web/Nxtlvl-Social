"""Reel 2 sound: the client's voiceover over real recorded sound effects (CC0, assets/sfx/CREDITS.md). No music.

python3 build/audio.py      (from the project root, after build/timing.py)

A distant propeller aircraft (a real flyover recording, its natural swell flattened, then re-shaped here) runs while the
aircraft is in view; it goes muffled and drops while the aircraft is in the cloud and opens up again when it comes back
out. A light wind bed sits under everything. Sighting pings land on every sighting the display draws, a tape-style
rewind on "Rewind", whooshes on the cuts, a clock ticks while the display shows the old position, a confirm tone when
the live dot returns and a soft impact on the logo. Writes assets/audio/mix.wav at -14 LUFS, true peak under -1.5 dBTP.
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
WORDS, LN, DUR = G.WORDS, G.LN, G.CU["end"]
N = int(DUR * SR) + SR
T = G.T


def load(path, af=None):
    cmd = ["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR)]
    if af:
        cmd += ["-af", af]
    cmd += ["-f", "f32le", "-"]
    return np.frombuffer(subprocess.check_output(cmd), dtype=np.float32).astype(np.float64)


def db(x):
    return 10 ** (x / 20)


bus = np.zeros(N)


def place(name, t, gain_db=0.0, start=0.0, length=None, fade_in=0.0, fade_out=0.05, af=None, rev=False):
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
    i0 = int(t * SR)
    if i0 < 0:
        x = x[-i0:]; i0 = 0
    n = min(len(x), N - i0)
    bus[i0:i0 + n] += x[:n] * db(gain_db)


# ---- sighting times (the same as S_PRE / S_POST in build/js/f_shots.js)
lerp = lambda a, b, k: a + (b - a) * k  # noqa: E731
S_PRE = [T["s0"]] + [lerp(T["s1"], T["s5"], i / 4) for i in range(5)] + [T["s5"] + (T["s5"] - T["s1"]) / 4 + .05, T["s7"]]
S_POST = [T["newS"], T["ret"], T["old"], T["pointed"] + .3]
IN_CLOUD = T["s7"] + .35          # the aircraft is fully inside the cloud
OUT = T["there"] - .25            # it breaks out the far side

t = np.arange(N) / SR

# ---- the aircraft: a real flyover, its own swell divided out so the levels below are the only shape
src = 10.0                         # film time 0 = 10 s into the recording (the quiet lead-in skipped)
dry = load(os.path.join(SFX, "prop.mp3"), "highpass=f=110,lowpass=f=3200")
wet = load(os.path.join(SFX, "prop.mp3"), "highpass=f=80,lowpass=f=420")
win = int(1.5 * SR)


def flat(x):
    env = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, mode="same")) + 1e-4
    y = x / env * .1
    y = y[int(src * SR):][:N]
    return np.pad(y, (0, N - len(y)))


dry, wet = flat(dry), flat(wet)
# keys: (time, level dB, muffle 0..1)
K = [(0, -14, .85), (T["isnt"] - .1, -14, .85), (T["isnt"], -20, .9), (T["rew"], -24, .9), (T["rew"] + .9, -60, 1),
     (T["pov"] - .4, -60, 1), (T["pov"], -20, .25), (T["s0"], -15, .15), (T["more"], -13, .1), (IN_CLOUD - .6, -11, .05),
     (IN_CLOUD + .6, -18, .9), (T["stop"], -20, .95), (T["wst"], -21, .95), (T["wst"] + .1, -16, .55),       # outside: muffled but nearer
     (T["every"] - .1, -16, .55), (T["every"], -22, .95), (OUT - .5, -20, .9), (OUT + .3, -8, 0), (T["newS"] + 1.2, -10, .05),
     (T["land"], -13, .1), (T["land"] + .3, -15, .3), (T["zurel"] - .5, -18, .5), (T["zurel"] + 1.5, -60, 1), (DUR + 1, -60, 1)]
kt = np.array([k[0] for k in K]); lv = np.interp(t, kt, [k[1] for k in K]); lp = np.interp(t, kt, [k[2] for k in K])
# the close outside shots put the camera next to the aircraft: the engine comes up and opens out (same cuts as f_shots.js)
CLOSE = [(T["isnt"] - .05, T["isnt"] + .7, 9, .55), (T["rew"], T["watch"] - .05, 7, .3), (T["inst0"] - .15, T["notgo"] - .15, 8, 0),
         (T["more"], T["moving"] - .15, 8, 0), (T["s7"] - 1.3, T["stop"] - .1, 9, 0), (T["doesnt"] - .2, T["every"], 8, .6),
         (T["there"] - .45, T["newS"] - .1, 9, .1)]
cb, cm = np.zeros(N), np.zeros(N)
for a0, b0, g, mf in CLOSE:
    w = np.clip(np.minimum((t - a0) / .06, (b0 - t) / .06), 0, 1)
    cb = np.maximum(cb, w * g); cm = cm * (1 - w) + w * mf
lp = lp * (1 - (cb > 0)) + np.minimum(lp, cm) * (cb > 0)
lv = lv + cb
if True:  # the cloud chase: muffle grows as the aircraft is swallowed
    k = np.clip((t - (T["s7"] + .2)) / 1.2, 0, 1) * ((t >= T["s7"] - 1.3) & (t < T["stop"] - .1))
    lp = np.maximum(lp, k * .85)
plane = (dry * (1 - lp) + wet * lp * 1.8) * db(lv)

# ---- wind bed: low-passed gusts, end to end
wind = np.zeros(N)
g1 = load(os.path.join(SFX, "gust1.mp3"), "highpass=f=60,lowpass=f=900")
g2 = load(os.path.join(SFX, "gust2.mp3"), "highpass=f=60,lowpass=f=900")
pos, k = 0, 0
while pos < N:
    g = (g1, g2)[k % 2]
    seg = g.copy()
    f = min(len(seg) // 3, int(1.2 * SR))
    seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    n = min(len(seg), N - pos)
    wind[pos:pos + n] += seg[:n] * .5
    pos += len(seg) - f
    k += 1
wind *= db(-16)
wind *= np.interp(t, [0, T["zurel"], T["zurel"] + 2, DUR + 1], [1, 1, .55, .55])

# ---- the hook: the display holds the old dot, a clock ticks, the line "It isn't" lands with a glitch
place("tick", 0, -4, length=T["isnt"] + .2, fade_out=.3)
place("beep2", T["here"] - .05, -16)
place("glitchhit", T["isnt"] - .03, -8)
place("whooshair", T["isnt"] - .25, -13, fade_out=.3)
# ---- rewind: a reversed deep whoosh with a fast data scrub, then the cut back to the start
place("whooshdeep", T["rew"] - .1, -6, rev=True, fade_in=.05, fade_out=.1)
place("data", T["rew"] + .05, -12, af="asetrate=48000*1.5,aresample=48000", fade_out=.2)
place("data", T["rew"] + .55, -14, af="asetrate=48000*1.8,aresample=48000,areverse", fade_out=.2)
place("glitchhit", T["rew"] + 1.15, -12)
place("swipe", T["watch"] - .08, -14)
# ---- cuts
for nm, tt, g in [("whooshair", T["pov"], -14), ("whooshair", T["inst0"] - .15, -15), ("swipe", T["notgo"] - .15, -17),
                  ("whooshdeep", T["more"] - .25, -15), ("swipe", T["moving"] - .15, -17), ("whooshair", T["s7"] - 1.3, -14),
                  ("swipe", T["stop"] - .1, -17), ("whooshdeep3", T["wst"] - .35, -14), ("whooshair", T["doesnt"] - .2, -15),
                  ("whooshair", T["every"], -15), ("whooshdeep", T["there"] - .7, -13), ("swipe", T["newS"] - .1, -17),
                  ("swooshwind", T["land"] - .25, -12), ("whooshair", T["land"] + 2.1, -16)]:
    place(nm, tt - .05, g, fade_out=.3)
# ---- chapter headers
for tt in (T["pov"] + .1, G.Ls("more") - .2, G.Ls("cloud") - .2, G.Ls("back") - .2):
    place("beep1", tt + .02, -19)
# ---- sightings: a ping each; the first one louder, the post-cloud ones brighter
for i, tt in enumerate(S_PRE):
    place("beep2" if i else "beepup", tt - .02, -13 if i == 0 else -18)
place("data", T["more"] + .3, -24, length=.9, af="highpass=f=900", fade_out=.3)          # the track draws in
# ---- the cloud: the updates stop (a dull double buzz), the trail greys (a falling tone)
place("buzz", T["stop"] - .05, -14, start=1.0, length=.5, af="highpass=f=200", fade_out=.15)
place("buzz", T["stop"] + .55, -16, start=1.0, length=.5, af="highpass=f=200", fade_out=.15)
place("beepup", T["grey"], -16, af="areverse,asetrate=48000*0.75,aresample=48000")
place("beep1", T["last"] - .03, -16, af="asetrate=48000*0.8,aresample=48000")
# ---- the clock: ticks while the screen shows an old position, louder towards the end of the wait
ticks = load(os.path.join(SFX, "tick.mp3"))
a, z = int(T["last"] * SR), int((T["newS"] - .1) * SR)
tk = np.tile(ticks, int((z - a) / len(ticks)) + 2)[:z - a]
tk *= np.interp(np.arange(z - a) / SR, [0, 1, (z - a) / SR - .4, (z - a) / SR], [0, 1, 1.6, 0])
bus[a:z] += tk * db(4)
# ---- back in view: the drone opens up, a new sighting, the live dot returns
place("whooshdeep", OUT - 1.2, -14, fade_out=.6)
place("confirm", T["newS"] - .02, -10)
for tt in S_POST[1:]:
    place("beep2", tt - .02, -17, af="asetrate=48000*1.12,aresample=48000")
place("beep", T["old"] - .05, -20)
# ---- landing line and the logo
place("whooshdeep3", T["zurel"] - 2.2, -16, fade_out=1)
place("impactsoft", G.wd("zurel", "zurel") - .12, -9, fade_out=1.5)

# ---- voice on top, everything else ducks a little under it
vo = load(os.path.join(ROOT, "voice", "vo.mp3"))
v = np.zeros(N); v[:min(N, len(vo))] = vo[:N]
env = np.convolve(np.abs(v), np.ones(int(.12 * SR)) / int(.12 * SR), mode="same")
duck = np.interp(env, [0, .01, .05], [1, .75, .6])
fx = (plane + wind + bus) * duck
mix = v * db(4) + fx * db(-3)
mix = mix[:int(DUR * SR)]
fade = int(.6 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
tmp = os.path.join(B, "_premix.wav")
sf.write(tmp, np.stack([mix, mix], 1).astype(np.float32), SR)
out = os.path.join(ROOT, "assets", "audio", "mix.wav")
# two-pass loudness to -14 LUFS, true peak -1.5 dBTP
m = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-af", af, "-ar", "48000", out], check=True)
os.remove(tmp)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print(out, re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1], "LUFS, peak", re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1], "dBTP")
