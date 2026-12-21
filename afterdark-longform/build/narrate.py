"""AFTERDARK FILES long-form: voice one episode and write its timeline.

python3 build/narrate.py stories/file02-one-light-rule.txt      (from afterdark-longform/)

Story format: a header (file, title, yt_title) and '---', then paragraphs of narration with directives on their own
lines: [scene id] switches the picture, [card TEXT] shows a chapter card in a short pause, [title] plays the title
sequence (no narration), [outro] marks the sign-off.
Voice: Kokoro-82M (Apache-2.0, local), one narrator, sentence by sentence, with a pause after each sentence and a
longer one after each paragraph. Word times are spread by syllables inside each sentence.
Writes out/<file>/voice.wav (-16 LUFS) and out/<file>/timeline.json.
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
VOICE, SPEED, SEMI = "am_michael", .94, -.8
GAP_S, GAP_P, CARD_PAUSE, TITLE_LEN, LEAD = .34, .72, 2.3, 5.0, .35
SAY = [(r"\bMr\.", "Mister"), (r"\bMrs\.", "Missus"), (r"\bSt\.", "Saint")]


def syl(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    n = len(re.findall(r"[aeiouy]+", w)) - (1 if w.endswith("e") and not w.endswith(("le", "ee")) and len(w) > 3 else 0)
    return max(1, n)


def trim(x, thr=-50):
    hop = SR // 200
    n = len(x) // hop
    env = 20 * np.log10(np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1)) + 1e-9)
    idx = np.flatnonzero(env > max(thr, env.max() - 46))
    a, b = max(0, idx[0] - 12), min(n, idx[-1] + 20)
    y = x[a * hop: b * hop].copy()
    f = int(.015 * SR); y[:f] *= np.linspace(0, 1, f) ** 2
    f = int(.04 * SR); y[-f:] *= np.linspace(1, 0, f)
    return y


def parse(path):
    head, body = open(path).read().split("\n---\n", 1)
    meta = dict(l.split(": ", 1) for l in head.strip().split("\n"))
    items = []
    for line in body.split("\n"):
        line = line.strip()
        if not line:
            continue
        m = re.match(r"^\[(scene|card|title|outro)\s*(.*)\]$", line)
        if m:
            items.append({"type": m.group(1), "arg": m.group(2).strip()})
        else:
            items.append({"type": "para", "text": line})
    return meta, items


def main(path):
    meta, items = parse(path)
    key = os.path.basename(path).split("-")[0]
    out_dir = os.path.join(ROOT, "out", key)
    os.makedirs(out_dir, exist_ok=True)
    k = Kokoro(os.path.join(CACHE, "models", "kokoro-v1.0.onnx"), os.path.join(CACHE, "voices", "voices-v1.0.bin"))
    r = 2 ** (SEMI / 12)
    t, pieces, words, sents, scenes, cards = LEAD, [], [], [], [], []
    title_at = outro_at = None
    pi = 0
    for it in items:
        if it["type"] == "scene":
            scenes.append({"id": it["arg"], "start": round(t, 3)})
        elif it["type"] == "card":
            t += .25
            cards.append({"text": it["arg"], "start": round(t, 3), "end": round(t + CARD_PAUSE + 1.2, 3)})
            t += CARD_PAUSE
        elif it["type"] == "title":
            t += .3
            title_at = round(t, 3)
            t += TITLE_LEN
        elif it["type"] == "outro":
            t += .6
            outro_at = round(t, 3)
        else:
            pi += 1
            ss = [x for x in re.split(r"(?<=[.?!])\s+", it["text"]) if x.strip()]
            for si, sent in enumerate(ss):
                spoken = sent
                for a_, b_ in SAY:
                    spoken = re.sub(a_, b_, spoken)
                a, sr = k.create(spoken, voice=VOICE, speed=SPEED / r, lang="en-us", trim=False)
                q = Fraction(SR / (r * sr)).limit_denominator(200)
                a = trim(resample_poly(a.astype(np.float64), q.numerator, q.denominator))
                d = len(a) / SR
                ws = [w for w in sent.split() if re.search(r"[A-Za-z0-9]", w)]
                wt = np.array([syl(w) + .4 for w in ws])
                c = np.concatenate([[0], np.cumsum(wt)]) / wt.sum()
                for j, w in enumerate(ws):
                    words.append({"w": w, "s": round(t + d * c[j] - .02, 3), "e": round(t + d * c[j + 1], 3), "p": pi})
                sents.append({"text": sent, "s": round(t, 3), "e": round(t + d, 3), "p": pi})
                pieces.append((t, a))
                t += d + (GAP_S if si < len(ss) - 1 else GAP_P)
        print(f"\r  {t:7.1f} s", end="", flush=True)
    total = t + 4.0                                   # room for the end card
    mix = np.zeros(int(total * SR) + SR)
    for st, a in pieces:
        i0 = int(st * SR); mix[i0:i0 + len(a)] += a
    mix = mix[: int(total * SR)]
    raw = os.path.join(out_dir, "voice_raw.wav")
    sf.write(raw, (mix / max(1e-9, np.max(np.abs(mix))) * .8).astype(np.float32), SR)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "1",
                    os.path.join(out_dir, "voice.wav")], check=True)
    os.remove(raw)
    tl = {"file": meta["file"], "title": meta["title"], "yt_title": meta["yt_title"], "duration": round(total, 3), "title_at": title_at,
          "outro_at": outro_at, "scenes": scenes, "cards": cards, "sentences": sents, "words": words}
    json.dump(tl, open(os.path.join(out_dir, "timeline.json"), "w"), indent=0)
    print(f"\n{key}: {total / 60:.2f} min, {len(sents)} sentences, {len(scenes)} scene cuts, {len(cards)} cards")


if __name__ == "__main__":
    for p in sys.argv[1:]:
        main(p)
