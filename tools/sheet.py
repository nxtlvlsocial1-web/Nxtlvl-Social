#!/usr/bin/env python3
"""One picture with 15 frames of a film, spread evenly from the first to the last frame.

  python3 tools/sheet.py FILM.mp4 --out sheet.jpg
  python3 tools/sheet.py FRAMES_DIR --out sheet.jpg        (a folder of f0000.png ...)

Needs FFmpeg only. Prints which frames are on the sheet, left to right, top to bottom.
"""
import argparse, os, subprocess, sys, tempfile

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("film"); p.add_argument("--out", required=True); p.add_argument("--width", type=int, default=360, help="width of one frame on the sheet")
    a = p.parse_args(); tile = f"scale={a.width}:-2,tile=5x3:padding=6:margin=6:color=0x202020"
    if os.path.isdir(a.film):
        names = sorted(f for f in os.listdir(a.film) if f.lower().endswith(".png") and not f.endswith(".part.png"))
        if len(names) < 15: sys.exit(f"Only {len(names)} frames in {a.film}; a sheet needs 15.")
        pick = [names[round(i * (len(names) - 1) / 14)] for i in range(15)]
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as l:
            for n in pick: l.write(f"file '{os.path.abspath(os.path.join(a.film, n))}'\nduration 1\n")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", l.name, "-vf", tile, "-frames:v", "1", "-q:v", "3", a.out]
        r = subprocess.run(cmd); os.remove(l.name); shown = pick
    else:
        n = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", a.film], capture_output=True, text=True).stdout.strip()
        if not n.isdigit() or int(n) < 15: sys.exit("Could not count the frames, or the film has fewer than 15.")
        total = int(n); pick = [round(i * (total - 1) / 14) for i in range(15)]
        sel = "+".join(f"eq(n\\,{k})" for k in pick)
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.film, "-vf", f"select='{sel}',{tile}", "-vsync", "0", "-frames:v", "1", "-q:v", "3", a.out]); shown = pick
    if r.returncode != 0: sys.exit("FFmpeg could not make the sheet.")
    print("On the sheet:", ", ".join(str(s) for s in shown)); print("Saved", a.out)

if __name__ == "__main__": main()
