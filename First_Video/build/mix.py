import json, subprocess, numpy as np, soundfile as sf, pyloudnorm as pyln
SR = 48000
R = '../reel/assets/'
plan = json.load(open('plan.json'))
sfxt = plan['sfx']
T = json.load(open('../timeline.json'))
TOTAL = T['total_duration']
N = int(round(TOTAL * SR))
meter = pyln.Meter(SR)

# ---- voice: light, natural. high-pass, gentle de-ess, soft 2:1 glue, normalise ----
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '../voice/voice_v2_trimmed.wav', '-af',
  'highpass=f=75,deesser=i=0.25,acompressor=threshold=-17dB:ratio=2:attack=25:release=240:makeup=2',
  '-ar', '48000', '-ac', '1', 'voice_proc.wav'], check=True)
v, _ = sf.read('voice_proc.wav')
v = v * 10**((-16.5 - meter.integrated_loudness(v)) / 20)
voice = np.zeros(N)
vlen = min(len(v), N)
voice[:vlen] = v[:vlen]

# ---- music bed: quiet, sidechain ducked under the voice ----
m, _ = sf.read(R + 'music/bed.wav')
m = m.mean(1) if m.ndim > 1 else m
mm = np.zeros(N)
mm[:min(N, len(m))] = m[:N]
# quiet bed so the voice always sits on top
mm = mm * 10**((-23.0 - meter.integrated_loudness(mm[:int((TOTAL - 2) * SR)])) / 20)

win = int(0.025 * SR)
rms = np.sqrt(np.convolve(voice**2, np.ones(win) / win, 'same'))
act = (rms > 10**(-44 / 20)).astype(float)
# smooth gate: 40 ms attack, 320 ms release
g = np.zeros(N)
a1 = np.exp(-1 / (0.04 * SR))
r1 = np.exp(-1 / (0.32 * SR))
z = 0.0
for i in range(0, N, 48):
    x = act[i]
    c = a1 if x > z else r1
    z = x + (z - x) * (c**48)
    g[i:i + 48] = z
# gentle duck: 11 dB under speech, 4 dB in the gaps (music stays musical, never buried-sounding)
duck_db = -11.0 * g + (-4.0) * (1 - g)

# music drops back for the CTA reveal (last 2.5 s of B12)
b12 = [b for b in T['beats'] if b['id'] == 'B12'][0]
d0, d1 = int((b12['end'] - 2.5) * SR), int(b12['end'] * SR)
ramp = int(0.15 * SR)
drop = np.zeros(N)
drop[d0:d1] = -16
drop[d0:d0 + ramp] = np.linspace(0, -16, ramp)
drop[max(0, d1 - ramp):d1] = np.linspace(-16, 0, ramp)
music = mm * 10**((duck_db + drop) / 20)

# ---- sound design moments ----
def place(fname, t, db):
    x, _ = sf.read(R + f'sfx/{fname}.wav')
    x = x.mean(1) if x.ndim > 1 else x
    i = int(round(t * SR))
    out = np.zeros(N)
    if 0 <= i < N:
        L = min(len(x), N - i)
        out[i:i + L] = x[:L] * 10**(db / 20)
    return out

# (sfx file, time key in plan.sfx, gain dB)
moments = [
    ('sting', 'sting1', -15),
    ('riser', 'riser', -22),
    ('whoosh', 'whoosh_b02', -19),
    ('impact', 'impact', -15),
    ('click', 'toggle', -17),
    ('chime', 'chime1', -16),
    ('hit', 'hit', -15),
    ('sting', 'sting2', -14),
]
fx = np.zeros(N)
for fname, key, db in moments:
    if key in sfxt:
        fx += place(fname, sfxt[key], db)

# ---- master: sum, normalise to -14 LUFS, transparent true-peak limit ----
fade = int(0.004 * SR)

def finish(x, path):
    x = x.copy()
    x[:fade] *= np.linspace(0, 1, fade)
    tail = int(0.3 * SR)
    x[-tail:] *= np.linspace(1, 0, tail)
    y = np.stack([x, x], 1)
    y = y * 10**((-14.0 - meter.integrated_loudness(y)) / 20)
    sf.write('pre2.wav', y, SR, subtype='FLOAT')
    # oversampled limiter with headroom + slower attack so transients are not crushed
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'pre2.wav', '-af',
      'aresample=192000,alimiter=limit=0.9:attack=5:release=80:level=false,aresample=48000',
      '-c:a', 'pcm_s16le', path], check=True)

finish(voice + music + fx, R + 'audio/mix.wav')
finish(voice + fx, R + 'audio/mix_nomusic.wav')
print('done: voice -16.5, music bed -23 ducked, master -14 LUFS')
