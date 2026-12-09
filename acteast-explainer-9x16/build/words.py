"""Script and timing for the ActEast explainer from the owner's word-timed transcript (plan/transcript_raw.json, made
from the same mic take). Hindi words arrive in Devanagari; the captions are in Roman Hinglish, so every Devanagari word
is mapped to its Roman spelling (ROM), one for one, keeping each word's own timing. Two slips of the tongue are left out
of the captions (SKIP). Then the words are cut into captions at phrase ends (CAPS, hand-broken), two lines at most, with the key
phrase of each caption marked for the saffron highlight.
python3 build/words.py  ->  plan/words.json, plan/captions.json
"""
import json
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = {
    "करने": "karne", "के": "ke", "लिए": "liye", "गए": "gaye", "हुए": "hue", "थे": "the", "अगर": "agar", "आप": "aap", "इस": "is",
    "को": "ko", "देखेंगे": "dekhenge", "तो": "toh", "इसमें": "ismein", "सारी": "saari", "की": "ki", "दिखेंगी": "dikhengi", "जो": "jo",
    "उसका": "uska", "है": "hai", "अब": "ab", "इसके": "iske", "अंदर": "andar", "नहीं": "nahi", "तब": "tab", "भी": "bhi", "अपना": "apna",
    "और": "aur", "पैसा": "paisa", "इन": "in", "सारे": "saare", "देशों": "deshon", "में": "mein", "उनसे": "unse", "मिलने": "milne",
    "जाने": "jaane", "आने": "aane", "करता": "karta", "का": "ka", "ऐसा": "aisa", "क्यों": "kyun", "यह": "yeh", "समझना": "samajhna",
    "हम": "hum", "सबके": "sabke", "जरूरी": "zaroori", "दो": "do", "फायदे": "fayde", "हैं": "hain", "एक": "ek", "दूसरा": "doosra",
    "पर": "par", "पहला": "pehla", "अभी": "abhi", "मोदी": "Modi", "जी": "ji", "ने": "ne", "वहां": "wahan", "ना": "na", "करी": "kari",
    "किया": "kiya", "भाषा": "bhasha", "बनते": "bante", "वो": "woh", "जाकर": "jaakar", "जब": "jab", "करते": "karte", "आंध्र": "Andhra",
    "प्रदेश": "Pradesh", "तमिलनाडु": "Tamil Nadu", "उड़ीसा": "Odisha", "या": "ya", "फिर": "phir", "वेस्ट": "West", "बंगाल": "Bengal",
    "उससे": "usse", "जान": "jaan", "काफी": "kaafi", "होता": "hota", "दोनों": "dono", "ज्यादा": "zyada", "आते": "aate", "इनको": "inko",
    "अच्छे": "achhe", "से": "se", "पता": "pata", "कैसे": "kaise", "करना": "karna", "बाद": "baad", "होगा": "hoga", "क्या": "kya",
    "कि": "ki", "लोगों": "logon", "ले": "le", "पाएंगे": "paayenge", "भाई": "bhai", "वाला": "wala", "लेंगे": "lenge", "हो": "ho",
    "पाएगी": "paayegi", "कहां-कहां": "kahan-kahan", "बहुत": "bahut", "ही": "hi", "दूर": "door", "होते": "hote", "एकदम": "ekdum",
    "पास": "paas", "उन": "un", "सबको": "sabko", "खाली": "khaali", "कराना": "karana", "आ": "aa", "जाएगा": "jaayega", "उसके": "uske",
    "पानी": "paani", "बीच": "beech", "लोग": "log", "अपने": "apne", "जिंदा": "zinda", "वापस": "wapas", "लेकर": "lekar", "पाते": "paate",
    "जा": "ja", "चीजें": "cheezein", "इनके": "inke", "संग": "sang", "होंगी": "hongi", "सीख": "seekh", "देखिए": "dekhiye", "तक": "tak",
    "दुनिया": "duniya", "इतना": "itna", "गुजरता": "guzarta", "पूरा": "poora", "इसी": "isi", "बिल्कुल": "bilkul", "बनती": "banti",
    "साथ": "saath", "लड़ाई-झगड़े": "ladai-jhagde", "चलते": "chalte", "रहते": "rehte", "थोड़े": "thode", "क्योंकि": "kyunki", "बड़ा": "bada",
    "मानता": "maanta", "हमारा": "hamara", "उस": "us", "रहेगा": "rahega", "वजह": "wajah", "होती": "hoti", "हमने": "humne", "कर": "kar",
    "ली": "li", "दूसरी": "doosri", "जैसे": "jaise", "सबकी": "sabki", "सके": "sake", "सब": "sab", "कुछ": "kuch", "मिलता": "milta",
    "बनकर": "bankar", "तरफ": "taraf", "देश": "desh", "फायदा": "fayda", "वगैरह": "vagairah", "जय": "Jai", "हिंद": "Hind", "भारत": "Bharat",
}
# slips left out of the captions: (word index, raw text) "aane [ka] wala hai", "India's [East,] Act East Policy"
SKIP = {("का", 77.04), ("East,", 170.08)}
LINE = 27
POST = {"mein", "ko", "ke", "liye", "se", "par", "hai", "hain", "toh", "ki", "ka", "tak", "bhi", "the", "baad", "aur", "ne"}
CAPS = [
    "Prime Minister Modi / recently [ASEAN Summit]", "attend karne ke liye / [Philippines] gaye hue the.",
    "Agar aap is [map] ko / dekhenge toh ismein saari", "[Association of / Southeast Asian Nations]",
    "ki countries dikhengi / jo uska [part] hai.", "Ab iske andar / India toh [nahi hai],", "tab bhi India apna / [time aur paisa]",
    "in saare deshon ki / association mein,", "unse milne mein, / jaane mein, aane mein", "[invest] karta hai.", "India is group ka",
    "[comprehensive / strategic partner] bhi hai.", "Ab aisa [kyun] hai,", "yeh samajhna hum / sabke liye zaroori hai.",
    "Iske [do fayde] hain,", "ek [internally] / India ke liye", "aur doosra / [geopolitically]",
    "world level par bhi / India ki position ke liye.", "Pehla hai, / abhi Modi ji ne wahan par", "na ek [deal] sign kari,",
    "[joint statement] / adopt kiya", "[disaster management] / cooperation par.", "Simple bhasha mein / [Bay of Bengal] mein",
    "jo bhi [cyclones] / bante hain,", "ab woh jaakar jab / problem create karte hain", "[Andhra Pradesh], / [Tamil Nadu],",
    "[Odisha] ya phir / [West Bengal] mein,", "toh usse [jaan] ka / aur [property] ka", "kaafi [loss] hota hai.",
    "But agar aap yeh / deshon ko dekhenge", "[ASEAN] nations mein,", "toh ismein [Philippines] / aur [Vietnam] hain.",
    "In dono deshon mein / [zyada cyclones] aate hain.", "Inko zyada / achhe se pata hai", "inko [handle] / kaise karna hai.",
    "Ab is deal, / is [joint statement] ke baad", "ab hoga kya ki", "in logon se hum / [help] le paayenge",
    "[prediction] mein ki bhai / cyclone aane wala hai.", "Jab hum prediction / mein help lenge toh",
    "[preparation] mein / help ho paayegi ki", "bhai kahan-kahan par", "jo bahut hi door / [villages] hote hain,",
    "ekdum [sea ke paas] / hote hain,", "un sabko kaise / [khaali] karana hai.", "Aur [third],", "jab cyclone / aa jaayega toh",
    "uske baad / paani ke beech se,", "paani ke around se", "yeh log kaise / apne logon ko", "[zinda wapas] / lekar aa paate hain,",
    "kaise property ke / damage ko", "[minimal] level par / le ja paate hain.", "Woh saari cheezein / inke sang",
    "jab [exercises] hongi toh", "usse hum log / [seekh] paayenge.", "Ab doosra benefit hai", "[geopolitical] level par.",
    "Aap is [map] ko dekhiye.", "[Indian Ocean] se", "[Strait of Malacca] / hote hue", "[South China Sea] tak",
    "jo duniya ka itna / important [trade route]", "guzarta hai,", "woh poora isi ASEAN / nations ke paas mein hai.",
    "Ab in ASEAN nations ki", "yeh [South China Sea] mein na", "[bilkul bhi banti nahi] hai / China ke saath.",
    "[Philippines] ki / aur [Vietnam] ki toh", "[ladai-jhagde] bhi / chalte rehte hain", "thode bahut, kyunki / [South China Sea] par",
    "[China] apna bahut bada / control maanta hai", "ki bhai yeh toh / [hamara hai] bahut zyada.", "Ab is reason se kya hai,",
    "agar India us / [talks] ka part hoga,", "us [meeting] ka / part hoga,", "toh phir hamara bhi / ek [might] rahega,",
    "hamara ek / [influence] rahega.", "Is wajah se bhi / yeh [ASEAN Summit]", "India ke liye / [important] hoti hai.",
    "Ab India ki jo / policy hai na,", "[Act East Policy],", "ab ismein ek deal toh / humne kar li", "[disaster management] par,",
    "doosri humne / propose kari hai", "[maritime cooperation] ki.", "Jaise ki jo bhi / [coast guards] hain,", "[ships] hain,",
    "un sabki [coordination] / better ho sake,", "[seafarers] ki security / better ho sake.", "Ab yeh sab kuch / milta hai India ko",
    "[ASEAN Summit] ka / part bankar.", "Ek taraf / [desh ke andar] fayda", "cyclone vagairah ke / [data] se related",
    "aur doosra / [Indo-Pacific] ke andar", "[strategic partnership] / grow karna.", "This is about India's",
    "[Act East Policy] / and the ASEAN Summit.", "[Jai Hind], / [Jai Bharat].",
]


def norm(s):
    return re.sub(r"[^a-z0-9\- ']", "", s.lower())


def main():
    raw = json.load(open(os.path.join(ROOT, "plan", "transcript_raw.json")))
    words = []
    for seg in raw["segments"]:
        for w in seg["words"]:
            t = w["text"].strip()
            if not t or (t, round(w["start_time"], 2)) in SKIP:
                continue
            m = re.match(r"^(.*?)([।,.?!]*)$", t)
            base, punct = m.group(1), m.group(2).replace("।", ".")
            if re.search(r"[ऀ-ॿ]", base):
                base = ROM[base]
            words.append({"w": base + punct, "t0": round(w["start_time"], 3), "t1": round(w["end_time"], 3)})
    words[0]["w"] = words[0]["w"][0].upper() + words[0]["w"][1:]
    for a, b in zip(words, words[1:]):                         # sentence case
        if a["w"][-1] in ".?!":
            b["w"] = b["w"][0].upper() + b["w"][1:]
    json.dump(words, open(os.path.join(ROOT, "plan", "words.json"), "w"), ensure_ascii=False, indent=0)

    def text(ix):
        return " ".join(words[i]["w"] for i in ix)

    # captions are hand-broken at phrase ends (CAPS); "/" is a line break, [..] the saffron key phrase. The display text
    # is the transcript's own words: CAPS only says where to cut, checked letter for letter against the word list.
    out, lbr, keys, pos = [], [], [], 0
    for cap in CAPS:
        want = re.sub(r"[^a-z0-9]", "", cap.lower())
        ix, got = [], ""
        while got != want:
            if pos >= len(words) or not want.startswith(got):
                raise SystemExit(f"caption does not match the transcript: {cap!r} (got {got!r})")
            ix.append(pos); got += re.sub(r"[^a-z0-9]", "", words[pos]["w"].lower()); pos += 1
        # map "/" and [..] onto word indices by letter count
        marks, n, key, inkey, brk = [], 0, [], False, None
        acc = [0]
        for i in ix:
            acc.append(acc[-1] + len(re.sub(r"[^a-z0-9]", "", words[i]["w"].lower())))
        for ch in cap:
            if ch == "[":
                inkey = True
            elif ch == "]":
                inkey = False
            elif ch == "/":
                brk = n
            elif re.match(r"[a-z0-9]", ch.lower()):
                if inkey:
                    key.append(n)
                n += 1
        kw = sorted({ix[j] for j in range(len(ix)) if any(acc[j] <= q < acc[j + 1] for q in key)})
        cut = next((j for j in range(len(ix)) if acc[j] == brk), None) if brk is not None else None
        out.append(ix); keys.append(kw); lbr.append(cut)
    if pos != len(words):
        raise SystemExit(f"captions stop at word {pos} of {len(words)}: {words[pos]}")

    def lines(ix, cut=None):
        if cut:
            return [ix[:cut], ix[cut:]]
        s = text(ix)
        if len(s) <= LINE and len(ix) <= 4:
            return [ix]
        best, bs = None, 1e9
        for cut in range(1, len(ix)):
            a, b = len(text(ix[:cut])), len(text(ix[cut:]))
            if max(a, b) > LINE + 3:
                continue
            sc = abs(a - b) + (0 if a <= b + 4 else 3) - (5 if norm(words[ix[cut - 1]]["w"]) in POST else 0)
            if sc < bs:
                best, bs = cut, sc
        return [ix] if best is None else [ix[:best], ix[best:]]

    res = []
    for n, c in enumerate(out):
        key = keys[n]
        t0 = words[c[0]]["t0"] - .06
        nxt = words[out[n + 1][0]]["t0"] - .06 if n + 1 < len(out) else 1e9
        t1 = min(words[c[-1]]["t1"] + .45, nxt)
        res.append({"i": n, "t0": round(max(0, t0), 3), "t1": round(t1, 3), "lines": lines(c, lbr[n]), "key": key, "text": text(c)})
    json.dump(res, open(os.path.join(ROOT, "plan", "captions.json"), "w"), ensure_ascii=False, indent=0)
    print(len(words), "words,", len(res), "captions; longest", max(len(r["text"]) for r in res))
    for r in res:
        print(f'{r["t0"]:7.2f} {r["t1"] - r["t0"]:4.2f} {max(len(text(l)) for l in r["lines"]):3d}  {" / ".join(text(l) for l in r["lines"])}')


if __name__ == "__main__":
    main()
