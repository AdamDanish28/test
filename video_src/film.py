"""Compose the 3D-rendered shots into the final film (beat-synced cuts, text, grade, grain, letterbox)."""
import sys, os, math
import numpy as np
from PIL import Image, ImageFilter
import render as R
from render import (W, H, FPS, BAR, BEAT, DROP0, DROP1, DROP_BEATS, SONG_END, HIT, clamp, ease_io, ease_out, ease_in,
                    win, put_text, cine_title, slam, particles, post, sh_end, GOLD)

D = os.path.dirname(os.path.abspath(__file__))
SH = os.environ.get('SHOT_DIR', f'{D}/out/shots')
_cache = {}
_avail = {}


def shot_frame(name, t, punch=1.0):
    if name not in _avail:
        _avail[name] = sorted(int(f[:4]) for f in os.listdir(f'{SH}/{name}') if f.endswith('.png'))
    av = _avail[name]
    gi = int(round(t * FPS)); gi = min(max(gi, av[0]), av[-1])
    im = Image.open(f'{SH}/{name}/{gi:04d}.png').convert('RGB')
    if punch != 1.0:
        w, h = im.size; cw, ch = w / punch, h / punch
        im = im.crop(((w - cw) / 2, (h - ch) / 2, (w + cw) / 2, (h + ch) / 2))
    im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 45, 2))
    return im.convert('RGBA')


def sc_open(t):
    cv = shot_frame('open', t)
    u = t
    shade = Image.new('RGBA', (W, H), (10, 6, 8, int(90 * win(u, 0.4, 2.7, 0.6, 0.6))))
    cv.alpha_composite(shade)
    particles(cv, t, (255, 215, 160), 40, (6, -10), (1.2, 3.0), 0.7, seed=11)
    put_text(cv, 'K E M A S', 'cinzel', 120, 960, 470, win(u, 0.55, 2.55, 0.6, 0.5), int(R.lerp(30, 55, ease_out(u / 2.6))),
             (255, 250, 240), weight=700, glow=14, glow_col=(120, 50, 40), blur=(1 - ease_out(clamp((u - 0.5) / 0.7))) * 8)
    put_text(cv, 'A P P A R E L   P R E S E N T S', 'mont', 28, 960, 575, win(u, 0.95, 2.55, 0.6, 0.5), 8, (255, 240, 225),
             weight=600, glow=10, glow_col=(70, 35, 30))
    return cv


def sc_beach(t):
    cv = shot_frame('beach_orbit', t)
    particles(cv, t, (255, 205, 165), 25, (22, -5), (1.2, 2.5), 0.45, seed=41)
    cine_title(cv, 'EVERY THREAD TELLS A STORY', t - HIT[1], 0.75, 2.75, cy=H - BAR - 95, size=52)
    return cv


def sc_hills(t):
    push = ease_in(clamp((t - 8.9) / 0.78), 2)
    cv = shot_frame('hills', t, 1 + 0.05 * push)
    particles(cv, t, (255, 220, 170), 30, (14, -8), (1.2, 3), 0.55, seed=23)
    cine_title(cv, 'DESIGNED FOR YOUR TEAM', t - HIT[2], 0.4, 2.3, cy=H - BAR - 95, size=52)
    return cv


def sc_drop(t):
    k = min(11, int((t - DROP0) / ((DROP1 - DROP0) / 12)))
    u = t - DROP_BEATS[k]
    cv = shot_frame(f'drop{k // 2}', t, 1 + 0.09 * math.exp(-u * 9))
    if k // 2 in (0, 2, 5):
        particles(cv, t, GOLD if k // 2 != 5 else (150, 200, 255), 35, (0, -28), (1.2, 3), 0.7, seed=31 + k)
    if k == 0: slam(cv, 'FREE DESIGN', t, DROP_BEATS[0], BEAT * 1.9, cy=H - BAR - 150, size=210, sub='FOR EVERY CUSTOM ORDER')
    if k in (4, 5): slam(cv, 'TOP-NOTCH QUALITY', t, DROP_BEATS[4], BEAT * 1.9, cy=H - BAR - 150, size=190,
                         glow_col=(255, 200, 120), sub='SHARP • VIBRANT • BUILT TO LAST')
    if k in (8, 9): slam(cv, 'PREMIUM PRINTING', t, DROP_BEATS[8], BEAT * 1.9, cy=H - BAR - 150, size=190,
                         sub='FULL SUBLIMATION • COLOURS THAT NEVER FADE')
    return cv


def sc_trio(t):
    cv = shot_frame('trio', t)
    particles(cv, t, (255, 200, 160), 35, (18, -6), (1.2, 3), 0.55, seed=61)
    cine_title(cv, 'YOUR COLOURS.  YOUR STORY.', t - DROP1, 0.35, 2.6, cy=BAR + 62, size=54,
               sub='DESIGNED FREE  •  PRINTED TO PERFECTION')
    return cv


def sc_carousel(t):
    cv = shot_frame('carousel', t, 1 + 0.06 * math.exp(-(t - HIT[7]) * 7))
    particles(cv, t, GOLD, 45, (0, -35), (1.2, 3), 0.8, seed=71)
    return cv


def scene_at(t):
    if t < HIT[1]: return sc_open(t)
    if t < HIT[2]: return sc_beach(t)
    if t < DROP0: return sc_hills(t)
    if t < DROP1: return sc_drop(t)
    if t < HIT[7]: return sc_trio(t)
    if t < SONG_END: return sc_carousel(t)
    return sh_end(t)


def arr(im): return np.asarray(im.convert('RGB'), np.float32) / 255


def compose(t):
    if HIT[2] - 0.17 <= t < HIT[2] + 0.17:                    # whip pan beach -> hills
        p = (t - (HIT[2] - 0.17)) / 0.34
        a = arr(sc_beach(t) if t < HIT[2] else sc_hills(t))
        shift = int((ease_in(p * 2, 2) * 900) if p < 0.5 else -(1 - ease_out((p - 0.5) * 2, 2)) * 900)
        a = np.roll(a, -shift, axis=1)
        return R.hstack_blur(a, min(260, abs(shift) * 0.6))
    if HIT[1] - 0.25 <= t < HIT[1] + 0.25:                    # warm dissolve open -> beach
        p = ease_io((t - (HIT[1] - 0.25)) / 0.5)
        return arr(sc_open(t)) * (1 - p) + arr(sc_beach(t)) * p
    if DROP1 - 0.12 <= t < DROP1 + 0.3:                       # dissolve drop -> trio
        p = ease_io((t - (DROP1 - 0.12)) / 0.42)
        return arr(sc_drop(min(t, DROP1 - 1e-3))) * (1 - p) + arr(sc_trio(t)) * p
    if SONG_END <= t < SONG_END + 0.45:
        return arr(sh_end(t)) * ease_io((t - SONG_END) / 0.45)
    return arr(scene_at(t))


def frame(i):
    t = i / FPS
    return post(compose(t), t).tobytes()


if __name__ == '__main__':
    import multiprocessing as mp
    if sys.argv[1] == 'still':
        for ts in sys.argv[2:]:
            t = float(ts); Image.fromarray(post(compose(t), t)).save(f'{D}/out/fstill_{t:05.2f}.jpg', quality=88)
        sys.exit()
    a, b = int(sys.argv[2]), int(sys.argv[3])
    with mp.Pool(4) as pool:
        for buf in pool.imap(frame, range(a, b), chunksize=2):
            sys.stdout.buffer.write(buf)
