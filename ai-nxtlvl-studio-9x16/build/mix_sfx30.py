"""Mix the VO with the Openverse sound effects for the 30 s cut (cue times come from build/beats30.py and the
composition's own timing, so they follow the VO).

The marble beat is the point of the "Sound" decision: its first drop plays with no effects at all, the second gets a
whoosh into the fall and a glass hit on every bounce, each quieter than the last.

  python3 build/mix_sfx30.py    -> assets/audio/mix30.mp3, plan/sfx_cues30.json, plan/sfx_credits30.txt
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
from beats30 import A, CLIPS, CUT, DUR, HOOK_SWEEP, REAL_VO, SWEEP  # noqa: E402
from make_index30 import CUT2, LAND_T, PILLS, SOUND_HITS  # noqa: E402
from mix_sfx import CREDITS, SR, load  # noqa: E402

GLASS = "glass_tap" if (ROOT / "assets/sfx/glass_tap.mp3").exists() else "click"
TICK = "glass_tick" if (ROOT / "assets/sfx/glass_tick.mp3").exists() else GLASS
EXTRA_CREDITS = json.loads((ROOT / "assets/sfx/credits_extra.json").read_text()) if (ROOT / "assets/sfx/credits_extra.json").exists() else {}


def cues():
    c = [(0.05, "whoosh_deep", -18), (0.10, "shimmer", -20),                       # the hero turns, frame 1
         (HOOK_SWEEP[0] + 0.25, "whoosh_a", -15), (HOOK_SWEEP[1], "chime", -18)]   # the slider clears "one prompt"
    c += [(CUT["diff"], "whoosh_a", -19)]                                          # shot A to shot B
    p1 = PILLS[0]
    c += [(p1[3] - 0.15, "click", -16), (p1[3], "typing", -19, p1[4] - p1[3]), (p1[5], "whoosh_a", -17)]
    c += [(A["four"] + 0.13 * i, "click", -21) for i in range(4)]                  # the four labels light up
    for k in ("mov", "light", "cam"):                                               # each decision: cut, then sweep
        c += [(CUT[k], "whoosh_a", -17), (CUT[k] + 0.02, "click", -14), (SWEEP[k][0] + 0.3, "whoosh_a", -18)]
    c += [(A["over"] - 0.05, "whoosh_deep", -12), (A["settle"] + 0.15, "chime", -15)]   # the spin, the settle
    c += [(A["key"], "click", -15), (A["key"] + 0.01, "bass", -21), (A["rim"], "click", -14),
          (A["bright"] + 0.12, "shimmer", -12), (A["bright"] + 0.16, "chime", -15)]        # key, rim, the glint
    c += [(A["lens"] - 0.05, "shutter", -12), (A["move"] + 0.35, "whoosh_deep", -16)]      # rack focus, dolly
    c += [(CUT["sound"], "click", -15)]                                            # Sound: the first drop is silent
    c += [(CUT2, "click", -13), (SOUND_HITS[0] - 0.04, "whoosh_a", -15)]          # ...then again, with sound
    for i, s in enumerate(SOUND_HITS):
        if s < CUT["all"] - 0.05:
            c.append((s, GLASS if i == 0 else TICK, -6 - 4 * i))
    c += [(SOUND_HITS[0], "bass", -16), (SOUND_HITS[0] + 0.005, "impact", -21)]
    c += [(CUT["all"], "whoosh_a", -15), (CUT["all"] + 0.05, "click", -13), (A["skill"], "chime", -18)]
    c += [(x["t0"], "whoosh_a", -19) for x in CLIPS if x["name"] in ("mont_sphere", "mont_marble")]
    p2 = PILLS[1]
    c += [(CUT["idea"], "click", -15), (p2[3], "typing", -19, p2[4] - p2[3]), (p2[4] + 0.1, "click", -14)]
    c += [(LAND_T - 0.9, "whoosh_deep", -13), (LAND_T - 0.01, "riser", -13),
          (LAND_T, "impact", -14), (LAND_T + 0.02, "shimmer", -12), (LAND_T + 0.02, "chime", -12)]
    p3 = PILLS[2]
    c += [(A["comment"] - 0.05, "click", -16), (A["comment"], "bass", -20),
          (p3[3], "typing", -19, p3[4] - p3[3]), (p3[4] + 0.12, "click", -15)]
    return [x for x in c if 0 <= x[0] < DUR]


def main():
    n = int(round(DUR * SR))
    vo_path = ROOT / "assets/audio/vo30.mp3"
    vo = load(vo_path) if vo_path.exists() else np.zeros(1, dtype=np.float32)
    bus = np.zeros(n, dtype=np.float32)
    cache, log = {}, []
    credits = {**CREDITS, **EXTRA_CREDITS}
    for cue in cues():
        land, name, gain = cue[:3]
        maxlen = cue[3] if len(cue) > 3 else None
        if name not in cache:
            a = load(ROOT / f"assets/sfx/{name}.mp3")
            pk = int(np.abs(a).argmax())
            cache[name] = (a / (np.abs(a).max() + 1e-9) * 10 ** (-3 / 20), pk)
        a, pk = cache[name]
        start = int(land * SR) - pk
        a = a * 10 ** (gain / 20)
        if maxlen:
            start = int(land * SR)
            a = a[: int(maxlen * SR)].copy()
            fl = min(len(a), int(0.06 * SR))
            a[-fl:] *= np.linspace(1, 0, fl)
        if start < 0:
            a, start = a[-start:], 0
        end = min(n, start + len(a))
        bus[start:end] += a[: end - start]
        log.append({"land": round(land, 3), "sound": name, "gain_db": gain, "credit": credits[name]})
    # the silent drop stays silent: nothing but the VO between the sound cut and the second drop
    s0, s1 = int((CUT["sound"] + 0.12) * SR), int((CUT2 - 0.02) * SR)
    bus[s0:s1] = 0.0
    mix = bus.copy()
    mix[: min(n, len(vo))] += vo[:n]
    fade = int(0.5 * SR)
    mix[-fade:] *= np.linspace(1, 0, fade)
    tmp = ROOT / "build/_mix30_raw.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", str(tmp)],
                   input=mix.astype(np.float32).tobytes(), check=True)
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(tmp), "-af", "loudnorm=I=-16:TP=-4.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    af = (f"loudnorm=I=-16:TP=-4.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    out = ROOT / "assets/audio/mix30.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", af + ",aresample=48000", "-ac", "2",
                    "-c:a", "libmp3lame", "-b:a", "320k", str(out)], check=True)
    tmp.unlink()
    (ROOT / "plan/sfx_cues30.json").write_text(json.dumps(log, indent=1))
    lines = sorted({c["credit"] for c in log})
    (ROOT / "plan/sfx_credits30.txt").write_text("Sound effects (all CC0 1.0: Openverse / Freesound, and OpenGameArt for the glass hits because Openverse search was rate-limited):\n" + "\n".join(lines) + "\n")
    print("wrote", out, len(log), "cues", "" if REAL_VO else "(ESTIMATED VO timing, no voice yet)")


if __name__ == "__main__":
    main()
