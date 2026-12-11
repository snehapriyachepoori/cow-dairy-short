"""Soft music bed + SFX under voice.wav -> mix.wav (48 kHz). Run inside the project folder.
sfx.json: [{"t": 3.4, "kind": "pop"}, ...]  kinds: pop, click, clack, whoosh, thud, splash, ding, buzz, tick
Like bru3D, the bed comes in after the hook (style.json "music_in", fade 1.2 s) and plays to the end,
very quietly (style.json "music_gain", 0.45 = about -7 dB under the old level) and ducked under the voice."""
import os, json
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000
v, vsr = sf.read('voice.wav', dtype='float32')
if v.ndim > 1: v = v.mean(1)
v = np.interp(np.arange(int(len(v) * SR / vsr)) / SR, np.arange(len(v)) / vsr, v).astype(np.float32)
T = len(v) / SR + 0.3; N = int(T * SR)
rng = np.random.default_rng(5)
def t_(d): return np.arange(int(d * SR)) / SR
def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def noise(d): return rng.standard_normal(int(d * SR))
def env(d, a=0.005, k=8.0): t = t_(d); return np.minimum(1, t / a) * np.exp(-k * t)
def place(buf, x, at, g=1.0):
    i = int(at * SR); j = min(len(buf), i + len(x))
    if j > i: buf[i:j] += x[:j - i] * g

# ---------------- music: light, curious pluck + soft pad, 96 bpm (calm explainer bed)
bpm = 96; beat = 60 / bpm
def pluck(f, d=0.5):
    t = t_(d); return sum(np.sin(2 * np.pi * f * h * t) / h ** 1.8 for h in (1, 2, 3)) * env(d, 0.004, 6)
def pad(fs, d):
    t = t_(d); x = sum(np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 1.003 * t) for f in fs)
    a = np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.4); return lp(x * a, 1800)
prog = [[261.6, 329.6, 392.0], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [196.0, 246.9, 293.7]]
music = np.zeros(N)
bar = 4 * beat; nbar = int(T / bar) + 1
for b in range(nbar):
    ch = prog[b % 4]; at = b * bar
    place(music, pad([f / 2 for f in ch], bar + 0.4), at, 0.05)
    patt = [0, 2, 1, 2, 0, 2, 1, 2]
    for i, n in enumerate(patt):
        place(music, pluck(ch[n] * 2, 0.45), at + i * beat / 2, 0.06 if i % 2 == 0 else 0.04)
    place(music, lp(noise(0.04), 6000) * env(0.04, 0.001, 80), at + beat, 0.02)
# duck under the voice
e = np.abs(v); k = int(0.12 * SR); e = np.convolve(e, np.ones(k) / k, 'same')
duck = 1 - 0.45 * np.clip(e / (e.max() * 0.25 + 1e-9), 0, 1)
duck = np.concatenate([duck, np.ones(N - len(duck))])[:N]
music *= duck
ST = json.load(open('style.json')) if os.path.exists('style.json') else {}
m_in = float(ST.get('music_in', 0.0)); tt = np.arange(N) / SR
music *= np.clip((tt - m_in) / 1.2, 0, 1) * float(ST.get('music_gain', 1.0))

# ---------------- SFX (quiet, literal)
def sfx(kind):
    if kind == 'pop':    t = t_(0.12); return np.sin(2 * np.pi * (500 + 900 * t / 0.12) * t) * env(0.12, 0.002, 30)
    if kind == 'click':  return hp(noise(0.03), 2000) * env(0.03, 0.0005, 120)
    if kind == 'clack':  return bp(noise(0.05), 1500, 5000) * env(0.05, 0.001, 70)
    if kind == 'whoosh': d = 0.45; return bp(noise(d), 400, 3000) * np.sin(np.pi * t_(d) / d) ** 2
    if kind == 'thud':   t = t_(0.3); return np.sin(2 * np.pi * (90 * np.exp(-8 * t) + 40) * t) * env(0.3, 0.003, 14)
    if kind == 'splash': return bp(noise(0.6), 800, 7000) * env(0.6, 0.01, 6)
    if kind == 'ding':   t = t_(0.9); return (np.sin(2 * np.pi * 1320 * t) + 0.5 * np.sin(2 * np.pi * 2640 * t)) * env(0.9, 0.002, 5)
    if kind == 'buzz':   t = t_(0.35); return np.sign(np.sin(2 * np.pi * 110 * t)) * env(0.35, 0.01, 4) * 0.5
    if kind == 'tick':   return hp(noise(0.015), 4000) * env(0.015, 0.0005, 200)
    return np.zeros(10)
fx = np.zeros(N)
if os.path.exists('sfx.json'):
    for s in json.load(open('sfx.json')):
        x = sfx(s['kind']); place(fx, x / (np.abs(x).max() + 1e-9), s['t'], s.get('g', 0.18))

voice = np.concatenate([v, np.zeros(N - len(v))])[:N]
mix = voice * 1.0 + music + fx
mix = mix / (np.abs(mix).max() + 1e-9) * 0.9
sf.write('mix.wav', mix.astype(np.float32), SR)
print('mix.wav', round(T, 2), 's')
