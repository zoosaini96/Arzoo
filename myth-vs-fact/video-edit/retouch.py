"""Natural skin retouch: smooths, evens the tone and gently brightens skin only.
usage: retouch.py WORK CLIP            -> WORK/m/CLIP.r.bgr
       retouch.py WORK CLIP f1,f2 OUT  -> before/after stills"""
import os, sys, numpy as np, cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
W, clip = sys.argv[1:3]; cv2.setNumThreads(1)
F = np.memmap(f"{W}/m/{clip}.bgr", np.uint8, "r").reshape(-1, 1920, 1080, 3)
FL = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=f"{W}/skin/face_landmarker.task")))
SG = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=f"{W}/skin/selfie_multiclass_256x256.tflite"), output_confidence_masks=True))
C = vision.FaceLandmarksConnections
ids = lambda g: np.array(sorted({i for c in g for i in (c.start, c.end)}))
KEEP = [(ids(C.FACE_LANDMARKS_LEFT_EYE), 13), (ids(C.FACE_LANDMARKS_RIGHT_EYE), 13), (ids(C.FACE_LANDMARKS_LEFT_EYEBROW), 9), (ids(C.FACE_LANDMARKS_RIGHT_EYEBROW), 9), (ids(C.FACE_LANDMARKS_LIPS), 7)]
OVAL = ids(C.FACE_LANDMARKS_FACE_OVAL)
G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
def mg(x, m, s, k=8):   # blur that only averages skin (done small, for speed)
    h, w = m.shape; a = cv2.resize(m, (w // k, h // k), interpolation=cv2.INTER_AREA); b = cv2.resize(x * m[..., None], (w // k, h // k), interpolation=cv2.INTER_AREA)
    return cv2.resize(G(b, s / k) / (G(a, s / k)[..., None] + 1e-3), (w, h), interpolation=cv2.INTER_CUBIC)
prev = None
def masks(im):
    global prev
    rgb = cv2.cvtColor(im, cv2.COLOR_BGR2RGB); L = FL.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)).face_landmarks
    pt = np.array([[p.x * 1080, p.y * 1920] for p in L[0]], np.float32) if L else prev; prev = pt
    x0, y0, s = 0, 150, 1080                                    # face and neck, then hands: two square looks give a finer mask
    sk = np.zeros((1920, 1080), np.float32); fc = sk.copy()
    for y in (120, 840):
        c = np.ascontiguousarray(rgb[y:y + 1080]); m = SG.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=c)).confidence_masks
        g = lambda i: np.squeeze(m[i].numpy_view()); r = lambda a: cv2.resize(a, (1080, 1080), interpolation=cv2.INTER_CUBIC) if a.shape != (1080, 1080) else a
        sk[y:y + 1080] = np.maximum(sk[y:y + 1080], r(g(2)) + r(g(3))); fc[y:y + 1080] = np.maximum(fc[y:y + 1080], r(g(3)))
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); red = ((hsv[..., 1] > 185) | (hsv[..., 2] < 45)).astype(np.float32)   # never the sweater or hair
    sk = np.clip((sk - .35) / .4, 0, 1) * (1 - G(red, 2)); keep = np.zeros_like(sk)
    for i, d in KEEP:
        k = np.zeros(sk.shape, np.uint8); cv2.fillConvexPoly(k, cv2.convexHull(pt[i]).astype(np.int32), 255); keep = np.maximum(keep, cv2.dilate(k, cv2.getStructuringElement(2, (2 * d + 1, 2 * d + 1))) / 255.)
    ov = np.zeros(sk.shape, np.uint8); cv2.fillConvexPoly(ov, cv2.convexHull(pt[OVAL]).astype(np.int32), 255)
    return G(sk, 5), G(keep.astype(np.float32), 5), G(ov.astype(np.float32) / 255, 14)
SM, EVEN, LIFT = .9, .34, 1.2
def tone(im):
    sk, keep, ov = masks(im); return np.median(cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2Lab)[sk * (1 - keep) * ov > .5], 0)
pick = lambda V: [np.array(V[i]) for i in np.linspace(3, len(V) - 4, 6).astype(int)]
grade = lambda im: im
if clip.endswith("4593"):   # opening clip, filmed in different light: match the wall, then the skin, to the first answer clip
    R0, R1 = (np.memmap(f"{W}/m/d43c0521-IMG_8946.{e}", np.uint8, "r").reshape(-1, 1920, 1080, 3) for e in ("bgr", "r.bgr"))
    def parts(V):                                 # typical colours of hair, skin, sweater and wall, dark to light
        out = []
        for im in pick(V):
            c = np.ascontiguousarray(cv2.cvtColor(im[120:1200], cv2.COLOR_BGR2RGB)); m = SG.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=c)).confidence_masks
            g = [cv2.resize(np.squeeze(a.numpy_view()), (270, 270)) for a in m]; x = cv2.resize(im[120:1200], (270, 270), interpolation=cv2.INTER_AREA).astype(np.float64) / 255; r = []
            for a in (g[1], g[2] + g[3], g[4], g[0]):
                p = x[a > .93];
                p = p[np.argsort(p.sum(1))]; r += [np.median(p[int(len(p) * lo):int(len(p) * hi)], 0) for lo, hi in ((.08, .3), (.4, .6), (.7, .92))]
            out.append(r)
        return np.mean(out, 0)
    LAB = lambda x: cv2.cvtColor(np.clip(x, 0, 1).astype(np.float32), cv2.COLOR_BGR2Lab)
    patch = lambda V: np.mean([LAB(np.median(im[y:y + 80, x:x + 80].reshape(-1, 3), 0)[None, None] / 255)[0, 0] for im in pick(V) for y, x in ((100, 60), (100, 500), (100, 940), (60, 300))], 0)   # bare wall above her
    vest = lambda im: (lambda l: np.median(l[(np.hypot(l[..., 1], l[..., 2]) > 48)], 0))(LAB(im[850:1300, 250:850].astype(np.float32) / 255))
    a, b = parts(F), parts(R0); wab = patch(R0)[1:]; lb = LAB(b[None]); lb[0, 9:, 1:] = wab; b = cv2.cvtColor(lb, cv2.COLOR_Lab2BGR)[0].astype(float)
    wt = np.repeat([1.5, .5, 1.6, 2.5], 3)[:, None]; a1 = np.c_[a, np.ones(12)]; I = np.r_[np.eye(3), np.zeros((1, 3))]
    T = I + np.linalg.solve((a1 * wt).T @ (a1 * wt) + np.diag([.02, .02, .02, .002]), (a1 * wt).T @ ((b - a) * wt))   # one smooth colour change for the whole picture
    print("fit error", np.abs(a1 @ T - b).max().round(3)); T = T.T.astype(np.float32)
    VR = np.mean([vest(x) for x in pick(R0)], 0); VF = np.mean([vest(np.clip(cv2.transform(x.astype(np.float32) / 255, T), 0, 1) * 255) for x in pick(F)], 0); dv = (VR - VF).astype(np.float32); print("wall", wab.round(1), "sweater", VR.round(1), "from", VF.round(1))
    def grade(im):                                # then the leftovers: plain wall (almost no colour) and red sweater (very strong colour)
        l = LAB(cv2.transform(im.astype(np.float32) / 255, T)); ch = np.hypot(l[..., 1], l[..., 2])
        w = np.clip((17 - ch) / 6, 0, 1) * np.clip((l[..., 0] - 45) / 20, 0, 1); s = np.clip((ch - 48) / 12, 0, 1)
        l[..., 1:] += .9 * w[..., None] * (wab.astype(np.float32) - l[..., 1:]); l += s[..., None] * dv; l[..., 0] += s * .3 * (VR[0] - l[..., 0])
        return (np.clip(cv2.cvtColor(l, cv2.COLOR_Lab2BGR), 0, 1) * 255 + .5).astype(np.uint8)
    EVEN = .6
MED = np.mean([tone(grade(x)) for x in pick(F)], 0)  # one target per clip, so nothing flickers
SHIFT = np.zeros(3, np.float32)
if clip.endswith("4593"): goal = np.mean([tone(x) for x in pick(R1)], 0); print("skin", MED, "goal", goal); SHIFT = (goal - MED - [1.8, 0, -.8]).astype(np.float32)
def retouch(im):
    im = grade(im); sk, keep, ov = masks(im); f = im.astype(np.float32) / 255; lab = cv2.cvtColor(f, cv2.COLOR_BGR2Lab)
    m = sk * (1 - keep); med = MED
    # 1 smooth: split into detail sizes; keep fine texture, fade blotches and marks, leave real features (large differences) alone
    b0 = G(lab, 1.3); b1 = mg(lab, m, 6, 2); b2 = mg(lab, m, 20, 4)
    soft = lambda d, lim: d * (1 - SM * np.exp(-((np.abs(d[..., :1]) / lim) ** 2)))
    new = b2 + soft(b1 - b2, 5) + soft(b0 - b1, 6) + .6 * (lab - b0); o = lab + (new - lab) * m[..., None]
    # 2 even: pull uneven patches towards the overall skin tone; colour also on the neck and hands so everything matches
    big = mg(lab, m, 70); fw = (m * ov)[..., None]; aw = m[..., None]
    o[..., :1] += fw * EVEN * (med - big)[..., :1]; o[..., 1:] += aw * .55 * (med - big)[..., 1:]
    d = np.clip((big - b2)[..., :1], -5, 6); o[..., :1] += fw * .45 * d
    # 3 brighten softly, less where it is already bright so there is no shine
    s = np.clip(sk, 0, 1); lift = LIFT * np.clip((92 - o[..., 0]) / 30, 0, 1) * np.clip(o[..., 0] / 35, 0, 1); o[..., 0] += lift * s * (1 - .75 * keep)
    o += SHIFT * (sk * (1 - .6 * keep))[..., None]; o[..., 2] -= .2 * m; o[..., 0] = np.clip(o[..., 0], 0, 100)
    return (np.clip(cv2.cvtColor(o, cv2.COLOR_Lab2BGR), 0, 1) * 255 + .5).astype(np.uint8)
if len(sys.argv) > 3:
    cv2.imwrite(sys.argv[4], np.hstack([x[250:1100, 250:850] for i in sys.argv[3].split(",") for x in (np.array(F[int(i)]), retouch(np.array(F[int(i)])))]))
else:
    a, b = map(int, os.environ.get("PART", "0/1").split("/")); n = len(F)
    with open(f"{W}/m/{clip}.r{a}", "wb") as o:
        for i in range(n * a // b, n * (a + 1) // b): o.write(retouch(np.array(F[i])).tobytes())
