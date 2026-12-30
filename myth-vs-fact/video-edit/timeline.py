"""Builds timeline.json. All times in seconds. NAME/PHONE for the video live here."""
import json, sys
W = sys.argv[1]  # work folder with tts/*.json
NAME, ROLE, PHONE = "Arju Saini", "Mortgage Advisor", "587-966-4725"
# clip, in, out, verdict, verdict time, hook audio, hook words, answer caption chunks [[word,time],...]
c = lambda s: [[(w.split("@")[0].replace("_", " "), float(w.split("@")[1])) for w in ch.split()] for ch in s.split("|")]
Q = [
 dict(clip="d43c0521-IMG_8946", a=.58, b=5.42, v="MYTH", vt=1.05, au="self-employed-mortgage", ph="g_self", text="Self-employed people *cannot* get a mortgage!",
  cap=c("It's@.68 a@.95 MYTH!@1.05|Self-employed@1.66 individuals@2.46|can@3.04 qualify@3.26 too@3.76|with@4.06 the_right@4.24 documentation.@4.6"), g="docs", g0=3.75),
 dict(clip="2a0d48e0-IMG_8947", a=.72, b=5.64, v="MYTH", vt=1.12, au="20-percent-down", ph="g1", text="You need a *20% down payment* to buy a house!",
  cap=c("It's@.84 a@1.05 MYTH!@1.12|Eligible@1.62 buyers@2.06|can@2.56 purchase@2.7 a_home@3.2|with@3.6 as_little_as@3.84|5%@4.6 down.@5.4"), g="five", g0=3.7),
 dict(clip="35a83c9e-IMG_8948", a=0, b=5.71, v="MYTH", vt=.88, au="own-bank-mortgage", ph="g_bank", text="You can only get a mortgage from *your own bank!*",
  cap=c("It's@.05 totally@.38 a@.72 MYTH!@.88|You@1.34 can@1.5 explore@1.68|different@2.14 mortgage@2.4 options@2.94|from@3.34 different@3.58 lenders@3.9|through@4.46 a@4.7 mortgage@4.8 broker.@5.26"), g="lenders", g0=2.1),
 dict(clip="1861d167-IMG_8950", a=.52, b=5.42, v="FACT", vt=1.12, au="car-loan-mortgage", ph="g_carjoin", text="Your *car loan payment* can affect how much mortgage you qualify for!",
  cap=c("It's@.65 a@.9 FACT!@1.12|It's@1.6 your@1.82 debt@2.06 obligation@2.46|and@3.1 it@3.28 can@3.44 reduce@3.66|your@4.0 mortgage@4.16 affordability.@4.7"), g="afford", g0=3.2),
 dict(clip="5646af0c-IMG_8951", a=.5, b=1.95, v="FACT", vt=1.1, au="part-time-mortgage", ph="g_partjoin", text="You can get a mortgage even if you are working *part-time!*",
  cap=c("It's@.6 a@.85 FACT!@1.1"), hold=.35, tail=1.5),
 dict(clip="68697a0f-IMG_8951", a=.62, b=2.0, v="FACT", vt=1.2, au="property-taxes-expenses", ph="g_taxjoin", text="*Property taxes, heating costs, condo fees* and other expenses can affect your qualification and budget!",
  cap=c("It's@.75 a@.97 FACT!@1.2"), hold=.6, tail=1.55),
]
for n, q in enumerate(Q): q["pid"] = n
Q = [Q[n] for n in (0, 3, 1, 4, 2, 5)]  # myth, fact, myth, fact, myth, fact
t = 0; V = []; A = []   # V: camera clips; questions 2-6 and the contact page are full graphics pages
for i, q in enumerate(Q):
    d = json.load(open(f"{W}/tts/{q['ph']}.json")); ad = .12 if i else .4; hl = ad + .15 + d["dur"] + (.35 if i else .6)   # the opening holds a little longer for its fade-out
    wt, cur = [], None
    for p, x, y in d["ph"]:
        if p == " ": cur = None
        elif cur is None and p not in ",.!?": wt.append(x + ad + .15); cur = 1
    words = q["text"].split(); 
    if "20%" in q["text"]: wt.pop(4)            # "twenty percent" is one written word
    if q["ph"] == "g_taxjoin" or len(wt) != len(words): print(i, len(wt), len(words))
    assert len(wt) == len(words), (q["ph"], len(wt), words)
    q.update(i=i, h0=t, h1=t + hl, wt=[t + x for x in wt]); A.append([f"hook:{q['au']}", t + ad, hl])
    if not i: V.append(dict(k="open", i=0, t0=0, t1=hl, clip="984dad9d-IMG_4593", a=.8, end=.8 + hl, sp=1))   # she is on screen for the first question
    t += hl
    o = t - q["a"]; q["a0"] = t; q["V"] = q["vt"] + o; L = q["b"] - q["a"]; A.append([f"ans:{q['clip']}", t, L, q["a"]])
    q["cap"] = [[[w, x + o] for w, x in ch] for ch in q["cap"]]
    for k in ("g0",):
        if k in q: q[k] += o
    L += q.get("hold", 0)   # short answers linger a moment so the line can land in its box
    V.append(dict(k="ans", i=i, tail=q.get("tail"), end=q["b"], t0=t, t1=t + L, clip=q["clip"], a=q["a"], sp=1)); t += L; q["a1"] = t
    q["end"] = t
END = t; T = t + 5.6
json.dump(dict(T=T, END=END, Q=Q, V=V, A=A, name=NAME, role=ROLE, phone=PHONE), open(f"{W}/m/timeline.json", "w"), ensure_ascii=False)
print("total", round(T, 2), [round(q["h0"], 2) for q in Q], round(END, 2))
