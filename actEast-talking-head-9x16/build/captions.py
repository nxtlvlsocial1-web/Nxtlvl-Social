"""Lift the animation's own karaoke captions onto the on-camera stretches, so captions never drop out.

For each stretch in plan/edit.json: the caption band of the animated video at that moment (cache/cap/band_k.mp4) and a
matching alpha mask (cache/cap/mask_k.mp4) that keeps only the caption boxes: near-black, neutral pixels (the map's
navy sea is excluded by its blue cast), closed and hole-filled so the white and yellow words inside are kept, small
specks dropped, edges softened. build/mix.py lays band x mask over the render while the owner is fully on screen, with
short fades, in the same place the caption sits in the animation. Pixel-identical words, in sync with the voice.
/root/tts/.venv/bin/python build/captions.py
"""
import json
import os
import subprocess

import numpy as np
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "footage", "src", "animated.mp4")
OUT = os.path.join(ROOT, "cache", "cap")
E = json.load(open(os.path.join(ROOT, "plan", "edit.json")))
TD = E["td"]


def main():
    os.makedirs(OUT, exist_ok=True)
    for k, s in enumerate(E["talking_head"]):
        a, b, y, h = s["a"], s["b"], s["band_y"], s["band_h"]
        v0, v1 = (0.0 if a == 0 else a + TD / 2), b - TD / 2          # owner fully on screen
        band = os.path.join(OUT, f"band_{k}.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{v0:.3f}", "-to", f"{v1:.3f}", "-i", SRC, "-an", "-vf",
                        f"crop=1080:{h}:0:{y},fps=30", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", band], check=True)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", band, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True, check=True).stdout
        fr = np.frombuffer(raw, np.uint8).reshape(-1, h, 1080, 3).astype(np.int16)
        n = len(fr)
        env = np.ones(n, np.float32)
        f = min(4, n // 4)                                             # ~0.13 s fades
        env[:f] = np.linspace(0, 1, f)
        env[-f:] = np.linspace(1, 0, f)
        masks = np.zeros((n, h, 1080), np.uint8)
        for i, x in enumerate(fr):
            r, g, bb = x[..., 0], x[..., 1], x[..., 2]
            mx, mn = x.max(-1), x.min(-1)
            box = (mx < 48) & ((mx - mn) < 16) & ((bb - r) < 12)
            box = ndimage.binary_opening(box, np.ones((3, 3)))
            box = ndimage.binary_closing(box, np.ones((19, 19)))
            box = ndimage.binary_fill_holes(box)
            lab, nl = ndimage.label(box)
            if nl:
                size = ndimage.sum(box, lab, range(1, nl + 1))
                box = np.isin(lab, 1 + np.where(size > 2500)[0])
            m = ndimage.gaussian_filter(box.astype(np.float32), 1.0)
            masks[i] = np.clip(m * env[i] * 255, 0, 255).astype(np.uint8)
        mask = os.path.join(OUT, f"mask_{k}.mp4")
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"1080x{h}", "-r", "30",
                              "-i", "-", "-c:v", "libx264", "-crf", "8", "-pix_fmt", "yuv420p", mask], stdin=subprocess.PIPE)
        p.communicate(masks.tobytes())
        cover = (masks[n // 2] > 128).mean()
        print(f"stretch {k}: {v0:6.2f}-{v1:6.2f} s, {n} frames, band y {y}, mid-frame caption cover {cover:.1%}")


if __name__ == "__main__":
    main()
