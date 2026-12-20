"""Render QC for the 30 s cut: every frame of the final MP4 (and of each background clip) is checked for
held / duplicated frames, black frames, flicker and any picture jump that is not one of the edit's planned cuts.

  python build/qc_video30.py FINAL.mp4            -> prints a report; exit 1 on any problem
"""
import json

import numpy as np
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
from beats30 import CLIPS, CUT, DUR, FPS  # noqa: E402

TOL = 1.5 / FPS  # a planned cut may land within 1.5 frames of its time


def probe(path):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                                   "stream=nb_read_frames,r_frame_rate,width,height:format=duration", "-of", "json", str(path)],
                                  capture_output=True, text=True, check=True).stdout)
    s = j["streams"][0]
    num, den = map(int, s["r_frame_rate"].split("/"))
    return {"frames": int(s["nb_read_frames"]), "fps": num / den, "w": s["width"], "h": s["height"],
            "dur": float(j["format"]["duration"])}


W, H = 270, 480


def frames_gray(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:v:0", "-vf", f"scale={W}:{H},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)


def check(path, planned, label):
    """Motion between neighbouring frames, compared with the motion around it: a freeze shows as motion dropping to
    almost nothing, a skipped or jumped frame as a spike far above its neighbours. Only planned cuts may spike."""
    p, problems = probe(path), []
    f = frames_gray(path)
    luma = f.mean(axis=(1, 2))
    d = np.array([0.0] + [float(np.abs(f[i] - f[i - 1]).mean()) for i in range(1, len(f))])
    near_cut = lambda t, k=1.5: any(abs(t - c) <= k / FPS for c in planned)  # noqa: E731
    for i in range(1, len(f)):
        t = i / FPS
        lo, hi = max(1, i - 6), min(len(f), i + 7)
        nb = np.concatenate([d[lo:i], d[i + 1:hi]])
        med = float(np.median(nb)) if len(nb) else 0.0
        if luma[i] < 6:
            problems.append(f"{label}: black frame at {t:.3f} s (mean luma {luma[i]:.1f})")
        if med > 0.25 and d[i] < 0.12 * med and not near_cut(t):
            problems.append(f"{label}: frozen frame at {t:.3f} s (motion {d[i]:.2f} vs {med:.2f} around it)")
        if d[i] > max(4.0 * med, med + 3.0) and not near_cut(t):
            problems.append(f"{label}: jump at {t:.3f} s (motion {d[i]:.2f} vs {med:.2f} around it)")
        if i >= 2 and abs(luma[i - 1] - luma[i - 2]) > 3 and abs(luma[i] - luma[i - 1]) > 3 \
                and (luma[i - 1] - luma[i - 2]) * (luma[i] - luma[i - 1]) < 0 and not near_cut(t, 3):
            problems.append(f"{label}: flicker at {(i - 1) / FPS:.3f} s")
    return p, problems


def main():
    final = Path(sys.argv[1])
    planned = sorted({c["t0"] for c in CLIPS} | {c["t1"] for c in CLIPS} | set(CUT.values()))
    p, problems = check(final, planned, "final")
    if abs(p["fps"] - FPS) > 0.01:
        problems.append(f"final: {p['fps']} fps, not {FPS}")
    if p["dur"] > 30.0 or abs(p["frames"] - round(DUR * FPS)) > 1:
        problems.append(f"final: {p['frames']} frames / {p['dur']:.3f} s, expected {round(DUR * FPS)} and under 30 s")
    if (p["w"], p["h"]) != (1080, 1920):
        problems.append(f"final: {p['w']}x{p['h']}")
    for c in CLIPS:  # each background clip on its own, where no cut is planned at all
        cp, cprob = check(ROOT / f"assets/video/c30/{c['name']}.mp4", [0.0], c["name"])
        problems += cprob
        if cp["frames"] != round((c["t1"] - c["t0"]) * FPS):
            problems.append(f"{c['name']}: {cp['frames']} frames, expected {round((c['t1'] - c['t0']) * FPS)}")
    print(f"final: {p['frames']} frames, {p['fps']:.2f} fps, {p['dur']:.3f} s, {p['w']}x{p['h']}")
    print("\n".join(["PROBLEMS:", *problems]) if problems else "video QC: clean (no held, black, flickering or unplanned frames)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
