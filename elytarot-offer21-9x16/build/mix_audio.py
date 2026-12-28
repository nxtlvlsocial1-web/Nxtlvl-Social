"""Builds the mix named in build/out/<name>.audio.json (written by build/make.py): voiceover pieces cut from the client's VO
(vo_raw.mp3; each piece gets 15 ms fades at its cut, timing untouched), music ducked under the voice, CC0 sound effects.
Credits: plan/credits.md.   python3 build/mix_audio.py [short]"""
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda p: os.path.join(ROOT, "assets/audio", p)

cfg = json.load(open(os.path.join(ROOT, f"build/out/{sys.argv[1] if len(sys.argv) > 1 else 'short'}.audio.json")))
TOTAL, vo = cfg["total"], cfg["vo"]
mfile, moff, mdb = cfg["music"]
sfx = cfg["sfx"]
ins, fc, vl = [], [], []
for k, (a, b, at) in enumerate(vo):
    ins += ["-i", A("vo_raw.mp3")]
    fc.append(f"[{k}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.015,afade=t=out:st={b - a - 0.015:.3f}:d=0.015,adelay={int(at * 1000)}:all=1[v{k}]")
    vl.append(f"[v{k}]")
n = len(vo)
fc.append("".join(vl) + f"amix=inputs={n}:normalize=0,highpass=f=80,acompressor=threshold=0.1:ratio=2.5:attack=8:release=120:makeup=1.5,"
          f"loudnorm=I=-16:TP=-2:LRA=9,aresample=48000,asetpts=N/SR/TB,apad=whole_dur={TOTAL},atrim=0:{TOTAL},asplit=2[vo][sc]")
ins += ["-i", A(mfile)]
fc.append(f"[{n}:a]atrim={moff}:{moff + TOTAL + 0.5},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.3,volume={mdb}dB,apad=whole_dur={TOTAL}[mb]")
fc.append("[mb][sc]sidechaincompress=threshold=0.05:ratio=3:attack=25:release=400:makeup=1[md]")
sl = []
for k, (f, t, g) in enumerate(sfx):
    ins += ["-i", A(f"sfx/{f}.mp3")]
    fc.append(f"[{n + 1 + k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={int(max(0, t) * 1000)}:all=1[x{k}]"); sl.append(f"[x{k}]")
fc.append("".join(sl) + f"amix=inputs={len(sfx)}:normalize=0[fx]")
fc.append(f"[vo][md][fx]amix=inputs=3:normalize=0,atrim=0:{TOTAL},afade=t=out:st={TOTAL - 0.6}:d=0.6,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,asetpts=N/SR/TB,apad[out]")
outp = A(cfg["out"])
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", "-t", str(TOTAL), outp], check=True)
print(outp, subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", outp]).decode().strip())
