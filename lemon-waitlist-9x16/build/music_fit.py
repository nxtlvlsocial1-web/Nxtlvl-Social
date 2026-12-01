"""Fit the chosen MusicGen take to the reel: cut the rumble MusicGen leaves in its last ~2.5 s, then extend the bed
past 30 s by repeating whole bars (crossfaded) so it covers the end card.

python3 build/music_fit.py [seed]      (from the project root; default seed 11). Writes assets/audio/music.wav.
"""
import os
import sys
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 11
CUT, NEED = 30.0, 33.0

with wave.open(os.path.join(ROOT, "assets", "audio", f"music_s{SEED}.wav")) as w:
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768

# loop length: the lag (3-12 s) whose 2 s window best matches the 2 s before the cut, so repeats join in phase
ref = x[int(CUT * sr) - int(2 * sr):int(CUT * sr)]
best, bl = -1.0, int(4 * sr)
for L in range(int(3 * sr), int(12 * sr), int(0.004 * sr)):
    seg = x[int(CUT * sr) - int(2 * sr) - L:int(CUT * sr) - L]
    c = float(np.dot(ref, seg) / (np.linalg.norm(ref) * np.linalg.norm(seg) + 1e-9))
    if c > best:
        best, bl = c, L
lo, hi = bl - int(0.004 * sr), bl + int(0.004 * sr)
for L in range(lo, hi):
    seg = x[int(CUT * sr) - int(2 * sr) - L:int(CUT * sr) - L]
    c = float(np.dot(ref, seg) / (np.linalg.norm(ref) * np.linalg.norm(seg) + 1e-9))
    if c > best:
        best, bl = c, L
out = x[:int(CUT * sr)].copy()
xf = int(0.06 * sr)
while len(out) < NEED * sr:
    src = x[len(out) - bl - xf:len(out) - bl + int(2 * sr)]
    head = out[-xf:] * np.linspace(1, 0, xf) + src[:xf] * np.linspace(0, 1, xf)
    out = np.concatenate([out[:-xf], head, src[xf:]])
out = out[:int(NEED * sr)]
pcm = (np.clip(out, -1, 1) * 32767).astype("<i2")
with wave.open(os.path.join(ROOT, "assets", "audio", "music.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
print(f"seed {SEED}: loop {bl / sr:.3f} s (corr {best:.2f}), {len(out) / sr:.1f} s")
