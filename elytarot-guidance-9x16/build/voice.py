"""Places the VO lines (assets/audio/vo/bf_emma/vNN.wav, Kokoro bf_emma, local) on one track.
Writes assets/audio/voice.wav and plan/timings.json.   python3 build/voice.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
START, TOTAL = 0.15, 30.5
GAPS = {"v01": .35, "v02": .35, "v03": .7, "v04": .5, "v05": .25, "v06": .45, "v07": .55, "v08": .45, "v09": 0}
ids = sorted(GAPS)
dur = lambda p: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
t, tim, ins, fc = START, {}, [], []
for k, i in enumerate(ids):
    p = os.path.join(ROOT, "assets/audio/vo/bf_emma", i + ".wav"); d = dur(p)
    tim[i] = [round(t, 3), round(t + d, 3)]; ins += ["-i", p]
    fc.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=mono,adelay={int(t*1000)}[a{k}]"); t += d + GAPS[i]
fc.append("".join(f"[a{k}]" for k in range(len(ids))) + f"amix=inputs={len(ids)}:normalize=0,apad=whole_dur={TOTAL},atrim=0:{TOTAL}[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[o]", os.path.join(ROOT, "assets/audio/voice.wav")], check=True)
json.dump(tim, open(os.path.join(ROOT, "plan/timings.json"), "w"), indent=1); print(tim)
