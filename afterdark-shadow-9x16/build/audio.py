"""Score, sound design and the mastered mix for The Shadow (AFTERDARK FILES No. 01).

python3 build/audio.py      (from the project root, after build/voice.py and build/generate.py; needs numpy, scipy,
soundfile, ffmpeg)

Music: an original music-box lullaby composed here in code (no licence needed): a music box, a soft pad, plucks and a
low drone, following the story's sections (wistful, night, play, years, quiet, the twist, the flashback, the truck,
the reunion, the end). SFX: synthesized (crickets, wind, the truck, a door, taps, the card's ticks and stamp) plus a
few hits from HyperFrames' bundled library (Pixabay Content License: commercial use, no credit needed;
.claude/skills/media-use/audio/assets/sfx/CREDITS.md). Music and SFX duck under the narration.
Writes assets/audio/mix.wav, mastered to -14 LUFS integrated, -1.5 dBTP.
"""
import json
import os
import subprocess

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CT = json.load(open(os.path.join(ROOT, "build", "cues.json")))
P = CT["P"]
SH = dict((k, v) for k, v in CT["shots"])
END = CT["end"]
SR = 48000
N = int(END * SR)
rng = np.random.default_rng(11)
LIB = os.path.join(os.path.dirname(ROOT), ".claude", "skills", "media-use", "audio", "assets", "sfx")


def s(i, j=0):
    return P[i][j][0]


def e(i, j=-1):
    return P[i][j][1]


MUS = np.zeros((N, 2))
SFX = np.zeros((N, 2))


def put(buf, x, t, g=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= N or len(x) == 0:
        return
    if i < 0:
        x, i = x[-i:], 0
    x = x[: N - i]
    if x.ndim == 1:
        buf[i:i + len(x), 0] += x * g * np.sqrt(.5 * (1 - pan))
        buf[i:i + len(x), 1] += x * g * np.sqrt(.5 * (1 + pan))
    else:
        buf[i:i + len(x)] += x * g


def lp(x, f, o=2):
    return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x, axis=0)


def hp(x, f, o=2):
    return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x, axis=0)


def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x, axis=0)


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env(n, a, r):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)


# ---------------------------------------------------------------- instruments
def mbox(m, d=1.6, vel=1.0, detune=0.0):
    """A music-box tine: a bright, slightly inharmonic bell with a short tick."""
    f = mtof(m) * (1 + detune)
    n = int(d * SR); t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * t) * np.exp(-t / .9) + .35 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t / .25)
         + .12 * np.sin(2 * np.pi * f * 5.43 * t) * np.exp(-t / .08))
    x[: int(.002 * SR)] *= np.linspace(0, 1, int(.002 * SR))
    tick = hp(rng.standard_normal(int(.006 * SR)), 3000) * .15
    x[: len(tick)] += tick
    return x * vel * .32


def pad(ms, d, a=1.2, r=1.4, bright=1800, g=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for m in ms:
        for dt in (-.004, .0, .005):
            f = mtof(m) * (1 + dt)
            x += sum(np.sin(2 * np.pi * f * h * t + h) / h ** 1.3 for h in range(1, 6))
    x = lp(x, bright) / (len(ms) * 3)
    shape = np.minimum(1, t / a) * np.minimum(1, (d - t) / r)
    return x * np.clip(shape, 0, 1) * g * .5


def pluck(m, d=.7, g=1.0):
    f = mtof(m); n = int(d * SR); L = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, L); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % L]
        buf[i % L] = .5 * (buf[i % L] + buf[(i + 1) % L]) * .996
    return lp(out, 3500) * g * .35


def drone(m, d, g=1.0, a=1.5, r=1.5):
    n = int(d * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * mtof(m) * t) + .5 * np.sin(2 * np.pi * mtof(m + 7) * t) + .2 * np.sin(2 * np.pi * mtof(m - 12) * t)
    return x * np.clip(np.minimum(t / a, (d - t) / r), 0, 1) * g * .18


def stereo(x, w=.6, delay=.011):
    d = int(delay * SR)
    r = np.concatenate([np.zeros(d), x])[: len(x)]
    return np.stack([x, x * (1 - w) + r * w], 1)


# ---------------------------------------------------------------- the score
A3, C4, D4, E4, F4, G4, A4, B4, C5, D5, E5, F5, G5, A5 = 57, 60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81
# a lullaby in A minor: (beat, midi, beats)
MEL = [(0, E5, 1), (1, C5, .5), (1.5, D5, .5), (2, E5, 1), (3, A4, 1), (4, F5, 1), (5, E5, .5), (5.5, D5, .5), (6, C5, 2),
       (8, D5, 1), (9, B4, .5), (9.5, C5, .5), (10, D5, 1), (11, G4, 1), (12, E5, 1.5), (13.5, D5, .5), (14, C5, 1), (15, A4, 1)]
CH_MIN = [[45, 57, 60, 64], [41, 57, 60, 65], [48, 55, 60, 64], [43, 55, 59, 62]]        # Am F C G
CH_DARK = [[45, 57, 60, 64], [40, 55, 59, 64], [41, 57, 60, 65], [40, 56, 59, 64]]       # Am Em F E
CH_WARM = [[41, 57, 60, 65], [43, 55, 59, 62], [48, 55, 60, 64], [48, 52, 55, 60]]       # F G C C


def melody(t0, t1, bpm, vel=1.0, oct=0, every=1, warble=0.0, start=0):
    b = 60 / bpm
    k = start
    while True:
        cycle, idx = divmod(k, len(MEL))
        beat, m, ln = MEL[idx]
        t = t0 + (cycle * 16 + beat) * b
        if t >= t1:
            break
        if idx % every == 0:
            x = mbox(m + 12 * oct, 1.8, vel * (.85 + .15 * np.sin(k)), detune=warble * np.sin(k * 1.7))
            if warble:
                tt = np.arange(len(x)) / SR
                x = x * (1 + .25 * np.sin(2 * np.pi * 5.5 * tt))
            put(MUS, stereo(x, .5), t, 1.0)
        k += 1


def chords(t0, t1, prog, bar, g=1.0, bright=1600):
    t, i = t0, 0
    while t < t1 - .1:
        d = min(bar, t1 - t) + .6
        put(MUS, stereo(pad(prog[i % len(prog)][1:], d, a=.5, r=.7, bright=bright, g=g)), t, 1.0)
        put(MUS, stereo(drone(prog[i % len(prog)][0], d, g=.55 * g, a=.3, r=.6), .2), t, 1.0)
        t += bar; i += 1


BPM = 84
BEAT = 60 / BPM
# 1. sunset and the tests: wistful music box over Am F C G
chords(0, SH["nightW"], CH_MIN, BEAT * 4, g=.8)
melody(0.0, SH["nightW"] - .2, BPM, vel=.9)
# 2. night: a held chord, the music box rests
put(MUS, stereo(pad([57, 60, 64, 69], SH["getup"] - SH["nightW"] + 1.0, a=.8, r=1.0, bright=900, g=.9)), SH["nightW"], 1.0)
put(MUS, stereo(drone(45, SH["getup"] - SH["nightW"] + 1.0, g=.6)), SH["nightW"], 1.0)
# 3. they get up and play: plucks, the melody brighter, an octave up
chords(SH["getup"], SH["years"], CH_MIN, BEAT * 4 * 84 / 104, g=.7, bright=2400)
melody(SH["getup"] + .1, SH["years"], 104, vel=.85, oct=0)
for k in range(int((SH["years"] - SH["getup"]) / (60 / 208))):
    t = SH["getup"] + .1 + k * 60 / 208
    if k % 2 == 0:
        put(MUS, stereo(pluck([45, 52, 57, 64][(k // 2) % 4] + 12, .5, .8), .4), t, 1.0)
# 4. four years: the fullest, warm, a soft pulse
chords(SH["years"], SH["ask"], CH_WARM, (SH["ask"] - SH["years"]) / 4, g=.85, bright=2600)
melody(SH["years"], SH["ask"] - .1, 104, vel=1.0, start=8)
for k in range(int((SH["ask"] - SH["years"]) / (60 / 104))):
    t = SH["years"] + k * 60 / 104
    n = int(.25 * SR); tt = np.arange(n) / SR
    put(MUS, np.sin(2 * np.pi * (55 + 40 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9) * .35, t, 1.0)
# 5. the question and the quiet: a thin high note, then almost nothing
put(MUS, stereo(pad([69, 76], SH["rule"] - SH["ask"] + .5, a=.6, r=1.5, bright=1200, g=.6)), SH["ask"], 1.0)
put(MUS, stereo(drone(45, SH["twist"] - SH["ask"] + 1, g=.5, a=1, r=1)), SH["ask"], 1.0)
# 6. the rule and the twist: low drone, the riser, the hit, then the lullaby slow and dark
put(MUS, stereo(drone(40, SH["moved"] - SH["rule"] + .5, g=.8, a=.3)), SH["rule"], 1.0)
chords(s(9, 1) - .05, SH["moved"], CH_DARK, 1.2, g=.9, bright=1400)
melody(s(9, 1) - .05, SH["moved"] - .1, 66, vel=1.0, every=1)
# 7. the flashback: a warbling, faraway music box
melody(SH["moved"] + .05, SH["truck"], 92, vel=.55, warble=.006, start=4)
put(MUS, stereo(lp(pad([57, 60, 64], SH["truck"] - SH["moved"] + .3, a=.3, r=.4, bright=800, g=.7), 900)), SH["moved"], 1.0)
# 8. tonight: a low pulse under the truck
for k in range(int((SH["reunion"] - SH["truck"]) / BEAT)):
    t = SH["truck"] + k * BEAT
    n = int(.4 * SR); tt = np.arange(n) / SR
    put(MUS, np.sin(2 * np.pi * 49 * tt) * np.exp(-tt * 6) * .3, t, 1.0)
put(MUS, stereo(pad([52, 57, 60], SH["reunion"] - SH["truck"] + .5, a=1.5, r=.5, bright=700, g=.8)), SH["truck"], 1.0)
# 9. the reunion and the end: warm, resolving to C major, the lullaby one last time
chords(SH["reunion"], END, CH_WARM, (SH["outro"] - SH["reunion"]) / 2, g=1.0, bright=2600)
melody(SH["reunion"] + .2, END - 1.0, 84, vel=1.0, start=0)
MUS[int((END - 1.2) * SR):] *= np.linspace(1, 0, N - int((END - 1.2) * SR))[:, None] ** 1.5


# ---------------------------------------------------------------- sound design
def smp(name, a=0.0, b=None):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(LIB, name + ".mp3"), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    x = x / (np.max(np.abs(x)) + 1e-9) * .5
    return x[int(a * SR):int(b * SR) if b else None]


def noise(d, lo, hi, g=1.0, fade=.3):
    n = int(d * SR); t = np.arange(n) / SR
    return bp(rng.standard_normal(n), lo, hi) * np.minimum(1, t / fade) * np.minimum(1, (d - t) / fade) * g


def crickets(d, g=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for c, (f, rate, ph) in enumerate([(4300, 2.1, 0), (4700, 1.7, 1.3), (3900, 2.6, 2.2)]):
        chirp = (np.sin(2 * np.pi * 60 * t) > .3) * (np.sin(2 * np.pi * rate * t + ph) > .5)
        x += np.sin(2 * np.pi * f * t) * lp(chirp.astype(float), 300) * (.6 if c else 1)
    return x * g * .05


def tap(f=180, d=.12, g=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 40) + bp(rng.standard_normal(n), 800, 3000) * np.exp(-t * 80) * .3) * g


def thud(g=1.0):
    n = int(.35 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (70 + 60 * np.exp(-t * 25)) * t) * np.exp(-t * 10) + bp(rng.standard_normal(n), 200, 1500) * np.exp(-t * 40) * .4) * g


nightA, nightB = SH["street"], SH["moved"]
put(SFX, stereo(crickets(SH["flash"] - nightA + .3, .8)), nightA, 1.0)
put(SFX, stereo(crickets(SH["sun"] - 0 + .2, .5)), 0, .7)                               # dusk crickets, faint
put(SFX, stereo(crickets(nightB - SH["nothing"], 1.0)), SH["nothing"], 1.0)
put(SFX, stereo(crickets(END - SH["truck"], .9)), SH["truck"], 1.0)
put(SFX, stereo(noise(SH["getup"] - SH["nightW"] + .5, 200, 900, .05, .6)), SH["nightW"], 1.0)   # night wind
put(SFX, stereo(noise(SH["sun"] + .2, 150, 700, .03, .3)), 0, 1.0)
# the case-file card: a tick per cross, the stamp on "Nothing"
for k in range(3):
    put(SFX, tap(1400, .06, .5), P[1][k][1] - .12, 1.0, .2)
put(SFX, thud(.9), s(1, 3), 1.0)
# cuts: soft whooshes on the big ones
ws = smp("whoosh-short")
for key in ["sun", "nightW", "getup", "years", "ask", "moved", "truck", "reunion"]:
    put(SFX, ws, SH[key] - .12, .35, -.2)
# they get up: a soft reverse swell per shadow, a sparkle as the eyes open
for i, d in enumerate([0, .22, .38, .12, .3]):
    r0 = s(3, 0) + .05 + d
    sw = noise(.65, 300, 2200, .12, .2) * np.linspace(0, 1, int(.65 * SR)) ** 2
    put(SFX, sw, r0, 1.0, -.4 + i * .2)
put(SFX, smp("sparkle"), s(3, 0) + .6, .25, .1)
# play: ball taps
for k in range(5):
    put(SFX, tap(120, .1, .5), SH["play"] + .25 + k * .28, 1.0, (k % 2 - .5) * .4)
# they see him: one soft chime; the wave: a little sparkle
put(SFX, smp("chime"), s(4, 0) + .4, .22, 0)
put(SFX, smp("sparkle"), s(4, 1) + .2, .22, .2)
# years: a pop per year
pop = smp("pop")
for k in range(4):
    put(SFX, pop, SH["years"] + .1 + k * (SH["ask"] - SH["years"] - .2) / 4, .3, 0)
# the rule: a low boom; the twist: riser into the bass hit when his eyes open
put(SFX, thud(.6), s(8) - .02, 1.0)
riser = smp("riser")
put(SFX, riser[-int(min(len(riser) / SR, 2.4) * SR):], s(9, 1) - 2.4, .4, 0)
put(SFX, smp("impact-bass-1"), s(9, 1) - .05, .75, 0)
# the truck: engine, brakes, the door
n = int((SH["reunion"] - SH["truck"] + 1.5) * SR); tt = np.arange(n) / SR
eng = (np.sin(2 * np.pi * 38 * tt) + .5 * np.sin(2 * np.pi * 76 * tt)) * (1 + .3 * np.sin(2 * np.pi * 9 * tt)) + lp(rng.standard_normal(n), 300) * 2
vol = np.interp(tt + SH["truck"], [SH["truck"], s(11, 0) + 1.0, s(11, 0) + 2.0, SH["out"] + .5, SH["reunion"] + 1.5], [.5, 1, .45, .35, 0])
put(SFX, stereo(eng * vol * .12, .3), SH["truck"], 1.0)
put(SFX, noise(.7, 2500, 7000, .12, .05) * np.linspace(1, 0, int(.7 * SR)), s(11, 0) + 1.5, 1.0, .3)
door = noise(.5, 600, 2400, .15, .05) * (1 + np.sin(2 * np.pi * 18 * np.arange(int(.5 * SR)) / SR))
put(SFX, door, SH["out"] + .05, 1.0, .3)
put(SFX, tap(90, .15, .7), SH["out"] + .55, 1.0, .2)                                       # his feet on the sidewalk
put(SFX, thud(.35), s(11, 2) + .1, 1.0)
# the reunion: running taps, a chime as he lies down, a sparkle for the wave; the wink; the end card
for k in range(6):
    put(SFX, tap(140, .08, .35), SH["reunion"] + .05 + k * .16, 1.0, .3)
put(SFX, smp("chime"), SH["reunion"] + 2.1, .32, 0)
put(SFX, smp("sparkle"), SH["reunion"] + 3.15, .25, .2)
put(SFX, smp("sparkle"), s(12, 1) + .15, .2, 0)
put(SFX, smp("chime"), s(12, 1) - .15, .2, 0)

# ---------------------------------------------------------------- mix: duck music and SFX under the voice, master
vo, vsr = sf.read(os.path.join(ROOT, "assets", "audio", "voice.wav"))
assert vsr == SR
vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
hop = SR // 100
nf = N // hop
lev = np.sqrt(np.mean(vo[: nf * hop].reshape(nf, hop) ** 2, axis=1))
gate = (lev > .02).astype(float)
gate = np.convolve(gate, np.ones(25) / 25, mode="same")
gate = np.clip(np.repeat(gate, hop), 0, 1)
gate = np.pad(gate, (0, N - len(gate)))
duck = 1 - .5 * gate                                                     # about -6 dB under speech
mix = MUS * (duck[:, None] * .55) + SFX * (1 - .25 * gate)[:, None] * .8 + np.stack([vo, vo], 1) * 1.0
mix = mix / (np.max(np.abs(mix)) + 1e-9) * .85
raw = os.path.join(ROOT, "build", "mix_raw.wav")
sf.write(raw, mix.astype(np.float32), SR)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2",
                os.path.join(ROOT, "assets", "audio", "mix.wav")], check=True)
os.remove(raw)
sf.write(os.path.join(ROOT, "build", "music_only.wav"), (MUS / (np.max(np.abs(MUS)) + 1e-9) * .8).astype(np.float32), SR)
print(f"mix.wav {END:.2f} s")
