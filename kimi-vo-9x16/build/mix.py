"""Mix: the aligned voice (assets/audio/vo.wav) on top of the reel's own soundtrack (src/kimi.mp4), which is lowered 7 dB
and sidechain-ducked under the voice; two-pass loudnorm to -14 LUFS, -1.5 dBTP; the picture is copied untouched.
python3 build/mix.py   -> renders/kimi_colibri_reels_9x16_vo.mp4
"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, VO = os.path.join(ROOT, "src", "kimi.mp4"), os.path.join(ROOT, "assets", "audio", "vo.wav")
OUT = os.path.join(ROOT, "renders", "kimi_colibri_reels_9x16_vo.mp4"); MIX = os.path.join(ROOT, "cache", "mix.wav")
fc = ("[0:a]aresample=48000,aformat=channel_layouts=stereo,volume=-7dB[bed];"
      "[1:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[vo][sc];"
      "[bed][sc]sidechaincompress=threshold=0.04:ratio=4:attack=12:release=280:makeup=1[duck];"
      "[duck][vo]amix=inputs=2:normalize=0:duration=first[m]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-i", VO, "-filter_complex", fc, "-map", "[m]", "-c:a", "pcm_f32le", MIX], check=True)
r = subprocess.run(["ffmpeg", "-i", MIX, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
m = json.loads(re.findall(r"\{[^{}]*\}", r.stderr)[-1])
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
      f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-i", MIX, "-map", "0:v", "-c:v", "copy", "-map", "1:a", "-af", ln, "-ar", "48000",
                "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", OUT], check=True)
print("wrote", OUT)
