"""Ledger of the stock B-roll each video has used, so no clip appears in two videos (owner rule, 2026-12-14).

The ledger is brands/<client>/broll_used.json: {"pexels:<id>": [{"project": "...", "slot": "..."}], ...}.
A clip counts as used once it is in a rendered preview or final; alternates that were downloaded but never cut in do
not count. Check before cutting B-roll for a new video, record once the clips are in the preview.

python3 tools/broll_ledger.py check  CLIENT PROJECT ID [ID ...]           exit 1 if any id belongs to another video
python3 tools/broll_ledger.py add    CLIENT PROJECT ID[=slot] [...]        record ids for PROJECT
python3 tools/broll_ledger.py remove CLIENT PROJECT ID [ID ...]            drop ids swapped out before the video went out
python3 tools/broll_ledger.py list   CLIENT [PROJECT]

IDs are Pexels ids by default; prefix another source as "<source>:<id>" (e.g. pixabay:12345).
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def key(raw):
    return raw if ":" in raw else f"pexels:{raw}"


def path(client):
    return os.path.join(ROOT, "brands", client, "broll_used.json")


def load(client):
    p = path(client)
    return json.load(open(p)) if os.path.exists(p) else {}


def save(client, d):
    with open(path(client), "w") as f:
        json.dump(dict(sorted(d.items())), f, indent=1)
        f.write("\n")


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    cmd, client = argv[0], argv[1]
    d = load(client)
    if cmd == "list":
        proj = argv[2] if len(argv) > 2 else None
        for k, uses in sorted(d.items()):
            for u in uses:
                if proj is None or u["project"] == proj:
                    print(f'{k:22s} {u["project"]:26s} {u.get("slot", "")}')
        return 0
    if len(argv) < 4:
        sys.exit(__doc__)
    proj, ids = argv[2], argv[3:]
    if cmd == "check":
        bad = 0
        for raw in ids:
            k = key(raw.split("=")[0])
            other = [u for u in d.get(k, []) if u["project"] != proj]
            if other:
                bad += 1
                print(f'USED BEFORE  {k}  in ' + ", ".join(f'{u["project"]} ({u.get("slot", "")})' for u in other))
        print(f"{len(ids) - bad} of {len(ids)} clips are new to {client}" + ("" if bad else ": OK"))
        return 1 if bad else 0
    if cmd == "add":
        for raw in ids:
            k, _, slot = raw.partition("=")
            uses = d.setdefault(key(k), [])
            if not any(u["project"] == proj for u in uses):
                uses.append({"project": proj, "slot": slot})
        save(client, d)
        return 0
    if cmd == "remove":
        for raw in ids:
            k = key(raw)
            d[k] = [u for u in d.get(k, []) if u["project"] != proj]
            if not d[k]:
                del d[k]
        save(client, d)
        return 0
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
