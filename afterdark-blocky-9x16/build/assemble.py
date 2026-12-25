"""AFTERDARK BLOCKS reels: score, sound design, extra voices, captions and overlays, then the MP4.

python3 build/assemble.py floor13      (from afterdark-blocky-9x16/, after build/render.sh has written every frame)

Sound: the narration (Kokoro), the story's other voices (Kokoro, treated as near, far or deep), a synthesized score
(drone, pads, a heartbeat under the tense beats, a music-box motif at the start and the end), synthesized room tones and
Foley (elevator hum and ding, doors, carpet steps, fluorescent buzz, TV static, phone buzz, a shop bell, a radio), and
hits from HyperFrames' bundled SFX library (Pixabay Content License: commercial use, no credit needed;
.claude/skills/media-use/audio/assets/sfx/CREDITS.md). Music and rooms duck under the voice; the master is -14 LUFS, -1.5 dBTP.
Overlays are ASS (libass): word-by-word captions, the hook, rule cards, stamps, labels and the end card, all inside the
9:16 safe zone (clear of the top 250 px, the bottom 400 px and 60 px at the sides).
Writes out/<key>/mix.wav, out/<key>/overlay.ass and renders/afterdark_blocks-<key>_reels_9x16.mp4.
"""
import json
import math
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
RNG = np.random.default_rng(11)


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


def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-3)) * np.exp(-np.maximum(0, t - a) / d)


def noise(n):
    return RNG.standard_normal(n)


def tt(d):
    return np.arange(int(d * SR)) / SR


# ---------------------------------------------------------------- the Foley kit
def mbox(m, d=2.4, vel=1.0):
    f = mtof(m); t = tt(d)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / 1.2) + .35 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t / .3) + .12 * np.sin(2 * np.pi * f * 5.43 * t) * np.exp(-t / .1)
    x[:96] *= np.linspace(0, 1, 96)
    return x * vel * .28


def ding(f0=1318.5, f1=1046.5):          # an elevator chime: two soft bell tones
    out = np.zeros(int(2.4 * SR))
    for k, f in enumerate((f0, f1)):
        t = tt(1.9)
        x = (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 3) + .15 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 6)) * np.exp(-t * 2.2)
        x[:48] *= np.linspace(0, 1, 48)
        i = int(k * .42 * SR); out[i:i + len(x)] += x
    return out * .2


def slide(d=1.2):                          # doors sliding: a filtered whoosh with a thunk at the end
    t = tt(d); x = bp(noise(len(t)), 300, 1800) * np.sin(np.pi * t / d) ** 1.5 * .12
    th = lp(noise(int(.25 * SR)), 150, 4) * env(int(.25 * SR), .005, .05) * 1.2
    put2 = np.zeros(len(t) + len(th)); put2[:len(t)] += x; put2[len(t) - 200:len(t) - 200 + len(th)] += th
    return put2


def step(soft=1.0, bright=0.0):            # one footstep on carpet (soft) or tile (bright)
    n = int(.2 * SR); t = np.arange(n) / SR
    x = lp(noise(n), 180 + 600 * bright, 3) * np.exp(-t * 40) * 1.6 + bp(noise(n), 1500, 5000) * np.exp(-t * 70) * .25 * bright
    return x * soft


def creak(d=1.1, f0=210):
    t = tt(d); f = f0 + 60 * np.sin(2 * np.pi * .9 * t) + 30 * t
    x = np.sin(2 * np.pi * np.cumsum(f) / SR + 3 * np.sin(2 * np.pi * 23 * t)) * bp(noise(len(t)), 250, 2200) * np.sin(np.pi * t / d)
    return x * .06


def static(d=.8):
    t = tt(d); return (hp(noise(len(t)), 600) * .16 + np.sin(2 * np.pi * 60 * t) * .05) * np.clip(np.minimum(t / .02, (d - t) / .08), 0, 1)


def buzz(d=.6, pulses=2):                  # a phone vibrating: pulsed 160 Hz rattle
    t = tt(d * pulses + .1 * (pulses - 1)); g = np.zeros(len(t))
    for k in range(pulses):
        a, b = int(k * (d + .1) * SR), int((k * (d + .1) + d) * SR); g[a:b] = 1
    g = lp(g, 60)
    x = (np.sign(np.sin(2 * np.pi * 160 * t)) * .5 + np.sin(2 * np.pi * 320 * t) * .3) * g
    return lp(x, 2400) * .16


def bell(n=1):                             # a shop door bell
    out = np.zeros(int(2.0 * SR))
    for k in range(n):
        t = tt(1.6)
        x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (2.5 + i * 1.5)) / (1 + i) for i, f in enumerate((2093, 2637, 3520, 4186)))
        i0 = int(k * .14 * SR); out[i0:i0 + len(t)] += x * (1 - .3 * k)
    return out * .12


def thump(g=1.0):                          # a muffled step or knock through a wall
    n = int(.3 * SR); t = np.arange(n) / SR
    return lp(noise(n), 120, 4) * np.exp(-t * 22) * 2.2 * g


def hum_room(N, kind):
    t = np.arange(N) / SR
    if kind == "lift":
        return lp(noise(N), 160) * .22 + np.sin(2 * np.pi * 92 * t) * .012 + np.sin(2 * np.pi * 184 * t) * .005
    if kind == "fluor":
        b = sum(np.sin(2 * np.pi * 120 * h * t) / h ** 1.6 for h in range(1, 6)) * .006
        return lp(noise(N), 220) * .12 + b
    if kind == "store":
        b = sum(np.sin(2 * np.pi * 120 * h * t) / h ** 1.4 for h in range(1, 7)) * .008
        fr = lp(noise(N), 90) * .25 + bp(noise(N), 200, 900) * .02
        return b + fr
    if kind == "night":
        return lp(noise(N), 240) * .1 + bp(noise(N), 2000, 6000) * (.5 + .5 * np.sin(2 * np.pi * t / 1.7) ** 8) * .006
    if kind == "bus":                      # a city bus on the move: engine drone, road rumble, a rattle
        eng = sum(np.sin(2 * np.pi * 46 * h * t + h) / h ** 1.2 for h in range(1, 6)) * .018 * (1 + .15 * np.sin(2 * np.pi * t / 3.1))
        return lp(noise(N), 140) * .3 + eng + bp(noise(N), 1500, 4000) * (RNG.random(N) < .004) * .05
    if kind == "idle":
        return sum(np.sin(2 * np.pi * 31 * h * t + h) / h ** 1.3 for h in range(1, 5)) * .012 + lp(noise(N), 200) * .08
    if kind == "fire":                     # a fire in the grate: a low roar and random pops
        pops = (RNG.random(N) < .0009) * RNG.uniform(.2, 1.0, N)
        cr = fftconvolve(pops, np.exp(-np.arange(int(.012 * SR)) / SR / .002))[:N]
        return lp(noise(N), 180) * .12 + hp(noise(N), 1800) * cr * .5
    if kind == "tv":
        return lp(noise(N), 200) * .1 + np.sin(2 * np.pi * 7800 * t) * .0015
    if kind == "outside":
        return lp(noise(N), 300) * (.6 + .4 * np.sin(2 * np.pi * t / 7) ** 2) * .16
    return lp(noise(N), 200) * .1


def jhash(i):                              # the engine's hash(), so sound can follow a flickering light
    s = math.sin(i * 127.1 + 311.7) * 43758.5453
    return s - math.floor(s)


def flick_ticks(a, b, seed=3):
    out = []
    for k in range(int(a * 14), int(b * 14) + 1):
        if jhash(k + seed * 17) < .12:
            out.append(k / 14)
    return out


# ---------------------------------------------------------------- per-story sound design
def floor13(C, M, tl, add):
    add("hit", C["lift"]["s"] + .02, .5)
    add("ding", C["lift"]["s"] + 1.05, 1.0)
    for k in ("doors", "real"):
        add("slide", C[k]["s"] + .08, 1.0)
    add("ding", C["real"]["s"] - .5, .8)
    for k, (a, b, rate) in {"hall": (0, 1, 2.7), "inside": (0, .8, 2.7), "real": (.35, .75, 2.7), "run": (0, 1, 4.1)}.items():
        s, d = C[k]["s"], C[k]["d"]
        for t0 in np.arange(s + a * d + .1, s + b * d, 1 / rate):
            add("step", t0, .9 if k != "run" else 1.3)
    for k in ("doors", "hall", "door", "run"):
        for t0 in flick_ticks(C[k]["s"], C[k]["e"]):
            add("tick", t0, .5)
    add("keys", C["key"]["s"] - .1, .6); add("creak", C["key"]["s"] + .15, .9)
    add("static", C["tv"]["s"] + .35 * 1, 1.0); add("glitch", C["tv"]["s"] + .35, .45)
    add("glitch", C["feed"]["s"], .4)
    add("click", C["panel"]["e"] - .8, .9)
    add("buzz", C["phone"]["s"] + .2, 1.0)
    for i, t0 in enumerate(np.arange(C["under"]["s"] + .45, C["under"]["s"] + 1.6, .42)):
        add("thump", t0, .7)
    add("swell", C["under"]["s"] + .2, 1.0)


def nightshift(C, M, tl, add):
    add("hit", C["store"]["s"] + .02, .5); add("bell", C["store"]["s"] + .4, .45)
    add("paper", C["list"]["s"] + .1, .7)
    for t0 in np.arange(C["coat"]["s"] + .15, C["coat"]["s"] + 3.9, .52):
        add("stepT", t0, .8)
    add("swell", C["sign"]["s"] - .35, 1.0); add("glitch", C["sign"]["s"] + 1.2, .4); add("buzzon", C["sign"]["s"] + 1.2, 1.0)
    add("glitch", C["cam4"]["s"] + .05, .35)
    add("heart", (C["cam4"]["s"] + 1.0, C["freeze"]["e"]), 1.0)
    add("beep", C["clock"]["s"] + 1.0, 1.0); add("switch", C["hide"]["s"] + .28, 1.0)
    add("bell1", C["once"]["s"] + .15, 1.0)
    for i, t0 in enumerate(np.arange(C["once"]["s"] + .7, C["once"]["e"] - .1, .56)):
        add("stepT", t0, .45 + .1 * i)
    add("bell", C["morning"]["s"] + .2, .7)
    add("scribble", (C["end"]["s"] + .7, C["end"]["s"] + 2.0), 1.0)


def downstairs(C, M, tl, add):
    add("hit", C["text1"]["s"] + .02, .5); add("buzz", C["text1"]["s"] + 1.3, 1.0)
    add("hum", (C["landing"]["s"] + .3, C["stop"]["s"] + .25), 1.0)
    for t0 in np.arange(C["stairs"]["s"] + .1, C["stairs"]["s"] + 1.6, .55):
        add("stepW", t0, .8)
    add("buzz", C["stairs"]["e"] - 1.3, 1.0)
    add("buzz", C["text2"]["s"] + .2, .7); add("buzz", C["text2"]["s"] + 1.55, .8)
    add("swell", C["shadow"]["s"] + .1, 1.0)
    for t0 in np.arange(C["runup"]["s"], C["runup"]["e"] + .2, .26):
        add("stepW", t0, 1.1)
    add("thud", C["hide"]["s"] + .4, 1.0)
    for i, t0 in enumerate(np.arange(C["slippers"]["s"] + .2, C["slippers"]["e"] - 1.2, .85)):
        add("stepW", t0, .5 + i * .1)
    add("creak", C["slippers"]["s"] + 1.2, .8)
    add("heart", (C["slippers"]["s"] + 1.0, C["text3"]["e"]), 1.0)
    add("buzz", C["text3"]["s"] + .1, .8); add("buzz", C["text3"]["s"] + 1.45, .6); add("buzz", C["text3"]["s"] + 2.05, .6)
    add("door", C["front"]["s"] + .3, 1.0)
    add("heart", (C["both"]["s"] + .3, C["end"]["s"] + 1.0), .9)


def lastbus(C, M, tl, add):
    add("beep", C["sign"]["s"] + .15, 1.0)
    add("bell1", C["button"]["s"] + 1.75, 1.0); add("beep", C["button"]["s"] + 1.8, .8)
    add("creak", C["turn"]["s"] + .5, .6); add("glitch", C["turn"]["s"] + 1.0, .5); add("click", C["turn"]["s"] + 1.25, .6)
    add("slide", C["doors"]["s"] + .2, 1.1)
    add("slide", C["away"]["s"], .9); add("rev", C["away"]["s"] + .5, 1.0)


def snowman(C, M, tl, add):
    add("swell", C["yard"]["s"] + .2, .6)
    for t0 in np.arange(C["build"]["s"] + .2, C["build"]["e"] - .3, .7):
        add("stepW", t0, .35)
    add("thump", C["wed"]["s"] + .55, 1.0); add("swell", C["wed"]["s"] + .4, .9)
    add("door", C["dad"]["s"] + .2, .5)
    add("click", C["phone"]["s"] + 1.7, 1.0); add("beep", C["phone"]["s"] + 1.8, .7)
    add("glitch", C["glitch"]["e"] - .9, 1.0); add("static", C["glitch"]["e"] - .8, .9)
    add("static", C["gone"]["s"], .6)
    for t0 in (.35, 1.25, 2.1, 2.9):
        add("drip", C["drip"]["s"] + t0, 1.1)
    for t0 in (.4, 1.7, 3.1):
        add("drip", C["puddle"]["s"] + t0, 1.0)
    add("creak", C["closet"]["s"] + .6, .9)
    add("drip", C["closet"]["s"] + 2.4, .8)


def present(C, M, tl, add):
    for t0 in np.arange(C["sneak"]["s"] + .35, C["sneak"]["e"] - 1.0, .62):
        add("stepW", t0, .5)
    for t0 in np.arange(C["sneak"]["s"] + .1, C["sneak"]["e"], 1.0):
        add("tick", t0, .7)
    for n in range(4):
        add("tick", C["count"]["s"] + .05 + n * .6, 1.2)
    add("paper", C["tagcu"]["s"] + .15, 1.0)
    add("breath", C["breathe"]["s"] + .35, 1.0)
    for t0 in np.arange(C["run"]["s"] + .05, C["run"]["e"], .24):
        add("stepW", t0, 1.15)
    add("door", C["run"]["e"] - .4, .7)
    for t0 in np.arange(C["twelve"]["s"] + .1, C["twelve"]["s"] + 1.7, .42):
        add("stepW", t0, .7); add("step", t0 + .2, .8)
    add("paper", C["paper"]["s"] + 1.55, 1.3); add("paper", C["paper"]["s"] + 1.85, 1.0)
    add("swell", C["paper"]["s"] + 1.2, 1.0)
    for i, t0 in enumerate((.3, 1.4, 2.6)):
        add("drip", C["prints"]["s"] + t0, .9 - i * .15)
    add("creak", C["room"]["s"] + .5, 1.0)


def grandma(C, M, tl, add):
    add("carol", (2.75, C["lean"]["s"] + 1.2), 1.0)               # Grandma's carols, coming through the phone
    add("swell", tl["fx"][0]["s"] - 2.32, .6)                     # lands just before she says "who's your tall friend?"
    add("creak", C["turn"]["s"] + .35, .7)
    for t0 in np.arange(C["walk"]["s"] + .2, C["walk"]["e"] - .5, .56):
        add("stepW", t0, .55)
    for t0 in (1.0, 2.15):
        add("switch", C["walk"]["s"] + t0, .8)
    fw = C["follow"]["s"]
    for t0 in np.arange(fw + .1, C["follow"]["e"] - 1.4, .56):     # my steps, and a heavier one just after each of mine
        add("stepW", t0, .5); add("thud", t0 + .27, .35)
    add("glitch", C["glitch"]["s"] + .35, .9); add("static", C["glitch"]["s"] + .4, .8)
    add("riser", C["self"]["s"] + .4, .8)
    add("swell", C["self"]["s"] + 2.6, 1.0)                        # he bends down into the picture


def morse_on(code, u, t0, loop_to=None):    # the on-intervals of a Morse string ("." one unit, "-" three, " " letter gap, "/" word gap)
    on, tq = [], 0.0
    for ch in code:
        if ch == ".": on.append((tq, tq + u)); tq += 2 * u
        elif ch == "-": on.append((tq, tq + 3 * u)); tq += 4 * u
        elif ch == " ": tq += 2 * u
        elif ch == "/": tq += 6 * u
    out, k = [], 0
    while True:
        for a, b in on:
            a2, b2 = t0 + k * tq + a, t0 + k * tq + b
            if loop_to is not None and a2 >= loop_to: return out
            out.append((a2, min(b2, loop_to) if loop_to else b2))
        if loop_to is None: return out
        k += 1


def lights(C, M, tl, add):
    sos = "... --- ... /"
    for a, b in morse_on(sos, .16, 0, C["lights"]["e"] - .1): add("tone", (a, b), 1.0); add("tick", a, .5)
    for a, b in morse_on(sos, .16, 0, C["morse"]["e"])[len(morse_on(sos, .16, 0, C["lights"]["e"] - .1)):]: add("tick", a, .25)
    for t0, t1 in ((5.32, 5.52), (6.09, 6.62)): add("click", t0, .7); add("tone", (t0, t1), .35); add("click", t1, .4)
    add("switch", 12.5, .5)
    for a, b in morse_on(sos, .16, 12.53, 13.8): add("tone", (a, b), .45); add("tick", a, .4)
    for s0, l in [(13.85, 0), (14.27, 0), (14.68, 0), (15.1, 1), (15.52, 1), (15.94, 1), (16.35, 0), (16.77, 0), (17.19, 0)]:
        add("tone", (s0, s0 + (.36 if l else .13)), .6); add("tick", s0, .5)
    add("swell", 17.14 - 2.15, .55)
    for a, b in morse_on(sos, .16, 17.9, C["sos"]["e"]): add("tone", (a, b), .3)
    add("keys", C["text"]["s"] + .45, .7); add("keys", C["text"]["s"] + 1.2, .5)
    add("buzz", tl["fx"][0]["s"] - 1.25, .7)
    sp = morse_on("-. --- - / -- .", .15, 25.95)
    for a, b in sp: add("tone", (a, b), .85); add("tick", a, .45)
    q, t0 = "-. --- - / -- .", 25.95
    tq, ends = 0.0, []
    for ch in q:
        if ch == ".": tq += .3
        elif ch == "-": tq += .6
        elif ch == " ": ends.append(t0 + tq - .15); tq += .3
        elif ch == "/": ends.append(t0 + tq - .15); tq += .9
    ends.append(t0 + tq - .15)
    for e in ends: add("scribble", (e + .05, e + .45), 1.0)
    add("swell", 31.555 - 2.15, .9)
    add("heart", (C["kiddo"]["s"] + 1.0, C["buzz"]["s"] + .6), .6)
    add("buzz", C["buzz"]["s"] + .75, 1.0)
    add("switch", 40.62, 1.0)
    add("riser", 41.2, .5); add("swell", 43.55 - 2.15, .7)
    add("heart", (C["glow"]["e"] - .4, C["end"]["e"] - .3), .7)


def card(C, M, tl, add):
    add("paper", C["card"]["s"] + .35, 1.0); add("paper", C["card"]["s"] + .95, .8); add("slide", C["card"]["s"] + 1.0, .5)
    add("swell", C["photo"]["s"] + .1 - 2.15, .55)
    add("paper", C["back"]["s"] + .15, .9)
    add("heart", (C["zoom"]["s"] + .8, C["end"]["s"] + 2.4), .7)
    add("riser", C["couch"]["s"] + .2, .55)
    add("swell", 41.97 - 2.15, .8)
    add("click", C["end"]["s"] + 2.55, .9); add("hit", C["end"]["s"] + 2.58, .35)


STORY = {
    "floor13": {"fn": floor13, "root": 40, "brand_from": "doors", "brand_off": ["panel", "phone"], "pulse": [("feed", "feed"), ("under", "under")],
                "beds": {"lift": "lift", "panel": "lift", "doors": "fluor", "hall": "fluor", "door": "fluor", "key": "fluor", "run": "fluor", "real": "fluor",
                         "door2": "fluor", "phone": "fluor", "under": "fluor", "end": "fluor", "inside": "room", "dinner": "room", "tv": "tv", "feed": "tv"},
                "whoosh": ["inside", "feed", "real", "end"]},
    "nightshift": {"fn": nightshift, "root": 38, "brand_off": ["freeze", "hide"], "pulse": [("sign", "sign")],
                   "beds": {"store": "outside", "never": "outside", "hide": "night", "once": "night", "monitor": "tv", "cam4": "tv"}, "bed0": "store",
                   "whoosh": ["list", "monitor", "clock", "morning", "end"]},
    "downstairs": {"fn": downstairs, "root": 39, "brand_off": [("text1", 3.0), "text2", "shadow", ("text3", 1.15)], "pulse": [("stop", "shadow")],
                   "beds": {"landing": "night", "hide": "room", "front": "night", "both": "room"}, "bed0": "room", "whoosh": ["text2", "runup", "front", "end"]},
    "lastbus": {"fn": lastbus, "root": 37, "endy": 1150, "brand_from": "stare", "brand_off": [], "pulse": [("turn", "driver"), ("window", "wave")],
                "beds": {"doors": "idle", "window": "night", "wave": "night", "away": "night"}, "bed0": "bus", "whoosh": ["stare", "turn", "doors", "away", "end"]},
    "snowman": {"fn": snowman, "root": 36, "brand_from": "build", "brand_off": ["glitch", "gone"], "pulse": [("wed", "tracks"), ("drip", "end")],
                "beds": {"phone": "room"}, "bed0": "outside", "whoosh": ["build", "wed", "phone", "drip", "closet", "end"]},
    "present": {"fn": present, "root": 38, "brand_from": "count", "brand_off": [], "pulse": [("breathe", "run"), ("paper", "room")],
                "beds": {"run": "night", "room": "night", "end": "night"}, "bed0": "fire", "whoosh": ["count", "run", "twelve", "paper", "end"]},
    "grandma": {"fn": grandma, "root": 38, "capy": 1390, "brand_from": "alone", "brand_off": ["lean", "past", "roommate", "self"],
                "pulse": [("past", "follow"), ("self", "end")], "beds": {"hall": "night", "walk": "night", "follow": "night"}, "bed0": "room",
                "whoosh": ["tree", "turn", "walk", "self", "end"]},
    "lights": {"fn": lights, "root": 37, "capy": 1420, "brand_from": "morse", "brand_off": ["text", "kiddo", "buzz"],
               "pulse": [("sos", "sos"), ("kiddo", "glow")], "beds": {"lights": "outside", "glow": "night", "end": "outside"}, "bed0": "room",
               "whoosh": ["morse", "text", "kiddo", "glow", "end"]},
    "card": {"fn": card, "root": 38, "capy": 1420, "brand_from": "photo", "brand_off": ["dad", "zoom"], "pulse": [("zoom", "us")],
             "beds": {"night": "tv"}, "bed0": "fire", "whoosh": ["photo", "eve", "night", "zoom", "end"]},
}


def score(tl, D):
    dur = tl["duration"]; N = int(dur * SR)
    C = {c["id"]: {**c, "d": c["e"] - c["s"]} for c in tl["cues"]}
    t = np.arange(N) / SR
    mus = np.zeros((N, 2)); amb = np.zeros((N, 2)); sfx = np.zeros((N, 2))
    r = D["root"]
    dr = sum(np.sin(2 * np.pi * mtof(r) * h * t + h) / h ** 1.3 for h in range(1, 7)) + .6 * np.sin(2 * np.pi * mtof(r + 6) * t)
    dr = lp(dr, 380) * (.65 + .35 * np.sin(2 * np.pi * t / 13)) * .05
    mus += np.stack([dr, np.roll(dr, 240)], 1)
    prog = [[r + 12, r + 15, r + 19], [r + 11, r + 14, r + 18], [r + 8, r + 12, r + 15], [r + 7, r + 10, r + 14]]
    for k, c0 in enumerate(np.arange(0, dur, 6.0)):
        d = min(6.6, dur - c0); n = int(d * SR); ts = np.arange(n) / SR
        x = sum(np.sin(2 * np.pi * mtof(m) * (1 + dt) * h * ts + h) / h ** 1.5 for m in prog[k % 4] for dt in (-.003, .004) for h in range(1, 4))
        x = lp(x, 850) * np.clip(np.minimum(ts / 2.0, (d - ts) / 2.0), 0, 1) * .014
        put(mus, np.stack([x, np.roll(x, 300)], 1), c0)
    beats = []
    for a, b in D["pulse"]:
        beats.append((C[a]["s"], C[b]["e"]))
    def heart(a, b, g=1.0):
        for t0 in np.arange(a, b - .3, .82):
            for k, dt in enumerate((0, .19)):
                n = int(.3 * SR); ts = np.arange(n) / SR
                put(mus, np.sin(2 * np.pi * (52 - k * 6) * ts) * np.exp(-ts * 16) * (.34 - k * .1) * g, t0 + dt)
    for a, b in beats:
        heart(a, b)
    MEL = [76, 74, 71, 74, 76, 79, 77, 76]
    for i, m in enumerate(MEL[:6]):
        put(mus, mbox(m - 12, vel=.75), .2 + i * .4, 1, (i % 3 - 1) * .3)
    for i, m in enumerate(MEL):
        put(mus, mbox(m - 12, vel=.9), C["end"]["s"] + .2 + i * .46, 1, (i % 3 - 1) * .3)
    # rooms, switched shot by shot with short crossfades
    kinds = {}
    for c in tl["cues"]:
        kinds.setdefault(D["beds"].get(c["id"], D.get("bed0", "room")), []).append(c)
    for kind, cs in kinds.items():
        m = np.zeros(N)
        for c in cs:
            m[int(c["s"] * SR): int(c["e"] * SR)] = 1
        m = np.convolve(m, np.ones(int(.12 * SR)) / int(.12 * SR), mode="same")
        x = hum_room(N, kind) * m
        amb += np.stack([x, np.roll(x, 173)], 1)
    S = {"hit": smp("impact-bass-1"), "hit2": smp("impact-bass-2"), "glitch": smp("glitch-1"), "click": smp("click"), "keys": smp("key-press"),
         "whoosh": smp("whoosh-short"), "riser": smp("riser"), "ping": smp("notification")}
    def add(kind, at, g=1.0):
        if kind == "hit": put(sfx, S["hit"], at, .7 * g)
        elif kind == "ding": put(sfx, ding(), at, g)
        elif kind == "slide": put(sfx, slide(), at, g)
        elif kind == "step": put(sfx, step(.55 * g), at + RNG.uniform(-.02, .02), 1, RNG.uniform(-.15, .15))
        elif kind == "stepT": put(sfx, step(.5 * g, .8), at, 1, RNG.uniform(-.2, .2))
        elif kind == "stepW": put(sfx, step(.7 * g, .35) + creak(.2, 400) * .6 * g, at, 1, RNG.uniform(-.2, .2))
        elif kind == "tick": n = int(.06 * SR); put(sfx, hp(noise(n), 2500) * env(n, .001, .012) * .5 * g, at, 1, .2)
        elif kind == "keys": put(sfx, S["keys"][: int(.6 * SR)], at, .5 * g); put(sfx, S["click"], at + .45, .5 * g)
        elif kind == "creak": put(sfx, creak(1.2), at, g)
        elif kind == "static": put(sfx, static(.75), at, g)
        elif kind == "glitch": put(sfx, S["glitch"], at, g)
        elif kind == "click": put(sfx, S["click"], at, g)
        elif kind == "buzz": put(sfx, buzz(), at, g); put(sfx, S["ping"], at + 1.2, .25 * g)
        elif kind == "thump": put(sfx, thump(g), at)
        elif kind == "swell":
            n = int(2.2 * SR); ts = np.arange(n) / SR
            x = lp(noise(n), 260, 3) * (ts / 2.2) ** 2 * .9 + sum(np.sin(2 * np.pi * mtof(r - 12 + i) * ts) for i in (0, 1)) * (ts / 2.2) ** 3 * .05
            put(sfx, x * np.clip((2.2 - ts) / .1, 0, 1), at, g); put(sfx, S["hit2"], at + 2.15, .45 * g)
        elif kind == "bell": put(sfx, bell(2), at, g)
        elif kind == "bell1": put(sfx, bell(1), at, g)
        elif kind == "paper": n = int(.5 * SR); put(sfx, bp(noise(n), 1500, 7000) * env(n, .05, .12) * .14 * g, at)
        elif kind == "buzzon":
            n = int(2.6 * SR); ts = np.arange(n) / SR
            x = (sum(np.sin(2 * np.pi * 120 * h * ts) / h for h in range(1, 8)) * .02 + hp(noise(n), 3000) * (RNG.random(n) < .002) * .6) * np.clip(ts / .05, 0, 1) * np.exp(-ts / 2.5)
            put(sfx, x, at, g)
        elif kind == "switch": put(sfx, S["click"], at, 1.0 * g); put(sfx, S["hit2"], at + .05, .35 * g)
        elif kind == "hum":
            a, b = at; n = int((b - a) * SR); ts = np.arange(n) / SR
            notes = [67, 69, 71, 69, 67, 64, 67, 69, 67]
            f = np.array([mtof(notes[min(len(notes) - 1, int(x / .55) % len(notes))]) for x in ts[:: 480]]); f = np.repeat(f, 480)[:n]
            ph = 2 * np.pi * np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 5 * ts))) / SR
            x = lp(np.sin(ph) + .4 * np.sin(2 * ph) + .2 * np.sin(3 * ph), 900) * np.clip(np.minimum(ts / .3, (b - a - ts) / .05), 0, 1)
            x = fftconvolve(x, noise(int(.6 * SR)) * np.exp(-np.arange(int(.6 * SR)) / SR / .18) * .05)[:n]
            put(sfx, x * .05 * g, a, 1, .25)
        elif kind == "heart": heart(at[0], at[1], g)
        elif kind == "riser": put(sfx, S["riser"], at, .45 * g)
        elif kind == "tone":                   # one Morse flash as a soft radio beep
            a, b = at; n = int((b - a) * SR); ts = np.arange(n) / SR
            x = (np.sin(2 * np.pi * 660 * ts) + .25 * np.sin(2 * np.pi * 1320 * ts)) * np.clip(np.minimum(ts / .006, (b - a - ts) / .012), 0, 1)
            put(sfx, x * .07 * g, a, 1, .15)
        elif kind == "carol":                  # Silent Night on a music box, through a phone speaker
            a, b = at; n = int((b - a) * SR); x = np.zeros(n + int(3 * SR)); bt = .42; tq = 0.0
            for m, d in [(67, 1.5), (69, .5), (67, 1), (64, 3), (67, 1.5), (69, .5), (67, 1), (64, 3), (74, 2), (74, 1), (71, 3), (72, 2), (72, 1), (67, 3)]:
                if tq * bt < b - a - .3:
                    i0 = int(tq * bt * SR); y = mbox(m, 2.0, .8)[: len(x) - i0]; x[i0:i0 + len(y)] += y
                tq += d
            x = np.tanh(bp(x, 450, 3200, 3) * 3) * .3 * np.clip(np.minimum(np.arange(len(x)) / SR / .4, (b - a - np.arange(len(x)) / SR) / .8), 0, 1)
            put(sfx, x * .32 * g, a, 1, -.15)
        elif kind == "breath":                 # something breathing inside a box: a slow, low in-and-out, twice
            for k, t1 in enumerate((0, 1.25)):
                n = int(1.1 * SR); ts = np.arange(n) / SR
                x = bp(noise(n), 180, 900, 3) * np.sin(np.pi * ts / 1.1) ** 2 * (.9 if k == 0 else .7)
                put(sfx, x * .55 * g, at + t1, 1, .1)
        elif kind == "rev":                    # the engine pulling away: a rising growl
            n = int(3.0 * SR); ts = np.arange(n) / SR
            f = 38 + 50 * (ts / 3.0) ** .7; ph = 2 * np.pi * np.cumsum(f) / SR
            x = lp(sum(np.sin(h * ph) / h for h in range(1, 7)), 600) * np.clip(np.minimum(ts / .2, (3.0 - ts) / .6), 0, 1) * .12
            put(sfx, x * g, at)
        elif kind == "drip":
            n = int(.25 * SR); ts = np.arange(n) / SR
            f = 900 * np.exp(-ts * 9) + 500; x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-ts * 22) * .18
            put(sfx, x * g, at, 1, RNG.uniform(-.3, .3))
        elif kind == "thud": n = int(.5 * SR); put(sfx, lp(noise(n), 150, 4) * env(n, .005, .09) * 2.0 * g, at)
        elif kind == "door": put(sfx, creak(1.4, 170), at, g); put(sfx, thump(.8), at + 1.3)
        elif kind == "beep":
            for k in range(2):
                n = int(.07 * SR); ts = np.arange(n) / SR; put(sfx, np.sin(2 * np.pi * 2093 * ts) * np.clip(np.minimum(ts / .004, (.07 - ts) / .004), 0, 1) * .09 * g, at + k * .13)
        elif kind == "scribble":
            a, b = at; n = int((b - a) * SR); ts = np.arange(n) / SR
            env_s = (np.sin(2 * np.pi * 7 * ts + 3 * np.sin(2 * np.pi * 1.3 * ts)) > -.2).astype(float); env_s = lp(env_s, 40)
            put(sfx, bp(noise(n), 2500, 7000) * env_s * .05 * g, a, 1, -.1)
    D["fn"](C, {}, tl, add)
    for o in tl["ov"]:
        if o["kind"] == "stamp":
            put(sfx, S["hit"], o["s"] + .02, .55)
        if o["kind"] == "fact":
            put(sfx, S["hit2"], o["s"] + .02, .45); put(sfx, S["whoosh"], o["s"] - .12, .3)
    for k in D["whoosh"]:
        if k in C:
            put(sfx, S["whoosh"], C[k]["s"] - .15, .32)
    return mus, amb, sfx


def voices(tl, key, N):
    """The story's other voices: near (dry, a little room), far (down a hall: dark, roomy), deep (low and close)."""
    out = np.zeros((N, 2))
    ir_room = noise(int(.9 * SR)) * np.exp(-np.arange(int(.9 * SR)) / SR / .22)
    for f in tl.get("fx", []):
        x, sr = sf.read(os.path.join(ROOT, "out", key, f["file"]), dtype="float64")
        x = x / (np.max(np.abs(x)) + 1e-9)
        if f["proc"] == "far":
            x = lp(hp(x, 250), 2600); wet = fftconvolve(x, ir_room)[: len(x) + int(.9 * SR)] * .05; x = np.pad(x, (0, len(wet) - len(x))) * .55 + wet
        elif f["proc"] == "phone":             # Grandma, through the phone: band-limited, a little crunchy, no room
            x = np.tanh(bp(x, 340, 3400, 3) * 2.2) / np.tanh(2.2) * 2.0
        elif f["proc"] == "deep":
            x = lp(x, 3200); wet = fftconvolve(x, ir_room * .6)[: len(x) + int(.9 * SR)] * .025; x = np.pad(x, (0, len(wet) - len(x))) + wet
        else:
            wet = fftconvolve(x, ir_room * .5)[: len(x) + int(.9 * SR)] * .02; x = np.pad(x, (0, len(wet) - len(x))) + wet
        put(out, x * .32 * f["gain"], f["s"], 1, f.get("pan", 0))
    return out


def mix_audio(tl, D, key):
    out = os.path.join(ROOT, "out", key)
    vo, vsr = sf.read(os.path.join(out, "voice.wav"), dtype="float64")
    assert vsr == SR
    mus, amb, sfx = score(tl, D)
    N = len(mus)
    vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
    fx = voices(tl, key, N)
    hop = SR // 100; nf = N // hop
    lev = np.sqrt(np.mean(vo[: nf * hop].reshape(nf, hop) ** 2, axis=1))
    gate = np.convolve((lev > .012).astype(float), np.ones(30) / 30, mode="same")
    gate = np.pad(np.clip(np.repeat(gate, hop), 0, 1), (0, N - nf * hop))[:N]
    m = mus * (1 - .55 * gate)[:, None] + amb * (1 - .4 * gate)[:, None] + sfx * (1 - .25 * gate)[:, None] + np.stack([vo, vo], 1) * 1.05 + fx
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
HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Brand,JetBrains Mono,30,&H00F2F2F2,&H00F2F2F2,&H00000000,&H00000000,1,0,0,0,100,100,6,0,1,0,0,5,60,60,0,1
Style: Tag,JetBrains Mono,26,&H003FD2FF,&H003FD2FF,&H00000000,&H00000000,1,0,0,0,100,100,5,0,1,0,0,5,60,60,0,1
Style: Cap,Manrope,68,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,6,2,5,70,70,0,1
Style: Voice,Instrument Serif,76,&H00C8B4FF,&H00C8B4FF,&H00000000,&H96000000,0,1,0,0,100,100,0,0,1,5,2,5,70,70,0,1
Style: Hook,Manrope,120,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,1,0,1,8,3,5,60,60,0,1
Style: Stamp,Manrope,140,&H003A3AE8,&H003A3AE8,&H003A3AE8,&H00000000,1,0,0,0,100,100,6,0,1,0,0,5,60,60,0,1
Style: Big,Manrope,150,&H003FD2FF,&H003FD2FF,&H00000000,&H96000000,1,0,0,0,100,100,2,0,1,8,3,5,60,60,0,1
Style: Sub,Manrope,44,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,1,0,1,5,2,5,60,60,0,1
Style: Label,JetBrains Mono,30,&H00FFFFFF,&H00FFFFFF,&H90000000,&H90000000,1,0,0,0,100,100,5,0,3,12,0,7,60,60,0,1
Style: EndQ,Instrument Serif,100,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,1,0,0,100,100,0,0,1,5,3,5,70,70,0,1
Style: EndF,Manrope,48,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,5,2,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def phrases(words):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 4 or re.search(r"[.?!,:]$", w["w"]) or (len(cur) >= 3 and len(" ".join(x["w"] for x in cur)) > 18):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def write_ass(tl, D, path):
    ev = []
    E = lambda a, b, st, txt, layer=0: ev.append(f"Dialogue: {layer},{at(a)},{at(b)},{st},,0,0,0,,{txt}")
    dur, end_at = tl["duration"], tl["end_at"]
    CS = {c["id"]: c for c in tl["cues"]}
    segs = [[CS[D["brand_from"]]["s"] if D.get("brand_from") else 0, end_at - .1]]   # off while a shot needs the top of frame
    for k in D.get("brand_off", []):               # a cue id, or (cue id, seconds in) to go off partway through the shot
        k, off = (k, 0) if isinstance(k, str) else k
        a, b = CS[k]["s"] + off, CS[k]["e"]; seg = segs[-1]
        if seg[0] < a < seg[1]:
            segs[-1] = [seg[0], a]; segs.append([b, seg[1]])
        elif a <= seg[0] < b:                        # a shot right after one already off: start the header after it
            segs[-1] = [b, seg[1]]
    for a, b in segs:
        E(a, b, "Brand", r"{\pos(540,282)\fad(250,200)}AFTERDARK BLOCKS")
        E(a, b, "Tag", r"{\pos(540,322)\fad(250,200)}" + f"{tl['file']}  ·  {tl['title'].upper()}")
    cy = D.get("capy", 1330)
    last = len(tl["lines"]) - 1
    for li in range(last):
        ws = [w for w in tl["words"] if w["line"] == li]
        ps = phrases(ws)
        for pi, ph in enumerate(ps):
            nxt = ps[pi + 1][0]["s"] if pi + 1 < len(ps) else ph[-1]["e"] + .2
            for wi, w in enumerate(ph):
                a = w["s"]; b = ph[wi + 1]["s"] if wi + 1 < len(ph) else min(nxt, ph[-1]["e"] + .35)
                txt = " ".join((r"{\c" + YEL + "}" + x["w"] + r"{\c" + WHITE + "}") if x is w else x["w"] for x in ph)
                pop = r"\fscx106\fscy106\t(0,90,\fscx100\fscy100)" if wi == 0 else ""
                E(a, b, "Cap", r"{\pos(540," + str(cy) + ")" + pop + "}" + txt, 2)
    for f in tl.get("fx", []):
        E(f["s"], f["e"] + .3, "Voice", r"{\pos(540," + str(cy + 10 + (90 if f.get("pan", 0) > 0 else 0)) + r")\fad(120,150)}" + "\u201c" + f["text"] + "\u201d", 2)
    for o in tl["ov"]:
        a, b, k, tx = o["s"], o["e"], o["kind"], o["text"]
        if k == "hook":
            y = o.get("y", 820)
            E(a, b - .05, "Hook", r"{\pos(540," + str(y) + r")\fscx150\fscy150\alpha&HFF&\t(0,160,\fscx100\fscy100\alpha&H00&)\fad(0,150)}" + r"\N".join(tx.rsplit(" ", 1)) if len(tx) > 12 else
              r"{\pos(540," + str(y) + r")\fscx150\fscy150\alpha&HFF&\t(0,160,\fscx100\fscy100\alpha&H00&)\fad(0,150)}" + tx, 3)
        elif k == "stamp":
            sc = min(1.0, 880 / (len(tx) * 100 + 70))          # long stamps shrink to fit inside the side margins
            w = int((len(tx) * 100 + 70) * sc); h = int(180 * sc); sy = o.get("y", 760)
            box = rf"{{\an5\pos(540,{sy})\frz-8\p1\bord8\3c{RED}\1c&H0A0A0A&\1a&H5A&\shad0\fscx165\fscy165\t(0,130,\fscx100\fscy100)\fad(110,160)}}m 0 0 l {w} 0 l {w} {h} l 0 {h}{{\p0}}"
            E(a, b, "Stamp", box, 4)
            E(a, b, "Stamp", rf"{{\an5\pos(540,{sy + 4})\frz-8\fs{round(140 * sc)}\c{RED}\fscx165\fscy165\alpha&HFF&\t(0,130,\fscx100\fscy100\alpha&H00&)\fad(0,160)}}" + tx, 4)
        elif k == "label":
            E(a, b, "Label", r"{\pos(80,380)\fad(150,150)}" + tx, 3)
        elif k == "fact":
            y = o.get("y", 520)
            E(a, b, "Big", r"{\pos(540," + str(y) + r")\fscx140\fscy140\alpha&HFF&\t(0,140,\fscx100\fscy100\alpha&H00&)\fad(0,150)}" + tx, 3)
            if o.get("sub"):
                E(a + .1, b, "Sub", r"{\pos(540," + str(y + 105) + r")\fad(150,150)}" + o["sub"], 3)
    q = tl["lines"][-1]["text"]
    ey = D.get("endy", 430)
    E(end_at - .05, dur, "EndQ", r"{\an5\pos(540," + str(ey) + r")\p1\bord0\shad0\1c&H000000&\1a&H70&\blur40\fad(250,0)}m 0 0 l 940 0 l 940 190 l 0 190{\p0}", 3)
    E(end_at - .05, dur, "EndQ", r"{\pos(540," + str(ey) + r")\fscx110\fscy110\alpha&HFF&\t(0,220,\fscx100\fscy100\alpha&H00&)}" + q, 4)
    E(end_at + 1.0, dur, "EndF", r"{\pos(540,1400)\fad(250,0)}Follow @nxtlvlafterdark", 4)
    E(end_at + 1.2, dur, "Brand", r"{\pos(540,1462)\fad(250,0)}FOR MORE STORIES", 4)
    open(path, "w").write(HEAD + "\n".join(ev) + "\n")
    return len(ev)


def main(key):
    tl = json.load(open(os.path.join(ROOT, "out", key, "timeline.json")))
    D = STORY[key]
    out = os.path.join(ROOT, "out", key)
    frames = os.path.join(out, "frames")
    n = len([f for f in os.listdir(frames) if f.endswith(".jpg") and not f.endswith(".tmp.jpg")])
    need = round(tl["duration"] * FPS)
    assert n >= need, f"{n} of {need} frames rendered"
    wav = mix_audio(tl, D, key)
    ass = os.path.join(out, "overlay.ass")
    ne = write_ass(tl, D, ass)
    os.makedirs(os.path.join(ROOT, "renders"), exist_ok=True)
    mp4 = os.path.join(ROOT, "renders", f"afterdark_blocks-{key}_reels_9x16.mp4")
    print(f"{key}: {tl['duration']:.1f} s, {need} frames, {ne} overlay events -> {mp4}")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", os.path.join(frames, "f%05d.jpg"), "-i", wav,
                    "-vf", f"ass={ass}:fontsdir={FONTS},format=yuv420p", "-frames:v", str(need),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-maxrate", "10M", "-bufsize", "20M", "-profile:v", "high",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", mp4], check=True)
    print("ok", os.path.getsize(mp4) // 1024, "KB")


if __name__ == "__main__":
    main(sys.argv[1])
