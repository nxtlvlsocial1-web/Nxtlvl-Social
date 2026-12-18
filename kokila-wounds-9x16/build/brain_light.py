"""v8 (owner: clips should feel positive and aesthetic): the brain still recoloured light. The line drawing from
cache/brain_clean.png (build/brain_clean.py) is laid on a warm cream-to-peach background with a soft glow behind the
brain: the neon pink brain becomes a rose line, the grey head outline a warm taupe. Writes cache/brain_light.png.
python3 build/brain_light.py"""
import os
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = np.asarray(Image.open(os.path.join(ROOT, "cache", "brain_clean.png")).convert("RGB")).astype(np.float32) / 255
h, w, _ = src.shape
r, g, b = src[..., 0], src[..., 1], src[..., 2]
alpha = np.clip(src.max(axis=2) * 1.6, 0, 1)                 # line strength
pink = np.clip((r - g) * 2.2, 0, 1)                           # 1 on the brain's neon lines, 0 on the grey outline
ROSE, TAUPE = np.array([214, 78, 110]) / 255, np.array([150, 118, 108]) / 255
line = pink[..., None] * ROSE + (1 - pink[..., None]) * TAUPE

y = np.linspace(0, 1, h)[:, None, None]
top, bot = np.array([255, 246, 236]) / 255, np.array([252, 214, 196]) / 255
bg = np.broadcast_to(top * (1 - y) + bot * y, (h, w, 3)).copy()
# a soft peach-pink glow behind the brain (the brain sits around x 0.52, y 0.33 of the frame)
yy, xx = np.mgrid[0:h, 0:w]
d = np.sqrt(((xx - w * .5) / (w * .28)) ** 2 + ((yy - h * .33) / (h * .26)) ** 2)
glow = np.exp(-d ** 2 * 1.4)[..., None]
bg = bg * (1 - .55 * glow) + np.array([255, 196, 200]) / 255 * .55 * glow

# soften the line a touch so it reads as an illustration, not a neon tube
a_img = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
alpha = np.maximum(alpha, np.asarray(a_img).astype(np.float32) / 255 * .9)[..., None]
out = bg * (1 - alpha) + line * alpha
Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(os.path.join(ROOT, "cache", "brain_light.png"))
print("brain_light.png", w, h)
