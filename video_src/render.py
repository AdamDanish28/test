"""KEMAS apparel — cinematic jersey film. Renders 1920x1080 frames to stdout (raw rgb24)."""
import numpy as np, sys, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from functools import lru_cache

D = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1920, 1080, 30
BAR = 138                         # 2.39:1 letterbox inside 16:9
DUR = 26.0
BEAT = 0.7445
HIT = [0.36, 3.70, 6.69, 9.68, 12.66, 15.63, 18.61, 21.61]
DROP0, DROP1 = 9.68, 18.61
DROP_BEATS = [DROP0 + i * (DROP1 - DROP0) / 12 for i in range(13)]
SONG_END = 23.15

# ------------------------------------------------------------------ easing
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def ease_out(x, p=3): x = clamp(x); return 1 - (1 - x) ** p
def ease_in(x, p=3): x = clamp(x); return x ** p
def lerp(a, b, t): return a + (b - a) * t
def win(t, a, b, fi=0.3, fo=0.3):
    if t < a or t > b: return 0.0
    return clamp((t - a) / fi if fi else 1) * clamp((b - t) / fo if fo else 1)

# ------------------------------------------------------------------ assets
def load(name): return Image.open(f'{D}/bg/{name}.png').convert('RGBA')
BG = {}
def bg(name, blur=0):
    k = (name, blur)
    if k not in BG:
        im = load(name)
        if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
        BG[k] = im
    return BG[k]

SHIRT = {i: Image.open(f'{D}/cut/{i}.png').convert('RGBA') for i in range(1, 14)}
PAIR = {2: 1, 3: 12, 4: 10, 5: 11, 6: 7, 13: 8, 9: 9}           # front -> back
LOGO = Image.open(f'{D}/cut/logo.png').convert('RGBA')
FONT = {'cinzel': f'{D}/fonts/Cinzel.ttf', 'bebas': f'{D}/fonts/Bebas.ttf', 'mont': f'{D}/fonts/Montserrat.ttf'}

@lru_cache(None)
def font(name, size, weight=None):
    f = ImageFont.truetype(FONT[name], size)
    if weight is not None:
        try: f.set_variation_by_axes([weight])
        except Exception: pass
    return f

HANG_PAD = 0.16
@lru_cache(None)
def hanger_img(i):
    """shirt with a wire hook coming out of the collar; anchor = top-center"""
    s = SHIRT[i]; w, h = s.size; pad = int(h * HANG_PAD)
    im = Image.new('RGBA', (w, h + pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = w // 2; lw = max(4, w // 140)
    col = (205, 200, 190, 255)
    d.line([(cx, pad + int(h * 0.04)), (cx, int(pad * 0.42))], fill=col, width=lw)
    r = int(pad * 0.22)
    d.arc([cx - 2 * r, 4, cx, 4 + 2 * r], start=-10, end=200, fill=col, width=lw)
    d.line([(cx, 4 + r), (cx, int(pad * 0.42))], fill=col, width=lw)
    im.alpha_composite(s, (0, pad))
    return im

# ------------------------------------------------------------------ geometry
def persp_coeffs(dst, src):
    A = []; B = []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

def rot(px, py, ox, oy, a):
    c, s = math.cos(a), math.sin(a)
    return ox + (px - ox) * c - (py - oy) * s, oy + (px - ox) * s + (py - oy) * c

# ------------------------------------------------------------------ the 3D-ish shirt
def shirt(canvas, front, back=None, cx=960, cy=540, height=640, theta=0.0, roll=0.0,
          hang=False, light=(255, 210, 160), rim=0.6, light_dir=1.0, tint=(1, 1, 1),
          shadow=None, reflect=None, blur=0, alpha=1.0, mblur=0, sheen=0.35):
    """theta in degrees about vertical axis (0 = front facing camera)."""
    th = math.radians(theta)
    c = math.cos(th)
    use_back = c < 0 and back is not None
    idx = back if use_back else front
    src = hanger_img(idx) if hang else SHIRT[idx]
    sw, sh = src.size
    # pre-scale the source close to target size (speed + quality)
    sc = height / sh * 1.05
    if sc < 1:
        src = src.resize((max(2, int(sw * sc)), max(2, int(sh * sc))), Image.LANCZOS); sw, sh = src.size
    arr = np.asarray(src).astype(np.float32)
    rgb, a = arr[..., :3], arr[..., 3:] / 255
    xn = np.linspace(0, 1, sw, dtype=np.float32)[None, :, None]
    if use_back: xn = 1 - xn
    # turntable shading + moving specular sheen + rim light
    shade = 0.62 + 0.38 * abs(c)
    sheen_pos = 0.5 + math.sin(th) * 0.75
    band = np.exp(-((xn - sheen_pos) / 0.16) ** 2) * sheen * (0.4 + 0.6 * abs(c))
    L = np.array(light, np.float32)[None, None, :]
    rgb = rgb * shade * np.array(tint, np.float32)[None, None, :] + L * band
    # rim: inner edge glow on the light side
    am = Image.fromarray((a[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(2, sw / 90)))
    edge = np.clip(a[..., 0] - np.asarray(am, np.float32) / 255, 0, 1)[..., None] * 2.2
    side = np.clip(0.5 + (xn - 0.5) * light_dir * 2.0, 0, 1)
    rgb = rgb + L * edge * side * rim
    out = np.dstack([np.clip(rgb, 0, 255), a * 255 * alpha]).astype(np.uint8)
    src = Image.fromarray(out, 'RGBA')

    # corners in object space (anchor at center, or top-center when hanging)
    w = height * sw / sh
    ay = 0.0 if hang else 0.5
    ys = [-ay * height, (1 - ay) * height]
    f = height * 2.6
    pts = []
    for (sx, sy) in [(0, 0), (sw, 0), (sw, sh), (0, sh)]:
        ox = (sx / sw - 0.5) * w
        if use_back: ox = -ox
        oy = ys[0] + sy / sh * height
        x3, z3 = ox * c, ox * math.sin(th)
        p = f / (f + z3)
        px, py = cx + x3 * p, cy + oy * p
        px, py = rot(px, py, cx, cy, math.radians(roll))
        pts.append((px, py))
    if abs(c) < 0.03:
        return
    x0, y0 = int(min(p[0] for p in pts)) - 2, int(min(p[1] for p in pts)) - 2
    x1, y1 = int(max(p[0] for p in pts)) + 2, int(max(p[1] for p in pts)) + 2
    bw, bh = x1 - x0, y1 - y0
    if bw < 2 or bh < 2: return
    dst = [(px - x0, py - y0) for px, py in pts]
    co = persp_coeffs(dst, [(0, 0), (sw, 0), (sw, sh), (0, sh)])
    lay = src.transform((bw, bh), Image.PERSPECTIVE, co, Image.BICUBIC)
    if mblur > 1:
        k = int(mblur)
        lay = lay.resize((max(2, bw // k), bh), Image.BILINEAR).resize((bw, bh), Image.BILINEAR)
    if blur: lay = lay.filter(ImageFilter.GaussianBlur(blur))
    if shadow is not None:                        # (ground_y, strength, spread)
        gy, st, spread = shadow
        sw2 = int(bw * 0.9 * spread) + 20; shh = int(sw2 * 0.12) + 6
        sl = Image.new('L', (sw2 + 80, shh + 80), 0)
        ImageDraw.Draw(sl).ellipse([40, 40, 40 + sw2, 40 + shh], fill=int(255 * st))
        sl = sl.filter(ImageFilter.GaussianBlur(18 + 20 * (spread - 0.6)))
        black = Image.new('RGBA', sl.size, (20, 10, 10, 0)); black.putalpha(sl)
        canvas.alpha_composite(black, (int(cx - sl.size[0] / 2), int(gy - sl.size[1] / 2)))
    if reflect is not None:                       # (floor_y, strength)
        fy, st = reflect
        rf = lay.transpose(Image.FLIP_TOP_BOTTOM)
        g = np.linspace(st, 0, bh, dtype=np.float32) ** 1.5
        ra = (np.asarray(rf.getchannel('A'), np.float32) * g[:, None]).astype(np.uint8)
        rf.putalpha(Image.fromarray(ra))
        ry = int(2 * fy - y1)
        canvas.alpha_composite(rf, (x0, ry)) if 0 <= x0 and ry < H else paste_safe(canvas, rf, x0, ry)
    paste_safe(canvas, lay, x0, y0)

def paste_safe(canvas, lay, x, y):
    cw, ch = canvas.size; lw, lh = lay.size
    sx0, sy0 = max(0, -x), max(0, -y)
    sx1, sy1 = min(lw, cw - x), min(lh, ch - y)
    if sx1 <= sx0 or sy1 <= sy0: return
    canvas.alpha_composite(lay.crop((sx0, sy0, sx1, sy1)), (x + sx0, y + sy0))

# ------------------------------------------------------------------ background camera
def layers(names, cx=0, cy=0, zoom=1.0, depths=None, blur=0, rot_deg=0.0):
    """composite bg layers with parallax. cx,cy: camera offset in bg px; zoom >= 1"""
    out = None
    depths = depths or [i / max(1, len(names) - 1) for i in range(len(names))]
    for n, d in zip(names, depths):
        im = bg(n, blur)
        z = 1.0 + (zoom - 1.0) * (0.4 + 0.6 * d)
        vis_w = 2000 / z; k = vis_w / W
        mx = 1200 + cx * (0.3 + 0.7 * d); my = 675 + cy * (0.3 + 0.7 * d)
        a = math.radians(rot_deg)
        ca, sa = math.cos(a) * k, math.sin(a) * k
        # input = M * (out - center) + m
        data = (ca, -sa, mx - ca * W / 2 + sa * H / 2, sa, ca, my - sa * W / 2 - ca * H / 2)
        lay = im.transform((W, H), Image.AFFINE, data, Image.BILINEAR)
        if out is None: out = lay
        else: out.alpha_composite(lay)
    return out

# ------------------------------------------------------------------ particles
DOT = {}
def dot(r, col):
    k = (r, col)
    if k not in DOT:
        s = int(r * 6) + 4
        im = Image.new('L', (s, s), 0)
        ImageDraw.Draw(im).ellipse([s / 2 - r, s / 2 - r, s / 2 + r, s / 2 + r], fill=255)
        im = im.filter(ImageFilter.GaussianBlur(r * 0.9))
        c = Image.new('RGBA', (s, s), col + (0,)); c.putalpha(im); DOT[k] = c
    return DOT[k]

PRNG = np.random.default_rng(3)
PARTS = PRNG.random((90, 6))
def particles(canvas, t, col=(255, 210, 150), n=60, speed=(8, -14), size=(1.5, 4), alpha=1.0, seed=0):
    P = np.roll(PARTS, seed, axis=0)[:n]
    for p in P:
        x = (p[0] * W + t * speed[0] * (0.5 + p[2]) + math.sin(t * 0.9 + p[3] * 6) * 25) % W
        y = (p[1] * H + t * speed[1] * (0.5 + p[2])) % H
        r = round(size[0] + (size[1] - size[0]) * p[4])
        tw = 0.5 + 0.5 * math.sin(t * 2.5 + p[5] * 20)
        d = dot(r, col)
        if alpha * tw < 0.05: continue
        dd = d.copy(); dd.putalpha(d.getchannel('A').point(lambda v, m=alpha * tw: int(v * m)))
        paste_safe(canvas, dd, int(x), int(y))

# ------------------------------------------------------------------ text
@lru_cache(None)
def text_img(txt, fname, size, track=0, color=(255, 255, 255), weight=None, glow=0, glow_col=None):
    f = font(fname, size, weight)
    widths = [f.getlength(ch) for ch in txt]
    tw = int(sum(widths) + track * (len(txt) - 1)) + 40
    asc, desc = f.getmetrics(); th = asc + desc + 40
    im = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = 20
    for ch, w in zip(txt, widths):
        d.text((x, 20), ch, font=f, fill=color + (255,)); x += w + track
    if glow:
        g = im.getchannel('A').filter(ImageFilter.GaussianBlur(glow))
        gl = Image.new('RGBA', im.size, (glow_col or color) + (0,)); gl.putalpha(g.point(lambda v: min(255, v * 2)))
        gl.alpha_composite(im); im = gl
    return im

def put_text(canvas, txt, fname, size, cx, cy, alpha=1.0, track=0, color=(255, 255, 255), weight=None,
             scale=1.0, blur=0, glow=0, glow_col=None):
    if alpha <= 0.01: return
    im = text_img(txt, fname, size, track, color, weight, glow, glow_col)
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if blur > 0.3: im = im.filter(ImageFilter.GaussianBlur(blur))
    if alpha < 1:
        im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    paste_safe(canvas, im, int(cx - im.width / 2), int(cy - im.height / 2))

def cine_title(canvas, txt, t, a, b, cy=540, size=70, sub=None, color=(255, 246, 230), track0=8, track1=22):
    """elegant tracking-out title with blur-in"""
    if t < a - 0.01 or t > b + 0.01: return
    p = clamp((t - a) / (b - a))
    al = win(t, a, b, 0.45, 0.4)
    tr = lerp(track0, track1, ease_out(p, 2))
    put_text(canvas, txt, 'cinzel', size, 960, cy, al, int(tr), color, weight=600,
             blur=(1 - ease_out(clamp((t - a) / 0.5))) * 6, glow=6, glow_col=(255, 190, 120))
    if sub:
        put_text(canvas, sub, 'mont', int(size * 0.34), 960, cy + size * 0.95, al * 0.9, int(tr * 0.35) + 4,
                 (255, 235, 210), weight=500)

def slam(canvas, txt, t, t0, dur, cy=540, size=230, color=(255, 255, 255), glow_col=(255, 200, 120), sub=None):
    u = t - t0
    if u < 0 or u > dur: return
    s = lerp(1.35, 1.0, ease_out(u / 0.18, 3)) + u * 0.06
    al = clamp(u / 0.06) * clamp((dur - u) / 0.15)
    put_text(canvas, txt, 'bebas', size, 960, cy, al, 14, color, scale=s, glow=10, glow_col=glow_col,
             blur=max(0, (0.1 - u) * 40))
    if sub:
        put_text(canvas, sub, 'mont', 34, 960, cy + size * 0.55, al * clamp((u - 0.12) / 0.12), 10,
                 (255, 240, 220), weight=600)

# ================================================================== SHOTS
GOLD = (255, 205, 140)

def sh_clouds_open(t):
    u = t
    cam_x = lerp(-160, 120, ease_io(u / 3.7)); zoom = 1.0 + 0.10 * ease_io(u / 3.7)
    cv = layers(['clouds_sky', 'clouds_l0', 'clouds_l1'], cam_x, lerp(40, -30, u / 3.7), zoom, [0, 0.4, 0.7])
    # shirt rising out of the cloud sea, far away, slowly turning
    r = ease_out(clamp((u - 1.7) / 1.8), 2)
    if r > 0:
        shirt(cv, 13, 8, 1090 + cam_x * -0.3, lerp(1050, 560, r), lerp(330, 500, r), theta=lerp(-35, -8, r),
              roll=lerp(4, -1, r), light=(255, 205, 160), rim=0.9, light_dir=-1, tint=(1.02, 0.95, 0.92), alpha=clamp(r * 1.6))
    fg = layers(['clouds_l2'], cam_x, lerp(40, -30, u / 3.7), zoom, [1.0])
    cv.alpha_composite(fg)
    # fly-through wisps
    wisp = layers(['clouds_fg'], cam_x * 3 + u * 260, 0, 1.2 + u * 0.08, [1.0])
    wa = np.asarray(wisp.getchannel('A'), np.float32) * (0.55 * (1 - ease_io(u / 2.2)))
    wisp.putalpha(Image.fromarray(wa.astype(np.uint8))); cv.alpha_composite(wisp)
    particles(cv, t, (255, 230, 200), 30, (20, -6), (1.5, 3), 0.6)
    shade = Image.new('RGBA', (W, H), (25, 15, 30, int(70 * win(u, 0.4, 2.7, 0.6, 0.6))))
    cv.alpha_composite(shade)
    put_text(cv, 'K E M A S', 'cinzel', 120, 960, 470, win(u, 0.55, 2.55, 0.6, 0.5), int(lerp(30, 55, ease_out(u / 2.6))),
             (255, 250, 240), weight=700, glow=14, glow_col=(120, 50, 40), blur=(1 - ease_out(clamp((u - 0.5) / 0.7))) * 8)
    put_text(cv, 'A P P A R E L   P R E S E N T S', 'mont', 28, 960, 575, win(u, 0.95, 2.55, 0.6, 0.5), 8, (255, 240, 225), weight=600,
             glow=10, glow_col=(70, 35, 30))
    return cv

def sh_room(t, start=3.70, front=13, bgshirt=4, title=True, dur=2.99):
    u = t - start
    p = u / dur
    cam_x = lerp(-90, 60, ease_io(p)); zoom = lerp(1.02, 1.12, ease_io(p))
    cv = layers(['room'], cam_x, 0, zoom, [0.3], blur=2)
    # background hanging shirt, out of focus
    rail_y = BAR + 60
    d = ImageDraw.Draw(cv)
    shirt(cv, bgshirt, PAIR.get(bgshirt), 470 - cam_x * 0.4, rail_y + 8, 560, theta=lerp(28, 18, p) + math.sin(u * 1.3) * 3,
          roll=math.sin(u * 1.1 + 1) * 1.2, hang=True, light=(255, 180, 110), tint=(0.62, 0.55, 0.52), rim=0.5, blur=5, sheen=0.15)
    # rail
    d.rectangle([0, rail_y - 6, W, rail_y + 6], fill=(40, 32, 28, 255))
    d.line([(0, rail_y - 5), (W, rail_y - 5)], fill=(150, 120, 95, 255), width=2)
    # hero hanging shirt — slow turn + pendulum sway
    shirt(cv, front, PAIR.get(front), 1080 - cam_x * 0.8, rail_y + 2, 760 * zoom ** 0.5,
          theta=lerp(-32, 22, ease_io(p)) + math.sin(u * 1.7) * 4, roll=math.sin(u * 2.1) * 2.2,
          hang=True, light=(255, 190, 120), rim=1.0, light_dir=1, tint=(1.04, 0.97, 0.9), sheen=0.4)
    shafts = layers(['room_shafts'], cam_x * 1.4, 0, zoom, [1.0])
    sa = np.asarray(shafts.getchannel('A'), np.float32) * (0.85 + 0.15 * math.sin(u * 2))
    shafts.putalpha(Image.fromarray(sa.astype(np.uint8)))
    cv = Image.alpha_composite(cv, shafts)
    particles(cv, t, (255, 215, 160), 70, (6, -10), (1.2, 3.2), 0.9, seed=11)
    if title:
        cine_title(cv, 'EVERY THREAD TELLS A STORY', u, 0.75, 2.75, cy=H - BAR - 95, size=52)
    return cv

def sh_hills(t, start=6.69, dur=2.99):
    u = t - start; p = u / dur
    cam_y = lerp(60, -40, ease_io(p)); cam_x = lerp(80, -80, ease_io(p))
    # build-up: accelerating push-in in the last second
    push = ease_in(clamp((u - 2.0) / 0.99), 3)
    zoom = lerp(1.0, 1.08, p) + push * 0.35
    cv = layers(['hills_sky', 'hills_l0', 'hills_l1', 'hills_l2'], cam_x, cam_y, zoom, [0, 0.25, 0.45, 0.65], blur=1)
    th = lerp(-40, 200, ease_io(clamp(u / 2.6)))         # front -> back reveal
    hgt = 600 * (1 + push * 0.5)
    bob = math.sin(u * 2.2) * 10
    shirt(cv, 2, 1, 980 + cam_x * -0.2, 520 + bob - push * 30, hgt, theta=th, roll=math.sin(u * 1.4) * 2.5,
          light=(255, 200, 140), rim=1.1, light_dir=-1 if th < 90 else 1, tint=(1.03, 0.96, 0.9),
          mblur=0)
    near = layers(['hills_l3', 'hills_fog'], cam_x, cam_y, zoom, [0.85, 1.0])
    cv.alpha_composite(near)
    particles(cv, t, (255, 220, 170), 40, (14, -8), (1.2, 3), 0.7, seed=23)
    cine_title(cv, 'DESIGNED FOR YOUR TEAM', u, 0.4, 2.3, cy=H - BAR - 95, size=52)
    return cv

# ---- drop shots: one per beat
def drop_shot(t, k):
    t0 = DROP_BEATS[k]; u = t - t0
    punch = 1 + 0.10 * math.exp(-u * 9)
    spec = DROP_SPECS[k]
    return spec(t, u, punch)

def d_night(front, back, spin_in=False, ang=0, low=False):
    def f(t, u, punch):
        zoom = 1.06 * punch + u * 0.05
        cv = layers(['night'], u * 60 - 40, 0, zoom, [0.6])
        floor = 900
        th = ang + (lerp(540, 0, ease_out(u / 0.55, 3)) if spin_in else lerp(-14, 14, u / BEAT))
        mb = 3 if spin_in and u < 0.35 else 0
        hgt = (700 if not low else 760) * punch
        shirt(cv, front, back, 960, 500 + (40 if low else 0), hgt, theta=th, light=(255, 215, 150), rim=1.2,
              light_dir=1, reflect=(floor - 40, 0.28), mblur=mb, sheen=0.5)
        particles(cv, t, GOLD, 40, (0, -30), (1.2, 3), 0.8, seed=31)
        return cv
    return f

def d_beach(front, back, ang0=-20, ang1=20, roll=0):
    def f(t, u, punch):
        zoom = 1.0 * punch + u * 0.06
        bob = math.sin(u * 3) * 6
        hgt = 600 * punch
        out = layers(['beach_far', 'beach_sand', 'beach_foam'], lerp(-60, 60, u / BEAT), 150, zoom, [0.3, 0.9, 0.9], blur=1)
        shirt(out, front, back, 960, 470 + bob, hgt, theta=lerp(ang0, ang1, ease_out(u / BEAT, 2)), roll=roll,
              light=(255, 180, 120), rim=1.3, light_dir=-1, tint=(1.03, 0.93, 0.88), shadow=(860, 0.6, 0.9))
        particles(out, t, (255, 200, 160), 25, (25, -5), (1.2, 2.5), 0.5, seed=41)
        return out
    return f

def d_studio(front, back, spin=False):
    def f(t, u, punch):
        zoom = 1.04 * punch + u * 0.05
        cv = layers(['studio'], lerp(40, -40, u / BEAT), 0, zoom, [0.6])
        th = lerp(-180, 0, ease_out(u / 0.5, 3)) if spin else lerp(-20, 18, u / BEAT)
        shirt(cv, front, back, 960, 500, 700 * punch, theta=th, light=(170, 210, 255), rim=1.3, light_dir=1,
              reflect=(880, 0.3), mblur=3 if spin and u < 0.3 else 0, sheen=0.45)
        particles(cv, t, (150, 200, 255), 35, (0, -25), (1.2, 2.8), 0.8, seed=51)
        return cv
    return f

def d_clouds(front, back, ang0, ang1):
    def f(t, u, punch):
        zoom = 1.05 * punch + u * 0.05
        cv = layers(['clouds_sky', 'clouds_l0', 'clouds_l1'], lerp(80, -40, u / BEAT), -60, zoom, [0, 0.4, 0.7], blur=2)
        shirt(cv, front, back, 960, 500 + math.sin(u * 3) * 8, 680 * punch, theta=lerp(ang0, ang1, ease_out(u / BEAT, 2)),
              roll=lerp(-3, 2, u / BEAT), light=(255, 215, 180), rim=1.1, light_dir=1, tint=(1.03, 0.98, 0.96))
        fg = layers(['clouds_l2'], lerp(80, -40, u / BEAT) * 1.5, -60, zoom, [1.0], blur=1)
        cv.alpha_composite(fg)
        return cv
    return f

def d_hills(front, back, ang0, ang1):
    def f(t, u, punch):
        zoom = 1.05 * punch + u * 0.05
        cv = layers(['hills_sky', 'hills_l0', 'hills_l1', 'hills_l2'], lerp(-60, 60, u / BEAT), 0, zoom, [0, .25, .45, .65], blur=2)
        shirt(cv, front, back, 960, 520, 680 * punch, theta=lerp(ang0, ang1, ease_out(u / BEAT, 2)),
              light=(255, 195, 130), rim=1.2, light_dir=-1, tint=(1.03, 0.95, 0.88))
        near = layers(['hills_l3', 'hills_fog'], lerp(-60, 60, u / BEAT), 0, zoom, [0.85, 1.0])
        cv.alpha_composite(near)
        return cv
    return f

def d_room(front, back, ang0, ang1):
    def f(t, u, punch):
        return sh_room_drop(t, u, punch, front, back, ang0, ang1)
    return f

def sh_room_drop(t, u, punch, front, back, ang0, ang1):
    zoom = 1.06 * punch + u * 0.05
    cv = layers(['room'], lerp(-40, 40, u / BEAT), 0, zoom, [0.3], blur=2)
    rail_y = BAR + 60
    ImageDraw.Draw(cv).rectangle([0, rail_y - 6, W, rail_y + 6], fill=(40, 32, 28, 255))
    shirt(cv, front, back, 960, rail_y + 2, 780 * punch, theta=lerp(ang0, ang1, ease_out(u / BEAT, 2)),
          roll=math.sin(u * 5) * 3 * math.exp(-u * 2), hang=True, light=(255, 190, 120), rim=1.0, light_dir=1,
          tint=(1.03, 0.97, 0.9))
    shafts = layers(['room_shafts'], 0, 0, zoom, [1.0]); cv.alpha_composite(shafts)
    particles(cv, t, (255, 215, 160), 50, (6, -10), (1.2, 3.2), 0.9, seed=11)
    return cv

DROP_SPECS = [
    d_night(3, 12, spin_in=True),
    d_night(12, 3, ang=180, low=True),
    d_beach(5, 11, -25, 15),
    d_beach(11, 5, 200, 165, roll=-3),
    d_studio(6, 7, spin=True),
    d_studio(7, 6, spin=False),
    d_clouds(2, 1, -25, 20),
    d_clouds(1, 2, 160, 200),
    d_hills(4, 10, -30, 15),
    d_hills(10, 4, 165, 200),
    d_room(8, 13, 200, 160),
    d_room(9, 9, 15, -15),
]

def sh_drop(t):
    k = min(11, int((t - DROP0) / ((DROP1 - DROP0) / 12)))
    cv = drop_shot(t, k)
    u = t - DROP_BEATS[k]
    if k == 0: slam(cv, 'FREE DESIGN', t, DROP_BEATS[0], BEAT * 1.9, cy=H - BAR - 150, size=210, sub='FOR EVERY CUSTOM ORDER')
    if k in (4, 5): slam(cv, 'TOP-NOTCH QUALITY', t, DROP_BEATS[4], BEAT * 1.9, cy=H - BAR - 150, size=190,
                         glow_col=(120, 180, 255), sub='SHARP • VIBRANT • BUILT TO LAST')
    if k in (8, 9): slam(cv, 'PREMIUM PRINTING', t, DROP_BEATS[8], BEAT * 1.9, cy=H - BAR - 150, size=190,
                         sub='FULL SUBLIMATION • COLOURS THAT NEVER FADE')
    return cv

# ---- breakdown: three heroes standing on the beach at sunset, slow sideways dolly
def sh_beach_wide(t, start=18.61, dur=3.0):
    u = t - start; p = u / dur
    cam_x = lerp(-140, 140, ease_io(p)); zoom = lerp(1.02, 1.1, ease_io(p)) + ease_in(clamp((u - 2.4) / 0.6), 3) * 0.25
    out = layers(['beach_far', 'beach_sand', 'beach_foam'], cam_x, 150, zoom, [0.2, 0.9, 0.9], blur=1)
    heroes = [(13, 8, -470, 25), (9, 9, 0, 0), (6, 7, 470, -25)]
    for i, (fr, bk, dx, ang) in enumerate(heroes):
        x = 960 + dx * zoom - cam_x * 0.9
        y = 575 + math.sin(u * 1.6 + i * 2) * 8
        shirt(out, fr, bk, x, y, (480 if i == 1 else 430) * zoom, theta=ang + math.sin(u * 0.9 + i) * 8,
              light=(255, 175, 120), rim=1.4, light_dir=-1 if dx > 0 else 1, tint=(1.0, 0.9, 0.85),
              shadow=(845, 0.55, 0.8))
    particles(out, t, (255, 200, 160), 45, (18, -6), (1.2, 3), 0.7, seed=61)
    cine_title(out, 'YOUR COLOURS.  YOUR STORY.', u, 0.35, 2.6, cy=BAR + 62, size=54,
               sub='DESIGNED FREE  •  PRINTED TO PERFECTION')
    return out

# ---- finale: 3D carousel of every jersey
CAROUSEL = [(13, 8), (2, 1), (3, 12), (4, 10), (5, 11), (6, 7), (9, 9)]
def sh_carousel(t, start=21.61):
    u = t - start
    zoom = 1.05 + u * 0.04
    cv = layers(['night'], u * 30, 0, zoom, [0.6])
    spin = lerp(-300, 0, ease_out(u / 1.45, 3)) + u * 6
    n = len(CAROUSEL); R = 760
    items = []
    for i, (fr, bk) in enumerate(CAROUSEL):
        a = math.radians(spin + i * 360 / n)
        x, z = R * math.sin(a), R * math.cos(a)
        depth = 1600 / (1600 + (R - z))
        items.append((z, fr, bk, x, depth, math.degrees(a)))
    for z, fr, bk, x, depth, ang in sorted(items):
        fade = 0.35 + 0.65 * ((z + R) / (2 * R))
        shirt(cv, fr, bk, 960 + x * depth, 520 + (1 - depth) * -60, 520 * depth, theta=ang, light=GOLD,
              rim=1.2, light_dir=1, tint=(fade, fade, fade), reflect=(850 - (1 - depth) * 40, 0.22 * depth), sheen=0.4)
    particles(cv, t, GOLD, 50, (0, -35), (1.2, 3), 0.9, seed=71)
    return cv

def sh_end(t, start=SONG_END):
    u = t - start
    cv = layers(['night'], 20 + u * 10, 0, 1.08 + u * 0.01, [0.6], blur=4)
    dim = Image.new('RGBA', (W, H), (0, 0, 0, 150)); cv.alpha_composite(dim)
    particles(cv, t, GOLD, 50, (0, -20), (1.2, 3), 0.7, seed=81)
    # logo
    a = ease_out(clamp((u - 0.15) / 0.8), 2)
    if a > 0:
        lg = LOGO.resize((int(LOGO.width * 3.2 * lerp(1.06, 1, a)), int(LOGO.height * 3.2 * lerp(1.06, 1, a))), Image.LANCZOS)
        al = np.asarray(lg.getchannel('A'), np.float32) / 255
        al = np.clip((al - 0.12) * 1.25, 0, 1) * a
        gold = np.dstack([np.full(al.shape, c, np.float32) for c in (255, 236, 205)] + [al * 255]).astype(np.uint8)
        lgc = Image.fromarray(gold, 'RGBA')
        gl = lgc.filter(ImageFilter.GaussianBlur(14)); paste_safe(cv, gl, int(960 - lg.width / 2), int(410 - lg.height / 2))
        paste_safe(cv, lgc, int(960 - lg.width / 2), int(410 - lg.height / 2))
    put_text(cv, 'FREE DESIGN   •   TOP-NOTCH QUALITY   •   PREMIUM PRINTING', 'mont', 30, 960, 640,
             ease_out(clamp((u - 0.8) / 0.6)), 6, (255, 225, 180), weight=600)
    put_text(cv, 'Custom jerseys for your faculty, club & team', 'cinzel', 40, 960, 712,
             ease_out(clamp((u - 1.3) / 0.6)), 3, (255, 250, 240), weight=500)
    put_text(cv, 'DM US TO START YOUR DESIGN', 'mont', 24, 960, 790, ease_out(clamp((u - 1.9) / 0.6)) * 0.85, 12,
             (255, 210, 150), weight=700)
    return cv

# ================================================================== timeline
def scene_at(t):
    if t < HIT[1]: return sh_clouds_open(t)
    if t < HIT[2]: return sh_room(t)
    if t < DROP0: return sh_hills(t)
    if t < DROP1: return sh_drop(t)
    if t < HIT[7]: return sh_beach_wide(t)
    if t < SONG_END: return sh_carousel(t)
    return sh_end(t)

def hstack_blur(arr, px):
    if px < 1: return arr
    out = arr.astype(np.float32); n = 14
    acc = np.zeros_like(out)
    for i in range(n):
        acc += np.roll(out, int((i / (n - 1) - 0.5) * px), axis=1)
    return acc / n

def compose(t):
    """scene + transitions, returns float32 HxWx3 in 0..1"""
    # whip pan between room -> hills
    def arr(im): return np.asarray(im.convert('RGB'), np.float32) / 255
    if HIT[2] - 0.17 <= t < HIT[2] + 0.17:
        p = (t - (HIT[2] - 0.17)) / 0.34
        im = sh_room(t) if t < HIT[2] else sh_hills(t)
        a = arr(im)
        shift = int((ease_in(p * 2, 2) * 900) if p < 0.5 else -(1 - ease_out((p - 0.5) * 2, 2)) * 900)
        a = np.roll(a, -shift, axis=1)
        return hstack_blur(a, min(260, abs(shift) * 0.6))
    # soft light-leak dissolve clouds -> room
    if HIT[1] - 0.25 <= t < HIT[1] + 0.25:
        p = ease_io((t - (HIT[1] - 0.25)) / 0.5)
        return arr(sh_clouds_open(t)) * (1 - p) + arr(sh_room(t)) * p
    # cross-dissolve drop -> beach breakdown
    if DROP1 - 0.12 <= t < DROP1 + 0.3:
        p = ease_io((t - (DROP1 - 0.12)) / 0.42)
        return arr(sh_drop(min(t, DROP1 - 1e-3))) * (1 - p) + arr(sh_beach_wide(t)) * p
    # dip through black into the end card
    if SONG_END - 0.0 <= t < SONG_END + 0.45:
        a = arr(sh_end(t)); return a * ease_io((t - SONG_END) / 0.45)
    return arr(scene_at(t))

# ------------------------------------------------------------------ post
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.42 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.4)[..., None].clip(0, 1)
GRAIN = [np.random.default_rng(s).normal(0, 1, (H // 2, W // 2)).astype(np.float32) for s in range(8)]

def impulses(t):
    flash = shake = ca = 0.0
    hits = [(DROP0, 1.0)] + [(b, 0.35) for b in DROP_BEATS[1:12]] + [(HIT[7], 0.8), (HIT[1], 0.25)]
    for h, s in hits:
        u = t - h
        if 0 <= u < 0.6:
            flash += s * math.exp(-u * 11)
            shake += s * math.exp(-u * 7)
            ca += s * math.exp(-u * 9)
    # rising tension before the drop
    if 8.9 <= t < DROP0:
        shake += 0.25 * ease_in((t - 8.9) / 0.78, 2)
    return flash, shake, ca

def post(f, t):
    flash, shake, ca = impulses(t)
    # camera shake
    if shake > 0.01:
        rng = np.random.default_rng(int(t * 1000))
        dx, dy = (rng.uniform(-1, 1, 2) * shake * 26).astype(int)
        f = np.roll(f, (dy, dx), axis=(0, 1))
    # chromatic aberration
    if ca > 0.03:
        s = int(ca * 14) + 1
        f = np.dstack([np.roll(f[..., 0], s, axis=1), f[..., 1], np.roll(f[..., 2], -s, axis=1)])
    # bloom
    small = Image.fromarray((f * 255).clip(0, 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR)
    sa = np.asarray(small, np.float32) / 255
    sa = np.clip(sa - 0.68, 0, 1) * 2.2
    bl = Image.fromarray((sa * 255).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)
    f = f + np.asarray(bl, np.float32) / 255 * np.array([1.0, 0.85, 0.7], np.float32) * 0.55
    # grade: teal shadows / warm highlights, gentle S-curve, a touch of saturation
    lum = (f[..., 0] * 0.3 + f[..., 1] * 0.59 + f[..., 2] * 0.11)[..., None]
    f = f + (np.array([-0.02, 0.025, 0.045], np.float32) * (1 - lum) ** 2) + np.array([0.035, 0.012, -0.03], np.float32) * lum ** 2
    f = np.clip(f, 0, 1)
    f = f + (f * f * (3 - 2 * f) - f) * 0.35
    lum = (f[..., 0] * 0.3 + f[..., 1] * 0.59 + f[..., 2] * 0.11)[..., None]
    f = lum + (f - lum) * 1.08
    f = f * VIG
    # flash (white with a warm tint)
    if flash > 0.01:
        f = f + (np.array([1.0, 0.96, 0.9], np.float32) - f) * min(0.92, flash)
    # film grain
    g = GRAIN[int(t * FPS) % 8]
    g = np.asarray(Image.fromarray(g).resize((W, H), Image.BILINEAR))[..., None]
    f = f + g * 0.022
    # fade from black at the very beginning
    if t < 0.36 + 0.6:
        f = f * ease_io((t - 0.1) / 0.86)
    f = np.clip(f, 0, 1)
    # letterbox (opens from closed during the opening)
    bar = BAR
    if t < 1.3:
        bar = int(lerp(H / 2, BAR, ease_out(clamp((t - 0.2) / 1.1), 3)))
    f[:bar] = 0; f[H - bar:] = 0
    return (f * 255).astype(np.uint8)

def frame(i):
    t = i / FPS
    return post(compose(t), t).tobytes()

if __name__ == '__main__':
    import multiprocessing as mp
    if sys.argv[1] == 'still':
        for ts in sys.argv[2:]:
            t = float(ts)
            Image.fromarray(post(compose(t), t)).save(f'{D}/out/still_{t:05.2f}.jpg', quality=88)
        sys.exit()
    a, b = int(sys.argv[2]), int(sys.argv[3])
    with mp.Pool(4) as pool:
        for buf in pool.imap(frame, range(a, b), chunksize=2):
            sys.stdout.buffer.write(buf)
