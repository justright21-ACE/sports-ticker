#!/usr/bin/env python3
"""Round 3 of the sound samples: shouted touchdown calls from Chatterbox (Resemble AI, MIT license), in its own built-in
voice, with its emotion-exaggeration control turned up. No reference recording is used (no cloning anyone).

The target, from studying what makes a real radio call feel real: very short (under 2 seconds), shouted rather than
spoken, "down" falling in pitch, then "BEARS!" jumping up and held, with a crowd low underneath.

Runs in GitHub Actions (sound-shouts.yml): sounds/samples/shout-*.mp3, heard on samples.html.
"""
import os, subprocess, sys
import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(__file__))
from make_samples import crowd, mix, mp3, run, SR, TMP          # the same crowd and loudness as the other samples

TAKES = [  # (file, text, exaggeration, cfg weight, seed)
    ('a', 'Touchdown, Bears!', 0.9, 0.3, 11),
    ('b', 'TOUCHDOWN! BEARS!', 1.3, 0.3, 12),
    ('c', 'Touchdown... BEARS!!', 1.6, 0.25, 13),
    ('d', 'Touchdown Bears! Touchdown Bears!', 1.3, 0.3, 14),
    ('e', 'Oh, TOUCHDOWN, BEARS!', 1.8, 0.2, 15),
]


def main():
    import torch
    import torchaudio as ta
    from chatterbox.tts import ChatterboxTTS
    os.makedirs(TMP, exist_ok=True)
    model = ChatterboxTTS.from_pretrained(device='cpu')
    print('shouts:')
    lay, t = [], 0.6
    for name, text, ex, cfg, seed in TAKES:
        torch.manual_seed(seed)
        wav = model.generate(text, exaggeration=ex, cfg_weight=cfg, temperature=0.8)
        raw = os.path.join(TMP, 'shout-%s-raw.wav' % name)
        ta.save(raw, wav, model.sr)
        clean = os.path.join(TMP, 'shout-%s.wav' % name)                    # trimmed, a little compression, 44.1 kHz
        run(['ffmpeg', '-y', '-i', raw, '-af',
             'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,'
             'aresample=%d,highpass=f=80,acompressor=threshold=0.15:ratio=3:attack=4:release=80:makeup=1.5' % SR, '-ac', '1', clean])
        a, _ = sf.read(clean)
        d = len(a) / SR
        w = os.path.join(TMP, 'shout-%s-mix.wav' % name)                     # each take on its own, over a low crowd
        mix([(clean, 0.5, 1.0)], d + 1.6, w, crowd_level=0.09, crowd_shape=(0.15, 0.75))
        mp3(w, 'shout-' + name)
        lay.append((clean, t, 1.0))
        t += d + 1.2
    w = os.path.join(TMP, 'shout-all.wav')
    mix(lay, t + 0.4, w, crowd_level=0.07, crowd_shape=(0.05, 0.95))
    mp3(w, 'shout-all')


if __name__ == '__main__':
    main()
