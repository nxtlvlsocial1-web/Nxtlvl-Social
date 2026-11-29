"""Short reel voice: client-supplied ElevenLabs read (Bunty, assets/audio/vo/bunty_raw.mp3, 28.8 s) with 0.6 s of
silence added in the pause before "उड़ान" (cut at 14.10 s); times after that move by +0.6 s.
Writes assets/audio/voice.wav (34 s).   python3 build/voice.py"""
import os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, OUT = os.path.join(ROOT, "assets/audio/vo/bunty_raw.mp3"), os.path.join(ROOT, "assets/audio/voice.wav")
CUT, GAP, TOTAL = 14.10, 0.60, 34.0
fc = (f"[0:a]aresample=48000,aformat=channel_layouts=mono,asplit=2[a][b];"
      f"[a]atrim=0:{CUT},asetpts=PTS-STARTPTS[p1];[b]atrim={CUT},asetpts=PTS-STARTPTS,adelay={int(GAP*1000)}[p2];"
      f"[p1][p2]concat=n=2:v=0:a=1,apad=whole_dur={TOTAL},atrim=0:{TOTAL}[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", fc, "-map", "[o]", OUT], check=True)
