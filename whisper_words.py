"""Word timings for any finished voice file -> words.json (same format as tts.py).
usage: python whisper_words.py VOICE.wav [words.json]"""
import sys, json, numpy as np, soundfile as sf
from faster_whisper import WhisperModel
src = sys.argv[1]; dst = sys.argv[2] if len(sys.argv) > 2 else 'words.json'
lines = [l.strip() for l in open('script.txt', encoding='utf-8') if l.strip()]
v, sr = sf.read(src, dtype='float32')
if v.ndim > 1: v = v.mean(axis=1)
m = WhisperModel("small.en", device="cpu", compute_type="int8")
v16 = np.interp(np.arange(int(len(v) * 16000 / sr)) / 16000, np.arange(len(v)) / sr, v).astype(np.float32)
segs, _ = m.transcribe(v16, word_timestamps=True, initial_prompt=" ".join(lines))
words = [{'w': w.word.strip(), 's': round(w.start, 3), 'e': round(w.end, 3)} for s in segs for w in s.words]
json.dump(words, open(dst, 'w'), indent=0)
print(round(len(v) / sr, 2), 's,', len(words), 'words,', round(len(words) / (len(v) / sr), 2), 'words/s ->', dst)
