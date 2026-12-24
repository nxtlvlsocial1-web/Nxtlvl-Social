"""TRUE FILE 10, the eleven days of Agatha Christie (December 1926): its sound design (read by assemble.story_cfg).

A misty winter mystery: a low, cold drone in C sharp minor, a clock that ticks in the house and the hotel, wind on the downs,
a fire in the drawing room, and the hotel's dance band (a banjo plucked here with a Karplus-Strong string; no outside audio).
The car's engine, the train and the aeroplane are synthesized from filtered noise and tones.
"""
import numpy as np

CFG = {
    "root": 37,          # C sharp
    "beds": {
        "forest": ["o_hill", "o_lights", "o_inside", "o_search", "title", "chalk", "coat", "hunt_wide", "police_line", "vol_line",
                   "plane", "dogs", "sayers", "sayers_mist", "no_sign", "hill_end"],
        "night": ["o_missing", "styles_ext", "styles_win", "drive", "drive_away", "tail", "suspect", "lobby", "tappin", "fugue", "end"],
        "river": ["pool"],
        "hearth": ["study", "mother", "archie", "divorce", "quarrel", "rosalind", "maid", "archie_police", "letter", "after"],
        "desk": ["o_licence", "found_car", "map_godalming", "news", "harrogate", "neele", "theories", "plan", "stunt", "interview",
                 "autobio", "legacy"],
        "office": ["hq", "doyle", "medium"],
        "hall": ["o_register", "banjo_tease", "register", "dance", "billiards", "papers", "band", "stairs", "dinner", "doctors"],
        "base": ["train", "station"],
    },
    "acts": [("o_hill", 0, False, True), ("title", 1, False, False), ("styles_ext", 2, True, False), ("rosalind", 3, True, False),
             ("found_car", 0, False, True), ("hunt_wide", 1, False, False), ("banjo_tease", 2, False, True), ("harrogate", 2, True, False),
             ("train", 0, False, True), ("theories", 1, True, False), ("legacy", 3, False, False)],
    "whoosh": ["title", "o_licence", "found_car", "hunt_wide", "harrogate", "neele", "train", "theories", "stunt"],
}


def pluck(m, d=1.2, g=1.0, bright=.5):
    """A banjo-ish plucked string (Karplus-Strong), mono."""
    SR = A.SR; f = A.mtof(m); L = max(2, int(SR / f)); n = int(d * SR)
    buf = np.random.default_rng(int(m * 7)).uniform(-1, 1, L); buf = A.lp(buf, 2000 + 6000 * bright) if L > 32 else buf
    out = np.zeros(n); k = 0
    for i in range(n):
        out[i] = buf[k]; nx = (k + 1) % L; buf[k] = .5 * (buf[k] + buf[nx]) * .994; k = nx
    out = A.hp(out, 180) * np.exp(-np.arange(n) / SR / (d * .5))
    return out / (np.max(np.abs(out)) + 1e-9) * g


def band(dur, g=1.0):
    """The hotel's dance band, softly: banjo chords on the beat over a walking bass, a little brushed snare. Mono."""
    SR = A.SR; n = int((dur + 1.5) * SR); out = np.zeros(n); beat = .5
    prog = [[60, 64, 67], [57, 60, 64], [62, 65, 69], [55, 59, 62]]
    for b in range(int(dur / beat)):
        ch = prog[(b // 4) % 4]; t0 = int(b * beat * SR)
        if b % 2 == 1:
            for j, m in enumerate(ch):
                x = pluck(m + 12, .5, .35); i = t0 + int(j * .012 * SR); out[i:i + len(x)] += x[: n - i]
        x = A.mbox(ch[0] - 12, .5, .5); out[t0:t0 + len(x)] += x[: n - t0] * .6
        m = int(.08 * SR); s = A.bp(A.noise(m), 2500, 7000) * np.exp(-np.arange(m) / SR / .03) * .25; out[t0:t0 + m] += s[: n - t0]
    return out / (np.max(np.abs(out)) + 1e-9) * g


def engine(d, g=1.0, rise=0.0):
    """An old four-cylinder engine: a low chug that idles (rise 0) or pulls away (rise 1). Mono."""
    SR = A.SR; n = int(d * SR); t = np.arange(n) / SR
    f = 11 + 9 * rise * np.clip(t / d, 0, 1); ph = np.cumsum(f) / SR
    chug = (.5 + .5 * np.sign(np.sin(2 * np.pi * ph))) * A.lp(A.noise(n), 220) * 1.4 + np.sin(2 * np.pi * ph * 4) * .15
    e = np.clip(np.minimum(t / .3, (d - t) / .8), 0, 1)
    return A.lp(chug, 600) * e * g


def chuff(d, g=1.0):
    """A steam engine at speed: rhythmic chuffs and the rails' clatter. Mono."""
    SR = A.SR; n = int(d * SR); t = np.arange(n) / SR; out = np.zeros(n)
    for k in np.arange(0, d, .27):
        i = int(k * SR); m = min(n - i, int(.2 * SR)); out[i:i + m] += A.bp(A.noise(m), 300, 2500) * np.exp(-np.arange(m) / SR / .06) * .8
    for k in np.arange(0, d, .9):
        for o in (0, .11):
            i = int((k + o) * SR); m = min(n - i, int(.05 * SR))
            if m > 0: out[i:i + m] += A.hp(A.noise(m), 1500) * np.exp(-np.arange(m) / SR / .01) * .6
    e = np.clip(np.minimum(t / .5, (d - t) / .6), 0, 1)
    return (out + A.lp(A.noise(n), 140) * .4) * e * g


def drone(d, g=1.0):
    """A biplane overhead: a buzzing radial engine that swells and passes. Mono."""
    SR = A.SR; n = int(d * SR); t = np.arange(n) / SR; k = t / d
    f = 92 * (1.06 - .12 * k); ph = np.cumsum(f) / SR
    x = sum(np.sin(2 * np.pi * ph * h) / h for h in range(1, 8)) * (.7 + .3 * np.sin(2 * np.pi * 18 * t)) + A.bp(A.noise(n), 200, 1200) * .5
    return A.lp(x, 1800) * np.exp(-((k - .5) / .32) ** 2) * g


def crackle(d, g=1.0):
    SR = A.SR; n = int(d * SR); out = np.zeros(n); rng = np.random.default_rng(5)
    for _ in range(int(d * 14)):
        i = int(rng.uniform(0, d) * SR); m = min(n - i, int(.012 * SR)); out[i:i + m] += A.hp(A.noise(m), 2500) * rng.uniform(.3, 1)
    return (out * .5 + A.lp(A.noise(n), 300) * .3) * g


def murmur(d, g=1.0):
    SR = A.SR; n = int(d * SR); t = np.arange(n) / SR
    x = A.bp(A.noise(n), 250, 1600) * (.6 + .4 * np.sin(2 * np.pi * 1.3 * t) ** 2) * np.clip(np.minimum(t / .5, (d - t) / .8), 0, 1)
    return x / (np.max(np.abs(x)) + 1e-9) * g


def typing(d, g=1.0):
    SR = A.SR; n = int(d * SR); out = np.zeros(n); rng = np.random.default_rng(8); x = 0.0
    while x < d - .1:
        i = int(x * SR); m = min(n - i, int(.03 * SR)); out[i:i + m] += A.bp(A.noise(m), 1500, 6000) * np.exp(-np.arange(m) / SR / .006) * rng.uniform(.5, 1)
        x += rng.uniform(.08, .2)
    return out * g


def fn(C, add, reel):
    S = lambda k, f=0.0: C[k]["s"] + f * C[k]["d"] if k in C else None
    has = lambda *ks: all(k in C for k in ks)
    rng = np.random.default_rng(10)
    # the car: idling in the bushes (cold open), starting and pulling away from Styles
    if has("o_lights"): add(engine(C["o_lights"]["d"] + 1.2, .5), S("o_lights"), .12)
    if has("drive"): add("click", S("drive", .55), .5); add(engine(C["drive"]["d"] * .5 + .6, .8), S("drive", .55), .3)
    if has("drive_away"): add(engine(C["drive_away"]["d"] + 1.5, .9, 1.0), S("drive_away"), .32)
    # footsteps: Agatha walking into the mist, the detective's tail, the lobby
    for k, g in (("o_missing", .3), ("tail", .35), ("lobby", .3), ("maid", .2)):
        if k in C:
            d = C[k]["d"]
            for x in np.arange(.15, d - .2, .42): add("stepT", C[k]["s"] + x, g * rng.uniform(.7, 1))
    # the searchers on the downs
    for k in ("o_search", "police_line", "vol_line"):
        if k in C: add(murmur(C[k]["d"], .5), S(k), .06)
    # the house: typing in the study, the front door, the fire taking the letter
    if has("study"): add(typing(C["study"]["d"], 1.0), S("study"), .18)
    if has("after"): add(typing(C["after"]["d"], 1.0), S("after"), .16)
    if has("quarrel"): add("thud", S("quarrel") + 4.6, .35)
    if has("letter"): add("paper", S("letter", .3), .4); add(crackle(2.4, 1.0), S("letter", .55), .25)
    # the lights go out at Styles
    if has("styles_win"): add("click", S("styles_win", .35), .25); add("click", S("styles_win", .6), .2)
    # the Silent Pool: the boat, the dragging pole
    if has("pool"):
        for f in (.2, .55, .85): add("swish", S("pool", f), .2)
    # the aeroplane and the bloodhounds
    if has("plane"): add(drone(C["plane"]["d"] + 1.5, 1.0), S("plane") - .6, .3)
    if has("dogs"):
        for x in np.arange(.1, C["dogs"]["d"] - .2, .25): add("hoof", S("dogs") + x, .18)
    # the papers, the telephone at the police office, the medium's candle
    for k in ("news", "interview", "neele", "o_licence"):
        if k in C: add("paper", S(k, .05), .35)
    if has("hq"): add(A.chime(.5), S("hq", .05), .15)
    # the hotel band (stops when Tappin stares), billiard balls
    if has("banjo_tease"):
        d = C["banjo_tease"]["d"]; add(band(.9 + .2, 1.0), S("banjo_tease"), .12); add(pluck(64, 1.6, 1.0), S("banjo_tease") + 1.0, .25)
    for k in ("dance", "band"):
        if k in C: add(band(C[k]["d"] + .4, 1.0), S(k), .14)
    if has("billiards"): add("click", S("billiards") + 1.15, .6); add("click", S("billiards") + 1.45, .4)
    if has("register"): add("stepT", S("register", .05), .2); add(A.chime(.6), S("register", .12), .12)
    # the train north, the station crowd and the flashbulbs
    if has("train"): add(chuff(C["train"]["d"] + 1.0, 1.0), S("train") - .3, .35); add(("whistle"), (S("train", .1), S("train", .1) + 1.6), .25)
    if has("station"):
        add(murmur(C["station"]["d"] + .6, 1.0), S("station"), .14)
        for i in range(3): add("flash", S("station") + .6 + i * 1.3, .35)
    # the theories: an X struck through the stunt card
    if has("stunt"): add("crack", S("stunt") + 2.25, .3)
    if has("found_car"): add("tear", (S("found_car") + .3, S("found_car") + .3 + C["found_car"]["d"] * .7), .12)
    if has("harrogate"): add("tear", (S("harrogate") + .3, S("harrogate") + .3 + C["harrogate"]["d"] * .75), .12)
