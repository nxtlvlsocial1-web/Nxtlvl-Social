"""Cut the stock clips (Pexels licence, list and credits in footage/pexels/pexels.json) to 1080x1920, 30 fps, lightly
graded to sit with the map scenes, and link the talking-head clip. Writes assets/video/*.mp4.
  python3 build/footage.py
name: (pexels id, start s, length s, crop x at start, crop x at end) - crop x is in source pixels, the 9:16 window pans
between the two over the clip (None = the clip is already vertical).
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "video")
CLIPS = {
    "storm": (1690323, 24.0, 2.6, 0, 40), "street1": (9249395, 12.6, 2.4, 1010, 1040),
    "village": (19072635, 10.0, 2.1, None, None), "shore": (6193979, 8.0, 2.1, 640, 690),
    "palms": (1730394, 20.0, 3.9, 360, 420), "flood": (4945596, 4.0, 4.2, 960, 900),
    "street2": (9249395, 15.4, 3.4, 1180, 1120), "river": (3574631, 2.0, 3.8, 60, 110),
    "cargo": (3226072, 6.0, 2.8, 470, 800), "port1": (3840442, 4.0, 2.9, 220, 500),
    "port2": (3840442, 22.0, 2.9, 760, 500), "cargo2": (3226072, 17.0, 3.0, 860, 540),
}
GRADE = "eq=saturation=.84:contrast=1.07:brightness=-.015,colorbalance=bs=.05:rs=-.03:bh=.02,unsharp=5:5:.5"


def main():
    os.makedirs(OUT, exist_ok=True)
    sp = os.path.join(OUT, "speaker.mp4")
    if not os.path.exists(sp):
        os.link(os.path.join(ROOT, "footage", "src", "talking_head.mp4"), sp)
    for name, (pid, ss, dur, x0, x1) in CLIPS.items():
        src = os.path.join(ROOT, "footage", "pexels", f"{pid}.mp4")
        if x0 is None:
            vf = f"scale=1080:1920:flags=lanczos:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,{GRADE}"
        else:
            vf = (f"fps=30,crop=w='trunc(ih*9/16/2)*2':h=ih:x='{x0}+({x1}-{x0})*t/{dur}':y=0,scale=1080:1920:flags=lanczos,{GRADE}")
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(dur), "-i", src, "-vf", vf, "-an", "-c:v", "libx264",
               "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p", "-g", "15", "-movflags", "+faststart", os.path.join(OUT, f"{name}.mp4")]
        r = subprocess.run(cmd, capture_output=True, text=True)
        print(name, "ok" if r.returncode == 0 else r.stderr[-400:])
    if len(sys.argv) > 1:                                     # a contact sheet for a look: first, middle, last frame of each
        ins, fl = [], []
        for i, name in enumerate(CLIPS):
            ins += ["-i", os.path.join(OUT, f"{name}.mp4")]
            fl.append(f"[{i}:v]fps=1,scale=180:320,tile=3x1[t{i}]")
        fl.append("".join(f"[t{i}]" for i in range(len(CLIPS))) + f"xstack=inputs={len(CLIPS)}:layout=" +
                  "|".join(f"{(i % 3) * 540}_{(i // 3) * 320}" for i in range(len(CLIPS))))
        subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fl), "-frames:v", "1", sys.argv[1]])


if __name__ == "__main__":
    main()
