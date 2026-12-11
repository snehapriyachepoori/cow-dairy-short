"""Kokoro voice + Whisper word timings -> voice.wav, words.json
usage: python tts.py [voice] [speed] [pitch_semitones]   (run inside the project folder)
THIS VIDEO'S LOCKED VOICE:  python tts.py liam_puck 1.08 1.5
  liam_puck = 70 % am_liam + 30 % am_puck (the user's pick "B": brighter, more excited), pitch +1.5 semitones.
Delivery: lines ending in '!' are excited (faster + louder); punch lines are strong (slower, louder, a beat before)."""
import os, sys, json, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
TTS = "C:/Users/91798/OneDrive/Desktop/youtube/Invention Explainer/lift_video/tts/"
voice = sys.argv[1] if len(sys.argv) > 1 else 'liam_puck'
speed = float(sys.argv[2]) if len(sys.argv) > 2 else 1.08
semi = float(sys.argv[3]) if len(sys.argv) > 3 else 1.5
lines = [l.strip() for l in open('script.txt', encoding='utf-8') if l.strip()]
k = Kokoro(TTS + 'kokoro-v1.0.onnx', TTS + 'voices-v1.0.bin')
style = 0.7 * k.get_voice_style('am_liam') + 0.3 * k.get_voice_style('am_puck') if voice == 'liam_puck' else voice
STRONG = ("That's the", "That can rip", "Until you look", "Most people call", "Now this farm has", "Bonus trick:")
GAP = {'Rewind!': 0.95, 'Now this farm has everything...': 1.15, 'This farm gets paid by it!': 0.55,
       "Let's rewind to one cow and a bucket.": 0.45}
def pitch(a, sr, st):
    """shift pitch by st semitones, keep the length (ffmpeg asetrate + atempo)"""
    if abs(st) < 1e-3: return a
    sf.write('_l.wav', a, sr); f = 2 ** (st / 12)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '_l.wav', '-af',
                    f'asetrate={int(sr * f)},aresample={sr},atempo={1 / f:.5f}', '_p.wav'], check=True)
    b, _ = sf.read('_p.wav', dtype='float32'); return b if b.ndim == 1 else b.mean(axis=1)


def rise(a, sr, st0, st1, n=4, xf=0.03):
    """pitch climbs from st0 to st1 across the line (n pieces, short crossfades), like an excited voice going up"""
    L = len(a); cut = [int(L * j / n) for j in range(n + 1)]; x = int(xf * sr); res = None
    for j in range(n):
        seg = pitch(a[max(0, cut[j] - x):cut[j + 1]], sr, st0 + (st1 - st0) * j / (n - 1))
        if res is None: res = seg; continue
        r = np.linspace(0, 1, min(x, len(seg), len(res)))
        res[-len(r):] = res[-len(r):] * (1 - r) + seg[:len(r)] * r; res = np.concatenate([res, seg[len(r):]])
    return res


MOOD_PITCH = False
out = []
for i, l in enumerate(lines):
    excited = l.endswith('!'); strong = l.startswith(STRONG) or 'call the vet' in l
    problem = l.startswith('But ')
    sp = speed * (1.08 if excited else 0.94 if strong else 1.0)
    gain = 1.2 if excited else 1.18 if strong else 1.05 if problem else 1.0
    a, sr = k.create(l, voice=style, speed=sp, lang='en-us')
    idx = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, idx[0]-200):idx[-1]+300]
    # ONE steady pitch for every line (the user's sample "B"). Per-line pitch jumps (MOOD_PITCH) made it sound like
    # two different speakers, so the excitement comes only from speed, volume and pauses.
    if MOOD_PITCH and excited:   a = rise(a, sr, semi + 1.0, semi + 3.0)
    elif MOOD_PITCH and problem: a = rise(a, sr, semi + 0.3, semi + 1.3)
    elif MOOD_PITCH and strong:  a = pitch(a, sr, semi - 0.8)
    else:                        a = pitch(a, sr, semi)
    a = np.clip(a * gain, -0.99, 0.99).astype(np.float32)
    if strong and out: out.append(np.zeros(int(0.18 * sr), np.float32))
    out.append(a); out.append(np.zeros(int((GAP.get(l, 0.14) if i < len(lines)-1 else 0.05) * sr), np.float32))
for t in ('_l.wav', '_p.wav'):
    if os.path.exists(t): os.remove(t)
v = np.concatenate(out); sf.write('voice.wav', v, sr)
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8")
v16 = np.interp(np.arange(int(len(v)*16000/sr))/16000, np.arange(len(v))/sr, v).astype(np.float32)
segs, _ = m.transcribe(v16, word_timestamps=True, initial_prompt=" ".join(lines))
words = [{'w': w.word.strip(), 's': round(w.start, 3), 'e': round(w.end, 3)} for s in segs for w in s.words]
json.dump(words, open('words.json', 'w'), indent=0)
print(round(len(v)/sr, 2), 's,', len(words), 'words,', round(len(words)/(len(v)/sr), 2), 'words/s')
