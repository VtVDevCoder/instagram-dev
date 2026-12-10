"""Generate an original, royalty-free soundtrack: pad + arpeggio + soft kick.
Usage: python3 audio/synth.py OUT.wav SECONDS [BPM]"""
import sys, wave
import numpy as np

SR = 44100
out, dur = sys.argv[1], float(sys.argv[2])
bpm = float(sys.argv[3]) if len(sys.argv) > 3 else 112
beat = 60 / bpm
t = np.arange(int(SR * dur)) / SR
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
# Am - F - C - G, one chord per bar (4 beats)
chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
mix = np.zeros_like(t)
bar = 4 * beat
for i in range(int(dur / bar) + 1):
    s, e = int(i * bar * SR), min(int((i + 1) * bar * SR), len(t))
    if s >= len(t): break
    seg = t[s:e] - t[s]
    env = np.minimum(1, seg / 0.4) * np.minimum(1, (seg[-1] - seg + 1e-3) / 0.3)
    for n in chords[i % 4]:
        f = hz(n)
        mix[s:e] += 0.08 * env * (np.sin(2*np.pi*f*seg) + 0.3*np.sin(2*np.pi*f*1.003*seg) + 0.15*np.sin(4*np.pi*f*seg))
    # arpeggio, 8th notes, one octave up
    notes = chords[i % 4] + [chords[i % 4][0] + 12]
    step = beat / 2
    for k in range(8):
        a = s + int(k * step * SR); b = min(a + int(step * SR), e)
        if a >= e: break
        st = t[a:b] - t[a]
        f = hz(notes[[0, 1, 2, 3, 2, 1, 0, 2][k]] + 12)
        mix[a:b] += 0.06 * np.exp(-st * 9) * np.sign(np.sin(2*np.pi*f*st)) * 0.5 + 0.05*np.exp(-st*9)*np.sin(2*np.pi*f*st)
# soft kick on every beat after the first bar
for k in range(int(dur / beat)):
    if k < 4: continue
    a = int(k * beat * SR); b = min(a + int(0.25 * SR), len(t))
    st = t[a:b] - t[a]
    mix[a:b] += 0.35 * np.exp(-st * 18) * np.sin(2*np.pi*(50 + 90*np.exp(-st*30))*st)
fade = np.minimum(1, np.minimum(t / 0.8, (dur - t) / 1.5))
mix *= fade
mix /= np.max(np.abs(mix)) * 1.12
pcm = (np.stack([mix, np.roll(mix, 200)], 1) * 32767).astype('<i2')
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
