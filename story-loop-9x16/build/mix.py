"""Story loop mix: voice on top, no music, Epidemic SFX (downloaded fresh for this video) from plan/sfx_events.json. Output -14 LUFS, -1 dBTP -> assets/music/mix.m4a.
The voice is used exactly as generated: no speed change, no trimming."""
import json, pathlib, subprocess
P = pathlib.Path(__file__).resolve().parent.parent
import os
DUR = round(json.loads((P / "plan/words.json").read_text())[-1]["e"] + 1.5, 2)
NOVO = os.environ.get("NOVO") == "1"   # preview before the voiceover arrives: sfx only
ev = json.loads((P / "plan/sfx_events.json").read_text())
def src(kind):
    """file, start, length, extra gain for each sfx kind (all downloaded fresh for this video)"""
    M = {"pop": ("pop.mp3", 0.55, 0.15, 0), "tick": ("tick.mp3", 0.0, 0.3, 0), "flip": ("flip.mp3", 0.25, 0.4, 0),
         "heart": ("heart.mp3", 0.12, 0.6, 0), "typing": ("typing.mp3", 0.75, 0.6, 0), "shimmer": ("shimmer.mp3", 0.5, 1.4, 0),
         "slot": ("slot.mp3", 0.0, 1.5, 0), "boom": ("boom.mp3", 0.0, 1.4, 0), "riser": ("riser.mp3", 0.0, 2.9, 0),
         "buzz": ("buzz.mp3", 0.0, 0.7, 0), "lock": ("lock.mp3", 0.0, 0.5, 0)}
    return M.get(kind, (f"{kind}.mp3", 0.0, None, 0))

# owner, Dec 14: sound effects quieter under the voice (-7 dB, then -10 dB). SFX_DB overrides.
SFX_DB = float(os.environ.get("SFX_DB", "-10"))
cmd = ["ffmpeg", "-y", "-v", "error"] + (["-f", "lavfi", "-t", str(DUR), "-i", "anullsrc=r=48000:cl=stereo"] if NOVO else ["-i", str(P / "assets/vo/loop_vo.mp3")])
# owner, Dec 16: the whispered "Not the reward. The not knowing." (8.6-10.9 s) sat about 12 dB under the rest of the voice and
# broke the flow. Raise just that stretch by WHISPER_DB (short ramps, in the pauses either side); timing untouched.
WHISPER_DB = float(os.environ.get("WHISPER_DB", "10"))
wg = f"pow(10,({WHISPER_DB}*min(1,max(0,min((t-8.3)/0.08,(11.25-t)/0.08))))/20)"
fl = ["[0:a]aformat=sample_rates=48000:channel_layouts=stereo" + ("" if NOVO else f",volume=eval=frame:volume='{wg}'") + "[vo]"]
for n, e in enumerate(ev, start=1):
    f, ss, ln, g = src(e["kind"])
    cmd += ["-i", str(P / "assets/sfx" / f)]
    trim = f"atrim={ss}:{ss + ln},afade=t=out:st={ln - 0.08}:d=0.08," if ln else ""
    fl.append(f'[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,{trim}asetpts=PTS-STARTPTS,'
              f'volume={e["gain"] + g + SFX_DB}dB,adelay={int(e["t"] * 1000)}:all=1[s{n}]')
fl.append("[vo]" + "".join(f"[s{n}]" for n in range(1, len(ev) + 1)) +
          f"amix=inputs={len(ev) + 1}:normalize=0,apad,atrim=0:{DUR},"
          "aresample=48000[out]")
pre = P / "assets/music/premix.wav"
cmd += ["-filter_complex", ";".join(fl), "-map", "[out]", "-c:a", "pcm_s24le", str(pre)]
subprocess.run(cmd, check=True)
# two-pass loudnorm so the file really lands on -14 LUFS / -1 dBTP (NOVO preview: no voice to normalise against,
# so the SFX keep the level they will have under the voice instead of being pushed up to -14 LUFS)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(pre), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                    "-f", "null", "-"], capture_output=True, text=True).stderr
m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
      f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
if NOVO:
    ln = "volume=2dB"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(pre), "-af", ln + ",alimiter=limit=0.8:level=false,aresample=48000",
                "-c:a", "aac", "-b:a", "192k", str(P / "assets/music/mix.m4a")], check=True)
pre.unlink()
print(len(ev), "sfx -> assets/music/mix.m4a")
