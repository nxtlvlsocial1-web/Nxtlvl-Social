"""Sound for the ActEast explainer: the owner's own mic track (from the talking clip) plus sound effects only, no music.
Every effect is a CC0 file from Openverse (sfx/lib, credits in plan/sfx_credits.txt) placed on a visible event
(plan/sfx_events.json, written by build/generate.py).

Voice: high-pass, light broadband noise reduction, gentle compression. Effects sit under the voice: short accents are
levelled by peak, the ambience under the map and footage shots by RMS with slow fades. Master -14 LUFS, -1.5 dBTP
(two-pass loudnorm). The picture is copied, not re-encoded.
/root/tts/.venv/bin/python build/mix.py renders/master_final.mp4 renders/OUT.mp4
"""
import json
import os
import re
import subprocess
import sys

import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
LIB = os.path.join(ROOT, "sfx", "lib")
WORK = os.path.join(ROOT, "cache", "mix")
# kind: (files rotated in turn, peak dBFS for accents / RMS dBFS for ambience, max length s)
KINDS = {
    "tick": (["tick_a", "tick_b"], -26, .35), "line": (["line_a"], -26, 1.0),
    "swish": (["swish_a", "swish_b", "swish_c"], -21, .9), "swish_soft": (["swish_b", "swish_c"], -25, .8),
    "trans": (["trans_a"], -20, 1.4), "trans_back": (["trans_b"], -21, 1.0),
    "boom": (["boom"], -17, 2.4), "boom_soft": (["boom"], -22, 2.0), "horn": (["horn"], -25, 4.5),
    "amb_wind": (["amb_wind"], -36, None), "amb_rain": (["amb_rain"], -37, None), "amb_flood": (["amb_flood"], -38, None),
    "amb_boat": (["amb_boat"], -36, None), "amb_sea": (["amb_sea"], -34, None),
}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-2000:])
    return r


def decode(path):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).reshape(-1, 2).copy()


def trim_silence(x, thr=10 ** (-50 / 20)):
    idx = np.where(np.abs(x).max(1) > thr)[0]
    return x[idx[0]:] if len(idx) else x


def main(video, out):
    os.makedirs(WORK, exist_ok=True)
    dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video]).stdout)
    n = int(dur * SR) + SR
    fx = np.zeros((n, 2), np.float32)
    turn, cache = {}, {}
    for e in json.load(open(os.path.join(ROOT, "plan", "sfx_events.json"))):
        files, lvl, md = KINDS[e["kind"]]
        k = turn.get(e["kind"], 0)
        turn[e["kind"]] = k + 1
        name = files[k % len(files)]
        if name not in cache:
            cache[name] = trim_silence(decode(os.path.join(LIB, name + ".mp3")))
        x = cache[name].copy()
        a = max(0, int(e["t"] * SR))
        if "end" in e:                                       # ambience: loop to length, level by RMS, slow fades
            L = int((e["end"] - e["t"]) * SR)
            x = np.tile(x, (L // len(x) + 1, 1))[:L]
            x *= 10 ** (lvl / 20) / (np.sqrt((x ** 2).mean()) + 1e-9)
            f = min(int(.7 * SR), L // 3)
            ramp = np.linspace(0, 1, f, dtype=np.float32)[:, None]
            x[:f] *= ramp
            x[-f:] *= ramp[::-1]
        else:                                                # accent: cut to length, level by peak, short tail fade
            x = x[:int(md * SR)]
            x *= 10 ** (lvl / 20) / (np.abs(x).max() + 1e-9)
            f = min(int(.08 * SR), len(x) // 3)
            x[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]
        b = min(n, a + len(x))
        fx[a:b] += x[:b - a]
    sf.write(os.path.join(WORK, "fx.wav"), fx, SR, subtype="FLOAT")
    # voice: the talking clip's own audio, cleaned
    voice = os.path.join(WORK, "voice.wav")
    run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(ROOT, "assets", "video", "speaker.mp4"), "-vn", "-af",
         "highpass=f=80,afftdn=nf=-30:nr=10,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=180:makeup=3,aresample=48000",
         "-ac", "2", voice])
    mixf = os.path.join(WORK, "mix.wav")
    run(["ffmpeg", "-y", "-v", "error", "-i", voice, "-i", os.path.join(WORK, "fx.wav"), "-filter_complex",
         f"[0:a][1:a]amix=inputs=2:normalize=0:duration=first,atrim=0:{dur:.3f}[m]", "-map", "[m]", "-c:a", "pcm_f32le", mixf])
    r = run(["ffmpeg", "-i", mixf, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
    m = json.loads(re.findall(r"\{[^{}]*\}", r.stderr)[-1])
    run(["ffmpeg", "-y", "-v", "error", "-i", video, "-i", mixf, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af",
         f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
         f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000",
         "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", out])
    print(f"wrote {out} ({sum(turn.values())} cues, {len(turn)} sound kinds, voice from the talking clip's mic, no music)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
