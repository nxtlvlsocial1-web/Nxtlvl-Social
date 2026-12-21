"""Writes out/<file>/youtube.json: the YouTube title and description (with chapters from the timeline) for an episode.

python3 build/meta.py file02 [file03 ...]
House rules: no emojis, hashtags all lowercase, no keyword CTA (nothing to DM); it opens with the hook.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORY = {"file02": "file02-one-light-rule.txt", "file03": "file03-13-maple-street.txt", "file04": "file04-october-truck.txt",
         "file05": "file05-3am-wave.txt", "file06": "file06-snowman-rule.txt", "file07": "file07-thirteenth-caroler.txt"}
TAGS = {"file02": "#scarystories #horrorstories #creepypasta #horror #afterdarkfiles #nosleep #suburbanhorror",
        "file03": "#scarystories #horrorstories #creepypasta #horror #afterdarkfiles #pizzadelivery #nosleep",
        "file04": "#scarystories #horrorstories #creepypasta #horror #afterdarkfiles #nosleep #suburbanhorror",
        "file05": "#scarystories #horrorstories #creepypasta #horror #afterdarkfiles #3am #nosleep",
        "file06": "#scarystories #horrorstories #creepypasta #horror #afterdarkfiles #winterhorror #snowman",
        "file07": "#scarystories #horrorstories #creepypasta #horror #afterdarkfiles #christmashorror #christmas"}


def stamp(t):
    t = int(t)
    return f"{t // 60:02d}:{t % 60:02d}"


def main(key):
    tl = json.load(open(os.path.join(ROOT, "out", key, "timeline.json")))
    src = open(os.path.join(ROOT, "stories", STORY[key])).read()
    body = src.split("\n---\n", 1)[1]
    cold = body.split("[title]")[0]
    hook = " ".join(l.strip() for l in cold.split("\n") if l.strip() and not l.startswith("["))
    outro = body.split("[outro]")[1]
    q = re.search(r"tell me in the comments: (.*)$", " ".join(l for l in outro.split("\n") if not l.startswith("[")), re.I)
    question = q.group(1).strip() if q else "What would you have done?"
    question = question[0].upper() + question[1:]
    ch = [("00:00", "Cold open"), (stamp(tl["title_at"]), f"File {tl['file']}: {tl['title']}")]
    for c in tl["cards"]:
        ch.append((stamp(c["start"]), " ".join(w if re.search(r"[0-9]", w) or w in ("AM", "PM") else w[:1].upper() + w[1:].lower() for w in c["text"].split())))
    ch.append((stamp(tl["outro_at"]), "End of the file"))
    chapters = "\n".join(f"{a} {b}" for a, b in ch)
    desc = (f"{hook}\n\n"
            f"AFTERDARK FILES are stories from Maple Street, told after dark. This is File {tl['file']}: {tl['title']}.\n\n"
            f"{question} Tell me in the comments.\n\n"
            f"Chapters\n{chapters}\n\n"
            "New files from Maple Street every week. Subscribe so you don't miss the next one.\n\n"
            "This story is fiction. Any resemblance to real people or places is coincidental.\n\n"
            f"{TAGS[key]}")
    desc = desc.replace("<", "").replace(">", "")
    title = tl["yt_title"]
    assert len(title) <= 100, (key, len(title))
    assert len(desc.encode()) <= 5000
    out = {"title": title, "description": desc}
    json.dump(out, open(os.path.join(ROOT, "out", key, "youtube.json"), "w"), indent=1)
    print(key, len(title), "chars title,", len(desc.encode()), "bytes description")


if __name__ == "__main__":
    for k in sys.argv[1:]:
        main(k)
