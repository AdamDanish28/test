"""Put a flat design (SVG artwork) on a real KEMAS shirt.

The folds, seams and hem tag come from assets/um-round.png, so concepts look like
the shirts KEMAS already sells. Artwork lives in designs/*.svg on a 1320x1580 canvas.
"""
import subprocess, sys
from pathlib import Path
import cv2, numpy as np

ROOT = Path(__file__).parent
S = 2  # working scale over the source crop
X, Y, W, H = 60, 440, 660, 790  # where the front shirt sits in the mockup
# Outline traced on the 1.5x crop
OUTLINE = """M375,70 Q487,62 602,70 L628,98 C680,125 760,160 815,188 C860,225 885,300 905,400 L933,512
C880,545 800,568 748,564 L741,490 C735,600 735,700 733,800 C738,900 750,1000 770,1080 L772,1108
C600,1140 360,1140 183,1104 L186,1078 C205,1000 212,900 218,800 C222,700 222,600 220,480 L207,566
C150,565 60,545 22,510 C45,420 75,330 100,280 C120,225 150,195 175,183 C240,155 320,130 352,98 Z"""
NECK = "M377,91 L598,91 C588,140 545,170 487,170 C430,170 388,140 377,91 Z"


def raster(path_d):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*S}" height="{H*S}" viewBox="0 0 990 1185"><path d="{path_d}" fill="#fff"/></svg>'
    return svg_png(svg)[:, :, 3]


def svg_png(svg):
    r = subprocess.run(["node", str(ROOT / "render.js"), "svg", str(W * S), str(H * S)], input=svg.encode(), capture_output=True)
    if r.returncode:
        sys.exit(r.stderr.decode())
    return cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_UNCHANGED)


def base():
    cache = ROOT / "out/.shirt.npz"
    if cache.exists():
        z = np.load(cache)
        return z["shade"], z["mask"], z["neck"], z["src"]
    src = cv2.imread(str(ROOT / "assets/um-round.png"))[Y:Y + H, X:X + W]
    mask = cv2.GaussianBlur(raster(OUTLINE), (0, 0), 3).astype(float)
    mask = np.clip((mask - 120) * 5, 0, 255) / 255

    g = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY).astype(np.float32)
    # Heal the chest crest with the plain fabric just below it
    x0, y0, x1, y1 = 366, 212, 492, 264
    patch = np.zeros_like(g); patch[y0:y1, x0:x1] = 1
    a = cv2.GaussianBlur(patch, (0, 0), 2.5)
    a = np.clip(a * 1.6, 0, 1)
    g = g * (1 - a) + np.roll(g, -62, axis=0) * a
    soft = cv2.GaussianBlur(g, (0, 0), 7)
    fold = cv2.GaussianBlur(cv2.bilateralFilter(g, 11, 9, 5), (0, 0), 2.6)
    # The camo print is strongest on the chest; folds are strongest below it
    k = np.clip((np.arange(H)[:, None] - 230) / 160, 0, 1) * .75 + .15
    g = soft * (1 - k) + fold * k
    g = cv2.resize(g, (W * S, H * S), interpolation=cv2.INTER_CUBIC)
    g = cv2.GaussianBlur(g, (0, 0), 2.2)
    shade = g / np.median(g[mask > .9])
    neck = raster(NECK).astype(float) / 255
    np.savez_compressed(cache, shade=shade, mask=mask, neck=neck, src=src)
    return shade, mask, neck, src


def make(name):
    dst, svg = ROOT / f"out/shirts/{name}.png", ROOT / f"designs/{name}.svg"
    if dst.exists() and dst.stat().st_mtime > max(svg.stat().st_mtime, Path(__file__).stat().st_mtime):
        return dst
    shade, mask, neck, src = base()
    art = svg_png((ROOT / f"designs/{name}.svg").read_text())[:, :, :3].astype(np.float32) / 255
    s = np.clip(shade, .25, 2.4)[..., None]
    low = np.clip(s, 0, 1) ** .75
    out = art * (.30 + .70 * low)
    hi = np.clip(s - 1.15, 0, 1.0) * .17
    out = out + (1 - out) * hi
    # inside of the neck
    lining = np.array([.80, .81, .83]) * (.72 + .28 * np.linspace(0, 1, H * S)[:, None, None] * 6).clip(0, 1)
    out = out * (1 - neck[..., None]) + lining * neck[..., None]
    # the real KEMAS hem tag
    tx, ty, tw, th = 415, 681, 74, 30
    tag = cv2.resize(src[ty:ty + th, tx:tx + tw], None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    out[ty * S:(ty + th) * S, tx * S:(tx + tw) * S] = np.clip(tag * 1.1, 0, 1)
    rgba = np.dstack([np.clip(out, 0, 1), mask]) * 255
    dst.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(dst), rgba.astype(np.uint8))
    return dst


if __name__ == "__main__":
    for n in sys.argv[1:] or sorted(p.stem for p in (ROOT / "designs").glob("*.svg")):
        print(make(n))
