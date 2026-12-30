"""Hangs the two framed paintings on the wall either side of the presenter, and sets how large she is in the frame.
usage: wall.py WORK CLIP   -> WORK/m/CLIP.w.bgr      wall.py WORK CLIP frame OUT.png -> one still"""
import sys, os, numpy as np, cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
W, clip = sys.argv[1:3]; cv2.setNumThreads(1); H = os.path.dirname(os.path.abspath(__file__))
F = np.memmap(f"{W}/m/{clip}.r.bgr", np.uint8, "r").reshape(-1, 1920, 1080, 3)
SG = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=f"{W}/skin/selfie_multiclass_256x256.tflite"), output_confidence_masks=True))
G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
Z = .85                                              # her size in the frame (1 = as filmed); smaller = further away
DY = 228 if clip.endswith("4593") else 0            # the opening shot sits lower, so the heading has the wall above her
M = np.float32([[Z, 0, 540 * (1 - Z)], [0, Z, 450 - 560 * Z + DY]]); PAD = int(540 * (1 - Z)) + 1
Y0, Y1 = 0, 1140                                    # part of the frame that changes
C = np.zeros((1920, 1080, 3), np.float32); A = np.zeros((1920, 1080), np.float32); Q = A.copy()
def frame(name, X, Y, PW, PH):                      # the camera is on a tripod, so the paintings stay put
    p = cv2.imread(f"{H}/art/{name}"); b = 8; w, h = PW - 2 * b, PH - 2 * b; ph, pw = p.shape[:2]
    if pw / ph > w / h: c = round(ph * w / h); p = p[:, (pw - c) // 2:(pw - c) // 2 + c]
    else: c = round(pw * h / w); p = p[(ph - c) // 2:(ph - c) // 2 + c]
    fr = np.zeros((PH, PW, 3), np.float32); fr[:] = (78, 128, 168); fr[:3] *= 1.35; fr[:, :2] *= 1.2; fr[-3:] *= .6; fr[:, -3:] *= .7; fr[b-2:-b+2, b-2:-b+2] = (40, 62, 84)   # thin gold frame
    fr[b:-b, b:-b] = cv2.resize(p, (w, h), interpolation=cv2.INTER_AREA)
    fr[b:b + 7, b:-b] *= np.linspace(.72, 1, 7)[:, None, None]; fr[b:-b, b:b + 5] *= np.linspace(.8, 1, 5)[None, :, None]   # shade the frame casts on the canvas
    C[Y:Y + PH, X:X + PW] = fr; A[Y:Y + PH, X:X + PW] = 1; Q[Y + 8:Y + PH + 13, X + 6:X + PW + 11] = 1
frame("basket.png", 28, 214 + DY, 404, 435); frame("birds.png", 648, 214 + DY, 404, 435)   # close together, so both run in behind her head and hair
art = G(C, 1.1) * .94 + 9 * G(A, 1.1)[..., None]; am = G(A, .8); sh = G(Q, 5) * .22 + G(Q, 17) * .2
rng = np.random.default_rng(1)
RS = 300                                            # the stretch eases in over the outer RS pixels
d = np.abs(np.arange(1080, dtype=np.float32) - 539.5); u = np.clip((d - (540 - RS)) / RS, 0, 1); lim = (540 - RS) / Z
sx = np.where(d < 540 - RS, d / Z, lim + RS / Z * u - (540 / Z - 539.5) * u ** 2)                             # reaches the filmed edge exactly at the frame edge
WX = np.tile((540 + np.sign(np.arange(1080) - 539.5) * sx).astype(np.float32), (1920, 1)); WY = np.tile(((np.arange(1920, dtype=np.float32) - 450 - DY) / Z + 560)[:, None], (1, 1080))
MX = np.tile(((np.arange(1080, dtype=np.float32) - 540 * (1 - Z)) / Z), (1920, 1))
def touch(i):                                       # rows where a hand leaves the filmed picture, left and right
    e = [cv2.GaussianBlur(np.array(F[i][:, x:x + 4]).mean(1).astype(np.float32)[:, None], (1, 0), .1, sigmaY=4).reshape(1920, 3) for x in (0, 1076)]
    return [((c[:, 2] - c[:, 0] > 28) & (np.arange(1920) > 700) & (np.arange(1920) < 1600)).astype(np.float32) for c in e]
T = [touch(i) if clip[:4] in ("35a8", "5646", "6869") else None for i in range(len(F))]; EASE = 9
def place(im, i):                                   # moves the camera back; the plain wall is continued to the frame edges
    mx = MX; keep = [None, None]
    for side in (0, 1):
        w = np.zeros(1920, np.float32)
        for j in range(max(0, i - EASE + 1), min(len(F), i + EASE)):
            if T[j] is not None and T[j][side].sum() > 5: k = 1 - abs(i - j) / EASE; w = np.maximum(w, T[j][side] * k * k * (3 - 2 * k))
        if w.max() == 0: continue
        w = np.interp((np.arange(1920) - 450) / Z + 560, np.arange(1920), w).astype(np.float32)      # to frame rows
        w = np.clip(cv2.GaussianBlur(cv2.dilate(w[:, None], np.ones((221, 1))), (1, 0), .1, sigmaY=34), 0, 1); keep[side] = w
        half = slice(0, 540) if side == 0 else slice(540, 1080); mx = mx.copy(); mx[:, half] += w * (WX - MX)[:, half]
    if mx is MX: o = cv2.warpAffine(im, M, (1080, 1920), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    else: o = cv2.remap(im, mx, WY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    for side, (sl, e) in enumerate(((slice(0, PAD + 1), PAD + 1), (slice(1079 - PAD, 1080), 1078 - PAD))):
        col = cv2.GaussianBlur(o[:, e:e + 1], (1, 31), .1, sigmaY=6).reshape(1920, 1, 3) + rng.normal(0, .8, (1920, sl.stop - sl.start, 1))
        k = 0 if keep[side] is None else np.clip(keep[side] * 12, 0, 1)[..., None]; o[:, sl] = col * (1 - k) + o[:, sl] * k
    return np.clip(o, 0, 255).astype(np.uint8), mx
def hang(i):
    im = np.array(F[i])
    c = np.ascontiguousarray(cv2.cvtColor(im[60:1140], cv2.COLOR_BGR2RGB)); m = SG.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=c)).confidence_masks
    bg = np.squeeze(m[0].numpy_view()); bg = cv2.resize(bg, (1080, 1080)) if bg.shape != (1080, 1080) else bg
    full = np.ones((1920, 1080), np.float32); full[60:1140] = bg; full[1140:] = bg[-1]
    im, mx = place(im, i); bg = cv2.remap(full, mx, WY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    s = slice(Y0, Y1); f = im[s].astype(np.float32); person = np.clip((1 - bg[s] - .3) / .4, 0, 1)
    lum = cv2.cvtColor(im[s], cv2.COLOR_BGR2GRAY).astype(np.float32); near = np.clip(G((person > .3).astype(np.float32), 22) * 3.5, 0, 1)
    # clean wall, filled in behind the presenter from wall pixels only, so no sweater or hair colour leaks into the painting's light
    clear = cv2.resize(1 - cv2.dilate((person > .05).astype(np.float32), np.ones((25, 25))), None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA); clear = (clear > .95).astype(np.float32)
    q = cv2.resize(f, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA); num = 0; den = 0
    for sg, wt in ((3, 1), (12, .02), (50, .0004)): num = num + wt * G(q * clear[..., None], sg); den = den + wt * G(clear, sg)
    wall = cv2.resize(num / (den[..., None] + 1e-9), (1080, Y1 - Y0), interpolation=cv2.INTER_CUBIC); wl = wall.mean(2)
    hair = np.clip((wl * .93 - lum) / (wl * .62), 0, 1) * near                      # loose strands stay in front of the painting
    core = cv2.erode(person, np.ones((3, 3))); red = np.clip((f[..., 2] - f[..., 1] - 28) / 90, 0, 1) * near
    front = np.maximum(np.maximum(G(core, 1.3), hair), red)[..., None]; light = np.clip(wall / REF, .45, 1.08)
    new = wall * (1 - (sh[s] * (1 - am[s]))[..., None]); new = new * (1 - am[s][..., None]) + art[s] * light * am[s][..., None]
    o = f + (1 - front) * (new - wall)                                              # swaps the wall's share of each edge pixel, so no pale fringe
    im = im.copy(); im[s] = np.clip(o, 0, 255).astype(np.uint8); return im
REF = np.float32([222, 228, 232])
if len(sys.argv) > 3: cv2.imwrite(sys.argv[4], hang(int(sys.argv[3]))); sys.exit()
a, b = map(int, os.environ.get("PART", "0/1").split("/")); n = len(F)
with open(f"{W}/m/{clip}.w{a}", "wb") as o:
    for i in range(n * a // b, n * (a + 1) // b): o.write(hang(i).tobytes())
