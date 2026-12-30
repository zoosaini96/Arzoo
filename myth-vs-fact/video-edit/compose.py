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
def fade(t):    # opening shot fades out completely, then the first answer fades in
    s = lambda x: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, x)))
    return 1 - s((t - CUT + .46) / .43) if t < CUT else s((t - CUT + .03) / .43)
def frame(f):
    o = cv2.imread(f"{W}/m/ov/{f:05d}.png", cv2.IMREAD_UNCHANGED)
    if o.shape[2] == 3: return o  # fully opaque graphics are saved without transparency
    im = aroll(f / FPS); a = o[..., 3:].astype(np.uint16)
    r = ((o[..., :3] * a + im * (255 - a) + 127) // 255).astype(np.uint8); g = fade(f / FPS)
    return r if g >= 1 else (r * g + .5).astype(np.uint8)
if stills:
    cv2.imwrite(out, np.hstack([cv2.resize(frame(f), (432, 768), interpolation=cv2.INTER_AREA) for f in stills])); sys.exit()
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out], stdin=subprocess.PIPE)
n = round(D["T"] * FPS); k, K = map(int, os.environ.get("PART", "0/1").split("/"))  # PART=0/4 renders the first quarter
for f in range(n * k // K, n * (k + 1) // K): p.stdin.write(frame(f).tobytes())
p.stdin.close(); sys.exit(p.wait())
