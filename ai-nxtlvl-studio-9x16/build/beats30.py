"""Timing for the 30 s cut of the AI.NXTLVL "Studio" reel, worked out from the VO's word timings.

Everything in the edit (cuts, headlines, slider sweeps, the HUD, the SFX cues and the speed of each render clip) is
anchored to a spoken word, so a new VO take only needs a new plan/vo30_words.json.

  plan/vo30_words.json      [{"w": "Same", "s": 0.00, "e": 0.31}, ...]  (from the real take)
  plan/vo30_words_est.json  the same, estimated from the script (used until the real take arrives)
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FPS = 40

SCRIPT = ("Same prompt. Same Claude. Only one of these looks like a studio made it. "
          "The difference isn't a longer prompt. It's four decisions. "
          "Movement. Wind up, overshoot, settle. "
          "Light. One key, one rim, one bright spot. "
          "Camera. A real lens. One move. "
          "Sound. Without it, nothing has weight. "
          "All four are in one Claude skill. One idea in, a directed shot out. "
          "Comment \"Studio\" and I'll send it to you.")


def estimate(rate=3.25, comma=0.12, stop=0.32):
    words, t = [], 0.15
    for w in SCRIPT.split():
        d = max(0.16, 0.075 * len(re.sub(r"\W", "", w)) + 0.06) / (rate / 2.7)
        words.append({"w": w, "s": round(t, 3), "e": round(t + d, 3)})
        t += d + (stop if w[-1] in ".!?\"" else comma if w[-1] == "," else 0.02)
    return words


def load_words():
    real = ROOT / "plan/vo30_words.json"
    if real.exists():
        return json.loads(real.read_text()), True
    est = estimate()
    (ROOT / "plan/vo30_words_est.json").write_text(json.dumps(est, indent=0))
    return est, False


WORDS, REAL_VO = load_words()


def _key(w):
    return re.sub(r"[^a-z']", "", w.lower().replace("\u2019", "'"))


def word(text, n=1):
    """The n-th spoken occurrence of a word: its {"w", "s", "e"} entry."""
    k, seen = _key(text), 0
    for w in WORDS:
        if _key(w["w"]) == k:
            seen += 1
            if seen == n:
                return w
    raise KeyError(f"{text!r} #{n} is not in the VO")


def at(text, n=1):
    return word(text, n)["s"]


def end(text, n=1):
    return word(text, n)["e"]


A = {
    "only": at("only"), "studio": at("studio"), "diff": at("difference"), "longer": at("longer"),
    "four": at("four"), "decisions": at("decisions"),
    "mov": at("movement"), "wind": at("wind"), "over": at("overshoot"), "settle": at("settle"),
    "light": at("light"), "key": at("key"), "rim": at("rim"), "bright": at("bright"),
    "cam": at("camera"), "lens": at("lens"), "move": at("move"),
    "sound": at("sound"), "without": at("without"), "weight": at("weight"),
    "all": at("all"), "skill": at("skill"), "idea": at("idea"), "out": at("out"),
    "comment": at("comment"), "studio2": at("studio", 2), "send": at("send"),
    "vo_end": WORDS[-1]["e"],
}
DUR = round(min(30.0, A["vo_end"] + 1.4) * FPS) / FPS  # under 30 s, on a frame boundary
LEAD = 0.08  # a cut lands just before its word


def q(t):
    """Snap a time to the 40 fps frame grid."""
    return round(t * FPS) / FPS


# ---------------------------------------------------------------- beats [start, end)
CUT = {
    "hook": 0.0,
    "diff": q(A["diff"] - LEAD),
    "mov": q(A["mov"] - LEAD),
    "light": q(A["light"] - LEAD),
    "cam": q(A["cam"] - LEAD),
    "sound": q(A["sound"] - LEAD),
    "all": q(A["all"] - LEAD),
    "idea": q(A["idea"] - LEAD),
}

# render facts (blender/anim.py shot D, blender/concepts.py)
SHOT_D = 15.54                     # shot D starts here in the 48 s render
WIND, SETTLE = 17.08 - SHOT_D, 19.46 - SHOT_D
KEY_ON, RIM_ON, GLINT = 0.55, 1.65, 2.8
RACK0, RACK1, DOLLY = 0.75, 1.40, 1.55
IMPACTS = [0.92, 1.522, 1.794, 1.916, 1.971]
BASE_S0 = 0.45                     # the one-prompt star has appeared by here (its first 0.4 s is empty sky)
LAND = 43.90                       # the star lands in the wordmark in the 48 s render
SHOT_B = 5.075                     # the 48 s render cuts from shot A to shot B here (found by build/qc_video30.py)
END_T0 = 42.0                      # the finale (with the smoother flight spin) is re-rendered from here to 49 s


def speed_for(src0, src1, dst0, dst1, lo=1.0, hi=1.9):
    """Playback speed that makes src0 -> src1 last dst0 -> dst1, kept inside [lo, hi]."""
    return min(hi, max(lo, (src1 - src0) / max(0.05, dst1 - dst0)))


def SOUND_CUT2():
    """Where the silent drop ends and the drop with sound begins: after the silent first hit has read, and early
    enough that the second drop reaches its first hit on "weight"."""
    b0 = CUT["sound"]
    silent_hit = A["without"] + 0.22
    latest = A["weight"] - 0.55  # the second drop needs ~0.55 s of fall on screen before its hit
    return q(max(b0 + 0.5, min(silent_hit + 0.45, latest)))


# ---------------------------------------------------------------- renders timed to this VO (all play at 40 fps, speed 1)
MOV_SPEED = speed_for(WIND, SETTLE, A["wind"], A["settle"] + 0.15)
MOV_FPS = max(20, round(FPS / MOV_SPEED))      # render shot D this many frames per animation second, play them at 40 fps
MOV_SPEED = FPS / MOV_FPS                      # the speed that rounding actually gives
MOV_S0 = max(0.0, WIND - MOV_SPEED * (A["wind"] - CUT["mov"]))     # shot-D seconds at the movement cut
LIGHT = {"key_at": A["key"] - CUT["light"] - 0.02, "rim_at": A["rim"] - CUT["light"] - 0.02,
         "glint_at": A["bright"] - CUT["light"] + 0.10, "length": CUT["cam"] - CUT["light"] + 0.60}
CAMERA = {"rack_at": max(0.2, A["lens"] - CUT["cam"] - 0.30), "dolly_at": A["move"] - CUT["cam"] - 0.05,
          "length": CUT["sound"] - CUT["cam"] + 0.90}
CAMERA["dolly_at"] = max(CAMERA["dolly_at"], CAMERA["rack_at"] + 0.7)


# the slider sweeps: (start, end) -- the "one prompt" side is gone by "studio"
HOOK_SWEEP = (q(A["only"] + 0.05), q(A["only"] + 0.75))
SWEEP = {"mov": (q(A["settle"] + 0.1), q(A["settle"] + 0.65)), "light": (q(A["bright"] - 0.05), q(A["bright"] + 0.5)),
         "cam": (q(A["move"] - 0.05), q(A["move"] + 0.5))}
for _k, _nxt in (("mov", "light"), ("light", "cam"), ("cam", "sound")):  # a sweep is over (and faded) before the next cut
    _s0, _s1 = SWEEP[_k]
    _s1 = min(_s1, q(CUT[_nxt] - 0.2))
    SWEEP[_k] = (min(_s0, q(_s1 - 0.35)), _s1)


def render_jobs(out="c30v"):
    """Blender jobs for the clips that follow the VO's timing (run on the laptop by build/vo30_queue.py)."""
    r = ["--gpu", "--w", "1080", "--h", "1920", "--samples", "128"]
    t0 = SHOT_D + MOV_S0
    t1 = SHOT_D + MOV_S0 + (CUT["light"] - CUT["mov"]) * MOV_SPEED + 0.1
    jobs = []
    for v in ("directed", "basic"):
        jobs.append((f"light_{v}", "concepts.py", ["--concept", "light", "--variant", v, *r,
                     "--key-at", f"{LIGHT['key_at']:.3f}", "--rim-at", f"{LIGHT['rim_at']:.3f}",
                     "--glint-at", f"{LIGHT['glint_at']:.3f}", "--length", f"{LIGHT['length']:.3f}", "--out", f"{out}/light_{v}"]))
        jobs.append((f"camera_{v}", "concepts.py", ["--concept", "camera", "--variant", v, *r,
                     "--rack-at", f"{CAMERA['rack_at']:.3f}", "--dolly-at", f"{CAMERA['dolly_at']:.3f}",
                     "--length", f"{CAMERA['length']:.3f}", "--out", f"{out}/camera_{v}"]))
        jobs.append((f"mov_{v}", "anim.py", [*(["--basic"] if v == "basic" else []), *r, "--fps", str(MOV_FPS),
                     "--start", f"{t0:.4f}", "--end", f"{t1:.4f}", "--out", f"{out}/mov_{v}"]))
    # the finale with the smoother flight spin (VO-independent, same for every take)
    jobs.append(("final_end", "anim.py", [*r, "--fps", "40", "--start", f"{END_T0:.2f}", "--end", "49.0", "--out", f"{out}/final_end"]))
    return jobs


def clips():
    """Every background clip: the beat it fills, its source and the source second it starts on. All play at
    speed 1; build/prep_clips30.py cuts them on the laptop."""
    out = []

    def add(name, src, t0, t1, s0, track=0):
        out.append({"name": name, "src": src, "t0": q(t0), "t1": q(t1), "s0": q(max(0.0, s0)), "track": track})

    add("hook_basic", "baseline", 0.0, HOOK_SWEEP[1] + 0.05, BASE_S0, track=1)  # one prompt, unedited, until the slider clears it
    # the directed hero: shot A until "the difference...", then shot B -- the render's own cut lands on that edit
    add("hook_dir", "final", 0.0, CUT["diff"], max(0.0, CUT["diff"] - (SHOT_B - 0.05)))
    add("diff_dir", "final", CUT["diff"], CUT["mov"], SHOT_B)
    add("mov_basic", "mov_basic", CUT["mov"], CUT["light"], 0.0, track=1)
    add("mov_dir", "mov_directed", CUT["mov"], CUT["light"], 0.0)
    add("light_basic", "light_basic", CUT["light"], CUT["cam"], 0.0, track=1)
    add("light_dir", "light_directed", CUT["light"], CUT["cam"], 0.0)
    add("cam_basic", "camera_basic", CUT["cam"], CUT["sound"], 0.0, track=1)
    add("cam_dir", "camera_directed", CUT["cam"], CUT["sound"], 0.0)
    cut2 = SOUND_CUT2()
    add("sound_off", "sound_directed", CUT["sound"], cut2, IMPACTS[0] - (A["without"] + 0.22 - CUT["sound"]))
    add("sound_on", "sound_directed", cut2, CUT["all"], IMPACTS[0] - (A["weight"] - cut2))
    b0, b1 = CUT["all"], CUT["idea"]
    third = q((b1 - b0) / 3)
    add("mont_knight", "light_directed", b0, b0 + third, min(LIGHT["glint_at"] - 0.12, LIGHT["length"] - third - 0.03))
    add("mont_sphere", "camera_directed", b0 + third, b0 + 2 * third, min(CAMERA["dolly_at"] + 0.5, CAMERA["length"] - third - 0.03))
    add("mont_marble", "sound_directed", b0 + 2 * third, b1, 0.70)
    add("finale", "final_end", CUT["idea"], DUR, LAND - (A["out"] + 0.06 - CUT["idea"]) - END_T0)
    return out


SRC_LEN = {"baseline": 2 * (3.0 - BASE_S0),  # played forward then backward (see prep_clips30.py)
           "final": 48.0, "final_end": 49.0 - END_T0, "sound_directed": 2.4, "light_directed": LIGHT["length"],
           "light_basic": LIGHT["length"], "camera_directed": CAMERA["length"], "camera_basic": CAMERA["length"],
           "mov_directed": (CUT["light"] - CUT["mov"]) + 0.1 * FPS / MOV_FPS, "mov_basic": (CUT["light"] - CUT["mov"]) + 0.1 * FPS / MOV_FPS}
CLIPS = clips()
SLOT = {c["name"]: c for c in CLIPS}


def clip_time(name, src_t):
    """Edit time at which a clip shows source second src_t."""
    c = SLOT[name]
    return c["t0"] + (src_t - c["s0"])


if __name__ == "__main__":
    print("real VO" if REAL_VO else "ESTIMATED VO", "| duration", DUR)
    for k, v in A.items():
        print(f"  {k:9s} {v:6.2f}")
    print(f"  movement: speed {MOV_SPEED:.2f}, render shot D at {MOV_FPS} fps from {SHOT_D + MOV_S0:.3f} s")
    print("  light", {k: round(v, 3) for k, v in LIGHT.items()}, "camera", {k: round(v, 3) for k, v in CAMERA.items()})
    for c in CLIPS:
        e = c["s0"] + c["t1"] - c["t0"]
        flag = "  <-- runs past the source" if e > SRC_LEN[c["src"]] + 1e-6 else ""
        print(f"  {c['name']:12s} {c['t0']:6.2f}-{c['t1']:6.2f}  {c['src']:16s} {c['s0']:6.3f} -> {e:6.3f} of {SRC_LEN[c['src']]:.2f}{flag}")
