"""The edit list of v6, cut to the Eryn recording: which rendered frame plays at which moment. python build/timeline.py <frames dir with j/> -> <frames dir>/v3/f_0001.png ... (605 frames, 20.17 s)
1-25 kitchen (starts on frame 398, right after the last frame, so the reel loops) | 26-40 plain hard cut to the desert | 41-59 stops and loses its colour: the wrong way
55-59 the wrong clip is pushed out by the right one | 60-95 kitchen up to the mug | 96-119 desert: the right way
120-174 clip 1 up to the mug | 175-333 the mug covers the lens (slow motion) while the clip cards explain | 334-605 the drive again from frame 126, in one go, up to 397: the loop closes on frame 398"""
import sys, os, shutil, subprocess, concurrent.futures as cf
D = sys.argv[1]; J, O = D + "/j", D + "/v3"; HOLD = 159; EDL = {}
seq = lambda n, src: EDL.update({n + i: s for i, s in enumerate(src)})
seq(1, range(398, 403)); seq(6, [1, 2]); seq(8, range(61, 94)); seq(60, range(392, 403)); seq(71, range(1, 50)); seq(120, range(94, 149)); seq(334, range(126, 398))
if __name__ == "__main__":
    shutil.rmtree(O, ignore_errors=True); os.makedirs(O)
    def put(a, n):
        b = f"{O}/f_{n:04d}.png"
        try: os.link(a, b)
        except OSError: shutil.copy(a, b)
    for n, s in EDL.items(): put(f"{J}/f_{s:04d}.png", n)
    # the wrong clip stops (frame 93), a slow push in, colour drains; its last five frames slide out to the left
    X = ":".join(f"{c}{i}='{v}'" for i, (x, y) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))) for c, v in (("x", f"W*{x}+W*({.5-x})*.05*on/19"), ("y", f"H*{y}+H*({.45-y})*.05*on/19")))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-loop", "1", "-i", f"{J}/f_0093.png", "-framerate", "30", "-start_number", "387", "-i", f"{J}/f_%04d.png", "-filter_complex",
        f"[0]format=gbrp,perspective={X}:sense=source:interpolation=cubic:eval=frame,format=gbrp,hue=s='1-.75*min(1,n/4)',format=rgba[a];[1]trim=end_frame=5,setpts=PTS+14/30/TB,format=rgba[g];"
        "[a]pad=2*iw:ih[p];[p][g]overlay=x='W/2':y=0:format=rgb:eof_action=pass[pg];[pg]crop=iw/2:ih:x='if(lt(n,14),0,iw/2*(1-pow(1-(n-13)/6,2)))':y=0,format=rgba[o]", "-map", "[o]", "-frames:v", "19", "-start_number", "41", f"{O}/f_%04d.png"], check=True)
    def blend(k):
        x = k / HOLD * 3; i = min(int(x), 2); w = x - i
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{J}/f_{148+i:04d}.png", "-i", f"{J}/f_{149+i:04d}.png", "-filter_complex", f"[0]format=rgba[a];[1]format=rgba[b];[a][b]blend=all_expr='A*{1-w:.5f}+B*{w:.5f}'", "-frames:v", "1", "-pix_fmt", "rgba", f"{O}/f_{174+k:04d}.png"], check=True)
    with cf.ThreadPoolExecutor(4) as ex: list(ex.map(blend, range(1, HOLD + 1)))
    print("frames", len(os.listdir(O)))
