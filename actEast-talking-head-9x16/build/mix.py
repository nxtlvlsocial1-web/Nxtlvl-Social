"""Sound for the ActEast talking-head recut: the owner's own mic track (from the talking-head clip; the animated video's
song and sound effects are not used at all) plus new CC0 sound effects from Openverse (sfx/lib, credits in
plan/sfx_credits.txt), each on a visible event (plan/sfx_events.json from build/generate.py).

Voice: high-pass, light broadband noise reduction, gentle compression. Effects sit well under the voice: short accents
peak low, ambience under the 3D shots is quiet room tone for the picture, faded with the layout move. Master -14 LUFS,
-1.5 dBTP (two-pass loudnorm).
/root/tts/.venv/bin/python build/mix.py renders/master.mp4 renders/OUT.mp4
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
    "tick": (["tick_a", "tick_b"], -26, .35), "swish": (["swish_a", "swish_b", "swish_c"], -24, .9),
    "swish_soft": (["swish_b", "swish_c"], -29, .8), "line": (["line_a"], -28, 1.0),
    "boom": (["boom"], -19, 2.4), "boom_soft": (["boom"], -24, 2.0),
    "trans": (["trans_a"], -24, 1.4), "trans_back": (["trans_b"], -25, 1.0),
    # v2 transitions between the owner and the animation, one sound per move
    "whip": (["swish_a", "swish_c"], -21, .7), "zoom": (["trans_b"], -22, .9), "slide": (["swish_b"], -22, .8), "horn": (["horn"], -27, 4.5),
    "amb_wind": (["amb_wind"], -38, None), "amb_rain": (["amb_rain"], -39, None), "amb_flood": (["amb_flood"], -40, None),
    "amb_boat": (["amb_boat"], -38, None), "amb_sea": (["amb_sea"], -36, None),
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
    turn = {}
    for e in json.load(open(os.path.join(ROOT, "plan", "sfx_events.json"))):
        files, lvl, md = KINDS[e["kind"]]
        k = turn.get(e["kind"], 0)
        turn[e["kind"]] = k + 1
        x = trim_silence(decode(os.path.join(LIB, files[k % len(files)] + ".mp3")))
        a = int(e["t"] * SR)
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
    # voice: the talking-head clip's own audio, cleaned
    voice = os.path.join(WORK, "voice.wav")
    run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(ROOT, "footage", "src", "talking_head.mp4"), "-vn", "-af",
         "highpass=f=80,afftdn=nf=-30:nr=10,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=180:makeup=3,aresample=48000",
         "-ac", "2", voice])
    mixf = os.path.join(WORK, "mix.wav")
    run(["ffmpeg", "-y", "-v", "error", "-i", voice, "-i", os.path.join(WORK, "fx.wav"), "-filter_complex",
         f"[0:a][1:a]amix=inputs=2:normalize=0:duration=first,atrim=0:{dur:.3f}[m]", "-map", "[m]", "-c:a", "pcm_f32le", mixf])
    r = run(["ffmpeg", "-i", mixf, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
    m = json.loads(re.findall(r"\{[^{}]*\}", r.stderr)[-1])
    # v2: the animation's own captions laid over the on-camera stretches (build/captions.py)
    E = json.load(open(os.path.join(ROOT, "plan", "edit.json")))
    ins, fc, last = ["-i", video, "-i", mixf], [], "0:v"
    for k, s in enumerate(E["talking_head"]):
        v0 = 0.0 if s["a"] == 0 else s["a"] + E["td"] / 2
        bi, mi = 2 + 2 * k, 3 + 2 * k
        ins += ["-i", os.path.join(ROOT, "cache", "cap", f"band_{k}.mp4"), "-i", os.path.join(ROOT, "cache", "cap", f"mask_{k}.mp4")]
        fc.append(f"[{mi}:v]format=gray[m{k}];[{bi}:v][m{k}]alphamerge,setpts=PTS-STARTPTS+{v0:.3f}/TB[c{k}];"
                  f"[{last}][c{k}]overlay=0:{s['band_y']}:eof_action=pass[v{k}]")
        last = f"v{k}"
    crf = os.environ.get("CRF", "18")
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", "1:a",
         "-c:v", "libx264", "-crf", crf, "-preset", "medium", "-pix_fmt", "yuv420p", "-af",
         f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
         f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000",
         "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out])
    print(f"wrote {out} ({len(turn)} sound kinds, voice from the talking-head mic)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
