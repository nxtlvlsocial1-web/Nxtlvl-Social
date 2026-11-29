"""Builds assets/audio/mix.wav (27 s): voice.wav + music box carol + CC0 sound effects (credits: plan/credits.md).
Music: "Music Box We Wish You a Merry Christmas" by MaestroALF, CC0 (27.7 s, ends with the reel), ducked under the voice.
python3 build/mix_audio.py"""
import os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda p: os.path.join(ROOT, "assets/audio", p)
TOTAL = 27.0
# (file, start_s, gain_dB): placed so each sound's peak lands on its picture event
SFX = [("sfx/sleigh.mp3", 0.0, -14), ("sfx/sparkle.mp3", 0.25, -22),
       ("sfx/sleigh.mp3", 3.30, -20), ("sfx/sleigh.mp3", 3.56, -20), ("sfx/sleigh.mp3", 3.99, -19),
       ("sfx/shuffle.mp3", 4.55, -15),
       ("sfx/flip.mp3", 5.95, -6), ("sfx/glimmer.mp3", 6.40, -4),
       ("sfx/flip.mp3", 10.30, -6), ("sfx/glimmer.mp3", 10.75, -4),
       ("sfx/flip.mp3", 14.55, -6), ("sfx/glimmer.mp3", 15.00, -4),
       ("sfx/whoosh.mp3", 19.75, -16), ("sfx/bell_long.mp3", 20.55, -17), ("sfx/sparkle.mp3", 22.45, -20)]
ins = ["-i", A("voice.wav"), "-i", A("music_musicbox.mp3")]
for f, _, _ in SFX: ins += ["-i", A(f)]
fc = [f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I=-16:TP=-2:LRA=9,apad=whole_dur={TOTAL},asplit=2[vo][sc]",
      "[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-9dB,apad=whole_dur=28[mb]",
      "[mb][sc]sidechaincompress=threshold=0.05:ratio=3:attack=25:release=400:makeup=1[md]"]
sl = []
for k, (f, t, g) in enumerate(SFX):
    fc.append(f"[{k+2}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={int(t*1000)}:all=1[x{k}]"); sl.append(f"[x{k}]")
fc.append("".join(sl) + f"amix=inputs={len(SFX)}:normalize=0[fx]")
fc.append(f"[vo][md][fx]amix=inputs=3:normalize=0,atrim=0:{TOTAL},afade=t=out:st={TOTAL-1.0}:d=1.0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", A("mix.wav")], check=True)
print(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", A("mix.wav")]).decode().strip())
