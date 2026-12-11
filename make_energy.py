"""Voice dynamics -> picture dynamics.  python make_energy.py  ->  energy.json (+ printed table)
Reads script.txt + words.json (from tts.py) and gives every spoken line its start/end time and its MOOD, the same
rules tts.py used to shape the voice, so anim.py can drive camera speed, arrival speed, shake and holds from it:
  excited  (line ends with '!')       -> fast: quick push-in / snap move, arrivals 0.20 s, 0.05 s apart, small impact shake
  problem  (line starts with 'But ')  -> tension: steady push toward the problem, slightly faster than calm
  strong   ("That's the ...", punch)  -> land: camera eases to a stop and HOLDS on the part, label + ding, no new motion
  calm     (everything else)          -> normal BUILD pace: glide, arrivals 0.30 s, 0.12 s apart
Use in anim.py:  E_LINES = json.load(open('energy.json'));  mood_at(t) -> 'excited' | 'problem' | 'strong' | 'calm'
and cam_speed_scale(t) to stretch or squeeze how fast the camera moves between its keys."""
import json, re

STRONG = ("That's the", "That can rip", "Until you look", "Most people call", "Now this farm has", "Bonus trick:")
PACE = {'excited': {'cam': 1.6, 'arrive': 0.20, 'stagger': 0.05, 'shake': 0.04},
        'problem': {'cam': 1.2, 'arrive': 0.25, 'stagger': 0.08, 'shake': 0.0},
        'strong':  {'cam': 0.35, 'arrive': 0.30, 'stagger': 0.12, 'shake': 0.0},
        'calm':    {'cam': 1.0, 'arrive': 0.30, 'stagger': 0.12, 'shake': 0.0}}


def mood(l):
    if l.endswith('!'): return 'excited'
    if l.startswith(STRONG) or 'call the vet' in l: return 'strong'
    if l.startswith('But '): return 'problem'
    return 'calm'


def norm(w): return re.sub(r"[^a-z0-9]", "", w.lower())


lines = [l.strip() for l in open('script.txt', encoding='utf-8') if l.strip()]
words = json.load(open('words.json'))
out, wi = [], 0
for l in lines:
    toks = [norm(t) for t in l.split() if norm(t)]
    # walk forward through the recognised words until this line's last word is matched (tolerant of whisper splits)
    start = words[min(wi, len(words) - 1)]['s']; end = start; matched = 0; j = wi
    while j < len(words) and matched < len(toks):
        w = norm(words[j]['w'])
        if w and (w == toks[matched] or toks[matched].startswith(w) or w.startswith(toks[matched])): matched += 1
        elif w: matched += 1                  # whisper spelled it differently (numbers etc.): still one word
        end = words[j]['e']; j += 1
    wi = j
    m = mood(l)
    out.append({'line': l, 'mood': m, 's': round(start, 2), 'e': round(end, 2), **PACE[m]})
json.dump(out, open('energy.json', 'w'), indent=1)
for r in out:
    print(f"{r['s']:7.2f}-{r['e']:7.2f}  {r['mood']:8s} cam x{r['cam']:<4}  {r['line']}")
