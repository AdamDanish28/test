"""Cut the front/back pictures of the design catalogue into out/cut/ka-<code>-0/1.png.
python3 katalog.py <2x picture folder> KA0101 ...   (picture folder holds <code>.png at twice the original size)
The three garment shapes never change, so the outline is where colours vary across designs."""
import sys, json, glob, os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
D = json.load(open('shirts/kat/names.json'))
kind = lambda k: 'tee' if int(k[2:]) > 950 else D[k][1]
_m = {}
def mask(g):
    if g not in _m:
        ks = [k for k in sorted(D) if kind(k) == g]; ks = ks[::max(1, len(ks) // 40)]
        A = np.stack([np.asarray(Image.open(f'shirts/kat/{k}.jpg').convert('L'), 'f') for k in ks])
        m = (A.std(0) > 14) | (np.median(A, 0) < 120)          # colours differ here, or it is the dark inside of the neck
        m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=2))
        m = ndimage.binary_opening(m, iterations=2)
        lab, n = ndimage.label(m); size = ndimage.sum(m, lab, range(1, n + 1)); top = np.argsort(size)[-2:] + 1
        top = sorted(top, key=lambda l: np.where(lab == l)[1].mean())
        a = []
        for l in top:
            q = Image.fromarray(((lab == l) * 255).astype('u1')).resize((1920, 1280), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3))
            a.append(np.clip((np.asarray(q, 'f') / 255 - .7) / .22, 0, 1))
        _m[g] = a
    return _m[g]
if __name__ == '__main__':
    for k in sys.argv[2:]:
        im = np.asarray(Image.open(f'{sys.argv[1]}/{k}.png').convert('RGB'))
        for i, a in enumerate(mask(kind(k))):
            h = Image.fromarray(np.dstack([im, (a * 255).astype('u1')]))
            h.crop(h.getchannel('A').point(lambda v: 255 * (v > 8)).getbbox()).save(f'out/cut/{k.lower()}-{i}.png')
