"""Cuts the camera clips and lays the overlay on top.  usage: compose.py WORK OUT.mp4 [times for stills]"""
import sys, json, subprocess, numpy as np, cv2, os
W, out = sys.argv[1:3]; D = json.load(open(f"{W}/m/timeline.json")); FPS = 30
stills = [round(float(x) * 30) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
frames = {}; CUT = D["V"][0]["t1"]
def clip(n):
    if n not in frames:
        if len(frames) > 1: frames.pop(next(iter(frames)))
        r = np.fromfile(f"{W}/m/{n}.w.bgr", np.uint8); frames[n] = r.reshape(-1, 1920, 1080, 3)
    return frames[n]
def aroll(t):
    v = [v for v in D["V"] if t >= v["t0"] - 1e-6][-1]; F = clip(v["clip"]); x = (t - v["t0"]) / (v["t1"] - v["t0"])
    s = v["a"] + (t - v["t0"]) * v["sp"]
    if v.get("tail") and s > v["tail"]:   # slow motion after the last word
        s = v["tail"] + (s - v["tail"]) * (v["end"] - v["tail"]) / (v["a"] + v["t1"] - v["t0"] - v["tail"])
        p = min(len(F) - 1.001, s * FPS); j = int(p); im = cv2.addWeighted(np.array(F[j]), 1 - p + j, np.array(F[j + 1]), p - j, 0)
    else: im = F[min(len(F) - 1, max(0, round(s * FPS)))]
    return im
FLIP = .36
def flip(im, t):   # the opening shot turns over like a card, with the first answer on the other side
    p = (t - CUT) / FLIP + .5
    if not 0 < p < 1: return im
    out = np.zeros(im.shape, np.float32)
    for k in range(5):                                # five moments per frame give natural motion blur
        q = min(1, max(0, p + (k - 2) * .2 / (FPS * FLIP) * .6)); q = min(q, .499) if t < CUT else max(q, .501)
        a = np.pi * q * q * (3 - 2 * q); a = a if t < CUT else a - np.pi; z = 1 - .1 * np.sin(np.pi * q)
        c = np.float32([[-540, -960], [540, -960], [540, 960], [-540, 960]]); d = 2600 / (2600 + c[:, 0] * np.sin(a))
        to = np.stack([540 + c[:, 0] * np.cos(a) * d * z, 960 + c[:, 1] * d * z], 1).astype(np.float32)
        out += cv2.warpPerspective(im, cv2.getPerspectiveTransform(c + np.float32([540, 960]), to), (1080, 1920), flags=cv2.INTER_LINEAR, borderValue=(69, 37, 11))
    return (out / 5 + .5).astype(np.uint8)
def frame(f):
    o = cv2.imread(f"{W}/m/ov/{f:05d}.png", cv2.IMREAD_UNCHANGED)
    if o.shape[2] == 3: return o  # fully opaque graphics are saved without transparency
    im = aroll(f / FPS); a = o[..., 3:].astype(np.uint16)
    r = ((o[..., :3] * a + im * (255 - a) + 127) // 255).astype(np.uint8)
    return flip(r, f / FPS)
if stills:
    cv2.imwrite(out, np.hstack([cv2.resize(frame(f), (432, 768), interpolation=cv2.INTER_AREA) for f in stills])); sys.exit()
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out], stdin=subprocess.PIPE)
n = round(D["T"] * FPS); k, K = map(int, os.environ.get("PART", "0/1").split("/"))  # PART=0/4 renders the first quarter
for f in range(n * k // K, n * (k + 1) // K): p.stdin.write(frame(f).tobytes())
p.stdin.close(); sys.exit(p.wait())
