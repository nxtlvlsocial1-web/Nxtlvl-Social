"""Fit the real VO take under 30 s and time every word, without a speech model.

  python build/vo30_prep.py [assets/audio/vo30_raw.mp3]

1. Finds the spoken phrases (the take has a clear pause after every phrase of the script).
2. Tightens the pauses (section breaks keep more air than the pauses inside a beat), then, only if that is not
   enough, speeds the voice up with a pitch-preserving atempo of at most a few per cent.
3. Times each word: a phrase's start and end come straight from the audio; the words inside a phrase are spread by
   syllable count, and each inner boundary snaps to the quietest 10 ms within 0.1 s.

Writes assets/audio/vo30.mp3, plan/vo30_words.json and plan/vo30_prep.json (what was changed).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SR = 44100
HOP = 0.01
TARGET_END = 28.45          # last word must end by here (DUR = vo_end + 1.4 <= 30)
MAX_TEMPO = 1.06

PHRASES = [
    "Same prompt.", "Same Claude.", "Only one of these looks like a studio made it.",
    "The difference isn't a longer prompt.", "It's four decisions.",
    "Movement.", "Wind up,", "overshoot,", "settle.",
    "Light.", "One key,", "one rim,", "one bright spot.",
    "Camera.", "A real lens.", "One move.",
    "Sound.", "Without it,", "nothing has weight.",
    "All four are in one Claude skill.", "One idea in,", "a directed shot out.",
    "Comment \"Studio\" and I'll send it to you.",
]
# pause AFTER these phrases is a section break: keep it longer
SECTION_END = {2, 4, 8, 12, 15, 18, 19, 21}


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def envelope(x):
    h = int(SR * HOP)
    n = len(x) // h
    rms = np.sqrt(np.mean(x[:n * h].reshape(n, h) ** 2, axis=1) + 1e-12)
    return 20 * np.log10(rms)


def segments(db, thr=-40.0, min_gap=0.22, min_len=0.08):
    on = db > thr
    segs, i, n = [], 0, len(on)
    while i < n:
        if on[i]:
            j = i
            while j < n and on[j]:
                j += 1
            segs.append([i * HOP, j * HOP])
            i = j
        else:
            i += 1
    merged = []
    for s in segs:
        if merged and s[0] - merged[-1][1] < min_gap:
            merged[-1][1] = s[1]
        else:
            merged.append(s)
    return [s for s in merged if s[1] - s[0] >= min_len]


def syllables(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and not w.endswith(("le", "ee")) and n > 1:
        n -= 1
    return max(1, n)


# Word onsets read off the loudness envelope of this take (raw seconds): stop closures (k, p, b, t, d) and fricatives
# (s, f, th) show as dips, so every word an edit cue hangs on is placed by hand; the rest are spread by syllables.
ONSETS = {
    2: [2.58, 2.80, 3.05, 3.20, 3.39, 3.63, 3.81, 3.92, 4.19, 4.50],
    3: [5.40, 5.51, 5.95, 6.17, 6.25, 6.70],
    4: [7.54, 7.78, 8.12],
    10: [13.96, 14.26], 11: [14.97, 15.22], 12: [16.03, 16.30, 16.51],
    14: [18.30, 18.48, 18.78], 15: [19.66, 19.84],
    18: [22.64, 23.15, 23.41],
    19: [24.22, 24.48, 24.86, 25.00, 25.28, 25.58, 25.85],
    20: [26.66, 26.85, 27.24],
    21: [27.81, 27.93, 28.39, 28.75],
    22: [29.46, 29.88, 30.30, 30.63, 30.93, 31.16, 31.24, 31.32],
}


def time_words(phrase, s, e, db, onsets=None):
    ws = phrase.split()
    if onsets:
        assert len(onsets) == len(ws), phrase
        st = [max(s, o) for o in onsets]
        return [{"w": w, "s": st[k], "e": st[k + 1] if k + 1 < len(ws) else e} for k, w in enumerate(ws)]
    wt = np.array([syllables(w) + 0.6 for w in ws], float)
    edges = s + (e - s) * np.concatenate([[0], np.cumsum(wt) / wt.sum()])
    for k in range(1, len(ws)):  # snap inner boundaries to the quietest point nearby
        a, b = int((edges[k] - 0.1) / HOP), int((edges[k] + 0.1) / HOP)
        a, b = max(a, int(s / HOP) + 1), min(b, int(e / HOP) - 1)
        if b > a:
            edges[k] = (a + int(np.argmin(db[a:b]))) * HOP
    edges = np.maximum.accumulate(edges)
    return [{"w": w, "s": float(edges[k]), "e": float(edges[k + 1])} for k, w in enumerate(ws)]


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "assets/audio/vo30_raw.mp3"
    x = decode(src)
    db = envelope(x)
    segs = segments(db)
    if len(segs) != len(PHRASES):
        for s in segs:
            print(f"  {s[0]:.2f}-{s[1]:.2f}")
        sys.exit(f"found {len(segs)} spoken phrases, the script has {len(PHRASES)}: check the take")

    # rebuild with tighter pauses (pieces keep 40 ms before and 80 ms after the speech so no tail is clipped)
    PRE, POST, LEAD = 0.04, 0.08, 0.10
    out, words, t = [np.zeros(int(LEAD * SR), np.float32)], [], LEAD
    gaps = []
    for k, (s, e) in enumerate(segs):
        a, b = max(0.0, s - PRE), min(len(x) / SR, e + POST)
        piece = x[int(a * SR):int(b * SR)].copy()
        f = min(len(piece) // 2, int(0.012 * SR))
        piece[:f] *= np.linspace(0, 1, f)
        piece[-f:] *= np.linspace(1, 0, f)
        shift = t - a
        for w in time_words(PHRASES[k], s, e, db, ONSETS.get(k)):
            words.append({"w": w["w"], "s": w["s"] + shift, "e": w["e"] + shift})
        out.append(piece)
        t += len(piece) / SR
        if k + 1 < len(segs):
            g = segs[k + 1][0] - e
            new = max(0.32, 0.76 * g) if k in SECTION_END else max(0.19, 0.58 * g)
            sil = max(0.0, new - PRE - POST)
            gaps.append((round(g, 3), round(new, 3)))
            out.append(np.zeros(int(sil * SR), np.float32))
            t += sil
    y = np.concatenate(out + [np.zeros(int(0.5 * SR), np.float32)])
    end_speech = words[-1]["e"]
    tempo = max(1.0, end_speech / TARGET_END)
    if tempo > MAX_TEMPO:
        sys.exit(f"needs atempo {tempo:.3f} even with tight pauses: too fast, re-record or cut a pause rule")

    tmp = ROOT / "assets/audio/_vo30_tight.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", str(tmp)],
                   input=y.tobytes(), check=True)
    af = f"atempo={tempo:.5f}" if tempo > 1.0005 else "anull"
    dst = ROOT / "assets/audio/vo30.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", af, "-c:a", "libmp3lame", "-b:a", "192k",
                    str(dst)], check=True)
    tmp.unlink()
    for w in words:
        w["s"], w["e"] = round(w["s"] / tempo, 3), round(w["e"] / tempo, 3)
    (ROOT / "plan/vo30_words.json").write_text(json.dumps(words, indent=0))
    info = {"source": src.name, "raw_speech": [round(segs[0][0], 3), round(segs[-1][1], 3)],
            "phrases": [[round(s, 3), round(e, 3)] for s, e in segs], "pauses_old_new": gaps,
            "atempo": round(tempo, 4), "vo_end": words[-1]["e"]}
    (ROOT / "plan/vo30_prep.json").write_text(json.dumps(info, indent=1))
    print(f"raw speech {segs[0][0]:.2f}-{segs[-1][1]:.2f} s ({segs[-1][1]-segs[0][0]:.2f} s), "
          f"tight {end_speech:.2f} s, atempo {tempo:.3f}, words end {words[-1]['e']:.2f} s")


if __name__ == "__main__":
    main()
