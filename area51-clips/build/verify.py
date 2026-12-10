#!/usr/bin/env python3
"""Checks the finished shorts against the plan: picture size, frame rate, frame count, stream start times, loudness
and peak. Writes a contact sheet per video (one frame a second, timestamped) to cache/verify/ for a look by eye.

    python3 build/verify.py            all seven
    python3 build/verify.py c3 c5      some
"""
import json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = json.load(open(os.path.join(ROOT, "plan", "build.json")))
NAME = dict(c1="01-kya-hai", c2="02-pahunch-gaya", c3="03-gps-network-band", c4="04-gate-band-ho-gaya", c5="05-alien-shop",
            c6="06-aliens-sun-rahe-hain", c7="07-log-mazaak-udaate-the")
OUT = os.path.join(ROOT, "cache", "verify")
os.makedirs(OUT, exist_ok=True)


def run(*a):
    return subprocess.run(a, capture_output=True, text=True)


bad = 0
for c in (sys.argv[1:] or list(NAME)):
    f = os.path.join(ROOT, "renders", f"area51_{NAME[c]}_shorts_9x16_v1.mp4")
    if not os.path.exists(f):
        print(c, "MISSING", f); bad += 1; continue
    j = json.loads(run("ffprobe", "-v", "error", "-count_frames", "-show_streams", "-show_format", "-of", "json", f).stdout)
    v = [s for s in j["streams"] if s["codec_type"] == "video"][0]
    a = [s for s in j["streams"] if s["codec_type"] == "audio"][0]
    want = round(B["clips"][c]["total"] * 30)
    n = int(v["nb_read_frames"])
    ln = run("ffmpeg", "-hide_banner", "-nostats", "-i", f, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-").stderr
    tail = ln[ln.rfind("Summary:"):]
    I = float(re.search(r"I:\s+(-?[\d.]+) LUFS", tail).group(1)); LRA = float(re.search(r"LRA:\s+(-?[\d.]+) LU", tail).group(1))
    TP = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail).group(1))
    probs = []
    if (v["width"], v["height"]) != (1080, 1920): probs.append(f"size {v['width']}x{v['height']}")
    if v["r_frame_rate"] != "30/1": probs.append("fps " + v["r_frame_rate"])
    if v["pix_fmt"] != "yuv420p" or v["codec_name"] != "h264": probs.append(f"{v['codec_name']} {v['pix_fmt']}")
    if n != want: probs.append(f"{n} frames, plan says {want}")
    if abs(float(v.get("start_time", 0))) > .001: probs.append("video starts at " + v["start_time"])
    if abs(float(a.get("start_time", 0))) > .03: probs.append("audio starts at " + a["start_time"])
    if abs(float(a["duration"]) - n / 30) > .06: probs.append(f"audio {float(a['duration']):.2f} s, picture {n / 30:.2f} s")
    if abs(I + 14) > .7: probs.append(f"loudness {I} LUFS")
    if TP > -1.0: probs.append(f"true peak {TP} dBTP")
    size = os.path.getsize(f) / 1e6
    print(f"{c} {n / 30:6.2f} s {n} fr  {v['width']}x{v['height']} {v['codec_name']} {int(v.get('bit_rate', 0)) // 1000} kb/s  "
          f"audio {a['codec_name']} {a['sample_rate']} Hz {a['channels']} ch  {I:.1f} LUFS  LRA {LRA:.1f}  peak {TP:.1f}  {size:.1f} MB  "
          + ("OK" if not probs else "PROBLEM: " + "; ".join(probs)))
    bad += bool(probs)
    cols = 8
    rows = (n // 30 + cols) // cols
    sheet = os.path.join(OUT, c + "_sheet.jpg")
    run("ffmpeg", "-v", "error", "-y", "-i", f, "-vf",
        f"fps=1,scale=270:480,drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.6,tile={cols}x{rows}",
        "-frames:v", "1", "-q:v", "3", sheet)
sys.exit(1 if bad else 0)
