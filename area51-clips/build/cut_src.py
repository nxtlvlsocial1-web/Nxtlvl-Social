#!/usr/bin/env python3
"""Cuts the kept stretches of every source clip (plan/build.json) into assets/video/cN_kK.mp4: frame-exact,
near-lossless, picture only, converted from the
sources' full-range BT.601 to standard BT.709 so every later step reads the colours the same way. The sound is built separately by build/mix.py.   python3 build/cut_src.py [c1 c2 ...]"""
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = json.load(open(os.path.join(ROOT, "plan", "build.json")))
for c in sys.argv[1:] or list(B["clips"]):
    for k, (a, b) in enumerate(B["clips"][c]["keep"]):
        f0, f1 = round(a * 30), round(b * 30)
        out = os.path.join(ROOT, "assets", "video", f"{c}_k{k}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(ROOT, "src", c + ".mp4"), "-vf",
                        f"trim=start_frame={f0}:end_frame={f1},setpts=PTS-STARTPTS,scale=in_color_matrix=bt601:out_color_matrix=bt709:in_range=pc:out_range=tv,format=yuv420p", "-an", "-r", "30", "-c:v", "libx264", "-preset", "medium",
                        "-crf", "12", "-g", "15", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                        "-movflags", "+faststart", out], check=True)
        n = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames",
                            "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip()
        print(f"{c}_k{k}.mp4 frames {f0}-{f1}: {n} (want {f1 - f0})", flush=True)
