"""Cut the 26 Dec mockups (plain light background) out: UNIMAS hornbill and UNIMAS cream."""
import cv2, numpy as np, os
from cutout_feed import k, soft, save
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def cut(n, tol):
    im = cv2.imread(f'shirts/feed/{n}.jpg'); h, w = im.shape[:2]; g = cv2.GaussianBlur(im, (0, 0), .8); m = np.zeros((h + 2, w + 2), np.uint8)
    for p in [(2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3), (w // 2, 2), (w // 2, h - 3)]: cv2.floodFill(g, m, p, 0, (tol,) * 3, (tol,) * 3, 4 | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE | (1 << 8))
    a = 1 - m[1:-1, 1:-1]; a = cv2.morphologyEx(cv2.morphologyEx(a, cv2.MORPH_CLOSE, k(5)), cv2.MORPH_OPEN, k(5))
    c, _ = cv2.findContours(a, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); a[:] = 0; cv2.drawContours(a, [x for x in c if cv2.contourArea(x) > h * w * .04], -1, 1, -1)
    return im, soft(cv2.erode(a, k(3)), 1.2)
if __name__ == '__main__':
    im, a = cut('unimas-burung', 9); save(im, a, 'burung-duo')
    f = np.dstack([im, (a * 255).astype(np.uint8)]); cv2.imwrite('out/cut/burung-film.png', cv2.resize(f, (3010, 3010), interpolation=cv2.INTER_LANCZOS4))
    im, a = cut('unimas-krim', 14); L, R = a.copy(), a.copy(); L[:, 640:] = 0; R[:, :640] = 0
    f, b = save(im, L, 'krim-0'), save(im, R, 'krim-1'); h, w = max(f.shape[0], b.shape[0]) + 30, f.shape[1] + b.shape[1] - 90
    c = np.zeros((h, w, 4), np.float32)
    for p, x, y in ((b, f.shape[1] - 90, 0), (f, 0, h - f.shape[0])):
        z = c[y:y + p.shape[0], x:x + p.shape[1]]; A = p[..., 3:] / 255.; z[..., :3] = p[..., :3] * A + z[..., :3] * (1 - A); z[..., 3:] = np.maximum(z[..., 3:], p[..., 3:])
    cv2.imwrite('out/cut/krim-duo.png', c.astype(np.uint8))
