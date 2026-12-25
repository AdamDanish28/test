"""Turn the flat drawings into 3D-looking shirts: the owner's artwork is only bent and shaded, never redrawn.
Body shape from um-round / um-retro, folds from asid-cream. Usage: python3 warp3d.py [name ...]"""
import os, sys, cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import distance_transform_edt
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W, H = 1056, 1216; G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)

def both(pts, cx): return [(x, y) for x, y in pts] + [(2 * cx - x, y) for x, y in pts]
def warp(src, sp, dp, w=W, h=H):
    """src pixels at sp land on dp"""
    f = RBFInterpolator(np.array(dp, float), np.array(sp, float), kernel='thin_plate_spline', smoothing=1)
    gx, gy = np.meshgrid(np.linspace(0, w - 1, 133), np.linspace(0, h - 1, 153))
    m = f(np.c_[gx.ravel(), gy.ravel()]).reshape(153, 133, 2).astype(np.float32)
    # corner-aligned upsample
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32) * 132 / (w - 1), np.arange(h, dtype=np.float32) * 152 / (h - 1))
    m = cv2.remap(m, X, Y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return cv2.remap(src, m[..., 0], m[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def lerp(a, b, n): return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n)]
# Left half of each outline: seam top, sleeve top corner, sleeve bottom corner, armpit, then down the side to the hem
SIDE = [(236, 640), (240, 760), (240, 900), (222, 1000), (205, 1080)]
BODY = [(180, 180), (100, 300), (30, 512), (120, 545), (215, 570), (236, 522)] + SIDE + [(198, 1140), (300, 1172), (400, 1182)]
def flat_body(seam, top, low, pit, x, hem, hemc, cx):
    s = lambda t: (x, pit[1] + (hem - pit[1]) * t)
    mid = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    hx = lambda t: (x + (cx - x) * t, hem + (hemc - hem) * (1 - (1 - t) ** 2))
    return [seam, mid(seam, top, .4), top, mid(top, low, .5), low, pit] + [s((y - 522) / 618) for _, y in SIDE] + [hx(0), hx(.33), hx(.65)]
F = dict(seam=(146, 193), top=(4, 256), low=(44, 364), pit=(128, 352), x=129, hem=718, hemc=718, cx=320)
B = dict(seam=(596, 157), top=(482, 211), low=(520, 313), pit=(597, 299), x=596, hem=636, hemc=657, cx=770)
UF = dict(seam=(95, 125), top=(4, 291), low=(118, 344), pit=(129, 318), x=122, hem=722, hemc=747, cx=310)
UB = dict(seam=(585, 72), top=(483, 239), low=(593, 281), pit=(600, 262), x=594, hem=633, hemc=658, cx=770)
q = 950 / 638  # utp cut-out is this many pixels per F unit; usm is about half that
def cut(k): return dict(seam=(208 * k, 84 * k), top=(2 * k, 171 * k), low=(65 * k, 332 * k), pit=(191 * k, 311 * k), x=191 * k, hem=864 * k, hemc=866 * k, cx=475 * k)
def cutb(k): return {**cut(k), 'hem': 866 * k, 'hemc': 901 * k}
KT = [(403, 42), (345, 98), (334, 200), (445, 157), (408, 80)]            # collar on the 3D shirt
KP = [(403, 42), (345, 98), (385, 212), (493, 196), (408, 80), (455, 150)]  # buttoned collar sits closer together
NK = {'polo': ([(266, 133), (243, 153), (268, 232), (304, 215), (274, 169), (293, 196)], [(139, 32), (170, 82), (222, 208), (292, 330)]),
      'retro': ([(270, 133), (243, 153), (250, 226), (284, 220), (275, 169)], [(139, 32), (170, 82), (218, 190), (253, 250)]),
      'uf': ([(241, 51), (205, 80), (205, 132), (250, 122), (245, 81)], [(56, 32), (85, 82), (165, 215), (192, 250)])}
RT = [(400, 44), (372, 82), (402, 72), (388, 130), (450, 178), (440, 134)]  # round neck: top, shoulder, band inner top, band sides
RF = [(388, 2), (365, 22), (391, 40), (369, 75), (428, 146), (420, 112)]
BT = [(402, 44), (360, 88), (440, 100)]
def job(n):
    """name -> source picture, source points, target points, kind"""
    if n in ('usm3-0', 'utp3-0', 'usm3-1', 'utp3-1'):
        im = cv2.imread(f'out/cut/{n.replace("3", "")}.png', -1); k = im.shape[1] / 951; back = n[-1] == '1'; g = (cutb if back else cut)(k)
        if back: sp, tp, c = [(385 * k, 11 * k), (362 * k, 20 * k), (415 * k, 34 * k)], BT, [(17, 34), (37, 104)]
        else: sp, tp, c = [(x * k, y * k) for x, y in RF], RT, [(10, 40), (48, 74), (124, 148), (153, 187)]
        a = im[..., 3]; im = im[..., :3]
    else:
        im0 = cv2.imread(f'shirts/feed/{n[:-3]}-0.jpg')[1000:2950]; k = 1; back = n[-1] == '1'; u = 'unimas' in n
        import cutout_feed as cf
        poly = cf.FLAT[n[:-3]][back]; g = {(0, 0): F, (0, 1): B, (1, 0): UF, (1, 1): UB}[(int(u), int(back))]
        a = np.zeros(im0.shape[:2], np.uint8); cv2.fillPoly(a, [(np.array(poly) * 2.5).astype(int)], 255); im = im0
        if back:  # the front shirt hides part of this side: use the other side, mirrored
            fr = np.zeros_like(a); cv2.fillPoly(fr, [(np.array(cf.FLAT[n[:-3]][0]) * 2.5).astype(int)], 255); fr = cv2.dilate(fr, np.ones((25, 25)))
            cx = int(g['cx'] * 2.5); idx = np.clip(2 * cx - np.arange(im.shape[1]), 0, im.shape[1] - 1); mir = im[:, idx]; im = np.where(fr[..., None] > 0, mir, im)
            sp, tp = ([(700, 18), (675, 32), (735, 40)] if u else [(709, 114), (690, 127), (737, 133)]), BT; c = [(20, 34), (42, 104)] if u else [(123, 34), (135, 104)]
        else:
            kind = 'uf' if u else 'retro' if 'utm26' in n else 'polo'; sp, c = NK[kind]; tp = KP if kind == 'polo' else KT
        s = 2.5; sp = [(x * s, y * s) for x, y in sp]; c = [(y * s, t) for y, t in c]; g = {i: tuple(z * s for z in v) if isinstance(v, tuple) else v * s for i, v in g.items()}; k = 1
    c = [(y * k, t) for y, t in c]; cx = g['cx']; hc = g['hemc']
    col = [((cx, c[-1][0] + (hc - c[-1][0]) * t), (520, c[-1][1] + (1186 - c[-1][1]) * t)) for t in (.33, .66, 1)]
    ys, yt = [y for y, _ in c] + [p[1] for p, _ in col], [t for _, t in c] + [p[1] for _, p in col]
    chest = [(y, float(np.interp(y, ys, yt))) for y in (g['pit'][1], (g['pit'][1] + c[-1][0]) / 2)]; hw = cx - g['x']  # keeps crests and words level
    S = both(sp + flat_body(**g) + [(cx - .52 * hw, y) for y, _ in chest], cx) + [(cx, y) for y, _ in c] + [p for p, _ in col]
    al = cv2.imread('out/cut/um-round.png', -1)[..., 3] > 128; yy, xx = [y for _, y in SIDE] + [1140], [x for x, _ in SIDE] + [198]
    R = lambda y: (np.nonzero(al[int(min(y, 1140))])[0].max() - 2 - 520) / (520 - np.interp(y, yy, xx))  # the shirt is not symmetric: follow its real right edge
    T = both(tp + BODY + [(520 - .52 * 284, y) for _, y in chest], 520); T = [(520 + (x - 520) * R(y), y) if x > 520 and y >= 600 else (min(x, 1010), y) for x, y in T] + [(520, t) for _, t in c] + [p for _, p in col]
    return im, a, S, T, back

def shade():
    """Folds of asid-cream as a light map on the um body"""
    p = cv2.imread('out/cut/asid-cream.png', -1); L = cv2.cvtColor(p[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32); m = (p[..., 3] < 250).astype(np.uint8)
    for r in [(376, 0, 394, 1220), (528, 0, 546, 1220), (575, 262, 668, 372), (590, 1092, 735, 1175)]: m[r[1]:r[3], r[0]:r[2]] = 1
    for q_ in both([(270, 0)], 460)[:1]: cv2.fillPoly(m, [np.array([(270, 200), (285, 60), (340, 0), (580, 0), (635, 60), (655, 200), (540, 150), (460, 235), (385, 150)])], 1)
    for f in (lambda x: x, lambda x: 917 - x): cv2.polylines(m, [np.array([(f(0), 478), (f(90), 520), (f(195), 545)])], False, 1, 26)
    ii = distance_transform_edt(m, return_distances=False, return_indices=True); L = L[ii[0], ii[1]]
    mf = G(m.astype(np.float32), 5)[..., None][..., 0]; L = L * (1 - mf) + G(L, 14) * mf
    band = np.zeros_like(L); band[:, 384:540] = 1; band = G(band, 4); L = G(L, 1.6); L = L * (1 - band) + (G(L, 9) + 14) * band
    A = [(118, 170), (55, 300), (2, 505), (90, 550), (178, 570), (202, 490), (214, 640), (213, 770), (197, 900), (176, 1000), (164, 1080), (161, 1175), (260, 1205), (360, 1214)]
    s = warp(L, both(A, 460) + [(460, 5), (285, 90), (635, 90), (460, 600), (460, 1216)], [(min(x, 1010), y) for x, y in both(BODY, 520)] + [(520, 32), (345, 98), (695, 98), (520, 600), (520, 1186)])
    return s / np.percentile(s, 62)

def make(n, Z=1, save=1):
    im, a, S, T, back = job(n); im = im.astype(np.float32)
    in_ = cv2.erode((a > 200).astype(np.uint8), np.ones((5, 5) if n[:3] in ('usm', 'utp') else (33, 33) if n[:3] == 'uni' else (17, 17)))
    ii = distance_transform_edt(in_ == 0, return_distances=False, return_indices=True); im = im[ii[0], ii[1]]  # colour runs past the edge
    f = min(1, 1.25 * W * Z / (max(x for x, _ in S) - min(x for x, _ in S)))
    if f < 1: im = cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_AREA); S = [(x * f, y * f) for x, y in S]
    out = np.clip(warp(im, S, [(x * Z, y * Z) for x, y in T], W * Z, H * Z), 0, 255); s = shade(); s = s[:, ::-1] if back else s
    kind = 'round' if n[:3] in ('usm', 'utp') else 'collar'
    al = cv2.imread('out/cut/um-round.png' if kind == 'round' else 'out/cut/um-retro.png', -1)[..., 3].astype(np.float32) / 255
    M = lambda P: (lambda z: (cv2.fillPoly(z, [np.array(P)], 1), z)[1])(np.zeros((H, W), np.float32))
    over = lambda P, r, d, k: 1 - k * G(np.roll(M(P), d, 0), r) * (1 - M(P))
    if back: s *= over([(402, 30), (360, 90), (440, 102), (520, 106), (600, 102), (680, 90), (638, 30)], 5, 5, .35)
    elif kind == 'collar':
        K_ = KP[:5] if n[:4] in ('fbim', 'unis') else KT
        for z in (K_, [(1040 - x, y) for x, y in K_]): s *= over(z, 7, 7, .5)
    else: s *= over([(400, 40), (372, 82), (388, 130), (450, 178), (520, 188), (590, 178), (652, 130), (668, 82), (640, 40)], 4, 4, .3)
    if not back:
        neck = [(408, 80), (455, 150), (520, 206), (585, 150), (632, 80)] if n[:4] in ('fbim', 'unis') else [(408, 80), (445, 157), (520, 213), (595, 157), (632, 80)] if kind == 'collar' else [(404, 70), (425, 115), (455, 137), (520, 149), (585, 137), (615, 115), (636, 70)]
        m = G(M(neck), 1); g = np.clip(.58 + .3 * (np.arange(H) - 75) / 90, .5, .88)[:, None] * np.ones((1, W)); s = s * (1 - m) + g * m
    if Z > 1: s, al = (cv2.resize(v, None, fx=Z, fy=Z, interpolation=cv2.INTER_CUBIC) for v in (s, al))
    s = np.clip(s, .25, 1.35)[..., None]
    out = out * s ** 1.25 + np.clip(s - .86, 0, 1) * 62 - 6                                   # folds, then sheen so dark cloth shows them too
    e = distance_transform_edt(al > .5); out *= (.72 + .28 * np.clip(e / 26 / Z, 0, 1) ** .6)[..., None]  # roll-off at the edges
    out += np.random.default_rng(1).normal(0, 2.2, (H * Z, W * Z, 1))
    p = np.dstack([np.clip(out, 0, 255), np.clip(al, 0, 1) * 255]).astype(np.uint8)
    if not save: return p
    cv2.imwrite(f'out/cut/{n}.png', p); return n

def film(n):
    """Large picture for close-ups: 3010px, front left, back right"""
    f, b = (make(f'{n}3-{i}', 2, 0) for i in (0, 1)); c = duo(n, f, b, 2); s = 3010 / c.shape[1]
    c = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); o = np.zeros((3010, 3010, 4), np.uint8); y = (3010 - c.shape[0]) // 2; o[y:y + c.shape[0], :c.shape[1]] = c[:, :3010]
    cv2.imwrite(f'out/cut/{n}3-film.png', o)

def duo(n, f=None, b=None, Z=1):
    if f is None: f, b = (cv2.imread(f'out/cut/{n}3-{i}.png', -1) for i in (0, 1))
    r = cv2.resize(b, None, fx=.9, fy=.9, interpolation=cv2.INTER_AREA)
    c = np.zeros((1290 * Z, 1790 * Z, 4), np.float32)
    def put(p, x, y, sh=0):
        h, w = p.shape[:2]; A = p[..., 3:].astype(np.float32) / 255; z = c[y:y + h, x:x + w]
        z[..., :3] = p[..., :3] * A + z[..., :3] * (1 - A); z[..., 3:] = np.maximum(z[..., 3:], A * 255)
    put(r, 805 * Z, 10 * Z); a = np.zeros((1290 * Z, 1790 * Z), np.float32); a[70 * Z:(70 + H) * Z, 20 * Z:(20 + W) * Z] = f[..., 3] / 255.
    c[..., :3] *= 1 - .5 * G(np.roll(a, 10 * Z, 1), 16 * Z)[..., None]; put(f, 20 * Z, 70 * Z); c = c.clip(0, 255).astype(np.uint8)
    if Z > 1: return c
    cv2.imwrite(f'out/cut/{n}3-duo.png', c)

ALL = ['usm', 'utp', 'fbim', 'unisza', 'utm26', 'unimas']
if __name__ == '__main__':
    N = sys.argv[1:] or ALL
    with ProcessPoolExecutor(4) as ex: list(ex.map(make, [f'{n}3-{i}' for n in N for i in (0, 1)])); list(ex.map(duo, N))
    if 'utm26' in N: film('utm26')
