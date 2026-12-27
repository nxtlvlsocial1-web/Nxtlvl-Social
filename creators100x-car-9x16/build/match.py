"""Hide the colour jump at each cut: while the object fills the frame, its colour moves smoothly from one light to the next.
   python build/match.py <frames dir>  -> <frames dir>/m/ holds the changed frames; finish.sh uses them in place of the originals"""
import sys, os, numpy as np
from PIL import Image
D = sys.argv[1]; os.makedirs(D + "/m", exist_ok=True); L = lambda f: np.asarray(Image.open(f"{D}/f_{f:04d}.png").convert("RGB")).astype(np.float32)
CUTS = {25: {25: .30, 26: .62, 27: .88}, 149: {144: .04, 145: .10, 146: .18, 147: .28, 148: .38, 149: .48, 150: .58, 151: .69, 152: .80, 153: .90, 154: .97},
        237: {236: .16, 237: .38, 238: .62, 239: .84}, 306: {306: .34, 307: .66, 308: .90}}      # last frame before the cut: {frame: how far along}
for c, W in CUTS.items():
    mid = lambda a: np.median(a.reshape(-1, 3), axis=0) + 1; g = np.log(mid(L(c + 1)) / mid(L(c)))
    for f, w in W.items(): Image.fromarray(np.clip(L(f) * np.exp(g * (w if f <= c else w - 1)) + .5, 0, 255).astype(np.uint8)).save(f"{D}/m/f_{f:04d}.png")
    print("cut after", c, "colour step", np.round(np.exp(g), 2), "->", [tuple(int(v) for v in mid(np.asarray(Image.open(f"{D}/m/f_{f:04d}.png")).astype(np.float32))) for f in W])
