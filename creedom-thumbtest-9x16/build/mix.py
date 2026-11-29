"""Music bed + 8-bit Epidemic SFX on the same beat grid as the picture. Writes assets/music/mix.m4a."""
import json, pathlib, subprocess, sys
P = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(P / "build"))
import render as R
ev = []
for t in R.COUNT_TICKS:
    ev.append(("coin.mp3", t, -17))
for t in (R.bt(1, 2), R.bt(1, 3)):
    ev.append(("jump.mp3", t, -9))
for t in R.DROP_AT:
    ev.append(("hurt.mp3", t, -11))
ev.append(("jump.mp3", R.D[6] - 0.1, -7))
for k in range(4):
    ev.append(("coin.mp3", R.bt(6, k), -12))
ev.append(("hurt.mp3", R.bt(6, 3), -7))
ev.append(("hurt.mp3", R.D[7], -6))
ev.append(("powerup.mp3", R.D[8], -6))
prev = None
for i in range(int(R.bt(8, 2) * 100), int(R.D[11] * 100)):          # a coin each time the march clears a tile
    t = i / 100
    ms = max(0, R.beat_index(t) - (3 + 4 * 8 + 2))
    passed = max(1, min(9, (30 + ms * 29) // R.TILE_H))
    if prev is not None and passed != prev:
        ev.append(("coin.mp3", t, -10))
    prev = passed
ev.append(("complete.mp3", R.D[11], -5))
cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(P / "assets/music/bgm.m4a"), "-i", str(P / "assets/music/drums.wav")]
fl = []
for n, (f, t, g) in enumerate(ev, start=2):
    cmd += ["-i", str(P / "assets/sfx" / f)]
    fl.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={int(t * 1000)}:all=1[s{n}]")
fl.append("[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-3dB[m0]")
fl.append("[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-7dB[dr]")
fl.append("[m0][dr]amix=inputs=2:normalize=0[m]")
fl.append("".join(f"[s{n}]" for n in range(2, len(ev) + 2)) + f"amix=inputs={len(ev)}:normalize=0[fx]")
fl.append(f"[m][fx]amix=inputs=2:normalize=0,atrim=duration={R.DUR},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]")
cmd += ["-filter_complex", ";".join(fl), "-map", "[out]", "-c:a", "aac", "-b:a", "256k", str(P / "assets/music/mix.m4a")]
subprocess.run(cmd, check=True)
print(len(ev), "sfx events -> assets/music/mix.m4a")
