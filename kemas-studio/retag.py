"""Take the printed KEMAS logo off catalogue shirts and sew the owner's hem tag on instead (owner, 30 Dec 2026).

python3 retag.py 0061 0062 ...   reads out/cut/ka<code>-0/1.png (kept in out/cut/logo/), writes them back.
"""
import sys, shutil, pathlib, cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1)
C = pathlib.Path('out/cut'); O = C / 'logo'; O.mkdir(exist_ok=True)

def src(n):
    if not (O / n).exists(): shutil.copy(C / n, O / n)
    return cv2.imread(str(O / n), -1)

def contrast(g, k=41):
    return cv2.absdiff(g, cv2.medianBlur(g, k)).astype(np.float32)

def mark():
    """The logo's own shape, taken from KA0061 where it is large and white on purple."""
    m = src('ka0061-0.png')[236:362, 328:636]; g = cv2.cvtColor(m[..., :3], 6)
    b = (contrast(g, 61) > 55).astype(np.uint8) * 255
    y, x = np.where(b); return b[y.min():y.max() + 1, x.min():x.max() + 1]

def find(im, T, view):
    g = cv2.cvtColor(im[..., :3], 6); c = np.clip(contrast(g), 0, 60); c[im[..., 3] < 250] = 0
    h, w = g.shape; y0, y1 = (int(h * .13), int(h * .5)) if view == 0 else (int(h * .03), int(h * .2)); best = (0,)
    x0, x1 = int(w * .24), int(w * .78)
    for s in np.arange(.34, 1.22, .01):
        t = cv2.resize(T, None, fx=s, fy=s, interpolation=cv2.INTER_AREA).astype(np.float32)
        if t.shape[0] >= y1 - y0 or t.shape[1] >= x1 - x0: continue
        r = cv2.matchTemplate(c[y0:y1, x0:x1], t, cv2.TM_CCOEFF_NORMED); _, v, _, p = cv2.minMaxLoc(r)
        if v > best[0]: best = (v, s, p[0] + x0, p[1] + y0, t)
    return best

def tag(H=1221, W=958):
    """The hem tag of KA1006 redrawn sharp: black woven label, stitch line, the mark and KEMAS, same place and tilt."""
    m = src('ka0061-0.png')[236:362, 328:636, :3].astype(np.float32); g = cv2.cvtColor(m.astype(np.uint8), 6).astype(np.float32)
    lo = np.clip((g - 125) / 95, 0, 1); lo[88:, 105:] = 0; ys, xs = np.where(lo > .5); lo = lo[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    w, h = 504, 188; L = np.full((h, w, 3), 17, np.float32); L += (np.indices((h, w)).sum(0) % 6 < 3)[..., None] * 5.
    for x in range(14, w - 14, 18): cv2.line(L, (x, 13), (x + 9, 13), (62,) * 3, 3); cv2.line(L, (x, h - 14), (x + 9, h - 14), (62,) * 3, 3)
    for y in range(14, h - 14, 18): cv2.line(L, (13, y), (13, y + 9), (62,) * 3, 3); cv2.line(L, (w - 14, y), (w - 14, y + 9), (62,) * 3, 3)
    lw = 400; lh = int(lw * lo.shape[0] / lo.shape[1]); q = cv2.resize(lo, (lw, lh), interpolation=2)[..., None]; y, x = (h - lh) // 2, (w - lw) // 2
    L[y:y + lh, x:x + lw] = L[y:y + lh, x:x + lw] * (1 - q) + 232 * q
    dst = np.float32([[621.5, 1101.5], [747, 1095], [750.5, 1141.5], [624, 1148]]) * [W / 958, H / 1221]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(dst * 2))
    big = lambda s: cv2.resize(cv2.warpPerspective(s, M, (W * 2, H * 2), flags=1), (W, H), interpolation=3)
    a = big(np.ones((h, w), np.float32)); return big(L) / np.maximum(a, .02)[..., None], a

def mend(im, z, all_=None):
    """Fill mask z with the piece of the same shirt whose surroundings match best, then match its light."""
    G = z if all_ is None else all_; src3 = im[..., :3].astype(np.float32); H, W = z.shape; p = 16
    ys, xs = np.where(z); y0, y1, x0, x1 = ys.min() - p, ys.max() + p + 1, xs.min() - p, xs.max() + p + 1; y0 = max(y0, 0)
    base = cv2.inpaint(im[..., :3], G, 5, cv2.INPAINT_TELEA).astype(np.float32); Z = z[y0:y1, x0:x1] > 0; h, w = Z.shape
    ring = (cv2.dilate(Z.astype(np.uint8), np.ones((21, 21))) > 0) & ~Z & (G[y0:y1, x0:x1] == 0); A = src3[y0:y1, x0:x1]; B = cv2.GaussianBlur(base, (0, 0), 1.5)[y0:y1, x0:x1]
    bad = cv2.integral(((G > 0) | (im[..., 3] < 250)).astype(np.uint8)); best = (1e9,)
    wt = ring.astype(np.float32) + .35 * Z; wt[::2] = 0; wt[:, ::2] = 0; sel = wt > 0; ww = wt[sel][:, None]; T3 = np.where(Z[..., None], B, A)[sel]
    def look(I, flip, bad, dys, dxs):
        nonlocal best
        for y in dys:
            if y < 0 or y + h > H: continue
            for x in dxs:
                if x < 0 or x + w > W or bad[y + h, x + w] - bad[y, x + w] - bad[y + h, x] + bad[y, x]: continue
                D = I[y:y + h, x:x + w][sel]; d = D - T3; d -= (d * ww).sum(0) / ww.sum()
                e = float((np.minimum(np.abs(d), 60) * ww).mean()) + .012 * abs(y - y0)
                if e < best[0]: best = (e, flip, y, x)
    F = src3[:, ::-1]; badF = cv2.integral(((G > 0) | (im[..., 3] < 250)).astype(np.uint8)[:, ::-1])
    Y, X = range(max(0, y0 - 160), min(H - h, y0 + 420), 4), range(0, W - w, 4)
    look(src3, 0, bad, Y, X); look(F, 1, badF, Y, X)
    if best[0] < 1e9:
        _, f, y, x = best; look(F if f else src3, f, badF if f else bad, range(y - 3, y + 4), range(x - 3, x + 4))
        _, f, y, x = best; D = (F if f else src3)[y:y + h, x:x + w]
        # carry the light difference at the edge across the patch
        dif = A - D; k = (G[y0:y1, x0:x1] == 0).astype(np.float32); n = cv2.GaussianBlur(k, (0, 0), 14)[..., None]; dif = cv2.GaussianBlur(np.clip(dif, -30, 30) * k[..., None], (0, 0), 14) / np.maximum(n, 1e-3)
        P = D + dif
    else: P = B
    a = cv2.GaussianBlur(cv2.dilate(Z.astype(np.float32), np.ones((5, 5))), (0, 0), 1.6)[..., None]
    out = src3.copy(); out[y0:y1, x0:x1] = A * (1 - a) + P * a; return np.clip(out, 0, 255).astype(np.uint8)

def one(code):
    T, out = mark(), []
    for v in (0, 1):
        n = f'ka{code}-{v}.png'
        if not (C / n).exists(): continue
        im = src(n); b = find(im, T, v)
        if b[0] > .45:
            _, s, x, y, t = b; h, w = t.shape
            z = np.zeros(im.shape[:2], np.uint8); z[y:y + h, x:x + w] = (t > 40) * 255
            k = round(4 * s) + 4; z = cv2.dilate(z, cv2.getStructuringElement(2, (2 * k + 1, 2 * k + 1)))
            if s < .7: im[..., :3] = mend(im, z)
            else:  # a large logo goes strip by strip, each strip borrowing its own cloth
                for i in range(6):
                    q = z.copy(); q[:, :x - k + i * (w + 2 * k) // 6] = 0; q[:, x - k + (i + 1) * (w + 2 * k) // 6 + 1:] = 0
                    if q.any(): im[..., :3] = mend(im, q, z); z[q > 0] = 0
        if v == 0:
            H, W = im.shape[:2]; c, a = tag(H, W); a = (a * (im[..., 3] / 255.))[..., None]
            sh = cv2.GaussianBlur(np.roll(a[..., 0], (3, 1), (0, 1)), (0, 0), 2.6)[..., None] * .45
            im[..., :3] = np.clip((im[..., :3] * (1 - sh)) * (1 - a) + c * a, 0, 255)
        cv2.imwrite(str(C / n), im); out.append(f'{code}-{v} {b[0]:.2f}' + (f' s{b[1]:.2f} {b[2]},{b[3]}' if b[0] else ''))
    return out

if __name__ == '__main__':
    mark(); tag()
    with ProcessPoolExecutor() as ex:
        for r in ex.map(one, sys.argv[1:]): print(' | '.join(r))
