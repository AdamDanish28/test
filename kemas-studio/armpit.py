"""Shade the pale sliver of old background between sleeve and body on dark catalogue cut-outs.
python3 armpit.py ka0142 ...   (run once, after katalog.py; only for shirts dark on both sleeve and side, it spoils pale panels)"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
for k in sys.argv[1:]:
    for v in (0, 1):
        f = f'out/cut/{k}-{v}.png'; a = np.asarray(Image.open(f)).copy(); h, w = a.shape[:2]; c = a[..., :3].astype('f')
        z = np.zeros((h, w), bool); y = slice(int(h * .25), int(h * .44)); z[y, int(w * .155):int(w * .212)] = 1; z[y, int(w * .788):int(w * .845)] = 1
        m = z & (c.min(2) > 95) & (np.ptp(c, 2) < 42); m = ndimage.binary_dilation(m, iterations=3) & z
        lab, n = ndimage.label(m); s = ndimage.find_objects(lab)
        for i, b in enumerate(s):
            if b[0].stop - b[0].start < 1.3 * (b[1].stop - b[1].start): m[lab == i + 1] = 0      # tall slivers only, never cuff lines
        g = c.mean(2); ix = ndimage.grey_erosion(g, size=(5, 31)); s = np.clip(ix / np.maximum(g, 1), 0, 1)
        t = ndimage.gaussian_filter(m.astype('f'), 1.2)[..., None]; a[..., :3] = c * (1 - t) + c * s[..., None] * t
        Image.fromarray(a).save(f)
