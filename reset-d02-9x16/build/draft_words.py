"""Draft word timings for building before the voiceover arrives (plan/words.json).
Each line gets a start and end; its words share the time by length. Replaced by the real
transcription of assets/vo/d02_vo.mp3 once the owner records it."""
import json, pathlib
P = pathlib.Path(__file__).resolve().parent.parent
LINES = [
    (0.00, 1.45, "Spotify gives you a Wrapped."),
    (1.60, 3.20, "For Instagram... you build your own."),
    (3.45, 5.70, "Open your Reels tab and scroll back to January."),
    (5.90, 7.85, "Screenshot your five most-viewed reels."),
    (8.05, 10.60, "Paste them into ChatGPT or Claude with my prompt."),
    (10.90, 11.55, "Best hook."), (11.70, 12.35, "Best topic."), (12.50, 13.40, "Biggest flop."),
    (13.75, 15.95, "Then ask... \"What should I stop posting?\""),
    (16.15, 17.25, "That one stings."),
    (17.65, 20.15, "Comment WRAPPED and I'll send you the prompt."),
]
out = []
for s, e, txt in LINES:
    ws = txt.split()
    wt = [len(w.strip('.,"?!')) + 2 for w in ws]
    tot, t = sum(wt), s
    for w, k in zip(ws, wt):
        d = (e - s) * k / tot
        out.append({"w": w, "s": round(t, 3), "e": round(t + d * 0.92, 3)})
        t += d
(P / "plan/words.json").write_text(json.dumps(out, indent=0))
print(len(out), "draft words, last ends", out[-1]["e"])
