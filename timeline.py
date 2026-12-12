"""timeline.py - maps REAL voice time -> the anim's design time, line by line.

anim.py and post_modern.py were keyed to energy.json, the ESTIMATED line times (ends at 167.8 s).
The real voice (voice.wav, timed by align_words.py -> lines.json) is slower and drifts up to 7 s late.
Every frame is rendered at real time t; the world, camera, HUD and cards use design time old(t), so
each script line's picture plays exactly while that line is spoken.
"""
import os, json
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
_E = json.load(open(os.path.join(ROOT, 'energy.json'), encoding='utf-8'))
_L = json.load(open(os.path.join(ROOT, 'lines.json'), encoding='utf-8'))
assert len(_E) == len(_L), 'energy.json and lines.json must have one entry per script line'

FPS = 60
VOICE_END = _L[-1]['e']
import wave as _wave
with _wave.open(os.path.join(ROOT, 'voice.wav')) as _wv:
    END_T = round(_wv.getnframes() / _wv.getframerate(), 2)      # length of voice.wav = length of the video
DESIGN_END = 173.6

_pairs = [(0.0, 0.0)]
for e, l in zip(_E, _L):
    for new, old in ((l['s'], e['s']), (l['e'], e['e'])):
        if new > _pairs[-1][0] + 1e-3 and old > _pairs[-1][1] + 1e-3:
            _pairs.append((new, old))
# the loop: Daisy snaps back to the ice splits on "ends up like-" (design 167.5 = loop pose), so the last
# frame flows into frame 1 ("Wait-why is this cow doing the splits")
_W = json.load(open(os.path.join(ROOT, 'words.json'), encoding='utf-8'))
LOOP_T = next(w['s'] for w in reversed(_W) if w['w'].lower().startswith('ends'))
_pairs = [p for p in _pairs if p[0] < LOOP_T - 0.05] + [(LOOP_T, 167.5)] + [p for p in _pairs if p[0] > LOOP_T + 0.05 and p[1] > 167.5]
_pairs.append((END_T, DESIGN_END))
_NEW = np.array([p[0] for p in _pairs]); _OLD = np.array([p[1] for p in _pairs])


def old(t):
    """Real voice time -> design time used by anim.py / post_modern.py."""
    return float(np.interp(t, _NEW, _OLD))


def line(i):
    """Real start/end of script line i (0-based)."""
    return _L[i]['s'], _L[i]['e']


if __name__ == '__main__':
    for n, o in _pairs:
        print(f'{n:7.2f} -> {o:7.2f}')
    print('frames', int(round(END_T * FPS)))


def word_t(word, line_has, default=None, design=True):
    """Start of `word` in the first script line containing `line_has` (design time unless design=False).
    Returns `default` if the line or word is not in the current alignment."""
    try:
        li = next(l['i'] for l in _L if line_has in l['line'])
        s = next(x['s'] for x in _W if x.get('line') == li and x['w'].lower().strip('.,!?—"—').startswith(word))
    except StopIteration:
        return default
    return old(s) if design else s
