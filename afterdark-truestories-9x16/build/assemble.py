"""AFTERDARK FILES true-story reels: score, sound design, captions and overlays, then the MP4.

python3 build/assemble.py flannan      (from afterdark-truestories-9x16/, after build/render.sh has written every frame)

Sound: the narration (Kokoro), a synthesized score (drone, pads, a heartbeat under the tense beats, a music-box motif),
synthesized weather (rain, wind, sea, thunder, the wave), and a few hits from HyperFrames' bundled SFX library
(Pixabay Content License: commercial use, no credit needed; .claude/skills/media-use/audio/assets/sfx/CREDITS.md).
Music and weather duck under the voice; the master is -14 LUFS, -1.5 dBTP.
Overlays are ASS (libass): word-by-word captions, date stamps, MYTH / FACT stamps, names, labels and the end card,
all inside the 9:16 safe zone (clear of the top 250 px, the bottom 400 px and 60 px at the sides).
Writes out/<key>/mix.wav, out/<key>/overlay.ass and renders/afterdark_true-<key>_reels_9x16.mp4.
"""
import json
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(ROOT)
LIB = os.path.join(REPO, ".claude", "skills", "media-use", "audio", "assets", "sfx")
FONTS = os.path.join(ROOT, "engine", "assets", "fonts")
SR, FPS = 48000, 24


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


def mbox(m, d=2.4, vel=1.0):
    f = mtof(m); n = int(d * SR); t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * t) * np.exp(-t / 1.2) + .35 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t / .3) + .12 * np.sin(2 * np.pi * f * 5.43 * t) * np.exp(-t / .1))
    x[:96] *= np.linspace(0, 1, 96)
    return x * vel * .28


# ---------------------------------------------------------------- per-story sound design: which shots are storm, day, inside
STORY = {
    "flannan": {
        "storm": {"hook", "archtor", "shirt", "wavemen", "wave"}, "room": {"mythflash", "clock", "hooks", "coat", "myth", "logbook"}, "quiet": {"clock"},
        "pulse": [("gate", "coat"), ("wavemen", "wave")], "whoosh": ["archtor", "hesperus", "westledge", "end"],
        "flashes": lambda C: [C["hook"]["s"] + .35, C["hook"]["e"] - .9, C["archtor"]["s"] + .45 * C["archtor"]["d"], C["coat"]["s"] + .55 * C["coat"]["d"],
                              C["keepers"]["marks"]["gone"] - .05, C["shirt"]["s"] + .5 * C["shirt"]["d"]],
        "crash": lambda C: C["wave"]["s"] + .55 * C["wave"]["d"],
        "root": 38,
    },
}


def score(tl, D, rng):
    dur = tl["duration"]; N = int(dur * SR)
    C = {}
    for c in tl["cues"]:
        C[c["id"]] = {**c, "d": c["e"] - c["s"]}
    t = np.arange(N) / SR
    mus = np.zeros((N, 2)); amb = np.zeros((N, 2)); sfx = np.zeros((N, 2))
    # music: a low drone that swells, pads, a heartbeat under the tense beats, a music-box motif at the start and the end
    r = D["root"]
    dr = sum(np.sin(2 * np.pi * mtof(r) * h * t + h) / h ** 1.3 for h in range(1, 7)) + .6 * np.sin(2 * np.pi * mtof(r + 7) * t)
    dr = lp(dr, 420) * (.65 + .35 * np.sin(2 * np.pi * t / 17)) * .05
    mus += np.stack([dr, np.roll(dr, 240)], 1)
    prog = [[r + 12, r + 15, r + 19], [r + 8, r + 12, r + 15], [r + 5, r + 8, r + 12], [r + 7, r + 11, r + 14]]
    for k, c0 in enumerate(np.arange(0, dur, 7.0)):
        d = min(7.6, dur - c0); n = int(d * SR); tt = np.arange(n) / SR
        x = sum(np.sin(2 * np.pi * mtof(m) * (1 + dt) * h * tt + h) / h ** 1.5 for m in prog[k % 4] for dt in (-.003, .004) for h in range(1, 4))
        x = lp(x, 900) * np.clip(np.minimum(tt / 2.2, (d - tt) / 2.2), 0, 1) * .016
        put(mus, np.stack([x, np.roll(x, 300)], 1), c0)
    for a, b in D["pulse"]:
        for t0 in np.arange(C[a]["s"], C[b]["e"] - .3, .86):
            for k, dt in enumerate((0, .2)):
                n = int(.3 * SR); tt = np.arange(n) / SR
                put(mus, np.sin(2 * np.pi * (52 - k * 6) * tt) * np.exp(-tt * 16) * (.32 - k * .1), t0 + dt)
    MEL = [74, 72, 69, 72, 74, 77, 76]
    for i, m in enumerate(MEL):
        put(mus, mbox(m - 12, vel=.8), .25 + i * .42, 1, (i % 3 - 1) * .3)
    for i, m in enumerate(MEL[:5]):
        put(mus, mbox(m - 12, vel=.9), C["end"]["s"] + .2 + i * .5, 1, (i % 3 - 1) * .3)
    # weather beds, switched shot by shot with short crossfades
    noise = rng.standard_normal(N)
    rain = bp(noise, 1800, 9000) * .055
    wind = lp(rng.standard_normal(N), 520) * (.55 + .45 * np.sin(2 * np.pi * t / 6.3) ** 2) * .16 + bp(rng.standard_normal(N), 280, 700) * (.5 + .5 * np.sin(2 * np.pi * t / 4.1)) * .05
    sea = lp(rng.standard_normal(N), 170) * .5
    for t0 in np.arange(.8, dur, 4.3):
        n = int(3.2 * SR)
        put(amb, bp(rng.standard_normal(n), 180, 2600) * env(n, .35, .9) * .16, t0 + rng.uniform(-.6, .6), 1, rng.uniform(-.4, .4))
    room = lp(rng.standard_normal(N), 260) * (.6 + .4 * np.sin(2 * np.pi * t / 5.3) ** 2) * .12
    def mask(ids):
        m = np.zeros(N)
        for c in tl["cues"]:
            if c["id"] in ids:
                m[int(c["s"] * SR): int(c["e"] * SR)] = 1
        return np.convolve(m, np.ones(int(.15 * SR)) / int(.15 * SR), mode="same")
    allids = {c["id"] for c in tl["cues"]}
    mS, mR = mask(D["storm"]), mask(D["room"])
    mO = np.clip(1 - mS - mR, 0, 1)
    mQ = mask(D["quiet"])
    outside = np.clip(mS + mO, 0, 1)
    amb *= outside[:, None]
    bed = rain * mS + wind * (mS * 1.0 + mO * .6) + sea * (mS * 1.0 + mO * .75) + room * mR + lp(wind, 300) * mR * .5
    bed *= 1 - .8 * mQ
    amb += np.stack([bed, np.roll(bed, 157)], 1)
    amb *= (1 - .8 * mQ)[:, None]
    # thunder: a crack, then a long rumble
    for i, tf in enumerate(D["flashes"](C)):
        n = int(.35 * SR); put(sfx, hp(rng.standard_normal(n), 1200) * env(n, .005, .07) * .35, tf + .08, 1, rng.uniform(-.3, .3))
        n = int(4.5 * SR); rum = lp(rng.standard_normal(n), 120, 4) * env(n, .25, 1.3) * 2.6
        put(sfx, rum, tf + .25 + .2 * i % 3, 1)
    # the wave: a rising roar, the crash, the boom
    tc = D["crash"](C)
    n = int(2.6 * SR); tt = np.arange(n) / SR
    put(sfx, bp(rng.standard_normal(n), 120, 1800) * (tt / 2.6) ** 2.5 * .5, tc - 2.6)
    n = int(3.5 * SR); put(sfx, bp(rng.standard_normal(n), 90, 5000) * env(n, .02, .9) * .9, tc)
    put(sfx, smp("impact-bass-2"), tc, .9)
    # cues: stamps, the moment they are gone, dates, the cut into the myth
    for o in tl["ov"]:
        if o["kind"] == "stamp":
            put(sfx, smp("impact-bass-1"), o["s"] + .02, .75)
        if o["kind"] == "date":
            ty = smp("typing"); put(sfx, ty[: int(1.0 * SR)] * np.linspace(1, 0, int(1.0 * SR)) ** .5, o["s"], .45)
    if "keepers" in C:
        put(sfx, smp("impact-bass-1"), C["keepers"]["marks"]["gone"], .6)
    if "mythflash" in C:
        put(sfx, smp("glitch-1"), C["mythflash"]["s"], .5)
    ri = smp("riser")
    for o in tl["ov"]:
        if o["kind"] == "stamp" and o["text"] in ("MYTH", "FACT"):
            put(sfx, ri, o["s"] - len(ri) / SR, .35)
    for k in D["whoosh"]:
        if k in C:
            put(sfx, smp("whoosh-short"), C[k]["s"] - .15, .35)
    return mus, amb, sfx


def mix_audio(tl, D, key):
    rng = np.random.default_rng(7)
    out = os.path.join(ROOT, "out", key)
    vo, vsr = sf.read(os.path.join(out, "voice.wav"), dtype="float64")
    assert vsr == SR
    mus, amb, sfx = score(tl, D, rng)
    N = len(mus)
    vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
    hop = SR // 100; nf = N // hop
    lev = np.sqrt(np.mean(vo[: nf * hop].reshape(nf, hop) ** 2, axis=1))
    gate = np.convolve((lev > .012).astype(float), np.ones(30) / 30, mode="same")
    gate = np.pad(np.clip(np.repeat(gate, hop), 0, 1), (0, N - nf * hop))[:N]
    m = mus * (1 - .55 * gate)[:, None] + amb * (1 - .45 * gate)[:, None] + sfx * (1 - .25 * gate)[:, None] + np.stack([vo, vo], 1) * 1.05
    m /= np.max(np.abs(m)) + 1e-9
    raw = os.path.join(out, "mix_raw.wav")
    sf.write(raw, (m * .85).astype(np.float32), SR)
    wav = os.path.join(out, "mix.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", wav], check=True)
    os.remove(raw)
    return wav


# ---------------------------------------------------------------- overlays
def at(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


AMBER, RED, GREEN, WHITE, BONE = "&H0047B5FF&", "&H002F3DC6&", "&H0060B45A&", "&H00FFFFFF&", "&H00D2E8EF&"
HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Brand,JetBrains Mono,30,&H00D2E8EF,&H00D2E8EF,&H00000000,&H00000000,1,0,0,0,100,100,6,0,1,0,0,5,60,60,0,1
Style: Tag,JetBrains Mono,26,&H0047B5FF,&H0047B5FF,&H00000000,&H00000000,1,0,0,0,100,100,6,0,1,0,0,5,60,60,0,1
Style: Cap,Manrope,66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,5,2,5,70,70,0,1
Style: Hook,Manrope,116,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,1,0,1,7,3,5,60,60,0,1
Style: Date,JetBrains Mono,60,&H0047B5FF,&H0047B5FF,&H00141010,&H00141010,1,0,0,0,100,100,4,0,3,16,0,5,60,60,0,1
Style: Stamp,Manrope,150,&H002F3DC6,&H002F3DC6,&H002F3DC6,&H00000000,1,0,0,0,100,100,6,0,1,0,0,5,60,60,0,1
Style: Note,Instrument Serif,50,&H00EEF2F4,&H00EEF2F4,&H00000000,&H96000000,0,1,0,0,100,100,0,0,1,3,2,5,60,60,0,1
Style: Name,Manrope,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,2,0,1,5,2,5,60,60,0,1
Style: Sub,Instrument Serif,48,&H0047B5FF,&H0047B5FF,&H00000000,&H96000000,0,1,0,0,100,100,0,0,1,4,2,5,60,60,0,1
Style: Label,JetBrains Mono,30,&H00FFFFFF,&H00FFFFFF,&H90000000,&H90000000,1,0,0,0,100,100,5,0,3,12,0,7,60,60,0,1
Style: Big,Manrope,140,&H0047B5FF,&H0047B5FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1
Style: EndQ,Instrument Serif,104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,1,0,0,100,100,0,0,1,4,3,5,70,70,0,1
Style: EndF,Manrope,48,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,4,2,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def phrases(words):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 4 or re.search(r"[.?!,]$", w["w"]) or (len(cur) >= 3 and len(" ".join(x["w"] for x in cur)) > 20):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def write_ass(tl, path):
    ev = []
    E = lambda a, b, st, txt, layer=0: ev.append(f"Dialogue: {layer},{at(a)},{at(b)},{st},,0,0,0,,{txt}")
    dur, end_at = tl["duration"], tl["end_at"]
    E(0, end_at - .1, "Brand", r"{\pos(540,282)\fad(300,200)}AFTERDARK FILES")
    E(0, end_at - .1, "Tag", r"{\pos(540,322)\fad(300,200)}" + f"TRUE STORY  ·  {tl['file'].split()[-1]}")
    # captions, the spoken word in amber (not on the last line: the end card says it)
    last = len(tl["lines"]) - 1
    for li in range(last):
        ws = [w for w in tl["words"] if w["line"] == li]
        ps = phrases(ws)
        for pi, ph in enumerate(ps):
            nxt = ps[pi + 1][0]["s"] if pi + 1 < len(ps) else ph[-1]["e"] + .2
            for wi, w in enumerate(ph):
                a = w["s"]; b = ph[wi + 1]["s"] if wi + 1 < len(ph) else min(nxt, ph[-1]["e"] + .35)
                txt = " ".join((r"{\c" + AMBER + "}" + x["w"] + r"{\c" + WHITE + "}") if x is w else x["w"] for x in ph)
                pop = r"\fscx104\fscy104\t(0,90,\fscx100\fscy100)" if wi == 0 else ""
                E(a, b, "Cap", r"{\pos(540,1330)" + pop + "}" + txt, 2)
    for o in tl["ov"]:
        a, b, k, tx = o["s"], o["e"], o["kind"], o["text"]
        if k == "hook":
            E(a, b - .05, "Hook", r"{\pos(540,600)\fscx150\fscy150\alpha&HFF&\t(0,160,\fscx100\fscy100\alpha&H00&)\fad(0,150)}" + r"\N".join(tx.rsplit(" ", 1)), 3)
        elif k == "date":
            n = len(tx)
            for i in range(1, n + 1):
                E(a + (i - 1) * .045, a + i * .045 if i < n else b - .05, "Date", r"{\pos(540,470)" + (r"\fad(0,150)" if i == n else "") + "}" + tx[:i], 3)
        elif k == "stamp":
            col = GREEN if o.get("green") else RED
            w = int(len(tx) * 112 + 70); h = 196
            # a dark see-through plate with a coloured rim (\alpha would override \1a and fill the plate with the text colour)
            box = rf"{{\an5\pos(540,760)\frz-10\p1\bord8\3c{col}\1c&H0A0A0A&\1a&H5A&\shad0\fscx165\fscy165\t(0,130,\fscx100\fscy100)\fad(110,160)}}m 0 0 l {w} 0 l {w} {h} l 0 {h}{{\p0}}"
            E(a, b, "Stamp", box, 4)
            E(a, b, "Stamp", rf"{{\an5\pos(540,764)\frz-10\c{col}\fscx165\fscy165\alpha&HFF&\t(0,130,\fscx100\fscy100\alpha&H00&)\fad(0,160)}}" + tx, 4)
        elif k == "note":
            E(a + .25, b, "Note", r"{\pos(540,935)\fad(200,150)}" + tx, 3)
        elif k == "name":
            nm, sub = (tx.split("\n") + [""])[:2]
            E(a, b, "Name", r"{\pos(540,1120)\fad(150,150)}" + nm, 3)
            if sub:
                E(a + .1, b, "Sub", r"{\pos(540,1186)\fad(150,150)}" + sub, 3)
        elif k == "keeper":
            E(a, b, "Name", r"{\pos(540,470)\fscx115\fscy115\t(0,120,\fscx100\fscy100)\fad(80,120)}" + tx, 3)   # above the close-up, clear of the face
        elif k == "label":
            E(a, b, "Label", r"{\pos(80,380)\fad(150,150)}" + tx, 3)
        elif k == "fact":
            E(a, b, "Big", r"{\pos(540,560)\fscx140\fscy140\alpha&HFF&\t(0,140,\fscx100\fscy100\alpha&H00&)\fad(0,150)}" + tx, 3)
            E(a + .1, b, "Brand", r"{\pos(540,660)\fad(150,150)}ABOVE THE SEA", 3)
    # the end card: the question, then the follow
    q = tl["lines"][-1]["text"]
    E(end_at - .05, dur, "EndQ", r"{\pos(540,820)\fscx110\fscy110\alpha&HFF&\t(0,220,\fscx100\fscy100\alpha&H00&)}" + q, 4)
    E(end_at + 1.0, dur, "EndF", r"{\pos(540,1130)\fad(250,0)}Follow @nxtlvlafterdark", 4)
    E(end_at + 1.2, dur, "Brand", r"{\pos(540,1200)\fad(250,0)}FOR MORE TRUE FILES", 4)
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
    ne = write_ass(tl, ass)
    os.makedirs(os.path.join(ROOT, "renders"), exist_ok=True)
    mp4 = os.path.join(ROOT, "renders", f"afterdark_true-{key}_reels_9x16.mp4")
    print(f"{key}: {tl['duration']:.1f} s, {need} frames, {ne} overlay events -> {mp4}")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", os.path.join(frames, "f%05d.jpg"), "-i", wav,
                    "-vf", f"ass={ass}:fontsdir={FONTS},format=yuv420p", "-frames:v", str(need),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-maxrate", "10M", "-bufsize", "20M", "-profile:v", "high",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", mp4], check=True)
    print("ok", os.path.getsize(mp4) // 1024, "KB")


if __name__ == "__main__":
    main(sys.argv[1])
