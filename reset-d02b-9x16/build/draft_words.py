"""Draft word timings for building before the voiceover arrives (plan/words.json).
Each line gets a start and end; its words share the time by length. Replaced by the real
transcription of assets/vo/d02b_vo.mp3 (build/transcribe_vo.py) once the owner records it."""
import json, pathlib
P = pathlib.Path(__file__).resolve().parent.parent
LINES = [
    (0.00, 1.45, "Spotify gives you a Wrapped."),
    (1.65, 3.85, "Instagram doesn't... so ask Creedom for yours."),
    (4.15, 5.85, 'Type: "Send my 2026 Wrapped."'),
    (6.10, 10.10, "Cree checks your numbers, looks up your reels... and lays it all out."),
    (10.45, 11.55, "Followers gained."), (11.70, 12.80, "Followers lost."), (12.95, 14.05, "Your peak month."),
    (14.20, 15.60, "Your most played reel."),
    (15.95, 18.20, 'Then ask... "Why didn\'t my last reel work?"'),
    (18.40, 19.50, "That one stings."),
    (19.90, 22.30, "Comment WRAPPED and I'll send you the link."),
]
out = []
for s, e, txt in LINES:
    ws = txt.split()
    wt = [len(w.strip('.,"?!:')) + 2 for w in ws]
    tot, t = sum(wt), s
    for w, k in zip(ws, wt):
        d = (e - s) * k / tot
        out.append({"w": w, "s": round(t, 3), "e": round(t + d * 0.92, 3)})
        t += d
(P / "plan/words.json").write_text(json.dumps(out, indent=0))
(P / "plan/words_draft.json").write_text(json.dumps(out, indent=0))
print(len(out), "draft words, last ends", out[-1]["e"])
