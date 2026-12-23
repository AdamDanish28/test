#!/usr/bin/env python3
"""Cut the owner's shirt mockups out of their plain backgrounds, and lift the logo off a poster.
Sources live in shirts/ (from Google Drive, never committed). Output goes to out/cut/."""
from pathlib import Path
import cv2, numpy as np

ROOT = Path(__file__).resolve().parent
SRC, OUT = ROOT / "shirts", ROOT / "out/cut"
# name: (file, x0, y0, x1, y1) as fractions of the picture, or None for all of it
CUTS = {
    "asid-maroon": ("asid-maroon", 0, 0, 1, .915), "asid-cream": ("asid-cream", 0, 0, 1, .905),
    "asid-maroon-back": ("asid-maroon-back", 0, 0, 1, .915), "asid-cream-back": ("asid-cream-back", 0, 0, 1, .9),
    "fajr-green": ("fajr-green", 0, .04, .5, .895),
    "fajr-black": ("fajr-all", .05, .005, .5, .3165),
    **{f"uum-{k}": (f"uum-{k}", .06, .075, .5025, .9) for k in ("round", "polo", "retro")},
    "uum-muslimah": ("uum-muslimah", .1, .075, .49, .925),
}


def cut(name):
    f, x0, y0, x1, y1 = CUTS[name]
    im = cv2.imread(str(SRC / f"{f}.jpg")); h, w = im.shape[:2]
    im = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    im = cv2.resize(im, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4) if im.shape[0] < 900 else im
    h, w = im.shape[:2]
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
    edge = np.r_[lab[:h // 12, :w // 8].reshape(-1, 3), lab[:h // 12, -w // 8:].reshape(-1, 3)]
    bg = np.median(edge, 0); d = np.linalg.norm((lab - bg) * [.8, 1.3, 1.3], axis=2)
    m = np.full((h, w), cv2.GC_PR_BGD, np.uint8); m[d > 14] = cv2.GC_PR_FGD; m[d > 34] = cv2.GC_FGD
    core = np.zeros((h, w), np.uint8); core[int(.2 * h):int(.88 * h), int(.32 * w):int(.68 * w)] = 1
    m[core > 0] = cv2.GC_FGD
    if "muslimah" in name: m[(d > 5) & (m == cv2.GC_PR_BGD)] = cv2.GC_PR_FGD; m[d > 13] = cv2.GC_FGD
    if name.startswith("fajr"):   # floor shadow: pale, while the shirt hem is dark
        low = np.zeros((h, w), bool); low[int(.93 * h):] = True
        m[low & (lab[:, :, 1] > 129) & (lab[:, :, 2] < 122)] = cv2.GC_BGD
    b = 3; m[:b], m[-b:], m[:, :b], m[:, -b:] = (cv2.GC_BGD,) * 4
    cv2.grabCut(im, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    a = np.isin(m, (1, 3)).astype(np.uint8)
    a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    n, lb, st, _ = cv2.connectedComponentsWithStats(a); a = (lb == 1 + st[1:, 4].argmax()).astype(np.uint8)
    cs, _ = cv2.findContours(a, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); a[:] = 0
    cv2.drawContours(a, cs, -1, 1, -1)
    a = cv2.GaussianBlur(a.astype(np.float32), (0, 0), 2.2); a = np.clip((a - .55) / .4, 0, 1)
    ys, xs = np.where(a > .05); box = np.s_[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    OUT.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(OUT / f"{name}.png"), np.dstack([im, (a * 255).astype(np.uint8)])[box])


def massa():
    """The front shirt overlaps the back one in the same colour, so its outline is traced by hand."""
    im = cv2.imread(str(SRC / "massa-polo.jpg"))
    P = [(300,562),(330,557),(445,558),(466,574),(482,598),(560,624),(603,648),(640,722),(669,822),(640,845),(570,864),(549,822),(541,862),(530,930),(531,1040),(548,1140),(565,1213),(500,1228),(380,1232),(250,1228),(195,1214),(215,1130),(232,1040),(232,960),(219,880),(208,834),(191,866),(130,850),(78,826),(85,790),(110,715),(150,640),(175,622),(283,592),(292,572)]
    z = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(z, [np.array(P)], 1); k = lambda n: np.ones((n, n), np.uint8)
    m = np.where(z > 0, cv2.GC_PR_FGD, cv2.GC_PR_BGD).astype(np.uint8)
    m[cv2.erode(z, k(5)) > 0] = cv2.GC_FGD; m[cv2.dilate(z, k(3)) == 0] = cv2.GC_BGD
    cv2.grabCut(im, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 3, cv2.GC_INIT_WITH_MASK)
    a = np.isin(m, (1, 3)).astype(np.float32); a = cv2.GaussianBlur(a, (0, 0), 4); a = np.clip((a - .5) / .2, 0, 1)
    ys, xs = np.where(a > .05); box = np.s_[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    out = np.dstack([im, (a * 255).astype(np.uint8)])[box]
    cv2.imwrite(str(OUT / "massa-polo.png"), cv2.resize(out, None, fx=1.6, fy=1.6, interpolation=cv2.INTER_CUBIC))


def legacy():
    """UM Legacy fronts: black on black, so the outline is traced by hand too. The two differ only at the neck."""
    BODY = [(790,131),(850,162),(880,185),(910,225),(935,285),(960,380),(985,470),(997,518),(930,545),(870,567),(815,574),(803,568),(790,505),(780,560),(786,640),(783,800),(790,900),(800,990),(815,1080),(824,1145),(770,1165),(700,1177),(580,1184),(430,1183),(300,1172),(230,1158),(194,1142),(205,1080),(220,990),(235,900),(240,780),(238,620),(234,520),(226,550),(216,573),(170,567),(110,545),(24,515),(45,450),(70,385),(97,300),(125,225),(170,175),(240,134)]
    NECK = {"um-round": [(320,105),(375,75),(398,45),(410,39),(628,39),(640,48),(668,75),(720,103)],
            "um-retro": [(338,100),(355,80),(385,60),(400,33),(412,27),(625,27),(637,35),(655,70),(690,98),(740,117)]}
    BACK = [(700,111),(780,152),(825,205),(860,292),(890,392),(912,475),(850,507),(745,530),(722,495),(716,600),(728,760),(745,880),(768,985),(690,1010),(560,1020),(400,1018),(270,1003),(200,988),(215,920),(230,830),(236,700),(200,640),(150,600),(130,400),(116,250),(135,195),(170,152),(240,112)]
    BACKNECK = {"um-round": [(310,86),(345,65),(365,40),(420,31),(560,31),(590,46),(620,74)], "um-retro": [(308,82),(340,50),(365,22),(420,15),(560,15),(590,33),(625,76)]}
    for n, neck in NECK.items():
        im = cv2.imread(str(SRC / f"{n}.jpg"))[460:1220, 60:720]; im = cv2.resize(im, None, fx=1.6, fy=1.6, interpolation=cv2.INTER_CUBIC)
        a = np.zeros(im.shape[:2], np.float32); cv2.fillPoly(a, [np.array(neck + BODY)], 1.0)
        a = np.clip((cv2.GaussianBlur(a, (0, 0), 5) - .5) / .3, 0, 1)   # rounds the corners and trims the edge
        cv2.imwrite(str(OUT / f"{n}.png"), np.dstack([im, (a * 255).astype(np.uint8)]))
        # front and back together, as in the mockup
        full = cv2.imread(str(SRC / f"{n}.jpg")); full = cv2.resize(full, None, fx=1.6, fy=1.6, interpolation=cv2.INTER_CUBIC); a = np.zeros(full.shape[:2], np.float32)
        cv2.fillPoly(a, [np.array(neck + BODY) + (96, 736)], 1.0); b = np.zeros_like(a); cv2.fillPoly(b, [np.array(BACKNECK[n] + BACK) + (768, 608)], 1.0)
        soft = lambda z: np.clip((cv2.GaussianBlur(z, (0, 0), 5) - .5) / .3, 0, 1)
        a = np.maximum(soft(a), soft(b)); ys, xs = np.where(a > .05); box = np.s_[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        cv2.imwrite(str(OUT / f"{n}-duo.png"), np.dstack([full, (a * 255).astype(np.uint8)])[box])


def logo():
    im = cv2.imread(str(SRC / "massa-polo.jpg"))[10:172, 340:675]
    im = cv2.resize(im, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC).astype(np.float32)
    a = np.clip((im.min(2) - 95) / 120, 0, 1)   # white lettering on maroon
    cv2.imwrite(str(OUT / "logo.png"), np.dstack([np.full(im.shape, 255, np.uint8), (a * 255).astype(np.uint8)]))


if __name__ == "__main__":
    for n in CUTS: cut(n)
    massa(); legacy(); logo(); print(len(CUTS), "shirts and the logo cut out")
