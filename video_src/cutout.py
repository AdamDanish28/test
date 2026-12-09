import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
import sys

D = sys.argv[1]
for i in range(1, 14):
    im = np.asarray(Image.open(f'{D}/src/{i}.webp').convert('RGB')).astype(np.float32)
    h, w, _ = im.shape
    # distance from white background
    bg = np.median(im[200:260, 20:80].reshape(-1, 3), 0)
    d = np.abs(im - bg).max(2)
    m = d > 10
    rows = m.sum(1)
    top = max(y for y in range(90, 220) if rows[y] == 0)
    bot = 1090 + int(np.argmin(rows[1090:1200]))
    m[:top + 1] = False      # drop the brand header logo
    m[bot:] = False          # drop the floor shadow
    m = ndi.binary_closing(m, iterations=3)
    m = ndi.binary_fill_holes(m)
    lab, n = ndi.label(m)
    sizes = ndi.sum(m, lab, range(1, n + 1))
    m = lab == (np.argmax(sizes) + 1)
    m = ndi.binary_fill_holes(m)
    m = ndi.binary_erosion(m, iterations=1)
    a = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    rgba = Image.fromarray(im.astype(np.uint8)).convert('RGBA')
    rgba.putalpha(a)
    bb = a.getbbox()
    rgba = rgba.crop(bb)
    rgba.save(f'{D}/cut/{i}.png')
    print(i, bb, n)
