import json, math
import numpy as np
A = json.load(open('refs/auto.json')); G = json.load(open('gray421_trace.json'))
manual = {
 'netter': dict(pts=[(380,380),(413,368),(463,365),(513,365),(563,368),(613,380),(647,400),(663,437),(665,470),(657,503),(630,527),(580,545),(530,552),(480,552),(430,545),(380,527),(350,493),(343,470),(347,437),(360,403)]),
 'graphic': dict(pts=[(97,330),(110,300),(140,288),(180,283),(220,284),(260,290),(290,300),(308,318),(312,335),(305,352),(280,366),(240,374),(200,376),(160,374),(125,365),(103,350)]),
}
# orientation to the watch's frame: Y toward the ulna (12), Z up = dorsal. (sx, sz): Y = sx (x - cx), Z = sz (y - cy) in image pixels (y down)
ORIENT = {'textbook': (-1, 1), 'netter': (-1, 1), 'diagram': (-1, 1), 'graphic': (1, 1), 'histology': (1, -1), 'gray421': (1, 1)}
LEVEL = {'textbook': 'carpus', 'netter': 'carpus', 'diagram': 'carpus', 'graphic': 'carpus (perspective: asymmetry only)', 'histology': 'carpus', 'gray421': 'watch: ends of radius and ulna'}
def smooth(Y, Z, N):
    cy_, cz_ = Y.mean(), Z.mean(); th = np.arctan2(Z - cz_, Y - cy_); r = np.hypot(Y - cy_, Z - cz_); o = np.argsort(th); th, r = th[o], r[o]
    if len(r) > 60:
        k = 7; rm = np.array([np.median(np.take(r, range(i - k, i + k + 1), mode='wrap')) for i in range(len(r))]); ok = np.abs(r - rm) <= 0.06 * rm; th, r = th[ok], r[ok]
    M = lambda t: np.column_stack([np.ones_like(t)] + [f(n * t) for n in range(1, N + 1) for f in (np.cos, np.sin)])
    c, *_ = np.linalg.lstsq(M(th), r, rcond=None); tt = np.linspace(-math.pi, math.pi, 721)[:-1]; rr = M(tt) @ c
    return cy_ + rr * np.cos(tt), cz_ + rr * np.sin(tt)
def perim(Y, Z): return np.sum(np.hypot(np.diff(np.r_[Y, Y[:1]]), np.diff(np.r_[Z, Z[:1]])))
def measure(Y, Z):
    i = np.argmax(Z); Yd, Zd = Y - Y[i], Z - Z[i]
    def two(sel):
        y, z = Yd[sel], Zd[sel]; return -np.sum((y ** 2 + z ** 2) * z) / (2 * np.sum(z * z))
    Rr = two((Zd > -10) & (Yd < 0) & (Yd > -29.6)); Ru = two((Zd > -10) & (Yd > 0) & (Yd < 22.3))
    def circ(sel):
        y, z = Yd[sel], Zd[sel]; M = np.c_[2 * y, 2 * z, np.ones_like(y)]; c, *_ = np.linalg.lstsq(M, y ** 2 + z ** 2, rcond=None); return math.sqrt(c[2] + c[0] ** 2 + c[1] ** 2)
    Er = circ((Yd < -20) & (Zd < -2) & (Zd > -16)); Eu = circ((Yd > 15) & (Zd < -2) & (Zd > -16))
    cent = (Y.max() + Y.min()) / 2 - Y[i]
    return dict(width=Y.max() - Y.min(), depth=Z.max() - Z.min(), apex_to_ulna_from_middle=-cent, R_radial=Rr, R_ulnar=Ru, edge_radial=Er, edge_ulnar=Eu,
                reach_radial=-Yd.min(), reach_ulnar=Yd.max(), drop26_r=-np.interp(-26, np.sort(Yd[(Yd < 0) & (Zd > -25)]), Zd[(Yd < 0) & (Zd > -25)][np.argsort(Yd[(Yd < 0) & (Zd > -25)])]),
                drop26_u=-np.interp(26, np.sort(Yd[(Yd > 0) & (Zd > -25)]), Zd[(Yd > 0) & (Zd > -25)][np.argsort(Yd[(Yd > 0) & (Zd > -25)])])), (Yd, Zd)
shapes, rows = {}, {}
srcs = {k: (np.array(v['pts'], float), v['cx'], v['cy']) for k, v in A.items()}
for k, v in manual.items(): p = np.array(v['pts'], float); srcs[k] = (p, p[:, 0].mean(), p[:, 1].mean())
srcs['gray421'] = (np.array(G['pts'], float), G['cx'], G['cy'])
for k, (p, cx, cy) in srcs.items():
    sx, sz = ORIENT[k]; Y, Z = sx * (p[:, 0] - cx), sz * (p[:, 1] - cy)
    Ys, Zs = smooth(Y, Z, 4 if k in manual else 6)
    s = 190.5 / perim(Ys, Zs); Ys, Zs = Ys * s, Zs * s
    m, (Yd, Zd) = measure(Ys, Zs); m['ratio'] = m['depth'] / m['width']; rows[k] = m; shapes[k] = (Yd, Zd)
    print('%-10s %-38s ratio %.2f  %4.1f x %4.1f  peak %+.1f toward ulna | back: R %5.1f radial, R %5.1f ulnar | edges R %4.1f radial, R %4.1f ulnar | 26 out: %.1f / %.1f down | reach %.1f / %.1f' % (
        k, LEVEL[k], m['ratio'], m['width'], m['depth'], m['apex_to_ulna_from_middle'], m['R_radial'], m['R_ulnar'], m['edge_radial'], m['edge_ulnar'], m['drop26_r'], m['drop26_u'], m['reach_radial'], m['reach_ulnar']))
# the median of the four face-on carpal sections, by angle round the back of the wrist's peak... aligned at the peak, compared by y
use = ['textbook', 'netter', 'diagram', 'histology']
grid = np.linspace(-38, 34, 145); top = []
for k in use:
    Yd, Zd = shapes[k]; d = Zd > -25
    for side in (grid,):
        zz = []
        for y in grid:
            sel = d & (np.abs(Yd - y) < 1.2)
            zz.append(Zd[sel].max() if sel.any() else np.nan)
        top.append(zz)
top = np.array(top); med = np.nanmedian(top, axis=0)
okm = ~np.isnan(med); gy, gz = grid[okm], med[okm]
def two_arcs_fit(y, z, ylo, yhi):
    sel = (y > ylo) & (y < yhi) & (z > -10); return -np.sum((y[sel] ** 2 + z[sel] ** 2) * z[sel]) / (2 * np.sum(z[sel] ** 2))
print('\nmedian of the four carpal sections (the top of the wrist only):  back R %.1f radial, R %.1f ulnar' % (two_arcs_fit(gy, gz, -29.6, 0), two_arcs_fit(gy, gz, 0, 22.3)))
keys = ['ratio', 'R_radial', 'R_ulnar', 'edge_radial', 'edge_ulnar', 'drop26_r', 'drop26_u', 'apex_to_ulna_from_middle']
print('median of the four (each measured):  ' + ', '.join('%s %.2f' % (k, np.median([rows[u][k] for u in use])) for k in keys))
print('graphic (perspective) says: edges radial %.1f vs ulnar %.1f; peak %+.1f toward the ulna' % (rows['graphic']['edge_radial'], rows['graphic']['edge_ulnar'], rows['graphic']['apex_to_ulna_from_middle']))
json.dump({'rows': rows, 'median_top': [list(gy), list(gz)], 'shapes': {k: [list(v[0]), list(v[1])] for k, v in shapes.items()}}, open('median.json', 'w'))
