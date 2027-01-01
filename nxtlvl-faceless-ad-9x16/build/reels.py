"""Our finished reels as picture sequences for the 3D screens, numbered by film frame. python reels.py <folder with drinks, city, mascot, wrapped .mp4> <outdir>"""
import sys,os,subprocess,numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor as P
I,O=sys.argv[1:3]; os.makedirs(O,exist_ok=True); W,H=540,960; F0,F1=396,840
MID=[lambda t:10.7+(t-13.3),lambda t:t-13.75,lambda t:t-15.0+4.9,lambda t:.55+(t-13.3)*.28]; END=[lambda t:10.7+abs((t-24.4+1.3)%2.6-1.3),lambda t:3.0+t-24.4,lambda t:4.9+t-24.4,lambda t:4.9+(t-24.4)*.5]
def one(i):
    n="drinks city mascot wrapped".split()[i]; v=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"{I}/{n}.mp4","-vf",f"fps=30,scale={W}:{H}:flags=lanczos","-pix_fmt","rgb24","-f","rawvideo","-"],capture_output=True,check=True).stdout,np.uint8).reshape(-1,H,W,3)      # no blank stretch: Blender can show a stale picture for a frame when a screen reappears
    for f in range(F0,F1):
        t=f/30; x=MID[i](t) if t<16.8 else END[i](max(t,24.4)); im=Image.fromarray(v[min(len(v)-1,max(0,int(round(x*30))))]); im.save(f"{O}/r{i}_{f-F0+1:04d}.jpg",quality=90)
with P(4) as e: list(e.map(one,range(4)))
print("reels done")
