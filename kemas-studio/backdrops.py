"""Make the textures behind the moving shirts: plaster, leaf shadows, clouds, torn paper edge (assets/bg-*.png)."""
import os, cv2, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); R = np.random.default_rng(4)
def noise(w, h, o=(256, 128, 64, 32, 16, 8, 4, 2), p=.62):
    a = np.zeros((h, w), np.float32); k = 1.
    for s in o: a += k * cv2.resize(R.normal(0, 1, (h // s + 3, w // s + 3)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); k *= p
    return (a - a.mean()) / a.std()
n = noise(1080, 1920); gx = cv2.Sobel(cv2.GaussianBlur(n, (0, 0), 1.6), cv2.CV_32F, 1, 1); cv2.imwrite('assets/bg-plaster.png', (128 + 9 * n + 60 * gx).clip(0, 255).astype(np.uint8))
c = noise(1600, 1920, (512, 256, 128, 64, 32, 16, 8), .55) + np.linspace(-1.2, 1.1, 1920)[:, None]; a = 1 / (1 + np.exp(-(c - .35) * 2.6)); s = np.clip(.82 + .1 * np.roll(c, 25, 0), .75, 1)
cv2.imwrite('assets/bg-clouds.png', np.dstack([s * 255] * 3 + [a * 255]).clip(0, 255).astype(np.uint8))
L = np.zeros((2000, 1700), np.uint8)
def frond(x, y, ang, ln, bend):
    P = [np.array([x, y], float)]; d = ang
    for i in range(46): P.append(P[-1] + ln / 46 * np.array([np.cos(d), np.sin(d)])); d += bend / 46
    cv2.polylines(L, [np.array(P).astype(int)], False, 255, 9)
    for i in range(4, 46):
        t = np.arctan2(*(P[i + 1] - P[i])[::-1]) if i < 46 else d; q = ln * .36 * np.sin(np.pi * min(1, (i + 3) / 48)) ** .7
        for sg in (-1, 1):
            e = t + sg * (.95 - .4 * i / 46) + R.normal(0, .05); tip = P[i] + q * np.array([np.cos(e), np.sin(e)]); m = (P[i] + tip) / 2; nn = np.array([-np.sin(e), np.cos(e)]) * ln * .0125
            cv2.fillPoly(L, [np.array([P[i], m + nn, tip, m - nn]).astype(int)], 255)
frond(1700, 120, 2.75, 1350, .55); frond(1720, 760, 2.95, 1250, -.35); frond(1500, -40, 1.95, 1300, .5); frond(-20, 1900, -.75, 1050, .5)
cv2.imwrite('assets/bg-leaves.png', np.dstack([np.zeros_like(L)] * 3 + [cv2.GaussianBlur(L, (0, 0), 9)]))
g = np.zeros((1920, 1080), np.float32)
for s, k in ((1, 1.), (2, 1.2)): g += k * cv2.resize(R.normal(0, 1, (1920 // (s * 6), 1080 // s)).astype(np.float32), (1080, 1920), interpolation=cv2.INTER_CUBIC)
g += .35 * noise(1080, 1920, (128, 64)); cv2.imwrite('assets/bg-grass.png', (128 + 17 * g).clip(0, 255).astype(np.uint8))
