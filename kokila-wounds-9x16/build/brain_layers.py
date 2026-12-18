"""v10 (owner: "animated brain part demonstrations that look positive toned"): the line drawing from cache/brain_clean.png
(build/brain_clean.py) split into two transparent 1080x1920 layers, so index.html can animate them over a warm
background: assets/img/brain_head.png (the head outline, warm taupe) and assets/img/brain_rose.png (the brain, rose).
Same framing as the old f_brain clip (crop 810x1440 at x 597, scaled 4/3), so the AMY / PFC points still match.
python3 build/brain_layers.py"""
import os
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
im = Image.open(os.path.join(ROOT, "cache", "brain_clean.png")).convert("RGB").crop((597, 0, 597 + 810, 1440))
im = im.resize((1080, 1920), Image.LANCZOS)
src = np.asarray(im).astype(np.float32) / 255
r, g = src[..., 0], src[..., 1]
alpha = np.clip(src.max(axis=2) * 1.6, 0, 1)
pink = np.clip((r - g) * 2.2, 0, 1)
soft = np.asarray(Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.4))).astype(np.float32) / 255
alpha = np.maximum(alpha, soft * .9)
out = os.path.join(ROOT, "assets", "img")
os.makedirs(out, exist_ok=True)
for name, col, a in (("brain_head", (150, 118, 108), alpha * (1 - pink)), ("brain_rose", (214, 78, 110), alpha * pink)):
    rgba = np.zeros((1920, 1080, 4), np.uint8)
    rgba[..., :3] = col
    rgba[..., 3] = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(os.path.join(out, f"{name}.png"))
ys, xs = np.nonzero(alpha * pink > .3)
print("brain bbox x", xs.min(), xs.max(), "y", ys.min(), ys.max())
