"""Builds assets/audio/mix.wav (28.5 s): voice.wav + music + CC0 sound effects (credits: plan/credits.md).
Music: "Mystical Music" by rhinctus, CC0, ducked under the voice.   python3 build/mix_audio.py"""
import os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda p: os.path.join(ROOT, "assets/audio", p)
TOTAL, OFF = 28.5, 1.0
SFX = [("sfx/sleigh.mp3", 0.0, -17), ("sfx/sparkle.mp3", 0.25, -22),
       ("sfx/sleigh.mp3", 3.69, -21), ("sfx/sleigh.mp3", 3.95, -21), ("sfx/sleigh.mp3", 4.38, -20),
       ("sfx/shuffle.mp3", 4.95, -15),
       ("sfx/flip.mp3", 6.35, -6), ("sfx/glimmer.mp3", 6.80, -4),
       ("sfx/flip.mp3", 10.95, -6), ("sfx/glimmer.mp3", 11.40, -4),
       ("sfx/flip.mp3", 15.85, -6), ("sfx/glimmer.mp3", 16.30, -4),
       ("sfx/whoosh.mp3", 20.85, -16), ("sfx/bell_long.mp3", 21.65, -17), ("sfx/sparkle.mp3", 23.60, -20)]
ins = ["-i", A("voice.wav"), "-i", A("music_mystical.mp3")]
for f, _, _ in SFX: ins += ["-i", A(f)]
fc = [f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I=-16:TP=-2:LRA=9,apad=whole_dur={TOTAL},asplit=2[vo][sc]",
      f"[1:a]atrim={OFF}:{OFF + TOTAL + 0.5},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.4,volume=-12dB[mb]",
      "[mb][sc]sidechaincompress=threshold=0.05:ratio=3.5:attack=25:release=380:makeup=1[md]"]
sl = []
for k, (f, t, g) in enumerate(SFX):
    fc.append(f"[{k+2}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={int(t*1000)}:all=1[x{k}]"); sl.append(f"[x{k}]")
fc.append("".join(sl) + f"amix=inputs={len(SFX)}:normalize=0[fx]")
fc.append(f"[vo][md][fx]amix=inputs=3:normalize=0,atrim=0:{TOTAL},afade=t=out:st={TOTAL-1.3}:d=1.3,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", A("mix.wav")], check=True)
print(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", A("mix.wav")]).decode().strip())
