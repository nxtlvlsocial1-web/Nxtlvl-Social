"""8-bit drum layer generated on the analysed beat grid: kick on every beat, clap on beats 2 and 4.
So the ear hears exactly the hits the picture lands on. Writes assets/music/drums.wav."""
import json, pathlib, wave
import numpy as np
P = pathlib.Path(__file__).resolve().parent.parent
A = json.loads((P / "plan/audiomap.json").read_text())
B = A["grid"]["beats_sec"]
SR, DUR = 48000, 29.3
out = np.zeros(int(SR * DUR), np.float32)
rng = np.random.default_rng(1)

def crush(x, bits=6):
    q = 2 ** (bits - 1)
    return np.round(x * q) / q

n = int(0.2 * SR); tt = np.arange(n) / SR
freq = 48 + 140 * np.exp(-tt / 0.028)
kick = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-tt / 0.11)
kick[:120] += np.linspace(0.6, 0, 120)                       # click
kick = crush(kick, 6) * 0.9
m = int(0.12 * SR); tc = np.arange(m) / SR
clap = rng.uniform(-1, 1, m) * (np.exp(-tc / 0.045) + 0.5 * np.exp(-np.maximum(tc - 0.012, 0) / 0.02) * (tc > 0.012))
clap = np.diff(np.concatenate([[0], clap]))                  # crude high-pass
clap = crush(clap / np.abs(clap).max(), 5) * 0.55
for k, b in enumerate(B):
    i = int(b * SR)
    out[i:i + n] += kick[:max(0, min(n, len(out) - i))]
    if (k - 3) % 4 in (1, 3):
        out[i:i + m] += clap[:max(0, min(m, len(out) - i))]
out = np.clip(out, -1, 1)
with wave.open(str(P / "assets/music/drums.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32000).astype(np.int16).tobytes())
print("drums: %d kicks" % len(B))
