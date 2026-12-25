"""Prepare a shirt picture for cloth.js: colours run out to the outline, so no dark seam shows when it turns. python3 skin.py -> out/cut/x-*.png"""
import cv2, numpy as np, os
from scipy.ndimage import distance_transform_edt as edt
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def skin(im, out, r=.011):
    im = im.astype(np.float32); h, w = im.shape[:2]; p = 6; im = cv2.copyMakeBorder(im, p, p, p, p, cv2.BORDER_CONSTANT); a = im[..., 3] > 128; n = r * h
    d = edt(a); inn = d > n
    small = cv2.morphologyEx(a.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3))) > 0
    ii = edt(~inn, return_distances=False, return_indices=True); c = im[..., :3][ii[0], ii[1]]; c = np.where(inn[..., None], im[..., :3], cv2.GaussianBlur(c, (0, 0), 1.2))
    cv2.imwrite(f'out/cut/y-{out}.png', c.clip(0, 255).astype(np.uint8))
    al = cv2.GaussianBlur((small * 255).astype(np.float32), (0, 0), .9); cv2.imwrite(f'out/cut/x-{out}.png', np.dstack([c, al]).clip(0, 255).astype(np.uint8))
R = lambda n: cv2.imread(f'out/cut/{n}.png', -1)
if __name__ == '__main__':
    import warp3d
    for n in ('usm3', 'utp3', 'fbim3', 'unisza3', 'utm263', 'unimas3'):
        for i in '01':
            g = warp3d.make(f'{n}-{i}', 2, 0).astype(np.float32)
            if n == 'utm263': b = cv2.GaussianBlur(g, (0, 0), 2.2); g = np.dstack([(b + 1.1 * (b - cv2.GaussianBlur(b, (0, 0), 3)))[..., :3].clip(0, 255), g[..., 3]])  # smooth the stepped edges of the low-resolution artwork
            skin(g, f'{n}-{i}')
    for n in ('ums-0', 'ums-1', 'um-round', 'agri-0', 'agri-1', 'data-0', 'data-1', 'asid-cream', 'asid-cream-back', 'asid-maroon', 'asid-maroon-back'): skin(R(n), n)
    # fronts out of the pictures that show front and back together
    for n, q in {'uniten': [(0, 90), (430, 90), (432, 150), (500, 164), (545, 188), (578, 232), (602, 310), (622, 392), (520, 418), (503, 400), (503, 600), (522, 800), (0, 803)],
                 'um26': [(0, 90), (345, 90), (372, 128), (440, 152), (478, 180), (500, 240), (530, 372), (438, 394), (426, 372), (428, 600), (442, 781), (0, 781)],
                 'utm-gold': [(0, 60), (335, 60), (360, 104), (440, 134), (490, 168), (520, 240), (554, 350), (462, 392), (447, 372), (444, 560), (456, 741), (0, 741)]}.items():
        f = R(n + '-duo'); m = np.zeros(f.shape[:2], np.uint8); cv2.fillPoly(m, [np.array(q)], 1); f[..., 3] = f[..., 3] * m; ys, xs = np.where(f[..., 3] > 128); f = f[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; skin(cv2.resize(f, None, fx=1.6, fy=1.6, interpolation=cv2.INTER_LANCZOS4), n + '-f', .006)
    skin(R('um-retro'), 'um-retro')
    # front half of the hornbill picture: the front shirt is whole, the back one is partly hidden
    f = R('burung-film'); k = 3010 / 1600; m = np.zeros(f.shape[:2], np.uint8)
    P = [(150, 350), (440, 350), (640, 386), (735, 428), (800, 470), (842, 510), (880, 560), (962, 755), (850, 824), (822, 768), (832, 1000), (834, 1400), (300, 1400), (300, 850), (150, 780)]
    cv2.fillPoly(m, [(np.array(P) * k).astype(int)], 1); f[..., 3] = f[..., 3] * m; ys, xs = np.where(f[..., 3] > 128); skin(f[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 'burung-0', .003)
