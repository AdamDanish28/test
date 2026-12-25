"""Split a photo of a finished shirt into the shirt (with the mannequin neck) and the room behind it, for the moving-photo scenes."""
import cv2, numpy as np, os, json
from concurrent.futures import ProcessPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
# rough outline: sure-inside polygon, and the box that holds the shirt (photo pixels)
P = {'ums-short-front': ([(330,360),(500,360),(720,420),(690,700),(720,1440),(220,1440),(210,700),(150,480)], (0,170,900,1500), [(320,180,486,300)]),
 'ums-short-back': ([(330,400),(500,400),(720,500),(680,800),(740,1490),(260,1480),(200,700),(140,560)], (0,230,900,1545), [(325,240,475,320)]),
 'ums-long-front': ([(340,450),(530,450),(700,500),(650,800),(700,1340),(230,1330),(230,700),(170,560)], (62,228,866,1385), [(355,235,508,360)]),
 'ums-long-back': ([(330,520),(500,520),(690,620),(630,900),(680,1500),(230,1480),(220,800),(130,680)], (16,372,862,1535), [(340,380,470,450)]),
 'unisza-front': ([(320,440),(540,430),(710,500),(660,800),(730,1290),(220,1330),(230,800),(150,540)], (38,230,870,1360), [(340,240,490,390)]),
 'unisza-back': ([(320,340),(540,330),(740,480),(680,800),(720,1380),(210,1390),(210,800),(110,500)], (5,182,900,1440), [(355,190,508,290)]),
 'unimas-line-front': ([(190,240),(340,230),(450,290),(440,600),(490,900),(120,920),(110,600),(80,330)], (0,84,582,972), [(206,92,320,210)])}
def one(n):
    poly, (x0, y0, x1, y1), neck = P[n]; im = cv2.imread(f'shirts/real/{n}.jpg'); h, w = im.shape[:2]; f = .5; s = cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    m = np.full((h, w), cv2.GC_BGD, np.uint8); m[y0:y1, x0:x1] = cv2.GC_PR_BGD
    # sleeves: anything near the shirt's own dark colour starts as probably shirt
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(int); dark = lab[..., 0] < 105; box = np.zeros_like(m); box[y0 + 150:y1, x0:x1] = 1; m[(box > 0) & dark] = cv2.GC_PR_FGD
    cv2.fillPoly(m, [np.array(poly)], cv2.GC_FGD)
    for a, b, c, d in neck: m[b:d, a:c] = cv2.GC_FGD
    g = cv2.resize(m, None, fx=f, fy=f, interpolation=cv2.INTER_NEAREST); cv2.grabCut(s, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 7, cv2.GC_INIT_WITH_MASK)
    a = ((g == 1) | (g == 3)).astype(np.uint8); a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((7, 7))); a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((9, 9)))
    k, l, st, _ = cv2.connectedComponentsWithStats(a); a = (l == 1 + st[1:, 4].argmax()).astype(np.uint8)
    a = cv2.resize(cv2.GaussianBlur(a.astype(np.float32), (0, 0), 2), (w, h), interpolation=cv2.INTER_CUBIC) > .5
    # collars and cuffs are white like the wall: close the gaps, then store depth (red) and how freely the cloth moves (green)
    q = max(9, w // 14) | 1; a = cv2.morphologyEx(np.pad(a.astype(np.uint8), q), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (q, q)))[q:-q, q:-q]
    ys, xs = np.where(a); T, B, L, Q = ys.min(), ys.max(), xs.min(), xs.max(); ny = neck[0][3]; cx = sum(neck[0][::2]) / 2
    r = cv2.distanceTransform(a, cv2.DIST_L2, 5) / (w * .24); dep = np.sqrt(1 - (1 - r.clip(0, 1)) ** 2) * .55 + .45 * a; dep = cv2.GaussianBlur(dep.astype(np.float32), (0, 0), w / 60)
    Y, X = np.mgrid[:h, :w]; hem = np.clip((Y - ny) / (B - ny), 0, 1); arm = np.clip((np.abs(X - cx) - w * .2) / (w * .24), 0, 1); mv = (.10 + .75 * hem ** 1.8 + .75 * arm * np.clip((Y - ny) / (h * .14), 0, 1)) * cv2.GaussianBlur(cv2.dilate(a, np.ones((w // 40,) * 2)).astype(np.float32), (0, 0), w / 55); mv[Y < ny] *= .15
    cv2.imwrite(f'shirts/real/{n}-map.png', cv2.resize(np.dstack([dep * 0, mv.clip(0, 1), dep.clip(0, 1)]) * 255, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA).astype(np.uint8))
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: list(ex.map(one, P))
