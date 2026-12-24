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
def white(n, full=0):
    im = cv2.imread(f'shirts/feed/{n}.jpg'); h, w = im.shape[:2]; s = w/1000; top, hem = WHITE[n]
    a = (cv2.GaussianBlur(im, (0,0), 1.2).min(2) < 247).astype(np.uint8)
    lim = np.zeros((h, w), np.uint8)
    cv2.fillPoly(lim, [(np.array([(0, top), (1000, top)] + hem[::-1]) * s).astype(int)], 1)
    a &= lim
    if n == 'data-0': cv2.fillPoly(a, [(np.array([(610,182),(630,196),(652,224),(664,242),(675,298),(615,285)]) * s).astype(int)], 1)  # white collar tip
    a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, k(9)); a = cv2.morphologyEx(a, cv2.MORPH_OPEN, k(5))
    c, _ = cv2.findContours(a, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); a[:] = 0
    cv2.drawContours(a, [max(c, key=cv2.contourArea)], -1, 1, -1)
    return (im, cv2.erode(a, k(3))) if full else save(im, soft(cv2.erode(a, k(3)), 1.6), n)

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

# Two shirts together on a finished poster, traced on a 1.8x picture that starts 330px down. "txt" = poster lettering to paint out: rows, and colour test.
PAIR = {
 'utm-drop-1': ('utm-gold', [[(540,165),(640,158),(738,165),(765,195),(795,232),(890,268),(985,300),(1030,345),(1075,430),(1110,570),(1150,677),(968,745),(948,700),(935,760),(925,850),(930,980),(945,1095),(950,1180),(970,1330),(900,1360),(660,1377),(450,1360),(352,1335),(370,1180),(385,1090),(378,1040),(392,980),(378,850),(370,750),(358,690),(338,745),(146,677),(180,580),(215,455),(270,340),(330,300),(420,260),(497,225),(515,190)],
   [(1160,40),(1260,36),(1365,36),(1398,75),(1530,130),(1600,165),(1640,240),(1690,370),(1733,510),(1565,575),(1540,520),(1532,700),(1530,850),(1545,940),(1557,1080),(1557,1110),(1440,1155),(1260,1174),(1100,1155),(985,1105),(1000,930),(1010,760),(1000,700),(880,270),(930,185),(985,145),(1120,80)]], (1250, 90)),
 'uniten-0': ('uniten', [[(445,210),(580,198),(715,205),(745,240),(775,270),(900,310),(985,355),(1050,440),(1095,570),(1135,730),(945,797),(912,735),(895,850),(900,1000),(915,1250),(943,1440),(940,1455),(800,1480),(580,1487),(350,1475),(222,1440),(245,1230),(262,1020),(265,900),(240,735),(205,800),(2,740),(60,560),(110,450),(180,365),(300,305),(385,272),(410,240)],
   [(1285,45),(1400,38),(1520,45),(1545,75),(1570,105),(1700,155),(1770,190),(1830,280),(1880,420),(1922,550),(1745,610),(1712,545),(1695,700),(1700,900),(1720,1080),(1743,1240),(1700,1270),(1440,1294),(1200,1280),(1082,1245),(1100,1120),(1125,900),(1125,700),(940,330),(970,250),(1030,190),(1100,155),(1230,100),(1255,60)]], (1366, 150)),
 'uniten-1': ('uniten-m', [[(540,268),(650,270),(765,265),(803,295),(900,330),(975,370),(1020,480),(1070,640),(1105,820),(1130,1030),(1133,1215),(960,1215),(975,1300),(1000,1445),(900,1475),(650,1487),(450,1478),(290,1435),(330,1250),(360,1080),(385,880),(390,710),(330,900),(270,1100),(235,1226),(137,1205),(150,1080),(190,860),(240,630),(290,440),(335,370),(430,325),(508,295)],
   [(1145,42),(1250,37),(1350,42),(1365,70),(1535,148),(1580,250),(1640,480),(1700,750),(1722,880),(1722,962),(1630,978),(1605,900),(1540,680),(1492,490),(1485,650),(1515,850),(1545,1050),(1572,1185),(1480,1215),(1260,1233),(1040,1225),(960,1210),(930,900),(860,310),(895,200),(925,150),(1110,65)]], (1458, 150)),
 'um-drop-0': ('um26', [[(545,212),(670,208),(795,212),(830,250),(900,285),(985,312),(1030,335),(1080,420),(1110,530),(1148,690),(975,728),(962,665),(948,800),(950,1080),(975,1280),(985,1400),(660,1436),(372,1402),(385,1230),(402,1080),(400,850),(380,655),(365,727),(188,690),(212,570),(255,420),(310,325),(400,280),(500,245)],
   [(1145,30),(1240,27),(1340,30),(1385,62),(1500,105),(1580,145),(1640,215),(1685,370),(1713,488),(1555,530),(1534,458),(1512,650),(1512,850),(1535,1040),(1551,1150),(1440,1200),(1250,1220),(1080,1205),(966,1155),(980,980),(990,730),(840,250),(860,195),(900,145),(1000,103),(1095,65)]], (1295, 178)),
}
def pair(n):
    out, polys, (row, thr) = PAIR[n]; im = cv2.imread(f'shirts/feed/{n}.jpg')[330:1210]; a = np.zeros((1584, 1944), np.uint8)
    for q in polys: cv2.fillPoly(a, [np.array(q)], 1)
    a = cv2.erode(cv2.resize((cv2.GaussianBlur(a.astype(np.float32), (0, 0), 5) > .5).astype(np.uint8), im.shape[1::-1], interpolation=cv2.INTER_NEAREST), k(3))
    y = int(row / 1.8); ink = (im[y:].max(2) > thr).astype(np.uint8)
    if n == 'utm-drop-1': ink[:18, 488:524] = 0  # the shirt's own hem tag
    if n == 'uniten-0': ink &= (im[y:].min(2) > 120).astype(np.uint8)
    m = np.zeros(im.shape[:2], np.uint8); m[y:] = cv2.dilate(ink, k(5)); im = cv2.inpaint(im, m & cv2.dilate(a, k(25)), 4, cv2.INPAINT_TELEA)
    if n == 'utm-drop-1': a[y:] = cv2.erode(a, k(7))[y:]  # hem: stay clear of the lettering's glow
    if n == 'uniten-1':  # poster grey showing between body and sleeves
        g = ((im.min(2) > 45) & (im.max(2) < 150) & (np.ptp(im, axis=2) < 22)).astype(np.uint8); w = np.zeros_like(g); w[390:540, 484:545] = 1; w[394:480, 205:230] = 1
        a[cv2.dilate(cv2.morphologyEx(g & w, cv2.MORPH_OPEN, k(3)), k(5)) > 0] = 0
    return im, a, out

def canvas(im, a, out, fade=None):
    """Square 1254-unit picture for the film scenes, enlarged 2.4x."""
    s = 3010 / max(im.shape[:2]); big = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4)
    big = cv2.addWeighted(big, 1.6, cv2.GaussianBlur(big, (0, 0), 2.4), -.6, 0); al = cv2.resize(soft(a, 1.2) * (1 if fade is None else fade), big.shape[1::-1])
    c = np.zeros((3010, 3010, 4), np.uint8); c[:big.shape[0], :big.shape[1]] = np.dstack([big, (al * 255).clip(0, 255).astype(np.uint8)]); cv2.imwrite(f'out/cut/{out}.png', c)

C1 = [(426,52),(474,58),(524,52),(540,64),(740,147),(707,239),(634,226),(634,535),(580,549),(474,558),(370,549),(314,535),(314,226),(245,239),(209,147),(411,64)]
C2 = [(972,52),(1026,59),(1079,52),(1092,64),(1292,147),(1256,239),(1185,226),(1185,535),(1110,551),(1026,556),(940,551),(866,535),(866,226),(797,239),(760,147),(960,64)]
def crew(n, y0, s):
    """Round-neck drawings, front and back as separate files."""
    im = cv2.imread(f'shirts/feed/{n}-0.jpg'); R = []
    for i, q in enumerate((C1, C2)):
        z = np.zeros((im.shape[0]*2, im.shape[1]*2), np.uint8); cv2.fillPoly(z, [((np.array(q, float) * s + (0, y0)) * 2).astype(int)], 1)
        R.append(save(im, soft(cv2.erode(cv2.resize(z, im.shape[1::-1], interpolation=cv2.INTER_AREA), k(5 if s > 1 else 3)), .8), f'{n}-{i}'))
    return R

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
    R = [white(n) for n in WHITE] + [flat(n) for n in FLAT] + crew('usm', 590, 1280/1500) + crew('utp', 1250, 1.8); o = []
    for n in PAIR:
        im, a, out = pair(n); R.append(save(im, soft(a, 1), out + '-duo'))
        if out == 'utm-gold': canvas(im, a, 'utm-gold-film')
        if out == 'um26':  # lettering and a hem tag sit on the front hem: let it fall into shadow
            f = a.astype(np.float32); f[:, :549] *= np.clip((700 - np.arange(a.shape[0])) / 45, 0, 1)[:, None]; canvas(im, a, 'um26-film', f); canvas(im, a, 'um26-whole')
    for n in ('ums', 'data', 'agri'):
        for i in '01': canvas(*white(f'{n}-{i}', 1), f'{n}-film-{i}')
    for r in R:
        A = r[..., 3:]/255; v = (r[..., :3]*A + np.array((200, 40, 200))*(1-A)).astype(np.uint8)
        s = min(640/v.shape[1], 640/v.shape[0]); v = cv2.resize(v, None, fx=s, fy=s); c = np.zeros((640, 640, 3), np.uint8); c[:v.shape[0], :v.shape[1]] = v; o.append(c)
    cv2.imwrite('out/cut/feed-check.jpg', np.vstack([np.hstack((o + [o[0] * 0] * 5)[i:i+5]) for i in range(0, len(o), 5)]))
