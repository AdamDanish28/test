"""Procedural cinematic environments. Each scene is a list of RGBA layers (far -> near)
saved as PNG, rendered at 2400x1350 so the camera can drift/parallax inside them."""
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
import sys, os

D = sys.argv[1]
OUT = f'{D}/bg'
W, H = 2400, 1350
rng = np.random.default_rng(7)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
Y /= H; X /= W


def noise2(w, h, scale, octaves=5, seed=0, persist=0.5):
    r = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for o in range(octaves):
        gw, gh = max(2, int(w / scale * 2 ** o)), max(2, int(h / scale * 2 ** o))
        g = r.random((gh, gw)).astype(np.float32)
        im = Image.fromarray(g, 'F').resize((w, h), Image.BICUBIC)
        out += amp * np.asarray(im); tot += amp; amp *= persist
    return out / tot


def noise1(n, scale, octaves=5, seed=0):
    return noise2(n, 2, scale, octaves, seed)[0]


def lerp(a, b, t):
    return a + (b - a) * t


def grad(stops, t):
    """stops: list of (pos, (r,g,b)) ; t array -> rgb"""
    t = np.clip(t, 0, 1)
    out = np.zeros(t.shape + (3,), np.float32)
    ps = [p for p, _ in stops]; cs = [np.array(c, np.float32) for _, c in stops]
    for i in range(3):
        out[..., i] = np.interp(t, ps, [c[i] for c in cs])
    return out


def glow(cx, cy, r, power=2.0, asp=1.0):
    d = np.sqrt(((X - cx) * W / asp) ** 2 + ((Y - cy) * H) ** 2) / r
    return 1 / (1 + d ** power)


def save(name, arr, alpha=None):
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    if alpha is None:
        Image.fromarray(arr, 'RGB').save(f'{OUT}/{name}.png')
    else:
        a = (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
        Image.fromarray(np.dstack([arr, a]), 'RGBA').save(f'{OUT}/{name}.png')


def blur(arr, r):
    from scipy.ndimage import gaussian_filter
    sig = (r, r) if arr.ndim == 2 else (r, r, 0)
    return gaussian_filter(arr.astype(np.float32), sig)


# ---------------------------------------------------------------- 1. ABOVE THE CLOUDS (sunrise)
def clouds():
    sky = grad([(0, (28, 52, 110)), (0.35, (90, 120, 190)), (0.55, (225, 150, 130)), (0.68, (245, 190, 145)), (1, (240, 200, 170))], Y)
    sun = glow(0.62, 0.55, 60, 2.2)
    sky += np.array([255, 200, 140]) * sun[..., None] * 0.9
    sky += np.array([255, 150, 90]) * glow(0.62, 0.55, 420, 1.6)[..., None] * 0.3
    save('clouds_sky', sky)
    # cloud sea layers: brightness from fbm, density thresholded, lit from sun side
    for li, (base, sc, seed, tint) in enumerate([(0.58, 260, 1, (235, 180, 160)), (0.70, 380, 2, (245, 200, 185)), (0.83, 520, 3, (250, 215, 200))]):
        n = noise2(W, H, sc, 6, seed)
        ridge = base + (noise1(W, 500, 4, seed + 10)[None, :] - 0.5) * 0.12
        dens = np.clip((Y - ridge) * 9 + (n - 0.5) * 3.2, 0, 1)
        dens = blur(dens, 2)
        shade = np.clip(0.72 + (n - 0.45) * 1.6 + (Y - ridge) * -0.45, 0.42, 1.0)
        col = np.array(tint, np.float32) * shade[..., None]
        col = lerp(col, np.array([175, 160, 200], np.float32), np.clip((Y - ridge) * 1.2, 0, 0.35)[..., None])
        col += np.array([255, 160, 110]) * glow(0.62, 0.55, 600, 1.5)[..., None] * 0.25
        save(f'clouds_l{li}', col, dens)
    # wispy foreground cloud for fly-through
    n = noise2(W, H, 300, 6, 9)
    dens = np.clip((n - 0.48) * 4.5, 0, 1) * np.clip(1 - np.abs(Y - 0.5) * 1.3, 0, 1)
    save('clouds_fg', np.full((H, W, 3), 255.0) * 0.97, blur(dens, 6))


# ---------------------------------------------------------------- 2. GOLDEN HILLS
def hills():
    sky = grad([(0, (60, 80, 140)), (0.3, (170, 140, 170)), (0.5, (250, 175, 120)), (0.62, (255, 210, 150)), (1, (255, 220, 170))], Y)
    sky += np.array([255, 210, 150]) * glow(0.5, 0.5, 50, 2.4)[..., None] * 1.5
    sky += np.array([255, 160, 90]) * glow(0.5, 0.52, 500, 1.6)[..., None] * 0.5
    # high streak clouds
    n = noise2(W, H, 400, 5, 21)
    streak = np.clip((n - 0.5) * 3, 0, 1) * np.clip(1 - Y * 2.2, 0, 1)
    streak = np.asarray(Image.fromarray(streak.astype(np.float32), 'F').resize((W // 6, H)).resize((W, H), Image.BICUBIC))
    sky = lerp(sky, np.array([255, 190, 170], np.float32), streak[..., None] * 0.6)
    save('hills_sky', sky)
    layers = [(0.52, 0.06, (150, 110, 140), 11, 0.55), (0.60, 0.08, (115, 85, 110), 12, 0.42),
              (0.70, 0.10, (75, 60, 75), 13, 0.28), (0.82, 0.12, (38, 32, 38), 14, 0.0)]
    for li, (base, amp, col, seed, fog) in enumerate(layers):
        ridge = base - noise1(W, 700 - li * 120, 5, seed) * amp * 2 + amp
        a = np.clip((Y - ridge[None, :]) * H / 2.0, 0, 1)
        c = np.array(col, np.float32)[None, None, :] * (1 + (noise2(W, H, 90, 4, seed + 5)[..., None] - 0.5) * 0.25)
        # rim light along the ridge from the sun
        rim = np.exp(-np.clip((Y - ridge[None, :]) * H, 0, None) / 6) * a
        c = c + np.array([255, 190, 110]) * rim[..., None] * (0.7 - li * 0.12)
        # atmospheric fog toward the bottom of each layer (valley mist)
        mist = np.clip((Y - ridge[None, :]) * 4, 0, 1) * fog
        c = lerp(c, np.array([250, 195, 150], np.float32), mist[..., None] * 0.7)
        save(f'hills_l{li}', c, a)
    # god-ray fog overlay
    n = np.asarray(Image.fromarray(noise2(W // 6, H, 300, 4, 30), 'F').resize((W, H), Image.BICUBIC))
    save('hills_fog', np.full((H, W, 3), [255, 215, 170], np.float32), np.clip((n - 0.45) * 2, 0, 1) * np.clip((Y - 0.5) * 3, 0, 1) * 0.45)


# ---------------------------------------------------------------- 3. SUNSET BEACH
def beach():
    hz = 0.5
    sky = grad([(0, (40, 45, 110)), (0.25, (130, 80, 140)), (0.42, (245, 120, 90)), (0.5, (255, 190, 110))], Y / hz * 0.5)
    sky += np.array([255, 220, 160]) * glow(0.5, hz - 0.035, 70, 3.0)[..., None] * 1.6
    sky += np.array([255, 120, 70]) * glow(0.5, hz, 600, 1.4)[..., None] * 0.6
    n = noise2(W, H, 350, 5, 41)
    cl = np.clip((n - 0.52) * 3.5, 0, 1) * np.clip(1 - np.abs(Y - 0.22) * 4, 0, 1)
    cl = np.asarray(Image.fromarray(cl.astype(np.float32), 'F').resize((W // 5, H)).resize((W, H), Image.BICUBIC))
    sky = lerp(sky, np.array([255, 130, 120], np.float32) * 0.85, cl[..., None] * 0.8)
    # sea
    sea_t = (Y - hz) / (1 - hz)
    sea = grad([(0, (230, 120, 90)), (0.25, (120, 70, 100)), (1, (25, 30, 60))], sea_t * 2)
    # sun reflection column with horizontal shimmer
    shimmer = np.random.default_rng(42).random((H // 5, W // 40)).astype(np.float32)
    shimmer = np.asarray(Image.fromarray(shimmer, 'F').resize((W, H), Image.BICUBIC))
    col = np.exp(-((X - 0.5) * W / (60 + sea_t * 500)) ** 2)
    refl = col * np.clip((shimmer - 0.5) * 3, 0, 1) + col * 0.15
    sea += np.array([255, 200, 140]) * refl[..., None] * 1.1
    img = np.where((Y < hz)[..., None], sky, sea)
    save('beach_far', img)
    # sand foreground with wet sheen and foam line
    sand_top = 0.74 + (noise1(W, 600, 4, 43) - 0.5) * 0.05
    a = np.clip((Y - sand_top[None, :]) * H / 3, 0, 1)
    sn = noise2(W, H, 25, 4, 44)
    sand = grad([(0, (210, 150, 120)), (0.4, (170, 115, 90)), (1, (95, 65, 55))], (Y - 0.74) / 0.26)
    sand *= (0.9 + sn[..., None] * 0.2)
    wet = np.clip(1 - (Y - sand_top[None, :]) * 12, 0, 1) * a
    sand = lerp(sand, np.array([240, 160, 120], np.float32), wet[..., None] * 0.5)
    sand += np.array([255, 170, 110]) * (glow(0.5, 0.8, 500, 1.5) * 0.5)[..., None]
    foam = np.exp(-((Y - sand_top[None, :] + 0.004) * H / 3) ** 2) * np.clip((noise2(W, H, 40, 3, 45) - 0.35) * 3, 0, 1)
    save('beach_sand', sand, a)
    save('beach_foam', np.full((H, W, 3), [255, 235, 220], np.float32), foam * 0.85)


# ---------------------------------------------------------------- 4. LIGHT ROOM (hanging shots)
def room():
    wall = grad([(0, (52, 40, 36)), (0.6, (88, 66, 54)), (1, (60, 46, 40))], Y)
    wall *= (0.94 + noise2(W, H, 40, 4, 51)[..., None] * 0.12)
    # warm window light patch with blind shadows (like the product-shot reference)
    win = np.clip(1 - np.abs((X - 0.68) * 2.4 + (Y - 0.45) * 0.5), 0, 1) * np.clip(1 - np.abs(Y - 0.45) * 1.6, 0, 1)
    slats = 0.35 + 0.65 * (np.sin((Y * 26 + X * 6) * np.pi) > -0.3).astype(np.float32)
    slats = blur(slats, 3)
    lit = blur(np.clip(win * 2, 0, 1) * slats, 6)
    wall += np.array([255, 175, 105]) * lit[..., None] * 0.6
    wall += np.array([255, 150, 90]) * glow(0.68, 0.42, 700, 1.6)[..., None] * 0.35
    # wooden floor
    fl = Y > 0.86
    wood = grad([(0, (90, 58, 40)), (1, (45, 28, 20))], (Y - 0.86) / 0.14)
    wood *= (0.85 + np.asarray(Image.fromarray(noise2(W, H, 30, 3, 52), 'F').resize((W // 20, H)).resize((W, H)))[..., None] * 0.3)
    img = np.where(fl[..., None], wood, wall)
    save('room', img)
    # light shafts overlay (additive)
    sh = np.clip(np.sin((X * 14 - Y * 5) * np.pi), 0, 1) ** 4
    sh = blur(sh * np.clip(1 - np.abs((X - 0.55) * 2.0 + (Y - 0.4) * 0.8), 0, 1), 14)
    save('room_shafts', np.full((H, W, 3), [255, 190, 120], np.float32), sh * 0.55)


# ---------------------------------------------------------------- 5. NIGHT GOLD (studio / bokeh)
def night():
    bg = grad([(0, (6, 8, 16)), (0.6, (14, 14, 22)), (1, (4, 4, 8))], Y)
    bg += np.array([60, 50, 30]) * glow(0.5, 0.45, 700, 1.4)[..., None] * 0.7
    img = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8))
    bok = Image.new('RGB', (W, H), 0); d = ImageDraw.Draw(bok)
    for _ in range(140):
        x, y = rng.uniform(0, W), rng.uniform(0, H); r = rng.uniform(10, 55)
        k = rng.uniform(0.2, 0.75); c = tuple(int(v * k) for v in (255, 190, 100))
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    bok = bok.filter(ImageFilter.GaussianBlur(5))
    out = np.asarray(img).astype(np.float32) + np.asarray(bok).astype(np.float32) * 0.6
    # spotlight cone + floor
    cone = np.clip(1 - np.abs(X - 0.5) * W / (120 + Y * 700), 0, 1) * np.clip(Y * 1.3, 0, 1)
    out += np.array([255, 225, 170]) * blur(cone, 20)[..., None] * 0.25
    save('night', out)


# ---------------------------------------------------------------- 6. STUDIO WHITE-BLUE (for data science / clean)
def studio():
    bg = grad([(0, (18, 26, 48)), (0.7, (30, 50, 90)), (1, (10, 14, 30))], Y)
    bg += np.array([90, 140, 255]) * glow(0.5, 0.5, 600, 1.5)[..., None] * 0.6
    # digital grid floor
    g = np.zeros((H, W), np.float32)
    yy = np.clip((Y - 0.62) / 0.38, 1e-3, 1)
    gx = np.abs(np.sin((X - 0.5) / yy * 18 * np.pi)) ** 60
    gy = np.abs(np.sin(1 / yy * 3 * np.pi)) ** 40
    g = np.clip(gx + gy, 0, 1) * (Y > 0.62) * yy
    bg += np.array([90, 170, 255]) * blur(g, 1.2)[..., None] * 0.8
    for _ in range(90):
        pass
    save('studio', bg)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    which = sys.argv[2:] or ['clouds', 'hills', 'beach', 'room', 'night', 'studio']
    for w in which:
        globals()[w](); print('done', w)
