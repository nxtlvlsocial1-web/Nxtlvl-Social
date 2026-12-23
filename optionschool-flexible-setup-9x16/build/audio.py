"""Sound for both reels: his voice (already cut) and CC0 effects (no music, by request) on the picture's events.
python build/audio.py  ->  assets/audio/mix.m4a here and in ../optionschool-shrink-the-loss-9x16"""
import os
import subprocess
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OTHER = os.path.join(os.path.dirname(HERE), "optionschool-shrink-the-loss-9x16")
SR = 48000


def load(p, extra=()):
    r = subprocess.run(["ffmpeg", "-v", "error", *extra, "-i", os.path.join(HERE, p), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)


# (time the hit should land, file, level dB, pan, max length s)
FX = {
    1: [(.25, "impactsoft", -17, .3, 1.6), (1.18, "impactsoft", -16, .4, 1.6), (1.66, "impact", -12, .5, 2.6), (3.06, "swooshwind", -20, 0, .5),
        (4.05, "whooshair", -14, 0, .5), (4.90, "whoosh13", -17, 0, .5), (7.80, "impact", -10, 0, 2.6), (8.72, "pop", -16, .3, .2), (9.45, "impactsoft", -18, 0, 1.2), (10.02, "impactsoft", -19, 0, 1.2),
        (11.26, "whoosh13", -18, 0, .5), (13.95, "pop", -19, 0, .2), (14.45, "swooshwind", -17, .3, .5), (15.40, "pop", -17, .5, .2), (16.10, "swipe", -18, .3, .5), (17.05, "impactsoft", -20, .4, 1.0),
        (18.30, "whooshdeep", -12, 0, 1.8), (19.72, "impact", -9, 0, 2.8), (20.12, "whoosh13", -18, 0, .5), (22.95, "swipe", -21, 0, .5), (23.55, "pop", -17, -.3, .2), (27.40, "swipe", -21, 0, .5),
        (28.95, "pop", -17, .2, .2), (31.90, "swipe", -21, 0, .5), (33.10, "pop", -17, .3, .2), (36.04, "whooshair", -15, 0, .5),
        (36.55, "drop", -14, -.4, .5), (37.10, "drop", -14, -.1, .5), (37.94, "impactsoft", -14, .2, 1.4), (38.70, "impactsoft", -15, .4, 1.4), (41.02, "impact", -12, 0, 2.2),
        (42.52, "whoosh13", -17, 0, .5), (47.66, "cricket", -12, 0, .5), (48.92, "cricket", -12, 0, .5), (49.62, "whooshair", -15, 0, .5), (49.85, "ping", -21, 0, 2.6)],
    2: [(.27, "impact", -8, 0, 3.4), (2.76, "impactsoft", -18, 0, 1.2), (7.12, "whooshdeep", -13, 0, 1.6), (7.80, "whoosh13", -17, 0, .5), (11.45, "swipe", -21, 0, .5), (12.45, "pop", -17, -.3, .2),
        (14.62, "pop", -18, -.2, .2), (16.90, "swipe", -21, 0, .5), (17.50, "pop", -17, .3, .2), (18.55, "pop", -18, .2, .2), (21.20, "swipe", -21, 0, .5), (22.35, "pop", -18, -.2, .2), (23.60, "pop", -18, .2, .2),
        (25.75, "swipe", -21, 0, .5), (29.72, "swipe", -20, 0, .5), (33.60, "swipe", -21, 0, .5), (34.10, "whooshdeep", -15, .3, 1.8), (35.75, "impactsoft", -15, .3, 1.4), (39.10, "swipe", -21, 0, .5),
        (40.60, "whooshair", -18, -.3, .5), (41.05, "impactsoft", -17, -.3, 1.2), (41.70, "swipe", -21, 0, .5), (43.35, "whooshdeep", -16, -.3, 1.8), (44.45, "impactsoft", -15, -.3, 1.4),
        (44.82, "whoosh13", -17, 0, .5), (45.30, "impact", -10, 0, 2.2), (47.04, "whoosh13", -18, 0, .5)]
       + [(t + .08, "click", -16, 0, .25) for t in (47.35, 48.1, 49.05, 50.5, 51.3, 52.2, 52.85)] + [(53.6, "whooshair", -18, 0, .5), (54.45, "cricket", -14, 0, .5), (55.02, "whooshair", -15, 0, .5), (55.25, "ping", -21, 0, 2.4)],
}
DUR = {1: 52.4, 2: 57.8}


def mix(r, out):
    n = int(DUR[r] * SR)
    vo = np.zeros((n, 2))
    v = load(f"assets/audio/vo{r}.wav")
    vo[:len(v)] = v[:n]
    fx = np.zeros((n, 2))
    for t, f, g, pan, mx in FX[r]:
        s = load(f"assets/sfx/{f}.mp3")
        a = np.abs(s).max(1)
        p = int(np.argmax(a > a.max() * .8)) if f != "click" else max(0, int(np.argmax(a > a.max() * .5)))
        st = max(0, p - int((.9 if f == "whooshdeep" else .25) * SR)) if f != "click" else max(0, p - 200)
        s = s[st:st + int((mx + (p - st) / SR) * SR)].copy()
        s /= np.abs(s).max()
        q = min(len(s) // 2, int(.2 * SR))
        s[-q:] *= np.linspace(1, 0, q)[:, None]
        s[:96] *= np.linspace(0, 1, 96)[:, None]
        i = int(t * SR) - (p - st)
        if i < 0:
            s, i = s[-i:], 0
        s = s[:n - i] * 10 ** (g / 20) * np.array([min(1, 1 - pan), min(1, 1 + pan)])
        fx[i:i + len(s)] += s
    y = vo + fx
    tmp = os.path.join(HERE, "assets", "audio", f"mix{r}.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "volume=2.2dB,alimiter=limit=0.84:attack=3:release=60:level=0", "-ar", str(SR), "-c:a", "pcm_s16le", tmp],
                   input=y.astype(np.float32).tobytes(), check=True)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-c:a", "aac", "-b:a", "256k", out], check=True)
    print(f"reel {r}: done")


mix(1, os.path.join(HERE, "assets", "audio", "mix.m4a"))
mix(2, os.path.join(OTHER, "assets", "audio", "mix.m4a"))
