"""python cap/blocks.py -> cap/blocks.json: the voiced words grouped into caption blocks. '/' breaks a line, '*' marks the key word."""
import json, re, os; H = os.path.dirname(os.path.abspath(__file__)); W = json.load(open(f'{H}/../assets/audio/vo_words.json'))
B = '''Two *drones.
Same *storm.
Same *motors.
Same *battery.
One big *difference:
how they *talk.
The first / uses *radio.
Commands and video / travel through the *open *air
as *invisible *waves.
But walls *block / those waves.
Distance / *weakens them.
Other signals / *crowd *in.
And the *picture...
*breaks.
The second drone / doesn't *talk / through the air.
Behind it, / a strand of / *glass *unwinds,
about as thin / as a *hair.
Inside it: / *light.
Video becomes / *pulses,
racing back / to the *pilot.
Commands race / the *other *way.
It's the same *idea
that carries / the *internet / across cities
and *oceans.
It has *limits.
The drone can only go / as far as its *spool,
and the strand / can *snag.
One speaks / in *waves.
The other speaks / in *light.
The right link / depends on / the *mission.'''.split('\n')
k, out = 0, []
for b in B:
    ls = []
    for l in b.split('/'):
        g = []
        for w in l.split():
            q = W[k]; k += 1; assert re.sub(r'\W', '', w.lower()) == re.sub(r'\W', '', q['w'].lower()), (w, q); g.append(dict(w=w.lstrip('*'), s=q['s'], e=q['e'], k=w[0] == '*'))
        ls.append(g)
    out.append(dict(a=ls[0][0]['s'], e=ls[-1][-1]['e'], lines=ls))
assert k == len(W)
for i, b in enumerate(out): b['z'] = round(min(b['e'] + .55, out[i + 1]['a'] - .02 if i + 1 < len(out) else 54.5), 3)
json.dump(out, open(f'{H}/blocks.json', 'w')); print(len(out), 'blocks')
