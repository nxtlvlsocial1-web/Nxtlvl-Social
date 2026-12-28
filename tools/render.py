#!/usr/bin/env python3
"""Render the frames of a film. Skips frames that are already there and goes on after a stop.

  python3 tools/render.py html FILM.html --out DIR --fps 60 --seconds 6 --size 1080x1350
  python3 tools/render.py blender SCENE.blend --out DIR --start 1 --end 240 [--blender PATH]

html: the film is a web page with one clock, window.seek(seconds) draws any frame (needs Node and Playwright).
blender: one PNG per frame from Blender in the background (needs Blender).
Frames are named f0000.png, f0001.png, ... Run the same command again after a stop: finished frames are kept.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile, time

def missing(out, numbers):
    return [n for n in numbers if not (os.path.isfile(os.path.join(out, f"f{n:04d}.png")) and os.path.getsize(os.path.join(out, f"f{n:04d}.png")) > 0)]

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("kind", choices=["html", "blender"]); p.add_argument("film"); p.add_argument("--out", required=True)
    p.add_argument("--fps", type=float, default=60); p.add_argument("--seconds", type=float); p.add_argument("--size", default="1080x1350")
    p.add_argument("--start", type=int); p.add_argument("--end", type=int); p.add_argument("--chunk", type=int, default=60)
    p.add_argument("--blender", default=shutil.which("blender") or "blender")
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for f in os.listdir(a.out):                      # a half-written frame from a stop is thrown away
        if f.endswith(".part.png"): os.remove(os.path.join(a.out, f))
    if a.kind == "html":
        if a.seconds is None: sys.exit("Give --seconds for an html film.")
        first, last = a.start or 0, a.end if a.end is not None else round(a.seconds * a.fps) - 1
    else:
        if a.start is None or a.end is None: sys.exit("Give --start and --end for a Blender scene.")
        first, last = a.start, a.end
    todo = missing(a.out, range(first, last + 1)); total = last - first + 1
    print(f"{total - len(todo)} of {total} frames are already there, {len(todo)} to do.")
    began = time.time(); done = 0
    for i in range(0, len(todo), a.chunk):
        part = todo[i:i + a.chunk]
        if a.kind == "html":
            w, h = (int(x) for x in a.size.lower().split("x"))
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as j:
                json.dump({"film": a.film, "out": a.out, "name": "f%04d.png", "fps": a.fps, "width": w, "height": h, "frames": part}, j)
            r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "render_html.cjs"), j.name]); os.remove(j.name)
        else:
            r = subprocess.run([a.blender, "-b", a.film, "-o", os.path.join(os.path.abspath(a.out), "f####"), "-F", "PNG", "-x", "1", "-f", ",".join(str(n) for n in part)])
        if r.returncode != 0: sys.exit(f"The renderer stopped with an error at frames {part[0]} to {part[-1]}. Run the same command again to go on.")
        done += len(part); per = (time.time() - began) / done
        print(f"{done} of {len(todo)} done, {per:.2f} s a frame, about {per * (len(todo) - done) / 60:.1f} min left.")
    left = missing(a.out, range(first, last + 1))
    print("All frames are there." if not left else f"Still missing: {left[:20]}")
    sys.exit(0 if not left else 1)

if __name__ == "__main__": main()
