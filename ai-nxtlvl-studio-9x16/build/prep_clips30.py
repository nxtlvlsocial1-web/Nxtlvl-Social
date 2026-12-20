"""Cut every background clip of the 30 s edit from the laptop's renders (run on the laptop, from the project folder).

Each clip is cut at 40 fps from its first source frame, exactly as many frames as its beat lasts, encoded for clean
frame-accurate seeking (H.264, CRF 12, keyframe every 20 frames). A clip whose source runs out is reported; the edit
must not show a held frame, so fix the timing or the render rather than shipping it.

  python build/prep_clips30.py STUDIO_DIR [CLIP ...]   (STUDIO_DIR holds c30/, c30v/ and the 48 s render;
                                                         name clips to cut only those, or "-mov_dir" to skip one)
"""
import glob
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
from beats30 import CLIPS, FPS  # noqa: E402

STUDIO = Path(sys.argv[1])
OUT = ROOT / "assets/video/c30"
SEQ = {"baseline": "c30/baseline", "sound_directed": "c30/sound_directed",
       **{n: f"c30v/{n}" for n in ("final_end", "light_directed", "light_basic", "camera_directed", "camera_basic", "mov_directed", "mov_basic")}}
FINAL = STUDIO / "ainxtlvl_studio_blender_1080x1920_40fps.mp4"
ENC = ["-c:v", "libx264", "-crf", "12", "-preset", "slow", "-pix_fmt", "yuv420p", "-g", "20", "-movflags", "+faststart", "-an"]


def frames_of(d):
    files = sorted(glob.glob(str(STUDIO / d / "*.png")))
    files = [f for f in files if os.path.getsize(f) > 0]
    nums = [int(re.search(r"(\d+)\.png$", f).group(1)) for f in files]
    stem = re.sub(r"\d+\.png$", "", os.path.basename(files[0]))
    width = len(re.search(r"(\d+)\.png$", files[0]).group(1))
    return nums, stem, width


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    bad = []
    pick = [a for a in sys.argv[2:] if not a.startswith("-")]
    skip = {a[1:] for a in sys.argv[2:] if a.startswith("-")}
    for c in CLIPS:
        if (pick and c["name"] not in pick) or c["name"] in skip:
            continue
        n = round((c["t1"] - c["t0"]) * FPS)
        out = OUT / f"{c['name']}.mp4"
        if c["src"] == "final":
            have = round((48.0 - c["s0"]) * FPS)
            cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{c['s0']:.4f}", "-i", str(FINAL)]
        else:
            nums, stem, width = frames_of(SEQ[c["src"]])
            first = nums[0] + round(c["s0"] * FPS)
            missing = [k for k in range(first, first + n) if k not in set(nums)]
            if missing and missing[0] < nums[-1]:
                bad.append(f"{c['name']}: frames missing inside the range, e.g. {missing[:5]}")
            have = nums[-1] - first + 1
            cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-start_number", str(first),
                   "-i", str(STUDIO / SEQ[c["src"]] / f"{stem}%0{width}d.png")]
        vf = "tpad=stop_mode=clone:stop_duration=3"
        if c["src"] == "baseline":  # nearly still after it appears: forward then backward reads as one gentle bob
            have = 2 * have - 1  # the turn-around frame is shown once, not twice (a doubled frame reads as a hitch)
            vf = "split[a][b];[b]reverse,trim=start_frame=1,setpts=PTS-STARTPTS[r];[a][r]concat=n=2:v=1," + vf
        if have < n:
            bad.append(f"{c['name']}: needs {n} frames, the source has {have} -- {n - have} would be held")
        cmd += ["-vf", vf, "-frames:v", str(n), *ENC, str(out)]
        subprocess.run(cmd, check=True)
        print(f"{c['name']:12s} {n:4d} frames  {c['src']} from {c['s0']:.3f} s")
    print("\n".join(["", "PROBLEMS:", *bad]) if bad else "\nall clips cut from real frames, nothing held")


if __name__ == "__main__":
    main()
