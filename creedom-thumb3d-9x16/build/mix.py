"""Music bed + 8-bit drum layer (on the beat grid) + Epidemic 8-bit SFX from plan/sfx_events.json -> assets/music/mix.m4a."""
import json, pathlib, subprocess
P = pathlib.Path(__file__).resolve().parent.parent
ev = json.loads((P / "plan/sfx_events.json").read_text())
cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(P / "assets/music/bgm.m4a"), "-i", str(P / "assets/music/drums.wav")]
fl = []
for n, e in enumerate(ev, start=2):
    cmd += ["-i", str(P / "assets/sfx" / f'{e["kind"]}.mp3')]
    fl.append(f'[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={e["gain"]}dB,adelay={int(e["t"] * 1000)}:all=1[s{n}]')
fl.append("[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-3dB[m0]")
fl.append("[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-7dB[dr]")
fl.append("".join(f"[s{n}]" for n in range(2, len(ev) + 2)) + f"[m0][dr]amix=inputs={len(ev) + 2}:normalize=0,atrim=duration=29.3,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]")
cmd += ["-filter_complex", ";".join(fl), "-map", "[out]", "-c:a", "aac", "-b:a", "256k", str(P / "assets/music/mix.m4a")]
subprocess.run(cmd, check=True)
print(len(ev), "sfx -> assets/music/mix.m4a")
