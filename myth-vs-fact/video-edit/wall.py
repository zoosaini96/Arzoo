"""Hangs the framed bird painting on the wall behind the presenter.
usage: wall.py WORK CLIP   -> WORK/m/CLIP.w.bgr      wall.py WORK CLIP frame OUT.png -> one still"""
import sys, os, numpy as np, cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
W, clip = sys.argv[1:3]; cv2.setNumThreads(1); H = os.path.dirname(os.path.abspath(__file__))
F = np.memmap(f"{W}/m/{clip}.r.bgr", np.uint8, "r").reshape(-1, 1920, 1080, 3)
SG = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=f"{W}/skin/selfie_multiclass_256x256.tflite"), output_confidence_masks=True))
G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
Y0, Y1 = 60, 1140                                   # part of the frame that changes
X, Y, PW = map(int, os.environ.get("POS", "478,225,600").split(","))   # left, top, width; the camera is on a tripod, so it stays put
p = cv2.imread(f"{H}/art/birds.png"); b = 9; PH = round((PW - 2 * b) * p.shape[0] / p.shape[1]) + 2 * b
fr = np.zeros((PH, PW, 3), np.float32); fr[:] = (78, 128, 168); fr[:3] *= 1.35; fr[:, :2] *= 1.2; fr[-3:] *= .6; fr[:, -3:] *= .7; fr[b-2:-b+2, b-2:-b+2] = (40, 62, 84)   # thin gold frame
fr[b:-b, b:-b] = cv2.resize(p, (PW - 2 * b, PH - 2 * b), interpolation=cv2.INTER_AREA)
fr[b:b + 9, b:-b] *= np.linspace(.72, 1, 9)[:, None, None]; fr[b:-b, b:b + 6] *= np.linspace(.8, 1, 6)[None, :, None]   # shade the frame casts on the canvas
C = np.zeros((1920, 1400, 3), np.float32); A = np.zeros((1920, 1400), np.float32); Q = A.copy()
C[Y:Y + PH, X:X + PW] = fr; A[Y:Y + PH, X:X + PW] = 1; Q[Y + 10:Y + PH + 16, X + 8:X + PW + 14] = 1
art = G(C, .9)[:, :1080]; am = G(A, .9)[:, :1080]; sh = (G(Q, 6) * .22 + G(Q, 20) * .2)[:, :1080]
def hang(im):
    c = np.ascontiguousarray(cv2.cvtColor(im[60:1140], cv2.COLOR_BGR2RGB)); m = SG.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=c)).confidence_masks
    bg = np.squeeze(m[0].numpy_view()); bg = cv2.resize(bg, (1080, 1080)) if bg.shape != (1080, 1080) else bg
    s = slice(Y0, Y1); f = im[s].astype(np.float32); person = np.clip((1 - bg[Y0 - 60:Y1 - 60] - .3) / .4, 0, 1)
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
if len(sys.argv) > 3: cv2.imwrite(sys.argv[4], hang(np.array(F[int(sys.argv[3])]))[150:1000]); sys.exit()
a, b = map(int, os.environ.get("PART", "0/1").split("/")); n = len(F)
with open(f"{W}/m/{clip}.w{a}", "wb") as o:
    for i in range(n * a // b, n * (a + 1) // b): o.write(hang(np.array(F[i])).tobytes())
