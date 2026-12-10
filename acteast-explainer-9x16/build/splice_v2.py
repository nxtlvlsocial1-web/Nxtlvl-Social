"""v2 picture: the four re-rendered stretches (renders/seg_a..d.mp4, from seg_*.html) spliced, frame-exact, into the v1
picture master. One encode for the whole film.
/root/tts/.venv/bin/python build/splice_v2.py
"""
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS, TOTAL = 30, 5223
SEGS = [("a", 55.6, 60.4), ("b", 82.0, 100.3), ("c", 112.6, 115.8), ("d", 149.7, 158.0)]   # as in build/generate.py
V1, OUT = os.path.join(ROOT, "renders", "master_final.mp4"), os.path.join(ROOT, "renders", "master_v2.mp4")

parts, at = [], 0                                           # (file, first frame in that file, frame count)
for k, a, b in SEGS:
    fa, fb = round(a * FPS), round(b * FPS)
    parts += [(V1, at, fa - at), (os.path.join(ROOT, "renders", f"seg_{k}.mp4"), 0, fb - fa)]
    at = fb
parts.append((V1, at, TOTAL - at))
cmd, flt = ["ffmpeg", "-v", "error", "-y"], []
for i, (f, s, n) in enumerate(parts):
    if s:
        cmd += ["-ss", f"{(s - .25) / FPS:.5f}"]            # accurate seek: the first frame out is frame s
    cmd += ["-i", f]
    flt.append(f"[{i}:v]trim=end_frame={n},setpts=PTS-STARTPTS,format=yuv420p[p{i}]")
flt.append("".join(f"[p{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=0[v]")
cmd += ["-filter_complex", ";".join(flt), "-map", "[v]", "-r", str(FPS), "-c:v", "libx264", "-preset", "slow", "-crf", "14",
        "-profile:v", "high", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-movflags", "+faststart", OUT]
subprocess.run(cmd, check=True)
n = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", OUT],
                   capture_output=True, text=True).stdout.strip()
print(f"wrote {OUT}: {n} frames (expected {TOTAL}); parts:", [(os.path.basename(f), s, c) for f, s, c in parts])
