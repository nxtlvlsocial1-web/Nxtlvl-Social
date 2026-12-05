"""Swap in the owner's ElevenLabs take (George, v4, assets/audio/george/george_v4.mp3) as the reel's voice.

The take reads the client wording straight through in 27.8 s; the reel needs 40-45 s and room to breathe. Each sentence is
cut from the take at its Whisper word times (cache/george_words.json, small.en, word-perfect), slowed 6 % with rubberband
(pitch kept; reads as measured, not slow), and laid on the timeline with documentary pauses: a long beat before each
"But wait" (where the music dips) and short ones inside the exchanges. Writes assets/audio/vo.wav (-16 LUFS),
plan/words.json and plan/sentences.json in the format prep.py / generate.py / sfx_mix.py read. The earlier voice's files
are kept in assets/audio/prev/ and plan/prev/.
python3 build/vo_george.py
"""
import json
import os
import re
import shutil
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "audio", "george", "george_v4.mp3")
GW = json.load(open(os.path.join(ROOT, "cache", "george_words.json")))
TEMPO = .94
LEAD = .5
LINES = [("j00", "Is there something which you would like to understand about your own body, while exercising?"),
         ("j01", "Built for international cricket and other sports."),
         ("j02", "But wait."),
         ("j03", "I am a beginner, can I use the system?"),
         ("j04", "Yes, only if you possess the commitment to take it up and complete the process."),
         ("j05", "But wait, has this module been tested by players?"),
         ("j06", "Yes."),
         ("j07", "Many players have tested the SST module."),
         ("j08", "Want to understand more?"),
         ("j09", "Get in touch with Sports Science Technology.")]
# pause after each line, word end to next word start, on the final timeline (s)
GAP = {"j00": 1.4, "j01": 2.0, "j02": .55, "j03": 1.1, "j04": 1.8, "j08": .6}
# owner: the players-tested exchange is skipped ("it was not what was written"); the take still holds it, so its words are
# matched (to keep the cut points right) but never placed
SKIP = {"j05", "j06", "j07"}


def run(cmd):
    subprocess.run(cmd, check=True, capture_output=True)


def main():
    a, p = os.path.join(ROOT, "assets", "audio"), os.path.join(ROOT, "plan")
    for d, names in ((os.path.join(a, "prev"), ["vo.wav"]), (os.path.join(p, "prev"), ["words.json", "sentences.json"])):
        os.makedirs(d, exist_ok=True)
        for n in names:
            src = os.path.join(os.path.dirname(d), n)
            if os.path.exists(src) and not os.path.exists(os.path.join(d, n)):
                shutil.copy(src, os.path.join(d, n))
    # assign the take's words to the script lines in order (the transcript matches the script word for word)
    i, groups = 0, []
    for lid, text in LINES:
        n = len(text.split())
        g = GW[i:i + n]
        assert [re.sub(r"\W", "", x["w"].lower()) for x in g] == [re.sub(r"\W", "", x.lower()) for x in text.split()], (lid, g)
        groups.append((lid, g))
        i += n
    assert i == len(GW)
    work = os.path.join(ROOT, "cache", "george")
    os.makedirs(work, exist_ok=True)
    words, parts, t = [], [], LEAD
    for k, (lid, g) in enumerate(groups):
        prev_end = groups[k - 1][1][-1]["t1"] if k else 0.0
        next_start = groups[k + 1][1][0]["t0"] if k + 1 < len(groups) else g[-1]["t1"] + .4
        s0 = max(prev_end + (g[0]["t0"] - prev_end) / 2, g[0]["t0"] - .12) if k else max(0.0, g[0]["t0"] - .05)
        s1 = min(g[-1]["t1"] + .2, g[-1]["t1"] + (next_start - g[-1]["t1"]) / 2)
        if lid in SKIP:
            continue
        seg = os.path.join(work, f"{lid}.wav")
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{s0:.3f}", "-to", f"{s1:.3f}", "-i", SRC, "-af",
             f"aresample=48000,rubberband=tempo={TEMPO}:pitchq=quality,afade=t=in:d=0.01,afade=t=out:st={(s1 - s0) / TEMPO - .03:.3f}:d=0.03",
             "-ac", "1", "-c:a", "pcm_s16le", seg])
        at = t - (g[0]["t0"] - s0) / TEMPO          # place the segment so its first word starts at t
        for x in g:
            words.append({"line": lid, "w": x["w"], "t0": round(at + (x["t0"] - s0) / TEMPO, 3), "t1": round(at + (x["t1"] - s0) / TEMPO, 3)})
        parts.append((at, seg))
        t = words[-1]["t1"] + GAP.get(lid, 0)
    end = words[-1]["t1"] + .6
    inputs, fc = [], []
    for j, (at, seg) in enumerate(parts):
        inputs += ["-i", seg]
        ms = int(round(at * 1000))
        fc.append(f"[{j}:a]adelay={ms}|{ms}[p{j}]")
    fc.append("".join(f"[p{j}]" for j in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,atrim=0:{end:.2f}[mix]")
    raw = os.path.join(work, "vo_raw.wav")
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[mix]", "-ar", "48000", raw])
    r = subprocess.run(["ffmpeg", "-i", raw, "-af", "loudnorm=I=-16:TP=-2:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    m = json.loads(re.findall(r"\{[^{}]*\}", r.stderr)[-1])
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af",
         f"loudnorm=I=-16:TP=-2:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
         f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true", "-ar", "48000", "-ac", "1",
         os.path.join(a, "vo.wav")])
    json.dump(words, open(os.path.join(p, "words.json"), "w"), indent=0)
    json.dump({k: v for k, v in LINES if k not in SKIP}, open(os.path.join(p, "sentences.json"), "w"), indent=1)
    for lid, _ in LINES:
        if lid in SKIP:
            continue
        w = [x for x in words if x["line"] == lid]
        print(f"{lid} {w[0]['t0']:6.2f}-{w[-1]['t1']:6.2f}  {' '.join(x['w'] for x in w)}")
    print(f"voice ends {words[-1]['t1']:.2f} s")


if __name__ == "__main__":
    main()
