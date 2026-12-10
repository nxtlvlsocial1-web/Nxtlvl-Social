#!/usr/bin/env python3
"""Cuts the 3D shots master (renders/shots3d_master.mp4) into the insert clips the seven videos use
(assets/video/<slot>.mp4, each with its 0.2 s handles). Frame-exact, near-lossless.   python3 build/cut_shots.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = json.load(open(os.path.join(ROOT, "plan", "build.json")))
M = os.path.join(ROOT, "renders", "shots3d_master.mp4")
n = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", M],
                       capture_output=True, text=True).stdout.strip())
want = B["slots"][-1]["f1"]
print(f"master has {n} frames, the shot list needs {want}")
assert n >= want - 1, "the master is shorter than the shot list"
for s in B["slots"]:
    out = os.path.join(ROOT, "assets", "video", s["name"] + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", M, "-vf", f"trim=start_frame={s['f0']}:end_frame={s['f1']},setpts=PTS-STARTPTS", "-an", "-r", "30",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "10", "-g", "15", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-colorspace", "bt709", "-movflags", "+faststart", out], check=True)
    k = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", out],
                       capture_output=True, text=True).stdout.strip()
    print(f"{s['name']}.mp4 frames {s['f0']}-{s['f1']}: {k} (want {s['f1'] - s['f0']})", flush=True)
