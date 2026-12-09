"""Build a closed 3D garment mesh (front + back panels sewn at the side seams, open at
neck / hem / sleeve cuffs) from a mockup silhouette, inflated into a ghost-mannequin shape.
Returns verts (N,3) in metres, faces, uv_front/uv_back per-vertex, panel id, pin weights."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

def build(front_png, back_png, height_m=0.74, step=7):
    fa = np.asarray(Image.open(front_png).convert('RGBA'))[..., 3] > 127
    h, w = fa.shape
    ba = np.asarray(Image.open(back_png).convert('RGBA'))[..., 3] > 127
    bh, bw = ba.shape
    # pad so contour never touches the border
    P = 20
    m = np.pad(fa, P)
    H, W = m.shape
    ys, xs = np.where(m)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    sh, sw = y1 - y0, x1 - x0
    cx = (x0 + x1) / 2
    # ----- which parts of the outline are openings
    bnd = m & ~ndi.binary_erosion(m)
    by, bx = np.where(bnd)
    open_px = np.zeros_like(m)
    hem = by > y1 - 0.035 * sh
    neck = (by < y0 + 0.11 * sh) & (np.abs(bx - cx) < 0.13 * sw)
    # sleeve cuffs: the outermost ~4% columns in the upper 55% of the garment
    cuff = (by < y0 + 0.55 * sh) & ((bx < x0 + 0.045 * sw) | (bx > x1 - 0.045 * sw))
    sel = hem | neck | cuff
    open_px[by[sel], bx[sel]] = True
    closed = bnd & ~open_px
    d = ndi.distance_transform_edt(~closed)
    d[~m] = 0
    R = ndi.maximum_filter(d, size=int(0.16 * sw))
    R = ndi.gaussian_filter(R, 0.04 * sw)
    R = np.maximum(R, d + 1)
    z = np.sqrt(np.clip(2 * R * d - d * d, 0, None))
    # flatter garment (clothes are wider than deep), plus gentle chest curvature
    z = z * 0.62
    z = ndi.gaussian_filter(z, 1.5)
    # signed distance for boundary snapping
    sdf = ndi.distance_transform_edt(m) - ndi.distance_transform_edt(~m)
    sdf = ndi.gaussian_filter(sdf.astype(np.float32), 1.0)
    gy, gx = np.gradient(sdf)

    # ----- quad grid inside the silhouette
    gxs = np.arange(0, W, step); gys = np.arange(0, H, step)
    nx, ny = len(gxs), len(gys)
    inside_cell = np.zeros((ny - 1, nx - 1), bool)
    for j in range(ny - 1):
        for i in range(nx - 1):
            yc, xc = int(gys[j] + step / 2), int(gxs[i] + step / 2)
            inside_cell[j, i] = m[yc, xc]
    inside_cell = ndi.binary_opening(inside_cell, iterations=1) | ndi.binary_erosion(inside_cell, iterations=0) & inside_cell
    used = np.zeros((ny, nx), bool)
    used[:-1, :-1] |= inside_cell; used[1:, :-1] |= inside_cell; used[:-1, 1:] |= inside_cell; used[1:, 1:] |= inside_cell
    vid = -np.ones((ny, nx), int)
    vid[used] = np.arange(used.sum())
    jj, ii = np.where(used)
    px = gxs[ii].astype(np.float32); py = gys[jj].astype(np.float32)
    # boundary vertices: touch a non-inside cell
    cellpad = np.pad(inside_cell, 1)
    full = (cellpad[jj, ii] & cellpad[jj + 1, ii] & cellpad[jj, ii + 1] & cellpad[jj + 1, ii + 1])
    # cellpad indices: vertex (j,i) touches cells (j-1..j, i-1..i) -> padded (j..j+1, i..i+1)
    is_b = ~full
    # snap boundary verts onto the contour (sdf = 0)
    for _ in range(4):
        yi = np.clip(py.round().astype(int), 0, H - 1); xi = np.clip(px.round().astype(int), 0, W - 1)
        s = sdf[yi, xi]; g = np.stack([gx[yi, xi], gy[yi, xi]], 1)
        n = np.linalg.norm(g, axis=1, keepdims=True) + 1e-6
        mv = -(s[:, None]) * g / n
        px = np.where(is_b, px + mv[:, 0], px); py = np.where(is_b, py + mv[:, 1], py)
    yi = np.clip(py.round().astype(int), 0, H - 1); xi = np.clip(px.round().astype(int), 0, W - 1)
    zz = np.where(is_b, 0.0, z[yi, xi])
    # open boundary verts keep their thickness so the openings are real holes
    zo = z[yi, xi]
    is_open = is_b & (open_px[np.clip(yi, 0, H - 1), np.clip(xi, 0, W - 1)] |
                      ndi.binary_dilation(open_px, iterations=step)[yi, xi])
    zz = np.where(is_open, np.maximum(zo, 0), zz)
    nv = len(px)
    # faces for one panel
    F = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            if inside_cell[j, i]:
                F.append([vid[j, i], vid[j + 1, i], vid[j + 1, i + 1], vid[j, i + 1]])
    F = np.array(F)
    # ----- duplicate into back panel; merge closed boundary verts
    back_map = np.arange(nv) + nv
    merge = is_b & ~is_open
    back_map[merge] = np.arange(nv)[merge]
    keep_back = ~merge
    bidx = -np.ones(nv, int)
    bidx[keep_back] = nv + np.arange(keep_back.sum())
    back_map = np.where(merge, np.arange(nv), bidx)
    s = height_m / sh
    X = (px - cx) * s; Y = -(py - (y0 + y1) / 2) * s; Z = zz * s
    Vf = np.stack([X, Y, Z], 1)
    Vb = np.stack([X[keep_back], Y[keep_back], -Z[keep_back]], 1)
    V = np.concatenate([Vf, Vb])
    Fb = back_map[F][:, ::-1]
    faces = np.concatenate([F, Fb])
    # UVs: front image straight, back image mirrored & fitted to the front silhouette bbox
    uf = np.stack([(px - P) / w, 1 - (py - P) / h], 1)
    bys, bxs = np.where(ba)
    xn = (px - x0) / sw; yn = (py - y0) / sh
    ub = np.stack([(bxs.min() + (1 - xn) * (bxs.max() - bxs.min())) / bw,
                   1 - (bys.min() + yn * (bys.max() - bys.min())) / bh], 1)
    # per face-corner uv & material: front faces -> front image, back faces -> back image
    uv_corner = np.concatenate([uf[F], ub[F][:, ::-1]])
    mat = np.concatenate([np.zeros(len(F), int), np.ones(len(Fb), int)])
    # flutter weights: free-er toward hem and cuffs, firm at shoulders/collar
    flutter_f = np.clip((yn - 0.25) / 0.75, 0, 1) ** 1.2
    side = np.clip((np.abs(xn - 0.5) - 0.28) / 0.22, 0, 1) * (yn < 0.55)
    fl = np.clip(np.maximum(flutter_f, side), 0, 1)
    flutter = np.concatenate([fl, fl[keep_back]])
    return V.astype(np.float32), faces, uv_corner.astype(np.float32), mat, flutter.astype(np.float32)

if __name__ == '__main__':
    import sys
    V, F, UV, M, FL = build(sys.argv[1], sys.argv[2])
    print(V.shape, F.shape, V.min(0), V.max(0))
