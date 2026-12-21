"""AFTERDARK FILES long-form: build one episode's MP4 from its narration, timeline and stills.

python3 build/assemble.py file02 [--preview SECONDS]      (from afterdark-longform/)

Picture: the episode's stills (out/stills, 2400x1350) in order of the timeline's [scene] cuts, each held with a slow
camera move (smooth sub-pixel zoom and pan via OpenCV) and a crossfade into the next; long holds alternate between the
scene's two framings. The title card plays where the story says [title]; the end card closes. FFmpeg adds a vignette,
a little grain, the chapter cards, the captions and a REC overlay on the found-footage shots (ASS subtitles).
Sound: the narration, an original score composed here (drone, pads, a music-box motif), ambience, stingers on the
chapter cards; the score ducks under the voice. Mastered to -14 LUFS. 1920x1080, 24 fps, H.264 + AAC, under 300 MB.
Writes out/<file>/afterdark_<file>_youtube_16x9.mp4.
"""
import json
import os
import re
import subprocess
import sys

import cv2
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STILLS = os.path.join(ROOT, "out", "stills")
FONTS = os.path.join(ROOT, "engine", "assets", "fonts")
W, H, FPS, SR = 1920, 1080, 24, 48000
XF = .8                      # crossfade, seconds
WINTER = {"06", "07"}
DAY = {"street_dusk", "porch_casserole", "truck_house9", "snow_street_day", "snowman_yard_day", "porch_neighbors", "street_autumn", "truck_dawn_22",
       "kids_walkie", "street_morning_okafor", "okafor_daughter", "okafor_house_lit", "my_house_snow"}
INDOOR = {"kitchen_laptop", "phone_order", "newspaper_card", "notebook_card", "photo_album_card", "hospital_card", "hallway_photos", "city_windows"}
FOOTAGE = {"footage_street", "footage_driveway"}
FLICKER = {"lamps_flicker"}


def hsh(i):
    s = np.sin(i * 127.1 + 311.7) * 43758.5453
    return s - np.floor(s)


# ---------------------------------------------------------------- the picture timeline
def build_parts(tl, key):
    n = tl["file"]
    dur = tl["duration"]
    cuts = [(s["start"], s["id"]) for s in tl["scenes"]]
    segs = []
    for i, (st, sid) in enumerate(cuts):
        en = cuts[i + 1][0] if i + 1 < len(cuts) else dur
        segs.append([st, en, sid])
    segs[0][0] = 0.0
    # the title card takes its slot; the end card takes the last 4 seconds
    t0, t1 = tl["title_at"] - .3, tl["title_at"] + 5.0
    out = []
    for st, en, sid in segs:
        if en <= t0 or st >= t1:
            out.append([st, en, sid])
        else:
            if st < t0:
                out.append([st, t0, sid])
            if en > t1:
                out.append([t1, en, sid])
    out.append([t0, t1, f"title_{n}"])
    end0 = dur - 4.2
    out = [[max(0, st), min(en, end0), sid] for st, en, sid in out if st < end0]
    out.append([end0, dur, f"end_{n}"])
    out.sort()
    # split long holds into 8-11 s parts that alternate framings, each with its own move
    parts, k = [], 0
    for st, en, sid in out:
        L = en - st
        npart = max(1, int(round(L / 9.5))) if not sid.startswith(("title_", "end_")) else 1
        for j in range(npart):
            a, b = st + L * j / npart, st + L * (j + 1) / npart
            var = "b" if (j % 2 == 1 and os.path.exists(os.path.join(STILLS, f"{sid}_b.png"))) else "a"
            r = hsh(k * 3.7 + len(sid))
            mode = int(r * 4)                       # 0 push in, 1 pull out, 2 pan right, 3 pan left
            parts.append({"a": a, "b": b, "sid": sid, "img": f"{sid}_{var}.png", "mode": mode, "k": k})
            k += 1
    return parts


def load(name, cache={}):
    if name not in cache:
        im = cv2.imread(os.path.join(STILLS, name), cv2.IMREAD_COLOR)
        if im is None:
            raise SystemExit(f"missing still {name}")
        if im.shape[1] != 2400:
            im = cv2.resize(im, (2400, 1350), interpolation=cv2.INTER_AREA)
        cache[name] = im
        if len(cache) > 14:
            cache.pop(next(iter(cache)))
    return cache[name]


def frame_of(p, t):
    """The part's still at time t: zoom and pan as a pure function of t, sub-pixel smooth (warpAffine)."""
    im = load(p["img"])
    u = np.clip((t - p["a"] + XF / 2) / (p["b"] - p["a"] + XF), 0, 1)
    u = u * u * (3 - 2 * u) * .6 + u * .4
    base = W / 2400
    m = p["mode"]
    if p["sid"].startswith(("title_", "end_")):
        z, px, py = 1.0 + .035 * u, 0, 0
    elif m == 0:
        z, px, py = 1.0 + .085 * u, 0, -12 * u
    elif m == 1:
        z, px, py = 1.085 - .085 * u, 0, 10 * u
    elif m == 2:
        z, px, py = 1.06, -70 + 140 * u, 0
    else:
        z, px, py = 1.06, 70 - 140 * u, 0
    s = base * z
    cx, cy = 1200 + px, 675 + py
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# ---------------------------------------------------------------- subtitles (captions, chapter cards, REC)
def ass_time(t):
    t = max(0, t)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def write_ass(tl, parts, path):
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Manrope,56,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,3.2,1.5,2,160,160,64,1
Style: Card,JetBrains Mono,40,&H00121B1B,&H00121B1B,&H00D0E7F1,&H00D0E7F1,1,0,0,0,100,100,6,0,3,14,0,8,0,0,96,1
Style: Rec,JetBrains Mono,34,&H003A4AFF,&H003A4AFF,&H00000000,&H00000000,1,0,0,0,100,100,2,0,1,2,0,7,60,60,48,1
Style: Clock,JetBrains Mono,34,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,2,0,1,2,0,9,60,60,48,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    # captions: 3-8 words, broken at punctuation, never across a long pause
    words = tl["words"]
    chunk = []
    def flush():
        if not chunk:
            return
        a, b = chunk[0]["s"], chunk[-1]["e"]
        text = " ".join(w["w"] for w in chunk).replace("{", "(").replace("}", ")")
        ev.append([a - .05, b + .25, "Cap", text])
        chunk.clear()
    for i, w in enumerate(words):
        if chunk and (w["s"] - chunk[-1]["e"] > .45 or w["p"] != chunk[-1]["p"]):
            flush()
        chunk.append(w)
        n = len(" ".join(x["w"] for x in chunk))
        if (len(chunk) >= 3 and re.search(r"[.,?!;:]$", w["w"])) or len(chunk) >= 8 or n > 40:
            flush()
    flush()
    for i in range(len(ev) - 1):                      # no overlaps
        ev[i][1] = min(ev[i][1], ev[i + 1][0] - .02)
    lines = [f"Dialogue: 0,{ass_time(a)},{ass_time(b)},{st},,0,0,0,,{tx}" for a, b, st, tx in ev]
    for c in tl["cards"]:
        lines.append(f"Dialogue: 1,{ass_time(c['start'])},{ass_time(c['end'])},Card,,0,0,0,,{{\\fad(300,400)}}{c['text']}")
    for p in parts:
        if p["sid"] in FOOTAGE:
            lines.append(f"Dialogue: 1,{ass_time(p['a'])},{ass_time(p['b'])},Rec,,0,0,0,,\u25cf REC   CAM 1 \u00b7 PORCH")
            lines.append(f"Dialogue: 1,{ass_time(p['a'])},{ass_time(p['b'])},Clock,,0,0,0,,03:02 AM")
    open(path, "w").write(head + "\n".join(lines) + "\n")
    return len(ev)


# ---------------------------------------------------------------- sound: score, ambience, stingers, mix
def lp(x, f, o=2):
    return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x, axis=0)


def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x, axis=0)


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def mbox(m, d=2.2, vel=1.0):
    f = mtof(m); n = int(d * SR); t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * t) * np.exp(-t / 1.1) + .35 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t / .28)
         + .12 * np.sin(2 * np.pi * f * 5.43 * t) * np.exp(-t / .09))
    x[: 96] *= np.linspace(0, 1, 96)
    return (x * vel * .3).astype(np.float32)


def put(buf, x, t, g=1.0):
    i = int(round(t * SR))
    if i < 0:
        x, i = x[-i:], 0
    if i >= len(buf) or len(x) == 0:
        return
    x = x[: len(buf) - i]
    if x.ndim == 1:
        buf[i:i + len(x)] += (x * g)[:, None]
    else:
        buf[i:i + len(x)] += x * g


def score(tl, parts, rng):
    dur = tl["duration"]; N = int(dur * SR)
    mus = np.zeros((N, 2), np.float32)
    t = np.arange(N, dtype=np.float32) / SR
    winter = tl["file"] in WINTER
    # drone: a low A and its fifth, breathing slowly
    root = 45 if not winter else 50
    dr = (np.sin(2 * np.pi * mtof(root - 12) * t) + .55 * np.sin(2 * np.pi * mtof(root - 5) * t) + .25 * np.sin(2 * np.pi * mtof(root) * t))
    dr *= (.7 + .3 * np.sin(2 * np.pi * t / 23.0)) * .075
    mus += np.stack([dr, dr * .96], 1).astype(np.float32)
    # pads: a slow progression, 10 s a chord
    prog = [[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]] if not winter else [[62, 65, 69], [58, 62, 65], [55, 58, 62], [57, 61, 64]]
    k = 0
    for c0 in np.arange(0, dur, 10.0):
        d = min(10.8, dur - c0); n = int(d * SR); tt = np.arange(n) / SR
        x = np.zeros(n)
        for m in prog[k % 4]:
            for dt in (-.003, .004):
                x += sum(np.sin(2 * np.pi * mtof(m) * (1 + dt) * h * tt + h) / h ** 1.4 for h in range(1, 4))
        x = lp(x, 1100) * np.clip(np.minimum(tt / 2.5, (d - tt) / 2.5), 0, 1) * .022
        put(mus, np.stack([x, np.roll(x, 300)], 1).astype(np.float32), c0)
        k += 1
    # the music-box motif: at the title, every so often, and at the end
    MEL = [76, 72, 74, 76, 69, 77, 76, 74, 72]
    def motif(t0, vel=1.0, n=len(MEL)):
        for i, m in enumerate(MEL[:n]):
            put(mus, mbox(m + (2 if winter else 0), vel=vel), t0 + i * .55)
    motif(tl["title_at"] + .2, 1.0)
    for t0 in np.arange(tl["title_at"] + 70, dur - 40, 75):
        motif(t0, .55, 5)
    motif(dur - 9.5, .9)
    # stingers before chapter cards: a reverse swell into a low boom
    for c in tl["cards"]:
        n = int(1.2 * SR); tt = np.arange(n) / SR
        sw = bp(rng.standard_normal(n), 200, 2500) * (tt / 1.2) ** 3 * .1
        put(mus, sw.astype(np.float32), c["start"] - 1.1)
        n = int(1.6 * SR); tt = np.arange(n) / SR
        boom = (np.sin(2 * np.pi * (42 + 30 * np.exp(-tt * 12)) * tt) * np.exp(-tt * 2.6) * .32).astype(np.float32)
        put(mus, boom, c["start"] + .05)
    # ambience: crickets on night streets, wind in winter, a room tone inside
    amb = np.zeros((N, 2), np.float32)
    for p in parts:
        a, b = p["a"], p["b"]
        n = int((b - a + 1.0) * SR); tt = np.arange(n) / SR
        fade = np.clip(np.minimum(tt / .5, (b - a + 1.0 - tt) / .5), 0, 1)
        if winter and p["sid"] not in INDOOR:
            x = lp(rng.standard_normal(n), 500) * (.6 + .4 * np.sin(2 * np.pi * tt / 7)) * .05
        elif p["sid"] in INDOOR or p["sid"].startswith(("title_", "end_")):
            x = lp(rng.standard_normal(n), 250) * .012
        elif p["sid"] in DAY:
            x = bp(rng.standard_normal(n), 300, 1200) * .01
        else:
            chirp = ((np.sin(2 * np.pi * 55 * tt) > .3) * (np.sin(2 * np.pi * 2.2 * tt + hsh(p["k"]) * 6) > .55)).astype(float)
            x = np.sin(2 * np.pi * 4300 * tt) * lp(chirp, 300) * .025 + bp(rng.standard_normal(n), 200, 800) * .008
        put(amb, np.stack([x * fade, np.roll(x, 211) * fade], 1).astype(np.float32), a - .5)
    return mus, amb


def mix_audio(tl, parts, key, out_wav):
    rng = np.random.default_rng(int(tl["file"]))
    vo, vsr = sf.read(os.path.join(ROOT, "out", key, "voice.wav"), dtype="float32")
    assert vsr == SR
    mus, amb = score(tl, parts, rng)
    N = len(mus)
    vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
    hop = SR // 100; nf = N // hop
    lev = np.sqrt(np.mean(vo[: nf * hop].reshape(nf, hop) ** 2, axis=1))
    gate = np.convolve((lev > .015).astype(float), np.ones(40) / 40, mode="same")
    gate = np.pad(np.clip(np.repeat(gate, hop), 0, 1), (0, N - nf * hop))[:N].astype(np.float32)
    duck = (1 - .6 * gate)[:, None]
    mixd = mus * duck * .9 + amb * (1 - .3 * gate)[:, None] + np.stack([vo, vo], 1)
    mixd /= np.max(np.abs(mixd)) + 1e-9
    raw = out_wav + ".raw.wav"
    sf.write(raw, (mixd * .85).astype(np.float32), SR)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", out_wav], check=True)
    os.remove(raw)


# ---------------------------------------------------------------- render
def main(key, preview=None):
    tl = json.load(open(os.path.join(ROOT, "out", key, "timeline.json")))
    parts = build_parts(tl, key)
    dur = tl["duration"] if not preview else min(preview, tl["duration"])
    odir = os.path.join(ROOT, "out", key)
    ass = os.path.join(odir, "subs.ass")
    ncap = write_ass(tl, parts, ass)
    wav = os.path.join(odir, "mix.wav")
    if not os.path.exists(wav) or os.path.getmtime(wav) < os.path.getmtime(os.path.join(odir, "voice.wav")):
        mix_audio(tl, parts, key, wav)
    out = os.path.join(odir, f"afterdark_{key}_youtube_16x9{'_preview' if preview else ''}.mp4")
    print(f"{key}: {dur / 60:.2f} min, {len(parts)} shots, {ncap} captions -> {out}")
    vf = f"eq=gamma=1.13:saturation=1.05,noise=alls=3:allf=t,ass={ass}:fontsdir={FONTS}"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-t", f"{dur:.3f}", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-maxrate", "3000k", "-bufsize", "6000k",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    nfr = int(dur * FPS)
    pi = 0
    for f in range(nfr):
        t = f / FPS
        while pi + 1 < len(parts) and t >= parts[pi + 1]["a"] - XF / 2:
            pi += 1
        cur = parts[pi]
        img = frame_of(cur, t)
        # crossfade from the previous part
        if pi > 0 and t < cur["a"] + XF / 2:
            w = (t - (cur["a"] - XF / 2)) / XF
            w = w * w * (3 - 2 * w)
            img = cv2.addWeighted(frame_of(parts[pi - 1], t), 1 - w, img, w, 0)
        if cur["sid"] in FLICKER:
            fl = .62 + .38 * (np.sin(t * 9.1) > -.3) * (np.sin(t * 2.3 + 1) > -.6)
            img = cv2.convertScaleAbs(img, alpha=fl)
        g = min(1.0, t / .6, (dur - t) / .8)
        if g < 1:
            img = cv2.convertScaleAbs(img, alpha=max(0.0, g))
        ff.stdin.write(img.tobytes())
        if f % (FPS * 60) == 0:
            print(f"  {t / 60:4.1f} min", flush=True)
    ff.stdin.close()
    ff.wait()
    if ff.returncode:
        raise SystemExit("ffmpeg failed")
    size = os.path.getsize(out) / 1e6
    print(f"done {out} {size:.1f} MB")


if __name__ == "__main__":
    key = sys.argv[1]
    pv = float(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[2] == "--preview" else None
    main(key, pv)
