"""Build + simulate + render one shot.  usage: python3 shots.py <shot> [preview]"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, lib
from mathutils import Vector, Euler

FPS = 30
PRE = 40                       # cloth pre-roll frames (wind settles in before we film)
MARGIN = 0.3                   # extra seconds rendered on both sides for transitions
DROP0, DROP1 = 9.68, 18.61
DB = [DROP0 + i * (DROP1 - DROP0) / 12 for i in range(13)]
OUT = os.environ.get('SHOT_OUT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'shots')


def ss(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def lerpv(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))


def orbit_pos(ang_deg, r, h, c=(0, 0, 1.0)):
    a = math.radians(ang_deg)
    return (c[0] + r * math.sin(a), c[1] - r * math.cos(a), h)


class Shot:
    def __init__(self, name, t0, t1, m0=MARGIN, m1=MARGIN):
        self.name, self.t0, self.t1 = name, t0, t1
        self.ta, self.tb = t0 - m0, t1 + m1
        self.n = int(round((self.tb - self.ta) * FPS)) + 1
        self.cams = []           # (t_from, cam)
        self.garments = []

    def bf(self, t):             # blender frame for global time t
        return PRE + 1 + int(round((t - self.ta) * FPS))

    def path(self, cam, keys, ease=True):
        """keys: list of (t, loc, target, lens). keyed every frame."""
        for f in range(1, self.bf(self.tb) + 2):
            t = self.ta + (f - PRE - 1) / FPS
            if t <= keys[0][0]: k0 = k1 = keys[0]; p = 0
            elif t >= keys[-1][0]: k0 = k1 = keys[-1]; p = 0
            else:
                for i in range(len(keys) - 1):
                    if keys[i][0] <= t <= keys[i + 1][0]:
                        k0, k1 = keys[i], keys[i + 1]; p = (t - k0[0]) / (k1[0] - k0[0]); break
            p = ss(p) if ease else p
            loc = lerpv(k0[1], k1[1], p); tgt = lerpv(k0[2], k1[2], p)
            cam.location = loc; lib.look_at(cam, tgt)
            cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
            cam.data.lens = k0[3] + (k1[3] - k0[3]) * p; cam.data.keyframe_insert('lens', frame=f)
            cam.data.dof.focus_distance = (Vector(loc) - Vector(tgt)).length
            cam.data.dof.keyframe_insert('focus_distance', frame=f)
        for o in (cam, cam.data):
            ad = o.animation_data
            if ad and ad.action:
                try:
                    for fc in ad.action.fcurves:
                        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
                except Exception:
                    pass

    def orbit(self, cam, t0, t1, a0, a1, r0, r1, h0, h1, tgt0=(0, 0, 1.0), tgt1=None, lens0=45, lens1=None, c=(0, 0, 1.0)):
        tgt1 = tgt1 or tgt0; lens1 = lens1 or lens0
        keys = []
        for i in range(25):
            p = i / 24; e = ss(p)
            keys.append((t0 + (t1 - t0) * p, orbit_pos(a0 + (a1 - a0) * e, r0 + (r1 - r0) * e, h0 + (h1 - h0) * e, c),
                         lerpv(tgt0, tgt1, e), lens0 + (lens1 - lens0) * e))
        self.path(cam, keys, ease=False)

    def new_cam(self, t_from, fstop=2.8):
        c = lib.camera(lens=45, dof=2.5, fstop=fstop)
        self.cams.append((t_from, c))
        return c

    def garment(self, front, loc=(0, 0, 1.0), rot=(0, 0, 0), seed=1, strength=3500, **kw):
        g = lib.make_garment(front, loc=loc, rot=rot, name=f'g{len(self.garments)}', **kw)
        self.garments.append(g)
        return g

    def wind(self, strength=3500, seed=1, **kw):
        lib.wind(strength=strength, f0=1, f1=self.bf(self.tb) + 2, seed=seed, **kw)

    def run(self, preview=False):
        sc = bpy.context.scene
        last = self.bf(self.tb)
        sc.frame_start, sc.frame_end = 1, last
        t = time.time()
        for g in self.garments: lib.bake(g, 1, last)
        print('BAKE', self.name, round(time.time() - t, 1), flush=True)
        os.makedirs(f'{OUT}/{self.name}', exist_ok=True)
        sc.render.use_persistent_data = True
        frames = range(self.bf(self.ta), last + 1)
        if preview: frames = [self.bf(self.ta + (self.tb - self.ta) * q) for q in (0.25, 0.5, 0.85)]
        for f in frames:
            t_glob = self.ta + (f - PRE - 1) / FPS
            gi = int(round(t_glob * FPS))
            path = f'{OUT}/{self.name}/{gi:04d}.png'
            if not preview and os.path.exists(path): continue
            cam = [c for tf, c in self.cams if tf <= t_glob + 1e-6]
            sc.camera = cam[-1] if cam else self.cams[0][1]
            sc.frame_set(f)
            sc.render.filepath = path
            t = time.time()
            bpy.ops.render.render(write_still=True)
            print('FRAME', self.name, gi, round(time.time() - t, 1), flush=True)


# ===================================================================== shot builders
def s_open():
    s = Shot('open', 0.36, 3.70, 0.36, 0.3); lib.studio((1.0, 0.72, 0.42))
    s.garment(13); s.wind(2800, seed=3)
    c = s.new_cam(-9, fstop=2.0)
    # macro on the collar from below, sliding up & pulling back to reveal the whole jersey
    s.path(c, [(s.ta, (0.16, -0.40, 1.06), (0.0, 0, 1.30), 65), (1.9, (0.30, -0.75, 1.10), (0.0, 0, 1.24), 55),
               (s.tb, (0.75, -2.15, 1.02), (0, 0, 1.0), 48)])
    lib.fill_light(c, 25, (1, 0.9, 0.8))
    return s


def s_beach_orbit():
    s = Shot('beach_orbit', 3.70, 6.69); lib.beach(3.0, -15)
    s.garment(6); s.wind(3500, seed=5)
    c = s.new_cam(-9, fstop=3.2)
    s.orbit(c, s.ta, s.tb, -55, 30, 2.7, 2.2, 0.55, 0.85, (0, 0, 1.05), (0, 0, 1.0), 42, 45)   # left -> right, low angle
    lib.fill_light(c, 90)
    return s


def s_hills():
    s = Shot('hills', 6.69, 9.68, 0.3, 0.04); lib.hills(7, 35)
    s.garment(2); s.wind(3800, seed=7)
    c = s.new_cam(-9, fstop=3.5)
    # from the back (08) around to the front, then an accelerating push-in into the drop
    s.orbit(c, s.ta, 8.9, 195, 15, 2.5, 2.0, 1.35, 1.1, (0, 0, 0.95), (0, 0, 1.0), 40, 45)
    s.path(c, [(8.9, orbit_pos(15, 2.0, 1.1), (0, 0, 1.0), 45), (s.tb, orbit_pos(8, 0.75, 1.15), (0, 0, 1.08), 40)], ease=False) \
        if False else None
    c2 = s.new_cam(8.9, fstop=3.5)
    keys = []
    for i in range(13):
        p = i / 12; e = p ** 2.2
        keys.append((8.9 + (s.tb - 8.9) * p, orbit_pos(15 - 7 * e, 2.0 - 1.2 * e, 1.1 + 0.05 * e), (0, 0, 1.0 + 0.08 * e), 45 - 5 * e))
    s.path(c2, keys, ease=False)
    lib.fill_light(c, 80); lib.fill_light(c2, 80)
    return s


def drop_scene(idx, env, front, camA, camB, wind=4200, accent=(1.0, 0.72, 0.42)):
    t0, tm, t1 = DB[2 * idx], DB[2 * idx + 1], DB[2 * idx + 2]
    s = Shot(f'drop{idx}', t0, t1, (0.05 if idx == 2 else 0.04) if idx else 0.0, 0.04 if idx < 5 else 0.45)
    if env == 'studio': lib.studio(accent)
    else: getattr(lib, env)()
    s.garment(front); s.wind(wind, seed=11 + idx)
    a = s.new_cam(-9, fstop=2.8); camA(s, a, s.ta, tm)
    b = s.new_cam(tm, fstop=2.8); camB(s, b, tm, s.tb)
    fl = 30 if env == 'studio' else 90
    lib.fill_light(a, fl); lib.fill_light(b, fl)
    return s


def s_drop(idx):
    O = lambda a0, a1, r0, r1, h0, h1, tg=(0, 0, 1.0), l0=45, l1=None, tg1=None: \
        (lambda s, c, ta, tb: s.orbit(c, ta, tb, a0, a1, r0, r1, h0, h1, tg, tg1, l0, l1))
    P = lambda keys: (lambda s, c, ta, tb: s.path(c, [(ta + (tb - ta) * k[0], k[1], k[2], k[3]) for k in keys]))
    specs = [
        # 0: UM black — bottom-up hero, then the back (EST. 1905) sweeping round
        ('studio', 3, P([(0, (0.35, -1.25, 0.25), (0, 0, 1.05), 32), (1, (0.15, -1.15, 0.40), (0, 0, 1.08), 30)]),
         O(140, 200, 1.9, 1.7, 1.3, 1.2, (0, 0, 1.0), 45), 4200, (1.0, 0.75, 0.45)),
        # 1: UMS red at the beach — right->left whip orbit, then back close-up (23)
        ('beach', 5, O(70, -15, 2.3, 2.0, 0.9, 1.0, (0, 0, 1.0), 40),
         O(195, 168, 1.35, 1.2, 1.25, 1.2, (0, 0, 1.08), 45), 3800, None),
        # 2: Sarawak maroon — macro on the crest, then the back (MASSA) left->right
        ('studio', 4, P([(0, (0.42, -0.62, 1.22), (0.12, 0, 1.18), 70), (1, (0.20, -0.52, 1.16), (0.12, 0, 1.16), 70)]),
         O(205, 155, 2.0, 1.9, 1.15, 1.05, (0, 0, 1.0), 45), 4200, (1.0, 0.62, 0.45)),
        # 3: ASiD cream above the clouds — top-down crane, then low hero
        ('sky_clouds', 9, P([(0, (0.2, -0.5, 2.9), (0, 0, 1.0), 35), (1, (0.5, -1.4, 2.3), (0, 0, 1.0), 38)]),
         P([(0, (-0.3, -1.8, 0.55), (0, 0, 1.05), 38), (1, (-0.55, -1.7, 0.65), (0, 0, 1.05), 38)]), 4200, None),
        # 4: UiTM maroon on the hills — left->right, then back (ASiD 2026)
        ('hills', 13, O(-45, 20, 2.2, 2.0, 1.15, 1.05, (0, 0, 1.0), 42),
         O(160, 205, 1.9, 1.8, 1.25, 1.1, (0, 0, 1.0), 45), 4200, None),
        # 5: Data Science — straight push-in, then the back (24) orbiting
        ('studio', 6, P([(0, (0.0, -2.6, 1.0), (0, 0, 1.0), 45), (1, (0.05, -1.45, 1.05), (0, 0, 1.02), 45)]),
         O(225, 150, 1.9, 1.8, 1.2, 1.1, (0, 0, 1.0), 45), 4200, (0.45, 0.65, 1.0)),
    ]
    env, front, ca, cb, w, acc = specs[idx]
    return drop_scene(idx, env, front, ca, cb, w, acc or (1, 0.72, 0.42))


def s_trio():
    s = Shot('trio', 18.61, 21.61, 0.15, 0.04); lib.beach(2.5, 8)
    for x, f, yaw, sd in [(-1.0, 13, 12, 1), (0.0, 9, 0, 2), (1.0, 2, -12, 3)]:
        s.garment(f, loc=(x, 0.15 * abs(x), 1.0), rot=(0, 0, math.radians(yaw)))
    s.wind(3500, seed=21)
    c = s.new_cam(-9, fstop=4.0)
    s.path(c, [(s.ta, (-1.1, -3.7, 0.8), (-0.3, 0, 1.0), 38), (s.tb, (1.0, -3.4, 0.95), (0.25, 0, 1.0), 40)])
    lib.fill_light(c, 140, size=3)
    return s


def s_carousel():
    s = Shot('carousel', 21.61, 23.15, 0.04, 0.04); lib.studio((1.0, 0.72, 0.42))
    bpy.ops.object.empty_add(location=(0, 0, 0)); ring = bpy.context.object
    items = [13, 2, 3, 4, 5, 6, 9]; R = 1.55
    for i, f in enumerate(items):
        ph = math.radians(i * 360 / len(items))
        g = s.garment(f, loc=(R * math.sin(ph), -R * math.cos(ph), 1.0), rot=(0, 0, ph), step=13)
        g.parent = ring
    s.wind(3000, seed=31)
    ring.rotation_euler = (0, 0, math.radians(-220)); ring.keyframe_insert('rotation_euler', frame=s.bf(DB[0]) if False else s.bf(s.t0) - 1)
    for i in range(1, 9):
        p = i / 8; e = 1 - (1 - p) ** 3
        ring.rotation_euler = (0, 0, math.radians(-220 + 220 * e + 6 * p)); ring.keyframe_insert('rotation_euler', frame=s.bf(s.t0 + (s.tb - s.t0) * p))
    c = s.new_cam(-9, fstop=4.5)
    s.path(c, [(s.ta, (0.0, -4.3, 1.5), (0, -0.9, 0.98), 30), (s.tb, (0.0, -3.9, 1.4), (0, -0.9, 0.98), 30)])
    lib.fill_light(c, 160, size=3)
    return s


BUILD = {'open': s_open, 'beach_orbit': s_beach_orbit, 'hills': s_hills, 'trio': s_trio, 'carousel': s_carousel}
for i in range(6): BUILD[f'drop{i}'] = (lambda i=i: s_drop(i))

if __name__ == '__main__':
    name = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else sys.argv[1]
    preview = 'preview' in sys.argv
    sc = lib.reset(res=(640, 360) if preview else (1280, 720), samples=10 if preview else 12)
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
    shot = BUILD[name]()
    if preview: OUT += '_preview'
    shot.run(preview)
