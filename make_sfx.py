"""sfx.json from the REAL voice timings (words.json / lines.json) -> used by mix.py."""
import json
W = json.load(open('words.json', encoding='utf-8')); L = json.load(open('lines.json', encoding='utf-8'))
def word(w, after=0.0):
    return next(x['s'] for x in W if x['s'] >= after and x['w'].lower().strip('.,!?—"') == w)
fx = []
for l in L:
    if l['line'].startswith("That's the"): fx.append({'t': round(l['e'] - 0.05, 2), 'kind': 'ding', 'g': 0.10})
    if l['line'] in ('Rewind!',) or l['line'].startswith("Let's rewind"): fx.append({'t': round(l['s'] - 0.05, 2), 'kind': 'whoosh', 'g': 0.16})
fx.append({'t': round(word('apart', 20) - 0.1, 2), 'kind': 'thud', 'g': 0.20})      # back legs shoot apart
fx.append({'t': round(word('skids', 40), 2), 'kind': 'thud', 'g': 0.16})
fx.append({'t': round(word('buzzes', 130), 2), 'kind': 'buzz', 'g': 0.10})
fx.sort(key=lambda x: x['t'])
json.dump(fx, open('sfx.json', 'w'), indent=0)
print(len(fx), 'sfx', fx)
