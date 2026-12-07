"""Builds assets/audio/mix.wav (87 s): the client's Hindi voiceover (vo/vo_raw.mp3) + music + CC0 sound effects.
Music: "Emotional Spiritual Soundtrack - Respect" by MusicByMisterbates, CC0, ducked under the voice (credits: plan/credits.md).
python3 build/mix_audio.py"""
import os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda p: os.path.join(ROOT, "assets/audio", p)
TOTAL, OFF = 87.0, 0.0
SFX = [("sfx/whoosh.mp3", 3.55, -18), ("sfx/whoosh.mp3", 7.15, -20), ("sfx/singing_bowl.mp3", 12.6, -10),
       ("sfx/riserhit.mp3", 16.0, -16), ("sfx/glimmer.mp3", 18.85, -8), ("sfx/sparkle.mp3", 20.9, -18),
       ("sfx/whoosh.mp3", 23.7, -16), ("sfx/whoosh.mp3", 29.5, -16), ("sfx/bell_long.mp3", 29.7, -22),
       ("sfx/flip.mp3", 33.5, -8), ("sfx/glimmer.mp3", 33.7, -10), ("sfx/flip.mp3", 34.8, -8), ("sfx/glimmer.mp3", 35.0, -10),
       ("sfx/flip.mp3", 36.0, -8), ("sfx/glimmer.mp3", 36.2, -10), ("sfx/flip.mp3", 37.15, -8), ("sfx/glimmer.mp3", 37.35, -10),
       ("sfx/flip.mp3", 39.62, -8), ("sfx/flip.mp3", 41.21, -8), ("sfx/flip.mp3", 42.66, -8), ("sfx/sparkle.mp3", 46.1, -18),
       ("sfx/whoosh.mp3", 49.0, -14), ("sfx/riserhit.mp3", 53.4, -16), ("sfx/glimmer.mp3", 56.15, -6), ("sfx/whoosh.mp3", 58.6, -15),
       ("sfx/shuffle.mp3", 61.1, -16), ("sfx/flip.mp3", 63.6, -10), ("sfx/flip.mp3", 65.6, -6), ("sfx/glimmer.mp3", 65.85, -6),
       ("sfx/whoosh.mp3", 69.25, -15), ("sfx/sparkle.mp3", 71.6, -18), ("sfx/whoosh.mp3", 75.05, -18),
       ("sfx/singing_bowl.mp3", 81.4, -12), ("sfx/bell_long.mp3", 81.6, -20)]
ins = ["-i", A("vo/vo_raw.mp3"), "-i", A("music_spiritual.mp3")]
for f, _, _ in SFX: ins += ["-i", A(f)]
fc = [f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I=-16:TP=-2:LRA=9,apad=whole_dur={TOTAL},asplit=2[vo][sc]",
      f"[1:a]atrim={OFF}:{OFF + TOTAL + 0.5},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.6,volume=-11dB[mb]",
      "[mb][sc]sidechaincompress=threshold=0.05:ratio=3.5:attack=25:release=380:makeup=1[md]"]
sl = []
for k, (f, t, g) in enumerate(SFX):
    fc.append(f"[{k+2}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={int(t*1000)}:all=1[x{k}]"); sl.append(f"[x{k}]")
fc.append("".join(sl) + f"amix=inputs={len(SFX)}:normalize=0[fx]")
fc.append(f"[vo][md][fx]amix=inputs=3:normalize=0,atrim=0:{TOTAL},afade=t=out:st={TOTAL-1.6}:d=1.6,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", A("mix.wav")], check=True)
print(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", A("mix.wav")]).decode().strip())
