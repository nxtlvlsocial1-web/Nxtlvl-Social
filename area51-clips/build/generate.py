#!/usr/bin/env python3
"""Area 51 shorts: builds everything the seven videos need from the cut plan (plan/edit.py), the word timings
(plan/asr) and the caption text (plan/captions).

    python3 build/generate.py            writes shots3d/shots.json + index.html, c1.html..c7.html, plan/sfx/cN.json,
                                         plan/build.json (slots, kept ranges, durations: read by the shell scripts)

Times in the plan are seconds in the source clip; everything written here is in output time, snapped to frames.
Captions: Roman Hinglish, one token per spoken word ("|" page break, "~" skip that word, "a_b" two written words on one
spoken word, "word=2" one written word over two spoken words). A file that starts with "#manual" gives each page its
own "@from-to" times instead (used where the speech is too sparse for the word timings to be trusted).
"""
import html
import importlib.util
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = 30
PAD = .2                                                    # handle before and after every 3D shot
GREEN, YELLOW, INK = "#a4ff3d", "#ffd84a", "#0a0c10"
spec = importlib.util.spec_from_file_location("edit", os.path.join(ROOT, "plan", "edit.py"))
edit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(edit)
CLIPS = edit.CLIPS
fr = lambda t: round(t * F) / F
KEY = re.compile(r"^(AREA|51|ALIENS?|UFOS?|GPS|GOOGLE|MAPS?|NETWORK|SIM|GATE|CAMERAS?|SECRETIVE|CRASH(ES)?|MILITARY|HIGHWAY|GUARD|"
                 r"ALERT|SOUVENIRS?|PROOF|SPACECRAFTS?|TECHNOLOGY|DECIPHER|\d+)$")


class Map:
    """Source time -> output time over the kept ranges."""

    def __init__(self, keep, tail=0.0, frames=10 ** 9):
        self.keep = [[fr(a), min(fr(b), frames / F)] for a, b in keep]
        self.tail = fr(tail)
        self.body = fr(sum(b - a for a, b in self.keep))
        self.total = fr(self.body + self.tail)

    def o(self, t):
        acc = 0.0
        for a, b in self.keep:
            if t < a:
                return acc
            if t <= b:
                return acc + t - a
            acc += b - a
        return min(self.total, acc + (t - self.keep[-1][1]))

    def kept(self, t):
        return any(a - 1e-6 <= t < b - 1e-6 for a, b in self.keep)

    def joins(self):
        out, acc = [], 0.0
        for a, b in self.keep[:-1]:
            acc += b - a
            out.append(fr(acc))
        return out


def asr(name):
    return [dict(w) for s in json.load(open(os.path.join(ROOT, "plan", "asr", name + ".json"))) for w in s["words"]]


def words(c):
    """The spoken words of a clip with their times. Where the first pass skipped speech, the second pass fills in."""
    b = asr(c)
    if c == "c3":                                           # the opening "Ho ho, Google": heard at 4.78 and 5.86
        for w in b:
            if w["w"] == "हो" and 4.5 < w["s"] < 4.7:
                w["s"], w["e"] = 4.78, 4.98
            if w["w"] == "हो," and 4.8 < w["s"] < 5.0:
                w["s"], w["e"] = 4.98, 5.22
            if w["w"] == "Google" and 5 < w["s"] < 5.3:
                w["s"] = 5.86
    if c == "c5":
        r = asr("re_c5_18.6")
        b = ([w for w in b if w["s"] < 19.5] + [dict(w="तो", s=19.46, e=19.68)] + [w for w in r if 19.6 <= w["s"] < 29.2]
             + [w for w in b if w["s"] >= 29.7])
        for w in b:
            if w["w"] == "this" and 6 < w["s"] < 6.5:
                w["s"] = 6.14
            if w["w"] == "एरिया" and 30.5 < w["s"] < 31.5:
                w["s"], w["e"] = 31.96, 32.18
    if c == "c7":
        r1, r2, r3 = asr("re_c7_22.3"), asr("re_c7_36.2"), asr("re_c7_59.4")
        b = ([w for w in b if w["s"] < 22.5] + r1 + [w for w in r2 if 36.6 < w["s"] < 44.2] + [w for w in b if 44.2 < w["s"] < 60.2] + r3)
        for w in b:
            if w["w"] == "बस":
                w["s"], w["e"] = 37.4, 37.86
            if w["w"] == "जो" and 42 < w["s"] < 42.3:
                w["e"] = 42.6
            if w["w"] == "की" and 44 < w["s"] < 44.2:
                w["s"], w["e"] = 42.62, 43.15
    return b


def pages(c):
    """Caption pages in source time: [[text, s, e], ...] per page."""
    txt = open(os.path.join(ROOT, "plan", "captions", c + ".txt")).read()
    manual = txt.lstrip().startswith("#manual")
    txt = txt.replace("#manual", "")
    W = [] if manual else words(c)
    wi, out = 0, []
    for raw in txt.split("|"):
        toks = raw.split()
        if not toks:
            continue
        force = None
        if toks[0].startswith("@"):
            a, b = toks[0][1:].split("-")
            force, toks = (float(a), float(b)), toks[1:]
        pg = []
        for tk in toks:
            n = 1
            m = re.match(r"(.+)=(\d)$", tk)
            if m:
                tk, n = m.group(1), int(m.group(2))
            if manual:
                at = re.match(r"(.+)@([0-9.]+)$", tk)      # word@12.34: this word lights up at that source time
                pg.append([(at.group(1) if at else tk).replace("_", " "), float(at.group(2)) if at else None, None])
                continue
            ws = W[wi:wi + n]
            wi += n
            if tk != "~":
                pg.append([tk.replace("_", " "), ws[0]["s"], max(ws[-1]["e"], ws[0]["s"] + .08)])
        if manual and pg and any(w[1] is not None for w in pg):
            assert force and all(w[1] is not None for w in pg), (c, raw)
            ts = [w[1] for w in pg] + [force[1]]
            assert force[0] <= ts[0] and all(a < b for a, b in zip(ts, ts[1:])), (c, raw)
            for w, e in zip(pg, ts[1:]):
                w[2] = e
        elif manual:
            assert force, (c, raw)
            wt = [len(w[0]) + 2 for w in pg]
            t, span = force[0], force[1] - force[0]
            for w, k in zip(pg, wt):
                w[1], w[2] = t, t + span * k / sum(wt)
                t = w[2]
        if pg:
            out.append(pg)
    assert manual or wi == len(W), f"{c}: {wi} caption tokens for {len(W)} spoken words"
    return out


def cap_out(c, mp):
    """Pages in output time, words inside trimmed stretches dropped: [{s, e, words: [[text, s, e]]}]."""
    out = []
    for pg in pages(c):
        ws = [[t, mp.o(s), mp.o(min(e, s + 1.4))] for t, s, e in pg if mp.kept(s)]
        if ws:
            out.append(dict(words=ws))
    last = 0.0
    for pg in out:                                          # words in order, each at least 3 frames long
        for w in pg["words"]:
            w[1] = max(w[1], last)
            w[2] = max(w[2], w[1] + .1)
            last = w[1] + .06
    for i, pg in enumerate(out):
        pg["s"] = max(0.0, pg["words"][0][1] - .03)
        nxt = out[i + 1]["words"][0][1] - .03 if i + 1 < len(out) else mp.total
        end = pg["words"][-1][2] + .32
        pg["e"] = min(nxt, mp.total) if nxt - end < .5 else end
        cut = [j for j in mp.joins() if j > pg["words"][-1][1] + .05]
        if cut and cut[0] < pg["e"]:                        # a page never hangs over a jump cut into the next shot
            pg["e"] = cut[0]
        for k, w in enumerate(pg["words"]):                # a word stays lit until the next one starts
            w[2] = pg["words"][k + 1][1] if k + 1 < len(pg["words"]) else pg["e"]
    return out


def build():
    slots, meta, shot_list = [], {}, []
    for c, p in CLIPS.items():
        mp = Map(p["keep"], p.get("tail", 0), p["frames"])
        ins = []
        for i, (shot, a, b, tr) in enumerate(p["inserts"]):
            oa, ob = fr(mp.o(a)), fr(mp.o(b))
            name = f"{c}_{i}_{shot}"
            ins.append(dict(name=name, shot=shot, a=oa, b=ob, tr=tr))
            shot_list.append([name, round(ob - oa, 4), shot])
        meta[c] = dict(total=mp.total, body=mp.body, keep=mp.keep, inserts=ins)
    t = 0.0
    for name, d, shot in shot_list:                         # where each shot sits in the 3D master
        slots.append(dict(name=name, shot=shot, f0=round(t * F), f1=round((t + d + 2 * PAD) * F), dur=d))
        t += d + 2 * PAD
    total3d = round(round(t * F) / F, 4)
    tpl = open(os.path.join(ROOT, "shots3d", "index.tpl.html")).read()
    for name, text in (("shots.json", json.dumps(shot_list)), ("index.html", tpl.replace("__TOTAL__", f"{total3d:.4f}"))):
        path = os.path.join(ROOT, "shots3d", name)             # left alone when unchanged: a render may be reading them
        if not os.path.exists(path) or open(path).read() != text:
            open(path, "w").write(text)
            print("3D shot list changed:", name)
    os.makedirs(os.path.join(ROOT, "plan", "sfx"), exist_ok=True)
    for c, p in CLIPS.items():
        caps = cap_out(c, Map(p["keep"], p.get("tail", 0), p["frames"]))
        meta[c]["pages"] = len(caps)
        ev = compose(c, p, meta[c], caps)
        json.dump(ev, open(os.path.join(ROOT, "plan", "sfx", c + ".json"), "w"), indent=1)
    json.dump(dict(total3d=total3d, slots=slots, clips=meta), open(os.path.join(ROOT, "plan", "build.json"), "w"), indent=1)
    print(f"3D master {total3d:.2f} s, {len(slots)} shots")
    for c, m in meta.items():
        print(c, f"{m['total']:.2f} s, {len(m['keep'])} kept ranges, {len(m['inserts'])} inserts, {m['pages']} caption pages")


def fit(text, size, width=900, k=.47):
    return int(min(size, width / (k * max(1, len(text)))))


def zoom_plan(c, p, m, caps):
    """Punch-ins on the talking picture: [(t, scale)] in output time. Level changes on jump cuts, when the picture
    comes back from an insert and at some sentence starts; never where the clip shows its own cutaway footage."""
    mp = Map(p["keep"], p.get("tail", 0), p["frames"])
    face = [(mp.o(a), mp.o(b)) for a, b in p["face"]]
    inface = lambda t: any(a - 1e-6 <= t < b - .2 for a, b in face)
    hidden = lambda t: any(i["a"] - .05 <= t < i["b"] - .05 for i in m["inserts"])
    cand = [(t, 3) for t in mp.joins()] + [(i["b"], 2) for i in m["inserts"]]
    for k, pg in enumerate(caps[1:], 1):
        if re.search(r"[.?!]$", caps[k - 1]["words"][-1][0]):
            cand.append((fr(pg["s"]), 1))
    z, hi, last, out = p.get("zoom", 1.08), False, -9.0, []
    edges = sorted({fr(a) for a, _ in face} | {fr(b) for _, b in face})
    for t, pr in sorted(cand):
        if not inface(t) or (hidden(t) and pr < 3):
            continue
        if pr == 1 and t - last < 3.2:
            continue
        if t - last < .7:
            continue
        hi = not hi
        out.append((t, z if hi else 1.0))
        last = t
    for e in edges:                                         # the clip's own cutaways play untouched
        if not inface(e + .05):
            out.append((e, 1.0))
    out.append((0.0, 1.0))
    out = sorted(set(out))
    res = []
    for t, s in out:
        if res and abs(res[-1][0] - t) < 1e-6:
            res[-1] = (t, s)
        else:
            res.append((t, s))
    return [(t, s, inface(t + .05)) for t, s in res]


AMB = {  # what is heard under each 3D shot (kind of bed, one-shots at seconds into the shot)
    "baseair": ("wind", []), "basehide": ("wind", []), "basenight": ("wind", [("radio", .5)]), "dirtair": ("wind", []), "shopair": ("wind", []),
    "shop": ("wind", []), "gateday": ("wind", []), "dirt": ("gravel", []), "leave": ("gravel", []),
    "hangar": ("ufo", [("gate", .1)]), "scan": ("ufo", [("ping", .5), ("ping", 1.7)]), "ufo": ("ufo", []),
    "crash": (None, [("boom", .35)]), "gpslost": (None, [("glitch", .1), ("ping", 1.2)]), "phonegps": (None, [("glitch", .7), ("beep", 1.0)]),
    "phonesim": (None, [("beep", .45), ("beep", .9)]), "phonemap": (None, [("ping", .3), ("beep", 1.25)]),
    "gateclose": (None, [("gate", .15), ("alarm", 1.5)]), "watch": ("wind", [("radio", .8)]), "alert": (None, [("alarm", .1)]),
    "listen": ("static", []), "decode": ("static", [("beep", 2.3)]), "cams": (None, [("shutter", .5), ("shutter", 1.0), ("shutter", 1.5)]),
    "souvenir": (None, [("tick", .4), ("tick", .9), ("tick", 1.4)]),
}


def crop_plan(p, zp):
    """The zoom plan with a vertical shift: [(t, scale, face, y)]. Inside a "hide" range (source seconds, plus the y of
    the top of a strip of burned-in text at the bottom of the source picture) the picture is punched in far enough
    for that strip to leave the frame."""
    mp = Map(p["keep"], p.get("tail", 0), p["frames"])
    oy = float(p.get("origin", "50% 40%").split()[1].rstrip("%")) / 100 * 1920
    hide = [(fr(mp.o(a)), fr(mp.o(b)), y) for a, b, y in p.get("hide", [])]
    lvl = lambda t: [s for x, s, _ in zp if x <= t + 1e-6][-1]
    fc = lambda t: [f for x, _, f in zp if x <= t + 1e-6][-1]
    pts = sorted({x for x, _, _ in zp} | {x for a, b, _ in hide for x in (a, b)})
    out = []
    for t in pts:
        s, dy = lvl(t), 0.0
        for a, b, y in hide:
            if a - 1e-6 <= t < b - 1e-6:
                s = 1.13 if s <= 1.001 else 1.22
                need = 1926 - (oy + (y - oy) * s)              # how far the strip still shows
                dy = min(max(0.0, need), oy * (s - 1))          # shift down, never past the top edge
                assert oy + (y - oy) * s + dy >= 1920, (t, s, dy)
        out.append((t, s, fc(t), dy))
    return out


_fonts = {}


def text_w(ws, size):
    """Width in px of caption words set on one line (the real font when Pillow is there, an estimate otherwise)."""
    gap, ls = .32 * size, .008 * size
    try:
        from PIL import ImageFont
        if size not in _fonts:
            _fonts[size] = ImageFont.truetype(os.path.join(ROOT, "assets", "fonts", "BarlowCondensed-ExtraBold.ttf"), size)
        return sum(_fonts[size].getlength(w.upper()) + ls * len(w) for w in ws) + gap * (len(ws) - 1)
    except ImportError:
        return sum(.5 * size * len(w) for w in ws) + gap * (len(ws) - 1)


def layout(pg, room=912):
    """(font size, index of the word that opens line two or None): one line when it fits, else two even lines."""
    ws = [w[0] for w in pg["words"]]
    for size in (100, 92, 84, 78):
        if text_w(ws, size) <= room:
            return size, None
    for size in (92, 84, 78, 70):
        fits = [(abs(text_w(ws[:k], size) - text_w(ws[k:], size)), k) for k in range(1, len(ws))
                if max(text_w(ws[:k], size), text_w(ws[k:], size)) <= room]
        if fits:
            return size, min(fits)[1]
    return 70, None


def size_of(pg):
    return layout(pg)[0]


def compose(c, p, m, caps):
    D = m["total"]
    L, js, ev = [], [], []
    add = L.append
    # ---------------------------------------------------------------- the clip itself, trimmed
    acc, tr = 0.0, 0
    add('      <div class="full" id="bt"><div class="full" id="bz">')
    for k, (a, b) in enumerate(m["keep"]):
        add(f'        <video class="full" id="k{k}" src="assets/video/{c}_k{k}.mp4" data-start="{acc:.4f}" data-duration="{b - a:.4f}" '
            f'data-media-start="0" data-track-index="{tr}" muted playsinline></video>')
        acc = fr(acc + b - a)
        tr += 1
    add('      </div></div>')
    # ---------------------------------------------------------------- 3D inserts
    for i, s in enumerate(m["inserts"]):
        st = max(0.0, fr(s["a"] - PAD))
        ms = abs(round(PAD - (s["a"] - st), 4))
        en = min(D, fr(s["b"] + PAD))
        add(f'      <div class="full ins" id="i{i}"><video class="full" id="iv{i}" src="assets/video/{s["name"]}.mp4" data-start="{st:.4f}" '
            f'data-duration="{en - st:.4f}" data-media-start="{ms:.4f}" data-track-index="{tr}" muted playsinline></video></div>')
        tr += 1
    add('      <div class="full" id="shade"></div>')
    add('      <div class="full" id="flash"></div>')
    # ---------------------------------------------------------------- hook title
    t1, t2 = p["title"]
    add(f'      <div id="hook"><div class="h1" id="h1" style="font-size:{fit(t1, 132, 860)}px">{html.escape(t1)}</div>'
        f'<div class="h2" id="h2" style="font-size:{fit(t2, 88, 880)}px">{html.escape(t2)}</div></div>')
    # ---------------------------------------------------------------- captions
    add('      <div id="caps">')
    for i, pg in enumerate(caps):
        size, brk = layout(pg)
        sp = "".join(('<span class="br"></span>' if k == brk else "")
                     + f'<span class="w{" key" if KEY.match(re.sub(r"[^A-Za-z0-9]", "", w[0]).upper()) else ""}" id="p{i}w{k}" '
                     f'data-t="{html.escape(w[0])}">{html.escape(w[0])}</span>' for k, w in enumerate(pg["words"]))
        add(f'        <div class="pg" id="p{i}" style="font-size:{size}px">{sp}</div>')
    add('      </div>')
    # ---------------------------------------------------------------- timeline
    J = js.append
    J(f'tl.fromTo("#h1", {{scale: .55, rotation: -7}}, {{scale: 1, rotation: 0, duration: .34, ease: "back.out(2.4)"}}, 0);')
    J(f'tl.fromTo("#h2", {{scale: .5, opacity: 0}}, {{scale: 1, opacity: 1, duration: .3, ease: "back.out(2)"}}, .14);')
    hk = min(3.3, D - .5)
    J(f'tl.to("#hook", {{scale: .86, opacity: 0, y: -40, duration: .22, ease: "power2.in"}}, {hk:.3f});')
    ev += [dict(t=0.0, kind="thud"), dict(t=.14, kind="tick"), dict(t=hk, kind="swish_soft")]
    zp = crop_plan(p, zoom_plan(c, p, m, caps))
    for t, s, face, dy in zp:
        nxt = min([x[0] for x in zp if x[0] > t + 1e-6] + [D])
        drift = .028 if face else 0
        J(f'tl.fromTo("#bz", {{scale: {s:.3f}, y: {dy:.1f}}}, {{scale: {s + drift:.3f}, y: {dy:.1f}, duration: {max(.04, nxt - t):.3f}, ease: "none", immediateRender: false}}, {t:.4f});')
    for i, s in enumerate(m["inserts"]):
        a, b, trn = s["a"], s["b"], s["tr"]
        prev_touch = i > 0 and abs(m["inserts"][i - 1]["b"] - a) < .05
        next_touch = i + 1 < len(m["inserts"]) and abs(m["inserts"][i + 1]["a"] - b) < .05
        last = b >= D - .05
        d = 1 if i % 2 == 0 else -1
        el, und = f'"#i{i}"', (f'"#i{i - 1}"' if prev_touch else '"#bt"')
        if a < .2:
            trn = "cut"
        if trn == "zoom":
            J(f'tl.fromTo({und}, {{scale: 1, filter: "blur(0px)"}}, {{scale: 1.24, filter: "blur(9px)", duration: .13, ease: "power2.in", immediateRender: false}}, {a - .13:.4f});')
            J(f'tl.set({el}, {{opacity: 1}}, {a:.4f});')
            J(f'tl.fromTo({el}, {{scale: 1.3, filter: "blur(11px)"}}, {{scale: 1, filter: "blur(0px)", duration: .3, ease: "power3.out", immediateRender: false}}, {a:.4f});')
            ev.append(dict(t=a, kind="trans"))
        elif trn == "whip":
            J(f'tl.set({el}, {{opacity: 1, xPercent: {100 * d}}}, {a - .1:.4f});')
            J(f'tl.fromTo({el}, {{xPercent: {100 * d}, filter: "blur(10px)"}}, {{xPercent: 0, filter: "blur(0px)", duration: .3, ease: "power3.inOut", immediateRender: false}}, {a - .1:.4f});')
            J(f'tl.fromTo({und}, {{xPercent: 0, filter: "blur(0px)"}}, {{xPercent: {-100 * d}, filter: "blur(10px)", duration: .3, ease: "power3.inOut", immediateRender: false}}, {a - .1:.4f});')
            ev.append(dict(t=a, kind="swish"))
        elif trn == "flash":
            J(f'tl.set({el}, {{opacity: 1}}, {a:.4f});')
            J(f'tl.fromTo("#flash", {{opacity: .9}}, {{opacity: 0, duration: .3, ease: "power2.out", immediateRender: false}}, {a:.4f});')
            J(f'tl.fromTo({el}, {{scale: 1.1}}, {{scale: 1, duration: .55, ease: "power3.out", immediateRender: false}}, {a:.4f});')
            ev.append(dict(t=a, kind="hit"))
        else:
            J(f'tl.set({el}, {{opacity: 1}}, {a:.4f});')
        J(f'tl.set("#bt", {{scale: 1, xPercent: 0, filter: "blur(0px)"}}, {a + .22:.4f});')
        if prev_touch:
            J(f'tl.set("#i{i - 1}", {{opacity: 0}}, {a + .22:.4f});')
        if last:
            pass
        elif next_touch:
            pass                                            # the next shot's own way in covers the change
        elif trn == "whip":
            J(f'tl.set("#bt", {{xPercent: {-100 * d}}}, {b - .12:.4f});')
            J(f'tl.fromTo("#bt", {{xPercent: {-100 * d}, filter: "blur(10px)"}}, {{xPercent: 0, filter: "blur(0px)", duration: .3, ease: "power3.inOut", immediateRender: false}}, {b - .12:.4f});')
            J(f'tl.fromTo({el}, {{xPercent: 0, filter: "blur(0px)"}}, {{xPercent: {100 * d}, filter: "blur(10px)", duration: .3, ease: "power3.inOut", immediateRender: false}}, {b - .12:.4f});')
            J(f'tl.set({el}, {{opacity: 0}}, {b + .18:.4f});')
            ev.append(dict(t=b, kind="swish_soft"))
        elif trn == "flash":
            J(f'tl.set({el}, {{opacity: 0}}, {b:.4f});')
            J(f'tl.fromTo("#flash", {{opacity: .7}}, {{opacity: 0, duration: .26, ease: "power2.out", immediateRender: false}}, {b:.4f});')
            ev.append(dict(t=b, kind="swish_soft"))
        else:
            J(f'tl.fromTo({el}, {{scale: 1, filter: "blur(0px)"}}, {{scale: 1.24, filter: "blur(9px)", duration: .13, ease: "power2.in", immediateRender: false}}, {b - .13:.4f});')
            J(f'tl.set({el}, {{opacity: 0}}, {b:.4f});')
            J(f'tl.fromTo("#bt", {{scale: 1.3, filter: "blur(11px)"}}, {{scale: 1, filter: "blur(0px)", duration: .3, ease: "power3.out", immediateRender: false}}, {b:.4f});')
            ev.append(dict(t=b, kind="swish_soft"))
        bed, shots = AMB.get(s["shot"], (None, []))
        if bed:
            ev.append(dict(t=a, kind="amb_" + bed, dur=round(b - a, 3)))
        for kind, off in shots:
            if off < b - a - .2:
                ev.append(dict(t=round(a + off, 3), kind=kind))
    for i, pg in enumerate(caps):
        J(f'tl.set("#p{i}", {{opacity: 1}}, {pg["s"]:.4f});')
        J(f'tl.fromTo("#p{i}", {{scale: .8}}, {{scale: 1, duration: .17, ease: "back.out(2.6)", immediateRender: false}}, {pg["s"]:.4f});')
        J(f'tl.set("#p{i}", {{opacity: 0}}, {pg["e"]:.4f});')
        for k, w in enumerate(pg["words"]):
            J(f'tl.set("#p{i}w{k}", {{color: "{GREEN}"}}, {w[1]:.4f});')
            grow = 1 + min(.07, 14 / max(60, len(w[0]) * .42 * size_of(pg)))      # long words grow less, so neighbours never touch
            J(f'tl.fromTo("#p{i}w{k}", {{scale: 1}}, {{scale: {grow:.3f}, duration: .09, ease: "power2.out", immediateRender: false}}, {w[1]:.4f});')
            if k + 1 < len(pg["words"]):
                base = YELLOW if KEY.match(re.sub(r"[^A-Za-z0-9]", "", w[0]).upper()) else "#ffffff"
                J(f'tl.set("#p{i}w{k}", {{color: "{base}", scale: 1}}, {w[2]:.4f});')
    page = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>Area 51 short {c}</title>
    <style>
      @font-face {{ font-family: "Barlow Condensed"; font-weight: 800; src: url(assets/fonts/BarlowCondensed-ExtraBold.ttf); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #000; font-family: "Barlow Condensed", sans-serif; }}
      .full {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }}
      video.full {{ object-fit: cover; display: block; }}
      #bz {{ transform-origin: {p.get("origin", "50% 40%")}; }}
      .ins {{ opacity: 0; overflow: hidden; }}
      #shade {{ background: linear-gradient(to top, rgba(0,0,0,.46) 0%, rgba(0,0,0,.2) 22%, rgba(0,0,0,0) 40%), linear-gradient(to bottom, rgba(0,0,0,.26) 0%, rgba(0,0,0,0) 20%); }}
      #flash {{ background: #eaffd6; opacity: 0; }}
      #hook {{ position: absolute; left: 60px; width: 960px; top: {p.get("hook_top", 286)}px; display: flex; flex-direction: column; align-items: center; gap: 16px; transform: rotate(-2.4deg); }}
      #hook div {{ font-weight: 800; line-height: 1; text-transform: uppercase; white-space: nowrap; border-radius: 12px; letter-spacing: .01em; }}
      .h1 {{ background: {GREEN}; color: {INK}; padding: 12px 34px 18px; box-shadow: 0 12px 0 rgba(0,0,0,.5), 0 22px 44px rgba(0,0,0,.45); }}
      .h2 {{ background: {INK}; color: #fff; padding: 12px 30px 18px; box-shadow: 0 10px 0 rgba(0,0,0,.4), 0 20px 40px rgba(0,0,0,.4); }}
      #caps {{ position: absolute; left: 64px; width: 952px; top: 1196px; height: 380px; }}
      .pg {{ position: absolute; left: 0; top: 0; width: 952px; height: 380px; display: flex; flex-wrap: wrap; align-content: center; justify-content: center;
             column-gap: .32em; row-gap: 0; font-weight: 800; line-height: 1.03; text-transform: uppercase; color: #fff; opacity: 0; letter-spacing: .008em; }}
      .w {{ position: relative; display: inline-block; isolation: isolate; white-space: nowrap; }}
      .w.key {{ color: {YELLOW}; }}
      .br {{ flex-basis: 100%; height: 0; }}
      .w::before {{ content: attr(data-t); position: absolute; left: 0; top: 0; z-index: -1; color: {INK}; -webkit-text-stroke: 15px {INK};
                    text-shadow: 0 7px 0 rgba(0,0,0,.85), 0 12px 28px rgba(0,0,0,.6); }}
    </style>
    <script src="assets/vendor/gsap.min.js"></script>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{int(D * 1e4 + 1e-6) / 1e4:.4f}" data-fps="30" data-width="1080" data-height="1920">
{chr(10).join(L)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {(chr(10) + "      ").join(js)}
      tl.set({{}}, {{}}, {D:.4f});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
    open(os.path.join(ROOT, c + ".html"), "w").write(page)
    return sorted(ev, key=lambda e: e["t"])


if __name__ == "__main__":
    build()
