"""TRUE FILE 12, the Phoenix Lights (13 March 1997): its sound design (read by assemble.story_cfg).

Desert night: crickets under almost everything, a low wavering hum when the V is overhead (it was silent, so the hum is
score, not engine noise), jet roar only for the A-10s, soft pops for the flares, camera flashes and a laughing room at the
press conference. Everything is synthesized here or by assemble's own helpers; no outside audio.
"""
import numpy as np

CFG = {
    "root": 37,          # C#: a cold minor under the night sky
    "beds": {
        "night": ["o_yard", "o_v", "o_stars", "o_orbs", "o_cam", "o_city", "comet", "ley", "ley_pov", "ley_close", "ley_over",
                  "v_solid", "glendale", "silent", "night_city", "orbs_wide", "orbs_cu", "camcorders", "viewfinder", "blink",
                  "conflate", "flare_drop", "flare_cu", "sightline", "sight_blink", "v_question", "stanley", "eyepiece",
                  "formation_ground", "witness", "sym_memory", "theories", "end", "paulden"],
        "above": ["title", "valley", "today", "formation"],
        "road": ["street"],
        "flight": ["jets"],
        "desk": ["map_hen", "map_route"],
        "hall": ["council", "press", "alien", "press_laugh"],
        "tarmac": ["pilot"],
    },
    "acts": [("o_yard", 0, False, False), ("o_orbs", 3, False, True), ("title", 0, False, False), ("valley", 1, False, False),
             ("map_hen", 1, True, False), ("ley", 2, False, False), ("ley_over", 3, False, True), ("night_city", 2, True, False),
             ("jets", 1, False, False), ("v_question", 3, False, False), ("stanley", 2, False, False), ("witness", 3, False, True),
             ("council", 1, False, False), ("sym_memory", 3, False, True), ("today", 0, False, False)],
    "whoosh": ["title", "map_hen", "map_route", "tv", "council", "press", "sym2007", "today", "jets"],
}


def laugh(d, g=1.0, voices=6, seed=3):
    """a room laughing: several voices of 'ha ha', band-passed noise pulsing at about five a second, fading out."""
    SR = A.SR; n = int(d * SR); ts = np.arange(n) / SR; rng = np.random.default_rng(seed); out = np.zeros(n)
    for v in range(voices):
        rate = rng.uniform(4.2, 6.0); ph = rng.uniform(0, 6.3); f0 = rng.uniform(500, 1100)
        env = np.clip(np.sin(2 * np.pi * rate * ts + ph), 0, 1) ** 2 * np.exp(-ts * rng.uniform(.6, 1.2)) * np.clip(ts / .08, 0, 1)
        out += A.bp(A.noise(n), f0, f0 * 2.4) * env * rng.uniform(.6, 1.0)
    return out * .05 * g


def pop(g=1.0):
    """a soft, far pop: a flare lighting."""
    SR = A.SR; n = int(.5 * SR); ts = np.arange(n) / SR
    return (A.bp(A.noise(n), 200, 1400) * np.exp(-ts * 18) + np.sin(2 * np.pi * 70 * ts) * np.exp(-ts * 9) * .6) * .25 * g


def fn(C, add, reel):
    S = lambda k, f=0.0: C[k]["s"] + f * C[k]["d"] if k in C else None
    E = lambda k: C[k]["e"] if k in C else None
    has = lambda *ks: all(k in C for k in ks)
    rng = np.random.default_rng(12)
    # the V overhead: a low, wavering hum (it made no sound; this is the score's)
    for k, g in (("o_v", .5), ("o_stars", .6), ("ley_close", .3), ("ley_over", .7), ("v_solid", .7), ("glendale", .35),
                 ("witness", .45), ("sym_memory", .55), ("theories", .4)):
        if k in C: add("hum", (S(k), E(k)), g)
    for k, f in (("o_v", .05), ("ley_over", .35), ("v_solid", .1)):
        if k in C: add("rush", S(k, f), .35)
    if has("title"): add("rumble", (S("title"), E("title")), .3)
    # the orbs: soft pops as they light, low notes as they blink out behind the ridge
    if has("orbs_wide"):
        for i in range(8): add(pop(.6), S("orbs_wide") + i * .45 + .1, .5)
    if has("night_city"): add(pop(.7), S("night_city") + 3.4, .5)
    if has("blink"):
        for i in range(8): add(A.mbox(61 - [0, 2, 3, 5, 7, 8, 10, 12][i], vel=.3), S("blink") + .7 + i * .38, .5)
    if has("sight_blink"):
        for i in range(8): add(A.mbox(61 - [0, 2, 3, 5, 7, 8, 10, 12][i], vel=.25), S("sight_blink") + .9 + i * .5, .4)
    if has("flare_drop"):
        for i in range(8): add(pop(1.0), S("flare_drop") + (i + .5) * .9 + .05, .6)
        add("roar", (S("flare_drop"), E("flare_drop")), .35)
    # camcorders, the news, the jets
    for k in ("o_cam", "camcorders"):
        if k in C:
            for x in (.1, .35, .6): add("click", S(k, x), .5)
    if has("viewfinder"): add("beep", S("viewfinder", .02), .35)
    if has("tv"): add("click", S("tv", .02), .6)
    if has("witness_tv"): add("click", S("witness_tv", .02), .4)
    if has("jets"): add("roar", (S("jets"), E("jets")), .55)
    if has("formation"): add("roar", (S("formation"), E("formation")), .3)
    if has("pilot"): add("roar", (S("pilot"), E("pilot")), .12)
    # the maps
    for k in ("map_hen", "map_route"):
        if k in C: add("paper", S(k, .05), .6)
    if has("map_route"): add("chime", S("map_route", .72), .35)
    # the governor's press conference: flashes, the costume, the laughter
    for k in ("press", "alien", "press_laugh"):
        if k in C:
            d = C[k]["d"]
            for x in np.arange(.3, d, .59): add("flash", C[k]["s"] + x, .35 * rng.uniform(.6, 1))
    if has("alien"): add("swish", S("alien", .05), .4); add(laugh(3.5, 1.0), S("alien") + 2.4, .8)
    if has("press_laugh"): add(laugh(2.2, 1.2, 8, 5), S("press_laugh"), .9)
    if has("council"): add("thud", S("council", .02), .35)
    if has("end"): add("chime", S("end", .9), .4)
