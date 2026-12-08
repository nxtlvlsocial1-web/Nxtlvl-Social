"""Builds assets/audio/mix_full.wav (76 s) or mix_cut30.wav (28 s): ElevenLabs voiceover ("Sarah", build/voice.py) + music + CC0 sound effects.
Music: "Emotional Spiritual Soundtrack - Respect" by MusicByMisterbates, CC0, ducked under the voice (credits: plan/credits.md).
The 30 s cut places each spoken phrase on its own beat (VO_SEGS: source start, source end, timeline start).
python3 build/mix_audio.py full|cut30"""
import os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda p: os.path.join(ROOT, "assets/audio", p)
ver = sys.argv[1] if len(sys.argv) > 1 else "full"
if ver == "full":
    TOTAL, VO, OFF = 76.0, "vo/vo_full.mp3", 0.0
    VO_SEGS = [(0, 74.0, 0.0)]
    SFX = [("sfx/whoosh.mp3", 4.2, -18), ("sfx/whoosh.mp3", 8.05, -20), ("sfx/singing_bowl.mp3", 10.9, -10),
           ("sfx/riserhit.mp3", 13.7, -16), ("sfx/glimmer.mp3", 16.85, -8), ("sfx/sparkle.mp3", 19.4, -18),
           ("sfx/whoosh.mp3", 20.15, -16), ("sfx/whoosh.mp3", 24.95, -16), ("sfx/bell_long.mp3", 25.1, -22),
           ("sfx/flip.mp3", 29.25, -8), ("sfx/glimmer.mp3", 29.45, -10), ("sfx/flip.mp3", 30.05, -8), ("sfx/glimmer.mp3", 30.25, -10),
           ("sfx/flip.mp3", 31.48, -8), ("sfx/glimmer.mp3", 31.68, -10), ("sfx/flip.mp3", 32.44, -8), ("sfx/glimmer.mp3", 32.64, -10),
           ("sfx/flip.mp3", 34.32, -8), ("sfx/flip.mp3", 35.88, -8), ("sfx/flip.mp3", 37.37, -8), ("sfx/sparkle.mp3", 39.7, -18),
           ("sfx/whoosh.mp3", 43.5, -14), ("sfx/riserhit.mp3", 45.95, -16), ("sfx/glimmer.mp3", 48.45, -6), ("sfx/whoosh.mp3", 49.6, -15),
           ("sfx/shuffle.mp3", 51.87, -16), ("sfx/flip.mp3", 54.24, -10), ("sfx/flip.mp3", 56.18, -6), ("sfx/glimmer.mp3", 56.43, -6),
           ("sfx/whoosh.mp3", 59.15, -15), ("sfx/sparkle.mp3", 61.7, -18), ("sfx/whoosh.mp3", 64.35, -18),
           ("sfx/singing_bowl.mp3", 69.65, -12), ("sfx/bell_long.mp3", 69.85, -20)]
else:
    TOTAL, VO, OFF = 28.0, "vo/vo_cut30.mp3", 20.0
    VO_SEGS = [(0.0, 1.9, 0.25), (1.9, 3.25, 2.45), (3.25, 5.8, 4.4), (5.8, 7.65, 7.4), (7.65, 10.5, 9.4),
               (10.5, 12.35, 12.9), (12.35, 14.6, 15.0), (14.6, 16.95, 17.7), (16.95, 21.0, 20.6)]
    SFX = [("sfx/whoosh.mp3", 2.4, -18), ("sfx/riserhit.mp3", 2.6, -16), ("sfx/glimmer.mp3", 4.6, -8), ("sfx/sparkle.mp3", 6.1, -18),
           ("sfx/whoosh.mp3", 7.3, -16), ("sfx/flip.mp3", 9.46, -8), ("sfx/glimmer.mp3", 9.66, -10), ("sfx/flip.mp3", 10.13, -8),
           ("sfx/glimmer.mp3", 10.33, -10), ("sfx/flip.mp3", 11.01, -8), ("sfx/glimmer.mp3", 11.21, -10), ("sfx/whoosh.mp3", 12.55, -15),
           ("sfx/shuffle.mp3", 13.85, -16), ("sfx/flip.mp3", 16.72, -10), ("sfx/flip.mp3", 17.9, -6), ("sfx/glimmer.mp3", 18.15, -6),
           ("sfx/singing_bowl.mp3", 20.4, -12), ("sfx/bell_long.mp3", 20.6, -20)]
ins = ["-i", A(VO), "-i", A("music_spiritual.mp3")]
for f, _, _ in SFX: ins += ["-i", A(f)]
n = len(VO_SEGS)
fc = [f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I=-16:TP=-2:LRA=9,asplit={n}" + "".join(f"[s{i}]" for i in range(n))]
for i, (a, b, t) in enumerate(VO_SEGS):
    fc.append(f"[s{i}]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={max(0, b - a - 0.04):.3f}:d=0.04,adelay={int(t*1000)}:all=1[g{i}]")
fc.append("".join(f"[g{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,apad=whole_dur={TOTAL},atrim=0:{TOTAL},asplit=2[vo][sc]")
fc += [f"[1:a]atrim={OFF}:{OFF + TOTAL + 0.5},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.6,volume=-11dB[mb]",
       "[mb][sc]sidechaincompress=threshold=0.05:ratio=3.5:attack=25:release=380:makeup=1[md]"]
sl = []
for k, (f, t, g) in enumerate(SFX):
    fc.append(f"[{k+2}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={int(t*1000)}:all=1[x{k}]"); sl.append(f"[x{k}]")
fc.append("".join(sl) + f"amix=inputs={len(SFX)}:normalize=0[fx]")
fc.append(f"[vo][md][fx]amix=inputs=3:normalize=0,atrim=0:{TOTAL},afade=t=out:st={TOTAL-1.6}:d=1.6,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]")
outp = A(f"mix_{ver}.wav")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", outp], check=True)
print(outp, subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", outp]).decode().strip())
