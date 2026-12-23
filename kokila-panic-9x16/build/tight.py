"""Tight cut of Dr S Kokila's "panic attack 5-4-3-2-1" take (footage/raw.mov, 4K iPhone, 2:55, retakes of three lines) into the
reel's spoken line-up: time ranges of the raw take. Same method as her other reels: speech edges from silencedetect,
pauses inside a line cut to 0.1-0.18 s, two frames between lines, 1.08x with pitch kept, cut once from the 4K original.
python3 build/tight.py
"""
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "footage", "raw.mov")
# one scale from 4K to 1080x1920 (full-range iPhone video converted to TV range properly), a light sharpen
VF = "scale=1080:1920:flags=lanczos:in_range=full:out_range=tv,unsharp=5:5:0.45:5:5:0.0,format=yuv420p"
SPEED = 1.08
THRESH, MINSIL, KEEP = -32, .16, .1
GAP = .06                                   # v4 (owner: "only the part where she speaks, not her looking left or right
                                            # in between"): two frames between lines, not 0.22 s of her looking away
W = json.load(open(os.path.join(ROOT, "plan", "words_raw.json")))
# (id, first word, last word) or (id, "silent", start, end)
LINES = [("L1", "t", 3.1, 11.5),        # When a patient is mid panic attack, this is the exact technique I use to stop it in under 60 seconds.
         ("L2", "t", 14.0, 27.0),       # It's called the 5-4-3-2-1 method and most people have heard of it but are doing it wrong completely, which is why it may not work for them.
         ("L3", "t", 33.4, 41.9),       # When anxiety hits, your brain is nervous about the future. This technique brings it back to the present moment.
         ("L4", "t", 42.3, 43.6),       # Here's what to do.
         ("L5", "t", 45.95, 48.2),      # Name five things that you can see.
         ("L6", "t", 50.9, 54.15),      # Four things that you can physically touch.
         ("L7", "t", 55.2, 57.85),      # Three things you can hear,
         ("L8", "t", 59.3, 63.7),       # two things you can smell and one thing you can taste.
         ("L9", "t", 65.8, 69.35),      # That's it, but here's why it actually works.
         ("L10", "t", 87.45, 94.8),     # (third try: two false starts "your amygdala cannot process" before it) Your amygdala cannot process a threat or a panic attack and a sensory input at the same time.
         ("L11", "t", 98.1, 102.7),     # So you're essentially forcing your brain to switch lanes.
         ("L12", "t", 104.2, 111.6),    # Anxiety needs your imagination to survive, and this method removes it.
         ("L13", "t", 116.3, 122.3),    # I've used this with engineers mid-breakdown, students before exams
         ("L13", "t", 130.7, 133.0),    # (end of her retake) and professionals before presentations.   (the join sits under a B-roll cut)
         ("L14", "t", 135.5, 140.4),    # It works not because it's magic but because it's neuroscience.
         ("L15", "t", 143.6, 146.6),    # Save this for your next spiral,
         ("L16", "t", 153.25, 158.4),   # (third take) Or better yet, use it once every day, even if you're calm.
         ("L17", "t", 167.1, 171.9)]    # (second take) So you can train the brain before the panic, not during.


def silences(a, b):
    log = subprocess.run(["ffmpeg", "-v", "info", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", RAW, "-vn", "-af",
                          f"highpass=f=90,silencedetect=noise={THRESH}dB:d={MINSIL}", "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) + a for x in re.findall(r"silence_start: (-?[\d.]+)", log)]
    en = [float(x) + a for x in re.findall(r"silence_end: ([\d.]+)", log)]
    return list(zip(st, en))


def speech_edges(a, b, pre=.05, post=.1):
    """v4: trim a range to her voice: from just before the first sound to just after the last (silencedetect at THRESH)"""
    sil = silences_fine(a, b)
    if sil and sil[0][0] <= a + .02:
        a = max(a, sil[0][1] - pre)
    if sil and sil[-1][1] >= b - .02:
        b = min(b, sil[-1][0] + post)
    return a, b


def silences_fine(a, b):
    log = subprocess.run(["ffmpeg", "-v", "info", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", RAW, "-vn", "-af",
                          f"highpass=f=90,silencedetect=noise={THRESH}dB:d=0.05", "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) + a for x in re.findall(r"silence_start: (-?[\d.]+)", log)]
    en = [float(x) + a for x in re.findall(r"silence_end: ([\d.]+)", log)]
    if len(en) < len(st):
        en.append(b)
    return list(zip(st, en))


pieces = []           # (line, src a, src b, mute)
for ln in LINES:
    if ln[1] == "silent":
        pieces.append((ln[0], ln[2], ln[3], True))
        continue
    lid = ln[0]
    a, b0 = speech_edges(ln[2], ln[3])
    b = b0                                             # v4: the line ends where her voice ends (+ a short tail), not on Whisper's guess
    if ln is LINES[-1]:
        b += .3                                        # end on her face, a beat after "guide."
    cur = a
    for s, e in silences(a, b):
        keep = min(.18, KEEP + .04 * (e - s))          # v4: short, so no glance away survives a pause (v2 kept up to 0.3 s)
        s2, e2 = s + keep / 2, e - keep / 2
        if e2 - s2 > .03 and s2 > cur:
            if s2 - cur >= .18 or not pieces or pieces[-1][0] != lid:
                pieces.append((lid, cur, s2, False))
            else:                                      # a sliver between two pauses: join it to the piece before
                pl = pieces.pop()
                pieces.append((lid, pl[1], s2, False))
            cur = e2
    pieces.append((lid, cur, b, False))
pieces = [(l, round(a * 30) / 30, round(b * 30) / 30, m) for l, a, b, m in pieces]
pieces = [p for p in pieces if p[2] - p[1] > .05]

tmp = os.path.join(ROOT, "cache", "pieces")
os.makedirs(tmp, exist_ok=True)
lst, cuts, t, prev = [], [], 0.0, None
for k, (lid, a, b, mute) in enumerate(pieces):
    if prev is not None and lid != prev:          # a short real pause between lines (room tone from just after the line)
        gp = os.path.join(tmp, f"g{k:03d}.mov")
        ga = cuts[-1]["src"][1]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ga:.4f}", "-i", RAW, "-frames:v", str(round(GAP * 30)), "-t", f"{GAP:.4f}",
                        "-af", "volume=0.15", "-vf", VF, "-r", "30", "-c:v", "libx264", "-crf", "10", "-preset", "fast", "-pix_fmt", "yuv420p",
                        "-c:a", "pcm_s16le", "-ar", "48000", gp], check=True)
        lst.append(f"file '{gp}'")
        t += GAP
    d = b - a
    out = os.path.join(tmp, f"p{k:03d}.mov")
    af = f"afade=t=in:d=0.008,afade=t=out:st={d - .012:.3f}:d=0.008,apad=whole_dur={d:.4f},atrim=0:{d:.4f}"
    if mute:
        af = "volume=0.12," + af
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.4f}", "-i", RAW, "-frames:v", str(round(d * 30)), "-t", f"{d:.4f}",
                    "-af", af, "-vf", VF, "-r", "30", "-c:v", "libx264", "-crf", "10", "-preset", "fast", "-pix_fmt", "yuv420p",
                    "-c:a", "pcm_s16le", "-ar", "48000", out], check=True)
    lst.append(f"file '{out}'")
    cuts.append({"line": lid, "src": [a, b], "at": round(t, 3), "mute": mute})
    t += d
    prev = lid
open(os.path.join(tmp, "list.txt"), "w").write("\n".join(lst) + "\n")
one = os.path.join(tmp, "tight_1x.mov")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "list.txt"), "-c", "copy", one], check=True)
os.makedirs(os.path.join(ROOT, "assets", "video"), exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", one, "-vf", f"setpts=PTS/{SPEED}", "-af", f"atempo={SPEED}", "-r", "30",
                "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
                os.path.join(ROOT, "assets", "video", "tight.mp4")], check=True)


def to_tight(x):
    for c in cuts:
        a, b = c["src"]
        if a - .02 <= x <= b + .02:
            return round((c["at"] + max(0.0, x - a)) / SPEED, 3)
    return None


lines = {}
for c in cuts:
    lines.setdefault(c["line"], [c["at"] / SPEED, 0])
    lines[c["line"]][1] = (c["at"] + c["src"][1] - c["src"][0]) / SPEED
words = []
json.dump(cuts, open(os.path.join(ROOT, "plan", "cuts.json"), "w"), indent=0)
json.dump({"speed": SPEED, "dur": round(t / SPEED, 3), "lines": {k: [round(a, 3), round(b, 3)] for k, (a, b) in lines.items()}, "words": words},
          open(os.path.join(ROOT, "plan", "words_tight.json"), "w"), indent=0)
print(f"{len(pieces)} pieces, {t:.2f} s at 1x -> {t / SPEED:.2f} s at {SPEED}x")
for k, (a, b) in lines.items():
    print(f"  {k}: {a:6.2f} - {b:6.2f}")
