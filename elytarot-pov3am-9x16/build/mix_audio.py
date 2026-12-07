"""Builds assets/audio/mix.wav (22 s): voice.wav + music + CC0 sound effects (credits: plan/credits.md).
Music: "Light And Shade: Hope (Piano)" by AlesiaDavina, CC BY 4.0 (credit in post), ducked under the voice.   python3 build/mix_audio.py"""
import os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda p: os.path.join(ROOT, "assets/audio", p)
TOTAL, OFF = 22.0, 0.0
SFX = [("sfx/bell_long.mp3", 0.0, -24),
       ("sfx/whoosh.mp3", 2.6, -22),
       ("sfx/riserhit.mp3", 6.0, -12), ("sfx/glimmer.mp3", 6.65, -6),
       ("sfx/whoosh.mp3", 8.3, -20), ("sfx/glimmer.mp3", 9.35, -3), ("sfx/sparkle.mp3", 9.4, -16),
       ("sfx/whoosh.mp3", 10.0, -20), ("sfx/glimmer.mp3", 16.3, -7), ("sfx/sparkle.mp3", 18.3, -20)]
ins = ["-i", A("voice.wav"), "-i", A("music_hope_piano.mp3")]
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
