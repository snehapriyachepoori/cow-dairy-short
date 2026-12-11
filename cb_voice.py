"""Chatterbox voice-over in the voice of a reference clip (the user's own "rick turbo v2"), line by line.
usage (with the chatterbox environment's python):
  C:/Users/91798/chatterbox_env/venv/Scripts/python.exe cb_voice.py REF.wav OUT.wav [first_n_lines]
Expression follows the mood of each line (Chatterbox 'exaggeration' = how emotional / energetic):
  excited ('!' lines) 0.85 | problem ('But ...') 0.70 | strong ("That's the ...") 0.55 | calm 0.65
Pauses as in tts.py. Word timings are made afterwards with whisper_words.py (main python)."""
import sys, os, numpy as np, torch, torchaudio as ta
_load = torch.load
torch.load = lambda *a, **k: _load(*a, **{**k, 'map_location': k.get('map_location', 'cpu')})   # CPU-only laptop
import perth
if getattr(perth, 'PerthImplicitWatermarker', None) is None:          # its optional part didn't load on Windows
    perth.PerthImplicitWatermarker = perth.DummyWatermarker
from chatterbox.tts import ChatterboxTTS

ref, out = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 10 ** 6
lines = [l.strip() for l in open('script.txt', encoding='utf-8') if l.strip()][:n]
STRONG = ("That's the", "That can rip", "Until you look", "Most people call", "Now this farm has", "Bonus trick:")
GAP = {'Rewind!': 0.95, 'Now this farm has everything...': 1.15, 'This farm gets paid by it!': 0.55,
       "Let's rewind to one cow and a bucket.": 0.45}
model = ChatterboxTTS.from_pretrained(device='cpu')
sr = model.sr
parts = []
for i, l in enumerate(lines):
    excited = l.endswith('!'); strong = l.startswith(STRONG) or 'call the vet' in l; problem = l.startswith('But ')
    ex = 0.85 if excited else 0.55 if strong else 0.70 if problem else 0.65
    cfg = 0.35 if excited else 0.5 if strong else 0.4          # lower cfg = quicker, livelier delivery
    torch.manual_seed(7 + i)
    wav = model.generate(l, audio_prompt_path=ref, exaggeration=ex, cfg_weight=cfg, temperature=0.8)
    a = wav.squeeze(0).cpu().numpy().astype(np.float32)
    idx = np.where(np.abs(a) > 0.01)[0]
    if len(idx): a = a[max(0, idx[0] - int(0.01 * sr)):idx[-1] + int(0.02 * sr)]
    if strong and parts: parts.append(np.zeros(int(0.18 * sr), np.float32))
    parts += [a, np.zeros(int((GAP.get(l, 0.14) if i < len(lines) - 1 else 0.05) * sr), np.float32)]
    print(f'{i + 1}/{len(lines)} {len(a) / sr:4.1f}s ex={ex}  {l}', flush=True)
v = np.concatenate(parts)
v = v / max(1e-6, np.max(np.abs(v))) * 0.9
ta.save(out, torch.from_numpy(v).unsqueeze(0), sr)
print('DONE', out, round(len(v) / sr, 1), 's')
