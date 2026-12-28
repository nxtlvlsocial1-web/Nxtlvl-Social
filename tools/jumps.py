#!/usr/bin/env python3
"""Finds jumps between neighbouring frames: places where the picture changes much more than just before and after.

  python3 tools/jumps.py FILM.mp4            (or a folder of f0000.png ...)  [--fps 60] [--times 4]

It shrinks every frame to a small grey picture and measures the change from each frame to the next. A change that
is several times bigger than the changes around it is listed with its frame number and time. A cut is a jump too:
the list is for a person to look at, it does not judge. Needs FFmpeg only.
"""
import argparse, os, statistics, subprocess, sys

W, H = 64, 80

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("film"); p.add_argument("--fps", type=float, default=60); p.add_argument("--times", type=float, default=4.0, help="how many times bigger than its neighbours a change must be")
    p.add_argument("--floor", type=float, default=1.5, help="smallest change (of 255) that can count as a jump")
    a = p.parse_args()
    src = ["-framerate", str(a.fps), "-i", os.path.join(a.film, "f%04d.png")] if os.path.isdir(a.film) else ["-i", a.film]
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", *src, "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    size = W * H; count = len(raw) // size
    if count < 3: sys.exit("Fewer than 3 frames could be read.")
    frames = [raw[i * size:(i + 1) * size] for i in range(count)]
    change = [sum(abs(x - y) for x, y in zip(frames[i], frames[i + 1])) / size for i in range(count - 1)]
    found = []
    for i, c in enumerate(change):
        around = change[max(0, i - 6):i] + change[i + 1:i + 7]
        base = statistics.median(around) if around else 0
        if c >= a.floor and c > a.times * max(base, 0.05): found.append((i + 1, c, base))
    still = sum(1 for c in change if c == 0)
    print(f"{count} frames read. Middle change between frames {statistics.median(change):.2f} of 255, biggest {max(change):.2f}. {still} pairs are exactly the same.")
    if not found: print("No jump found.")
    for n, c, base in found: print(f"jump into frame {n} at {n / a.fps:.3f} s: change {c:.2f}, around it {base:.2f}")
    sys.exit(0)

if __name__ == "__main__": main()
