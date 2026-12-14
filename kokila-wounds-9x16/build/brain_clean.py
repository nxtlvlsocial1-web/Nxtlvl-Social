"""Key the yellow scribbles and the blue dot out of one clean frame of Pexels 18388881 (side-view head, neon brain).
cache/pexels/18388881.mp4 at 0.5 s -> cache/brain_clean.png (1920x1440)."""
import os
import subprocess

import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src, still, out = (os.path.join(ROOT, "cache", p) for p in ("pexels/18388881.mp4", "brain_still.png", "brain_clean.png"))
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", "0.5", "-i", src, "-frames:v", "1", still], check=True)
im = np.asarray(Image.open(still).convert("RGB")).astype(np.int16)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
m = ((g > 90) & (g > b + 40) & (r > 80)) | (b > r + 40)          # yellow / green scribbles, the blue dot
m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
im[m] = 0
Image.fromarray(im.astype(np.uint8)).save(out)
