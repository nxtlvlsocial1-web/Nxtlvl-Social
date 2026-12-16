"""Builds assets/audio/mix_<ep>.wav (30 s): ElevenLabs "Lily" voiceover (with the pauses build/make.py adds before reveals)
+ music ducked under it + CC0 sound effects. Times come from build/out/<ep>.audio.json (written by build/make.py).
Credits: plan/credits.md.   python3 build/mix_audio.py ny1 [ny2 ...]"""
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda p: os.path.join(ROOT, "assets/audio", p)

for ep in sys.argv[1:]:
    cfg = json.load(open(os.path.join(ROOT, "build/out", f"{ep}.audio.json")))
    TOTAL, LEAD, CUTS = cfg["total"], cfg["lead"], cfg["cuts"]
    mfile, moff, mdb = cfg["music"]
    sfx = cfg["sfx"]
    ins = ["-i", A(f"vo/{ep}.mp3"), "-i", A(mfile)]
    for f, _, _ in sfx:
        ins += ["-i", A(f"sfx/{f}.mp3")]
    # voiceover: split at the cut points and put silence in between
    pts = [0.0] + [c for c, _ in CUTS] + [999.0]
    n = len(pts) - 1
    fc = [f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I=-16:TP=-2:LRA=9,aresample=48000,asetpts=N/SR/TB,asplit={n}" + "".join(f"[v{k}]" for k in range(n))]
    fc.append(f"aevalsrc=0|0:d={max(LEAD, 0.01)}:s=48000:c=stereo[lead]")
    seq = ["[lead]"]
    for k in range(n):
        fc.append(f"[v{k}]atrim={pts[k]:.3f}:{pts[k + 1]:.3f},asetpts=PTS-STARTPTS[s{k}]"); seq.append(f"[s{k}]")
        if k < len(CUTS):
            fc.append(f"aevalsrc=0|0:d={CUTS[k][1]}:s=48000:c=stereo[z{k}]"); seq.append(f"[z{k}]")
    fc.append("".join(seq) + f"concat=n={len(seq)}:v=0:a=1,apad=whole_dur={TOTAL},atrim=0:{TOTAL},asplit=2[vo][sc]")
    fc += [f"[1:a]atrim={moff}:{moff + TOTAL + 0.5},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.4,volume={mdb}dB,apad=whole_dur={TOTAL}[mb]",
           "[mb][sc]sidechaincompress=threshold=0.05:ratio=3.5:attack=25:release=380:makeup=1[md]"]
    sl = []
    for k, (f, t, g) in enumerate(sfx):
        fc.append(f"[{k+2}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={int(max(0, t)*1000)}:all=1[x{k}]"); sl.append(f"[x{k}]")
    fc.append("".join(sl) + f"amix=inputs={len(sfx)}:normalize=0[fx]")
    fc.append(f"[vo][md][fx]amix=inputs=3:normalize=0,atrim=0:{TOTAL},afade=t=out:st={TOTAL-1.5}:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,asetpts=N/SR/TB,apad[out]")
    outp = A(f"mix_{ep}.wav")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", "-t", str(TOTAL), outp], check=True)
    print(outp, subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", outp]).decode().strip())
