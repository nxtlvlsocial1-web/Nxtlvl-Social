# Every sound of the film and the moment it lands on. Files come from the licensed kit in fx/ (see sources.md).
import json, sys
FX = '/dev/shm/ir/sound/fx/'; Q = []
def c(t, f, role, label, g=0, **k): Q.append(dict(t=round(t, 3), file=FX + f + '.wav', role=role, label=label, gain_db=g, **k))
key = 0
def typing(a, b, n, g=3):
    global key
    for i in range(n): key += 1; c(a + (b - a) * i / max(1, n - 1) + (0.006 if i % 3 == 1 else 0), 'key-%02d' % (key * 7 % 10 + 1), 'click', 'key', g - (key % 3) * 1.2, max_dur=.16)
# hook
c(.25, 'impact-tight-1', 'hit', 'AI marketing', -5); c(.5, 'impact-deep-1', 'hit', 'team', -2); c(1.05, 'pop-1', 'pop', 'blink', -4); c(1.24, 'pop-2', 'pop', 'eyes widen', -1, pitch=3)
c(1.93, 'whoosh-deep-1', 'whoosh', 'dive into the eye', 2); c(2.0, 'riser-1s-1', 'riser', 'dive', 0, anchor='end'); c(2.02, 'impact-tight-2', 'hit', 'in', -5)
typing(2.08, 2.9, 14); c(2.96, 'whoosh-fast-1', 'whoosh', 'pull back', -1); c(3.22, 'button-heavy-1', 'click', 'arrow pressed', 12); c(3.45, 'whoosh-air-1', 'whoosh', 'white grows', 0)
# radar
c(3.56, 'ping-1-tuned', 'chime', 'radar ping', 0); c(3.98, 'whoosh-deep-2', 'whoosh', 'camera drops', 0)
for i in range(8): c(3.84 + i * .045, 'tick-%d' % (i % 4 + 1), 'click', 'small bar', -7, pitch=i % 4)
c(4.38, 'suck-2', 'riser', 'tall bar rises', -3, anchor='end'); c(4.4, 'impact-deep-2', 'hit', '5.5x lands', 0); c(4.56, 'card-slide-1', 'paper', 'finding slides up', 0); c(4.97, 'whoosh-fast-2', 'whoosh', 'clock wipe', 0)
# script
for i in range(3): c(5.14 + i * .1, 'card-flip-%d' % (i + 1), 'paper', 'script line', 5); c(5.17 + i * .1, 'tick-%d' % (i % 3 + 1), 'click', 'script line', 0, pitch=i)
c(5.9, 'glitch-1', 'glitch', 'slices', -2, max_dur=.3); c(6.0, 'impact-deep-1', 'hit', 'edit opens', -3)
# edit
for i, t in enumerate([6.2, 6.33, 6.46, 6.58, 6.7, 6.81]): c(t, ['ui-click-1', 'tick-3', 'ui-click-2', 'tick-1', 'ui-click-3', 'tick-4'][i], 'click', 'cursor places a piece', -1, pan=[-.3, .2, -.1, .35, 0, .4][i])
c(7.18, 'whoosh-deep-3', 'whoosh', 'camera swings', 1); c(7.45, 'pop-3', 'pop', 'words set', 0); c(8.0, 'riser-1s-2', 'riser', 'into the preview', 0, anchor='end')
# reels
c(8.02, 'impact-deep-3', 'hit', 'pour it slowly', 0); c(8.22, 'whoosh-air-2', 'whoosh', 'black band', -5); c(8.49, 'whoosh-fast-3', 'whoosh', 'whip', 0); c(8.5, 'impact-tight-1', 'hit', 'chai tin', -2, pitch=-2); c(8.52, 'bell-2', 'chime', 'chai tin', 0); c(8.82, 'glitch-2', 'glitch', 'split', 0, max_dur=.2); c(8.86, 'button-heavy-4', 'click', 'wind-up toy', 8); c(8.95, 'shutter-2', 'click', 'wind-up toy', 4, pitch=4, max_dur=.16)
c(9.16, 'whoosh-fast-4', 'whoosh', 'zoom through', 0); c(9.18, 'hop-1', 'pop', 'oil drop', 4, pitch=-5); c(9.3, 'hop-3', 'pop', 'oil drop', -2, pitch=-3)
for i in range(6): c(9.54 + i * .032, 'shutter-%d' % (i % 3 + 1), 'click', 'six at once', 4, pan=-.4 if i % 2 == 0 else .4, max_dur=.2)
c(9.68, 'impact-tight-2', 'hit', 'wall closes', -3); c(10.06, 'whoosh-deep-4', 'whoosh', 'wall falls', 1)
# yes
c(10.72, 'whoosh-air-2', 'whoosh', 'cursor comes', -9); c(10.98, 'tick-2', 'click', 'over Approve', 8); c(11.23, 'button-heavy-2', 'click', 'Approve pressed', 7); c(11.27, 'impact-deep-4', 'hit', 'yes', 1); c(11.32, 'success-1-tuned', 'chime', 'approved', 0)
for i, t in enumerate([11.98, 12.05, 12.11, 12.17, 12.23, 12.3, 12.37]): c(t, 'card-flip-%d' % (i % 6 + 1), 'paper', 'tiles turn', 0, pan=-.3 + .1 * i)
# plan
c(12.28, 'whoosh-fast-1', 'whoosh', 'blue field', -3)
for i in range(9): c(12.4 + i * .055, 'pop-%d' % (i % 4 + 1), 'pop', 'post on a day', -3, pitch=i % 3 * 2 + i // 3)
c(13.5, 'whoosh-fast-3', 'whoosh', 'whip down', 1)
# replies
c(13.62, 'notify-1-tuned', 'chime', 'a comment', 0); typing(14.08, 14.9, 15); c(15.2, 'ui-click-3', 'click', 'Send', 5); c(15.26, 'pop-4', 'pop', 'sent', 2); c(15.5, 'whoosh-fast-2', 'whoosh', 'whip right', 1)
# leads
c(15.8, 'whoosh-air-1', 'whoosh', 'along the board', -4); c(16.24, 'button-heavy-3', 'click', 'card picked up', 7); c(16.62, 'card-slide-2', 'paper', 'card travels', 5, pan=.2); c(17.0, 'impact-tight-2', 'hit', 'lands in Won', -1); c(17.03, 'bell-1', 'chime', 'won', 1); c(17.52, 'whoosh-deep-1', 'whoosh', 'cube turns', 1)
# creators
for i in range(5): c(17.72 + i * .07, 'card-slide-%d' % (i % 4 + 1), 'paper', 'creator', 1, pan=.4 if i % 2 == 0 else -.4)
c(18.26, 'impact-tight-2', 'hit', '94', 0); c(18.28, 'bell-1', 'chime', 'best fit', -2); c(18.93, 'whoosh-deep-2', 'whoosh', 'into the number', 2); c(18.97, 'suck-2', 'riser', 'into the number', -3, anchor='end'); c(19.06, 'impact-deep-1', 'hit', '27 skills', -1)
for i in range(6): c(19.3 + i * .09, 'tick-%d' % (i % 4 + 1), 'click', 'skills run past', -6)
c(20.0, 'whoosh-deep-3', 'whoosh', 'rises up', 0)
# results
for i in range(6): c(20.18 + i * .07, 'hop-wood-%d' % (i % 3 + 1), 'pop', 'bar', -5, pitch=i)
c(20.98, 'suck-1', 'riser', 'tall bar', -1, anchor='end'); c(21.0, 'impact-deep-3', 'hit', '12,220 views', 1)
for i in range(7): c(21.04 + i * .04, 'tick-%d' % (i % 3 + 1), 'click', 'counting', -9, pitch=i)
c(21.52, 'pop-3', 'pop', '4 leads', 2); c(22.02, 'bell-1', 'chime', '2 sales', 1); c(22.02, 'coin-1', 'coin', '2 sales', 0); c(22.5, 'whoosh-deep-2', 'whoosh', 'bars become steps', 1)
c(22.75, 'hop-1', 'pop', 'lands', 4); c(23.1, 'hop-2', 'pop', 'step', 4, pitch=2); c(23.34, 'hop-3', 'pop', 'step', 4, pitch=4); c(23.58, 'hop-4', 'pop', 'step', 5, pitch=6); c(23.97, 'whoosh-fast-3', 'whoosh', 'jumps at us', 2); c(24.0, 'riser-1s-1', 'riser', 'jump', -5, anchor='end')
# end
c(24.03, 'impact-deep-2', 'hit', 'logo', 1); c(24.38, 'card-slide-3', 'paper', 'name', 2); c(24.98, 'whoosh-air-1', 'whoosh', 'line', -5)
for i in range(7): c(24.28 + i * .05, 'pop-%d' % (i % 4 + 1), 'pop', 'coloured steps', -5, pitch=i)
c(25.45, 'page-flip-1', 'paper', 'jobs run in', -4); c(25.3, 'whoosh-fast-1', 'whoosh', 'white band', -1); c(26.28, 'hop-5', 'pop', 'logo hops', 4); c(26.62, 'pop-1', 'pop', 'blink', -5)
c(27.6, 'whoosh-deep-4', 'whoosh', 'dive back in', 2); c(27.72, 'suck-3', 'riser', 'dive back in', -3, anchor='end'); c(27.76, 'impact-tight-3', 'hit', 'Meet your', -4)
for q in list(Q):
    if 'impact-deep-2' in q['file'] or 'impact-deep-3' in q['file']: q['layers'] = [dict(dt=0.0, file=FX + 'impact-tight-3.wav', role='hit', gain_db=-4)]
    if 'whoosh-fast' in q['file']: q['layers'] = [dict(dt=0.0, file=FX + 'whoosh-air-1.wav', role='whoosh', gain_db=-5)]
DROP = {'skills run past', 'counting', 'cursor comes', 'along the board', 'black band', 'line', 'jobs run in', 'dive', 'in', 'jump', 'small bar', 'wall closes'}
Q = [q for q in Q if q['label'] not in DROP and not (q['label'] == 'blink' and q['t'] > 20) and not (q['label'] == 'tiles turn' and round(q['t'] * 100) in (1205, 1217, 1230)) and not (q['label'] == 'script line' and 'tick' in q['file'])]
BIG = {'team', '5.5x lands', 'pour it slowly', 'yes', '12,220 views', 'logo'}   # only these six keep their full weight; the rest leave the bass to the kick
for q in Q:
    if q['role'] in ('whoosh', 'hit', 'riser') and q['label'] not in BIG and q['t'] > 1.5: q['highpass'] = 150
Q.sort(key=lambda q: q['t']); json.dump(dict(video=sys.argv[1], keep_audio='yes', base_audio=[dict(file=sys.argv[2], keep_level=True)], music_ref=[sys.argv[2]], cues=Q), open(sys.argv[3], 'w'), indent=1); print(len(Q), 'sounds')
