"""Pencil-line version of a shirt cutout, for the idea-to-shirt reel: python3 sketch.py ums-0 agri-0"""
import sys, cv2, numpy as np
for n in sys.argv[1:]:
    im = cv2.imread(f"out/cut/{n}.png", -1); a = im[..., 3].astype(np.float32) / 255
    g = cv2.cvtColor((im[..., :3] * a[..., None] + 255 * (1 - a[..., None])).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    d = cv2.GaussianBlur(g, (0, 0), 4) - cv2.GaussianBlur(g, (0, 0), 1.2)
    edge = cv2.GaussianBlur(cv2.morphologyEx((a > .5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), .8)
    k = np.maximum(np.clip((d - 3) / 14, 0, 1) * a, edge).clip(0, 1)
    o = np.zeros_like(im); o[..., :3] = (60, 45, 40); o[..., 3] = k * 255; cv2.imwrite(f"out/cut/sk-{n}.png", o)
