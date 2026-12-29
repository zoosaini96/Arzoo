"""Turn phoneme timings into per-frame character poses.
usage: animate.py PREFIX.json OUT.json LEAD TAIL green|full CAPTIONS EMPH_WORD_INDEX,...
CAPTIONS: chunks split by |, each "wordcount:text", *text* highlighted"""
import sys, json, math, random
src, out, lead, tail, mode, caps, emph = sys.argv[1:8]
D = json.load(open(src)); lead, tail = float(lead), float(tail); FPS = 30
P = [(p, a + lead, b + lead) for p, a, b in D["ph"]]
T = lead + D["dur"] + tail; end = lead + D["dur"]
# phoneme -> width, open, tongue, lip-to-teeth
V = {}
def v(s, *x):
    for c in s: V[c] = x
v("mbp", .95, 0, 0, 0); v("fv", .92, .17, 0, 1); v("uʊw", .52, .34, .1, 0); v("oɔO", .66, .62, .1, 0)
v("ɑaæWI", .98, .98, .2, 0); v("ɛeʌɐəɜA", 1.0, .55, .3, 0); v("ɚɹr", .72, .36, .2, 0); v("iɪjᵻ", 1.12, .34, .3, 0)
v("tdnszɾ", 1.02, .22, .6, 0); v("lθð", 1.0, .32, 1, 0); v("ʃʒʧʤ", .66, .32, .1, 0); v("kɡŋhg", .98, .34, .1, 0)
REST = (1.06, 0, 0, 0)
words, cur, keys = [], [], [(0, REST), (lead - .1, REST)]
stress = []; pend = False
for p, a, b in P:
    if p == " " : words.append(cur); cur = []; continue
    if p in "ˈˌ": pend = p == "ˈ"; continue
    if p in "ː": continue
    if p in ",.!?;:": keys.append(((a + b) / 2, REST)); continue
    if p in V:
        cur.append((a, b)); m = V[p]
        if p in "mbp": keys += [(a + .2 * (b - a), m), (b - .15 * (b - a), m)]
        else: keys.append(((a + b) / 2, m))
        if pend and p in "uʊoɔOɑaæWIɛeʌɐəɜAɚiɪ": stress.append((a + b) / 2); pend = False
words.append(cur); words = [w for w in words if w]
keys += [(end + .06, REST), (T + 9, REST)]; keys.sort(key=lambda k: k[0])
W = [(w[0][0], w[-1][1]) for w in words]
def sm(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def back(x): x = min(max(x, 0), 1); return 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2
def mouth(t):
    t += .035   # lips move slightly ahead of sound
    for (a, m), (b, n) in zip(keys, keys[1:]):
        if a <= t < b:
            k = sm((t - a) / (b - a)); return [x + (y - x) * k for x, y in zip(m, n)]
    return list(REST)
def bump(t, c, up=.12, dn=.3): return sm((t - c + up) / up) if t < c else sm(1 - (t - c) / dn)
def env(t, a, b, i=.25, o=.3): return min(sm((t - a) / i), sm((b - t) / o))
E = [int(x) for x in emph.split(",")]
e0, e1 = W[E[0]][0], W[E[-1]][1]
random.seed(4); blinks = []; x = .25
while x < T: blinks.append(x); x += random.uniform(2.2, 3.9)
blinks = [b for b in blinks if not (e0 - .1 < b < e1)] + [end + .18]
C, i = [], 0
for c in caps.split("|"):
    n, txt = c.split(":", 1); n = int(n)
    C.append((W[i][0] - .04, [[s, k % 2] for k, s in enumerate(txt.split("*")) if s.strip()])); i += n
assert i == len(W), (i, len(W))
F = []
for f in range(round(T * FPS)):
    t = f / FPS; m = mouth(t); talk = env(t, lead - .2, end + .1, .25, .35); post = sm((t - end - .1) / .35)
    st = max([bump(t, s) for s in stress] + [0]); em = env(t, e0 - .15, e1 + .1)
    bl = max([max(0, 1 - abs(t - b) / .085) for b in blinks] + [0])
    # listening: small slow nods
    ls = sum(bump(t, end + 2.2 + k * 3.7 + j * .42, .2, .22) * (1 - .35 * j) for k in range(9) for j in range(2))
    up = env(t, e0 - .3, e1 + .5, .36, .45); q = env(t, end - .75, end + 1.7, .45, .55); th = 2 * math.pi
    cap = None; pop = 1
    for c0, cc in C:
        if t >= c0: cap = cc; pop = .8 + .2 * back((t - c0) / .22)
    F.append(dict(green=mode == "green", bob=4 * math.sin(th * t / 3.3) + 7 * st * talk, breath=.004 * math.sin(th * t / 3.3),
        yaw=.45 * math.sin(th * t / 2.6) * talk + .15 * math.sin(th * t / 5.1) - .35 * em + .3 * post,
        nod=.9 * st * talk + 1.1 * ls * post - .3 * em, roll=1.6 * math.sin(th * t / 3.7) * (.4 + .6 * talk) - 2.5 * em + 4 * q,
        eye=(1 + .12 * em + .06 * q) * (1 - bl), gx=.25 * math.sin(th * t / 4.3) * post, gy=0,
        brow=.25 * talk + .5 * st * talk + .55 * em + .7 * q, browL=.8 * post * (.55 + .45 * math.sin(th * t / 6)), frown=-.25 * q,
        mw=m[0], mo=m[1] * (1 + .15 * st), tongue=m[2], fv=m[3], smile=.35 + .35 * post + (.35 if t < lead else 0) * (1 - sm((t - lead + .25) / .25)),
        la=up, ra=q, wag=5 * st * up, cap=cap, pop=pop))
json.dump(F, open(out, "w")); print(len(F), "frames", round(T, 2), "s; words", [(round(a, 2), round(b, 2)) for a, b in W])
