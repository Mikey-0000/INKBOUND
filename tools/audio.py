"""Original music loops and sound effects, synthesised from scratch."""
import subprocess, wave, os
import numpy as np

SR = 22050
rng = np.random.default_rng(3)

def note(n): return 440.0 * 2 ** ((n - 69) / 12)

def tone(f, dur, kind='sine', a=0.005, decay=3.0, bend=0.0):
    t = np.arange(int(SR * dur)) / SR
    ph = 2 * np.pi * np.cumsum(f * (1 + bend * t / max(dur, 1e-3))) / SR
    if kind == 'marimba': w = np.sin(ph) + 0.35 * np.sin(4 * ph) * np.exp(-t * 18)
    elif kind == 'square': w = np.tanh(3 * np.sin(ph)) * 0.6
    elif kind == 'bell': w = np.sin(ph) + 0.5 * np.sin(2.76 * ph) * np.exp(-t * 6)
    elif kind == 'bass': w = np.sin(ph) + 0.3 * np.sin(2 * ph)
    else: w = np.sin(ph)
    env = np.minimum(1, t / a) * np.exp(-t * decay) * np.minimum(1, (dur - t) / 0.01)
    return w * env

def hiss(dur, decay, hp=True):
    n = rng.standard_normal(int(SR * dur))
    if hp: n = np.diff(n, prepend=0)
    return n * np.exp(-np.arange(n.size) / SR * decay)

def put(buf, at, sig, vol):
    i = int(at * SR) % buf.size
    idx = (i + np.arange(sig.size)) % buf.size
    np.add.at(buf, idx, sig * vol)

def write(path, x):
    x = x / max(1.0, np.abs(x).max() / 0.9)
    with wave.open('/tmp/ink.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32000).astype(np.int16).tobytes())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/ink.wav', '-c:a', 'libvorbis', '-q:a', '3', path], check=True)

# name: bpm, root, chords (semitones from root), lead voice, swing, scale
SONGS = {
    'menu': (96, 60, [(0, 4, 7), (9, 12, 16), (5, 9, 12), (7, 11, 14)], 'bell', 0.0, 0.7),
    'w0': (92, 57, [(0, 3, 7), (-4, 0, 3), (-7, -4, 0), (-2, 2, 5)], 'marimba', 0.0, 0.5),
    'w1': (126, 62, [(0, 4, 7), (5, 9, 12), (2, 5, 9), (7, 11, 14)], 'marimba', 0.16, 1.0),
    'w2': (112, 55, [(0, 3, 7, 10), (5, 8, 12, 15), (-2, 2, 5, 8), (3, 7, 10, 14)], 'square', 0.2, 0.8),
    'w3': (84, 64, [(0, 4, 7, 11), (-3, 0, 4, 7), (2, 6, 9, 13), (-5, -1, 2, 6)], 'bell', 0.0, 0.6),
    'boss': (168, 50, [(0, 3, 6), (1, 4, 7), (0, 3, 6), (-2, 1, 5)], 'square', 0.0, 1.5),
    'w4': (152, 52, [(0, 3, 7), (0, 3, 7), (-4, 0, 3), (-2, 2, 5)], 'square', 0.0, 1.3),
}

def song(name, bpm, root, chords, lead, swing, drive):
    beat = 60 / bpm
    buf = np.zeros(int(SR * beat * 32))
    r = np.random.default_rng(sum(map(ord, name)))
    motif = [r.integers(0, 3) for _ in range(8)]
    for bar in range(8):
        ch = chords[bar % len(chords)]
        t0 = bar * beat * 4
        for n in ch:
            put(buf, t0, tone(note(root + n), beat * 4, 'sine', 0.25, 0.5), 0.06)
        for b in range(4):
            put(buf, t0 + b * beat, tone(note(root + ch[[0, 2, 1, 2][b] % len(ch)] - 24), beat * 0.9, 'bass', 0.01, 3.5), 0.28)
            if name != 'menu':
                if b in (0, 2): put(buf, t0 + b * beat, tone(110, 0.16, 'sine', 0.002, 22, -0.6), 0.5 * drive)
                if b in (1, 3): put(buf, t0 + b * beat, hiss(0.14, 28), 0.10 * drive)
                for h in (0, 0.5 + swing):
                    put(buf, t0 + (b + h) * beat, hiss(0.05, 90), 0.05 * drive)
        for s in range(8):
            if r.random() < (0.8 if s % 2 == 0 else 0.45):
                n = ch[(motif[(s + (bar // 4) * 3) % 8] + (s // 3)) % len(ch)] + (12 if s % 5 else 0)
                at = t0 + (s // 2 + (s % 2) * (0.5 + swing)) * beat
                v = tone(note(root + n), beat * 1.2, lead, 0.004, 5.0)
                put(buf, at, v, 0.17 if lead != 'square' else 0.09)
                put(buf, at + beat * 0.75, v, 0.05)
    write(f'audio/{name}.ogg', buf)

def sfx():
    def s(name, parts, dur):
        buf = np.zeros(int(SR * dur))
        for at, sig, vol in parts:
            seg = sig[:buf.size - int(at * SR)]
            buf[int(at * SR):int(at * SR) + seg.size] += seg * vol
        write(f'audio/{name}.ogg', buf)
    s('jump', [(0, tone(300, 0.18, 'square', decay=12, bend=1.6), 0.35)], 0.2)
    s('land', [(0, hiss(0.1, 50, False), 0.25), (0, tone(90, 0.1, decay=30), 0.5)], 0.12)
    s('stomp', [(0, tone(420, 0.2, 'square', decay=14, bend=-0.8), 0.45), (0, hiss(0.08, 40), 0.2)], 0.22)
    s('bounce', [(0, tone(180, 0.4, decay=6, bend=2.4), 0.6)], 0.42)
    s('dash', [(0, hiss(0.25, 12), 0.45), (0, tone(600, 0.2, decay=12, bend=-0.6), 0.15)], 0.26)
    s('flip', [(0, tone(330, 0.35, 'bell', decay=6, bend=1.0), 0.4)], 0.36)
    s('drop', [(0, tone(note(88), 0.1, 'bell', decay=20), 0.3), (0.05, tone(note(95), 0.2, 'bell', decay=14), 0.3)], 0.26)
    s('page', [(i * 0.09, tone(note(n), 0.5, 'bell', decay=5), 0.35) for i, n in enumerate((72, 76, 79, 84))], 0.8)
    s('post', [(0, tone(note(67), 0.2, 'marimba', decay=8), 0.5), (0.12, tone(note(74), 0.35, 'marimba', decay=6), 0.5)], 0.5)
    s('hurt', [(0, tone(260, 0.3, 'square', decay=8, bend=-1.0), 0.5)], 0.32)
    s('boss_start', [(i * 0.22, tone(note(n), 0.6, 'square', decay=4), 0.4) for i, n in enumerate((43, 44, 38))], 1.2)
    s('boss_hit', [(0, tone(160, 0.35, 'square', decay=9, bend=-0.7), 0.6), (0, hiss(0.18, 18), 0.4), (0.06, tone(note(84), 0.3, 'bell', decay=10), 0.3)], 0.42)
    s('boss_down', [(i * 0.11, tone(200 - i * 16, 0.4, 'square', decay=8, bend=-0.6), 0.45) for i in range(7)] + [(0.8, tone(note(72), 0.8, 'bell', decay=3), 0.4)], 1.7)
    s('slam', [(0, tone(70, 0.4, decay=9, bend=-0.5), 0.8), (0, hiss(0.3, 12, False), 0.3)], 0.42)
    s('spit', [(0, tone(520, 0.16, 'square', decay=16, bend=-0.5), 0.25)], 0.18)
    s('turn', [(0, hiss(0.45, 7), 0.3), (0.08, hiss(0.25, 14, False), 0.2), (0.3, tone(90, 0.12, decay=30), 0.3)], 0.5)
    s('erase', [(i * 0.17, hiss(0.14, 16, False), 0.45) for i in range(8)] + [(0.2, tone(180, 1.2, 'sine', decay=1.5, bend=-0.6), 0.3)], 1.5)
    s('win', [(i * 0.14, tone(note(n), 0.8, 'marimba', decay=4), 0.45) for i, n in enumerate((60, 64, 67, 72, 76, 72, 79))], 1.8)

os.makedirs('audio', exist_ok=True)
for k, v in SONGS.items():
    song(k, *v)
sfx()
