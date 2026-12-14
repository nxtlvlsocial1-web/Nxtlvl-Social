"""Day 1 mix: voice on top, licensed Epidemic arp bed ~20 dB under the voice (ducked a little more while she
talks, faded out by 25.0 s), Epidemic SFX from plan/sfx_events.json. Output -14 LUFS, -1 dBTP -> assets/music/mix.m4a.
The voice is used exactly as generated: no speed change, no trimming."""
import json, pathlib, subprocess
P = pathlib.Path(__file__).resolve().parent.parent
import os
DUR = round(json.loads((P / "plan/words.json").read_text())[-1]["e"] + 1.5, 2)
NOVO = os.environ.get("NOVO") == "1"   # preview before the voiceover arrives: music + sfx only
ev = json.loads((P / "plan/sfx_events.json").read_text())
DOM = [0.06, 1.06, 2.0, 2.95]                        # clean clacks inside domino.mp3
def src(kind):
    """file, start, length, extra gain for each sfx kind"""
    if kind.startswith("domino"):
        return "domino.mp3", DOM[int(kind[-1])], 0.7, 0
    if kind == "flag":
        return "flag.mp3", 0.6, 1.0, 0
    if kind == "click":
        return "click.mp3", 0.0, 0.25, 10
    return f"{kind}.mp3", 0.0, None, 0

# owner, Dec 14: no background music on this reel (voice + SFX only). MUSIC=1 brings the arp back at -24 dB.
MUS_VOL = "-24dB" if os.environ.get("MUSIC") == "1" else "0"
# owner, Dec 14: sound effects quieter under the voice (-7 dB, then -10 dB). SFX_DB overrides.
SFX_DB = float(os.environ.get("SFX_DB", "-10"))
cmd = ["ffmpeg", "-y", "-v", "error"] + (["-f", "lavfi", "-t", str(DUR), "-i", "anullsrc=r=48000:cl=stereo"] if NOVO else ["-i", str(P / "assets/vo/d01_vo.mp3")]) + ["-i", str(P / "assets/music/arp104.mp3")]
fl = ["[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[vo][key]",
      f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{DUR},volume={MUS_VOL},"
      f"afade=t=in:d=0.3,afade=t=out:st={DUR - 1.0}:d=1.0[m0]",
      "[m0][key]sidechaincompress=threshold=0.02:ratio=2:attack=30:release=300:makeup=1[mus]"]
for n, e in enumerate(ev, start=2):
    f, ss, ln, g = src(e["kind"])
    cmd += ["-i", str(P / "assets/sfx" / f)]
    trim = f"atrim={ss}:{ss + ln}," if ln else ""
    fl.append(f'[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,{trim}asetpts=PTS-STARTPTS,'
              f'volume={e["gain"] + g + SFX_DB}dB,adelay={int(e["t"] * 1000)}:all=1[s{n}]')
fl.append("[vo][mus]" + "".join(f"[s{n}]" for n in range(2, len(ev) + 2)) +
          f"amix=inputs={len(ev) + 2}:normalize=0,apad,atrim=0:{DUR},"
          "aresample=48000[out]")
pre = P / "assets/music/premix.wav"
cmd += ["-filter_complex", ";".join(fl), "-map", "[out]", "-c:a", "pcm_s24le", str(pre)]
subprocess.run(cmd, check=True)
# two-pass loudnorm so the file really lands on -14 LUFS / -1 dBTP
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(pre), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                    "-f", "null", "-"], capture_output=True, text=True).stderr
m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
      f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(pre), "-af", ln + ",alimiter=limit=0.891:level=false,aresample=48000",
                "-c:a", "aac", "-b:a", "192k", str(P / "assets/music/mix.m4a")], check=True)
pre.unlink()
print(len(ev), "sfx -> assets/music/mix.m4a")
