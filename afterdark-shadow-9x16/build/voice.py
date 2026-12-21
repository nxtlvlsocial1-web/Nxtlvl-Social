"""The Shadow reel's narration (one first-person narrator), voiced phrase by phrase, and its caption timing.

python3 build/voice.py      (from the project root; needs kokoro-onnx, numpy, scipy, soundfile, ffmpeg)

Voice: Kokoro-82M (Apache-2.0, runs locally, free). Every phrase in voice/script.json carries an emotion. The emotion
sets the speaking rate, a small pitch move (by playback rate, with Kokoro slowed to match so the pace holds) and the
level; the whole narrator sits a little above the model's pitch so he reads as a boy. Phrases are laid end to end, so
every phrase boundary is exact; inside a phrase the words share the time by syllable count.
Writes voice/phr/*.wav, assets/audio/voice.wav (-16 LUFS), voice/lines.json and build/words.json.
"""
import json
import os
import re
import subprocess
from fractions import Fraction

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from scipy.signal import resample_poly

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = os.path.join(ROOT, "voice")
CACHE = os.path.expanduser("~/.cache/hyperframes/tts")
SR = 48000
LEAD = .1
BASE_ST = 1.4          # the narrator's pitch above the model's, in semitones
BASE_SPEED = 1.03
# emotion -> (speed, semitones, gain dB)
EMO = {"plain": (1.0, 0, 0), "sad": (.9, -.35, -1.0), "list": (1.05, .1, 0), "wonder": (.97, .3, 0), "bright": (1.06, .5, 1.0),
       "soft": (.93, -.2, -1.5), "low": (.9, -.5, -.5), "ask": (1.0, .35, 0), "warm": (.97, .1, 0)}


def syl(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    n = len(re.findall(r"[aeiouy]+", w)) - (1 if w.endswith("e") and not w.endswith(("le", "ee")) and len(w) > 3 else 0)
    return max(1, n)


def fade(x, thr=-52):
    """Trim the model's silence, keep 70 ms of air before the first sound and 120 ms after the last, soften the edges."""
    hop = SR // 200
    n = len(x) // hop
    env = 20 * np.log10(np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1)) + 1e-9)
    idx = np.flatnonzero(env > max(thr, env.max() - 48))
    a_, b_ = max(0, idx[0] - 14), min(n, idx[-1] + 24)
    y = x[a_ * hop: b_ * hop].copy()
    f = int(.02 * SR); y[:f] *= np.linspace(0, 1, f) ** 2
    f = int(.05 * SR); y[-f:] *= np.linspace(1, 0, f)
    return y


def main():
    spec = json.load(open(os.path.join(V, "script.json")))
    voice = spec["voice"]
    os.makedirs(os.path.join(V, "phr"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "assets", "audio"), exist_ok=True)
    k = Kokoro(os.path.join(CACHE, "models", "kokoro-v1.0.onnx"), os.path.join(CACHE, "voices", "voices-v1.0.bin"))
    out, lines, words, t = [], [], [], LEAD
    for i, (take, gap, phrases) in enumerate(spec["lines"]):
        t0, plist = t, []
        for n, (text, emo, pause) in enumerate(phrases):
            sp, st, gdb = EMO[emo]
            r = 2 ** ((st + BASE_ST) / 12)             # pitch by playback rate; Kokoro speaks slower to keep the pace
            a, sr = k.create(text, voice=voice, speed=sp * BASE_SPEED / r, lang="en-us", trim=False)
            q = Fraction(SR / (r * sr)).limit_denominator(200)
            a = resample_poly(a.astype(np.float64), q.numerator, q.denominator)
            a = fade(a) * 10 ** (gdb / 20)
            sf.write(os.path.join(V, "phr", f"{take}_{n}.wav"), a.astype(np.float32), SR)
            d = len(a) / SR
            ws = [w for w in text.split() if re.search(r"[A-Za-z0-9]", w)]
            wt = np.array([syl(w) + .35 for w in ws])
            c = np.concatenate([[0], np.cumsum(wt)]) / wt.sum()
            for j, w in enumerate(ws):
                words.append({"line": i + 1, "phrase": n, "w": w, "s": round(t + d * c[j] - .02, 3), "e": round(t + d * c[j + 1], 3)})
            plist.append({"text": text, "s": round(t, 3), "e": round(t + d, 3)})
            out.append((t, a))
            t += d + (pause if n < len(phrases) - 1 else 0)
        lines.append({"line": i + 1, "take": take, "text": " ".join(p[0] for p in phrases), "start": round(t0, 3), "end": round(t, 3), "phrases": plist})
        print(f"  {t0:6.2f}-{t:6.2f}  {lines[-1]['text']}")
        t += gap
    total = t + .15
    mix = np.zeros(int(total * SR) + SR)
    for st_, a in out:
        i0 = int(st_ * SR); mix[i0:i0 + len(a)] += a
    mix = mix[: int(total * SR)]
    raw = os.path.join(V, "voice_raw.wav")
    sf.write(raw, (mix / max(1e-9, np.max(np.abs(mix))) * .8).astype(np.float32), SR)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "1",
                    os.path.join(ROOT, "assets", "audio", "voice.wav")], check=True)
    os.remove(raw)
    json.dump({"duration": round(total, 3), "lines": lines}, open(os.path.join(V, "lines.json"), "w"), indent=1)
    json.dump(words, open(os.path.join(ROOT, "build", "words.json"), "w"), indent=0)
    print(f"voice.wav {total:.2f} s, {len(words)} words")


if __name__ == "__main__":
    main()
