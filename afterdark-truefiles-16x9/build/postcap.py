"""Caption, YouTube title and cover time for one part of a vertical part series.

python3 build/postcap.py <key> <n>     prints JSON: title, caption (Instagram), youtube (description), cover_ms
Reads stories/posts/<key>.json (hook, body, question and title per part) and stories/<key>_parts.json (on-screen titles).
Plain text: no emojis, lowercase hashtags, the hook first and a question and a follow line at the end.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cap(key, n):
    P = json.load(open(os.path.join(ROOT, "stories", "posts", f"{key}.json")))
    T = json.load(open(os.path.join(ROOT, "stories", f"{key}_parts.json")))["titles"]
    parts = P["parts"]; N = len(parts); p = parts[n - 1]
    nxt = T[n].replace("\\N", " ") if n < N else None
    if nxt and nxt.isupper():   # on-screen titles in capitals read as shouting in a caption: use title case there
        small = {"a", "an", "and", "at", "by", "for", "in", "of", "on", "or", "the", "to"}
        nxt = " ".join(w if any(c.isdigit() for c in w) else w.capitalize() if i == 0 or w.lower() not in small else w.lower() for i, w in enumerate(nxt.split()))   # codes like 6EQUJ5 stay as they are
    lines = [p["hook"], "", p["body"], "",
             f"Part {n} of {N}: {P['series']}, told in 3D. An animated retelling of real events; the scenes are dramatized.", ""]
    if nxt:
        lines += [f"Part {n + 1}, \"{nxt}\", comes next on my profile.", ""]
    else:
        lines += ["Missed the start? Part 1 is on my profile.", ""]
    lines += [p["q"] + " Tell me in the comments.",
              "Follow @nxtlvlafterdark " + ("so you don't miss the next part." if nxt else "for more true files."), "", P["tags"]]
    ig = "\n".join(lines)
    yt = ig.replace("Follow @nxtlvlafterdark", "Subscribe to Nxtlvl After Dark").replace("on my profile", "on the channel") + " #shorts"
    assert len(p["title"]) <= 100 and "<" not in yt and ">" not in yt and len(yt.encode()) < 5000 and len(ig) < 2200
    assert all(t == t.lower() for t in P["tags"].split())
    return {"title": p["title"], "caption": ig, "youtube": yt, "cover_ms": 900}


if __name__ == "__main__":
    print(json.dumps(cap(sys.argv[1], int(sys.argv[2])), indent=1))
