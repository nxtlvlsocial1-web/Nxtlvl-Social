"""Builds assets/audio/mix.wav (34 s): voice.wav (build/voice.py) + music bed + CC0 sound effects.
Music: "Cinematic Story Intro" by tyops, CC BY 4.0, https://freesound.org/people/tyops/sounds/456270 (credit in post).
Its big hit (53.023 s in the track) lands on "उड़ान" at 14.89 s, so the bed starts at 38.133 s; its swell
(50.5-53 s) builds under "ब्राइट बिगिनिंग्स लेकर आया है". Ducked under the voice.   python3 build/mix_audio.py"""
import os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda p: os.path.join(ROOT, "assets/audio", p)
TOTAL, OFF = 34.0, 38.133
# (file, start_s, gain_dB): placed so each sound's peak lands on its picture event
SFX = [("sfx/pop.mp3", 0.47, -13), ("sfx/pop.mp3", 1.25, -13), ("sfx/pop.mp3", 2.05, -13),
       ("sfx/whoosh.mp3", 3.55, -17),
       ("sfx/thud.mp3", 5.30, -6), ("sfx/thud.mp3", 6.69, -6), ("sfx/thud.mp3", 7.72, -5),
       ("sfx/pop.mp3", 9.35, -16), ("sfx/thud.mp3", 9.95, -19),
       ("sfx/riserhit.mp3", 14.29, -8), ("sfx/glimmer.mp3", 14.95, -2),
       ("sfx/whoosh.mp3", 17.55, -18), ("sfx/whoosh.mp3", 18.55, -19), ("sfx/whoosh.mp3", 19.40, -19),
       ("sfx/whoosh.mp3", 20.65, -17),
       ("sfx/whoosh.mp3", 27.85, -12), ("sfx/glimmer.mp3", 28.30, -4), ("sfx/whoosh.mp3", 29.15, -15),
       ("sfx/glimmer.mp3", 30.75, -6)]
inputs = ["-i", A("voice.wav"), "-i", A("music_src.mp3")]
for f, _, _ in SFX:
    inputs += ["-i", A(f)]
fc = [
    f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I=-16:TP=-2:LRA=9,apad=whole_dur={TOTAL},asplit=2[vo][sc]",
    f"[1:a]atrim={OFF}:{OFF + TOTAL + 0.5},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.25,volume=-15dB[mb]",
    "[mb][sc]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=350:makeup=1[md]",
]
sl = []
for k, (f, t, g) in enumerate(SFX):
    fc.append(f"[{k+2}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={int(t*1000)}:all=1[x{k}]")
    sl.append(f"[x{k}]")
fc.append("".join(sl) + f"amix=inputs={len(SFX)}:normalize=0[fx]")
fc.append(f"[vo][md][fx]amix=inputs=3:normalize=0,atrim=0:{TOTAL},afade=t=out:st={TOTAL-1.2}:d=1.2,"
          "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", A("mix.wav")], check=True)
print(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", A("mix.wav")]).decode().strip())
