# Procedurally generated lo-fi loop (original, copyright-free). Usage: python3 music.py out.wav seconds
import math, random, struct, sys, wave

SR = 44100
out, DUR = sys.argv[1], float(sys.argv[2])
N = int(SR * DUR)
L = [0.0] * N
R = [0.0] * N
random.seed(int(sys.argv[4]) if len(sys.argv) > 4 else 7)
BPM = float(sys.argv[3]) if len(sys.argv) > 3 else 76
BEAT = 60 / BPM
BAR = BEAT * 4

def midi(n): return 440 * 2 ** ((n - 69) / 12)

def add(buf_l, buf_r, start, samples, pan=0.0):
    s = int(start * SR)
    gl, gr = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    for i, v in enumerate(samples):
        j = s + i
        if 0 <= j < N:
            buf_l[j] += v * gl
            buf_r[j] += v * gr

def epiano(freq, dur, vel):
    n = int(dur * SR); res = []
    for i in range(n):
        t = i / SR
        env = min(1, t / 0.008) * math.exp(-t * 1.6) * (1 if t < dur - .15 else max(0, (dur - t) / .15))
        trem = 1 + 0.12 * math.sin(2 * math.pi * 4.5 * t)
        v = math.sin(2 * math.pi * freq * t) + 0.25 * math.sin(2 * math.pi * freq * 2 * t) * math.exp(-t * 6) \
            + 0.08 * math.sin(2 * math.pi * freq * 3.01 * t) * math.exp(-t * 9)
        res.append(v * env * trem * vel)
    return res

def bass(freq, dur, vel):
    n = int(dur * SR)
    return [math.sin(2 * math.pi * freq * i / SR) * min(1, i / 400) * math.exp(-i / SR * 2.2) * vel for i in range(n)]

def kick(vel):
    n = int(.35 * SR); ph = 0; res = []
    for i in range(n):
        t = i / SR
        f = 45 + 90 * math.exp(-t * 30)
        ph += 2 * math.pi * f / SR
        res.append(math.sin(ph) * math.exp(-t * 9) * vel)
    return res

def noise_hit(dur, decay, lp, vel, tone=0):
    n = int(dur * SR); y = 0; res = []
    for i in range(n):
        t = i / SR
        y += lp * (random.uniform(-1, 1) - y)
        v = y + (0.4 * math.sin(2 * math.pi * tone * t) if tone else 0)
        res.append(v * math.exp(-t * decay) * vel)
    return res

def hat(vel):
    raw = noise_hit(.06, 70, 1.0, 1)
    prev = 0; res = []
    for v in raw:  # crude high-pass
        res.append((v - prev) * vel); prev = v
    return res

# Fmaj7 - Em7 - Dm7 - Cmaj7 (+9ths for colour)
CHORDS = [([53, 57, 60, 64, 67], 41), ([52, 55, 59, 62, 66], 40), ([50, 53, 57, 60, 64], 38), ([48, 52, 55, 59, 62], 36)]
if len(sys.argv) > 5 and sys.argv[5] == "b":  # Ebmaj7 - Dm7 - Gm7 - Cm7 (alt progression)
    CHORDS = [([51, 55, 58, 62, 65], 39), ([50, 53, 57, 60, 64], 38), ([55, 58, 62, 65, 69], 43), ([48, 51, 55, 58, 62], 36)]
bars = int(DUR / BAR) + 1
for b in range(bars):
    t0 = b * BAR
    notes, root = CHORDS[b % 4]
    for k, nn in enumerate(notes):
        add(L, R, t0 + k * 0.018 + random.uniform(0, .01), epiano(midi(nn), BAR * .95, .085), pan=-.4 + .2 * k)
    # small offbeat re-hit of chord top
    add(L, R, t0 + BEAT * 2.5, epiano(midi(notes[-1] + 12), BEAT * 1.4, .03), pan=.5)
    add(L, R, t0, bass(midi(root), BEAT * 1.8, .32))
    add(L, R, t0 + BEAT * 2.5, bass(midi(root), BEAT * 1.2, .26))
    if b == 0:
        continue  # first bar: keys only (intro)
    swing = BEAT * 0.08
    for kt in (0, BEAT * 1.75, BEAT * 2.5):
        add(L, R, t0 + kt, kick(.55))
    for st in (BEAT, BEAT * 3):
        add(L, R, t0 + st, noise_hit(.22, 18, .35, .16, tone=190), pan=.05)
    for h in range(8):
        add(L, R, t0 + h * BEAT / 2 + (swing if h % 2 else 0), hat(.10 if h % 2 else .14), pan=.3)

# vinyl crackle + hiss
for i in range(N):
    if random.random() < 0.0009:
        a = random.uniform(.02, .07) * random.choice((-1, 1))
        L[i] += a; R[i] += a * .8
    hs = random.uniform(-1, 1) * .004
    L[i] += hs; R[i] += hs

peak = max(max(abs(x) for x in L), max(abs(x) for x in R))
g = 0.9 / peak
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(b"".join(struct.pack("<hh", int(L[i] * g * 32767), int(R[i] * g * 32767)) for i in range(N)))
