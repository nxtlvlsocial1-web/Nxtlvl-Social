# Ely Tarot: Christmas offer Meta ad (Hindi, 9:16, 51 s)

Input: the client's Hindi voiceover (50.4 s, 24 Dec 2026): Christmas special offer, the ₹199 Basic Tarot Reading plan for ₹21,
valid only till Christmas, book from the link below. Agency: "create video on this voiceover, Meta ads accordingly".

Structure (cue times in build/make.py K, from a whisper transcript checked with silencedetect):
0-3 s hook "CHRISTMAS SPECIAL OFFER" with the branded card in snow; 3-11 s "कोई सवाल अटका है?" with LOVE LIFE / शादी / CAREER chips
around a "?"; 11-19 s problem (guidance is hard to find, readings are expensive: price tags rain down); 19-24 s "इस Christmas
ख़ास ऑफ़र": the tags blow away, a gift rises and opens, the Ely card comes out; 24-34 s price reveal (₹199 struck, ₹21 slams in,
"जी हाँ!" badge); 34-39 s the card flips to The Sun ("साफ़ और सटीक जवाब"); 39-43 s "ऑफ़र सिर्फ़ Christmas तक" with a 25 December
calendar; 43-51 s CTA card (₹199 struck, सिर्फ़ ₹21 में, अभी बुक करें button, "नीचे दिए गए लिंक पर क्लिक करें", elytarot.com).
Captions: corrected Hindi (Devanagari, Mukta), key words in gold, kept above the bottom 400 px.

Build: python3 build/make.py -> python3 build/mix_audio.py -> build/snap.sh "t1,t2" -> build/render.sh (detached, VER=draft1 default).
Files: offer.js (3D), build/, plan/meta_ad_copy.md, plan/credits.md.
