#!/usr/bin/env python3
"""Frames and sound into one MP4: H.264, yuv420p, the project's frame rate, ready to open on a phone.

  python3 tools/encode.py FRAMES_DIR --fps 60 --client acme --format 1080x1350 --version 1 --out DIR [--sound mix.wav]

The file is named CLIENT_FORMAT_vVERSION.mp4. Without --sound the film has no sound track. Needs FFmpeg.
Colours are converted with the BT.709 table the file is labelled with, and a key picture comes every 10 seconds,
so a short film has no second key picture in the middle.
"""
import argparse, os, re, subprocess, sys

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("frames"); p.add_argument("--fps", type=float, required=True); p.add_argument("--client", required=True); p.add_argument("--format", required=True)
    p.add_argument("--version", required=True); p.add_argument("--out", required=True); p.add_argument("--sound"); p.add_argument("--crf", type=int, default=16)
    a = p.parse_args()
    names = sorted(f for f in os.listdir(a.frames) if re.fullmatch(r"f\d{4}\.png", f))
    if not names: sys.exit("No frames named f0000.png ... in " + a.frames)
    first, last = int(names[0][1:5]), int(names[-1][1:5])
    if len(names) != last - first + 1: sys.exit(f"Frames are missing between {first} and {last}: {last - first + 1 - len(names)} of them. Render them first.")
    os.makedirs(a.out, exist_ok=True)
    safe = lambda s: re.sub(r"[^A-Za-z0-9.-]+", "-", s).strip("-")
    out = os.path.join(a.out, f"{safe(a.client)}_{safe(a.format)}_v{safe(a.version)}.mp4")
    fps = str(int(a.fps)) if float(a.fps).is_integer() else str(a.fps)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", fps, "-start_number", str(first), "-i", os.path.join(a.frames, "f%04d.png")]
    if a.sound: cmd += ["-i", a.sound]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", str(a.crf), "-pix_fmt", "yuv420p", "-r", fps, "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos:out_color_matrix=bt709:out_range=tv",
            "-g", str(max(1, round(a.fps * 10))),
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart"]
    if a.sound: cmd += ["-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest"]
    cmd.append(out)
    if subprocess.run(cmd).returncode != 0: sys.exit("FFmpeg could not write the film.")
    info = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,pix_fmt,width,height,r_frame_rate,nb_frames:format=duration", "-of", "default=nw=1", out], capture_output=True, text=True).stdout
    print("Saved", out); print(info.strip())

if __name__ == "__main__": main()
