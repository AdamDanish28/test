"""Hem tag shirts placed into the video-game style scenes (owner, 30 Dec 2026).
The scenes (out/cut/scene-*.png) are generated WITHOUT shirts; the shirts are the owner's own cut-outs, so designs and tags stay exact.
Run: python3 game.py  ->  out/cut/game-*.png"""
import numpy as np, cv2
from pathlib import Path
C = Path(__file__).parent / "out/cut"
W, H = 1080, 1350
rd = lambda n: cv2.imread(str(C / n), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255

def shirt(code, tint=(1, 1, 1), gain=1.0):
    """BGRA float, trimmed, with the softer, contrastier look of an old game texture."""
    s = rd(f"ka{code}-0.png" if isinstance(code, int) else code + ".png"); y, x = np.where(s[..., 3] > .5); s = s[y.min():y.max() + 1, x.min():x.max() + 1]
    c = np.clip((s[..., :3] - .5) * 1.08 + .5, 0, 1) * np.array(tint, np.float32)[None, None] * gain
    s[..., :3] = np.clip(c, 0, 1); return s

def mesh(s, fx, w, h, n=40):
    """Warp a shirt by a function (u,v in 0..1) -> page x,y. Returns premultiplied BGRA page layer."""
    out = np.zeros((H, W, 4), np.float32); sh, sw = s.shape[:2]
    k = max(1, sw / w / 1.3); s = cv2.GaussianBlur(s, (0, 0), k * .42) if k > 1.2 else s
    p = s.copy(); p[..., :3] *= p[..., 3:]
    g = [[fx(i / n, j / n) for i in range(n + 1)] for j in range(n + 1)]
    for j in range(n):
        for i in range(n):
            src = np.float32([[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]]) * [sw / n, sh / n]
            dst = np.float32([g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]])
            x0, y0 = np.floor(dst.min(0)).astype(int) - 1; x1, y1 = np.ceil(dst.max(0)).astype(int) + 2
            x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
            if x1 <= x0 or y1 <= y0: continue
            M = cv2.getPerspectiveTransform(np.float32(src), np.float32(dst - [x0, y0]))
            t = cv2.warpPerspective(p, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
            m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillConvexPoly(m, np.round((dst - [x0, y0]) * 16).astype(np.int32), 1, shift=4)
            r = out[y0:y1, x0:x1]; r[m > 0] = t[m > 0]
    return out

def put(bg, L, sh=(10, 12, 9, .35), clip=None):
    a = L[..., 3]
    if sh:
        dx, dy, b, o = sh
        d = cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H)), (0, 0), b) * o
        if clip is not None: d = d * clip
        bg *= (1 - d[..., None])
    bg *= 1 - a[..., None]; bg += L[..., :3]

def hang(bg, code, cx, y, w, sway=0., tint=(1, 1, 1), gain=1., sh=(10, 12, 9, .3), pegs=True, peg=(.62, .83, .93)):
    s = shirt(code, tint, gain); h = w * s.shape[0] / s.shape[1]
    f = lambda u, v: (cx + (u - .5) * w + sway * w * v * v + np.sin(v * 5 + u * 4) * w * .008 * v, y + v * h + np.sin(u * 6.3 + cx) * h * .012 * v)
    put(bg, mesh(s, f, w, h), sh)
    if pegs:
        for u in (.30, .70):
            x = int(cx + (u - .5) * w); yy = int(y + .012 * h)
            cv2.rectangle(bg, (x - 5, yy - 16), (x + 5, yy + 20), tuple(float(c) * .55 for c in peg), -1); cv2.rectangle(bg, (x - 4, yy - 15), (x + 2, yy + 18), peg, -1)
    return h

def save(bg, n): cv2.imwrite(str(C / n), (np.clip(bg, 0, 1) * 255).astype(np.uint8)); print(n)
def scene(i): return rd(f"scene-{i}.png")[..., :3].copy()

def kampung():
    bg = scene(1); warm = (.90, .98, 1.03)
    for y in range(680, 1110):  # the scene has a faint seam in the grass left of the sofa: ease the left side into the right
        a, b = bg[max(y - 14, 0):y + 14, 262:296].mean((0, 1)), bg[max(y - 14, 0):y + 14, 299:304].mean((0, 1))
        r = np.clip(b / a, .75, 1.3); k = np.clip((np.arange(236, 298) - 236) / 62., 0, 1)[:, None]; bg[y, 236:298] *= 1 + (r - 1) * k
    z = np.zeros((H, W), np.uint8); z[676:1112, 291:299] = 255; bg = cv2.inpaint((np.clip(bg, 0, 1) * 255).astype(np.uint8), z, 4, cv2.INPAINT_TELEA).astype(np.float32) / 255
    for code, cx, sw in ((1006, 372, .03), (1031, 632, -.02), (1041, 892, .025)): hang(bg, code, cx, 371, 252, sw, warm, 1.0)
    # On the sofa: upper part leans on the back cushion, lower part lies on the seat
    for code, cx, skew in ((1036, 575, -.02), (1016, 880, .03)):
        s = shirt(code, (.86, .95, 1.0), .97); w = 262
        def f(u, v, cx=cx, skew=skew):
            k = .60
            if v < k: y = 738 + v / k * 172; ww = w * (.97 + .03 * v)
            else: t = (v - k) / (1 - k); y = 910 + t * 92; ww = w * (1.0 + .12 * t)
            return cx + (u - .5) * ww + skew * w * v, y + np.sin(u * 7 + cx) * 2.5 * v
        L = mesh(s, f, w, 264)
        yy = np.arange(H)[:, None]; L[..., :3] *= (1 - .16 * np.exp(-((yy - 906) / 10.) ** 2))[..., None]
        put(bg, L, (5, 7, 6, .42))
    save(bg, "game-kampung.png")

def pasar():
    bg = scene(2); dusk = (1.0, .93, .97)
    for code, cx, sw in ((1008, 566, 0), (1016, 428, 0), (1041, 290, 0)): hang(bg, code, cx, 512, 236, sw, dusk, .93, (8, 6, 8, .55), pegs=False)
    for x in (290, 428, 566):  # hanger hooks over the rail
        cv2.ellipse(bg, (x, 508), (8, 10), 0, 150, 380, (.75, .75, .78), 3, cv2.LINE_AA); cv2.line(bg, (x, 517), (x, 530), (.6, .6, .63), 3, cv2.LINE_AA)
    for code, cx in ((1006, 268), (1031, 532), (1011, 796)): hang(bg, code, cx, 836, 180, 0, (.92, .95, 1.0), .95, (4, 7, 6, .4), pegs=False)
    save(bg, "game-pasar.png")

def abang():
    bg = scene(3); orig = bg.copy()
    for code, cx, sw in ((1008, 275, -.03), (1026, 533, 0), (1011, 792, .03)): hang(bg, code, cx, 512 - (cx - 275) * .012, 262, sw, (1, 1, 1), 1.02, (7, 12, 9, .34))
    save(bg, "game-abang.png")

def flat():
    bg = scene(4); orig = bg.copy(); warm = (.80, .93, 1.0)
    # He wears one: the real shirt over the plain blue tee; blue left at the edges takes the shirt's colour with the tee's own folds
    hsv = cv2.cvtColor((orig * 255).astype(np.uint8), cv2.COLOR_BGR2HSV); m = ((hsv[..., 0] > 88) & (hsv[..., 0] < 122) & (hsv[..., 1] > 45)).astype(np.uint8)
    box = np.zeros_like(m); box[330:705, 350:710] = 1; m = cv2.dilate(cv2.morphologyEx(m * box, cv2.MORPH_CLOSE, np.ones((9, 9))), np.ones((5, 5)))
    cv2.fillPoly(m, [np.int32([(486, 345), (462, 350), (424, 364), (404, 386), (392, 420), (440, 430), (470, 380)])], 1)
    s = shirt(1016, warm, .95); w, h, cx, y0 = 326, 352, 531, 337
    L = mesh(s, lambda u, v: (cx + (u - .5) * w, y0 + v * h * (1 + .20 * np.clip((abs(u - .5) - .29) / .12, 0, 1))), w, h)
    neck = np.zeros((H, W), np.float32); neck[320:392, 470:590] = 1; L *= (1 - neck * (1 - m))[..., None]
    L *= np.maximum(cv2.GaussianBlur(cv2.dilate(m, np.ones((7, 7))).astype(np.float32), (0, 0), 1.2), 0)[..., None]
    lum = orig.mean(2); fold = np.clip(lum / (cv2.GaussianBlur(lum * m, (0, 0), 24) / (cv2.GaussianBlur(m.astype(np.float32), (0, 0), 24) + 1e-3) + 1e-3), .6, 1.25)
    A = cv2.GaussianBlur(L, (0, 0), 7); ext = A[..., :3] / (A[..., 3:] + 1e-3) * fold[..., None]
    k = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .8)[..., None]; bg = bg * (1 - k) + ext * k
    L[..., :3] *= (1 + (fold - 1) * .7)[..., None]; put(bg, L, None)
    # One folded front in each bag, behind the plastic: the bag's own creases and shine go back on top
    for code, cx, y, w in ((1031, 352, 822, 164), (1006, 712, 822, 164)):
        s = shirt(code, warm, .92); hh = w * 1.28
        L = mesh(s, lambda u, v: (cx + (u - .5) * w * (1 + .06 * np.sin(np.pi * v)), y + v * hh + 7 * np.sin(np.pi * u)), w, hh); L *= .97
        put(bg, L, (2, 4, 5, .5))
    shine = np.clip(lum - cv2.GaussianBlur(lum, (0, 0), 9) - .035, 0, 1); z = np.zeros((H, W), np.float32)
    for cx in (352, 712): cv2.ellipse(z, (cx, 915), (92, 185), 0, 0, 360, 1, -1)
    film = cv2.GaussianBlur(z, (0, 0), 6); xx = np.arange(W)[None]
    glare = sum(np.exp(-((xx - c - 14 * np.sin(np.arange(H)[:, None] / 60)) / 5.) ** 2) for c in (292, 404, 654, 764)) * .20
    bg += ((shine * .55 + glare + .035) * film)[..., None]
    save(bg, "game-flat.png")

def lay(bg, code, q, k, tint, gain=1., sh=(5, 8, 6, .5)):
    """Lay a shirt over a seat: q = top L/R, fold L/R, bottom L/R; k = the share of the shirt above the fold."""
    q = np.float32(q); s = shirt(code, tint, gain)
    def f(u, v):
        a, b, t = (q[0:2], q[2:4], v / k) if v < k else (q[2:4], q[4:6], (v - k) / (1 - k))
        p = (a[0] * (1 - u) + a[1] * u) * (1 - t) + (b[0] * (1 - u) + b[1] * u) * t
        return p[0], p[1] + np.sin(u * 7 + q[0][0]) * 2 * v
    L = mesh(s, f, abs(q[1][0] - q[0][0]), 200)
    y = q[2][1] + (np.arange(W) - q[2][0]) / (q[3][0] - q[2][0]) * (q[3][1] - q[2][1])
    L[..., :3] *= (1 - .2 * np.exp(-((np.arange(H)[:, None] - y[None]) / 8.) ** 2))[..., None]
    put(bg, L, sh)

def yard(a=(1006, 1031, 1041, 1036, 1016, 1011), out="game-yard.png"):
    bg = scene(5); sun = (.86, .95, 1.0)
    for code, cx, y, sw in ((a[0], 372, 196, .03), (a[1], 640, 200, -.02), (a[2], 908, 194, .025)): hang(bg, code, cx, y, 272, sw, sun, 1.0)
    for code, q in ((a[3], [(590, 784), (765, 790), (562, 914), (735, 930), (515, 970), (692, 993)]),
                    (a[4], [(728, 794), (908, 800), (704, 930), (882, 948), (650, 992), (838, 1022)]),
                    (a[5], [(874, 804), (1066, 814), (856, 946), (1042, 966), (802, 1012), (1000, 1050)])): lay(bg, code, q, .66, (.80, .91, 1.0), .96)
    save(bg, out)

BAGS = ([(300, 690), (330, 680), (395, 800), (398, 880), (378, 1000), (352, 1100), (326, 1195), (180, 1212), (40, 1195), (50, 1120), (90, 960), (140, 830)],
        [(740, 690), (765, 680), (925, 820), (985, 990), (1040, 1190), (880, 1215), (735, 1195), (716, 1090), (690, 960), (670, 830)])

def bags(a=(1036, 1006, 1031, 1016, 1041, 1008), out="game-bags.png"):
    """Shirts inside the clear bags: clipped to each bag, with the bag's own creases and shine put back on top."""
    bg = scene(6); orig = bg.copy(); tint = (.90, .97, 1.0); lum = orig.mean(2)
    sets = (((a[0], 285, 775, 185), (a[1], 292, 892, 210), (a[2], 176, 900, 218)), ((a[3], 782, 775, 185), (a[4], 782, 892, 210), (a[5], 900, 900, 218)))
    for poly, ss in zip(BAGS, sets):
        z = np.zeros((H, W), np.float32); cv2.fillPoly(z, [np.int32(poly)], 1); z = cv2.GaussianBlur(cv2.erode(z, np.ones((7, 7))), (0, 0), 2)
        for code, cx, y, w in ss:
            s = shirt(code, tint, .95); h = w * s.shape[0] / s.shape[1]
            L = mesh(s, lambda u, v: (cx + (u - .5) * w * (1 + .05 * np.sin(np.pi * v)), y + v * h + 6 * np.sin(np.pi * u)), w, h) * z[..., None]
            put(bg, L, (3, 6, 7, .5), z)
        base = cv2.medianBlur((lum * 255).astype(np.uint8), 41).astype(np.float32) / 255
        shine = np.clip((lum - base - .03) * 1.15, 0, .9) * z
        bg += (1 - bg) * shine[..., None]; bg += (.80 - bg) * (z * .07)[..., None]
    save(bg, out)

def fence(a=(1008, 1026, 1011), out="game-fence.png"):
    bg = scene(7); dusk = (.74, .86, 1.0)
    for code, cx, sw in ((a[0], 172, .01), (a[1], 455, -.01), (a[2], 738, .01)): hang(bg, code, cx, 437, 276, sw, dusk, .94, (9, 10, 8, .5))
    save(bg, out)

def real():
    """The same scenes with shirts KEMAS really made for clubs (owner, 30 Dec: "dont forget the first few designs")."""
    from concurrent.futures import ThreadPoolExecutor as X
    with X() as x:
        x.submit(bags, ("usm3-0", "utp3-0", "x-utm-gold-f", "krim-0", "fbim3-0", "x-uniten-f"), "game-bags2.png")
        x.submit(yard, ("utm263-0", "unisza3-0", "unimas3-0", "ums-up", "x-um26-f", "x-burung-0"), "game-yard2.png")
        x.submit(fence, ("asid-cream", "um-retro", "asid-maroon"), "game-fence2.png")

if __name__ == "__main__":
    import sys
    for n in sys.argv[1:] or ["bags", "yard", "fence"]: globals()[n]()
