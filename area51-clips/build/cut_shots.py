#!/usr/bin/env python3
"""Cuts the 3D shots master (renders/shots3d_master.mp4) into the insert clips the seven videos use
(assets/video/<slot>.mp4, each with its 0.2 s handles). Frame-exact, near-lossless.   python3 build/cut_shots.py

Shots that were re-rendered on their own (build/render_3d_fix.sh: renders/shots3d_fix.mp4, listed in
cache/shots3d_fix/shots.json) are taken from that file instead of the master."""
import json, os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = json.load(open(os.path.join(ROOT, "plan", "build.json")))
M = os.path.join(ROOT, "renders", "shots3d_master.mp4")
FIX, FIX_LIST = os.path.join(ROOT, "renders", "shots3d_fix.mp4"), os.path.join(ROOT, "cache", "shots3d_fix", "shots.json")
F, PAD = 30, .2


def frames(path):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", path],
                              capture_output=True, text=True).stdout.strip())


n = frames(M)
want = B["slots"][-1]["f1"]
print(f"master has {n} frames, the shot list needs {want}")
assert n >= want - 1, "the master is shorter than the shot list"
redo = {}
if os.path.exists(FIX) and os.path.exists(FIX_LIST):
    t = 0.0
    for name, d, _ in json.load(open(FIX_LIST)):
        redo[name] = (round(t * F), round((t + d + 2 * PAD) * F), d)
        t += d + 2 * PAD
    nf = frames(FIX)
    print(f"fix file has {nf} frames for {len(redo)} shots: {', '.join(redo)}")
    assert nf >= max(b for _, b, _ in redo.values()) - 1, "the fix file is shorter than its shot list"
for s in B["slots"]:
    src, f0, f1 = M, s["f0"], s["f1"]
    if s["name"] in redo:
        f0, f1, d = redo[s["name"]]
        assert abs(d - s["dur"]) < 1e-3 and f1 - f0 == s["f1"] - s["f0"], f"{s['name']}: the fix shot is not the length the plan wants"
        src = FIX
    out = os.path.join(ROOT, "assets", "video", s["name"] + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", f"trim=start_frame={f0}:end_frame={f1},setpts=PTS-STARTPTS", "-an", "-r", "30",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "10", "-g", "15", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-colorspace", "bt709", "-movflags", "+faststart", out], check=True)
    print(f"{s['name']}.mp4 {'fix' if src == FIX else 'master'} frames {f0}-{f1}: {frames(out)} (want {s['f1'] - s['f0']})", flush=True)
