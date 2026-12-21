"""AFTERDARK TRUE FILES: voice a cut (the long-form or its reel) and write its timeline (cues for the 3D shots, words, overlays).

python3 build/narrate.py stories/dbcooper.json      (from afterdark-truefiles-16x9/)

A story may add "say" ([regex, spoken] pairs for numbers and names), "size" ([w, h] of the frame, default 1920x1080) and,
on a line, "chapter" (a chapter card shown over a pause of "pre" seconds before the line, on the line's first shot).

Voice: Kokoro-82M (Apache-2.0, local), line by line, a short pause between lines. Word times are spread by syllables
inside each line. A line's shots start where their first word starts (the first shot a little before the voice).
A line may add "pause" (seconds after it) and "fx": other voices said right after it ("after": true), each written to
out/<key>/fx_<n>.wav for assemble.py to place and treat (near, far, deep).
Writes out/<key>/voice.wav (-16 LUFS) and out/<key>/timeline.json.
"""
import json
import os
import re
import subprocess
import sys
from fractions import Fraction

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from scipy.signal import resample_poly

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.expanduser("~/.cache/hyperframes/tts")
SR = 48000
GAP, LEAD, CUT_EARLY, END_HOLD = .22, .3, .18, 2.4
SAY = [(r"\b1900\b", "nineteen hundred"), (r"\b1872\b", "eighteen seventy-two"), (r"\b1518\b", "fifteen eighteen"), (r"\b15th\b", "fifteenth"), (r"\b26th\b", "twenty-sixth"),
       (r"MacArthur", "Mac Arthur"), (r"\b4th\b", "fourth"), (r"\b1,701\b", "seventeen hundred and one"), (r"\b1884\b", "eighteen eighty-four"),
       (r"\b2006\b", "two thousand and six"), (r"\b50 and 400\b", "fifty and four hundred"), (r"Troffea", "Troff-ay-ah"), (r"Vitus", "Vy-tus"),
       (r"\b1307\b", "thirteen oh seven"), (r"\b1207\b", "twelve oh seven"), (r"\b24-hour\b", "twenty-four hour"), (r"\b2 AM\b", "two A.M."),
       (r"\b3:30\b", "three thirty"), (r"\b4:44\b", "four forty-four"), (r"\b3:12 AM\b", "three twelve A.M.")]


def syl(w):
    w = re.sub(r"[^a-z0-9]", "", w.lower())
    if w.isdigit():
        return 2 * len(w)
    n = len(re.findall(r"[aeiouy]+", w)) - (1 if w.endswith("e") and not w.endswith(("le", "ee")) and len(w) > 3 else 0)
    return max(1, n)


def trim(x, thr=-50):
    hop = SR // 200
    n = len(x) // hop
    env = 20 * np.log10(np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1)) + 1e-9)
    idx = np.flatnonzero(env > max(thr, env.max() - 46))
    a, b = max(0, idx[0] - 8), min(n, idx[-1] + 16)
    y = x[a * hop: b * hop].copy()
    f = int(.01 * SR); y[:f] *= np.linspace(0, 1, f) ** 2
    f = int(.04 * SR); y[-f:] *= np.linspace(1, 0, f)
    return y


def main(path):
    S = json.load(open(path))
    key = S["key"]
    say_list = [tuple(x) for x in S.get("say", [])] + SAY
    out = os.path.join(ROOT, "out", key)
    os.makedirs(out, exist_ok=True)
    k = Kokoro(os.path.join(CACHE, "models", "kokoro-v1.0.onnx"), os.path.join(CACHE, "voices", "voices-v1.0.bin"))
    r = 2 ** (S.get("semi", 0) / 12)
    def say(text, voice, speed, semi):
        rr = 2 ** (semi / 12)
        for a_, b_ in say_list:
            text = re.sub(a_, b_, text)
        a, sr = k.create(text, voice=voice, speed=speed / rr, lang="en-gb" if voice.startswith("b") else "en-us", trim=False)
        q = Fraction(SR / (rr * sr)).limit_denominator(200)
        return trim(resample_poly(a.astype(np.float64), q.numerator, q.denominator))
    t, pieces, words, lines, cues, ovs, fxs = LEAD, [], [], [], [], [], []
    for li, L in enumerate(S["lines"]):
        spoken = L.get("spoken", L["text"])
        for a_, b_ in say_list:
            spoken = re.sub(a_, b_, spoken)
        chap_t = None
        if L.get("chapter"):
            chap_t = t; t += L.get("pre", 1.8)
            ovs.append({"kind": "chapter", "text": L["chapter"], "n": L.get("n", ""), "s": round(chap_t + .15, 3), "e": round(t + .6, 3), "line": li})
        a, sr = k.create(spoken, voice=S["voice"], speed=S.get("speed", 1.0) / r, lang="en-gb" if S["voice"].startswith("b") else "en-us", trim=False)
        q = Fraction(SR / (r * sr)).limit_denominator(200)
        a = trim(resample_poly(a.astype(np.float64), q.numerator, q.denominator))
        d = len(a) / SR
        ws = [w for w in L["text"].split() if re.search(r"[A-Za-z0-9]", w)]
        wt = np.array([syl(w) + .45 + (.5 if re.search(r"[.?!,]$", w) else 0) for w in ws])
        c = np.concatenate([[0], np.cumsum(wt)]) / wt.sum()
        lw = [{"w": w, "s": round(t + d * c[j], 3), "e": round(t + d * c[j + 1], 3), "line": li} for j, w in enumerate(ws)]
        words += lw
        lines.append({"text": L["text"], "s": round(t, 3), "e": round(t + d, 3)})
        for sh in L["shots"]:
            sid, wi = (sh, 0) if isinstance(sh, str) else sh
            s0 = (lw[wi]["s"] - (CUT_EARLY if wi == 0 else .06)) if cues else 0
            if chap_t is not None and wi == 0 and cues:
                s0 = chap_t
            cues.append({"id": sid, "s": round(max(0, s0), 3), "line": li, "marks": {m: lw[i]["s"] for m, i in L.get("marks", {}).items()}})
        for o in L.get("ov", []):
            o = dict(o); o["s"] = lw[o["at"]]["s"] - .05; o["e"] = lw[o["to"]]["s"] if "to" in o else None; o["line"] = li
            if "marks" in o:
                o["mt"] = [round(lw[i]["s"] - .05, 3) for i in o["marks"]]
            ovs.append(o)
        pieces.append((t, a))
        t += d + GAP + L.get("pause", 0)
        for fx in L.get("fx", []):
            fa = say(fx["text"], fx["voice"], fx.get("speed", 1.0), fx.get("semi", 0))
            st = fxs[-1]["s"] + fx["overlap"] if fx.get("overlap") and fxs else t
            fn = f"fx_{len(fxs)}.wav"; sf.write(os.path.join(out, fn), fa.astype(np.float32), SR)
            fxs.append({"s": round(st, 3), "e": round(st + len(fa) / SR, 3), "text": fx["text"], "file": fn, "gain": fx.get("gain", 1.0), "proc": fx.get("proc", "near"), "pan": fx.get("pan", 0), "line": li})
            t = max(t, st + len(fa) / SR + GAP + .1)
    total = round(t - GAP + END_HOLD, 3)
    for i, c in enumerate(cues):
        c["e"] = cues[i + 1]["s"] if i + 1 < len(cues) else total
    for o in ovs:
        if o["e"] is None:
            o["e"] = next((c["e"] for c in cues if c["s"] <= o["s"] + .1 and c["e"] > o["s"] + .1), lines[o["line"]]["e"] + .25)
    mix = np.zeros(int(total * SR) + SR)
    for st, a in pieces:
        i0 = int(st * SR); mix[i0:i0 + len(a)] += a
    mix = mix[: int(total * SR)]
    raw = os.path.join(out, "voice_raw.wav")
    sf.write(raw, (mix / max(1e-9, np.max(np.abs(mix))) * .8).astype(np.float32), SR)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "1", os.path.join(out, "voice.wav")], check=True)
    os.remove(raw)
    tl = {"key": key, "file": S["file"], "title": S["title"], "size": S.get("size", [1920, 1080]), "duration": total, "end_at": lines[-1]["s"], "lines": lines, "words": words, "cues": cues, "ov": ovs, "fx": fxs}
    json.dump(tl, open(os.path.join(out, "timeline.json"), "w"), indent=1)
    print(f"{key}: {total:.1f} s, {len(lines)} lines, {len(cues)} shots")
    for c in cues:
        print(f"  {c['s']:6.2f}-{c['e']:6.2f}  {c['id']}")


if __name__ == "__main__":
    main(sys.argv[1])
