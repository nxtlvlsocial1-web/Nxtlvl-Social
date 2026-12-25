"""AFTERDARK TRUE FILES as a vertical part series: one long-form cut into 45-59 s parts for Reels and Shorts.

python3 build/parts.py <key> plan           print where the parts split (at narration line breaks)
python3 build/parts.py <key> <n>|all        assemble part n (1-based), or every part whose frames are rendered

Needs out/<key>/timeline.json and voice.wav (the long-form's), the portrait frames in out/<key>_tall/frames (render them
with: bash build/render.sh <key> <key>_tall 3, after writing out/<key>_tall/timeline.json with size [1080, 1920]) and
stories/<key>_parts.json: {"titles": ["part 1 title", ...], "hooks": ["top"|"low", ...]} (titles say what each part is).

Each part: a hook card (PART n OF N and the part's title) over the opening shot, the 9:16 captions, facts, stamps, labels,
chapter cards and lists that fall inside it, the brand header, and an end card that points to the next part (the last part
ends on the long-form's question). The sound is the long-form's score with only this part's narration: the next line is
cut out of the tail, so the end card has music under it and no stray voice. Master -14 LUFS like the rest.
Writes out/<key>_parts/p<n>.ass, p<n>.wav and renders/parts/nxtlvl_afterdark-<key>-part<n>_reels_9x16.mp4.
"""
import json
import math
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assemble as A  # noqa: E402

ROOT, SR, FPS, FONTS = A.ROOT, A.SR, A.FPS, A.FONTS
TAIL, MAXLEN, LEAD = 2.6, 59.0, .35
YEL, WHITE = A.YEL, A.WHITE

STY_X = """
Style: PartN,JetBrains Mono,40,&H003FD2FF,&H003FD2FF,&H00000000,&H00000000,1,0,0,0,100,100,8,0,1,0,0,5,60,60,0,1
Style: PartT,Manrope,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,1,0,1,7,3,5,70,70,0,1
Style: Label,JetBrains Mono,28,&H00FFFFFF,&H00FFFFFF,&H90000000,&H90000000,1,0,0,0,100,100,4,0,3,12,0,5,60,60,0,1
Style: ChN,JetBrains Mono,34,&H003FD2FF,&H003FD2FF,&H00000000,&H00000000,1,0,0,0,100,100,10,0,1,0,0,5,60,60,0,1
Style: ChT,Manrope,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,4,0,1,6,2,5,70,70,0,1
Style: Title,Manrope,104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,3,0,1,7,3,5,70,70,0,1
Style: TSub,Instrument Serif,64,&H00C8B4FF,&H00C8B4FF,&H00000000,&H96000000,0,1,0,0,100,100,0,0,1,4,2,5,70,70,0,1
Style: List,Manrope,46,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,1,0,1,4,2,4,60,60,0,1
Style: LHead,JetBrains Mono,30,&H003FD2FF,&H003FD2FF,&H00000000,&H00000000,1,0,0,0,100,100,6,0,1,0,0,4,60,60,0,1"""


def load(key):
    tl = json.load(open(os.path.join(ROOT, "out", key, "timeline.json")))
    meta = json.load(open(os.path.join(ROOT, "stories", f"{key}_parts.json"))) if os.path.exists(os.path.join(ROOT, "stories", f"{key}_parts.json")) else {}
    return tl, meta


def plan(tl):
    """Split at narration line starts so every part (with its end card) runs 45-59 s and the parts are about equal."""
    L = tl["lines"]; total = L[-1]["e"]
    n = max(1, math.ceil(total / 55))
    while True:
        cuts = [0]
        for k in range(1, n):
            goal = k * total / n
            i = min(range(cuts[-1] + 1, len(L)), key=lambda j: abs(L[j]["s"] - goal))
            cuts.append(i)
        cuts.append(len(L))
        parts = []
        for k in range(n):
            i0, i1 = cuts[k], cuts[k + 1] - 1
            a = 0.0 if k == 0 else max(L[i0 - 1]["e"] + .05, L[i0]["s"] - LEAD)
            last = k == n - 1
            ve = L[i1]["e"] + .2
            b = tl["duration"] if last else ve + TAIL
            parts.append({"n": k + 1, "i0": i0, "i1": i1, "a": round(a, 3), "ve": round(ve, 3), "b": round(b, 3), "len": round(b - a, 2), "last": last})
        if all(p["len"] <= MAXLEN for p in parts) and len(set(cuts)) == len(cuts):
            return parts
        n += 1


def mix(tl, key, p, stems):
    mus, amb, sfx, vo, fx = stems
    N = len(mus); t = np.arange(N) / SR
    keep = ((t >= p["a"]) & (t <= p["ve"])).astype(float)
    ramp = int(.012 * SR); keep = np.convolve(keep, np.ones(ramp) / ramp, mode="same")
    v = vo * keep; f = fx * keep[:, None]
    hop = SR // 100; nf = N // hop
    lev = np.sqrt(np.mean(v[: nf * hop].reshape(nf, hop) ** 2, axis=1))
    gate = np.convolve((lev > .012).astype(float), np.ones(30) / 30, mode="same")
    gate = np.pad(np.clip(np.repeat(gate, hop), 0, 1), (0, N - nf * hop))[:N]
    m = mus * (1 - .55 * gate)[:, None] + amb * (1 - .45 * gate)[:, None] + sfx * (1 - .25 * gate)[:, None] + np.stack([v, v], 1) * 1.05 + f
    i0, i1 = int(p["a"] * SR), min(N, int(p["b"] * SR))
    seg = m[i0:i1].copy()
    fi, fo = (int(.25 * SR) if p["n"] > 1 else 0), int(.8 * SR)
    if fi:
        seg[:fi] *= np.linspace(0, 1, fi)[:, None]
    seg[-fo:] *= np.linspace(1, 0, fo)[:, None]
    seg /= np.max(np.abs(seg)) + 1e-9
    out = os.path.join(ROOT, "out", f"{key}_parts"); os.makedirs(out, exist_ok=True)
    raw = os.path.join(out, f"p{p['n']}_raw.wav"); wav = os.path.join(out, f"p{p['n']}.wav")
    sf.write(raw, (seg * .85).astype(np.float32), SR)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", "loudnorm=I=-14:TP=-2.2:LRA=11", "-ar", str(SR), "-ac", "2", wav], check=True)
    os.remove(raw)
    return wav


def stems_for(tl, key):
    cache = os.path.join(ROOT, "out", f"{key}_parts", "stems.npz")
    if os.path.exists(cache):
        z = np.load(cache)
        return tuple(z[k].astype(np.float64) for k in ("mus", "amb", "sfx", "vo", "fx"))
    D = A.story_cfg(key)
    vo, vsr = sf.read(os.path.join(ROOT, "out", key, "voice.wav"), dtype="float64")
    if vo.ndim > 1:
        vo = vo.mean(1)
    mus, amb, sfx = A.score(tl, D, False)
    N = len(mus)
    vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
    fx = A.voices(tl, key, N)
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    np.savez(cache, **{k: v.astype(np.float32) for k, v in zip(("mus", "amb", "sfx", "vo", "fx"), (mus, amb, sfx, vo, fx))})
    return mus, amb, sfx, vo, fx


def write_ass(tl, meta, parts, p, path):
    ev = []
    a0, b0, ve = p["a"], p["b"], p["ve"]
    sh = lambda x: x - a0
    E = lambda a, b, st, txt, layer=0: ev.append(f"Dialogue: {layer},{A.at(sh(a))},{A.at(sh(b))},{st},,0,0,0,,{txt}") if b > a0 and a < b0 else None
    n, N = p["n"], len(parts)
    titles = meta.get("titles", []); hooks = meta.get("hooks", [])
    title = titles[n - 1] if n - 1 < len(titles) else ""
    hy = 1090 if (hooks[n - 1] if n - 1 < len(hooks) else "top") == "low" else 500
    h1 = a0 + 2.1
    # the hook card: PART n OF N and the part's title (the cover frame)
    A.box(E, a0, h1, 0, hy - 150, 1080, 300, "&H50&", 3, (0, 250))
    E(a0, h1, "PartN", r"{\an5\pos(540," + str(hy - 80) + r")\fad(0,250)}" + f"{tl['file']}  ·  PART {n} OF {N}", 4)
    E(a0, h1, "PartT", r"{\an5\pos(540," + str(hy + 30) + r")\fscx112\fscy112\t(0,200,\fscx100\fscy100)\fad(0,250)}" + title, 4)
    end_v = ve if not p["last"] else tl["end_at"]
    # the brand header after the hook card
    E(h1, min(end_v, b0) - .1, "Brand", r"{\pos(540,282)\fad(250,200)}AFTERDARK TRUE FILES")
    E(h1, min(end_v, b0) - .1, "Tag", r"{\pos(540,322)\fad(250,200)}" + f"{tl['file']}  ·  {tl['title'].upper()}  ·  {n}/{N}")
    # captions: this part's lines only (the last line of the story is the end card's question)
    cy = 1330
    for li in range(p["i0"], p["i1"] + 1):
        if li == len(tl["lines"]) - 1:
            continue
        ws = [w for w in tl["words"] if w["line"] == li]
        ps = A.phrases(ws, 4, 18)
        for pi, ph in enumerate(ps):
            nxt = ps[pi + 1][0]["s"] if pi + 1 < len(ps) else ph[-1]["e"] + .2
            for wi, w in enumerate(ph):
                a = w["s"]; b = ph[wi + 1]["s"] if wi + 1 < len(ph) else min(nxt, ph[-1]["e"] + .35)
                txt = " ".join((r"{\c" + YEL + "}" + x["w"] + r"{\c" + WHITE + "}") if x is w else x["w"] for x in ph)
                pop = r"\fscx105\fscy105\t(0,90,\fscx100\fscy100)" if wi == 0 else ""
                y = next((w["y"] for w in tl.get("cap_y", []) if w["s"] <= ph[0]["s"] < w["e"]), cy)   # cap_y: lift or drop captions off a face for a stretch
                E(a, b, "Cap", r"{\pos(540," + str(y) + ")" + pop + "}" + txt, 2)
    for f in tl.get("fx", []):
        if a0 <= f["s"] <= ve:
            E(f["s"], f["e"] + .3, "Voice", r"{\pos(540," + str(cy + 10) + r")\fad(120,150)}" + "\u201c" + f["text"] + "\u201d", 3)
    for o in tl["ov"]:
        a, b, k = o["s"], min(o["e"], ve + .1), o["kind"]
        if b <= a0 + .4 or a >= ve:   # an overlay carried over from the previous part that ends right away would only flash
            continue
        a = max(a, h1 + .05) if k in ("fact", "title", "chapter", "list") and a < h1 else a
        if k == "label":
            E(max(a, h1), b, "Label", r"{\an5\pos(540,400)\fad(150,150)}" + o["text"], 3)
        elif k == "stamp":
            A.stamp(E, a, b, o["text"], 540, o.get("ty", o.get("y", 760)), 880, 140)
        elif k == "fact":
            y = o.get("ty", o.get("y", 520))           # ty: the height in the 9:16 parts, where y is the long-form's
            fs = o.get("rfs", min(150, int(1450 / max(8, len(o["text"])))))
            E(a, b, "Big", r"{\q2\pos(540," + str(y) + r")\fs" + str(fs) + r"\fscx140\fscy140\alpha&HFF&\t(0,140,\fscx100\fscy100\alpha&H00&)\fad(0,150)}" + o["text"], 3)
            if o.get("sub"):
                E(a + .1, b, "Sub", r"{\pos(540," + str(y + 105) + r")\fad(150,150)}" + o["sub"], 3)
        elif k == "title":
            A.box(E, a, b, 0, 400, 1080, 330, "&H50&", 3, (250, 300))
            E(a + .1, b, "ChN", r"{\an5\pos(540,455)\fad(300,300)}" + f"AFTERDARK TRUE FILES  ·  {tl['file']}", 4)
            E(a, b, "Title", r"{\an5\pos(540,560)\fscx125\fscy125\alpha&HFF&\t(0,260,\fscx100\fscy100\alpha&H00&)\fad(0,300)}" + o["text"], 4)
            E(a + .35, b, "TSub", r"{\an5\pos(540,660)\fad(300,300)}" + o.get("sub", ""), 4)
        elif k == "chapter":
            A.box(E, a, b, 0, 400, 1080, 260, "&H48&", 3, (180, 250))
            E(a, b, "ChN", r"{\an5\pos(540,470)\fad(180,250)}" + f"CHAPTER {o['n']}", 4)
            E(a, b, "ChT", r"{\an5\pos(540,570)\fscx115\fscy115\alpha&HFF&\t(0,200,\fscx100\fscy100\alpha&H00&)\fad(0,250)}" + o["text"], 4)
        elif k == "list":
            items, mt = o["items"], o.get("mt") or [a + i * .8 for i in range(len(o["items"]))]
            x0, y0, lh = 110, 470, 82
            A.box(E, a, b, x0 - 50, y0 - 80, 960, 80 + lh * len(items) + 40, "&H58&", 3, (200, 250))
            E(a, b, "LHead", r"{\an4\pos(" + str(x0) + "," + str(y0 - 36) + r")\fad(200,250)}" + (o.get("head") or "THE THEORIES"), 4)
            for i, it in enumerate(items):
                E(max(mt[i], a), b, "List", r"{\an4\pos(" + str(x0) + "," + str(y0 + 30 + i * lh) + r")\alpha&HFF&\t(0,150,\alpha&H00&)\fad(0,250)}{\c" + YEL + "}" + f"{i + 1}." + r"{\c" + WHITE + "}  " + it, 4)
    # the end card
    if p["last"]:
        e0 = tl["end_at"] - .05
        q = tl["lines"][-1]["text"]
        E(e0, b0, "Sub", r"{\an7\pos(0,0)\p1\bord0\shad0\1c&H000000&\1a&H78&\fad(300,0)}m 0 0 l 1080 0 l 1080 1920 l 0 1920{\p0}", 3)
        E(e0, b0, "EndQ", r"{\pos(540,560)\fscx110\fscy110\alpha&HFF&\t(0,220,\fscx100\fscy100\alpha&H00&)}" + q, 4)
        E(e0 + 1.0, b0, "EndF", r"{\pos(540,1180)\fad(250,0)}Follow @nxtlvlafterdark", 4)
        E(e0 + 1.2, b0, "Brand", r"{\pos(540,1245)\fad(250,0)}FOR MORE TRUE FILES", 4)
    else:
        e0 = ve + .05
        nt = titles[n] if n < len(titles) else ""
        dy = int(tl.get("teaser_dy", {}).get(str(n), 0))   # per part: push the "next part" teaser down, clear of something in the shot
        E(e0, b0, "Sub", r"{\an7\pos(0,0)\p1\bord0\shad0\1c&H000000&\1a&H70&\fad(250,0)}m 0 0 l 1080 0 l 1080 1920 l 0 1920{\p0}", 3)
        E(e0, b0, "PartN", r"{\pos(540," + str(640 + dy) + r")\fad(200,0)}NEXT  ·  PART " + str(n + 1), 4)
        E(e0, b0, "PartT", r"{\pos(540," + str(760 + dy) + r")\fscx110\fscy110\t(0,200,\fscx100\fscy100)\fad(200,0)}" + nt, 4)
        fy = int(tl.get("follow_dy", {}).get(str(n), 0))   # per part: move the follow line too, when the teaser goes below it
        E(e0 + .5, b0, "EndF", r"{\pos(540," + str(1180 + fy) + r")\fad(250,0)}Follow @nxtlvlafterdark", 4)
        E(e0 + .7, b0, "Brand", r"{\pos(540," + str(1245 + fy) + r")\fad(250,0)}SO YOU DON'T MISS IT", 4)
    open(path, "w").write(A.head(1080, 1920, A.STY_P + STY_X) + "\n".join(ev) + "\n")
    return len(ev)


def build(key, which):
    tl, meta = load(key)
    parts = plan(tl)
    if which == "plan":
        for p in parts:
            print(f"part {p['n']}: {p['a']:7.2f}-{p['b']:7.2f}  {p['len']:5.1f} s  lines {p['i0']}-{p['i1']}  | {tl['lines'][p['i0']]['text'][:70]}")
        return
    frames = os.path.join(ROOT, "out", f"{key}_tall", "frames")
    todo = parts if which == "all" else [parts[int(which) - 1]]
    stems = None
    os.makedirs(os.path.join(ROOT, "renders", "parts"), exist_ok=True)
    for p in todo:
        f0, nf = round(p["a"] * FPS), round((p["b"] - p["a"]) * FPS)
        nf = min(nf, round(tl["duration"] * FPS) - f0)   # the last part ends on the last frame (rounding can ask for one past it)
        missing = [i for i in range(f0, f0 + nf) if not os.path.exists(os.path.join(frames, f"f{i:05d}.jpg"))]
        if missing:
            continue
        mp4 = os.path.join(ROOT, "renders", "parts", f"nxtlvl_afterdark-{key}-part{p['n']}_reels_9x16.mp4")
        if os.path.exists(mp4) and which == "all":
            continue
        stems = stems or stems_for(tl, key)
        wav = mix(tl, key, p, stems)
        ass = os.path.join(ROOT, "out", f"{key}_parts", f"p{p['n']}.ass")
        write_ass(tl, meta, parts, p, ass)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-start_number", str(f0), "-i", os.path.join(frames, "f%05d.jpg"), "-i", wav,
                        "-vf", f"ass={ass}:fontsdir={FONTS},format=yuv420p", "-frames:v", str(nf),
                        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "9M", "-bufsize", "18M", "-profile:v", "high", "-g", "48",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", mp4 + ".tmp.mp4"], check=True)
        os.replace(mp4 + ".tmp.mp4", mp4)
        print(f"ok {key} part {p['n']} {p['len']:.1f} s {os.path.getsize(mp4) // 1024} KB -> {mp4}")


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
