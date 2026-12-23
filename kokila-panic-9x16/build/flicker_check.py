"""Flicker check for a rendered clip: counts frames where many pixels jump and then return on the next frame
(an A-B-A pattern), which smooth motion never makes. python3 build/flicker_check.py clip.mp4 [clip2.mp4 ...]
Prints, per clip, how many frames flicker and the worst ones (pixel count, frame index)."""
import subprocess, sys
import numpy as np
W, H = 216, 212
for f in sys.argv[1:]:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'scale={W}:{H}', '-f', 'rawvideo',
                          '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
    bad = []
    for i in range(1, len(a) - 1):
        n = int(((np.abs(a[i] - a[i - 1]) > 25) & (np.abs(a[i + 1] - a[i - 1]) < 10)).sum())
        if n > 40:
            bad.append((n, i))
    print(f"{f}: {len(a)} frames, {len(bad)} flicker frames, worst {sorted(bad, reverse=True)[:8]}")
