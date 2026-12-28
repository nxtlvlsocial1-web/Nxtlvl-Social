"""The edit list of v5, cut to the Eryn recording: which rendered frame plays at which moment. python build/timeline.py <frames dir with j/> -> <frames dir>/v3/f_0001.png ... (605 frames, 20.17 s)
1-30 kitchen (starts with the last five frames of the loop, 398-402) | 31-54 desert | 55-65 rewind | 66-91 the bad cut | 92-96 quick rewind | 97-119 the bad cut again
120-174 clip 1 up to the mug | 175-333 the mug covers the lens (slow motion) while the clip cards explain | 334-605 the drive again from frame 126, in one go, up to 397: the loop closes on frame 398"""
import sys, os, shutil, subprocess, concurrent.futures as cf
D = sys.argv[1]; J, O = D + "/j", D + "/v3"; HOLD = 159; EDL = {}
seq = lambda n, src: EDL.update({n + i: s for i, s in enumerate(src)})
seq(1, range(398, 403)); seq(6, range(1, 61)); seq(66, range(61, 87)); seq(92, [84, 81, 78, 75, 72]); seq(97, range(71, 94)); seq(120, range(94, 149)); seq(334, range(126, 398))
if __name__ == "__main__":
    shutil.rmtree(O, ignore_errors=True); os.makedirs(O)
    def put(a, n):
        b = f"{O}/f_{n:04d}.png"
        try: os.link(a, b)
        except OSError: shutil.copy(a, b)
    for n, s in EDL.items(): put(f"{J}/f_{s:04d}.png", n)
    def blend(k):
        x = k / HOLD * 3; i = min(int(x), 2); w = x - i
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{J}/f_{148+i:04d}.png", "-i", f"{J}/f_{149+i:04d}.png", "-filter_complex", f"[0]format=rgba[a];[1]format=rgba[b];[a][b]blend=all_expr='A*{1-w:.5f}+B*{w:.5f}'", "-frames:v", "1", "-pix_fmt", "rgba", f"{O}/f_{174+k:04d}.png"], check=True)
    with cf.ThreadPoolExecutor(4) as ex: list(ex.map(blend, range(1, HOLD + 1)))
    print("frames", len(os.listdir(O)))
