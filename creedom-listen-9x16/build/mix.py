"""LISTEN reel mix: the voice on top exactly as generated, no music, Epidemic SFX (downloaded fresh for this video) from
plan/sfx_events.json. Every effect is first levelled to the same quiet loudness (SFX_DB, RMS peak), then nudged by its cue.
Output -14 LUFS, about -1.5 dBTP -> assets/music/mix.m4a."""
import json, os, pathlib, subprocess
import numpy as np
P = pathlib.Path(__file__).resolve().parent.parent
DUR = round(json.loads((P / "plan/heard.json").read_text())[-1]["e"] + 1.45, 2); SFX_DB = float(os.environ.get("SFX_DB", "-29"))
SRC = {"air": (1.95, .75), "swell": (1.16, .95), "ff": (.15, 1.3), "shimmer": (.62, 1.9), "glint": (.08, 1.1), "boom": (0, 1.6), "pop": (0, .4), "tap": (0, .2), "snip": (.2, .4), "drop": (0, .5), "buzz": (.34, .42), "ring": (.17, .85), "connect": (.05, .9)}
def level(f, ss, ln):
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(ln), "-i", str(P / f"assets/sfx/{f}.mp3"), "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    return 20 * np.log10(np.sqrt(np.convolve(a ** 2, np.ones(400) / 400, "same")).max() + 1e-9)
norm = {k: SFX_DB - level(k, *v) for k, v in SRC.items()}; ev = json.loads((P / "plan/sfx_events.json").read_text())
cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(P / "assets/vo/listen_vo.wav")]; fl = ["[0:a]aformat=sample_rates=48000:channel_layouts=stereo[vo]"]
for n, e in enumerate(ev, 1):
    ss, ln = SRC[e["kind"]]; cmd += ["-i", str(P / f"assets/sfx/{e['kind']}.mp3")]
    fl.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim={ss}:{ss + ln},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={ln - .08:.2f}:d=0.08,volume={norm[e['kind']] + .4 * e['gain']:.1f}dB,adelay={int(e['t'] * 1000)}:all=1[s{n}]")
fl.append("[vo]" + "".join(f"[s{n}]" for n in range(1, len(ev) + 1)) + f"amix=inputs={len(ev) + 1}:normalize=0,apad,atrim=0:{DUR}[out]")
(P / "assets/music").mkdir(exist_ok=True); pre = P / "assets/music/premix.wav"
subprocess.run(cmd + ["-filter_complex", ";".join(fl), "-map", "[out]", "-c:a", "pcm_s24le", str(pre)], check=True)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(pre), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
ln = f"loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(pre), "-af", ln + ",alimiter=limit=0.7:level=false,aresample=48000", "-c:a", "aac", "-b:a", "192k", str(P / "assets/music/mix.m4a")], check=True); pre.unlink()
print(len(ev), "sfx ->", DUR, "s", {k: round(v, 1) for k, v in norm.items()})
