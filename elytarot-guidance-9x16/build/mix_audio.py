"""Builds assets/audio/mix.wav (30.5 s): voice.wav + music + CC0 sound effects (credits: plan/credits.md).
Music: "Emotional Spiritual Soundtrack - Respect" by MusicByMisterbates, CC0. Its first big hit (30.0 s in the track)
lands on "Ask Ely Tarot" (6.45 s), so the bed starts at 23.55 s; the full groove enters at 36.0 s (= 12.45 s,
"spiritual practices"). Ducked under the voice.   python3 build/mix_audio.py"""
import os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda p: os.path.join(ROOT, "assets/audio", p)
TOTAL, OFF = 30.5, 23.55
SFX = [("sfx/whoosh.mp3", -0.3, -19),
       ("sfx/riserhit.mp3", 5.85, -9), ("sfx/glimmer.mp3", 6.50, -3),
       ("sfx/bell_long.mp3", 10.25, -21), ("sfx/sparkle.mp3", 11.15, -23), ("sfx/bell_long.mp3", 12.25, -22),
       ("sfx/glimmer.mp3", 16.85, -7), ("sfx/whoosh.mp3", 19.15, -17),
       ("sfx/sparkle.mp3", 21.05, -19), ("sfx/glimmer.mp3", 25.75, -6)]
ins = ["-i", A("voice.wav"), "-i", A("music_spiritual.mp3")]
for f, _, _ in SFX: ins += ["-i", A(f)]
fc = [f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I=-16:TP=-2:LRA=9,apad=whole_dur={TOTAL},asplit=2[vo][sc]",
      f"[1:a]atrim={OFF}:{OFF + TOTAL + 0.5},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.4,volume=-11dB[mb]",
      "[mb][sc]sidechaincompress=threshold=0.05:ratio=3.5:attack=25:release=380:makeup=1[md]"]
sl = []
for k, (f, t, g) in enumerate(SFX):
    pre = f"atrim={-t}," if t < 0 else ""
    fc.append(f"[{k+2}:a]{pre}aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={int(max(t,0)*1000)}:all=1[x{k}]"); sl.append(f"[x{k}]")
fc.append("".join(sl) + f"amix=inputs={len(SFX)}:normalize=0[fx]")
fc.append(f"[vo][md][fx]amix=inputs=3:normalize=0,atrim=0:{TOTAL},afade=t=out:st={TOTAL-1.3}:d=1.3,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", A("mix.wav")], check=True)
print(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", A("mix.wav")]).decode().strip())
