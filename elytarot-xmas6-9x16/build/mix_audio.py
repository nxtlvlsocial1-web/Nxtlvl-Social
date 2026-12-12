"""Builds assets/audio/mix_<ep>.wav (30 s): ElevenLabs "Sarah" voiceover + music ducked under it + CC0 sound effects.
Music and effect times come from build/out/<ep>.audio.json (written by build/make.py from the voice timings).
Credits: plan/credits.md.   python3 build/mix_audio.py ep1 [ep2 ...]"""
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda p: os.path.join(ROOT, "assets/audio", p)

for ep in sys.argv[1:]:
    cfg = json.load(open(os.path.join(ROOT, "build/out", f"{ep}.audio.json")))
    TOTAL, OFF = cfg["total"], cfg["vo_off"]
    mfile, moff, mdb = cfg["music"]
    sfx = cfg["sfx"]
    ins = ["-i", A(f"vo/{ep}.mp3"), "-i", A(mfile)]
    for f, _, _ in sfx:
        ins += ["-i", A(f"sfx/{f}.mp3")]
    fc = [f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I=-16:TP=-2:LRA=9,adelay={int(OFF*1000)}:all=1,apad=whole_dur={TOTAL},atrim=0:{TOTAL},asplit=2[vo][sc]",
          f"[1:a]atrim={moff}:{moff + TOTAL + 0.5},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.4,volume={mdb}dB,apad=whole_dur={TOTAL}[mb]",
          "[mb][sc]sidechaincompress=threshold=0.05:ratio=3.5:attack=25:release=380:makeup=1[md]"]
    sl = []
    for k, (f, t, g) in enumerate(sfx):
        fc.append(f"[{k+2}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={int(max(0, t)*1000)}:all=1[x{k}]"); sl.append(f"[x{k}]")
    fc.append("".join(sl) + f"amix=inputs={len(sfx)}:normalize=0[fx]")
    fc.append(f"[vo][md][fx]amix=inputs=3:normalize=0,atrim=0:{TOTAL},afade=t=out:st={TOTAL-1.5}:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,apad=whole_dur={TOTAL},atrim=0:{TOTAL}[out]")
    outp = A(f"mix_{ep}.wav")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", outp], check=True)
    print(outp, subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", outp]).decode().strip())
