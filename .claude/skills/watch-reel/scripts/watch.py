#!/usr/bin/env python3
"""Watch an Instagram reel, a YouTube video or Short, or a local video file.

Writes into OUT_DIR:
  meta.json        caption, creator, stats, duration, size, cut times
  sheet.jpg        contact sheet of evenly spaced frames (look at this first)
  frames/*.jpg     the same frames, one file each, named by second
  cuts.jpg         one frame per detected shot (local and Instagram only)
  transcript.txt   spoken words, if any (--no-transcript to skip)
  video.mp4        the video itself (Instagram and local only)
  summary.md       everything above in one readable page

Usage:
  python3 watch.py URL_OR_FILE [OUT_DIR] [--frames 12] [--no-transcript]

Network: YepAPI (api.yepapi.com) for Instagram and YouTube, ElevenLabs
(api.elevenlabs.io) for speech-to-text. In cloud sessions both keys are
injected by the proxy, so the placeholder keys below are replaced. Locally,
set YEPAPI_KEY and ELEVENLABS_API_KEY.

The fallback for tools/see_link.py: use it when Instagram refuses anonymous
access (rate limit) or when a YouTube video needs frames. Never pass cookies or
pose as a browser. A watched reel is a reference only, never reused in a video.

Costs: Instagram reel ~$0.01, YouTube ~$0.02 + $0.01 per frame, plus
ElevenLabs speech-to-text by audio length.
"""
import json, os, re, subprocess, sys, shutil, urllib.request, urllib.error

YEP = "https://api.yepapi.com"
YEP_KEY = os.environ.get("YEPAPI_KEY", "yep_sk_placeholder")
XI_KEY = os.environ.get("ELEVENLABS_API_KEY", "sk_placeholder")


def die(msg):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(1)


def yep(path, body):
    req = urllib.request.Request(
        YEP + path, data=json.dumps(body).encode(), method="POST",
        headers={"x-api-key": YEP_KEY, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            d = json.load(r)
    except urllib.error.HTTPError as e:
        try:
            d = json.load(e)
        except Exception:
            die(f"YepAPI {path} returned HTTP {e.code}")
    if not d.get("ok"):
        die(f"YepAPI {path}: {d.get('error')}")
    return d["data"]


def fetch(url, dest):
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=180) as r, open(dest, "wb") as f:
        shutil.copyfileobj(r, f)


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "csv=p=0", path]).stdout.strip()
    return float(out or 0)


def size(path):
    out = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
               "stream=width,height", "-of", "csv=p=0", path]).stdout.strip()
    return out.replace(",", "x")


def tile_dims(n):
    cols = n if n <= 4 else (4 if n > 6 else 3)
    return cols, -(-n // cols)


def frames_from_video(path, out, n):
    d = duration(path)
    fdir = os.path.join(out, "frames")
    os.makedirs(fdir, exist_ok=True)
    times = [round(d * (i + 0.5) / n, 2) for i in range(n)]
    for t in times:
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", path, "-frames:v", "1",
             "-vf", "scale=360:-2", os.path.join(fdir, f"t{t:07.2f}s.jpg")])
    cols, rows = tile_dims(n)
    run(["ffmpeg", "-v", "error", "-y", "-pattern_type", "glob", "-i",
         os.path.join(fdir, "t*.jpg"), "-vf", f"tile={cols}x{rows}:padding=4",
         "-frames:v", "1", os.path.join(out, "sheet.jpg")])
    return times


def cuts(path, out):
    """Shot-change times via ffmpeg scene detection, plus one frame per shot."""
    r = run(["ffmpeg", "-v", "info", "-i", path, "-vf",
             "select='gt(scene,0.32)',showinfo", "-an", "-f", "null", "-"])
    ts = [round(float(m), 2) for m in re.findall(r"pts_time:([\d.]+)", r.stderr)]
    starts = [0.0] + ts
    shots = [round(min(s + 0.15, duration(path) - 0.05), 2) for s in starts][:16]
    cdir = os.path.join(out, "shots")
    os.makedirs(cdir, exist_ok=True)
    for t in shots:
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", path, "-frames:v", "1",
             "-vf", "scale=300:-2", os.path.join(cdir, f"s{t:07.2f}.jpg")])
    cols, rows = tile_dims(len(shots))
    run(["ffmpeg", "-v", "error", "-y", "-pattern_type", "glob", "-i",
         os.path.join(cdir, "s*.jpg"), "-vf", f"tile={cols}x{rows}:padding=4",
         "-frames:v", "1", os.path.join(out, "cuts.jpg")])
    return ts


def transcribe(path, out):
    audio = os.path.join(out, "audio.mp3")
    r = run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vn", "-ac", "1", "-ar", "16000",
             "-b:a", "48k", audio])
    if r.returncode or not os.path.exists(audio) or os.path.getsize(audio) < 2000:
        return ""
    r = run(["curl", "-s", "--max-time", "180", "-X", "POST",
             "https://api.elevenlabs.io/v1/speech-to-text", "-H", f"xi-api-key: {XI_KEY}",
             "-F", "model_id=scribe_v1", "-F", f"file=@{audio}"])
    try:
        d = json.loads(r.stdout)
    except Exception:
        return ""
    return (d.get("text") or "").strip()


def ig_shortcode(url):
    m = re.search(r"instagram\.com/(?:[^/]+/)?(?:reel|reels|p|tv)/([A-Za-z0-9_-]+)", url)
    return m.group(1) if m else None


def yt_id(url):
    m = re.search(r"(?:v=|youtu\.be/|shorts/|embed/|live/)([A-Za-z0-9_-]{11})", url)
    return m.group(1) if m else None


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = sys.argv[1:]
    if not args:
        die(__doc__)
    src = args[0]
    out = os.path.abspath(args[1] if len(args) > 1 else "reel-watch")
    n = 12
    if "--frames" in flags:
        n = max(4, min(24, int(flags[flags.index("--frames") + 1])))
        if str(n) in args:
            args.remove(str(n))
            out = os.path.abspath(args[1] if len(args) > 1 else "reel-watch")
    want_tx = "--no-transcript" not in flags
    os.makedirs(out, exist_ok=True)
    meta = {"source": src}
    video = None

    if os.path.exists(src):
        video = os.path.join(out, "video.mp4")
        if os.path.abspath(src) != video:
            shutil.copy(src, video)
        meta["platform"] = "local file"
    elif ig_shortcode(src):
        d = yep("/v1/instagram/post", {"shortcode": src})
        meta.update(platform="instagram", shortcode=d.get("shortcode"),
                    creator=(d.get("owner") or {}).get("username"),
                    caption=d.get("caption"), likes=d.get("like_count"),
                    comments=d.get("comment_count"), views=d.get("video_view_count"),
                    posted=d.get("taken_at"), is_video=d.get("is_video"))
        if not d.get("video_url"):
            die("This post has no video (it may be a photo or carousel).")
        video = os.path.join(out, "video.mp4")
        fetch(d["video_url"], video)
    elif yt_id(src):
        vid = yt_id(src)
        d = yep("/v1/youtube/video", {"id": vid})
        dur = float(d.get("lengthSeconds") or d.get("duration") or 0)
        meta.update(platform="youtube", id=vid, title=d.get("title"),
                    creator=d.get("channelTitle") or d.get("author") or d.get("channelName"),
                    views=d.get("viewCount"), description=(d.get("description") or "")[:1500],
                    duration=dur)
        fdir = os.path.join(out, "frames")
        os.makedirs(fdir, exist_ok=True)
        times = [max(1, int(dur * (i + 0.5) / n)) for i in range(n)] if dur else [5 * (i + 1) for i in range(n)]
        for t in times:
            try:
                f = yep("/v1/youtube/screenshot", {"id": vid, "timestamp": str(t), "resolution": "360p"})
                fetch(f["url"], os.path.join(fdir, f"t{t:07.2f}s.jpg"))
            except SystemExit:
                pass
        cols, rows = tile_dims(len(times))
        run(["ffmpeg", "-v", "error", "-y", "-pattern_type", "glob", "-i",
             os.path.join(fdir, "t*.jpg"), "-vf", f"scale=360:-2,tile={cols}x{rows}:padding=4",
             "-frames:v", "1", os.path.join(out, "sheet.jpg")])
        meta["frame_times"] = times
        if want_tx:
            try:
                t = yep("/v1/youtube/transcript", {"id": vid})
                segs = t.get("transcript") or t.get("segments") or t.get("content") or []
                text = " ".join((s.get("text") or s.get("snippet", {}).get("text") or "") if isinstance(s, dict) else str(s) for s in segs).strip()
                open(os.path.join(out, "transcript.txt"), "w").write(text)
                meta["transcript_chars"] = len(text)
            except SystemExit:
                meta["transcript_chars"] = 0
    else:
        die("Give an Instagram reel/post link, a YouTube link, or a video file path.")

    if video:
        meta.update(duration=round(duration(video), 2), size=size(video))
        meta["frame_times"] = frames_from_video(video, out, n)
        ct = cuts(video, out)
        meta["cut_times"] = ct
        meta["shots"] = len(ct) + 1
        meta["avg_shot_seconds"] = round(meta["duration"] / (len(ct) + 1), 2)
        if want_tx:
            text = transcribe(video, out)
            open(os.path.join(out, "transcript.txt"), "w").write(text)
            meta["transcript_chars"] = len(text)

    json.dump(meta, open(os.path.join(out, "meta.json"), "w"), indent=2, ensure_ascii=False)
    lines = [f"# Watched: {meta.get('title') or meta.get('shortcode') or src}", ""]
    for k in ["platform", "creator", "duration", "size", "views", "likes", "comments", "shots", "avg_shot_seconds"]:
        if meta.get(k) not in (None, ""):
            lines.append(f"- {k}: {meta[k]}")
    if meta.get("cut_times"):
        lines.append(f"- cuts at: {', '.join(str(c) + 's' for c in meta['cut_times'][:30])}")
    if meta.get("caption") or meta.get("description"):
        lines += ["", "## Caption", "", (meta.get("caption") or meta.get("description") or "")[:1500]]
    tx = os.path.join(out, "transcript.txt")
    if os.path.exists(tx) and os.path.getsize(tx):
        lines += ["", "## Transcript", "", open(tx).read()[:4000]]
    lines += ["", "## Look at", "", f"- {out}/sheet.jpg (evenly spaced frames)"]
    if os.path.exists(os.path.join(out, "cuts.jpg")):
        lines.append(f"- {out}/cuts.jpg (one frame per shot)")
    open(os.path.join(out, "summary.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
