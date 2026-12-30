"""Shorten a silent gap. usage: unpause.py IN_PREFIX OUT_PREFIX CUT_START CUT_END (seconds, inside the silence)"""
import sys, json, numpy as np, soundfile as sf
src, out, c0, c1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
a, sr = sf.read(src + ".wav"); d = json.load(open(src + ".json"))
i, j, f = int(c0 * sr), int(c1 * sr), int(.012 * sr); r = np.linspace(0, 1, f)
print("peak in removed part", round(float(abs(a[i:j]).max()), 4))
o = np.concatenate([a[:i], a[i:i + f] * (1 - r) + a[j:j + f] * r, a[j + f:]]); sf.write(out + ".wav", o, sr)
m = lambda t: t if t <= c0 else max(c0, t - (c1 - c0))
json.dump({"dur": len(o) / sr, "ph": [[p, m(x), m(y)] for p, x, y in d["ph"]]}, open(out + ".json", "w"), ensure_ascii=False)
