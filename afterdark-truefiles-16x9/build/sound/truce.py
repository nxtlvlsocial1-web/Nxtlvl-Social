"""TRUE FILE 09, the Christmas Truce of 1914: its sound design (read by assemble.story_cfg).

Music: "Silent Night" (Gruber, 1818; public domain) as a music box over the title and the ending, and as a faint, far-off
male choir from the German trenches (synthesized here: sawtooth voices through vowel formants and a long reverb; no
outside audio). The British answer with "The First Nowell" (traditional, public domain). Distant guns are low booms only.
"""
import numpy as np

CFG = {
    "root": 38,          # D: the minor pads sit under Silent Night in F major (its relative)
    "beds": {
        "snow": ["o_line", "o_lights", "o_tree", "o_listen", "o_sing", "o_hands", "o_crowd", "nml_day", "close_lines", "tree_cart",
                 "frost", "sentry", "lights_far", "trick", "trees_line", "choir", "brit_sing", "shout", "noshoot", "quiet", "dawn",
                 "climb_ge", "climb_br", "meet", "shake", "crowd", "spread", "swap", "beer", "barber", "family_photo", "camera",
                 "ball", "football", "football2", "service", "flag", "thanks", "last", "end"],
        "storm": ["trench_rain"],
        "above": ["title", "flashes", "year1915"],
        "hearth": ["parcels", "brassbox", "letter", "letter_cu"],
        "desk": ["map_war", "map_line", "paper", "calendar", "orders"],
        "hall": ["pope", "pope_cu"],
        "office": ["refused", "generals"],
    },
    "acts": [("o_line", 0, False, False), ("map_war", 1, False, False), ("pope", 0, False, False), ("frost", 3, False, False),
             ("sentry", 2, False, True), ("trees_line", 3, False, False), ("dawn", 0, False, False), ("climb_ge", 2, False, True),
             ("meet", 0, False, False), ("calendar", 1, False, False), ("last", 3, False, False)],
    "whoosh": ["refused", "letter", "paper", "generals", "orders", "camera"],
}

# Silent Night in 6/8, written in C (eighth notes), then moved up a fourth to F major.
SN = [(67, 3), (69, 1), (67, 2), (64, 6), (67, 3), (69, 1), (67, 2), (64, 6),            # Silent night, holy night
      (74, 4), (74, 2), (71, 6), (72, 4), (72, 2), (67, 6),                              # All is calm, all is bright
      (69, 4), (69, 2), (72, 3), (71, 1), (69, 2), (67, 3), (69, 1), (67, 2), (64, 6),   # Round yon virgin, mother and child
      (69, 4), (69, 2), (72, 3), (71, 1), (69, 2), (67, 3), (69, 1), (67, 2), (64, 6),   # Holy infant so tender and mild
      (74, 4), (74, 2), (77, 3), (74, 1), (71, 2), (72, 6), (76, 6),                     # Sleep in heavenly peace
      (72, 3), (67, 1), (64, 2), (67, 3), (65, 1), (62, 2), (60, 12)]                    # Sleep in heavenly peace
SN = [(m + 5, d) for m, d in SN]
SN_BARS = "I I I I V V I I IV IV I I IV IV I I V V I I I V I I".split()     # one chord per 6/8 bar
ROOT = {"I": 41, "IV": 46, "V": 48}                                           # F2, Bb2, C3
# The First Nowell (traditional), in F, in beats
NOWELL = [(69, .5), (67, .5), (65, 1.5), (67, .5), (69, .5), (70, .5), (72, 2), (74, .5), (76, .5), (77, 1), (76, 1), (74, 1), (72, 2)]
NOWELL_CH = [41, 41, 41, 41, 41, 46, 41, 46, 41, 46, 48, 48, 41]


def ma(x, k):
    """a centred moving average of length k (fast, by cumulative sums)."""
    c = np.cumsum(np.pad(x, (k // 2 + 1, k - k // 2), mode="edge"))
    return (c[k:] - c[:-k])[: len(x)] / k


def part(notes, a, b):
    """notes from eighth a to eighth b of the tune (by position), as (midi, eighths, start-eighth)."""
    out, pos = [], 0
    for m, d in notes:
        if a <= pos < b:
            out.append((m, d, pos - a))
        pos += d
    return out


def mbox_tune(sel, eighth, vel=.8, bass=True, bars=None):
    n = int((max(p + d for _, d, p in sel) * eighth + 3.0) * A.SR); out = np.zeros(n)
    for m, d, p in sel:
        x = A.mbox(m, min(2.6, max(1.0, d * eighth + 1.4)), vel); i = int(p * eighth * A.SR); out[i:i + len(x)] += x[: n - i]
    if bass and bars:
        for k, (b0, ch) in enumerate(bars):
            x = A.mbox(ROOT[ch] + 24, 2.2, vel * .32); i = int(b0 * eighth * A.SR); out[i:i + len(x)] += x[: n - i]
    return out


def choir(sel, eighth, chords, g=1.0, low=-12):
    """A far-off male choir: melody (an octave down), a third below it, and the chord roots. Returns stereo."""
    SR = A.SR; total = max(p + d for _, d, p in sel) * eighth; n = int((total + 3.2) * SR); t = np.arange(n) / SR
    scale = [5, 7, 9, 10, 0, 2, 4]
    def third_below(m):
        pc = m % 12
        if pc not in scale: return m - 4
        i = scale.index(pc); j = (i - 2) % 7; d = (pc - scale[j]) % 12
        return m - d
    lines = [[(m + low, d, p) for m, d, p in sel], [(third_below(m) + low, d, p) for m, d, p in sel]]
    lines.append([(r, dd, p) for p, dd, r in chords])
    dry = np.zeros((n, 2)); rng = np.random.default_rng(9)
    for li, line in enumerate(lines):
        mid = np.full(n, float(line[0][0])); gate = np.zeros(n)
        for m, d, p in line:
            i0, i1 = int(p * eighth * SR), int((p + d) * eighth * SR); mid[i0:] = m; gate[i0: max(i0 + 1, i1 - int(.05 * SR))] = 1
        mid = ma(mid, int(.035 * SR)); gate = ma(gate, int(.06 * SR))
        for v in range(3 if li < 2 else 2):
            det = rng.uniform(-9, 9) / 1200; vr = rng.uniform(4.4, 6.0); vp = rng.uniform(0, 6.28)
            f = 440 * 2 ** ((mid - 69) / 12 + det) * (1 + .0055 * np.sin(2 * np.pi * vr * t + vp) * np.clip(t / .8, 0, 1))
            ph = np.cumsum(f) / SR; x = 2 * (ph % 1) - 1
            x = x * gate * (.8 if li == 0 else .55 if li == 1 else .5)
            pan = rng.uniform(-.6, .6); dry[:, 0] += x * (1 - max(0, pan)); dry[:, 1] += x * (1 + min(0, pan))
    out = np.zeros_like(dry)
    for c in range(2):
        x = dry[:, c]
        y = 1.0 * A.bp(x, 620, 880) + .55 * A.bp(x, 1000, 1250) + .22 * A.bp(x, 2300, 2700) + .15 * A.bp(x, 280, 420)
        y = A.lp(y, 2600)
        L = int(2.6 * SR); ir = A.lp(A.noise(L), 3000) * np.exp(-np.arange(L) / SR / .75); ir /= np.sqrt(np.sum(ir ** 2))
        wet = A.fftconvolve(y, ir)[:n]
        out[:, c] = A.hp(y * .25 + wet * .9, 170)
    fade = np.clip(np.minimum(t / .9, (t[-1] - t) / 1.6), 0, 1)
    out *= fade[:, None]
    return out / (np.max(np.abs(out)) + 1e-9) * g


def bars_of(a, b):
    return [((k - a // 6) * 6, SN_BARS[k]) for k in range(a // 6, (b + 5) // 6) if k < len(SN_BARS)]


def chords_of(a, b):
    return [((k - a // 6) * 6, 6, ROOT[SN_BARS[k]]) for k in range(a // 6, (b + 5) // 6) if k < len(SN_BARS)]


def boom(g=1.0, far=1.0):
    SR = A.SR; n = int(3.2 * SR); t = np.arange(n) / SR
    x = A.lp(A.noise(n), 95 + 40 * (1 - far), 3) * np.exp(-t / (.6 + .5 * far)) * 1.6 + np.sin(2 * np.pi * 42 * t) * np.exp(-t / .3) * .5
    x[: int(.02 * SR)] *= np.linspace(0, 1, int(.02 * SR))
    return x * g


def cheer(d=2.4, g=1.0):
    SR = A.SR; n = int((d + 1.5) * SR); t = np.arange(n) / SR; out = np.zeros(n); rng = np.random.default_rng(3)
    e = np.clip(np.minimum(t / .25, (d - t) / .9), 0, 1)
    crowd = A.bp(A.noise(n), 300, 1800) * e * (.6 + .4 * np.sin(2 * np.pi * 1.7 * t) ** 2) * .5
    for _ in range(int(d * 26)):
        i = int(rng.uniform(0, d) * SR); m = int(.03 * SR); c = A.bp(A.noise(m), 900, 4000) * np.exp(-np.arange(m) / SR * 160)
        out[i:i + m] += c[: n - i] * rng.uniform(.4, 1.0)
    x = A.lp(crowd + out * .8, 3500); L = int(1.4 * SR); ir = A.noise(L) * np.exp(-np.arange(L) / SR / .35); ir /= np.sqrt(np.sum(ir ** 2))
    x = x * .5 + A.fftconvolve(x, ir)[:n] * .5
    return A.hp(x, 200) / (np.max(np.abs(x)) + 1e-9) * g


def snip(g=1.0):
    SR = A.SR; n = int(.06 * SR); t = np.arange(n) / SR
    return (A.hp(A.noise(n), 3500) * np.exp(-t * 110) * .5 + np.sin(2 * np.pi * 5200 * t) * np.exp(-t * 200) * .15) * g


def tink(m, g=1.0):
    return A.mbox(m, 1.2, .3) * g


def fn(C, add, reel):
    S = lambda k, f=0.0: C[k]["s"] + f * C[k]["d"] if k in C else None
    has = lambda *ks: all(k in C for k in ks)
    rng = np.random.default_rng(14)
    # distant guns: the cold open, the war chapter, and Christmas 1915 (heavier)
    if has("o_line"):
        for f in (.08, .35, .62, .85): add(boom(.55, 1), S("o_line", f), .5)
    if has("flashes"):
        for f in (.05, .25, .43, .6, .8): add(boom(.8, .7), S("flashes", f), .6)
    if has("trench_rain"):
        add("thunder", S("trench_rain", .3), .25)
        for f in (.15, .7): add(boom(.5, 1), S("trench_rain", f), .4)
    if has("title"):
        add(boom(.5, 1), S("title", .05), .35)
    if has("year1915"):
        for f in np.arange(.02, .95, .085): add(boom(rng.uniform(.6, 1.0), .5), S("year1915", f), .7)
    # the candles on the trees, one by one
    if has("o_lights"):
        d = C["o_lights"]["d"]
        for i in range(8): add(tink(84 + [0, 3, 5, 7, 10, 12, 7, 5][i], .5), S("o_lights") + d * (.12 + i * .09), .35)
    if has("o_tree"):
        add(tink(89, .5), S("o_tree", .05), .3); add(tink(96, .4), S("o_tree", .2), .25)
    # the German choir: Silent Night, far across no man's land (cold open, then Christmas Eve)
    if has("o_sing"):
        sel = part(SN, 0, 24); add(choir(sel, .23, chords_of(0, 24), 1.0), S("o_sing") - .6, .3)
    if has("trees_line", "choir"):
        sel = part(SN, 0, 48); add(choir(sel, .2, chords_of(0, 48), 1.0), S("trees_line") + 2.2, .3)
    # the British clap and cheer, then answer with a carol
    if has("brit_sing"):
        s0 = S("brit_sing"); add(cheer(2.2, 1.0), s0 + .9, .3)
        beat, pos, sel, ch = .42, 0.0, [], []
        for (m, b), r in zip(NOWELL, NOWELL_CH):
            sel.append((m, b * 2, pos * 2)); ch.append((pos * 2, b * 2, r)); pos += b
        add(choir(sel, beat / 2, ch, 1.0), s0 + 3.0, .26)
    if has("shout"):
        add(cheer(1.4, .6), S("shout", .78), .14)
    # Christmas morning: frozen ground underfoot
    for k, n0, n1, g in (("o_hands", .0, .55, .35), ("climb_br", .4, 1.0, .4), ("meet", 0, .9, .4)):
        if k in C:
            d = C[k]["d"]
            for x in np.arange(n0 * d, n1 * d, .29): add("crunch", C[k]["s"] + x, g * rng.uniform(.7, 1))
    if has("climb_ge"):
        add("dig", S("climb_ge", .12), .5); add("dig", S("climb_ge", .45), .5)
        for x in np.arange(.55, .8, .07): add("crunch", S("climb_ge", x), .35)
    if has("climb_br"):
        for f in (.1, .3, .5, .7): add("dig", S("climb_br", f), .35)
    # the handshake: Silent Night once more, softly, on the music box
    if has("meet"):
        add(mbox_tune(part(SN, 0, 12), .25, .5, True, bars_of(0, 12)), S("meet") + .3, .32)
    if has("crowd"):
        add(cheer(5.0, .5), S("crowd", .1), .12)
    # a day of peace
    if has("beer"):
        a, b = S("beer", .05), S("beer", .55); add("rumble", (a, b), .5)
        add("thud", S("beer", .56), .4)
    if has("barber"):
        for f in np.arange(.1, .9, .045):
            if rng.random() > .3: add(snip(.8), S("barber", f), .3)
    if has("camera"):
        add("flash", S("camera", .62), .7)
    if has("paper"):
        add("paper", S("paper", .02), .8); add("paper", S("paper", .5), .4)
    if has("ball"):
        add("thud", S("ball", .58), .35)
    for k in ("football", "football2"):
        if k in C:
            d = C[k]["d"]
            for x in np.arange(.3, d - .3, rng.uniform(.6, 1.1)): add("thud", C[k]["s"] + x, .22 * rng.uniform(.6, 1))
            add(cheer(d, .5), C[k]["s"], .1)
            for x in np.arange(0, d, .3): add("crunch", C[k]["s"] + x, .2)
    if has("service"):   # a hushed chord, as men pray together
        sel = [(69, 12, 0), (74, 12, 12)]; add(choir(sel, .35, [(0, 12, 41), (12, 12, 46)], 1.0, -12), S("service", .05), .16)
    # the guns return
    if has("calendar"):
        d = C["calendar"]["d"]
        for i in range(4): add("paper", S("calendar") + d * (.12 + i * .17) + .1, .6)
    if has("generals"):
        add("thud", S("generals", .45), .6)
    if has("orders"):
        add("thud", S("orders", .45), .7)
    if has("flag"):
        for f in (.12, .24, .36): add("crack", S("flag", f), .45)
        add("swish", S("flag", .5), .4)
    if has("thanks"):
        add("swish", S("thanks", .05), .35)
    # the ending: "Sleep in heavenly peace", music box and the far choir together
    if has("last"):
        s0 = S("last") + .25
        add(mbox_tune(part(SN, 96, 144), .23, .85, True, bars_of(96, 144)), s0, .55)
        add(choir(part(SN, 96, 144), .23, chords_of(96, 144), 1.0), s0, .14)
    if has("title"):
        add(mbox_tune(part(SN, 0, 48), .23, .85, True, bars_of(0, 48)), S("title") + .2, .55)
    if has("end"):
        add("chime", S("end", .1), .25)
