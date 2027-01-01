# Every sound of the wide film and the moment it lands on. All effects are CC0 recordings (see sources.md); the music keeps the lead.
import json, sys, os
H = os.path.dirname(os.path.abspath(__file__)); N, O = H + '/sound/fx/', H + '/../nxtlvl-intro-9x16/sound/fx/'; Q = []
if not os.path.isdir(O): O = N
def c(t, f, role, label, g=0, **k): Q.append(dict(t=round(t, 3), file=(N if os.path.exists(N + f + '.wav') else O) + f + '.wav', role=role, label=label, gain_db=g, **k))
key = 0
def typing(a, b, n, g=-1):
    global key
    for i in range(n): key += 1; c(a + (b - a) * i / (n - 1) + (.007 if i % 3 == 1 else 0), 'key-%02d' % (key * 7 % 10 + 1), 'click', 'key', g - (key % 3) * 1.4, max_dur=.16)
def press(t, label): c(t, 'button-heavy-1', 'click', label, 7)
glide = lambda t, f, label, g=-5, **k: c(t, f, 'whoosh', label, g, **k)
# hello
c(.66, 'bubble-2', 'pop', 'climber hops', -3); c(1.16, 'mallet-1', 'chime', 'lands on its step', -4); glide(2.9, 'whoosh-long-1', 'step becomes the box', -8); c(3.3, 'bubble-melt', 'pop', 'box settles', -9)
typing(3.78, 5.18, 20); press(5.95, 'sent'); glide(6.5, 'whoosh-soft-low', 'circle opens', -5); c(7.0, 'kalimba-E4', 'chime', 'radar', -8)
# radar, finding
glide(7.8, 'whoosh-grains', 'tall bar rises', -9, max_dur=1.6); c(7.75, 'mallet-2', 'chime', '5.5x', -2); glide(8.98, 'glide-paper', 'bar becomes the finding', -4); c(9.36, 'bloom-small', 'hit', 'finding settles', -9); press(9.85, 'make my version'); glide(10.2, 'whoosh-breath', 'button becomes the caret', -5)
# script
for a, f in [(10.98, 'glide-fabric'), (11.62, 'glide-fabric'), (12.19, 'glide-fabric')]: glide(a, f, 'line written', -6, pitch=[0, 1, 2][[10.98, 11.62, 12.19].index(a)])
glide(12.6, 'glide-paper', 'marker', -7, max_dur=.8, pitch=3); glide(13.08, 'whoosh-long-2', 'lines fly into the editor', -3); c(13.58, 'bubble-1', 'pop', 'line lands', -2); c(13.66, 'bubble-3', 'pop', 'line lands', -3)
# edit
for i, t in enumerate([14.05, 14.36, 14.72, 15.02]): c(t, ['ui-click-1', 'tick-1', 'ui-click-1', 'tick-2'][i], 'click', 'cursor places a piece', 7, pan=[-.3, .25, .1, .35][i])
glide(15.58, 'whoosh-long-3', 'into the finished reels', -2); c(16.02, 'mallet-3', 'chime', 'six reels', -4); glide(16.65, 'whoosh-windy', 'wall glides', -7); glide(18.83, 'whoosh-long-4', 'one reel comes to you', -4); c(19.35, 'bubble-2', 'pop', 'reel settles', -3)
# yes
press(21.47, 'Approve'); c(22.0, 'swell-warm', 'riser', 'yes', -7, anchor='end'); c(21.95, 'bloom-22', 'hit', 'yes', -3); c(22.0, 'mallet-1', 'chime', 'yes', 0); c(22.02, 'chime-glass', 'chime', 'yes', -5)
# month
glide(23.4, 'whoosh-long-1', 'green becomes a day', -4)
for i in range(9): c(23.98 + i * .11, 'bubble-%d' % (i % 3 + 1), 'pop', 'post on a day', -4, pitch=[0, 1, 2, 2, 3, 4, 4, 5, 6][i], pan=[-.4, 0, .4][i % 3])
glide(26.1, 'whoosh-breath', 'day becomes a comment', -4); c(27.0, 'bubble-3', 'pop', 'draft begins', -2); c(27.34, 'bubble-melt', 'pop', 'draft is there', -3); c(27.4, 'kalimba-E4', 'chime', 'draft is there', -5); c(27.62, 'bubble-1', 'pop', 'buttons', -6); c(28.47, 'button-heavy-1', 'click', 'Send', 11); glide(28.97, 'whoosh-soft-low', 'send becomes a lead', -4); c(29.5, 'bubble-1', 'pop', 'lead is in', -2)
# leads
c(29.95, 'card-slide-1', 'paper', 'card lifts', 2); glide(30.5, 'glide-fabric', 'card travels', -5, pan=.15); c(31.08, 'bloom-small', 'hit', 'lands in Won', -7); c(31.08, 'mallet-2', 'chime', 'won', -1); c(31.1, 'chime-glass', 'chime', 'won', -8)
glide(32.0, 'whoosh-long-3', 'lead becomes a creator', -5); c(32.55, 'glide-paper', 'paper', 'list comes in', -5, max_dur=1.0); c(33.2, 'mallet-3', 'chime', '94', -2)
# skills
glide(34.05, 'whoosh-long-2', 'yellow opens', -3); c(34.45, 'bloom-small', 'hit', '27 skills', -10); c(34.5, 'kalimba-E4', 'chime', '27 skills', -6); glide(35.98, 'whoosh-windy', 'band opens', -5)
# results
glide(36.85, 'whoosh-grains', 'tall bar rises', -9, max_dur=1.5); c(36.95, 'mallet-1', 'chime', 'views', -2); c(37.3, 'mallet-2', 'chime', 'leads', -2); c(37.65, 'mallet-3', 'chime', 'sales', -1); glide(38.5, 'whoosh-soft-low', 'bars become steps', -3)
c(39.0, 'hop-1', 'pop', 'step', -2); c(39.27, 'hop-2', 'pop', 'step', -2, pitch=2); c(39.54, 'hop-3', 'pop', 'step', -1, pitch=4); c(40.0, 'swell-chime', 'riser', 'logo', -8, anchor='end'); c(39.98, 'bloom-40', 'hit', 'logo', -1); c(40.0, 'chime-glass', 'chime', 'logo', -3)
# end
glide(40.58, 'glide-fabric', 'invitation opens', -5); c(40.93, 'bubble-melt', 'pop', 'invitation', -3); glide(43.04, 'whoosh-long-4', 'back to the start', -7); c(43.38, 'bubble-2', 'pop', 'step is home', -12)
# ---- the longer film: what was there moves by 4 and by 8 seconds, and two scenes get their own sounds
Q = [dict(q, t=round(q['t'] + (0 if q['t'] < 2.4 else 4 if q['t'] < 16.5 else 8), 3)) for q in Q if q['label'] != 'wall glides']
glide(2.85, 'glide-paper', 'step becomes the name', -6); c(3.3, 'bubble-melt', 'pop', 'name settles', -7); c(3.48, 'kalimba-E4', 'chime', 'Claude', -3)
for i, (t, n) in enumerate([(4.5, 'Gemini'), (5.0, 'ChatGPT'), (5.5, 'Cursor')]): c(t, 'tick-%d' % (i % 2 + 1), 'click', 'wheel turns', 3); c(t + .07, 'mallet-%d' % (i + 1), 'chime', n, -3)
for t, f, n in [(21.0, 'whoosh-soft-low', 'One light'), (22.0, 'whoosh-long-4', 'On every beat'), (23.0, 'whoosh-long-2', 'Cut and paste'), (24.0, 'whoosh-long-3', 'One day of light'), (25.0, 'whoosh-long-1', 'back to the wall')]: glide(t, f, n + ' rolls in', -3)
c(21.2, 'chime-glass', 'chime', 'One light', -4); c(22.16, 'bloom-22', 'hit', 'On every beat', -5); c(22.5, 'button-heavy-1', 'hit', 'beat', -4); c(23.18, 'card-slide-1', 'paper', 'Cut and paste', 3); c(24.2, 'mallet-2', 'chime', 'One day of light', -3); c(25.3, 'mallet-3', 'chime', 'No two alike', -4)
UP = {'key': 5, 'cursor places a piece': 5, 'marker': 4, 'line written': 2, 'buttons': 2, 'name settles': -5, 'Claude': -2, 'sent': 3}  # the music under these is fuller now
for q in Q: q['gain_db'] += UP.get(q['label'], 0)
# ---- the third cut, 60 seconds: a new opening and the wall of logos; everything after them comes 8 seconds later
Q = [dict(q, t=round(q['t'] + 8, 3)) for q in Q if q['t'] >= 6.6 and q['label'] not in ('back to the start', 'step is home')]
JOB = ['Ideas', 'Scripts', 'Reels', 'Calendar', 'Replies', 'Leads']; c(.06, 'bubble-2', 'pop', 'off it goes', -3)
for i in range(1, 6): t = i * .5; c(t, 'hop-%d' % i, 'pop', 'lands on ' + JOB[i], 0, pan=[0, -.2, -.1, 0, .1, .2][i]); c(t + .01, 'mallet-1', 'chime', JOB[i], -2, pitch=[0, 0, 2, 4, 7, 9][i]); c(t - .22, 'whoosh-breath', 'whoosh', 'in the air', -13, max_dur=.5)
glide(3.3, 'whoosh-long-2', 'the big leap', -1); glide(3.45, 'whoosh-soft-low', 'the stairs fall away', -4); c(4.0, 'swell-chime', 'riser', 'logo', -8, anchor='end'); c(3.99, 'bloom-40', 'hit', 'logo', -1); c(4.0, 'chime-glass', 'chime', 'logo', -4); c(4.0, 'mallet-1', 'chime', 'logo', 0); glide(4.4, 'whoosh-grains', 'the blocks wave', -7, max_dur=1.2)
c(4.72, 'bubble-1', 'pop', 'second hop', -4); c(5.0, 'mallet-2', 'chime', 'second landing', -4); glide(5.15, 'whoosh-breath', 'small wave', -9)
glide(6.35, 'whoosh-long-4', 'the step becomes the Claude panel', -4); c(6.78, 'bloom-small', 'hit', 'panel settles', -7); c(6.95, 'kalimba-E4', 'chime', 'Claude', -2)
glide(7.68, 'whoosh-long-3', 'the wall opens', -3)
for i in range(5): c(7.78 + i * .09, 'bubble-%d' % (i % 3 + 1), 'pop', 'marks arrive', -5, pitch=[0, 2, 4, 5, 7][i], pan=[-.5, .5, -.2, .25, 0][i])
for i in range(5): c(8.52 + i * .07, 'mallet-1', 'chime', 'marks hop', -6, pitch=[0, 2, 4, 7, 9][i], pan=(i - 2) * .25)
glide(9.08, 'glide-fabric', 'OpenAI grows', -5, pan=-.5); c(9.3, 'mallet-2', 'chime', 'OpenAI', -4, pan=-.5)
for i, n in enumerate(['Instagram', 'Facebook', 'YouTube', 'TikTok', 'LinkedIn']): t = 10.27 + i * .25; c(t, 'card-slide-%d' % (i % 4 + 1), 'paper', n + ' slides in', 3, pan=(i - 2) * .28); c(t + .2, 'mallet-1', 'chime', n, -3, pitch=[0, 2, 4, 7, 9][i], pan=(i - 2) * .28)
glide(12.5, 'glide-fabric', 'YouTube grows', -6); c(12.62, 'bubble-melt', 'pop', 'YouTube', -4); glide(14.08, 'whoosh-long-1', 'Instagram opens', -2); c(14.42, 'shutter-1', 'click', 'Instagram', 3)
c(57.7, 'bubble-2', 'pop', 'last hop', -4); c(58.0, 'mallet-1', 'chime', 'last landing', -3)
BIG = {'yes', 'logo'}
for q in Q:
    if q['role'] in ('whoosh', 'hit') and q['label'] not in BIG: q['highpass'] = 130
Q.sort(key=lambda q: q['t']); json.dump(dict(video=sys.argv[1], keep_audio='yes', base_audio=[dict(file=sys.argv[2], keep_level=True)], music_ref=[sys.argv[2]], cues=Q), open(sys.argv[3], 'w'), indent=1); print(len(Q), 'sounds')
