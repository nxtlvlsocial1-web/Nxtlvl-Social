# Ely Tarot: ₹21 offer, 39 s Meta ad (Hindi, 3D studio look)

Client ask (28 Dec): a new ad on their new VO (the 30-35 s script in ../elytarot-offer21-9x16/plan/script_30s_hi.md), with
different, better 3D visuals than the earlier offer ads; it runs as a paid ad in India, for conversions.

Look: a glossy product-studio set instead of the starry sky of the earlier ads. Lacquered pedestal with a turning gold dial,
soft spotlight shadows, extruded 3D prices (silver ₹199 knocked off, gold ₹21 slammed in), ₹ coin bursts and coin rain, a phone
whose screen plays the ask -> answer -> book flow, an hourglass for "limited time", diyas and marigold petals for an Indian feel.

Beats (cue times in build/make.py, from the VO's word timings):
1. 0-4.4 s: card fan + ₹199 from frame 0, slashed and shattered, ₹21 slams in, "89% OFF" badge.
2. 4.9-10 s: LOVE LIFE / शादी / CAREER pills around a spinning gold "?".
3. 10.4-16.5 s: cold light, pills fall, coin rain, "बहुत महंगी!" stamp.
4. 16.6-26 s: Ely medallion rises, card fan flips face up, ₹199 -> ₹21 again.
5. 26-31 s: phone: question typed, The Sun revealed, "साफ़ और सटीक जवाब, घर बैठे".
6. 31-33 s: hourglass, "सीमित समय का ऑफ़र".
7. 33.2-39 s: phone booking screen, button tapped, elytarot.com/reading.

Build: python3 build/glyphs.py; python3 build/make.py; python3 build/mix_audio.py ad38; build/snap.sh "t1,t2";
render detached: setsid nohup bash build/render.sh > /dev/null 2>&1 < /dev/null &
