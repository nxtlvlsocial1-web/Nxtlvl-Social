"""Wikimedia Commons public-domain image lookup and download, polite (identifying UA, retries with backoff on 429).

python3 build/pd_fetch.py search "query" [limit]        -> width x height | licence | artist | date | title
python3 build/pd_fetch.py get "File title" OUT.jpg [W]   -> downloads (a W-px thumbnail if W given), records cache/pd/pd.json
"""
import json, os, re, subprocess, sys, time

UA = "nxtlvl-media-research/1.0 (public-domain image lookup)"
API = "https://commons.wikimedia.org/w/api.php"
LOG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cache", "pd", "pd.json")


def curl(args, tries=6):
    for k in range(tries):
        r = subprocess.run(["curl", "-sS", "-m", "60", "-A", UA, "-w", "\n%{http_code}"] + args, capture_output=True)
        body, _, code = r.stdout.rpartition(b"\n")
        if code.strip() == b"200":
            return body
        time.sleep(3 * (k + 1))
    raise SystemExit(f"failed: {args[-1][:120]} ({code.strip().decode()})")


def api(**p):
    args = ["-G", API]
    for k, v in {**p, "format": "json"}.items():
        args[1:1] = ["--data-urlencode", f"{k}={v}"]
    return json.loads(curl(args))


def clean(s):
    return re.sub(r"\s+", " ", re.sub("<[^>]+>", "", s or "")).strip()


def info(pages):
    for p in pages:
        i = p["imageinfo"][0]
        m = i.get("extmetadata", {})
        yield p["title"], i, clean(m.get("LicenseShortName", {}).get("value")), clean(m.get("Artist", {}).get("value"))[:40], clean(m.get("DateTimeOriginal", {}).get("value"))[:25]


if sys.argv[1] == "search":
    d = api(action="query", generator="search", gsrsearch=sys.argv[2], gsrnamespace=6, gsrlimit=sys.argv[3] if len(sys.argv) > 3 else 15,
            prop="imageinfo", iiprop="url|size|extmetadata")
    for t, i, lic, a, dt in info(d.get("query", {}).get("pages", {}).values()):
        print(i["width"], "x", i["height"], "|", lic, "|", a, "|", dt, "|", t[5:100])
else:
    title, out = sys.argv[2], sys.argv[3]
    extra = {"iiurlwidth": sys.argv[4]} if len(sys.argv) > 4 else {}
    d = api(action="query", titles=title, prop="imageinfo", iiprop="url|size|extmetadata", **extra)
    (t, i, lic, a, dt), = info(d["query"]["pages"].values())
    if "public domain" not in lic.lower() and lic.lower() not in ("cc0", "pd"):
        raise SystemExit(f"not public domain: {lic}")
    url = i.get("thumburl") or i["url"]
    open(out, "wb").write(curl([url]))
    log = json.load(open(LOG)) if os.path.exists(LOG) else {}
    log[os.path.basename(out)] = {"title": t, "page": i["descriptionurl"], "file": url, "licence": lic, "artist": a, "date": dt}
    json.dump(log, open(LOG, "w"), indent=1)
    print("saved", out, i["width"], "x", i["height"], lic)
