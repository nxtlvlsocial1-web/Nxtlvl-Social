"""Mix the owner's VO with the CC0 Openverse sound effects for the AI.NXTLVL "Studio" reel.

Each cue says when the sound's loudest moment should land (the animation's hit times from blender/anim.py and the VO
words); the script shifts every file by its own measured peak, peak-normalises it to -3 dBFS, applies the cue gain,
sums under the VO and masters to -16 LUFS / -4.5 dBTP.

  python3 build/mix_sfx.py    -> assets/audio/mix.mp3 and plan/sfx_cues.json
"""
import json
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SR = 48000
DUR = 48.0

# (land time s, sound, gain dB) -- gain is relative to a -3 dBFS peak
CUES = [
    (0.05, "whoosh_deep", -18), (0.10, "shimmer", -20), (2.15, "chime", -16),      # hero completes the turn
    (3.40, "click", -12),                                                           # cut to the flat star
    (5.10, "whoosh_a", -16), (5.14, "bass", -17),                                   # split wipe back to glass
    (9.55, "whoosh_a", -12), (9.95, "chime", -15),                                 # "Directed." quarter turn
    (10.46, "bass", -17), (12.32, "click", -13),                                   # wide cut, the big 4
    (15.54, "click", -13),                                                         # 01 Movement
    (17.84, "riser", -19), (17.95, "whoosh_deep", -11), (18.42, "chime", -12), (19.72, "click", -17),
    (20.88, "click", -13),                                                         # 02 Light
    (22.32, "click", -16), (22.33, "bass", -21), (23.40, "click", -13),              # key on, rim on
    (24.62, "shimmer", -12), (25.00, "chime", -14),                                 # the core ignites
    (26.06, "click", -13),                                                         # 03 Camera
    (27.20, "shutter", -11), (29.40, "whoosh_deep", -15),                          # rack focus, the dolly
    (30.38, "click", -13), (30.70, "whoosh_a", -11),                               # 04 Sound, the drop
    (30.88, "impact", -19), (30.88, "bass", -20),                                    # impact
    (32.55, "riser", -21), (33.22, "whoosh_a", -9),                                # the lift, the slam
    (33.36, "impact", -15), (33.36, "bass", -17),
    (34.42, "click", -12), (36.00, "chime", -18),                                  # the skill card, its name
    (10.62, "typing", -19, 0.70), (11.42, "whoosh_a", -16),                        # the long prompt types, struck out
    (37.52, "notify", -17), (38.26, "notify", -17), (38.94, "notify", -17), (39.80, "notify", -17),
    (41.05, "scan", -16), (40.58, "chime", -14),                                   # render log, the laptop
    (41.20, "whoosh_a", -15),                                                      # card out
    (41.62, "typing", -19, 0.70), (42.42, "click", -14),                           # "one idea in": types, sends
    (43.88, "riser", -12), (42.90, "whoosh_deep", -13),                             # the flight
    (43.90, "impact", -14), (43.92, "shimmer", -12), (43.92, "chime", -12),           # lands in the wordmark
    (44.46, "click", -16), (44.80, "bass", -19),                                   # CTA
    (44.80, "typing", -19, 0.38), (45.27, "click", -15),                           # STUDIO types into the pill
]

CREDITS = {
    "whoosh_a": '"Swipe Whoosh" by qubodup, CC0 1.0',
    "whoosh_deep": '"Deep Whoosh #1" by Kinoton, CC0 1.0',
    "click": '"UI Button Click" by benzix2, CC0 1.0',
    "impact": '"Cinematic Impact" by Rizzard, CC0 1.0',
    "bass": '"super low bass hit kick drum wAv" by phluidbox, CC0 1.0',
    "riser": '"Energy Riser" by magnuswaker, CC0 1.0',
    "shimmer": '"Shimmer" by adh.dreaming, CC0 1.0',
    "chime": '"Chime Notification" by Jofae, CC0 1.0',
    "typing": '"Keyboard Typing Tapping.wav" by Psykophobia, CC0 1.0',
    "scan": '"Digitalize.flac" by TreyVZ, CC0 1.0',
    "notify": '"Notification Sound" by yfjesse, CC0 1.0',
    "shutter": '"Camera Shutter" by roachpowder, CC0 1.0 (freesound.org/people/roachpowder/sounds/170229)',
}


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def main():
    n = int(DUR * SR)
    vo = load(ROOT / "assets/audio/vo.mp3")
    bus = np.zeros(n, dtype=np.float32)
    cache = {}
    log = []
    for cue in CUES:
        land, name, gain = cue[:3]
        maxlen = cue[3] if len(cue) > 3 else None
        if name not in cache:
            a = load(ROOT / f"assets/sfx/{name}.mp3")
            pk = int(np.abs(a).argmax())
            a = a / (np.abs(a).max() + 1e-9) * 10 ** (-3 / 20)
            cache[name] = (a, pk)
        a, pk = cache[name]
        start = int(land * SR) - pk
        a = a * 10 ** (gain / 20)
        if maxlen:  # a bed like typing: starts on the cue, cut to length with a short fade
            start = int(land * SR)
            a = a[: int(maxlen * SR)].copy()
            fl = min(len(a), int(0.06 * SR))
            a[-fl:] *= np.linspace(1, 0, fl)
        if start < 0:
            a, start = a[-start:], 0
        end = min(n, start + len(a))
        bus[start:end] += a[: end - start]
        log.append({"land": land, "sound": name, "gain_db": gain, "starts": round(start / SR, 3), "credit": CREDITS[name]})
    mix = bus.copy()
    mix[: len(vo)] += vo[:n]
    tmp = ROOT / "build/_mix_raw.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", str(tmp)],
                   input=mix.astype(np.float32).tobytes(), check=True)
    # two-pass loudnorm to -16 LUFS, true peak -4.5
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(tmp), "-af", "loudnorm=I=-16:TP=-4.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    af = (f"loudnorm=I=-16:TP=-4.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    out = ROOT / "assets/audio/mix.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", af + ",aresample=48000", "-ac", "2",
                    "-c:a", "libmp3lame", "-b:a", "320k", str(out)], check=True)
    tmp.unlink()
    (ROOT / "plan/sfx_cues.json").write_text(json.dumps(log, indent=1))
    lines = sorted({c["credit"] for c in log})
    (ROOT / "plan/sfx_credits.txt").write_text("Sound effects (all CC0 1.0, via Openverse / Freesound; no credit required):\n"
                                               + "\n".join(lines) + "\n")
    print("wrote", out, len(CUES), "cues")


if __name__ == "__main__":
    main()
