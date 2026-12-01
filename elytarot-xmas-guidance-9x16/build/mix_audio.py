"""Builds assets/audio/mix.wav (29.5 s): voice.wav + music box + CC0 sound effects (credits: plan/credits.md).
Music: "Christmas tree music box" by shaunlolz, CC0; its wind-up ends at 6.5 s, so the bed starts there. Loudness-
normalised, then ducked under the voice.   python3 build/mix_audio.py"""
import os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda p: os.path.join(ROOT, "assets/audio", p)
TOTAL, OFF = 29.5, 6.5
SFX = [("sfx/sleigh.mp3", 0.0, -15), ("sfx/sparkle.mp3", 0.2, -24),
       ("sfx/whoosh.mp3", 6.7, -20),
       ("sfx/riserhit.mp3", 9.8, -9), ("sfx/glimmer.mp3", 10.45, -3),
       ("sfx/bell_long.mp3", 13.45, -21), ("sfx/sparkle.mp3", 14.15, -23),
       ("sfx/glimmer.mp3", 17.4, -8), ("sfx/glimmer.mp3", 19.25, -5),
       ("sfx/whoosh.mp3", 20.25, -18), ("sfx/sleigh.mp3", 20.6, -18), ("sfx/flip.mp3", 21.5, -12), ("sfx/sparkle.mp3", 22.0, -16),
       ("sfx/whoosh.mp3", 23.0, -17), ("sfx/bell_long.mp3", 23.6, -18), ("sfx/glimmer.mp3", 25.35, -6)]
ins = ["-i", A("voice.wav"), "-i", A("music_musicbox_tree.mp3")]
for f, _, _ in SFX: ins += ["-i", A(f)]
fc = [f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I=-16:TP=-2:LRA=9,apad=whole_dur={TOTAL},asplit=2[vo][sc]",
      f"[1:a]atrim={OFF}:{OFF + TOTAL + 0.5},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I=-24:TP=-3:LRA=11,afade=t=in:d=0.3[mb]",
      "[mb][sc]sidechaincompress=threshold=0.05:ratio=3:attack=25:release=400:makeup=1[md]"]
sl = []
for k, (f, t, g) in enumerate(SFX):
    fc.append(f"[{k+2}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={int(t*1000)}:all=1[x{k}]"); sl.append(f"[x{k}]")
fc.append("".join(sl) + f"amix=inputs={len(SFX)}:normalize=0[fx]")
fc.append(f"[vo][md][fx]amix=inputs=3:normalize=0,atrim=0:{TOTAL},afade=t=out:st={TOTAL-1.3}:d=1.3,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", A("mix.wav")], check=True)
print(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", A("mix.wav")]).decode().strip())
