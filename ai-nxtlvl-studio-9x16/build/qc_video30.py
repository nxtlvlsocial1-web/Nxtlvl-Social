"""Render QC for the 30 s cut: every frame of the final MP4 (and of each background clip) is checked for
held / duplicated frames, black frames, flicker and any picture jump that is not one of the edit's planned cuts.

  python build/qc_video30.py FINAL.mp4            -> prints a report; exit 1 on any problem
"""
import json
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


def per_frame(path):
    """Per frame: md5 of the picture, mean luma, and the scene-change score against the previous frame."""
    md5 = [ln.split(",")[-1].strip() for ln in subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:v:0", "-f", "framemd5", "-"],
        capture_output=True, text=True, check=True).stdout.splitlines() if ln and not ln.startswith("#")]
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:v:0", "-vf",
                          "scale=270:480,signalstats,scdet=threshold=0,metadata=print:file=-", "-f", "null", "-"],
                         capture_output=True, text=True, check=True).stdout
    yavg, score = [], []
    for ln in out.splitlines():
        if "lavfi.signalstats.YAVG=" in ln:
            yavg.append(float(ln.split("=")[1]))
        elif "lavfi.scd.score=" in ln:
            score.append(float(ln.split("=")[1]))
    return md5, yavg, score


def check(path, planned, label, allow_still=()):
    p, problems = probe(path), []
    md5, yavg, score = per_frame(path)
    # held frames: the same picture twice in a row (the renders change every frame; a repeat is a stall)
    run = 0
    for i in range(1, len(md5)):
        run = run + 1 if md5[i] == md5[i - 1] else 0
        t = i / FPS
        if run == 1 and not any(a <= t <= b for a, b in allow_still):
            problems.append(f"{label}: held frame at {t:.3f} s (frame {i})")
    for i, y in enumerate(yavg):
        if y < 6:
            problems.append(f"{label}: black frame at {i / FPS:.3f} s (mean luma {y:.1f})")
    # jumps: big scene-change scores or brightness jumps that are not planned cuts
    for i in range(1, min(len(score), len(yavg))):
        t = i / FPS
        planned_here = any(abs(t - c) <= TOL for c in planned)
        jump = abs(yavg[i] - yavg[i - 1])
        if (score[i] > 12 or jump > 12) and not planned_here:
            problems.append(f"{label}: unplanned jump at {t:.3f} s (scene {score[i]:.1f}, luma step {jump:.1f})")
    # flicker: brightness going up-down-up over three frames
    for i in range(2, len(yavg)):
        a, b, c = yavg[i - 2], yavg[i - 1], yavg[i]
        if abs(b - a) > 4 and abs(c - b) > 4 and (b - a) * (c - b) < 0 and not any(abs(i / FPS - x) <= 3 / FPS for x in planned):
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
