"""Sound for one Area 51 short: the vlogger's own voice track, trimmed exactly as the picture was, plus sound effects.
No music is added.

The voice is cut to the kept ranges of plan/build.json (a few milliseconds of fade at every join, so no clicks), given a
high-pass and gentle compression and set to a fixed loudness. The effects (plan/sfx/cN.json, written by
build/generate.py) sit under it: short accents on the hook and on every cut to a 3D shot, and a quiet bed or a one-shot
that matches what the shot shows (desert wind, tyres on gravel, a hum under the saucer, radio static, a gate, a camera
shutter). Every effect is a CC0 recording found through Openverse (sfx/lib, credits in plan/sfx_credits.txt).
Accents are levelled by peak, beds by RMS, both well under the voice. Master: -14 LUFS, -1.5 dBTP (two-pass loudnorm).
The picture is copied, not re-encoded.

    /root/tts/.venv/bin/python build/mix.py c1 renders/c1_picture.mp4 renders/OUT.mp4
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
VOICE_LUFS = -17.0
# accents: kind -> (files used in turn, peak dBFS, longest s, tail fade s, lead: seconds of the sound placed before the cue)
ACC = {
    "thud": (["thud_b"], -15, .9, .2, 0), "tick": (["tick_a", "tick_b"], -25, .3, .06, 0), "hit": (["thud_a"], -16, .8, .2, 0),
    "trans": (["trans_a"], -19, 1.2, .3, "peak"), "swish": (["air0", "air1", "air2"], -19, .62, .1, .2), "swish_soft": (["air3", "air4"], -25, .5, .1, .18),
    "gate": (["gate"], -19, 2.6, .5, 0), "alarm": (["alarm"], -25, 1.7, .35, 0), "ping": (["ping"], -22, 1.2, .2, 0), "beep": (["beep"], -25, .9, .2, 0),
    "glitch": (["glitch"], -22, .7, .12, 0), "boom": (["boom"], -14, 3.4, 1.2, 0), "shutter": (["shutter"], -19, .45, .08, 0),
    "radio": (["radio"], -24, 1.3, .3, 0),
}
# beds: kind -> (file, RMS dBFS)
AMB = {"amb_wind": ("wind_b", -35), "amb_gravel": ("gravel", -31), "amb_ufo": ("ufo_hum", -33), "amb_static": ("static", -36)}
CEIL = 10 ** (-16 / 20)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-2000:])
    return r


def decode(path):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).reshape(-1, 2).copy()


def trim_silence(x, thr=10 ** (-50 / 20)):
    idx = np.where(np.abs(x).max(1) > thr)[0]
    return x[idx[0]:] if len(idx) else x


def onset(x, drop=24):
    env = np.abs(x).max(1)
    i = int(np.argmax(env > env.max() * 10 ** (-drop / 20)))
    return x[max(0, i - int(.02 * SR)):]


CACHE = {}


def load(name):
    if name in CACHE:
        return CACHE[name]
    if name.startswith("air"):                               # a breath of air for a cut, from the plain wind recording
        w, k = load("wind_b"), int(name[3:])
        n, a = int(.7 * SR), int((2.2 + 3.9 * k) * SR)
        x = w[a:a + n].copy()
        hp = np.vstack([np.zeros((1, 2), np.float32), np.diff(x, axis=0)]) * 5
        u = np.linspace(0, 1, n, dtype=np.float32)
        x = (x * .3 + hp) * (np.clip(np.sin(np.pi * u ** .7), 0, 1) ** 2.4)[:, None]
    else:
        x = trim_silence(decode(os.path.join(LIB, name + ".mp3")))
        if name.startswith(("thud", "shutter", "ping", "beep", "gate", "boom", "tick")):
            x = onset(x)
        if name == "gravel":                                 # the loudest five seconds of the pass-by
            w = int(5 * SR)
            e = np.convolve((x ** 2).mean(1), np.ones(SR // 4) / (SR // 4), mode="same")
            c = int(np.argmax(e))
            a = int(np.clip(c - w // 2, 0, max(0, len(x) - w)))
            x = x[a:a + w].copy()
    CACHE[name] = x
    return x


def lufs(path):
    r = run(["ffmpeg", "-hide_banner", "-i", path, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
    return json.loads(re.findall(r"\{[^{}]*\}", r.stderr)[-1])


def main(c, video, out):
    work = os.path.join(ROOT, "cache", "mix", c)
    os.makedirs(work, exist_ok=True)
    B = json.load(open(os.path.join(ROOT, "plan", "build.json")))["clips"][c]
    n = int(round(B["total"] * SR))
    # ---- the voice, trimmed like the picture
    src = decode(os.path.join(ROOT, "src", c + ".mp4"))
    parts, f = [], int(.008 * SR)
    for k, (a, b) in enumerate(B["keep"]):
        x = src[int(round(a * SR)):int(round(b * SR))].copy()
        want = int(round((b - a) * SR))
        if len(x) < want:
            x = np.vstack([x, np.zeros((want - len(x), 2), np.float32)])
        if k:
            x[:f] *= np.linspace(0, 1, f, dtype=np.float32)[:, None]
        if k + 1 < len(B["keep"]):
            x[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]
        parts.append(x)
    v = np.vstack(parts)
    v = np.vstack([v, np.zeros((max(0, n - len(v)), 2), np.float32)])[:n]
    fo = int(.25 * SR)
    if B["total"] > B["body"] + .05:                         # the picture runs on after the clip: let its room tone fall away
        e = int(round(B["body"] * SR))
        v[e - fo:e] *= np.linspace(1, 0, fo, dtype=np.float32)[:, None]
    raw, voice = os.path.join(work, "voice_raw.wav"), os.path.join(work, "voice.wav")
    sf.write(raw, v, SR, subtype="FLOAT")
    run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af",
         "highpass=f=75,acompressor=threshold=-21dB:ratio=2.2:attack=8:release=180:makeup=2", "-c:a", "pcm_f32le", voice])
    g = 10 ** ((VOICE_LUFS - float(lufs(voice)["input_i"])) / 20)
    v = sf.read(voice, dtype="float32")[0][:n] * g
    # ---- the effects
    fx = np.zeros((n, 2), np.float32)
    turn = {}
    for e in json.load(open(os.path.join(ROOT, "plan", "sfx", c + ".json"))):
        kind = e["kind"]
        k = turn.get(kind, 0)
        turn[kind] = k + 1
        if kind in AMB:
            name, lvl = AMB[kind]
            s = load(name)
            L = int(e["dur"] * SR)
            x = np.roll(s, -int((1.3 + 2.1 * k) * SR) % len(s), axis=0)
            x = np.tile(x, (L // len(x) + 1, 1))[:L].copy()
            x *= 10 ** (lvl / 20) / (np.sqrt((s ** 2).mean()) + 1e-9)
            x = np.tanh(x / CEIL) * CEIL
            fi, fo2 = min(int(.3 * SR), L // 2), min(int(.4 * SR), L // 2)
            x[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)[:, None]
            x[-fo2:] *= np.linspace(1, 0, fo2, dtype=np.float32)[:, None]
            a = int(e["t"] * SR)
        else:
            files, lvl, md, tail, lead = ACC[kind]
            x = load(files[k % len(files)])[:int(md * SR)].copy()
            x *= 10 ** (lvl / 20) / (np.abs(x).max() + 1e-9)
            t = min(int(tail * SR), len(x) // 2)
            x[-t:] *= np.linspace(1, 0, t, dtype=np.float32)[:, None] ** 2
            if lead == "peak":                               # the swell peaks on the cut
                env = np.convolve(np.abs(x).max(1), np.ones(2400) / 2400, mode="same")
                lead = min(.6, int(np.argmax(env)) / SR)
            a = int((e["t"] - lead) * SR)
        if a < 0:
            x, a = x[-a:], 0
        b = min(n, a + len(x))
        if b > a:
            fx[a:b] += x[:b - a]
    mixf = os.path.join(work, "mix.wav")
    sf.write(mixf, v + fx, SR, subtype="FLOAT")
    sf.write(os.path.join(work, "fx.wav"), fx, SR, subtype="FLOAT")      # kept for level checks
    sf.write(os.path.join(work, "voice_set.wav"), v, SR, subtype="FLOAT")
    m = lufs(mixf)
    run(["ffmpeg", "-y", "-v", "error", "-i", video, "-i", mixf, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af",
         f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
         f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000",
         "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", out])
    print(f"{c}: wrote {out} ({sum(turn.values())} cues, {len(turn)} sound kinds, {len(B['keep'])} voice ranges)")


if __name__ == "__main__":
    main(*sys.argv[1:4])
