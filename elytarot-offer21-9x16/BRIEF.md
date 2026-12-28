# Ely Tarot: ₹21 offer ads (Hindi, 9:16)

Client feedback (28 Dec 2026): keep the video 10-15 s with the card and ₹199 in the first 2 s; run a separate ad for website
visitors with the button linking to the reading page; show the ₹21 offer in Hindi; write a 30-35 s script for it.

1. 13 s cut (episode "short"): the client's own VO, cut to "hamara ₹199 wala basic tarot reading plan ab aapko mil raha hai sirf
   ₹21 mein" + "to abhi neeche diye gaye link par click karein, apni ₹21 ki reading book karein". Card (branded back) and ₹199 on screen
   from frame 0; ₹199 struck, "सिर्फ़ ₹21" slams in, the card flips to The Sun; end card with the button and the link line.
2. 30-35 s script: plan/script_30s_hi.md (needs a recorded voiceover).
3. Website-visitors ad: plan/website_ad_setup.md (Traffic, landing page views, https://elytarot.com/reading).

Build: python3 build/make.py -> python3 build/mix_audio.py short -> build/snap.sh "t1,t2" -> build/render.sh (detached).
