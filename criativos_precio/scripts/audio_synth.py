"""Sintetiza (do zero, livre de direitos) a música de fundo e os efeitos.
Saída: criativos/video/v1/musica.wav, whoosh.wav, chaching.wav
"""
import os, sys, numpy as np, soundfile as sf
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'video', sys.argv[2] if len(sys.argv) > 2 else 'v1'); SR = 44100
rng = np.random.default_rng(1)
midi = lambda m: 440 * 2 ** ((m - 69) / 12)

def ks(freq, dur, bright=0.5):
    n = int(SR * dur); p = max(2, int(SR / freq)); buf = rng.uniform(-1, 1, p) * 0.8; out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = (buf[i % p] + buf[(i + 1) % p]) * 0.5 * (0.996 + 0.003 * bright)
    return out * np.exp(-np.arange(n) / SR * 2.2)

def bell(freq, dur, amp=1.0):
    t = np.arange(int(SR * dur)) / SR; s = np.zeros_like(t)
    for k, (r, a, d) in enumerate([(1, 1, 2.5), (2.0, 0.35, 4), (3.0, 0.18, 6), (4.2, 0.08, 9)]):
        s += a * np.sin(2 * np.pi * freq * r * t) * np.exp(-t * d)
    return s * amp * np.minimum(1, t / 0.003)

def music(dur):
    bpm = 120; beat = 60 / bpm; n = int(SR * (dur + 1)); L = np.zeros(n); R = np.zeros(n)
    prog = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]          # C G Am F
    melody = [72, 76, 79, 76, 74, 71, 74, 79, 72, 76, 72, 69, 69, 72, 77, 76]
    cache = {}
    def add(sig, t0, pan=0.0, g=1.0):
        i = int(t0 * SR); j = min(n, i + len(sig))
        if i >= n: return
        L[i:j] += sig[:j - i] * g * (1 - pan) ; R[i:j] += sig[:j - i] * g * (1 + pan)
    bars = int(dur / (4 * beat)) + 2
    for b in range(bars):
        ch = prog[b % 4]; t_bar = b * 4 * beat
        for e in range(8):                                    # arpejo em colcheias (dedilhado)
            m = (ch + [c + 12 for c in ch])[[0, 1, 2, 3, 2, 1, 2, 4][e]]
            key = m
            if key not in cache: cache[key] = ks(midi(m), 0.9)
            add(cache[key], t_bar + e * beat / 2, pan=0.25 if e % 2 else -0.25, g=0.32)
        for q in range(4):                                    # baixo
            if q in (0, 2):
                t = np.arange(int(SR * beat * 1.6)) / SR; f = midi(ch[0] - 24)
                s = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 3) * np.minimum(1, t / 0.01)
                add(s, t_bar + q * beat, g=0.45)
        for q in range(4):                                    # sininho / melodia
            m = melody[(b * 4 + q) % 16]
            if (b * 4 + q) % 2 == 0 or q == 3: add(bell(midi(m), 0.9), t_bar + q * beat, pan=0.1, g=0.16)
        for e in range(8):                                    # chocalho
            s = rng.normal(0, 1, int(SR * 0.05)); s = np.diff(s, prepend=0) * np.exp(-np.arange(len(s)) / SR * 90)
            add(s, t_bar + e * beat / 2, pan=0.4, g=0.05 if e % 2 else 0.08)
        for q in (1, 3):                                      # palminha suave
            s = rng.normal(0, 1, int(SR * 0.12)); s = np.diff(s, prepend=0) * np.exp(-np.arange(len(s)) / SR * 35)
            add(s, t_bar + q * beat, pan=-0.1, g=0.07)
    out = np.stack([L, R], 1)[:int(SR * dur)]
    return out / np.abs(out).max() * 0.8

def whoosh(dur=0.42):
    n = int(SR * dur); t = np.arange(n) / SR; x = rng.normal(0, 1, n)
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    fc = 400 + 5000 * np.sin(np.pi * t / dur) ** 1.5; y = np.zeros(n); s = 0
    for i in range(n):
        a = np.exp(-2 * np.pi * fc[i] / SR); s = (1 - a) * x[i] + a * s; y[i] = s
    y = np.diff(y, prepend=0) * 3 + y * 0.5
    y = y * env; y /= np.abs(y).max(); pan = np.linspace(-0.6, 0.6, n)
    return np.stack([y * (1 - pan), y * (1 + pan)], 1) * 0.7

def chaching():
    n = int(SR * 1.3); out = np.zeros(n)
    k = rng.normal(0, 1, int(SR * 0.06)) * np.exp(-np.arange(int(SR * 0.06)) / SR * 70); out[:len(k)] += k * 0.5     # "ca" (gaveta)
    t0 = int(SR * 0.09)
    for f, a in [(2093, 1), (2637, 0.7), (3136, 0.6), (4186, 0.4), (5274, 0.25)]:
        t = np.arange(n - t0) / SR; out[t0:] += a * np.sin(2 * np.pi * f * t * (1 + 0.002 * np.sin(2 * np.pi * 7 * t))) * np.exp(-t * 3.2)
    for d in (0.16, 0.24):                                                                                          # moedinhas
        i = int(SR * d); t = np.arange(n - i) / SR; out[i:] += 0.35 * np.sin(2 * np.pi * 3520 * t) * np.exp(-t * 14)
    out /= np.abs(out).max(); return np.stack([out, out], 1) * 0.8

if __name__ == '__main__':
    dur = float(sys.argv[1]) if len(sys.argv) > 1 else 14
    sf.write(os.path.join(OUT, 'musica.wav'), music(dur), SR)
    sf.write(os.path.join(OUT, 'whoosh.wav'), whoosh(), SR)
    sf.write(os.path.join(OUT, 'chaching.wav'), chaching(), SR)
    print('ok')
