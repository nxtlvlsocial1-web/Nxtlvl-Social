"""python build/sheet.py FRAMEDIR OUT.jpg COLS WIDTH [frames...]: contact sheet of rendered frames."""
import os
import sys

from PIL import Image

d, out, cols, w = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
fs = [f"f_{int(x):04d}.png" for x in sys.argv[5:]] or sorted(f for f in os.listdir(d) if f.startswith("f_") and f.endswith(".png") and "tmp" not in f)
h = w * 16 // 9
im = Image.new("RGB", (cols * w, -(-len(fs) // cols) * h))
for i, f in enumerate(fs):
    im.paste(Image.open(os.path.join(d, f)).convert("RGB").resize((w, h), Image.LANCZOS), (i % cols * w, i // cols * h))
im.save(out, quality=90)
