"""Hide the colour jump at each cut: while the object fills the frame, its colour moves smoothly from one light to the next.
   python build/match.py <frames dir>  -> <frames dir>/m/ holds the changed frames; finish.sh uses them in place of the originals.
   Needs only Python and ffmpeg."""
import sys, os, subprocess, statistics as st
D = sys.argv[1]; os.makedirs(D + "/m", exist_ok=True); ff = lambda *a: subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True, stdout=subprocess.PIPE).stdout
def mid(p):      # median colour + 1
    b = ff("-i", p, "-vf", "scale=270:480:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"); return [st.median(b[k::3]) + 1 for k in range(3)]
CUTS = {25: {25: .30, 26: .62, 27: .88}, 149: {144: .04, 145: .10, 146: .18, 147: .28, 148: .38, 149: .48, 150: .58, 151: .69, 152: .80, 153: .90, 154: .97},
        237: {236: .16, 237: .38, 238: .62, 239: .84}, 306: {306: .34, 307: .66, 308: .90}}      # last frame before the cut: {frame: how far along}
for c, W in CUTS.items():
    g = [b / a for a, b in zip(mid(f"{D}/f_{c:04d}.png"), mid(f"{D}/f_{c+1:04d}.png"))]
    for f, w in W.items():
        k = [q ** (w if f <= c else w - 1) for q in g]; ff("-i", f"{D}/f_{f:04d}.png", "-vf", "format=rgb24,lutrgb=" + ":".join(f"{n}=clip(val*{v:.5f}\\,0\\,255)" for n, v in zip("rgb", k)), "-pix_fmt", "rgba", f"{D}/m/f_{f:04d}.png")      # rgba like the originals: a format change mid-sequence makes newer ffmpeg drop frames
    print("cut after", c, "colour step", [round(q, 2) for q in g], "->", [tuple(int(v) for v in mid(f"{D}/m/f_{f:04d}.png")) for f in W])
