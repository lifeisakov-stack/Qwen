#!/usr/bin/env python3
"""Тихий фоновый эмбиент без авторских прав (синтез с нуля): мягкие аккорды + редкие ноты пианино + реверб.

python tools/ambient.py out.wav --sec 990 [--seed 1]
"""
import argparse

import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve

SR = 44100
# ля минор: Am – F – C – G – Am – Dm – F – E
CHORDS = [
    [57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62],
    [57, 60, 64], [50, 53, 57], [53, 57, 60], [52, 56, 59],
]
CHORD_SEC = 8.0


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def pad(n0, n, notes, rng):
    t = np.arange(n) / SR
    out = np.zeros(n, np.float32)
    for m in notes + [notes[0] - 12]:
        for det in (-0.12, 0.12):
            f = hz(m) * 2 ** (det / 12)
            ph = rng.uniform(0, 6.28)
            out += (np.sin(2 * np.pi * f * t + ph) + 0.25 * np.sin(4 * np.pi * f * t + ph)).astype(np.float32)
    att = np.minimum(1, t / 2.5)
    rel = np.minimum(1, (t[-1] - t) / 2.5)
    lfo = 0.85 + 0.15 * np.sin(2 * np.pi * 0.07 * (t + n0 / SR))
    return out * (att * rel * lfo).astype(np.float32) / 10


def piano(f, sec=4.0):
    t = np.arange(int(sec * SR)) / SR
    env = np.exp(-t * 1.6) * np.minimum(1, t / 0.005)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 2.5) + 0.12 * np.sin(6 * np.pi * f * t) * np.exp(-t * 4)
    return (s * env).astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--sec", type=float, default=600)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    N = int(a.sec * SR)
    mix = np.zeros(N + SR * 6, np.float32)
    cn = int(CHORD_SEC * SR)
    k = 0
    pos = 0
    while pos < N:
        notes = CHORDS[k % len(CHORDS)]
        L = cn + SR * 3  # перекрытие аккордов
        mix[pos:pos + L] += pad(pos, L, notes, rng)[:len(mix) - pos]
        # 2–3 тихие ноты пианино на аккорд, из аккорда октавой выше
        tt = 0.5
        while tt < CHORD_SEC - 1:
            m = int(rng.choice(notes)) + 12 + int(rng.choice([0, 0, 12]))
            note = piano(hz(m)) * rng.uniform(0.18, 0.3)
            s = pos + int(tt * SR)
            e = min(len(mix), s + len(note))
            mix[s:e] += note[:e - s]
            tt += rng.uniform(1.8, 3.2)
        pos += cn
        k += 1
    # реверб: затухающий шум 3 с
    ir_t = np.arange(int(3 * SR)) / SR
    ir = (rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 2.2)).astype(np.float32)
    ir /= np.sqrt((ir ** 2).sum())
    wet = fftconvolve(mix, ir)[:len(mix)].astype(np.float32)
    out = 0.55 * mix + 0.45 * wet
    # мягкий срез верхов (однополюсный НЧ-фильтр через свёртку с экспонентой)
    lp = np.exp(-np.arange(64) / 6.0).astype(np.float32)
    out = fftconvolve(out, lp / lp.sum())[:N]
    fade = int(4 * SR)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-fade:] *= np.linspace(1, 0, fade)
    out = out / np.max(np.abs(out)) * 0.8
    sf.write(a.out, np.stack([out, out], 1), SR)
    print(f"{a.out}: {a.sec:.0f} c")


if __name__ == "__main__":
    main()
