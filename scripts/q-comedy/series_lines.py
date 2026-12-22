"""Build time-aligned dialogue and 48 Hz jaw envelopes from local SAPI takes."""
import json
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

OUT = Path(__file__).resolve().parents[2] / 'output' / 'q-comedy'
FS = 48000


def dialogue(movie, role, cues):
    stereo = np.zeros((30 * FS, 2))
    for name, start, end, pitch, level, pan in cues:
        hz, w = wavfile.read(OUT / (name+'.wav'))
        w = w.astype(float)
        w /= abs(w).max()
        voiced = np.flatnonzero(abs(w) > .012)
        w = w[max(0, voiced[0]-350):voiced[-1]+730]
        rate = max(hz*pitch, len(w)/(end-start))
        w = signal.resample_poly(w, FS, round(rate))
        w = signal.sosfilt(signal.butter(2, 116, 'highpass', fs=FS, output='sos'), w)
        w = np.tanh(w*2.21) * level
        w[:160] *= np.linspace(0, 1, 160)
        w[-360:] *= np.linspace(1, 0, 360)
        i = round(start*FS)
        stereo[i:i+len(w)] += w[:,None] * [1-pan, 1+pan]
        print(name, start, round(start+len(w)/FS, 3))
    a = np.sqrt((stereo.reshape(-1, 2000)**2).mean(axis=1))
    weights = np.minimum(.93, np.convolve(a,[.13,.27,.34,.2,.06],'same')*7.6)
    (OUT/(movie+'-jaw.json')).write_text(json.dumps({role:weights.round(4).tolist()}))
    stereo[2120:] += stereo[:-2120,::-1] * .067
    wavfile.write(OUT/(movie+'-lines.wav'), FS, (np.clip(stereo, -.95, .95)*32767).astype('<i2'))


dialogue('retouch','wei',[
    ('tidy',6.18,10.86,1.03,.47,-.05),
    ('wait',22.96,24.03,1.08,.51,-.05),
    ('better',24.48,26.78,.99,.46,-.05)])
crowd=[]
for t, last, text in [(1.43,2.37,'name1'), (2.53,3.43,'name1'), (3.57,4.98,'love'), (5.19,6.63,'autograph')]:
    crowd.extend([(text,t,last,1.23,.36,-.29),(text,t+.058,last,1.39,.29,.36)])
dialogue('sign','boys',crowd)
