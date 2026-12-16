#!/usr/bin/env bash
# Download Pexels clips by id through Pexels' public "Free download" link (a plain curl; Pexels licence, free for
# commercial use, no credit required). Writes footage/pexels/<id>.mp4 and footage/pexels/pexels.json.
# bash build/fetch.sh ID [ID ...]
cd "$(dirname "$0")/.." || exit 1
D=footage/pexels
for id in "$@"; do
  [ -s "$D/$id.mp4" ] && continue
  loc=$(curl -s -I -m 15 "https://www.pexels.com/download/video/$id/" | tr -d '\r' | awk 'tolower($1)=="location:"{print $2}')
  [ -z "$loc" ] && { echo "$id no file"; continue; }
  curl -sS -L -m 300 -o "$D/$id.mp4" "$loc" && echo "$id $loc" >> "$D/urls.txt"
done
python3 - <<'PY'
import json, os, subprocess
d = "footage/pexels"
urls = dict(l.split() for l in open(os.path.join(d, "urls.txt")))
out = {}
for vid, url in sorted(urls.items()):
    p = os.path.join(d, vid + ".mp4")
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration",
                                   "-of", "json", p], capture_output=True, text=True).stdout)
    s = j["streams"][0]
    out[vid] = {"file": url, "page": f"https://www.pexels.com/video/{vid}/", "w": s["width"], "h": s["height"], "fps": s["r_frame_rate"],
                "dur": round(float(j["format"]["duration"]), 2), "licence": "Pexels licence"}
json.dump(out, open(os.path.join(d, "pexels.json"), "w"), indent=1)
for k, v in out.items(): print(k, v["w"], v["h"], v["fps"], v["dur"])
PY
