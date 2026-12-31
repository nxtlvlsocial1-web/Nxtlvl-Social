"""Captions in the ASEAN (ActEast v3) style: Inter Tight 800, two short lines, white with yellow key words.
plan/words.json (word, key, t0, t1) -> plan/captions.json"""
import json, os
from PIL import ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = json.load(open(f"{ROOT}/plan/words.json"))
F = ImageFont.truetype(f"{ROOT}/assets/fonts/InterTight-wght.ttf", 62); F.set_variation_by_axes([800])
width = lambda ix: F.getlength(" ".join(W[i]["w"] for i in ix)) * .985
MAX = 900
WEAK = {"ki", "ka", "ke", "ko", "ne", "se", "mein", "to", "hi", "bhi", "hai", "hain", "tha", "thi", "the", "ji", "par", "pe", "hoon", "nahi", "raha", "rahe", "gaya", "gaye", "aaya", "kiya"}
def split(ix):
    """best two-line split, or one line"""
    if width(ix) <= 560 or len(ix) < 3:
        return [ix] if width(ix) <= MAX else None
    best = None
    for c in range(1, len(ix)):
        a, b = ix[:c], ix[c:]
        if max(width(a), width(b)) > MAX: continue
        s = abs(width(a) - width(b)) + (170 if W[b[0]]["w"].lower().strip(".,") in WEAK else 0)
        if best is None or s < best[0]: best = (s, [a, b])
    return best[1] if best else None
n = len(W); INF = 1e9; cost = [INF] * (n + 1); prev = [0] * (n + 1); cost[0] = 0
for e in range(1, n + 1):                       # best break points over the whole talk
    for s in range(max(0, e - 9), e):
        ix = list(range(s, e)); l = split(ix)
        if l is None: continue
        d = W[e - 1]["t1"] - W[s]["t0"]; last = W[e - 1]["w"]
        c = 6 + 1.2 * max(0, 1.1 - d) * 6 + max(0, d - 3.1) * 5 + (8 if len(ix) == 1 else 0) + (3 if len(ix) == 2 else 0)
        c += 0 if last[-1] in ".," else 4
        if e < n:
            nx = W[e]["w"].lower().strip(".,")
            if nx in WEAK: c += 9
            if W[e]["key"] and W[e - 1]["key"]: c += 9
            c -= min(3, max(0, W[e]["t0"] - W[e - 1]["t1"]) * 8)
        c += 14 * sum(1 for i in ix[:-1] if W[i]["w"][-1] == "." and "..." not in W[i]["w"])
        c += 1.5 * sum(1 for i in ix[:-1] if W[i]["w"][-1] == ",")
        if cost[s] + c < cost[e]: cost[e] = cost[s] + c; prev[e] = s
g = []; e = n
while e: g.append((prev[e], e)); e = prev[e]
g.reverse(); C = []
for k, (s, e) in enumerate(g):
    ix = list(range(s, e)); t0 = max(0, W[s]["t0"] - .05); nx = W[g[k + 1][0]]["t0"] - .05 if k + 1 < len(g) else 1e9
    C.append(dict(i=k, t0=round(t0, 3), t1=round(min(nx, W[e - 1]["t1"] + .5), 3), lines=split(ix), key=[i for i in ix if W[i]["key"]]))
json.dump(C, open(f"{ROOT}/plan/captions.json", "w"))
print(len(C), "captions; shortest %.2f s" % min(c["t1"] - c["t0"] for c in C), "widest", round(max(width(l) for c in C for l in c["lines"])))
for c in C: print(f'{c["t0"]:6.1f} {c["t1"]-c["t0"]:.1f} ' + " / ".join(" ".join(("*" if W[i]["key"] else "") + W[i]["w"] for i in l) for l in c["lines"]))
