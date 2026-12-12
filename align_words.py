"""Caption words = the SCRIPT's words, timed by Whisper on the real voice.
usage: python align_words.py VOICE.wav [words.json] [lines.json]
- Whisper hears 'hey corn', 'her cut', '200', '2%'; captions must still say 'hay, corn', 'cud', 'two hundred'.
- Script tokens are matched to Whisper tokens (numbers spelled out first); unmatched script words get times
  interpolated between their matched neighbours.
- Also writes lines.json: one entry per script line with its real start/end, used by anim.py and post_modern.py."""
import sys, re, json, difflib
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel

src = sys.argv[1]
dst = sys.argv[2] if len(sys.argv) > 2 else 'words.json'
dst_lines = sys.argv[3] if len(sys.argv) > 3 else 'lines.json'
lines = [l.strip() for l in open('script.txt', encoding='utf-8') if l.strip()]

NUM = {'2': 'two', '4': 'four', '12': 'twelve', '15': 'fifteen', '21': 'twenty-one', '30': 'thirty', '45': 'forty-five',
       '60': 'sixty', '70': 'seventy', '100': 'hundred', '200': 'two hundred', '3': 'three', '8': 'eight',
       '2%': 'two percent', '3,000': 'three thousand'}


def norm(w):
    w = w.lower().replace('—', ' ').replace('-', ' ')
    w = re.sub(r"[^a-z0-9%' ]", '', w)
    return w.split()


v, sr = sf.read(src, dtype='float32')
if v.ndim > 1: v = v.mean(axis=1)
v16 = np.interp(np.arange(int(len(v) * 16000 / sr)) / 16000, np.arange(len(v)) / sr, v).astype(np.float32)
m = WhisperModel('small.en', device='cpu', compute_type='int8')
segs, _ = m.transcribe(v16, language='en', word_timestamps=True)
hw = []                                   # whisper tokens: (token, start, end)
for s in segs:
    for w in s.words:
        raw = w.word.strip().lower().strip('.,!?')
        toks = norm(NUM.get(raw, raw)) or ['_']
        d = (w.end - w.start) / len(toks)
        for k, t in enumerate(toks):
            hw.append((t, w.start + k * d, w.start + (k + 1) * d))

sw = []                                   # script tokens: (display word, token, line index)
for li, l in enumerate(lines):
    for disp in l.replace('—', '— ').split():
        for t in (norm(disp) or ['_']):
            sw.append((disp, t, li))
            disp = ''                     # a hyphenated word shows once, on its first token

sm = difflib.SequenceMatcher(a=[t for _, t, _ in sw], b=[t for t, _, _ in hw], autojunk=False)
S = [None] * len(sw); E = [None] * len(sw)
for a, b, n in sm.get_matching_blocks():
    for k in range(n):
        S[a + k], E[a + k] = hw[b + k][1], hw[b + k][2]
known = [i for i in range(len(sw)) if S[i] is not None]
for i in range(len(sw)):                  # interpolate the gaps
    if S[i] is None:
        lo = max([k for k in known if k < i], default=None); hi = min([k for k in known if k > i], default=None)
        t0 = E[lo] if lo is not None else 0.0
        t1 = S[hi] if hi is not None else len(v) / sr
        n = (hi if hi is not None else len(sw)) - (lo if lo is not None else -1)
        j = i - (lo if lo is not None else -1)
        S[i] = t0 + (t1 - t0) * (j - 1) / n; E[i] = t0 + (t1 - t0) * j / n

words = []
for i, (disp, t, li) in enumerate(sw):
    if disp:
        words.append({'w': disp, 's': round(S[i], 3), 'e': round(E[i], 3), 'line': li})
    elif words:
        words[-1]['e'] = round(E[i], 3)
json.dump(words, open(dst, 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
L = []
for li, l in enumerate(lines):
    ws = [w for w in words if w['line'] == li]
    L.append({'i': li, 'line': l, 's': ws[0]['s'], 'e': ws[-1]['e']})
json.dump(L, open(dst_lines, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(round(len(v) / sr, 2), 's,', len(words), 'words,', len(known), '/', len(sw), 'tokens matched ->', dst, dst_lines)
