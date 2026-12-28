"""The edit list of v3: which rendered frame plays at which moment. python build/timeline.py <frames dir with j/> -> <frames dir>/v3/f_0001.png ... (569 frames, 18.97 s)
1-148 as rendered | 149-292 the mug still covers the lens (three covered frames in slow motion) while the two clip cards explain the trick | 293-569 the same drive again from frame 126, now in one go, to the end"""
import sys, os, shutil, subprocess, concurrent.futures as cf
D = sys.argv[1]; J, O = D + "/j", D + "/v3"; shutil.rmtree(O, ignore_errors=True); os.makedirs(O)
A, HOLD, B, NF = 148, 144, 126, 402
def put(src, n):
    a, b = f"{J}/f_{src:04d}.png", f"{O}/f_{n:04d}.png"
    try: os.link(a, b)
    except OSError: shutil.copy(a, b)
for i in range(1, A + 1): put(i, i)
def blend(k):
    x = k / HOLD * 3; i = min(int(x), 2); w = x - i
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{J}/f_{A+i:04d}.png", "-i", f"{J}/f_{A+i+1:04d}.png", "-filter_complex", f"[0]format=rgba[a];[1]format=rgba[b];[a][b]blend=all_expr='A*{1-w:.5f}+B*{w:.5f}'", "-frames:v", "1", "-pix_fmt", "rgba", f"{O}/f_{A+k:04d}.png"], check=True)
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(blend, range(1, HOLD + 1)))
for i in range(B, NF + 1): put(i, A + HOLD + 1 + i - B)
print("frames", len(os.listdir(O)))
