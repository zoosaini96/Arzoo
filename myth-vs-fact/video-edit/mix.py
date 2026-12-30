"""Speech + hook voice + ducked music + sound effects.  usage: mix.py WORK UPLOADS AUDIO_DIR OUT.wav"""
import sys, json, subprocess, glob, re, numpy as np, soundfile as sf
W, U, H, out = sys.argv[1:5]; D = json.load(open(f"{W}/m/timeline.json")); SR = 48000; N = int(D["T"] * SR) + SR
def load(f, af="anull"): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-af", af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "f4").copy()
def lufs(a):
    sf.write(f"{W}/m/_l.wav", a, SR); r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{W}/m/_l.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
def put(b, a, t): i = int(t * SR); b[i:i + len(a)] += a[:max(0, N - i)]
sp = np.zeros(N, "f4")
for e in D["A"]:
    k, n = e[0].split(":")
    if k == "hook": a = load(f"{H}/{n}-girl-voice-1.mp3")
    else:
        a = load(f"{U}/{n}.mov", "highpass=f=85,afftdn=nr=12:nf=-45,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120:makeup=1")
        a = a[int(e[3] * SR):int((e[3] + e[2]) * SR)]; f = int(.02 * SR); a[:f] *= np.linspace(0, 1, f); a[-f * 2:] *= np.linspace(1, 0, f * 2)
    g = lufs(np.tile(a, 3)); a *= 10 ** ((-16 - g) / 20); print(n, "was", g); put(sp, np.tanh(a * 1.05) / 1.05, e[1])
# music, lowered whenever someone is talking
mu = load(f"{W}/dl/m33.mp3")[int(9 * SR):][:N]; mu = np.pad(mu, (0, N - len(mu)))
h = SR // 100; act = np.sqrt(np.add.reduceat(sp ** 2, np.arange(0, N, h)) / h) > .012; g = np.zeros(len(act)); cur = 1
for i in range(len(act)): tgt = 0 if act[max(0, i - 25):i + 12].any() else 1; cur += (tgt - cur) * (.12 if tgt == 0 else .05); g[i] = cur
g = np.interp(np.arange(N), np.arange(len(g)) * h, .085 + .115 * g); t = np.arange(N) / SR
mu *= g * np.clip(t / .3, 0, 1) * np.clip((D["T"] - t) / 1.6, 0, 1)
fx = np.zeros(N, "f4")
def s(i, t, v, cut=None):
    a = load(f"{W}/dl/s{i}.mp3"); a = a / max(1e-6, abs(a).max()) * v
    if cut: c = int(cut * SR); a = a[:c]; a[-c // 3:] *= np.linspace(1, 0, len(a[-c // 3:]))
    put(fx, a, max(0, t))
s(1490, 0, .3); s(2357, .35, .3); s(2357, .7, .3); s(951, .95, .14)
for q in D["Q"]:
    s(166, q["h0"] - .2, .3); s(2354, q["h0"] + .06, .2)
    s(948, q["V"], .2, .8) if q["v"] == "MYTH" else s(2870, q["V"], .24, 1.6)
    s(3005, q["V"] + .42, .22); s(2357, q["V"] + .68, .34)
    if "b0" in q: s(3005, q["b0"], .25)
    if "g0" in q: s(2354, q["g0"], .2)
    if q.get("g") == "docs": [s(2357, q["g0"] + .2 + i * .28, .24) for i in range(3)]
    if q.get("g") == "lenders": [s(2357, q["g0"] + .95 + i * .35, .24) for i in range(3)]
    if q.get("g") == "five": s(2357, q["V"] + 3.43, .35)
    if q.get("ex"): s(1490, q["x0"], .22); n = 3 if q["ex"] == "part" else 4; st = .5 if n == 3 else .4; [s(2357, q["x0"] + .52 + i * st, .28) for i in range(n)]
s(166, D["END"] - .2, .3); s(938, D["END"] + .3, .2)
m = sp + mu + fx; m = m[:int(D["T"] * SR)]; sf.write(f"{W}/m/_m.wav", m, SR)
sf.write(f"{W}/m/_sp.wav", sp, SR); print("music-only / speech rms", 20 * np.log10(np.sqrt((mu ** 2).mean())), 20 * np.log10(np.sqrt((sp ** 2).mean())))
G = -14.5 - lufs(m)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{W}/m/_m.wav", "-af", f"volume={G}dB,alimiter=limit=0.84:level=false", "-ac", "2", "-ar", "48000", out], check=True); print("gain", round(G, 1))
