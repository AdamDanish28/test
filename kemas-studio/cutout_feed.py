"""Cut the shirts out of KEMAS's own Instagram posts in shirts/feed (python3 cutout_feed.py)."""
import cv2, numpy as np, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
k = lambda s: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (s, s))

def soft(a, r): return np.clip((cv2.GaussianBlur(a.astype(np.float32), (0, 0), r) - .5) / .4, 0, 1)

def save(im, a, out):
    ys, xs = np.where(a > .05)
    r = np.dstack([im, (a * 255).astype(np.uint8)])[ys.min():ys.max()+1, xs.min():xs.max()+1]
    cv2.imwrite(f'out/cut/{out}.png', r); return r

# Photo mockups on white. `top` skips the logo; `hem` is the lower edge, so the floor shadow stays out (1000px-wide units).
WHITE = {
 'agri-0': (125, [(0,660),(180,660),(180,1110),(240,1130),(340,1145),(470,1160),(600,1169),(722,1169),(735,1160),(735,665),(1000,665)]),
 'agri-1': (145, [(0,665),(165,665),(165,1066),(215,1090),(300,1100),(400,1124),(500,1138),(600,1144),(690,1140),(715,1120),(735,665),(1000,665)]),
 'data-0': (140, [(0,640),(215,640),(215,1062),(250,1085),(330,1103),(450,1114),(580,1117),(680,1108),(725,1098),(740,640),(1000,640)]),
 'data-1': (165, [(0,640),(215,640),(215,1055),(250,1075),(330,1090),(450,1099),(560,1100),(650,1087),(705,1060),(720,640),(1000,640)]),
 'ums-0':  (60,  [(0,460),(170,460),(170,800),(190,822),(240,853),(320,884),(420,907),(500,915),(570,914),(645,906),(660,880),(690,530),(1000,530)]),
 'ums-1':  (60,  [(0,460),(160,460),(160,790),(182,812),(230,847),(300,876),(400,902),(480,913),(550,914),(624,908),(640,880),(680,535),(1000,535)]),
}
def white(n):
    im = cv2.imread(f'shirts/feed/{n}.jpg'); h, w = im.shape[:2]; s = w/1000; top, hem = WHITE[n]
    a = (cv2.GaussianBlur(im, (0,0), 1.2).min(2) < 247).astype(np.uint8)
    lim = np.zeros((h, w), np.uint8)
    cv2.fillPoly(lim, [(np.array([(0, top), (1000, top)] + hem[::-1]) * s).astype(int)], 1)
    a &= lim
    if n == 'data-0': cv2.fillPoly(a, [(np.array([(610,182),(630,196),(652,224),(664,242),(675,298),(615,285)]) * s).astype(int)], 1)  # white collar tip
    a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, k(9)); a = cv2.morphologyEx(a, cv2.MORPH_OPEN, k(5))
    c, _ = cv2.findContours(a, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); a[:] = 0
    cv2.drawContours(a, [max(c, key=cv2.contourArea)], -1, 1, -1)
    return save(im, soft(cv2.erode(a, k(3)), 1.6), n)

# Flat drawings, front then back, traced in 1080-wide units starting 1000px down the poster.
F = [(266,133),(320,139),(375,133),(397,153),(638,254),(596,366),(511,350),(512,722),(440,741),(320,749),(200,741),(128,722),(128,350),(43,366),(2,254),(243,153)]
B = [(708,107),(770,118),(832,107),(843,122),(1058,211),(1020,313),(943,297),(944,636),(860,653),(770,659),(680,653),(595,636),(595,350),(513,198),(697,122)]
UF = [(240,52),(310,57),(380,52),(414,78),(515,113),(535,127),(618,297),(500,346),(492,333),(503,722),(410,742),(310,749),(210,742),(115,722),(128,333),(120,346),(3,292),(70,145),(92,125),(205,80)]
UB = [(702,10),(770,14),(842,10),(865,30),(965,68),(985,85),(1058,240),(947,282),(940,268),(951,633),(860,653),(770,660),(680,653),(588,633),(600,330),(530,130),(560,78),(580,68),(680,30)]
FLAT = {'fbim': (F, B), 'unisza': (F, B), 'utm26': (F, B), 'unimas': (UF, UB)}
def flat(n):
    im = cv2.imread(f'shirts/feed/{n}-0.jpg')[1000:2950]; a = np.zeros(im.shape[:2], np.uint8)
    for p in FLAT[n]: cv2.fillPoly(a, [(np.array(p) * 2.5).astype(int)], 1)
    a = cv2.erode(a, k(5)); im = cv2.resize(im, None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA)
    return save(im, soft(cv2.resize(a.astype(np.float32), im.shape[1::-1], interpolation=cv2.INTER_AREA), 1), f'{n}-duo')

def dark(n, out):
    """Black UM Legacy polo: full canvas kept and enlarged, for film close-ups."""
    im = cv2.imread(f'shirts/feed/{n}.jpg'); a = (cv2.GaussianBlur(im, (0, 0), 1).min(2) < 175).astype(np.uint8); a[:140] = 0  # logo
    c, _ = cv2.findContours(cv2.morphologyEx(a, cv2.MORPH_CLOSE, k(5)), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); a[:] = 0
    cv2.drawContours(a, [max(c, key=cv2.contourArea)], -1, 1, -1); a = soft(cv2.erode(a, k(3)), 1.2)
    pale = (cv2.GaussianBlur(im, (0, 0), 1).min(2) > 150); pale[950:1080, 690:830] = False; low = pale.copy(); low[:360] = False
    a[cv2.dilate(low.astype(np.uint8), k(5)) > 0] = 0;
    top = im[:360].astype(np.float32); grey = np.clip((60 - (top.max(2) - top.min(2))) / 30, 0, 1)[..., None]
    im[:360] = top + grey * (np.where(top > 80, 80 + (top - 80) * .3, top) - top)  # calmer collar lining
    big = cv2.resize(im, None, fx=2.4, fy=2.4, interpolation=cv2.INTER_LANCZOS4); big = cv2.addWeighted(big, 1.6, cv2.GaussianBlur(big, (0, 0), 2.4), -.6, 0)
    cv2.imwrite(f'out/cut/{out}.png', np.dstack([big, (cv2.resize(a, big.shape[1::-1]) * 255).clip(0, 255).astype(np.uint8)]))

if __name__ == '__main__':
    dark('um-le-0', 'um-legacy-front'); dark('um-le-1', 'um-legacy-back')
    g = np.random.default_rng(1).normal(128, 46, (640, 640)); cv2.imwrite('assets/grain.png', g.clip(0, 255).astype(np.uint8))
    R = [white(n) for n in WHITE] + [flat(n) for n in FLAT]; o = []
    for r in R:
        A = r[..., 3:]/255; v = (r[..., :3]*A + np.array((200, 40, 200))*(1-A)).astype(np.uint8)
        s = min(640/v.shape[1], 640/v.shape[0]); v = cv2.resize(v, None, fx=s, fy=s); c = np.zeros((640, 640, 3), np.uint8); c[:v.shape[0], :v.shape[1]] = v; o.append(c)
    cv2.imwrite('out/cut/feed-check.jpg', np.vstack([np.hstack(o[:5]), np.hstack(o[5:])]))
