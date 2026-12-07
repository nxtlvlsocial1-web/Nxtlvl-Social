"""Sound bed for the edit (no music; the owner adds "Give Me Some Sunshine" in Instagram):
her tight-cut voice cleaned (80 Hz high-pass, light de-noise, gentle compression) to -16 LUFS, with the 3 Idiots clip's
own audio (levelled to -16 LUFS) inserted after L1, then silence for the end hold. Writes assets/audio/voice_clean.wav
and plan/edit.json (film insert time and length, total duration).  python3 build/voice.py
"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda *p: os.path.join(ROOT, *p)
T = json.load(open(A("plan", "words_tight.json")))
INS = round(T["lines"]["L1"][1] + .03, 3)      # just after "Watch this."
FILM = 10.6                                    # 3 Idiots, 19.0-29.6 s of reference/upload_clip.mp4
HOLD = 2.0                                     # warm hold at the end (room for the song to swell)
VDUR = T["dur"]
CH = "highpass=f=80,afftdn=nf=-28,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,loudnorm=I=-16:TP=-2:LRA=9,aresample=48000"
def run(*c): subprocess.run(c, check=True)
run("ffmpeg", "-v", "error", "-y", "-i", A("assets", "video", "tight.mp4"), "-vn", "-af", CH, "-ac", "2", A("cache", "voice_c.wav"))
# owner (2026-12-07): no background music under the film clip. Its dialogue stem (Demucs htdemucs, two stems, run on
# 18.5-30.1 s of the clip into cache/stems/htdemucs/film_src/vocals.wav) is used when present: the film's music and rain
# drop from about -36 dB to about -82 dB between the lines, the dialogue is untouched.
STEM = A("cache", "stems", "htdemucs", "film_src", "vocals.wav")
FILM_SRC = (["-ss", "0.5", "-t", str(FILM), "-i", STEM] if os.path.exists(STEM)
            else ["-ss", "19.0", "-t", str(FILM), "-i", A("reference", "upload_clip.mp4")])
run("ffmpeg", "-v", "error", "-y", *FILM_SRC, "-vn",
    "-af", "loudnorm=I=-16:TP=-2:LRA=9,aresample=48000,afade=t=in:d=0.05,afade=t=out:st=%.2f:d=0.15" % (FILM - .15), "-ac", "2", A("cache", "film_a.wav"))
dur = round(VDUR + FILM + HOLD, 3)
run("ffmpeg", "-v", "error", "-y", "-i", A("cache", "voice_c.wav"), "-i", A("cache", "film_a.wav"), "-filter_complex",
    f"[0:a]atrim=0:{INS},asetpts=PTS-STARTPTS[a];[0:a]atrim={INS},asetpts=PTS-STARTPTS,adelay={int((INS + FILM) * 1000)}|{int((INS + FILM) * 1000)}[c];"
    f"[1:a]adelay={int(INS * 1000)}|{int(INS * 1000)}[b];[a][b][c]amix=inputs=3:normalize=0:duration=longest,apad=whole_dur={dur},atrim=0:{dur}[o]",
    "-map", "[o]", "-c:a", "pcm_s16le", "-ar", "48000", A("assets", "audio", "voice_clean.wav"))
json.dump({"ins": INS, "film": FILM, "hold": HOLD, "vdur": VDUR, "dur": dur}, open(A("plan", "edit.json"), "w"), indent=1)
print(f"insert at {INS} s, film {FILM} s, total {dur} s")
