"""AFTERDARK FILES: two vertical reels (Part 1, Part 2) cut from each long-form episode, for Instagram.

python3 build/reels.py file02 [file03 ...]      (from afterdark-longform/, after build/assemble.py)

Each reel is 1080x1920, 30 fps, under 58 s. Part 1 is the cold open and the start of the story (the title sequence is
cut out); Part 2 starts on the next chapter card. Layout: the episode's stills with the same slow camera moves, large in
the middle, over a blurred, darkened copy of themselves; the file and title at the top, captions under the picture, all
inside the 9:16 safe zone. The last 3.5 s are an end card with the comment keyword that DMs the full episode.
Sound: the episode's own mix (narration and score) for the same seconds, then a low sting under the end card.
Writes out/<file>/reels/afterdark_<file>_part<n>_reels_9x16.mp4 and reels.json.
"""
import json
import os
import re
import subprocess
import sys

import cv2
import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assemble as A  # noqa: E402

ROOT = A.ROOT
W, H, FPS, SR = 1080, 1920, 30, 48000
PW, PH, PY = 1350, 760, 560                    # the picture, before its sides are cropped to 1080; its top on screen
END_CARD, MAXLEN = 3.5, 57.0
PART2 = {"02": "THE FOOTAGE", "03": "THE LAST ORDER", "04": "MIDNIGHT", "05": "ST. MARY'S", "06": "THE WINDOW", "07": "THE OAK TREE"}  # the most gripping chapter
KEY = {"file02": "LIGHT", "file03": "BELL", "file04": "TRUCK", "file05": "WAVE", "file06": "SNOWMAN", "file07": "CAROL"}


def pic_of(p, t):
    im = A.load(p["img"])
    u = np.clip((t - p["a"] + A.XF / 2) / (p["b"] - p["a"] + A.XF), 0, 1)
    u = u * u * (3 - 2 * u) * .6 + u * .4
    m = p["mode"]
    if m == 0:
        z, px, py = 1.0 + .085 * u, 0, -12 * u
    elif m == 1:
        z, px, py = 1.085 - .085 * u, 0, 10 * u
    elif m == 2:
        z, px, py = 1.06, -110 + 220 * u, 0
    else:
        z, px, py = 1.06, 110 - 220 * u, 0
    s = PW / 2400 * z
    cx, cy = 1200 + px, 675 + py
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, PH / 2 - s * cy]])
    return cv2.warpAffine(im, M, (W, PH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


_BG = {}


def bg_of(p):
    k = p["img"]
    if k not in _BG:
        im = A.load(k)
        s = H / 1350
        big = cv2.resize(im, (int(2400 * s), H), interpolation=cv2.INTER_AREA)
        x0 = (big.shape[1] - W) // 2
        b = cv2.GaussianBlur(big[:, x0:x0 + W], (0, 0), 28)
        _BG[k] = cv2.convertScaleAbs(b, alpha=.38)
        if len(_BG) > 12:
            _BG.pop(next(iter(_BG)))
    return _BG[k]


def compose(p, t):
    fr = bg_of(p).copy()
    fr[PY:PY + PH] = pic_of(p, t)
    return fr


def cut_points(tl):
    """Part 1: the cold open, then the story from the end of the title sequence. Part 2: from the next chapter card."""
    sents = tl["sentences"]
    t0, t1 = tl["title_at"] - .3, tl["title_at"] + 5.0
    cold = t0
    budget = MAXLEN - END_CARD - cold
    ends = [s["e"] for s in sents if s["s"] >= t1 and s["e"] - t1 <= budget]
    e1 = max(ends) + .35
    r1 = [(0.0, t0), (t1, e1)]
    pick = PART2.get(tl["file"])
    cards = [c["start"] for c in tl["cards"] if c["text"] == pick] or [c["start"] for c in tl["cards"] if c["start"] >= e1 - .5]
    s2 = (cards[0] - .25) if cards else min(s["s"] for s in sents if s["s"] >= e1) - .2
    ends2 = [s["e"] for s in sents if s["s"] >= s2 and s["e"] - s2 <= MAXLEN - END_CARD]
    e2 = max(ends2) + .35
    return [r1, [(s2, e2)]]


def build(key, part, ranges, tl, parts, mix):
    title = tl["title"]
    kw = KEY[key]
    odir = os.path.join(ROOT, "out", key, "reels")
    os.makedirs(odir, exist_ok=True)
    # the reel's own time line: source ranges laid end to end, then the end card
    segs, t = [], 0.0
    for a, b in ranges:
        segs.append((t, a, b)); t += b - a
    body = t
    dur = body + END_CARD
    def src(tt):
        for o, a, b in segs:
            if tt < o + (b - a):
                return a + (tt - o)
        o, a, b = segs[-1]
        return b
    # sound: the episode mix for those ranges (tiny crossfades at the joins), then a low sting under the end card
    out = []
    for i, (o, a, b) in enumerate(segs):
        x = mix[int(a * SR):int(b * SR)].copy()
        f = int(.04 * SR)
        x[:f] *= np.linspace(0, 1, f)[:, None]
        x[-f:] *= np.linspace(1, 0, f)[:, None]
        out.append(x)
    aud = np.concatenate(out)
    n = int(END_CARD * SR); tt = np.arange(n) / SR
    boom = (np.sin(2 * np.pi * (44 + 28 * np.exp(-tt * 10)) * tt) * np.exp(-tt * 1.6) * .35)
    drone = (np.sin(2 * np.pi * 55 * tt) + .5 * np.sin(2 * np.pi * 82.4 * tt)) * .05 * np.minimum(1, tt / .3) * np.minimum(1, (END_CARD - tt) / 1.2)
    sting = np.stack([boom + drone, boom + drone], 1).astype(np.float32)
    aud = np.concatenate([aud, sting])
    wav = os.path.join(odir, f"part{part}.wav")
    sf.write(wav, aud, SR)
    # text: the file and title at the top, captions, chapter cards, the end card
    def ev(a, b, style, text):
        return f"Dialogue: 0,{A.ass_time(a)},{A.ass_time(b)},{style},,0,0,0,,{text}"
    lines = []
    lines.append(ev(0, dur, "Brand", f"\u25cf AFTERDARK FILES  \u00b7  FILE {tl['file']}"))
    lines.append(ev(0, body, "Title", title))
    lines.append(ev(0, body, "Part", f"PART {part}"))
    words = []
    for o, a, b in segs:
        for w in tl["words"]:
            if a <= w["s"] and w["e"] <= b + .05:
                words.append({**w, "s": w["s"] - a + o, "e": w["e"] - a + o})
    caps, chunk = [], []
    def flush():
        if chunk:
            caps.append([chunk[0]["s"] - .05, chunk[-1]["e"] + .2, " ".join(w["w"] for w in chunk)])
            chunk.clear()
    for w in words:
        if chunk and (w["s"] - chunk[-1]["e"] > .45 or w["p"] != chunk[-1]["p"]):
            flush()
        chunk.append(w)
        if (len(chunk) >= 2 and re.search(r"[.,?!;:]$", w["w"])) or len(chunk) >= 5 or len(" ".join(x["w"] for x in chunk)) > 26:
            flush()
    flush()
    for i in range(len(caps) - 1):
        caps[i][1] = min(caps[i][1], caps[i + 1][0] - .02)
    for a, b, tx in caps:
        lines.append(ev(a, min(b, body), "Cap", tx.replace("{", "(").replace("}", ")")))
    for c in tl["cards"]:
        for o, a, b in segs:
            if a - .3 <= c["start"] < b:
                s0 = c["start"] - a + o
                lines.append(ev(max(0, s0), min(s0 + 2.6, body), "Card", "{\\fad(250,300)}" + c["text"]))
    nxt = "PART 2 IS UP NEXT" if part == 1 else "THE FULL FILE IS ON YOUTUBE"
    lines.append(ev(body, dur, "EndBig", "{\\fad(250,0)}" + f"Comment \u201c{kw}\u201d"))
    lines.append(ev(body, dur, "EndSmall", "{\\fad(250,0)}and I\u2019ll DM you the full story"))
    lines.append(ev(body + .2, dur, "EndTag", "{\\fad(250,0)}" + nxt))
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Brand,JetBrains Mono,30,&H00D2E8EF,&H00D2E8EF,&H00000000,&H00000000,1,0,0,0,100,100,5,0,1,0,0,8,60,60,300,1
Style: Title,Instrument Serif,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,1,0,0,100,100,0,0,1,0,3,8,60,60,352,1
Style: Part,JetBrains Mono,34,&H0047B5FF,&H0047B5FF,&H00000000,&H00000000,1,0,0,0,100,100,8,0,1,0,0,8,60,60,470,1
Style: Cap,Manrope,70,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,4,2,8,70,70,1370,1
Style: Card,JetBrains Mono,38,&H00121B1B,&H00121B1B,&H00D0E7F1,&H00D0E7F1,1,0,0,0,100,100,6,0,3,12,0,8,0,0,600,1
Style: EndBig,Manrope,96,&H0047B5FF,&H0047B5FF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,4,2,5,60,60,0,1
Style: EndSmall,Manrope,56,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,3,2,8,60,60,1060,1
Style: EndTag,JetBrains Mono,34,&H00D2E8EF,&H00D2E8EF,&H00000000,&H00000000,1,0,0,0,100,100,6,0,1,0,0,8,60,60,1170,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ass = os.path.join(odir, f"part{part}.ass")
    open(ass, "w").write(head + "\n".join(lines) + "\n")
    mp4 = os.path.join(odir, f"afterdark_{key}_part{part}_reels_9x16.mp4")
    vf = f"eq=gamma=1.12:saturation=1.05,noise=alls=3:allf=t,ass={ass}:fontsdir={A.FONTS}"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
           "-t", f"{dur:.3f}", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-maxrate", "8000k", "-bufsize", "16000k",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", mp4]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    last = None
    for f in range(int(dur * FPS)):
        tt = f / FPS
        if tt < body:
            st = src(tt)
            pi = max(i for i, p in enumerate(parts) if p["a"] - A.XF / 2 <= st)
            cur = parts[pi]
            img = compose(cur, st)
            if pi > 0 and st < cur["a"] + A.XF / 2 and any(a <= cur["a"] - A.XF / 2 for o, a, b in segs if a <= st):
                w = (st - (cur["a"] - A.XF / 2)) / A.XF
                w = w * w * (3 - 2 * w)
                img = cv2.addWeighted(compose(parts[pi - 1], st), 1 - w, img, w, 0)
            g = min(1.0, tt / .25)
            if g < 1:
                img = cv2.convertScaleAbs(img, alpha=g)
            last = img
        else:
            k = min(1.0, (tt - body) / .35)
            img = cv2.convertScaleAbs(last, alpha=1 - .72 * k)
        ff.stdin.write(img.tobytes())
    ff.stdin.close(); ff.wait()
    if ff.returncode:
        raise SystemExit("ffmpeg failed")
    os.remove(wav)
    return {"file": mp4, "part": part, "duration": round(dur, 2), "ranges": ranges, "keyword": kw, "size": os.path.getsize(mp4)}


def main(key):
    tl = json.load(open(os.path.join(ROOT, "out", key, "timeline.json")))
    parts = A.build_parts(tl, key)
    mix, sr = sf.read(os.path.join(ROOT, "out", key, "mix.wav"), dtype="float32")
    assert sr == SR
    res = []
    for i, ranges in enumerate(cut_points(tl), start=1):
        r = build(key, i, ranges, tl, parts, mix)
        print(f"{key} part {i}: {r['duration']} s, {r['size'] / 1e6:.1f} MB, ranges {[(round(a, 1), round(b, 1)) for a, b in ranges]}")
        res.append(r)
    json.dump(res, open(os.path.join(ROOT, "out", key, "reels", "reels.json"), "w"), indent=1)


if __name__ == "__main__":
    for k in sys.argv[1:]:
        main(k)
