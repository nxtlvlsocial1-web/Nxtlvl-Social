# Ely Tarot "Signs" (English), four cuts

Client feedback on the Hindi reel (elytarot-hindi-signs-9x16), applied here:
1. 0-20 s: one realistic character. The opening (0-15.3 s, until the voice turns to "Because, they say...") is one woman
   from a single Pexels shoot; the cosmos and cards take over from there, as in the Hindi cut.
2. 21-46 s: kept as it was (beam of light, the 22 cards, life areas, knowledge cards), re-timed to the English voice.
3. 46-49 s: the girl is replaced by a satisfied, laughing woman on "gain a fresh perspective" (39.3-43.6 s in the English cut).
4. English voiceover, one version for the US, Spain and Germany, with a written market review (plan/MARKET_REVIEW_US_ES_DE.md).
5. Vertical and horizontal versions.

Cuts: full (76 s) and cut30 (28 s, paid social), each 9:16 (1080x1920) and 16:9 (1920x1080).
Build: python3 build/mix_audio.py full|cut30; python3 build/make.py [version] (writes build/out/*.html, copies one to index.html);
renders: setsid nohup bash build/render_draft.sh > /dev/null 2>&1 < /dev/null &
Scripts and timings: plan/SCRIPT_EN.md. Credits: plan/credits.md. Post copy: plan/post_caption.txt.
