"""Cutaway sources, made ready for base.py: RAW/px/<name>.mp4 (30 fps, square pixels, just the seconds used).
Archive films: borders cropped, noise and flicker eased, 1000x750. RAW needs hist/ (films), in/ (Pexels), ph/ com/ (photos)."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
R = os.environ["RAW"]; os.makedirs(f"{R}/px", exist_ok=True)
FILM = {"raja": ("hist/raja.mp4", "crop=iw*.93:ih*.91:iw*.035:ih*.035"), "dice": ("hist/dice.mp4", "crop=iw*.96:ih*.96"), }
ARCH = [("raja", 7, 4, "a_title"), ("raja", 396, 6, "a_court"), ("raja", 450, 7, "a_mother"), ("raja", 370, 6, "a_play1"), ("raja", 214, 6, "a_play2"), ("raja", 712, 6, "a_play3"),
        ("dice", 3617, 8, "a_crowd"), ("dice", 3752, 7, "a_father")]
def arch(a):
    f, s, d, o = a; src, crop = FILM[f]
    if o == "a_title":                                        # his Hindi title card, held
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s), "-i", f"{R}/{src}", "-frames:v", "1", "-vf", "drawbox=0:0:iw:ih*.075:black:fill,drawbox=0:ih*.735:iw:ih*.265:black:fill,crop=iw*.9:ih*.9:iw*.03:0,scale=1000:750:flags=lanczos,setsar=1,eq=contrast=1.35:brightness=.03", f"{R}/px/a_title.png"], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", "4", "-i", f"{R}/px/a_title.png", "-vf", "noise=alls=5:allf=t,eq=contrast=1.15:brightness=.02,fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "12", f"{R}/px/{o}.mp4"], check=True); return
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s), "-t", str(d), "-i", f"{R}/{src}", "-an", "-vf", f"{crop},deflicker=size=7:mode=am,hqdn3d=2:1.5:5:5,scale=1000:750:flags=lanczos,setsar=1,unsharp=7:7:.7,eq=contrast=1.06,fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "12", "-threads", "1", f"{R}/px/{o}.mp4"], check=True)
CL = [("28002581", 0, 6), ("31700496", 1, 12), ("30400506", 12, 7), ("31005821", 3, 6), ("18826246", 4, 7), ("19847790", 0, 39), ("3978636", 5, 5), ("20613696", 5, 9), ("12851353", .4, 5), ("36604691", 1, 7),
      ("28212383", 4, 6), ("18294277", 2, 8), ("36604692", 0, 5.2), ("27998523", 3, 6), ("32244980", 0, 5.6), ("31577887", 10, 25), ("20038088", 0, 6.3), ("35429370", 6, 9), ("38492077", 1, 6), ("32203348", 3, 7), ("36879537", 1, 8), ("7989632", 2, 8)]
def clip(c):
    n, s, d = c
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s), "-t", str(d), "-i", f"{R}/in/{n}.mp4", "-an", "-vf", "scale='if(gt(iw/ih,.5625),-2,1188)':'if(gt(iw/ih,.5625),2112,-2)':flags=bicubic,crop='min(iw,2400)':ih,setsar=1,fps=30,format=yuv420p" if n in ("31577887",) else "scale='if(gt(iw/ih,.5625),-2,1188)':'if(gt(iw/ih,.5625),2112,-2)':flags=bicubic,setsar=1,fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-threads", "2", f"{R}/px/{n}.mp4"], check=True)
with ThreadPoolExecutor(3) as e:
    list(e.map(arch, ARCH)); print("archive ready", flush=True); list(e.map(clip, CL)); print("clips ready", flush=True)
