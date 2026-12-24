"""TRUE FILE 11, the Wow! signal (1977): its sound design (read by assemble.story_cfg).

The signal itself is heard as a stylized radio tone (synthesized here, no outside audio): a narrow, wavering note that rises
out of soft static, peaks and fades, the way the real one rose and fell as the sky drifted through Big Ear's beam. The line
printer chatters in the computer room; a red felt pen squeaks round the six characters; the reflector comes down in clangs.
"""
import numpy as np

CFG = {
    "root": 37,          # C sharp: a cold, open drone under the night field
    "beds": {
        "night": ["o_field", "o_wave", "o_horn", "o_sky", "title", "ear_strip", "ear_drift", "sag", "beam_pass", "horns2", "twice",
                  "listen", "theories", "far", "end", "vla_night"],
        "forest": ["ear_wide", "ear_name", "ear_flat", "ear_floor", "ear_curve", "ear_horns", "ear_seti", "vols", "golf"],
        "office": ["o_ctrl", "o_printer", "room_day", "ehman_intro", "room_night", "printing", "climb", "room_empty", "physicists", "lab"],
        "desk": ["o_code", "journal", "code", "climb_cu", "meter", "graph", "channels", "gray_map",
                 "o_ehman", "o_circle", "o_wow", "home_arrive", "home_read", "home_see", "home_pen", "circle_cu"],
        "space": ["hydrogen", "meet", "lighthouse", "voyager", "bounce", "comets", "cloud", "magnetar", "blaze", "cloud_fade"],
        "base": ["vla", "demolish"],
        "hall": ["printout_today"],
    },
    "acts": [("o_field", 0, False, False), ("o_ehman", 2, False, True), ("o_sky", 3, False, False), ("ear_wide", 0, False, False),
             ("journal", 1, False, False), ("room_night", 1, True, False), ("climb", 2, False, True), ("beam_pass", 3, False, False),
             ("room_empty", 0, True, False), ("home_see", 2, False, True), ("horns2", 3, False, False), ("voyager", 0, False, False),
             ("theories", 1, False, False), ("magnetar", 2, False, True), ("cloud_fade", 3, False, False), ("demolish", 0, False, False),
             ("far", 3, False, False)],
    "whoosh": ["o_code", "journal", "code", "meter", "graph", "channels", "gray_map", "printout_today", "lab", "hydrogen", "voyager"],
}


def tt(d):
    return np.arange(int(d * A.SR)) / A.SR


def radio(d, g=1.0, peak=.5, width=.22, f=930.0, hiss=1.0):
    """The signal: soft static with a narrow, wavering tone that swells to a peak at `peak` (fraction of d) and fades."""
    t = tt(d); n = len(t)
    env = np.exp(-(((t / d) - peak) / width) ** 2)
    w = 1 + .004 * np.sin(2 * np.pi * 5.1 * t) + .002 * np.sin(2 * np.pi * .7 * t)
    tone = (np.sin(2 * np.pi * f * w * t) + .35 * np.sin(2 * np.pi * f * 1.5 * w * t + 1) + .2 * np.sin(2 * np.pi * f * .5 * w * t + 2))
    tone *= env * (.85 + .15 * np.sin(2 * np.pi * 3.3 * t))
    st = A.bp(A.noise(n), 900, 5200) * (.5 + .5 * np.abs(np.sin(2 * np.pi * 7.3 * t + np.sin(t * 1.7) * 3)))
    edge = np.clip(np.minimum(t / .35, (d - t) / .5), 0, 1)
    return (tone * .05 + st * .022 * hiss) * edge * g


def printer(d, g=1.0, every=.62, seed=3):
    """A line printer: a burst of hammer strikes for each line, then the paper feed."""
    rng = np.random.default_rng(seed); out = np.zeros(int(d * A.SR) + A.SR)
    c = A.click(1.0)
    for t0 in np.arange(.1, d - .2, every):
        for k in range(rng.integers(14, 24)):
            i = int((t0 + k * .011 + rng.uniform(0, .004)) * A.SR); x = c * rng.uniform(.35, .8); out[i:i + len(x)] += x
        i = int((t0 + .32) * A.SR); n = int(.09 * A.SR); out[i:i + n] += A.lp(A.noise(n), 600) * np.hanning(n) * .25
    return out[: int(d * A.SR)] * g


def squeak(d, g=1.0):
    """A felt pen dragged round on paper."""
    t = tt(d); n = len(t)
    x = A.bp(A.noise(n), 1800, 5200) * (.55 + .45 * np.sin(2 * np.pi * 9 * t) ** 2) + np.sin(2 * np.pi * (2400 + 300 * np.sin(2 * np.pi * 2.2 * t)) * t) * .06
    return x * np.clip(np.minimum(t / .06, (d - t) / .1), 0, 1) * .05 * g


def tone(f, d, g=1.0):
    """A pure, slow tone: the hydrogen line's 'note'."""
    t = tt(d)
    x = np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 2 * t + .5)
    return x * np.clip(np.minimum(t / (d * .35), (d - t) / (d * .35)), 0, 1) * .02 * g


def thwack(g=1.0):
    """A golf club meeting the ball."""
    t = tt(.25)
    return (A.bp(A.noise(len(t)), 1200, 6000) * np.exp(-t / .012) * .5 + np.sin(2 * np.pi * 900 * t) * np.exp(-t / .03) * .2) * g


def fn(C, add, reel):
    S = lambda k, f=0.0: C[k]["s"] + f * C[k]["d"] if k in C else None
    D = lambda k: C[k]["d"] if k in C else 0
    has = lambda *ks: all(k in C for k in ks)
    rng = np.random.default_rng(11)
    # the signal: it comes in over the field and peaks at the horns
    if has("o_wave", "o_horn"):
        d = C["o_horn"]["e"] - C["o_wave"]["s"]; add(radio(d, 1.0, peak=.72, width=.3), S("o_wave"), .55)
    if has("beam_pass"):
        add(radio(D("beam_pass"), 1.0, peak=.5, width=.24), S("beam_pass"), .5)
    if has("ear_drift"):
        add(radio(D("ear_drift"), .6, peak=.5, width=.2, hiss=.5), S("ear_drift"), .35)
    if has("twice"):                       # it lights the first beam; the second hears only static
        add(radio(D("twice"), 1.0, peak=.27, width=.09), S("twice"), .5)
    if has("blaze"):
        add(radio(D("blaze") + 1.5, .8, peak=.45, width=.3, f=1240), S("blaze"), .4)
    if has("o_sky"):
        add(radio(D("o_sky"), .4, peak=.05, width=.12, hiss=.6), S("o_sky"), .3)
    if has("end"):
        add(radio(D("end") + 2.0, .45, peak=.55, width=.18, hiss=.5), S("end"), .3)
    # the hydrogen line, a single pure note
    if has("hydrogen"):
        add(tone(A.mtof(81), D("hydrogen")), S("hydrogen"), .5)
    if has("meet"):
        add(tone(A.mtof(81), D("meet") * .9), S("meet", .05), .35)
    # the computer room: the line printer
    for k, g in (("o_ctrl", .45), ("o_printer", .6), ("printing", .6), ("climb", .55), ("room_empty", .5), ("room_night", .25)):
        if k in C:
            add(printer(D(k), 1.0, seed=int(rng.integers(1, 99))), S(k), g)
    # the six characters arrive one by one
    for k, times in (("o_code", (.0, .55, .9, 1.27, 1.63, 2.0)), ("climb_cu", (.0, .5, .83, 1.16, 1.49, 1.81))):
        if k in C:
            for i, x in enumerate(times):
                add("beep", S(k) + x + .05, .5 + .1 * i)
    if has("meter"):
        for i in range(6): add("click", S("meter") + .2 + i * .25, .4)
    if has("channels"):
        add("beep", S("channels") + 1.1, .6)
    # the red pen
    if has("o_circle"):
        add(squeak(1.9), S("o_circle") + .3, .8)
    if has("o_wow"):
        add(squeak(.95), S("o_wow") + .05, .8)
    if has("circle_cu"):
        add(squeak(1.5), S("circle_cu") + .1, .8); add(squeak(1.1), C["circle_cu"]["e"] - 1.6, .8)
    if has("home_pen"):
        add("paper", S("home_pen", .1), .35)
    # the printouts: paper handled
    for k, f in (("o_ehman", .2), ("home_arrive", .55), ("home_read", .3)):
        if k in C:
            add("paper", S(k, f), .4)
    if has("home_arrive"):
        add("stepT", S("home_arrive", .05), .5); add("stepT", S("home_arrive", .2), .45)
    if has("home_see"):
        add("thud", S("home_see", .3), .25)
    # space: Voyager leaves, comets swish past, the magnetar flares
    if has("voyager"):
        add("rush", S("voyager", .02), .35)
    if has("comets"):
        add("swish", S("comets", .2), .4); add("swish", S("comets", .45), .35)
    if has("lighthouse"):
        add("rush", S("lighthouse", .3), .3)
    if has("magnetar"):
        add("rumble", (S("magnetar", .5), S("magnetar", 1.0)), .4); add("crack", S("magnetar", .6), .35)
    if has("blaze"):
        add("blast", S("blaze", .05), .3)
    if has("bounce"):
        add("beep", S("bounce", .3), .35); add("beep", S("bounce", .55), .3)
    # 1998: the reflector comes down
    if has("demolish"):
        d = D("demolish")
        for i in range(6):
            add("metal", S("demolish") + .5 + i * d * .14, .4 + .1 * (i % 2))
        add("thud", S("demolish", .9), .4)
    if has("golf"):
        add(thwack(), S("golf") + 1.2, .6)
    # the lab: a keyboard
    if has("lab"):
        for x in np.arange(.4, 3.6, .13): add("click", S("lab") + x + rng.uniform(0, .05), .25)
