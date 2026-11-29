"""Voiceover for the owner's Colibri reel (src/kimi.mp4: burned-in word-by-word captions, music, no voice), aligned to the
captions. plan/captions.json holds every caption phrase and the second it lights up (read off the frames, 5 per second),
grouped into sentences; the 0-3.5 s hook and the CTA read the on-screen text.

Each sentence is read whole by Kokoro-82M (af_heart, Apache 2.0, local) so it flows; Kokoro's own word timings split it
at the caption phrases; each phrase is then placed so its first word lands on the frame its caption lights up, stretched
with rubberband (pitch kept) only when it would overrun the next caption (at most 1.45x) and eased slightly when it is
much shorter (never below 0.9x; the rest is a natural pause). Writes assets/audio/vo.wav (48 kHz mono, -16 LUFS) and
plan/vo_align.json (per phrase: start, length, window, stretch).
HF_HOME=/root/tts/hf HF_HUB_OFFLINE=1 /root/tts/.venv/bin/python build/vo_align.py
"""
import json
import os
import re
import subprocess

import numpy as np
import soundfile as sf
from kokoro import KPipeline

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE, SPEED, SR, OUT_SR = "af_heart", 1.28, 24000, 48000
DUR = 37.5
LEAD = .02          # the word starts a hair after its caption lights up
GAP = .05           # silence kept before the next caption


def stretch(y, f, tmp):
    """time-stretch by factor f (>1 faster) with rubberband, pitch unchanged"""
    if abs(f - 1) < .01:
        return y
    a, b = os.path.join(tmp, "in.wav"), os.path.join(tmp, "out.wav")
    sf.write(a, y, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af", f"rubberband=tempo={f:.4f}:pitchq=quality", b], check=True)
    return sf.read(b)[0].astype(np.float32)


def main():
    caps = json.load(open(os.path.join(ROOT, "plan", "captions.json")))
    starts = [p[0] for s in caps for p in s] + [DUR - .2]
    kp = KPipeline(lang_code="a")
    tmp = os.path.join(ROOT, "cache"); os.makedirs(tmp, exist_ok=True)
    out = np.zeros(int(DUR * SR), dtype=np.float32)
    log, gi = [], 0
    for sent in caps:
        text = " ".join(p for _, p in sent)
        audio, toks, off = [], [], 0.0
        for r in kp(text, voice=VOICE, speed=SPEED):
            a = np.asarray(r.audio, dtype=np.float32)
            toks += [(t.text, off + t.start_ts, off + t.end_ts) for t in r.tokens if re.search(r"\w", t.text) and t.start_ts is not None]
            audio.append(a); off += len(a) / SR
        y = np.concatenate(audio)
        counts = [len(p.split()) for _, p in sent]
        assert sum(counts) == len(toks), (text, len(toks))
        firsts = np.cumsum([0] + counts[:-1])
        for j, (t_cap, phrase) in enumerate(sent):
            s0 = max(0.0, toks[firsts[j]][1] - .03)
            s1 = (toks[firsts[j + 1]][1] - .03) if j + 1 < len(sent) else min(len(y) / SR, toks[-1][2] + .18)
            seg = y[int(s0 * SR):int(s1 * SR)].copy()
            n = int(.006 * SR); seg[:n] *= np.linspace(0, 1, n); seg[-n:] *= np.linspace(1, 0, n)
            window = starts[gi + 1] - t_cap - GAP
            L = len(seg) / SR
            f = L / window if L > window else max(.9, L / window) if L < window * .8 else 1.0
            f = min(f, 1.45)
            seg = stretch(seg, f, tmp)
            a = int((t_cap + LEAD) * SR)
            b = min(len(out), a + len(seg)); out[a:b] += seg[:b - a]
            log.append({"t": t_cap, "phrase": phrase, "len": round(L, 2), "window": round(window, 2), "stretch": round(f, 3), "placed_len": round(len(seg) / SR, 2)})
            over = len(seg) / SR - window - GAP
            print(f"{t_cap:6.2f}  {L:4.2f}s in {window:4.2f}s  x{f:.2f}  {'OVERLAP %.2fs' % over if over > 0 else ''}  {phrase}")
            gi += 1
    raw = os.path.join(tmp, "vo_raw.wav"); sf.write(raw, out, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=5:release=80:makeup=1.5,loudnorm=I=-16:TP=-2:LRA=9",
                    "-ar", str(OUT_SR), "-ac", "1", os.path.join(ROOT, "assets", "audio", "vo.wav")], check=True)
    json.dump(log, open(os.path.join(ROOT, "plan", "vo_align.json"), "w"), indent=1)
    print("vo.wav written,", len(log), "phrases")


if __name__ == "__main__":
    main()
