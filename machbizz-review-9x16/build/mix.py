"""Mix voice (cold open + main), ducked music bed and SFX, then mux onto the rendered video.
usage: python3 build/mix.py renders/video_X.mp4 renders/OUT.mp4
"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
vid, out = sys.argv[1], sys.argv[2]
DUR = 25.20
MUSIC_START, MUSIC_DB = 20.22, -17
ev = json.loads((ROOT / "plan/sfx_events.json").read_text())

inp = ["-i", str(ROOT / "assets/voice.wav"), "-i", str(ROOT / "sfx/music/be_happy.mp3"), "-i", str(ROOT / "assets/voice.wav")]
fc = [
    "[0:a]atrim=11.86:14.30,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=2.34:d=0.08[vc]",
    "[2:a]atrim=0.60:20.80,asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st=20.05:d=0.15,adelay=2400|2400[vm]",
    "[vc][vm]amix=inputs=2:normalize=0:duration=longest,apad=whole_dur=%.2f,atrim=0:%.2f[vo]" % (DUR, DUR),
    "[vo]asplit=2[vo1][key]",
    f"[1:a]atrim={MUSIC_START}:{MUSIC_START + DUR},asetpts=PTS-STARTPTS,volume={MUSIC_DB}dB,"
    f"afade=t=in:d=0.12,afade=t=out:st={DUR - 1.1:.2f}:d=1.1[mu]",
    "[mu][key]sidechaincompress=threshold=0.04:ratio=5:attack=25:release=350:makeup=1[mud]",
]
labels = ["[vo1]", "[mud]"]
for i, e in enumerate(ev):
    inp += ["-i", str(ROOT / f"assets/sfx/{e['f']}.mp3")]
    ms = int(e["t"] * 1000)
    fc.append(f"[{i + 3}:a]aresample=48000,volume={e['db']}dB,adelay={ms}|{ms}[s{i}]")
    labels.append(f"[s{i}]")
fc.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,atrim=0:{DUR},"
          "loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]")
cmd = ["ffmpeg", "-v", "error", "-y", *inp, "-i", vid, "-filter_complex", ";".join(fc),
       "-map", f"{len(ev) + 3}:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
       "-shortest", "-movflags", "+faststart", out]
subprocess.run(cmd, check=True)
print("mixed", out)
