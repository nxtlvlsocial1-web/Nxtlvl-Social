"""Sound for the ActEast explainer: the owner's own mic track (from the talking clip) plus sound effects only. No music,
and nothing that sounds like it: no tonal whooshes, no cinematic hits, no drone beds.

Every effect is a CC0 recording from Openverse (sfx/lib, credits in plan/sfx_credits.txt) placed on something visible
(plan/sfx_events.json, written by build/generate.py): wind, rain and thunder on the storm shots, an outboard motor and
flood water on the rescue, surf and bow wash on the ships, a pencil stroke where a line draws, a light thud where a
heading lands, a click on a label, and a short breath of air on a cut (cut from the plain wind recording).

Voice: high-pass, light broadband noise reduction, gentle compression. Effects sit under the voice: short accents are
levelled by peak, the ambience under the 3D shots by RMS (about 12 dB under the voice) with fades and a soft ceiling. Master -14 LUFS, -1.5 dBTP (two-pass loudnorm).
The picture is copied, not re-encoded.
/root/tts/.venv/bin/python build/mix.py renders/master_final.mp4 renders/OUT.mp4 [plan/sfx_events_v3.json]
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
CEIL = 10 ** (-17 / 20)                                     # soft ceiling for any one ambience layer
# accents: kind -> (files rotated in turn, peak dBFS, max length s, tail fade s)
ACC = {
    "tick": (["tick_a", "tick_b"], -28, .35, .08), "line": (["draw_a"], -27, .9, .2),
    "swish": (["air0", "air1", "air2"], -23, .62, .1), "swish_soft": (["air3", "air4"], -27, .5, .1),
    "trans": (["trans_a"], -22, 1.3, .25), "trans_back": (["trans_b"], -23, 1.0, .2),
    "boom": (["thud_b"], -19, .9, .2), "boom_soft": (["thud_a"], -24, .8, .2),
    "thunder": (["thunder_a"], -14, 4.6, 1.6), "thunder_far": (["thunder_b"], -20, 3.2, 1.4), "horn": (["horn"], -26, 4.5, .5),
}
# ambience: kind -> (file, RMS dBFS, seconds into the file to start from)
AMB = {
    "amb_wind": ("wind_b", -37, 1.0), "amb_howl": ("wind_a", -35, 4.0), "amb_rain": ("rain_heavy", -34, 1.0),
    "amb_rain_l": ("rain_heavy", -40, 9.0), "amb_flood": ("lap_a", -37, 2.0), "amb_lap": ("lap_b", -36, 11.0),
    "amb_motor": ("motor_run", -35, .5), "amb_idle": ("motor_idle", -39, 2.0), "amb_sea": ("amb_sea", -35, 0.0),
    "amb_bow": ("bow_wash", -35, 9.0),
    "amb_jet": ("jet_by", -31, 3.6), "amb_heli": ("heli", -35, 1.0),          # v3: the jet, the drill's helicopter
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


def onset(x, drop=24):
    """Start a one-shot at its attack: the first sample within `drop` dB of the peak, less 30 ms."""
    env = np.abs(x).max(1)
    i = int(np.argmax(env > env.max() * 10 ** (-drop / 20)))
    return x[max(0, i - int(.03 * SR)):]


CACHE = {}


def load(name):
    if name in CACHE:
        return CACHE[name]
    if name.startswith("air"):                               # a breath of air for a cut, from the plain wind recording
        w, k = load("wind_b"), int(name[3:])
        n, a = int(.7 * SR), int((2.2 + 3.9 * k) * SR)
        x = w[a:a + n].copy()
        hp = np.vstack([np.zeros((1, 2), np.float32), np.diff(x, axis=0)]) * 5       # lift the top: air, not rumble
        u = np.linspace(0, 1, n, dtype=np.float32)
        x = (x * .3 + hp) * (np.clip(np.sin(np.pi * u ** .7), 0, 1) ** 2.4)[:, None]
    else:
        x = trim_silence(decode(os.path.join(LIB, name + ".mp3")))
        if name.startswith(("thunder", "thud")):
            x = onset(x, 14 if name.startswith("thunder") else 24)   # the crack right on the flash, not a slow swell
    CACHE[name] = x
    return x


def main(video, out, events=None):
    os.makedirs(WORK, exist_ok=True)
    dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video]).stdout)
    n = int(dur * SR) + SR
    fx = np.zeros((n, 2), np.float32)
    turn = {}
    for e in json.load(open(events or os.path.join(ROOT, "plan", "sfx_events.json"))):
        kind, a = e["kind"], max(0, int(e["t"] * SR))
        if kind in AMB and not os.path.exists(os.path.join(LIB, AMB[kind][0] + ".mp3")):
            print(f"skipped {kind}: no {AMB[kind][0]}.mp3 in the library")
            continue
        k = turn.get(kind, 0)
        turn[kind] = k + 1
        g = 10 ** (e.get("g", 0) / 20)
        if kind in AMB:                                      # ambience: loop to length, level by RMS, fades
            name, lvl, off = AMB[kind]
            src = load(name)
            L = int((e["end"] - e["t"]) * SR)
            x = np.roll(src, -int(off * SR) % len(src), axis=0)
            x = np.tile(x, (L // len(x) + 1, 1))[:L].copy()
            x *= g * 10 ** (lvl / 20) / (np.sqrt((src ** 2).mean()) + 1e-9)
            x = np.tanh(x / CEIL) * CEIL                    # a splash or a gust never jumps out over the voice
            fi, fo = min(int(e.get("fi", .5) * SR), L // 2), min(int(e.get("fo", .6) * SR), L // 2)
            x[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)[:, None]
            x[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)[:, None]
        else:                                                # accent: cut to length, level by peak, tail fade
            files, lvl, md, tail = ACC[kind]
            x = load(files[k % len(files)])[:int(md * SR)].copy()
            x *= g * 10 ** (lvl / 20) / (np.abs(x).max() + 1e-9)
            f = min(int(tail * SR), len(x) // 2)
            x[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None] ** 2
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
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
