"""AFTERDARK TRUE FILES: score, sound design, other voices, captions and overlays, then the MP4.

python3 build/assemble.py dbcooper          the 16:9 long-form (YouTube)
python3 build/assemble.py dbcooper_reel     the 9:16 reel (Instagram Reels, YouTube Shorts)
(from afterdark-truefiles-16x9/, after build/render.sh has written every frame)

Sound: the narration and the other voices (Kokoro, Apache-2.0), a synthesized score (drone, slow minor pads, a music-box
motif at the title and the end, a clock pulse and a heartbeat under the tense chapters), synthesized beds and Foley (storm,
rain, thunder, jet cabin, cockpit, terminal hall, an office, forest, river, paper, camera flashes, footsteps) and hits from
HyperFrames' bundled SFX library (Pixabay Content License: commercial use, no credit needed;
.claude/skills/media-use/audio/assets/sfx/CREDITS.md). Music and beds duck under the voice; the master is -14 LUFS, -2.2 dBTP.
Overlays are ASS (libass). 16:9: captions at the bottom, labels top left, chapter cards, the title card, facts, lists,
stamps and the end card. 9:16: everything inside the safe zone (clear of the top 250 px, the bottom 400 px, 60 px a side).
Writes out/<key>/mix.wav, out/<key>/overlay.ass and renders/nxtlvl_afterdark-<key>_<platform>_<aspect>.mp4.
"""
import json
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(ROOT)
LIB = os.path.join(REPO, ".claude", "skills", "media-use", "audio", "assets", "sfx")
FONTS = os.path.join(ROOT, "engine", "assets", "fonts")
SR, FPS = 48000, 24
RNG = np.random.default_rng(7)


def lp(x, f, o=2):
    return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x, axis=0)


def hp(x, f, o=2):
    return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x, axis=0)


def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x, axis=0)


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def put(buf, x, t, g=1.0, pan=0.0):
    i = int(round(t * SR))
    if x.ndim == 1:
        x = np.stack([x * (1 - max(0, pan)), x * (1 + min(0, pan))], 1)
    if i < 0:
        x, i = x[-i:], 0
    if i >= len(buf) or len(x) == 0:
        return
    x = x[: len(buf) - i]
    buf[i:i + len(x)] += x * g


def smp(name):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(LIB, name + ".mp3"), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def noise(n):
    return RNG.standard_normal(n)


def tt(d):
    return np.arange(int(d * SR)) / SR


def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-3)) * np.exp(-np.maximum(0, t - a) / d)


# ---------------------------------------------------------------- Foley
def mbox(m, d=2.6, vel=1.0):
    f = mtof(m); t = tt(d)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / 1.3) + .35 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t / .3) + .12 * np.sin(2 * np.pi * f * 5.43 * t) * np.exp(-t / .1)
    x[:96] *= np.linspace(0, 1, 96)
    return x * vel * .26


def thunder(d=5.0, g=1.0):
    t = tt(d); n = len(t)
    crack = hp(noise(n), 900) * np.exp(-t / .12) * .25
    roll = lp(noise(n), 140, 3) * (np.exp(-t / 1.6) * (1 + .6 * np.sin(2 * np.pi * .9 * t) ** 2)) * 1.4
    mid = bp(noise(n), 120, 600) * np.exp(-t / .9) * .5
    x = (crack + roll + mid) * np.clip(t / .02, 0, 1)
    return x * g * .5


def step(soft=1.0, bright=0.0):
    n = int(.2 * SR); t = np.arange(n) / SR
    x = lp(noise(n), 180 + 600 * bright, 3) * np.exp(-t * 40) * 1.6 + bp(noise(n), 1500, 5000) * np.exp(-t * 70) * .25 * bright
    return x * soft


def paper(g=1.0):
    n = int(.55 * SR); return bp(noise(n), 1500, 7000) * env(n, .06, .14) * .13 * g


def click(g=1.0):
    n = int(.05 * SR); return hp(noise(n), 2000) * env(n, .001, .01) * .6 * g


def flash(g=1.0):                         # a camera shutter and a flash whine
    t = tt(.5); x = click(1.2); w = np.sin(2 * np.pi * (3200 + 1800 * t) * t) * np.exp(-t / .12) * .02
    o = np.zeros(len(t)); o[:len(x)] += x; o += w
    return o * g


def beep(g=1.0, f=1760):
    t = tt(.16); return np.sin(2 * np.pi * f * t) * np.clip(np.minimum(t / .005, (.16 - t) / .02), 0, 1) * .08 * g


def chime(g=1.0):                          # a cabin call chime
    out = np.zeros(int(1.8 * SR))
    for k, f in enumerate((1046.5, 784.0)):
        t = tt(1.2); x = (np.sin(2 * np.pi * f * t) + .25 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 4)) * np.exp(-t * 3)
        i = int(k * .5 * SR); out[i:i + len(x)] += x
    return out * .14 * g


def roar(d, g=1.0):                        # jet engines spooling up for takeoff
    t = tt(d); r = np.clip(t / (d * .4), 0, 1)
    n = noise(len(t)); x = (lp(n, 300, 2) * (1 - r) + lp(n, 1200, 2) * r) * (.3 + .7 * r) + bp(noise(len(t)), 2500, 6000) * r * .12
    x += np.sin(2 * np.pi * np.cumsum(900 + 2600 * r) / SR) * .01 * r
    return x * np.clip(np.minimum(t / .5, (d - t) / 1.2), 0, 1) * .55 * g


def metal(g=1.0):                          # a hard bump through the airframe
    t = tt(1.4); x = lp(noise(len(t)), 180, 3) * np.exp(-t / .18) * 2.2
    x += sum(np.sin(2 * np.pi * f * t) * np.exp(-t / (.5 + i * .2)) * .06 for i, f in enumerate((97, 151, 233, 377)))
    return x * g


def wind_rush(d=2.5, g=1.0):
    t = tt(d); return bp(noise(len(t)), 300, 2400) * np.sin(np.pi * t / d) ** 2 * .35 * g


def dig(g=1.0):
    n = int(.3 * SR); t = np.arange(n) / SR
    return (lp(noise(n), 900, 2) * np.exp(-t * 18) * .8 + bp(noise(n), 2000, 6000) * np.exp(-t * 30) * .15) * g


def cannon(g=1.0):                         # a ship's gun, a little way off: a thump, a crack, a long low tail
    t = tt(2.6); n = len(t)
    x = lp(noise(n), 200, 3) * np.exp(-t / .55) * 1.8 + bp(noise(n), 400, 2600) * np.exp(-t / .05) * .35 + np.sin(2 * np.pi * 46 * t) * np.exp(-t / .3) * .4
    return x * np.clip(t / .004, 0, 1) * g * .5


def trumpet(g=1.0):                        # a natural trumpet call, far off across the water (G C E G, then a long C)
    out = np.zeros(int(4.4 * SR))
    for k, (m, a, d) in enumerate(((67, 0, .32), (72, .36, .32), (76, .72, .32), (79, 1.08, .55), (72, 1.75, 1.3))):
        t = tt(d + .25); f = mtof(m) * (1 + .004 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - .15) / .2, 0, 1))
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = sum(np.sin(h * ph) / h ** 1.15 for h in range(1, 9))
        x = lp(x, 2400, 2) * np.clip(np.minimum(t / .03, (d + .25 - t) / .2), 0, 1)
        i = int(a * SR); out[i:i + len(x)] += x[: len(out) - i]
    ir = noise(int(1.6 * SR)) * np.exp(-np.arange(int(1.6 * SR)) / SR / .45)
    wet = fftconvolve(out, ir)[: len(out)] * .025
    return (lp(hp(out, 300), 2600) * .35 + wet) * .02 * g


def tear(d=3.0, g=1.0):                    # a knife drawn slowly through frozen canvas: a rough, jittering rip
    t = tt(d); n = len(t)
    jit = np.clip(.45 + .55 * np.sin(2 * np.pi * np.cumsum(9 + 14 * RNG.random(n)) / SR) + .4 * (RNG.random(n) - .5), 0, 1.2)
    x = bp(noise(n), 700, 4200) * jit * .22 + lp(noise(n), 300) * jit * .12
    return x * np.clip(np.minimum(t / .15, (d - t) / .25), 0, 1) * g


def crunch(g=1.0):                         # a boot or a ski pole in crusted snow
    n = int(.22 * SR); t = np.arange(n) / SR
    return (bp(noise(n), 1400, 6500) * np.exp(-t * 26) * .45 * (RNG.random(n) > .35) + lp(noise(n), 260) * np.exp(-t * 35) * .9) * g


def swish(d=.9, g=1.0):                    # a ski sliding forward on snow
    t = tt(d); return bp(noise(len(t)), 1200, 5200) * np.sin(np.pi * t / d) ** 2 * .07 * g


def crack(g=1.0):                          # a snow slab cracking: a sharp report and a short low tail
    t = tt(1.0); n = len(t)
    x = hp(noise(n), 1800) * np.exp(-t / .012) * .9 + lp(noise(n), 160, 3) * np.exp(-t / .2) * 1.2
    return x * g


def rumble(d=4.0, g=1.0):                  # snow sliding down a slope: a low, growing roar that settles
    t = tt(d); r = np.clip(t / (d * .25), 0, 1)
    x = lp(noise(len(t)), 220, 3) * (.4 + .6 * r) * 1.3 + bp(noise(len(t)), 400, 1800) * r * .1
    return x * np.clip(np.minimum(t / .3, (d - t) / (d * .45)), 0, 1) * g


def hum(d=3.0, g=1.0):                     # an eerie, wavering tone for the lights in the sky
    t = tt(d); w = 1 + .006 * np.sin(2 * np.pi * 4.3 * t)
    x = sum(np.sin(2 * np.pi * f * w * t + i) / (i + 1) for i, f in enumerate((220, 331, 442.5)))
    return x * np.clip(np.minimum(t / (d * .4), (d - t) / (d * .3)), 0, 1) * .012 * g


def blast(g=1.0, d=6.0):                   # an airburst heard on the ground: a crack, a deep thump and a long rolling tail
    t = tt(d); n = len(t)
    crack_ = hp(noise(n), 1200) * np.exp(-t / .03) * .7
    sub = np.sin(2 * np.pi * np.cumsum(58 - 30 * np.clip(t / 1.2, 0, 1)) / SR) * np.exp(-t / .9) * .7
    roll = lp(noise(n), 160, 3) * np.exp(-t / 1.9) * (1 + .7 * np.sin(2 * np.pi * .7 * t) ** 2) * 1.6
    mid = bp(noise(n), 200, 1500) * np.exp(-t / .6) * .35
    return (crack_ + sub + roll + mid) * np.clip(t / .004, 0, 1) * g * .55


def glass(g=1.0):                          # windows bursting: a crash and a shower of small tinkling pieces
    t = tt(2.4); n = len(t)
    x = hp(noise(n), 2500) * np.exp(-t / .08) * .45 + bp(noise(n), 1500, 7000) * np.exp(-t / .5) * .12
    for k in range(70):
        a = RNG.uniform(0, 1.8) ** 1.6; f = RNG.uniform(2400, 7800); i = int(a * SR); m = min(n - i, int(.25 * SR)); ts = np.arange(m) / SR
        x[i:i + m] += np.sin(2 * np.pi * f * ts) * np.exp(-ts * RNG.uniform(18, 40)) * .05 * np.exp(-a)
    return x * g


def whistle(d=1.8, g=1.0):                 # a steamer's whistle: a chord of three pipes and a hiss of steam
    n = int(d * SR); t = np.arange(n) / SR
    e = np.clip(t / .08, 0, 1) * np.clip((d - t) / .35, 0, 1)
    tone = sum(np.sin(2 * np.pi * f * t * (1 + .004 * np.sin(2 * np.pi * 5 * t))) * a for f, a in ((392, .5), (494, .35), (588, .25), (784, .08)))
    return (tone * .12 + bp(noise(n), 1500, 5000) * .04) * e * g


def bed(N, kind):
    t = np.arange(N) / SR
    if kind == "storm":
        gust = .6 + .4 * np.sin(2 * np.pi * t / 6.3) ** 2
        return bp(noise(N), 200, 1400) * gust * .16 + lp(noise(N), 120) * .5 + hp(noise(N), 3500) * .05 + lp(noise(N), 70) * .25
    if kind == "tarmac":
        rain = hp(noise(N), 2200) * .06 + bp(noise(N), 600, 2400) * .03
        idle = lp(noise(N), 260) * .16 + np.sin(2 * np.pi * 3400 * t) * .002
        return rain + idle
    if kind == "cabin":
        return lp(noise(N), 220, 3) * .55 + bp(noise(N), 300, 900) * .015 + np.sin(2 * np.pi * 117 * t) * .006
    if kind == "cockpit":
        return lp(noise(N), 260, 3) * .45 + bp(noise(N), 900, 3000) * .012 + np.sin(2 * np.pi * 400 * t) * .002
    if kind == "above":
        return bp(noise(N), 150, 900) * .1 + lp(noise(N), 90) * .35
    if kind == "hall":
        mur = bp(noise(N), 250, 1100) * (.5 + .5 * np.sin(2 * np.pi * t / 3.1) ** 2) * .02
        return lp(noise(N), 200) * .1 + mur
    if kind == "desk":
        tick = np.zeros(N)
        for k in range(int(N / SR)):
            i = int(k * SR); m = min(N - i, int(.02 * SR)); tick[i:i + m] += hp(noise(m), 3000) * np.exp(-np.arange(m) / SR / .003) * .05
        return lp(noise(N), 180) * .06 + tick
    if kind == "office":
        b = sum(np.sin(2 * np.pi * 120 * h * t) / h ** 1.5 for h in range(1, 6)) * .006
        return lp(noise(N), 200) * .08 + b
    if kind == "forest":
        return bp(noise(N), 300, 2000) * (.5 + .5 * np.sin(2 * np.pi * t / 8) ** 2) * .05 + lp(noise(N), 150) * .1
    if kind == "river":
        return bp(noise(N), 250, 3000) * (.8 + .2 * np.sin(2 * np.pi * t * 1.3)) * .09 + lp(noise(N), 160) * .12
    if kind == "flight":                   # radial engines at cruise, heard from outside: a low drone and the wind
        pulse = .8 + .2 * np.sin(2 * np.pi * 2.3 * t)
        eng = (np.sin(2 * np.pi * 75 * t) * .012 + np.sin(2 * np.pi * 150 * t + 1) * .006) * pulse
        return lp(noise(N), 300, 3) * .32 + eng + bp(noise(N), 500, 2000) * .018
    if kind == "base":                     # an open airfield: a breeze, a far engine idling
        gust = .6 + .4 * np.sin(2 * np.pi * t / 7.1) ** 2
        return bp(noise(N), 200, 1200) * gust * .035 + lp(noise(N), 120) * .08 + np.sin(2 * np.pi * 61 * t) * .004
    if kind == "underwater":
        return lp(noise(N), 140, 3) * .5 * (.75 + .25 * np.sin(2 * np.pi * t / 7)) + bp(noise(N), 300, 900) * .004
    if kind == "ship":                     # waves along a hull
        return bp(noise(N), 200, 1500) * (.4 + .6 * np.sin(2 * np.pi * t / 5.3) ** 2) * .06 + lp(noise(N), 100) * .14
    if kind == "shore":                    # small waves breaking on a beach, and a breeze
        sw = .35 + .65 * np.clip(np.sin(2 * np.pi * t / 6.7), 0, 1) ** 3
        return bp(noise(N), 400, 3500) * sw * .07 + lp(noise(N), 140) * .1 + bp(noise(N), 200, 1000) * .015
    if kind == "hearth":                   # a fire in a small room: a soft roar and a crackle
        crk = hp(noise(N), 1800) * (RNG.random(N) > .998) * .8
        return lp(noise(N), 180) * .12 + lp(crk, 5000) * .35 + bp(noise(N), 150, 700) * .012
    if kind == "snow":                     # an open snow slope: a thin, cold wind that gusts and whistles
        gust = .45 + .55 * np.sin(2 * np.pi * t / 7.7) ** 2 * (.7 + .3 * np.sin(2 * np.pi * t / 2.9))
        whistle = bp(noise(N), 850, 1150, 2) * (.5 + .5 * np.sin(2 * np.pi * t / 5.1)) * .012
        return bp(noise(N), 350, 2600) * gust * .05 + lp(noise(N), 110) * .14 + whistle
    if kind == "tent":                     # the storm heard through canvas: muffled wind and the cloth flapping
        flap = np.clip(np.sin(2 * np.pi * t * 2.1 + np.sin(2 * np.pi * t * .37) * 3), 0, 1) ** 6
        return lp(noise(N), 260, 3) * .34 + bp(noise(N), 150, 600) * flap * .05
    if kind == "space":                    # space: a slow, low drone that swells
        sw = .6 + .4 * np.sin(2 * np.pi * t / 9.0) ** 2
        return (np.sin(2 * np.pi * 55 * t) * .01 + np.sin(2 * np.pi * 82.4 * t + 1) * .006 + np.sin(2 * np.pi * 110.3 * t + 2) * .003) * sw + lp(noise(N), 90) * .04
    if kind == "road":                     # inside a car on a winter road: the engine, the tyres on wet snow
        return lp(noise(N), 140, 3) * .3 + bp(noise(N), 900, 4000) * .012 + np.sin(2 * np.pi * 38 * t) * .006
    if kind == "night":                    # a still summer night in the forest: a faint breeze and crickets
        chirp = (np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 28 * t) > .2) * (np.sin(2 * np.pi * t / 1.4) > .4)) * .004
        return lp(noise(N), 150) * .07 + chirp
    if kind == "fire":                     # a fire on the water, far off: a low roar and a crackle
        crk = hp(noise(N), 1500) * (RNG.random(N) > .9985) * .9
        return lp(noise(N), 150) * .22 + lp(crk, 4000) * .3 + bp(noise(N), 200, 1500) * .02
    return lp(noise(N), 200) * .08


# ---------------------------------------------------------------- per-story beds and Foley
def dbcooper(C, add, reel):
    def at(k, u=0.0):
        return C[k]["s"] + u if k in C else None
    storms = {"o_tail": [.8, 4.6], "o_fall": [1.4, 6.2], "o_away": [1.2, 5.4], "jolt": [.6], "stairs_pov": [2.2, 5.0],
              "r_hook": [1.2, 5.2], "r_jolt": [.6], "takeoff2": [C["takeoff2"]["d"] * .6] if "takeoff2" in C else []}
    if "r_slow" in C:
        storms["r_slow"] = [C["r_slow"]["d"] * .7]
    for k, us in storms.items():
        for u in us:
            if k in C:
                add("thunder", at(k, u) + .25, .9)
    for k in ("ticket", "demands", "paper", "file_closed", "specs", "title", "r_ticket", "r_demands", "r_end", "end"):
        if k in C:
            add("paper", at(k, .15), 1.0)
    for k in ("takeoff", "takeoff2"):
        if k in C:
            add("roar", (C[k]["s"], C[k]["e"] + .6), 1.0)
    if "counter" in C:
        for t0 in np.arange(C["counter"]["s"] + .1, C["counter"]["s"] + C["counter"]["d"] * .55, .48):
            add("stepT", t0, .8)
    if "money" in C:
        for t0 in np.arange(C["money"]["s"] + .4, C["money"]["e"] - .2, 1.5):
            add("flash", t0, 1.0)
    if "warn" in C:
        add("chime", at("warn", .4), 1.0)
    if "intercom" in C:
        add("click", at("intercom", .35), 1.0)
    for k, u in (("jolt", 5.41 if reel else 2.77), ("r_jolt", 5.41), ("o_tail", 8.5)):
        if k in C and u < C[k]["d"]:
            add("metal", at(k, u - .05), 1.0)
    if "r_hook" in C:
        add("rush", at("r_hook", 6.7), 1.0)
    if "o_fall" in C:
        add("rush", at("o_fall", .1), .8); add("rush", at("o_fall", 3.6), .6)
    for k in ("dig", "r_dig"):
        if k in C:
            for t0 in np.arange(C[k]["s"] + .2, C[k]["s"] + C[k]["d"] * .55, 1.05):
                add("dig", t0, .9)
    if "airstair" in C:
        add("rush", at("airstair", 1.0), .5)
    if "cabin_sit" in C:
        add("chime", at("cabin_sit", .6), .6)


def flight19(C, add, reel):
    def at(k, u=0.0):
        return C[k]["s"] + u if k in C else None
    storms = {"o_dusk": [2.0, 6.0], "dusk_sea": [2.5], "night_form": [3.0, 7.0], "night_ditch": [1.5, 5.0], "r_night": [1.2, 3.4]}
    for k, us in storms.items():
        for u in us:
            if k in C and u < C[k]["d"]:
                add("thunder", at(k, u) + .25, .8)
    for k in ("title", "map_plan", "report", "magazine", "file_closed", "mother", "r_keys", "r_end", "end"):
        if k in C:
            add("paper", at(k, .15), 1.0)
    if "takeoff" in C:
        add("roar", (C["takeoff"]["s"], C["takeoff"]["e"] + .6), .8)
    for k, frac in (("o_compass", None), ("r_compass", .45)):     # the glove tapping the compass glass
        if k in C:
            s0 = C[k]["s"]; e0 = (s0 + C[k]["d"] * frac) if frac else 10.735 + .3
            for n in range(0, 40):
                tk = (np.pi / 2 + 2 * np.pi * n) / 5.5
                if s0 + .1 < tk < e0:
                    add("click", tk, .7)
    if "night_ditch" in C:
        add("rush", at("night_ditch", C["night_ditch"]["d"] - 2.6), .7)
    for k in ("tanker",):
        if k in C:
            add("thunder", at(k, C[k]["d"] * .25), 1.0)
    for k in ("wreck", "wreck_cu", "wreck_num", "r_wreck"):
        if k in C:
            for j in range(3):
                add("beep", at(k, .5 + j * 2.4), .6)


def roanoke(C, add, reel):
    def at(k, u=0.0):
        return C[k]["s"] + u if k in C else None
    for k, us in (("storm_ship", [2.2, 5.6]), ("white_rail", [1.4])):          # thunder just after each flash in the shot
        for u in us:
            if k in C and u < C[k]["d"]:
                add("thunder", at(k, u) + .3, .9)
    if "r_storm" in C:
        u0 = C["r_storm"]["d"] * .45
        for u in (2.2, 5.6):
            if u0 + u < C["r_storm"]["d"]:
                add("thunder", at("r_storm", u0 + u) + .3, .9)
    if "r_away" in C and 1.4 < C["r_away"]["d"] * .5:
        add("thunder", at("r_away", 1.4) + .3, .8)
    for k in ("title", "map_plan", "calendar", "map_croatoan", "map_patch", "theories", "armada", "end", "r_end"):
        if k in C:
            add("paper", at(k, .15), 1.0)
    if "pirates" in C:                     # the pirate ship's guns, timed to the smoke puffs and flashes in the shot
        for f in (.15, .32, .5, .66, .82):
            add("cannon", at("pirates", f * C["pirates"]["d"]), .9)
    for k in ("night_boat",):
        if k in C:
            add("trumpet", at(k, C[k]["d"] * .38), 1.0)
    if "o_walk" in C:
        for t0 in np.arange(C["o_walk"]["s"] + .2, C["o_walk"]["e"] - .2, .52):
            add("stepT", t0, .7)
    for k in ("digs",):
        if k in C:
            for t0 in np.arange(C[k]["s"] + .3, C[k]["e"] - .4, 1.15):
                add("dig", t0, .8)
    if "chests" in C:
        add("paper", at("chests", 2.0), .8); add("paper", at("chests", 4.5), .7)
    if "r_empty" in C:
        add("paper", at("r_empty", C["r_empty"]["d"] * .5 + .8), .8)


def earhart(C, add, reel):
    def at(k, u=0.0):
        return C[k]["s"] + u if k in C else None
    MORSE = {"K": "-.-", "H": "....", "A": ".-", "Q": "--.-"}
    def morse(t0, word="KHAQQ", unit=.075, g=.55, stop=1e9):   # Earhart's call sign keyed on the radio room's set
        t = t0
        for ch in word:
            for el in MORSE[ch]:
                if t < stop:
                    add("click", t, g)
                t += unit * (1 if el == "." else 3) + unit
            t += unit * 2
        return t
    for k in ("title", "fame", "desk_dead", "map_howland", "map_sink", "map_line", "map_japan", "globe_route", "end", "r_end"):
        if k in C:
            add("paper", at(k, .15), 1.0)
    for k in ("takeoff", "r_takeoff"):
        if k in C:
            add("roar", (C[k]["s"], C[k]["e"] + .6), .8)
    if "vega" in C:
        add("roar", (C["vega"]["s"], C["vega"]["s"] + C["vega"]["d"] * .74), .55)
    if "miami" in C:
        add("roar", (at("miami", .4), C["miami"]["e"] + .4), .5)
    if "crash" in C:
        add("metal", at("crash", .12), 1.0); add("metal", at("crash", .55), .6)
    if "pasture" in C:
        for t0 in np.arange(at("pasture", .7), at("pasture", C["pasture"]["d"] * .5), .5):
            add("stepT", t0, .55)
    for k in ("o_radio", "r_radio", "ckpt_radio"):          # the microphone keyed before she speaks
        if k in C:
            add("click", at(k, .2 if k != "ckpt_radio" else C[k]["d"] * .3), .7)
    for k, u in (("radio_room", .8), ("last_call", .4)):
        if k in C:
            t = morse(at(k, u), stop=C[k]["e"] - .3)
            if t + 1.2 < C[k]["e"] - 1.5:
                morse(t + 1.2, "KHAQQ", .075, .4, C[k]["e"] - .3)
    if "r_line" in C:
        morse(at("r_line", C["r_line"]["d"] * .4 + .3), "KHAQQ", .07, .5, C["r_line"]["e"] - .2)
    if "o_away" in C:
        add("rush", at("o_away", 3.2), .6)
    for k in ("sonar",):
        if k in C:
            for j in range(3):
                add("beep", at(k, .6 + j * 2.2), .55)


def dyatlov(C, add, reel):
    def at(k, u=0.0):
        return C[k]["s"] + u if k in C else None
    for k in ("newspaper", "telegram", "file_closed", "r_file"):
        if k in C:
            add("paper", at(k, .15), 1.0)
    if "file_closed" in C:
        add("thud", at("file_closed", 3.2), 1.0)
    if "r_file" in C:
        add("thud", at("r_file", .45), 1.0)
    if "tent_cut" in C:                    # the knife drawn down through the canvas, from the inside
        add("tear", (at("tent_cut", 4.7), at("tent_cut", 7.6)), 1.0)
    if "r_hook" in C:
        add("tear", (at("r_hook", .25), at("r_hook", 3.0)), 1.0)
    if "last_photo" in C:                  # the camera's shutter on the last two frames
        add("flash", at("last_photo", .05), 1.0); add("flash", at("last_photo", C["last_photo"]["d"] * .5 + .05), 1.0)
    for k in ("last_photo", "pitch"):
        if k in C:
            for t0 in np.arange(C[k]["s"] + .4, C[k]["e"] - .4, .95):
                add("dig", t0, .7)
    for k, g in (("ski_line", .9), ("ski_forest", .8), ("storm_climb", .7), ("o_climb", .6), ("search_line", .7)):
        if k in C:                         # skis sliding, one after another
            for t0 in np.arange(C[k]["s"] + .2, C[k]["e"] - .5, .55):
                add("swish", t0, g)
    for k in ("goodbye", "found_tent", "prints_line", "cedar", "flags"):
        if k in C:
            a = C[k]["s"] + (C[k]["d"] * .45 if k == "goodbye" else .3)
            for t0 in np.arange(a, C[k]["e"] - .3, .5):
                add("crunch", t0, .55)
    if "geiger" in C:                      # the counter clicking, faster when the probe swings close
        t0 = C["geiger"]["s"] + .2
        while t0 < C["geiger"]["e"] - .1:
            add("click", t0, .45); t0 += RNG.exponential(.09)
    if "orange_lights" in C:
        add("rush", at("orange_lights", 4.5), .8)
        add("hum", (at("orange_lights", 6.4), at("orange_lights", 9.1)), 1.0)
    for k, tc, ts in (("slab", 5.6, 10.0), ("r_slab", 1.4, 3.3)):
        if k in C:                         # the crack, then the slab sliding onto the tent
            add("crack", at(k, tc), 1.0)
            add("rumble", (at(k, ts - .1), min(C[k]["e"] + .6, at(k, ts + 4.5))), 1.0)
            add("metal", at(k, ts + .35), .45)
    if "sim" in C:
        add("rumble", (at("sim", .8), C["sim"]["e"]), .5)


def tunguska(C, add, reel):
    def at(k, u=0.0):
        return C[k]["s"] + u if k in C else None
    def span(k, a, b, g):
        if k in C:
            add("rumble", (at(k, a), min(C[k]["e"] + .4, at(k, b) if b is not None else C[k]["e"] + .4)), g)
    span("o_split", .9, None, .7); span("o_fire", 0, None, .8); span("o_heat", 0, None, .9); span("o_flat", 0, None, .35)
    if "o_split" in C:
        add("rush", at("o_split", .8), .8)
    if "o_throw" in C:
        add("blast", at("o_throw", .95), 1.0); add("snap", at("o_throw", 1.1), 1.0); add("thud", at("o_throw", 2.0), .9)
    if "streak" in C:
        add("rush", at("streak", 2.9), .9); span("streak", 3.1, None, .7)
    if "airburst" in C:
        span("airburst", 0, 4.9, .9); add("blast", at("airburst", 4.8), 1.25)
    span("dome", 0, None, 1.0); span("fall_wave", 0, None, 1.0); span("whatif", 0, None, .55)
    for k, a in (("fall_wave", 3.2), ("r_wave", 2.6)):
        if k in C:                         # trees snapping as the wave goes through them
            t0 = C[k]["s"] + a
            while t0 < C[k]["e"] - .1:
                add("snap", t0, RNG.uniform(.5, 1.0)); t0 += RNG.exponential(.14)
    if "camp_blast" in C:
        add("blast", at("camp_blast", 2.0), 1.0); span("camp_blast", 1.9, None, .9)
        for t0 in np.arange(at("camp_blast", 2.3), C["camp_blast"]["e"] - .1, .11):
            add("hoof", t0, .8)
        for t0 in np.arange(at("camp_blast", 2.2), C["camp_blast"]["e"] - .2, .3):
            add("snap", t0 + RNG.uniform(0, .2), .6)
    if "boom_far" in C:
        add("blast", at("boom_far", .45), .6)
    for k, u in (("europe", 11.4), ("r_europe", 5.8)):
        if k in C and at(k, u) < C[k]["e"]:
            add("chime", at(k, u), .7)
    for k in ("barograph", "map_trace", "butterfly", "map_remote"):
        if k in C:
            add("paper", at(k, .15), .8)
    if "calendar" in C:                    # a page torn off for every year, 1908 to 1921
        d = C["calendar"]["d"]; us = np.linspace(.2, d - .5, 400); n = 13 * np.array([min(1, max(0, (u - .2) / (d - .7))) for u in us])
        n = 13 * (lambda x: x * x * (3 - 2 * x))(n / 13)
        for j in range(1, 14):
            i = int(np.argmax(n >= j)); add("paper", C["calendar"]["s"] + us[i], .5)
    for k, a in (("trek", .2), ("follow", .1), ("center", .1), ("r_center", .1)):
        if k in C:
            e = C[k]["e"] - .3 if k != "r_center" else C[k]["s"] + 4.3
            for t0 in np.arange(C[k]["s"] + a, e, .5):
                add("stepT", t0, .6)
    if "dig" in C:
        for t0 in np.arange(C["dig"]["s"] + .3, C["dig"]["e"] - .3, .98):
            add("dig", t0, .7)
    if "comet" in C:
        add("rush", at("comet", .8), .5); span("comet", 3.6, 5.8, .5); add("blast", at("comet", 4.8), .55)
    if "asteroid" in C:
        span("asteroid", 3.0, 6.5, .6); add("blast", at("asteroid", 6.35), .9)
    if "ufo" in C:
        add("beep", at("ufo", .4), .5); add("beep", at("ufo", .75), .5); add("hum", (at("ufo", 0), at("ufo", 4.5)), 1.3)
        t0 = at("ufo", 2.4)
        while t0 < at("ufo", 4.3):
            add("click", t0, .6); t0 += RNG.exponential(.12)
        add("blast", at("ufo", 4.4), .45)
    if "skim" in C:
        add("rush", at("skim", 2.9), .8); span("skim", 3.0, 6.2, .45)
    for k, a in (("chel", 0), ("r_chel", -.2)):
        if k in C:
            add("rush", at(k, 1.0 + a), .6); span(k, 2.0 + a, None, .5)
    if "chel_glass" in C:
        add("blast", at("chel_glass", 1.5), .9); add("glass", at("chel_glass", 1.65), 1.0); add("glass", at("chel_glass", 2.0), .6)
    if "watch" in C:
        add("rush", at("watch", 1.5), .35)
    if "r_hook" in C:
        add("rush", at("r_hook", .5), .9); span("r_hook", .7, 4.9, .8); add("blast", at("r_hook", 4.8), 1.25); span("r_hook", 6.6, None, 1.0)
    if "r_heat" in C:
        span("r_heat", 0, 4.4, .85); add("blast", at("r_heat", 4.65), 1.0); add("thud", at("r_heat", 5.7), .9)
    span("r_wave", 0, None, 1.0)


def mary(C, add, reel):
    def at(k, u=0.0):
        return C[k]["s"] + u if k in C else None
    for k in ("title", "map_route", "map_drift", "theories", "log", "end"):
        if k in C:
            add("paper", at(k, .15), .9)
    if "doyle" in C:
        add("paper", at("doyle", .5), .7); add("paper", at("doyle", C["doyle"]["d"] * .6), .6)
    for k, g in (("o_board", .5), ("search", .55)):            # boots on the deck
        if k in C:
            for t0 in np.arange(at(k, .6), C[k]["e"] - .4, .55):
                add("stepT", t0, g)
    if "row" in C:                                             # oars dipping
        for t0 in np.arange(at("row", .4), C["row"]["e"] - .3, 1.45):
            add("swish", t0, .45)
    if "scope" in C:
        add("click", at("scope", .2), .5)
    if "barrels" in C:
        add("rumble", (at("barrels", .2), C["barrels"]["e"] - .2), .35)
    if "empty9" in C:
        add("thud", at("empty9", .4), .7)
    for k, u in (("court", .5), ("verdict", .3)):              # the gavel
        if k in C:
            add("thud", at(k, u), .9); add("thud", at(k, u + .28), .7)
    if "verdict" in C:
        add("chime", at("verdict", C["verdict"]["d"] * .55), .5)
    if "sword" in C:
        add("metal", at("sword", .3), .45)
    if "haiti" in C:
        add("crunch", at("haiti", C["haiti"]["d"] * .35), .9); add("crack", at("haiti", C["haiti"]["d"] * .38), .6)
    if "pump" in C:
        d = C["pump"]["d"]
        for u in (d * .45, d * .78):
            add("thunder", at("pump", u), .8)
    if "lab" in C:
        add("rush", at("lab", C["lab"]["d"] * .42 - .1), .9)
    if "flee" in C:
        d = C["flee"]["d"]; add("rush", at("flee", d * .12 - .1), 1.0); add("rush", at("flee", d * .3 - .1), .6)
    if "rope" in C:
        d = C["rope"]["d"]; add("thunder", at("rope", .4), .6); add("crack", at("rope", d * .58), .9); add("snap", at("rope", d * .58 + .05), .8)
    if "end" in C:
        add("chime", at("end", .6), .45)


def flannan(C, add, reel):
    def at(k, u=0.0):
        return C[k]["s"] + u if k in C else None
    def d(k):
        return C[k]["d"] if k in C else 0
    for k in ("title", "map_isles", "slate", "poem", "legend", "end"):
        if k in C:
            add("paper", at(k, .15), .8)
    for k, u in (("o_ship", .55), ("storm", .3), ("storm", .75), ("title", .5)):   # lightning in the storm shots
        if k in C:
            add("thunder", at(k, d(k) * u), .8)
    if "whistle" in C:
        add("whistle", (at("whistle", .6), at("whistle", .6 + min(2.2, d("whistle") * .55))), .9)
    if "rocket" in C:
        add("rush", at("rocket", 0), .7); add("crack", at("rocket", d("rocket") * .8), .6)
    for k, gap, g in (("o_climb", .5, .6), ("climb", .5, .6), ("gate", .5, .55), ("coat", .45, .55), ("search", .45, .5), ("west", .5, .5), ("run", .3, .7)):
        if k in C:
            for t0 in np.arange(at(k, .3), C[k]["e"] - .3, gap):
                add("stepT", t0, g)
    if "gate" in C:
        add("metal", at("gate", d("gate") * .42), .5)
    if "kitchen" in C:
        add("click", at("kitchen", .2), .6)
    if "o_clock" in C:
        add("click", at("o_clock", .3), .4); add("click", at("o_clock", 1.3), .4)
    if "lit" in C:
        add("click", at("lit", .5), .5)
    if "telegram" in C:
        for i, t0 in enumerate(np.arange(at("telegram", .3), at("telegram", min(4.0, d("telegram") * .45)), .22)):
            add("beep", t0, .35 if i % 3 else .5)
    if "wave" in C:
        add("rumble", (at("wave", d("wave") * .3), at("wave", d("wave") * .95)), .9); add("thunder", at("wave", d("wave") * .78), 1.0)
    if "rails" in C:
        add("metal", at("rails", .6), .35)
    if "end" in C:
        add("chime", at("end", .6), .45)


STORY = {
    "flannan": {"fn": flannan, "root": 39,
                "beds": {"storm": ["o_ship", "o_island", "o_climb", "title", "storm", "wave"],
                         "ship": ["archtor", "dark", "harbour", "whistle", "rocket", "hunters", "rig"],
                         "shore": ["landing_empty", "climb", "gate", "coat", "search", "muirhead", "west", "crevice", "rails", "run", "keepers",
                                   "rota", "lit", "auto", "alone"],
                         "hall": ["o_clock", "o_empty", "kitchen", "lamp", "hooks", "slate", "poem"],
                         "desk": ["map_isles", "telegram"], "above": ["legend", "end"]},
                "acts": [("o_ship", 0, False, False), ("title", 1, False, False), ("map_isles", 0, True, False), ("keepers", 2, False, False),
                         ("archtor", 3, False, True), ("harbour", 1, False, False), ("landing_empty", 2, False, True), ("kitchen", 3, True, True),
                         ("telegram", 0, True, False), ("muirhead", 1, False, False), ("west", 2, False, True), ("wave", 3, False, True),
                         ("poem", 0, False, False), ("legend", 1, False, False), ("run", 3, False, True), ("rig", 2, False, False),
                         ("auto", 1, False, False), ("end", 0, False, False)],
                "whoosh": ["title", "map_isles", "telegram", "slate", "legend", "rig", "end"]},
    "mary": {"fn": mary, "root": 37,
             "beds": {"ship": ["o_spot", "o_wheel", "o_board", "o_cabin", "family", "depart", "spot", "scope", "drift", "row", "search", "hold",
                               "cabin", "missing", "log", "gib", "legend", "alone"],
                      "storm": ["pump", "flee", "rope"], "above": ["title", "end"], "desk": ["map_route", "map_drift", "theories"],
                      "office": ["court", "court_dg", "sword", "verdict", "lab"], "hearth": ["doyle"], "shore": ["quay", "barrels", "briggs", "empty9", "haiti"]},
             "acts": [("o_spot", 0, False, False), ("o_cabin", 3, False, True), ("title", 1, False, False), ("quay", 0, False, False),
                      ("map_route", 1, True, False), ("spot", 2, False, False), ("hold", 3, False, True), ("missing", 2, False, False),
                      ("log", 0, True, False), ("map_drift", 1, False, False), ("gib", 1, False, False), ("court", 2, True, False),
                      ("sword", 3, False, True), ("verdict", 1, False, False), ("doyle", 0, False, False), ("legend", 2, False, False),
                      ("haiti", 1, False, False), ("theories", 0, True, False), ("pump", 3, False, True), ("empty9", 2, False, False),
                      ("lab", 1, True, False), ("flee", 3, False, True), ("alone", 2, False, False), ("end", 1, False, False)],
             "whoosh": ["title", "map_route", "map_drift", "gib", "court", "doyle", "legend", "haiti", "theories", "lab", "end"]},
    "tunguska": {"fn": tunguska, "root": 36,
                 "beds": {"forest": ["o_porch", "taiga", "camp", "camp_after", "boom_far", "cheko", "today", "end", "trek", "ridge", "follow", "center",
                                     "center_up", "dig", "o_nocrater", "r_center", "r_up", "r_end", "ufo"],
                          "storm": ["o_split", "o_fire", "o_heat", "o_throw", "streak", "airburst", "dome", "fall_wave", "camp_blast", "o_flat",
                                    "r_hook", "r_heat", "r_wave"],
                          "above": ["title", "radial", "europe", "whatif", "r_europe"], "night": ["watch"],
                          "desk": ["barograph", "map_trace", "map_remote", "calendar", "butterfly"], "office": ["kulik"],
                          "space": ["theories", "comet", "asteroid", "skim"], "road": ["chel", "r_chel"], "snow": ["chel_glass"]},
                 "acts": [("o_porch", 0, False, False), ("o_throw", 3, False, True), ("title", 1, False, False), ("taiga", 2, False, False),
                          ("streak", 3, False, True), ("camp_after", 0, False, False), ("europe", 1, False, False), ("barograph", 0, True, False),
                          ("kulik", 2, False, False), ("trek", 1, False, False), ("center", 3, False, True), ("dig", 0, True, False),
                          ("theories", 0, True, False), ("comet", 1, False, False), ("ufo", 2, False, False), ("skim", 3, False, False),
                          ("chel", 3, False, True), ("today", 1, False, False), ("whatif", 2, False, True), ("end", 1, False, False),
                          ("r_hook", 3, False, True), ("r_heat", 3, False, True), ("r_europe", 1, False, False), ("r_center", 2, False, False),
                          ("r_up", 3, False, False), ("r_chel", 3, False, True), ("r_end", 1, False, False)],
                 "whoosh": ["title", "europe", "barograph", "map_trace", "calendar", "kulik", "butterfly", "theories", "comet", "asteroid", "cheko",
                            "ufo", "skim", "chel", "today", "end", "r_heat", "r_wave", "r_europe", "r_center", "r_up", "r_chel", "r_end"]},
    "dyatlov": {"fn": dyatlov, "root": 37,
                "beds": {"snow": ["o_climb", "o_tent", "o_inside", "o_prints", "title", "search_line", "found_tent", "prints_line", "prints_cu",
                                  "dead_mtn", "flags", "flags_wide", "slope_day", "doubt", "memorial", "end", "orange_lights", "slab", "slab_after",
                                  "r_inside", "r_prints", "r_flags", "r_slab", "r_end", "r_ravine"],
                         "storm": ["storm_climb", "pitch", "last_photo", "tent_cut", "r_hook"], "tent": ["tent_in"],
                         "forest": ["ski_line", "group", "ski_forest", "cedar", "cedar_up", "cedar_found", "r_cedar"],
                         "base": ["yudin", "goodbye"], "hearth": ["campfire"], "river": ["ravine", "den"],
                         "desk": ["newspaper", "telegram", "file_closed", "yudin_old", "r_file"], "office": ["doctor", "geiger", "sim"]},
                "acts": [("o_climb", 0, False, False), ("title", 1, False, False), ("ski_line", 2, False, False), ("newspaper", 1, True, False),
                         ("storm_climb", 3, False, True), ("tent_in", 0, False, False), ("tent_cut", 3, False, True), ("telegram", 0, True, False),
                         ("search_line", 1, False, False), ("cedar", 2, False, False), ("cedar_found", 3, False, True), ("flags", 0, False, False),
                         ("ravine", 3, False, True), ("doctor", 0, True, False), ("file_closed", 1, False, False), ("orange_lights", 2, False, True),
                         ("slope_day", 1, False, False), ("slab", 3, False, True), ("sim", 0, True, False), ("doubt", 1, False, False),
                         ("yudin_old", 2, False, False), ("memorial", 1, False, False),
                         ("r_hook", 3, False, True), ("r_inside", 0, False, False), ("r_cedar", 2, False, False), ("r_ravine", 3, False, True),
                         ("r_file", 1, True, False), ("r_slab", 3, False, True), ("r_end", 1, False, False)],
                "whoosh": ["title", "newspaper", "telegram", "doctor", "file_closed", "orange_lights", "sim", "yudin_old", "memorial", "end",
                           "r_inside", "r_prints", "r_cedar", "r_flags", "r_ravine", "r_file", "r_slab", "r_end"]},
    "roanoke": {"fn": roanoke, "root": 38,
                "beds": {"ship": ["o_row", "ships", "depart", "pirates", "return_ship", "night_boat"],
                         "shore": ["white"],
                         "forest": ["o_walk", "o_post", "settle", "council", "white_sad", "sign", "empty", "chests", "carving", "post_cu",
                                    "post_end", "digs", "r_hook", "r_sign", "r_empty", "r_post"],
                         "hearth": ["birth", "baby_cu", "r_baby"], "fire": ["night_shore"],
                         "storm": ["storm_ship", "white_rail", "ship_away", "r_storm", "r_away"],
                         "desk": ["map_plan", "calendar", "map_croatoan", "map_patch", "theories", "armada"],
                         "hall": ["england"], "above": ["title", "dusk_island", "end", "r_end"]},
                "acts": [("o_row", 0, False, False), ("ships", 1, False, False), ("council", 2, False, False), ("england", 3, True, False),
                         ("return_ship", 1, False, False), ("night_boat", 2, False, True), ("carving", 3, False, True), ("storm_ship", 0, False, True),
                         ("theories", 1, False, False), ("post_end", 0, False, False),
                         ("r_hook", 0, False, False), ("r_baby", 1, False, False), ("r_empty", 2, False, True), ("r_storm", 3, False, True),
                         ("r_away", 0, False, False)],
                "whoosh": ["title", "map_plan", "calendar", "map_croatoan", "theories", "map_patch", "digs", "end", "r_baby", "r_sign", "r_empty", "r_post", "r_storm", "r_end"]},
    "flight19": {"fn": flight19, "root": 36,
                 "beds": {"flight": ["o_sea", "title", "bombing", "islands", "open_sea", "mariner_fly", "search", "end", "r_hook", "r_mariner", "r_search", "r_end"],
                          "cockpit": ["o_compass", "cox", "taylor_ckp", "cox_cu", "student", "r_compass", "r_west"],
                          "storm": ["o_dusk", "dusk_sea", "night_form", "night_ditch", "r_night"],
                          "base": ["base", "avengers", "taylor", "takeoff"], "hall": ["brief"],
                          "desk": ["map_plan", "map_keys", "map_wander", "magazine", "file_closed", "mother", "r_keys"],
                          "office": ["report"], "ship": ["mariner", "tanker", "search_sea", "dawn_sea"], "fire": ["flames"],
                          "underwater": ["wreck", "wreck_cu", "wreck_num", "r_wreck"]},
                 "acts": [("o_sea", 0, False, False), ("base", 1, False, False), ("cox", 2, True, False), ("open_sea", 3, False, True),
                          ("mariner", 1, False, False), ("search", 2, False, False), ("magazine", 0, True, False), ("dawn_sea", 1, False, False),
                          ("r_hook", 0, False, False), ("r_compass", 2, True, False), ("r_night", 3, False, True), ("r_search", 2, False, False),
                          ("r_wreck", 0, True, False)],
                 "whoosh": ["title", "map_plan", "map_keys", "map_wander", "report", "magazine", "wreck", "file_closed", "r_keys", "r_search", "r_wreck", "r_end"]},
    "earhart": {"fn": earhart, "root": 40,
                "beds": {"flight": ["o_away", "title", "night_flight", "dawn_flight", "search_sea", "vega", "r_search"],
                         "cockpit": ["o_cockpit", "o_radio", "ckpt_radio", "stars", "r_hook", "r_radio"],
                         "ship": ["o_itasca", "itasca_wait", "smoke", "silence", "search_ships", "carrier", "r_itasca", "r_smoke"],
                         "base": ["electra", "noonan", "crash", "miami", "lae", "takeoff", "pasture", "r_takeoff"],
                         "shore": ["howland", "niku", "niku_bones", "reef", "dusk_sea", "r_niku"],
                         "above": ["end", "r_end"], "underwater": ["sonar"],
                         "desk": ["fame", "globe_spin", "globe_route", "map_howland", "desk_dead", "map_sink", "map_line", "map_japan"],
                         "office": ["radio_room", "last_call", "r_line"]},
                "acts": [("o_cockpit", 0, True, False), ("title", 1, False, False), ("vega", 2, False, False), ("electra", 1, False, False),
                         ("crash", 3, False, True), ("miami", 2, False, False), ("map_howland", 0, True, False), ("night_flight", 3, True, False),
                         ("radio_room", 0, True, True), ("silence", 1, False, False), ("search_ships", 2, False, False), ("map_sink", 0, False, False),
                         ("niku", 3, False, False), ("sonar", 0, False, True), ("dusk_sea", 1, False, False),
                         ("r_hook", 0, True, False), ("r_takeoff", 2, False, False), ("r_radio", 0, True, True), ("r_line", 3, True, True),
                         ("r_search", 1, False, False), ("r_niku", 3, False, False), ("r_end", 1, False, False)],
                "whoosh": ["title", "fame", "globe_spin", "globe_route", "map_howland", "desk_dead", "map_sink", "map_line", "map_japan", "sonar", "end",
                           "r_line", "r_search", "r_niku", "r_end"]},
    "dbcooper": {"fn": dbcooper, "root": 38,
                 "beds": {"storm": ["o_tail", "o_fall", "o_away", "jolt", "stairs_pov", "r_hook", "r_slow", "r_jolt"],
                          "desk": ["title", "ticket", "demands", "map_circle", "specs", "paper", "map_zone", "file_closed", "end", "r_ticket", "r_demands", "r_end"],
                          "tarmac": ["port_ext", "takeoff", "land_sea", "bag_walk", "release", "airstair", "takeoff2", "reno", "vane"],
                          "hall": ["counter"], "above": ["circle_ext"], "office": ["money", "chutes", "suspects"],
                          "cabin": ["cabin_sit", "note_pass", "note_pocket", "lean", "case", "write", "window", "cooper_cu", "tie_waist", "tie", "r_note", "r_tie"],
                          "cockpit": ["cockpit_note", "crew4", "warn", "intercom"],
                          "forest": ["search", "dawn", "r_forest"], "river": ["river", "dig", "match", "river_wide", "r_dig"]},
                 # chapters of the score: [first cue, chord set, a clock pulse, a heartbeat]
                 "acts": [("o_tail", 0, False, False), ("port_ext", 1, False, False), ("note_pass", 2, False, True), ("circle_ext", 1, True, False),
                          ("takeoff2", 3, False, True), ("paper", 2, False, False), ("river", 1, False, False), ("file_closed", 0, False, False),
                          ("r_hook", 0, False, False), ("r_note", 2, False, True), ("r_slow", 1, True, False), ("r_jolt", 3, False, True),
                          ("r_tie", 0, False, False), ("r_dig", 1, False, False)],
                 "whoosh": ["title", "port_ext", "r_ticket", "r_demands", "r_tie", "r_dig", "r_end"]},
}


def story_cfg(base):
    """A story's sound design: from STORY above, or from build/sound/<base>.py (CFG = {"root", "beds", "acts", "whoosh"} and
    fn(C, add, reel)), so a new true file can add its own without touching this file."""
    if base in STORY:
        return STORY[base]
    import importlib.util
    spec = importlib.util.spec_from_file_location("sound_" + base, os.path.join(ROOT, "build", "sound", base + ".py"))
    m = importlib.util.module_from_spec(spec); m.A = sys.modules[__name__]; spec.loader.exec_module(m)   # A: this module's helpers
    return {**m.CFG, "fn": m.fn}


def score(tl, D, reel):
    dur = tl["duration"]; N = int(dur * SR)
    C = {c["id"]: {**c, "d": c["e"] - c["s"]} for c in tl["cues"]}
    t = np.arange(N) / SR
    mus = np.zeros((N, 2)); amb = np.zeros((N, 2)); sfx = np.zeros((N, 2))
    r = D["root"]
    dr = sum(np.sin(2 * np.pi * mtof(r) * h * t + h) / h ** 1.3 for h in range(1, 7)) + .5 * np.sin(2 * np.pi * mtof(r + 7) * t)
    dr = lp(dr, 360) * (.6 + .4 * np.sin(2 * np.pi * t / 17)) * .05
    mus += np.stack([dr, np.roll(dr, 240)], 1)
    SETS = [[[r + 12, r + 15, r + 19], [r + 8, r + 12, r + 15], [r + 10, r + 14, r + 17], [r + 7, r + 10, r + 14]],
            [[r + 12, r + 15, r + 19], [r + 13, r + 17, r + 20], [r + 8, r + 12, r + 15], [r + 7, r + 11, r + 14]],
            [[r + 12, r + 15, r + 18], [r + 11, r + 14, r + 18], [r + 12, r + 15, r + 18], [r + 10, r + 13, r + 17]],
            [[r + 12, r + 15, r + 19], [r + 11, r + 14, r + 17], [r + 10, r + 13, r + 17], [r + 9, r + 12, r + 16]]]
    acts = sorted([(C[k]["s"], cs, clk, hb) for k, cs, clk, hb in D["acts"] if k in C])
    def act_at(x):
        a = acts[0]
        for z in acts:
            if z[0] <= x:
                a = z
        return a
    for k, c0 in enumerate(np.arange(0, dur, 6.4)):
        a = act_at(c0); prog = SETS[a[1]]
        d = min(7.0, dur - c0); n = int(d * SR); ts = np.arange(n) / SR
        x = sum(np.sin(2 * np.pi * mtof(m) * (1 + dt) * h * ts + h) / h ** 1.5 for m in prog[k % 4] for dt in (-.003, .004) for h in range(1, 4))
        x = lp(x, 820) * np.clip(np.minimum(ts / 2.2, (d - ts) / 2.2), 0, 1) * .014
        put(mus, np.stack([x, np.roll(x, 300)], 1), c0)
        if k % 2 == 0:                     # a sparse high motif, so the long-form never sits on one pad
            for j, m in enumerate((prog[k % 4][2] + 12, prog[k % 4][1] + 12, prog[k % 4][0] + 12)):
                put(mus, mbox(m, vel=.35), c0 + 1.0 + j * 1.1, 1, (j - 1) * .35)
    for i, (s0, cs, clk, hb) in enumerate(acts):
        e0 = acts[i + 1][0] if i + 1 < len(acts) else dur
        if clk:
            for t0 in np.arange(s0 + .5, e0 - .3, .5):
                put(mus, click(.35), t0, 1, .2)
        if hb:
            for t0 in np.arange(s0 + 1.0, e0 - .4, .82):
                for kk, dt in enumerate((0, .19)):
                    n = int(.3 * SR); ts = np.arange(n) / SR
                    put(mus, np.sin(2 * np.pi * (52 - kk * 6) * ts) * np.exp(-ts * 16) * (.3 - kk * .09), t0 + dt)
    MEL = [74, 77, 76, 72, 74, 69, 72, 74]
    starts = [.2] if reel else []
    for k in ("title", "end", "r_end"):
        if k in C:
            starts.append(C[k]["s"] + .2)
    for s0 in starts:
        for i, m in enumerate(MEL):
            put(mus, mbox(m - 12, vel=.8), s0 + i * .46, 1, (i % 3 - 1) * .3)
    kinds = {}
    for kind, ids in D["beds"].items():
        for k in ids:
            kinds[k] = kind
    groups = {}
    for c in tl["cues"]:
        groups.setdefault(kinds.get(c["id"], "room"), []).append(c)
    for kind, cs in groups.items():
        m = np.zeros(N)
        for c in cs:
            m[int(c["s"] * SR): int(c["e"] * SR)] = 1
        m = np.convolve(m, np.ones(int(.15 * SR)) / int(.15 * SR), mode="same")
        x = bed(N, kind) * m
        amb += np.stack([x, np.roll(x, 173)], 1)
    S = {"hit": smp("impact-bass-1"), "hit2": smp("impact-bass-2"), "whoosh": smp("whoosh-short"), "riser": smp("riser")}
    def add(kind, at, g=1.0):
        if at is None:
            return
        if isinstance(kind, np.ndarray): put(sfx, kind, at, g); return          # a sound the story made itself (mono or stereo)
        if kind == "thunder": put(sfx, thunder(g=g), at, 1, RNG.uniform(-.3, .3))
        elif kind == "paper": put(sfx, paper(g), at)
        elif kind == "roar": a, b = at; put(sfx, roar(b - a, g), a)
        elif kind == "stepT": put(sfx, step(.5 * g, .8), at, 1, RNG.uniform(-.2, .2))
        elif kind == "flash": put(sfx, flash(g), at, 1, .3)
        elif kind == "chime": put(sfx, chime(g), at)
        elif kind == "click": put(sfx, click(g), at); put(sfx, bp(noise(int(.6 * SR)), 400, 3000) * .03 * g, at + .05)
        elif kind == "metal": put(sfx, metal(g), at); put(sfx, S["hit"], at, .5 * g)
        elif kind == "rush": put(sfx, wind_rush(2.5, g), at)
        elif kind == "dig": put(sfx, dig(g), at, 1, .15)
        elif kind == "beep": put(sfx, beep(g), at)
        elif kind == "cannon": put(sfx, cannon(g), at, 1, RNG.uniform(.1, .4))
        elif kind == "trumpet": put(sfx, trumpet(g), at, 1, -.2)
        elif kind == "tear": a, b = at; put(sfx, tear(b - a, g), a, 1, -.1)
        elif kind == "crunch": put(sfx, crunch(g), at, 1, RNG.uniform(-.25, .25))
        elif kind == "swish": put(sfx, swish(.9, g), at, 1, RNG.uniform(-.3, .3))
        elif kind == "crack": put(sfx, crack(g), at); put(sfx, S["hit2"], at, .35 * g)
        elif kind == "rumble": a, b = at; put(sfx, rumble(b - a, g), a)
        elif kind == "hum": a, b = at; put(sfx, hum(b - a, g), a, 1, .2)
        elif kind == "thud": put(sfx, S["hit"], at, .45 * g); put(sfx, dig(.6 * g), at)
        elif kind == "blast": put(sfx, blast(g), at); put(sfx, S["hit2"], at, .6 * g)
        elif kind == "glass": put(sfx, glass(g), at, 1, RNG.uniform(-.2, .2))
        elif kind == "snap": put(sfx, crack(.35 * g), at, 1, RNG.uniform(-.5, .5))
        elif kind == "hoof": put(sfx, step(.55 * g, .3), at, 1, RNG.uniform(-.4, .4))
        elif kind == "whistle": a, b = at; put(sfx, whistle(b - a, g), a, 1, .25)
    D["fn"](C, add, reel)
    for o in tl["ov"]:
        if o["kind"] == "stamp":
            put(sfx, S["hit"], o["s"] + .02, .55)
        elif o["kind"] == "fact":
            put(sfx, S["hit2"], o["s"] + .02, .42); put(sfx, S["whoosh"], o["s"] - .12, .28)
        elif o["kind"] == "chapter":
            put(sfx, S["whoosh"], o["s"] - .15, .35); put(sfx, S["hit2"], o["s"] + .05, .35)
        elif o["kind"] == "title":
            put(sfx, S["riser"][: int(1.6 * SR)], o["s"] - 1.6, .25); put(sfx, S["hit"], o["s"] + .02, .6)
        elif o["kind"] == "list":
            for m in o.get("mt", []):
                put(sfx, click(.6), m + .02)
        elif o["kind"] == "hook":
            put(sfx, S["hit"], o["s"] + .02, .5)
    for k in D["whoosh"]:
        if k in C:
            put(sfx, S["whoosh"], C[k]["s"] - .15, .3)
    return mus, amb, sfx


def voices(tl, key, N):
    out = np.zeros((N, 2))
    ir = noise(int(.9 * SR)) * np.exp(-np.arange(int(.9 * SR)) / SR / .22)
    for f in tl.get("fx", []):
        x, _ = sf.read(os.path.join(ROOT, "out", key, f["file"]), dtype="float64")
        if x.ndim > 1:
            x = x.mean(1)
        x = x / (np.max(np.abs(x)) + 1e-9)
        if f["proc"] == "radio":           # a 1945 aircraft radio: narrow band, a little drive, a hiss under it
            x = np.tanh(bp(x, 320, 3000, 3) * 3.0) / np.tanh(3.0); x = x + hp(noise(len(x)), 2500) * .012
        elif f["proc"] == "far":
            x = lp(hp(x, 250), 2600); wet = fftconvolve(x, ir)[: len(x) + int(.9 * SR)] * .05; x = np.pad(x, (0, len(wet) - len(x))) * .55 + wet
        elif f["proc"] == "deep":
            x = lp(x, 3200); wet = fftconvolve(x, ir * .6)[: len(x) + int(.9 * SR)] * .025; x = np.pad(x, (0, len(wet) - len(x))) + wet
        else:
            wet = fftconvolve(x, ir * .5)[: len(x) + int(.9 * SR)] * .02; x = np.pad(x, (0, len(wet) - len(x))) + wet
        put(out, x * .32 * f["gain"], f["s"], 1, f.get("pan", 0))
    return out


def mix_audio(tl, D, key, reel):
    out = os.path.join(ROOT, "out", key)
    vo, vsr = sf.read(os.path.join(out, "voice.wav"), dtype="float64")
    assert vsr == SR
    if vo.ndim > 1:
        vo = vo.mean(1)
    mus, amb, sfx = score(tl, D, reel)
    N = len(mus)
    vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
    fx = voices(tl, key, N)
    hop = SR // 100; nf = N // hop
    lev = np.sqrt(np.mean(vo[: nf * hop].reshape(nf, hop) ** 2, axis=1))
    gate = np.convolve((lev > .012).astype(float), np.ones(30) / 30, mode="same")
    gate = np.pad(np.clip(np.repeat(gate, hop), 0, 1), (0, N - nf * hop))[:N]
    m = mus * (1 - .55 * gate)[:, None] + amb * (1 - .45 * gate)[:, None] + sfx * (1 - .25 * gate)[:, None] + np.stack([vo, vo], 1) * 1.05 + fx
    m /= np.max(np.abs(m)) + 1e-9
    raw = os.path.join(out, "mix_raw.wav")
    sf.write(raw, (m * .85).astype(np.float32), SR)
    wav = os.path.join(out, "mix.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", "loudnorm=I=-14:TP=-2.2:LRA=11", "-ar", str(SR), "-ac", "2", wav], check=True)
    os.remove(raw)
    return wav


# ---------------------------------------------------------------- overlays
def at(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


YEL, RED, WHITE, PINK = "&H003FD2FF&", "&H003A3AE8&", "&H00FFFFFF&", "&H00C8B4FF&"


def head(W, H, styles):
    return f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{styles}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


STY_W = """Style: Brand,JetBrains Mono,24,&H00F2F2F2,&H00F2F2F2,&H00000000,&H00000000,1,0,0,0,100,100,5,0,1,0,0,9,60,60,0,1
Style: Tag,JetBrains Mono,20,&H003FD2FF,&H003FD2FF,&H00000000,&H00000000,1,0,0,0,100,100,4,0,1,0,0,9,60,60,0,1
Style: Cap,Manrope,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,5,2,2,160,160,70,1
Style: Voice,Instrument Serif,62,&H00C8B4FF,&H00C8B4FF,&H00000000,&H96000000,0,1,0,0,100,100,0,0,1,4,2,2,160,160,70,1
Style: Stamp,Manrope,130,&H003A3AE8,&H003A3AE8,&H003A3AE8,&H00000000,1,0,0,0,100,100,6,0,1,0,0,5,60,60,0,1
Style: Big,Manrope,120,&H003FD2FF,&H003FD2FF,&H00000000,&H96000000,1,0,0,0,100,100,2,0,1,7,3,5,60,60,0,1
Style: Sub,Manrope,36,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,1,0,1,4,2,5,60,60,0,1
Style: Label,JetBrains Mono,26,&H00FFFFFF,&H00FFFFFF,&H90000000,&H90000000,1,0,0,0,100,100,4,0,3,12,0,7,60,60,0,1
Style: Title,Manrope,128,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,4,0,1,8,3,5,60,60,0,1
Style: TSub,Instrument Serif,58,&H00C8B4FF,&H00C8B4FF,&H00000000,&H96000000,0,1,0,0,100,100,0,0,1,4,2,5,60,60,0,1
Style: ChN,JetBrains Mono,30,&H003FD2FF,&H003FD2FF,&H00000000,&H00000000,1,0,0,0,100,100,10,0,1,0,0,5,60,60,0,1
Style: ChT,Manrope,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,6,0,1,6,2,5,60,60,0,1
Style: List,Manrope,40,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,1,0,1,4,2,4,60,60,0,1
Style: LHead,JetBrains Mono,24,&H003FD2FF,&H003FD2FF,&H00000000,&H00000000,1,0,0,0,100,100,6,0,1,0,0,4,60,60,0,1
Style: EndQ,Instrument Serif,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,1,0,0,100,100,0,0,1,4,3,5,120,120,0,1
Style: EndF,Manrope,44,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,1,0,1,4,2,5,60,60,0,1"""

STY_P = """Style: Brand,JetBrains Mono,30,&H00F2F2F2,&H00F2F2F2,&H00000000,&H00000000,1,0,0,0,100,100,6,0,1,0,0,5,60,60,0,1
Style: Tag,JetBrains Mono,26,&H003FD2FF,&H003FD2FF,&H00000000,&H00000000,1,0,0,0,100,100,5,0,1,0,0,5,60,60,0,1
Style: Cap,Manrope,68,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,6,2,5,70,70,0,1
Style: Voice,Instrument Serif,76,&H00C8B4FF,&H00C8B4FF,&H00000000,&H96000000,0,1,0,0,100,100,0,0,1,5,2,5,70,70,0,1
Style: Hook,Manrope,120,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,1,0,1,8,3,5,60,60,0,1
Style: Stamp,Manrope,140,&H003A3AE8,&H003A3AE8,&H003A3AE8,&H00000000,1,0,0,0,100,100,6,0,1,0,0,5,60,60,0,1
Style: Big,Manrope,150,&H003FD2FF,&H003FD2FF,&H00000000,&H96000000,1,0,0,0,100,100,2,0,1,8,3,5,60,60,0,1
Style: Sub,Manrope,44,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,1,0,1,5,2,5,60,60,0,1
Style: EndQ,Instrument Serif,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,1,0,0,100,100,0,0,1,5,3,5,70,70,0,1
Style: EndF,Manrope,48,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,5,2,5,60,60,0,1"""


def phrases(words, maxn=4, maxc=18):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= maxn or re.search(r"[.?!,:;]$", w["w"]) or (len(cur) >= 3 and len(" ".join(x["w"] for x in cur)) > maxc):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def captions(tl, E, pos, maxn, maxc, skip_last=True):
    last = len(tl["lines"]) - 1
    for li in range(last if skip_last else last + 1):
        ws = [w for w in tl["words"] if w["line"] == li]
        ps = phrases(ws, maxn, maxc)
        for pi, ph in enumerate(ps):
            nxt = ps[pi + 1][0]["s"] if pi + 1 < len(ps) else ph[-1]["e"] + .2
            for wi, w in enumerate(ph):
                a = w["s"]; b = ph[wi + 1]["s"] if wi + 1 < len(ph) else min(nxt, ph[-1]["e"] + .35)
                txt = " ".join((r"{\c" + YEL + "}" + x["w"] + r"{\c" + WHITE + "}") if x is w else x["w"] for x in ph)
                pop = r"\fscx105\fscy105\t(0,90,\fscx100\fscy100)" if wi == 0 else ""
                E(a, b, "Cap", "{" + pos + pop + "}" + txt, 2)


def stamp(E, a, b, tx, cx, cy, maxw, size):
    sc = min(1.0, maxw / (len(tx) * size * .72 + 70))
    w = int((len(tx) * size * .72 + 70) * sc); h = int(size * 1.3 * sc)
    E(a, b, "Stamp", rf"{{\an5\pos({cx},{cy})\frz-8\p1\bord8\3c{RED}\1c&H0A0A0A&\1a&H5A&\shad0\fscx165\fscy165\t(0,130,\fscx100\fscy100)\fad(110,160)}}m 0 0 l {w} 0 l {w} {h} l 0 {h}{{\p0}}", 4)
    E(a, b, "Stamp", rf"{{\an5\pos({cx},{cy + 4})\frz-8\fs{round(size * sc)}\c{RED}\fscx165\fscy165\alpha&HFF&\t(0,130,\fscx100\fscy100\alpha&H00&)\fad(0,160)}}" + tx, 4)


def box(E, a, b, x, y, w, h, alpha="&H60&", layer=3, fad=(200, 200)):
    E(a, b, "Sub", rf"{{\an7\pos({x},{y})\p1\bord0\shad0\1c&H000000&\1a{alpha}\fad({fad[0]},{fad[1]})}}m 0 0 l {w} 0 l {w} {h} l 0 {h}{{\p0}}", layer)


def write_ass_wide(tl, path):
    ev = []
    E = lambda a, b, st, txt, layer=0: ev.append(f"Dialogue: {layer},{at(a)},{at(b)},{st},,0,0,0,,{txt}")
    dur, end_at = tl["duration"], tl["end_at"]
    title = next((o for o in tl["ov"] if o["kind"] == "title"), None)
    # the brand, top right, from the end of the title card to the end card
    b0 = title["e"] if title else 0
    E(b0, end_at - .1, "Brand", r"{\an9\pos(1860,46)\fad(300,200)}AFTERDARK TRUE FILES")
    E(b0, end_at - .1, "Tag", r"{\an9\pos(1860,80)\fad(300,200)}" + f"{tl['file']}  ·  {tl['title'].upper()}")
    captions(tl, E, r"\an2\pos(960,1010)", 6, 34)
    for f in tl.get("fx", []):
        E(f["s"], f["e"] + .3, "Voice", r"{\an2\pos(960,1012)\fad(120,150)}" + "\u201c" + f["text"] + "\u201d", 3)
    for o in tl["ov"]:
        a, b, k = o["s"], o["e"], o["kind"]
        if k == "label":
            E(a, b, "Label", r"{\an7\pos(60,48)\fad(150,150)}" + o["text"], 3)
        elif k == "stamp":
            stamp(E, a, b, o["text"], 960, o.get("wy", 470), 1400, 130)
        elif k == "title":
            box(E, a, b, 0, 330, 1920, 420, "&H50&", 3, (250, 300))
            E(a, b, "Title", r"{\an5\pos(960,500)\fscx130\fscy130\alpha&HFF&\t(0,260,\fscx100\fscy100\alpha&H00&)\fad(0,300)}" + o["text"], 4)
            E(a + .35, b, "TSub", r"{\an5\pos(960,610)\fad(300,300)}" + o.get("sub", ""), 4)
            E(a + .1, b, "ChN", r"{\an5\pos(960,395)\fad(300,300)}" + f"AFTERDARK TRUE FILES  ·  {tl['file']}", 4)
        elif k == "chapter":
            box(E, a, b, 0, 380, 1920, 300, "&H48&", 3, (180, 250))
            E(a, b, "ChN", r"{\an5\pos(960,455)\fad(180,250)}" + f"CHAPTER {o['n']}", 4)
            E(a, b, "ChT", r"{\an5\pos(960,560)\fscx118\fscy118\alpha&HFF&\t(0,200,\fscx100\fscy100\alpha&H00&)\fad(0,250)}" + o["text"], 4)
        elif k == "fact":
            x, wy = o.get("x", 1380), o.get("wy", 430)
            E(a, b, "Big", r"{\an5\pos(" + str(x) + "," + str(wy) + r")\fs" + str(o.get("fs", 120)) + r"\fscx140\fscy140\alpha&HFF&\t(0,140,\fscx100\fscy100\alpha&H00&)\fad(0,150)}" + o["text"], 3)
            if o.get("sub"):
                E(a + .1, b, "Sub", r"{\an5\pos(" + str(x) + "," + str(wy + 90) + r")\fad(150,150)}" + o["sub"], 3)
        elif k == "list":
            items, mt = o["items"], o.get("mt") or [a + i * .8 for i in range(len(o["items"]))]
            x0, y0, lh = 1150, 150 if len(items) > 3 else 260, 74
            box(E, a, b, x0 - 40, y0 - 70, 760, 70 + lh * len(items) + 40, "&H58&", 3, (200, 250))
            E(a, b, "LHead", r"{\an4\pos(" + str(x0) + "," + str(y0 - 30) + r")\fad(200,250)}" + (o.get("head") or ("THE DEMANDS" if len(items) <= 3 else "HIS ORDERS")), 4)
            for i, it in enumerate(items):
                y = y0 + 30 + i * lh
                E(mt[i], b, "List", r"{\an4\pos(" + str(x0) + "," + str(y) + r")\alpha&HFF&\t(0,150,\alpha&H00&)\fad(0,250)}{\c" + YEL + "}" + f"{i + 1}." + r"{\c" + WHITE + "}  " + it, 4)
    q = tl["lines"][-1]["text"]
    box(E, end_at - .05, dur, 0, 0, 1920, 1080, "&H70&", 3, (300, 0))
    box(E, end_at - .05, dur, 0, 300, 1920, 440, "&H60&", 3, (300, 0))
    E(end_at - .05, dur, "EndQ", r"{\an5\pos(960,430)\fscx110\fscy110\alpha&HFF&\t(0,240,\fscx100\fscy100\alpha&H00&)}" + q, 4)
    E(end_at + .9, dur, "EndF", r"{\an5\pos(960,575)\fad(250,0)}Subscribe for more true files", 4)
    E(end_at + 1.1, dur, "Brand", r"{\an5\pos(960,640)\fad(250,0)}@NXTLVLAFTERDARK", 4)
    open(path, "w").write(head(1920, 1080, STY_W) + "\n".join(ev) + "\n")
    return len(ev)


def write_ass_reel(tl, path):
    ev = []
    E = lambda a, b, st, txt, layer=0: ev.append(f"Dialogue: {layer},{at(a)},{at(b)},{st},,0,0,0,,{txt}")
    dur, end_at = tl["duration"], tl["end_at"]
    hook = next((o for o in tl["ov"] if o["kind"] == "hook"), None)
    b0 = hook["e"] if hook else 0
    E(b0, end_at - .1, "Brand", r"{\pos(540,282)\fad(250,200)}AFTERDARK TRUE FILES")
    E(b0, end_at - .1, "Tag", r"{\pos(540,322)\fad(250,200)}" + f"{tl['file']}  ·  {tl['title'].upper()}")
    cy = 1330
    captions(tl, E, r"\pos(540," + str(cy) + ")", 4, 18)
    for f in tl.get("fx", []):
        E(f["s"], f["e"] + .3, "Voice", r"{\pos(540," + str(cy + 10) + r")\fad(120,150)}" + "\u201c" + f["text"] + "\u201d", 3)
    for o in tl["ov"]:
        a, b, k, tx = o["s"], o["e"], o["kind"], o["text"]
        if k == "hook":
            y = o.get("y", 820)
            t2 = r"\N".join(tx.rsplit(" ", 1)) if len(tx) > 12 else tx
            E(a, b - .05, "Hook", r"{\pos(540," + str(y) + r")\fscx150\fscy150\alpha&HFF&\t(0,160,\fscx100\fscy100\alpha&H00&)\fad(0,150)}" + t2, 3)
        elif k == "stamp":
            stamp(E, a, b, tx, 540, o.get("y", 760), 880, 140)
        elif k == "fact":
            y = o.get("y", 520)
            E(a, b, "Big", r"{\pos(540," + str(y) + r")" + (r"\fs" + str(o["rfs"]) if o.get("rfs") else "") + r"\fscx140\fscy140\alpha&HFF&\t(0,140,\fscx100\fscy100\alpha&H00&)\fad(0,150)}" + tx, 3)
            if o.get("sub"):
                E(a + .1, b, "Sub", r"{\pos(540," + str(y + 105) + r")\fad(150,150)}" + o["sub"], 3)
    q = tl["lines"][-1]["text"]
    E(end_at - .05, dur, "Sub", r"{\an7\pos(0,0)\p1\bord0\shad0\1c&H000000&\1a&H78&\fad(300,0)}m 0 0 l 1080 0 l 1080 1920 l 0 1920{\p0}", 3)
    ey = 430
    E(end_at - .05, dur, "EndQ", r"{\an5\pos(540," + str(ey) + r")\p1\bord0\shad0\1c&H000000&\1a&H70&\blur40\fad(250,0)}m 0 0 l 940 0 l 940 240 l 0 240{\p0}", 3)
    E(end_at - .05, dur, "EndQ", r"{\pos(540," + str(ey) + r")\fscx110\fscy110\alpha&HFF&\t(0,220,\fscx100\fscy100\alpha&H00&)}" + q, 4)
    E(end_at + 1.0, dur, "EndF", r"{\pos(540,1400)\fad(250,0)}Follow @nxtlvlafterdark", 4)
    E(end_at + 1.2, dur, "Brand", r"{\pos(540,1462)\fad(250,0)}FOR MORE TRUE FILES", 4)
    open(path, "w").write(head(1080, 1920, STY_P) + "\n".join(ev) + "\n")
    return len(ev)


def main(key):
    tl = json.load(open(os.path.join(ROOT, "out", key, "timeline.json")))
    reel = tl["size"][1] > tl["size"][0]
    D = story_cfg(key.replace("_reel", ""))
    out = os.path.join(ROOT, "out", key)
    frames = os.path.join(out, "frames")
    n = len([f for f in os.listdir(frames) if f.endswith(".jpg") and not f.endswith(".tmp.jpg")])
    need = round(tl["duration"] * FPS)
    assert n >= need, f"{n} of {need} frames rendered"
    wav = mix_audio(tl, D, key, reel)
    ass = os.path.join(out, "overlay.ass")
    ne = (write_ass_reel if reel else write_ass_wide)(tl, ass)
    os.makedirs(os.path.join(ROOT, "renders"), exist_ok=True)
    base = key.replace("_reel", "")
    mp4 = os.path.join(ROOT, "renders", f"nxtlvl_afterdark-{base}_reels_9x16.mp4" if reel else f"nxtlvl_afterdark-{base}_youtube_16x9.mp4")
    print(f"{key}: {tl['duration']:.1f} s, {need} frames, {ne} overlay events -> {mp4}")
    rate = ["-crf", "19", "-maxrate", "10M", "-bufsize", "20M"] if reel else ["-crf", "20", "-maxrate", "5M", "-bufsize", "10M"]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", os.path.join(frames, "f%05d.jpg"), "-i", wav,
                    "-vf", f"ass={ass}:fontsdir={FONTS},format=yuv420p", "-frames:v", str(need),
                    "-c:v", "libx264", "-preset", "medium", *rate, "-profile:v", "high", "-g", "48",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", mp4], check=True)
    print("ok", os.path.getsize(mp4) // 1024, "KB")


if __name__ == "__main__":
    main(sys.argv[1])
