"""Silhouettes for fitting: the photo's, and a mesh's through the same camera."""
import numpy as np
from PIL import Image
from scipy.ndimage import binary_closing, label
W, H = 192, 128


def photo_mask(p):
    im = np.asarray(Image.open(p).convert("RGB").resize((W * 4, H * 4)), float); sat = im.max(2) - im.min(2)
    lb, _ = label(binary_closing((sat > 38) | (im.mean(2) < 150), np.ones((5, 5)))); return (lb == np.bincount(lb.ravel())[1:].argmax() + 1).astype(float).reshape(H, 4, W, 4).mean((1, 3))


def sil(v, f, ax, c):
    k = W / 1536; px = (c["cx"] + (v @ ax[0]) * c["sc"]) * k * 2; py = (c["cy"] - (v @ ax[1]) * c["sc"]) * k * 2; m = np.zeros((H * 2, W * 2), bool)
    for w in ((1, 0, 0), (.33, .33, .34), (.5, .5, 0), (0, .5, .5), (.5, 0, .5)):
        a, b = (px[f] @ np.array(w)).astype(int), (py[f] @ np.array(w)).astype(int); ok = (a >= 0) & (a < W * 2) & (b >= 0) & (b < H * 2); m[b[ok], a[ok]] = True
    return binary_closing(m, np.ones((3, 3))).reshape(H, 2, W, 2).mean((1, 3))
