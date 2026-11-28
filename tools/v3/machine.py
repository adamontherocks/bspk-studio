# v3's production check against the Makera Carvera Air (2026-11-27, Adam: "machine checks are the next move... Start it").
# Reads the STEP files model.py wrote (exports/v3/) and, per part, finds what the Air has to do and whether it can:
#   reach    which surfaces a cutter can see from the top, from the bottom, and which only from a side (the 4th axis or a fixture)
#   radii    the tightest concave curvature on the 3D surfaces (the largest ball end that finishes them) and the sharp inside edges
#            (an inside corner in plan comes out at the cutter's radius)
#   walls    the thinnest material, by rays shot inward from the surface
#   holes    every small bore: its size, depth and direction, so each gets a drill or a cutter
#   stock    the smallest blank each part fits, against Adam's stock
# Writes exports/v3/v3-machine.json and the sheet exports/v3/v3-machine-sheet.png.
#   .venv/bin/python tools/v3/machine.py
import json, math, os, sys
import numpy as np
import numba as nb
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepLProp import BRepLProp_SLProps
from OCP.ShapeAnalysis import ShapeAnalysis_Surface
from OCP.BRep import BRep_Tool
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepTopAdaptor import BRepTopAdaptor_FClass2d
from OCP.BRepTools import BRepTools
from OCP.TopAbs import TopAbs_IN, TopAbs_REVERSED
from OCP.TopExp import TopExp
from OCP.TopTools import TopTools_IndexedDataMapOfShapeListOfShape
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
from OCP.gp import gp_Pnt

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from params import *
STEP = os.path.join(ROOT, 'exports', SLUG)

# Adam's stock (VISION.md: the H-88 body from 3/4", Crescent's main plate from 1/2", Beta 2's plates from 3/8", 1/8", 1/16"; 2x1x1"
# delrin blocks; 1/16" acrylic for crystals) and the Air's ball ends worth naming (1/8" shank, 2 flutes, for plastics)
SHEETS = [('1/16"', 1.5875), ('1/8"', 3.175), ('1/4"', 6.35), ('3/8"', 9.525), ('1/2"', 12.7), ('3/4"', 19.05)]   # (1/4": v3.3's back, new stock)
BLOCK = (50.8, 25.4, 25.4)
BALLS = [3.175, 2.0, 1.5, 1.0, 0.8]              # ball end diameters
HOLD = 4.0                                       # blank margin round a 3D part each side (tabs, the vise, the cutter's clearance)


# ---------------------------------------------------------------- the mesh, face by face
def mesh(shape, tol=0.03, ang=0.2, max_edge=0.8):
    """the solid's triangles, each with the solid's own outward normal at its middle (from the face's parameters there, so a sliver along an
    edge doesn't carry a skewed one)"""
    from OCP.TopLoc import TopLoc_Location
    V, UV, T, F = [], [], [], []; faces = shape.Faces()
    for i, f in enumerate(faces):
        f.tessellate(tol, ang)
        loc = TopLoc_Location(); tri = BRep_Tool.Triangulation_s(f.wrapped, loc)
        if tri is None: continue
        tr = loc.Transformation(); o = len(V)
        for j in range(1, tri.NbNodes() + 1):
            q = tri.Node(j).Transformed(tr); V.append((q.X(), q.Y(), q.Z())); w = tri.UVNode(j); UV.append((w.X(), w.Y()))
        rev = f.wrapped.Orientation() == TopAbs_REVERSED
        for j in range(1, tri.NbTriangles() + 1):
            a_, b_, c_ = tri.Triangle(j).Get()
            if rev: b_, c_ = c_, b_
            T.append((a_ - 1 + o, b_ - 1 + o, c_ - 1 + o)); F.append(i)
    V = np.array(V); UV = np.array(UV); T = np.array(T, dtype=np.int64); F = np.array(F)
    for _ in range(8):                                                # split long triangles (a swept skin tessellates into slivers
        P = V[T]; L = np.linalg.norm(P[:, [1, 2, 0]] - P, axis=2)    # top to bottom, and each triangle is judged by its middle)
        k = np.argmax(L, axis=1); big = L[np.arange(len(T)), k] > max_edge
        if not big.any(): break
        Tb, Fb, kb = T[big], F[big], k[big]
        a_ = Tb[np.arange(len(Tb)), kb]; b_ = Tb[np.arange(len(Tb)), (kb + 1) % 3]; c_ = Tb[np.arange(len(Tb)), (kb + 2) % 3]
        mid = np.arange(len(V), len(V) + len(Tb)); V = np.vstack([V, (V[a_] + V[b_]) / 2]); UV = np.vstack([UV, (UV[a_] + UV[b_]) / 2])
        T = np.vstack([T[~big], np.stack([a_, mid, c_], 1), np.stack([mid, b_, c_], 1)]); F = np.concatenate([F[~big], Fb, Fb])
    P = V[T]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); a = 0.5 * np.linalg.norm(n, axis=1)
    keep = a > 1e-9; T, F, P, n, a = T[keep], F[keep], P[keep], n[keep], a[keep]
    n = n / (2 * a[:, None])
    if np.sum(np.einsum('ij,ij->i', P[:, 0], n) * a) < 0: n = -n; T = T[:, ::-1]; P = V[T]   # outward
    uvc = UV[T].mean(axis=1); ad = {}
    for k in range(len(T)):                                           # the solid's own normal at each triangle's middle
        fi = F[k]; f = faces[fi]
        if fi not in ad: ad[fi] = (BRepAdaptor_Surface(f.wrapped), f.wrapped.Orientation() == TopAbs_REVERSED)
        srf, rv = ad[fi]; pr = BRepLProp_SLProps(srf, float(uvc[k, 0]), float(uvc[k, 1]), 1, 1e-7)
        if pr.IsNormalDefined():
            q = pr.Normal(); nt = np.array([q.X(), q.Y(), q.Z()]) * (-1 if rv else 1)
            if nt @ n[k] > 0.0: n[k] = nt                             # (it agrees with the triangle's side; a degenerate spot keeps the triangle's)
    return dict(V=V, T=T, F=F, P=P, n=n, a=a, c=P.mean(axis=1))


@nb.njit(cache=True)
def _raster(U, Vv, H, u0, v0, h, nu, nv):
    Z = np.full((nu, nv), -1e9)
    for k in range(U.shape[0]):
        ux, vy, hz = U[k], Vv[k], H[k]
        i0 = max(int((ux.min() - u0) / h), 0); i1 = min(int((ux.max() - u0) / h) + 1, nu - 1)
        j0 = max(int((vy.min() - v0) / h), 0); j1 = min(int((vy.max() - v0) / h) + 1, nv - 1)
        d = (vy[1] - vy[2]) * (ux[0] - ux[2]) + (ux[2] - ux[1]) * (vy[0] - vy[2])
        if abs(d) < 1e-14: continue
        for i in range(i0, i1 + 1):
            x = u0 + (i + 0.5) * h
            for j in range(j0, j1 + 1):
                y = v0 + (j + 0.5) * h
                l1 = ((vy[1] - vy[2]) * (x - ux[2]) + (ux[2] - ux[1]) * (y - vy[2])) / d
                l2 = ((vy[2] - vy[0]) * (x - ux[2]) + (ux[0] - ux[2]) * (y - vy[2])) / d
                l3 = 1.0 - l1 - l2
                if l1 >= -1e-9 and l2 >= -1e-9 and l3 >= -1e-9:
                    z = l1 * hz[0] + l2 * hz[1] + l3 * hz[2]
                    if z > Z[i, j]: Z[i, j] = z
    return Z


def frame(d):
    """two axes square to d and d itself: (u, v, h)"""
    d = np.asarray(d, float); d = d / np.linalg.norm(d)
    a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(a, d); u /= np.linalg.norm(u); v = np.cross(d, u)
    return u, v, d


def heightmap(M, d, h=0.04):
    u, v, w = frame(d); P = M['P']
    U, Vv, Hh = P @ u, P @ v, P @ w
    u0, v0 = U.min() - 1, Vv.min() - 1; nu = int((U.max() + 1 - u0) / h) + 1; nv = int((Vv.max() + 1 - v0) / h) + 1
    return (u, v, w, _raster(U, Vv, Hh, u0, v0, h, nu, nv), u0, v0, h)


def visible(c, n, hm, off=0.1, tol=0.03):
    u, v, w, Z, u0, v0, h = hm; q = c + off * n
    i = np.clip(((q @ u - u0) / h).astype(int), 0, Z.shape[0] - 1); j = np.clip(((q @ v - v0) / h).astype(int), 0, Z.shape[1] - 1)
    return (n @ w > -0.1) & (q @ w >= Z[i, j] - tol)


def seen_from(M, d, h=0.04, off=0.1, tol=0.03):
    """which triangles a cutter coming along -d (from the d side) can see: facing it (or square to it) and nothing above"""
    return visible(M['c'], M['n'], heightmap(M, d, h), off, tol)


@nb.njit(cache=True, parallel=True)
def _rays(O, D, P, tmax):
    out = np.full(O.shape[0], tmax); hit = np.full(O.shape[0], -1)
    for r in nb.prange(O.shape[0]):
        o, d = O[r], D[r]; best = tmax; bk = -1
        for k in range(P.shape[0]):
            e1 = P[k, 1] - P[k, 0]; e2 = P[k, 2] - P[k, 0]
            px = d[1] * e2[2] - d[2] * e2[1]; py = d[2] * e2[0] - d[0] * e2[2]; pz = d[0] * e2[1] - d[1] * e2[0]
            det = e1[0] * px + e1[1] * py + e1[2] * pz
            if abs(det) < 1e-12: continue
            inv = 1.0 / det; tx = o[0] - P[k, 0, 0]; ty = o[1] - P[k, 0, 1]; tz = o[2] - P[k, 0, 2]
            uu = (tx * px + ty * py + tz * pz) * inv
            if uu < 0 or uu > 1: continue
            qx = ty * e1[2] - tz * e1[1]; qy = tz * e1[0] - tx * e1[2]; qz = tx * e1[1] - ty * e1[0]
            vv = (d[0] * qx + d[1] * qy + d[2] * qz) * inv
            if vv < 0 or uu + vv > 1: continue
            t = (e2[0] * qx + e2[1] * qy + e2[2] * qz) * inv
            if 1e-4 < t < best: best = t; bk = k
        out[r] = best; hit[r] = bk
    return out, hit


def walls(M, n_max=8000, seed=1):
    """the material's thickness under each sampled surface point: a ray straight in, to where it comes out through a face turned the
    other way (within 60°). A ray that leaves through a neighbouring face at a corner is the corner, not a wall, so it doesn't count."""
    rng = np.random.default_rng(seed); k = len(M['a'])
    idx = rng.choice(k, size=min(n_max, k), replace=False, p=M['a'] / M['a'].sum())
    O = M['c'][idx] - 0.002 * M['n'][idx]; D = -M['n'][idx]
    t, hit = _rays(O, D, M['P'], 50.0)
    opp = (hit >= 0) & (np.einsum('ij,ij->i', M['n'][idx], M['n'][np.maximum(hit, 0)]) < -0.5)   # (faces within 60° of facing each other)
    return idx[opp], t[opp]


# ---------------------------------------------------------------- the B-rep: curvature, sharp inside edges, holes
def face_normal_curv(face, u, v):
    s = BRepAdaptor_Surface(face.wrapped); pr = BRepLProp_SLProps(s, u, v, 2, 1e-7)
    if not pr.IsNormalDefined() or not pr.IsCurvatureDefined(): return None
    n = pr.Normal(); n = np.array([n.X(), n.Y(), n.Z()])
    k1, k2 = pr.MaxCurvature(), pr.MinCurvature()
    if face.wrapped.Orientation() == TopAbs_REVERSED: n = -n; k1, k2 = -k1, -k2
    return n, k1, k2


def concave_radii(shape, grid=9):
    """per face, the tightest concave radius sampled over it (OCC's curvature is positive where the surface bends toward its normal;
    with the normal outward that's concave)"""
    out = []
    for fi, f in enumerate(shape.Faces()):
        gt = f.geomType()
        if gt == 'PLANE': continue
        u0, u1, v0, v1 = BRepTools.UVBounds_s(f.wrapped)
        cls = BRepTopAdaptor_FClass2d(f.wrapped, 1e-6); best = None
        from OCP.gp import gp_Pnt2d
        for i in range(grid):
            for j in range(grid):
                u = u0 + (u1 - u0) * (i + 0.5) / grid; v = v0 + (v1 - v0) * (j + 0.5) / grid
                if cls.Perform(gp_Pnt2d(u, v)) != TopAbs_IN: continue
                r = face_normal_curv(f, u, v)
                if r is None: continue
                k = max(r[1], r[2])
                if k > 1e-3 and (best is None or k > best[0]):
                    p = BRepAdaptor_Surface(f.wrapped).Value(u, v); best = (k, (p.X(), p.Y(), p.Z()))
        if best: out.append(dict(face=fi, type=gt, r=1.0 / best[0], at=[round(c, 2) for c in best[1]], area=f.Area()))
    return out


_SAS = {}


def normal_at(face, p):
    k = (face.hashCode(), int(face.wrapped.Orientation()))            # one projector per face: building it is what's slow (0.5 s a call on
    sa = _SAS.get(k)                                                  # v3.3's one-piece inner face), reusing it is quick
    if sa is None: sa = _SAS[k] = ShapeAnalysis_Surface(BRep_Tool.Surface_s(face.wrapped))
    uv = sa.ValueOfUV(gp_Pnt(*p), 1e-6)
    r = face_normal_curv(face, uv.X(), uv.Y()); return None if r is None else r[0]


def sharp_inside_edges(shape, min_deg=20.0, eps=0.02, acute=None):
    """edges where two faces meet at an inside angle sharper than 180 - min_deg: a cutter leaves its own radius there. With a list for
    acute, the convex edges sharper than 70° (feather edges) go into it."""
    m = TopTools_IndexedDataMapOfShapeListOfShape(); TopExp.MapShapesAndAncestors_s(shape.wrapped, TopAbs_EDGE, TopAbs_FACE, m)
    solid = shape.wrapped; out = []
    for i in range(1, m.Extent() + 1):
        e = cq.Edge(m.FindKey(i)); fl = m.FindFromIndex(i)
        if fl.Size() != 2 or e.Length() < 0.05: continue
        f1, f2 = [cq.Face(f) for f in fl]
        p = e.positionAt(0.5); p = (p.x, p.y, p.z)
        n1, n2 = normal_at(f1, p), normal_at(f2, p)
        if n1 is None or n2 is None: continue
        ang = math.degrees(math.acos(max(-1.0, min(1.0, float(n1 @ n2)))))
        if ang < min_deg: continue
        q = np.array(p) + eps * (n1 - n2) / max(1e-9, np.linalg.norm(n1 - n2))
        c = BRepClass3d_SolidClassifier(solid, gp_Pnt(*q), 1e-7)
        t = e.tangentAt(0.5); t = np.array([t.x, t.y, t.z])
        if c.State() != TopAbs_IN:                                     # (convex: that point is in the air)
            if ang > 110.0 and acute is not None:                     # a convex edge sharper than 70°: a feather edge
                acute.append(dict(at=[round(v, 2) for v in p], len=round(e.Length(), 2), angle=round(180 - ang, 1)))
            continue
        out.append(dict(at=[round(v, 2) for v in p], len=round(e.Length(), 2), angle=round(180 - ang, 1),
                        vertical=bool(abs(t[2]) > 0.96), normals=[[round(v, 2) for v in n1], [round(v, 2) for v in n2]]))
    return out


def holes(shape, r_max=2.0):
    """the small bores: concave cylinders up to r_max, grouped by axis"""
    out = {}
    for f in shape.Faces():
        if f.geomType() != 'CYLINDER': continue
        ad = BRepAdaptor_Surface(f.wrapped); cyl = ad.Cylinder(); r = cyl.Radius()
        if r > r_max: continue
        u0, u1, v0, v1 = BRepTools.UVBounds_s(f.wrapped)
        if u1 - u0 < math.radians(170): continue                       # (a fillet's quarter round, not a bore)
        bb = f.BoundingBox(); pp = ad.Value((u0 + u1) / 2, (v0 + v1) / 2); c = np.array([pp.X(), pp.Y(), pp.Z()])
        n = normal_at(f, tuple(c)); ax = cyl.Axis().Direction(); ax = np.array([ax.X(), ax.Y(), ax.Z()])
        loc = cyl.Axis().Location(); lo = np.array([loc.X(), loc.Y(), loc.Z()])
        radial = c - lo; radial -= (radial @ ax) * ax
        if n is None or np.linalg.norm(radial) < 1e-9 or n @ radial > 0: continue   # (outward-facing: a pin, not a bore)
        lo = lo + ((np.array([bb.xmin + bb.xmax, bb.ymin + bb.ymax, bb.zmin + bb.zmax]) / 2 - lo) @ ax) * ax   # (its middle)
        if abs(ax[np.argmax(np.abs(ax))]) < 0.99: continue
        k = int(np.argmax(np.abs(ax))); axis = 'xyz'[k]
        key = (axis, round(r * 2, 2)) + tuple(round(float(lo[i]), 1) for i in range(3) if i != k)
        span = (bb.xmin, bb.xmax) if k == 0 else (bb.ymin, bb.ymax) if k == 1 else (bb.zmin, bb.zmax)
        g = out.setdefault(key, dict(axis=axis, d=round(r * 2, 2), at=[round(float(v), 2) for v in lo], span=list(span)))
        g['span'] = [min(g['span'][0], span[0]), max(g['span'][1], span[1])]
    for g in out.values(): g['depth'] = round(g['span'][1] - g['span'][0], 2); g['span'] = [round(v, 2) for v in g['span']]
    return sorted(out.values(), key=lambda g: (g['axis'], g['d'], g['at']))


# ---------------------------------------------------------------- per part
def check(name, shape, sides):
    M = mesh(shape); A = M['a']; tot = A.sum()
    hms = {k: heightmap(M, d) for k, d in sides.items()}
    seen = {k: visible(M['c'], M['n'], hm) for k, hm in hms.items()}

    top, bot = seen.get('top', np.zeros(len(A), bool)), seen.get('bottom', np.zeros(len(A), bool))
    side = np.zeros(len(A), bool)
    for k, s in seen.items():
        if k not in ('top', 'bottom'): side |= s
    only_side = ~top & ~bot & side; none = ~top & ~bot & ~side
    regions = []
    for mask, what in ((only_side, 'side only'), (none, 'nothing reaches')):
        for fi in np.unique(M['F'][mask]):
            sel = mask & (M['F'] == fi); a = A[sel].sum()
            if a < 0.02: continue
            c = (M['c'][sel] * A[sel, None]).sum(0) / a
            regions.append(dict(what=what, face=int(fi), area=round(float(a), 3), at=[round(float(v), 2) for v in c],
                                from_=[k for k, s in seen.items() if k not in ('top', 'bottom') and s[sel].any()]))
    idx, t = walls(M)
    thin = []
    order = np.argsort(t)
    for k in order:
        if t[k] >= 1.0: break
        p = M['c'][idx[k]]
        if any(np.linalg.norm(p - np.array(q['at'])) < 1.5 for q in thin): continue
        thin.append(dict(t=round(float(t[k]), 2), at=[round(float(v), 2) for v in p]))
        if len(thin) >= 12: break
    acute = []
    lo, hi = M['V'].min(0), M['V'].max(0)                             # (from the mesh: OCC's boxes carry its tolerances)
    rep = dict(part=name, bbox=[round(float(v), 2) for v in (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])],
               size=[round(float(v), 2) for v in hi - lo], volume=round(shape.Volume(), 1), area=round(float(tot), 1),
               reach={'top': round(float(A[top].sum() / tot), 4), 'bottom': round(float(A[bot].sum() / tot), 4),
                      'top_and_bottom': round(float(A[top & bot].sum() / tot), 4), 'side_only': round(float(A[only_side].sum() / tot), 4),
                      'none': round(float(A[none].sum() / tot), 4)},
               side_regions=sorted(regions, key=lambda r: -r['area']),
               wall_min=round(float(t.min()), 2), thin_spots=thin,
               concave=sorted(concave_radii(shape), key=lambda r: r['r'])[:20],
               inside_edges=sharp_inside_edges(shape, acute=acute), acute_edges=acute, holes=holes(shape))
    return rep, M, dict(top=top, bot=bot, side=only_side, none=none)


def stock_for(size, margin=HOLD):
    x, y, z = sorted(size[:2], reverse=True) + [size[2]]
    sheet = next(((n, t) for n, t in SHEETS if t >= z + 0.5), None)
    return dict(plan=[round(x + 2 * margin, 1), round(y + 2 * margin, 1)], thick=round(z, 2),
                sheet=sheet[0] if sheet else None, sheet_t=sheet[1] if sheet else None, face_off=round(sheet[1] - z, 2) if sheet else None,
                fits_block=bool(x + 2 * margin <= BLOCK[0] and y + 2 * margin <= BLOCK[1] and z <= BLOCK[2]))


def flat_stock(t):
    """a flat part takes the thinnest sheet at least as thick (within 0.05), faced down if it's thicker by more than that"""
    n, s = next(((n, s) for n, s in SHEETS if s >= t - 0.05), SHEETS[-1])
    return n, s, round(max(0.0, s - t), 2)


def where(p):
    """a case thin spot, named"""
    x, y, z = p
    if z > Z_LEDGE0 - 0.2: return "the crystal's ledge, 0.9 by design; the ring backs it"
    if abs(x) > 20 and abs(abs(y) - PIVOT_Y) < 1.5: return "the hinge taps' flat ends, to the cavity"
    if any(abs(abs(y) - abs(sy)) < 1.5 and abs(abs(x) - abs(sx)) < 1.5 for sx, sy in BACK_SCREWS): return "the back screws' taps, to the cavity"
    return 'at (%.1f, %.1f, %.1f)' % (x, y, z)


def feather(e):
    """a feather edge, named"""
    x, y, z = e['at']
    if abs(abs(y) - PIVOT_Y) < SHOULDER['seat_d'] and abs(x) > ARM_OUT - 1.5: return "the head's seat breaking into the top roll"
    return '(%.1f, %.1f, %.1f) %.0f°' % (x, y, z, e['angle'])


def back_feathers(edges, wall=None):
    """Name the back's sharp edges: the rim at the joint is the pill's own slope meeting the flat seam."""
    rim = [e for e in edges if abs(e['at'][2] - Z_JOINT) < 0.05]
    rest = [e for e in edges if e not in rim]
    out = []
    if rim:
        a = min(e['angle'] for e in rim)
        out.append(f"{len(rim)} are its rim at the joint ({a:.1f}°: the pill's slope there meets the flat seam; the case's edge above is the matching {180 - a:.1f}°, and the two are finished together, flush)")
    if rest:
        out.append(f"{len(rest)} the crown tongue's edges ({min(e['angle'] for e in rest):.0f}°)")
    return "; the back's: " + ", ".join(out) + (f". Its {wall} 'thin wall' is that rim measured near its tip" if rim and wall is not None and wall < 0.5 else '')

def plan(R):
    """the production plan and the lines for the sim's checks, from the analysis R"""
    c, l, b = R['case'], R['lug12'], R['back']
    oct_corner = 1.5875 * (1 / math.sin(math.radians(67.5)) - 1)    # what a 1/8" cutter's radius takes from a 135° corner
    end_wall = round(min(t['t'] for t in c['thin_spots']), 2) if c['thin_spots'] else c['wall_min']
    lug_conc = min((r['r'] for r in l['concave'] if r['type'] not in ('CYLINDER',)), default=None)
    slot_corner = [e for e in l['inside_edges'] if e['vertical'] and abs(abs(e['at'][0]) - (STRAP_W / 2 + STRAP_GAP)) < 0.05 and e['len'] > 3]
    bar_holes = [h for h in l['holes'] if abs(h['d'] - BAR['tip_d']) < 0.01]
    bars_reach = not any(r['what'] == 'nothing reaches' and r['area'] > 0.5 for r in l['side_regions'])
    case_side = sorted({round(abs(r['at'][0]), 1) for r in c['side_regions']})
    cs, ls = c['stock'], l['stock']
    n_back, t_back, f_back = flat_stock(b['size'][2]); n_ring, t_ring, f_ring = flat_stock(R['ring']['size'][2])
    n_cry, t_cry, f_cry = flat_stock(R['crystal']['size'][2])
    parts = [
        dict(part='Case', stock=f"{cs['sheet']} delrin, a {cs['plan'][0]:.0f} x {cs['plan'][1]:.0f} blank ({c['size'][0]:.1f} x {c['size'][1]:.1f} x {c['size'][2]:.1f}; {cs['face_off']:.1f} faced off)",
             setups=[
                 ('1, back up, the blank in the vise (6 of grip)',
                  ([f"face to the joint (z {Z_JOINT}); the cavity, {Z_LEDGE0 - Z_JOINT:.1f} deep, with the room for the back's sleeve and its four boss channels (open at the joint, so the back slides in): 1/8\" flat end mill with 11+ of flute (the cushion's corners are R{MOV_CUSH['Rc'] + CLR:.1f})",
                    "the crown's slit up from the joint: 2.5 flat end mill, 2.6 wide, to the stem's axis + 1.3",
                    "the back (its cup already cut, its outside 1.0 oversize) slid on",
                    "the round from the back's underside up to 0.5 past the centre line, case and back together (so their seam is flush): Ø1/8\" ball, 0.2 stepover"] if V33 else
                   [f"face to the case's back; the cavity, 12.4 deep: 1/8\" flat end mill with 13+ of flute (its eight 135° corners come out R1.59, which takes {oct_corner:.2f} from each: the movement keeps {CLR - oct_corner:.2f})",
                   "the crown's slit up from the back: 2.5 flat end mill, 2.6 wide, to the stem's axis + 1.3",
                   f"the four back screws' tap holes: Ø{BACK_SCREW['tap']} x {BACK_SCREW['tap_depth']} (drill)",
                   "the back plate (holes and countersinks already in it, 1.0 oversize) screwed on with its own screws",
                   "the side from the back plate's underside up to 0.5 past the widest point, case and back plate together (so their seam is flush): Ø1/8\" ball, 0.2 stepover"])),
                 ('2, face up, on a fixture plate',
                  ["the plate: a boss milled to the cavity's cushion locates it; two clamps on the joint face hold it" if V33 else
                   "the plate: a boss milled to the cavity's octagon locates it; the back plate's four screws, longer, hold it through the plate",
                   "the rest of the blank; the bezel's roll and crest: Ø1/8\" ball, 0.2 stepover, meeting setup 1 at the widest point (the side is vertical there; sand the witness line)",
                   "the crystal's pocket, 2.0 deep, corners R4.3, and the window through to the cavity, corners R3.4: 1/8\" flat end mill"]),
                 ('3, the sides, the fixture plate on the 4th axis (a stub in the chuck, the tailstock on the other end), turned ±90°',
                  [(f"the shoulders' pilot sockets at {', '.join(f'x ±{v}' for v in case_side[:1])}: Ø{SHOULDER['spot_d']}, a snug fit on the Ø2 shoulder, {X_SURF_PIVOT - SPOT_X:.2f} deep at the centre (1.5 flat end mill in a helix; size it on the fit coupon first)"
                    if SHOULDER.get('pilot') else f"the hinges' seats at {', '.join(f'x ±{v}' for v in case_side[:1])}: Ø{SHOULDER['spot_d']} spot faces, {X_SURF_PIVOT - SPOT_X:.2f} deep at the centre (Ø2.0 flat end mill in a helix)"),
                   (f"their clearance holes, Ø{SLEEVE['clear']}, through to the boss channels; with the back slid on, the bosses drilled Ø{SHOULDER['tap']} " + ("right through them (Adam: a through tap is easier than a dead stop)" if SLEEVE.get('through') else f"x {SLEEVE['engage']}, flat-bottomed") + "; tap M1.6 by hand" if SLEEVE else
                    f"their taps: Ø{SHOULDER['tap']} x {SHOULDER['tap_depth']}, flat-bottomed (drill, then square with a Ø1.0 flat end mill), {SPOT_X - SHOULDER['tap_depth'] - (HX + CLR):.2f} to the cavity; tap M1.6 by hand (bottoming tap)")])],
             notes=[f"thinnest wall {end_wall} ({where(c['thin_spots'][0]['at']) if c['thin_spots'] else ''})",
                    'no concave curvature on the case’s skin: any ball finishes it; the 1/8" gives the smoothest scallop']),
        dict(part='Lug swivels (two)', stock=f"{ls['sheet']} delrin, {ls['plan'][0]:.0f} x {ls['plan'][1]:.0f} each ({l['size'][0]:.1f} x {l['size'][1]:.1f} x {l['size'][2]:.1f}; {ls['face_off']:.1f} faced off), both in one framed piece",
             setups=[
                 ('1, top up',
                  ["the tops: lugs, rolls and knuckles (Ø1/8\" ball, 0.2 stepover)" + ("" if V33 else "; the inner face that follows the case (it leans so the top setup sees it)"),
                   "the strap's slot: its inside faces flat at x ±12.1 (1/8\" flat end mill); finish its two inside corners with a 1.5 flat end mill (R0.75 keeps the strap's loop clear)",
                   "profile round each swivel to full depth, four tabs to the frame; two Ø3 dowel holes through the frame into the spoilboard"]),
                 ('2, flipped on the dowels', ["the underside's rolls and the knuckles' undersides: Ø1/8\" ball, 0.2 stepover"]
                  + (["the inner face that wraps the case: it drops straight below the pill's widest line, so this setup reaches all of it (Ø1/8\" ball)"] if V33 else [])),
                 ('3, the hinge bores, the frame on the 4th axis, turned ±90° so each arm\'s outside faces up',
                  [f"Ø{SHOULDER['bore']} through the arm, then the head's seat Ø{SHOULDER['seat_d']} x {SHOULDER['seat_depth']:.2f} (1/8\" flat end mill plunge, or Ø2.0 in a helix)"])],
             notes=[f"smallest concave radius on the skin {lug_conc:.1f}: the Ø1/8\" ball (R1.59) finishes all of it" if lug_conc else '',
                    f"thinnest wall {l['wall_min']} (over the head's seat, under the rolled top edge)",
                    ("the spring bars' holes: no cutter reaches them (each faces the other lug across the 24.2 slot); Adam drills them by hand, Ø0.85 x 1.2 blind"
                     if BAR.get('holes') == 'by hand' else "the spring bars' holes: no cutter reaches them (each faces the other lug across the 24.2 slot); see the decision") if not bars_reach else '']),
        (dict(part='Back (a cup)', stock=f"{b['stock']['sheet']} delrin, {b['stock']['plan'][0]:.0f} x {b['stock']['plan'][1]:.0f} ({b['size'][2]:.2f} tall with its sleeve)",
              setups=[('1, inside up, in the vise', [f"the movement's pocket, the sleeve ({SLEEVE['t']} thick, to z {SLEEVE['top']}) and its bosses ({SLEEVE['boss_t']} at the hinges), the crown's slot and cradle, the tongue: 1/8\" flat end mill; keep stock round the sleeve until its outside is done; the outline 1.0 oversize"]),
                      ('then on the case', ["slid in, its round finished with the case's in the case's setup 1 (the seam flush); the bosses tapped through the case's clearance holes in the case's setup 3"])],
              notes=["the sleeve is the thinnest wall (1.4): rough the inside, then the outside, then finish both"]) if SLEEVE else
         dict(part='Back plate', stock=f"{n_back} delrin as it comes ({t_back}; the plate is {b['size'][2]:.2f})" + (f", faced {f_back}" if f_back > 0.05 else ''),
             setups=[('1, underside up, on tape', [f"four Ø{BACK_SCREW['clear']} holes and Ø{BACK_SCREW['csk_d']} 90° countersinks (chamfer mill), the outline 1.0 oversize"]),
                     ('then on the case', ["its edge is finished with the case's side in the case's setup 1, so the two meet flush"])],
             notes=[])),
        dict(part='Crystal, ring, dial plate', stock=f"crystal: {n_cry} acrylic ({t_cry}, the pocket's 1.5 takes it); ring and dial: {n_ring} delrin faced to {R['ring']['size'][2]:.2f} ({f_ring} off)",
             setups=[('1, on tape', ["outlines and the ring's window (corners R3.4): 1/8\" flat end mill; the dial's two disc apertures; its lettering (BSPK 1.5, HEMISTICH 0.9 tall) with a 20° V-bit, 0.1 tip, 0.1 deep; the sim's Resolve shows each as the cutter leaves it"])],
             notes=[])]
    tools = ['1/8" flat end mill with 13+ of flute (the cavity)', '2.5, 2.0, 1.5, 1.0 flat end mills', 'Ø1/8" (3.175) 2-flute ball end mill, 10+ of reach (new: the 3D skins)',
             *((f'Ø{SHOULDER["tap"]} drill (4 tap holes, through the bosses)', 'M1.6 plug tap (new; the bosses are through, so no bottoming tap)', '20° V-bit, 0.1 tip (the dial\'s lettering)') if SLEEVE and SLEEVE.get('through') else
               ('Ø1.25 drill (8 tap holes)', 'M1.6 bottoming tap (new)', '90° chamfer mill or V-bit (countersinks)', '20° V-bit, 0.1 tip (the dial\'s lettering)'))]
    decisions = [dict(q="The spring bars' holes (Ø0.85, 1.2 deep, in each lug's inside face): no cutter can reach them, because each faces the other lug across the 24.2 slot.",
                      options=["(recommended) keep them blind and drill them by hand: a guide block milled on the Air sits in the slot with a Ø0.85 bushing at each hole",
                               "drill through each lug from outside on the 4th axis: quick, but a Ø0.85 hole shows on every lug's outer flank",
                               "blind on the 4th axis with a long micro drill: needs 26+ of reach past a 1/8\" shank, a special tool"]) if not bars_reach and BAR.get('holes') != 'by hand' else None,
                 dict(q=f"Stock: the case needs {cs['sheet']} delrin, {cs['plan'][0]:.0f} x {cs['plan'][1]:.0f}; it and each swivel are too big for the 2x1x1\" blocks.", options=[])]
    lines = [dict(text=f"Case: {cs['sheet']} delrin {cs['plan'][0]:.0f} x {cs['plan'][1]:.0f}; 3 setups (back, face on a fixture plate, sides on the 4th axis)"),
             dict(text=f"Case: reach from top {c['reach']['top']:.0%}, back {c['reach']['bottom']:.0%}, the rest from the sides (the hinges' seats and {'clearance holes' if SLEEVE else 'taps'})"),
             dict(text=f"Case: thinnest wall {end_wall} mm ({where(c['thin_spots'][0]['at']) if c['thin_spots'] else ''}); "
                  + (f"the cavity follows the cushion movement (corners R{MOV_CUSH['Rc'] + CLR:.1f})" if V33 else f"cavity corners R1.59 leave the movement {CLR - oct_corner:.2f}")),
             dict(text=f"Swivels: {ls['sheet']} delrin {ls['plan'][0]:.0f} x {ls['plan'][1]:.0f} each; 3 setups (top, flipped, hinge bores on the 4th axis)"),
             dict(text=f"Swivels: tightest concave skin R{lug_conc:.1f}, so the Ø1/8\" ball finishes it all; thinnest wall {l['wall_min']} mm"),
             dict(text=f"Feather edges (sharper than 70°): case {len(c['acute_edges'])}, swivels {len(l['acute_edges'])}, back {len(b['acute_edges'])}"
                  + (f"; the swivels' at {', '.join(feather(e) for e in l['acute_edges'][:3])}" if l['acute_edges'] else '')
                  + (back_feathers(b['acute_edges'], b['wall_min']) if SLEEVE and b['acute_edges'] else '')),
             dict(text=f"Swivels: slot corners R0.75 (1.5 end mill) keep the strap's loop clear" if slot_corner else 'Swivels: slot corners fine'),
             (dict(text="Spring bars' holes: no cutter reaches them (they face each other across the slot); drilled by hand, Ø0.85 x 1.2 blind (Adam)")
              if BAR.get('holes') == 'by hand' else dict(text="Spring bars' holes: nothing reaches them (they face each other across the slot); a decision for Adam", bad=True))
             if not bars_reach else dict(text="Spring bars' holes: reachable"),
             dict(text=(f"Back: a cup from {b['stock']['sheet']} delrin; its sleeve takes the hinge screws ({SLEEVE['engage']} of thread in each boss); its round finished on the case, flush" if SLEEVE else
                        f"Back plate: {n_back} delrin; edge finished on the case, flush with its side")),
             *([dict(text=(f"Hinge screws: {SHOULDER['part']}, Ø2 x {SHOULDER['len']:.0f} shoulder piloted {X_SURF_PIVOT - SPOT_X:.2f} into the case; M1.6 x {SHOULDER['thread']} stock thread, {SLEEVE['engage']} in each boss, ending {SHOULDER['end_to_cup']} short of the cup's inside (no grinding)"
                          if SHOULDER.get('pilot') else f"Hinge screws: M1.6, Ø2 shoulder, {SHOULDER['thread_need']} of thread past the shoulder" + (" (ground to end 0.1 inside the cup)" if SLEEVE.get('through') else " (longer is fine: grind any excess)")))] if SLEEVE else []),
             dict(text=f"Ring and dial: {n_ring} delrin faced to {R['ring']['size'][2]:.2f}; crystal {n_cry} acrylic"),
             dict(text="New tools: Ø1/8\" ball end mill (10+ reach), M1.6 " + ("plug tap (the bosses are tapped through)" if SLEEVE and SLEEVE.get('through') else "bottoming tap"), bad=False)]
    return dict(parts=parts, tools=tools, decisions=[d for d in decisions if d], lines=lines)


@nb.njit(cache=True)
def _zbuf(X, Y, Z, W, H):
    zb = np.full((H, W), -1e9); idb = np.full((H, W), -1)
    for k in range(X.shape[0]):
        x, y, z = X[k], Y[k], Z[k]
        x0 = max(int(x.min()), 0); x1 = min(int(x.max()) + 1, W - 1); y0 = max(int(y.min()), 0); y1 = min(int(y.max()) + 1, H - 1)
        d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(d) < 1e-12: continue
        for j in range(y0, y1 + 1):
            for i in range(x0, x1 + 1):
                l1 = ((y[1] - y[2]) * (i + 0.5 - x[2]) + (x[2] - x[1]) * (j + 0.5 - y[2])) / d
                l2 = ((y[2] - y[0]) * (i + 0.5 - x[2]) + (x[0] - x[2]) * (j + 0.5 - y[2])) / d
                l3 = 1 - l1 - l2
                if l1 >= -1e-6 and l2 >= -1e-6 and l3 >= -1e-6:
                    zz = l1 * z[0] + l2 * z[1] + l3 * z[2]
                    if zz > zb[j, i]: zb[j, i] = zz; idb[j, i] = k
    return idb


# blue = the top setup, orange = the back/bottom setup, grey = either, purple = only from a side (the 4th axis), near-black = nothing
CLASS_RGB = np.array([[0.23, 0.47, 0.76], [0.90, 0.58, 0.0], [0.74, 0.74, 0.76], [0.56, 0.36, 0.75], [0.10, 0.10, 0.12]])


def render_classes(P, n, cls, az, el, W=760, H=560, span=None):
    a, e = math.radians(az), math.radians(el)
    view = np.array([math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)])   # toward the viewer
    right = np.cross([0, 0, 1.0], view); right /= np.linalg.norm(right); up = np.cross(view, right)
    C = P.reshape(-1, 3).mean(0); Q = P - C
    X, Y, Z = Q @ right, Q @ up, Q @ view
    span = span or 1.08 * max(X.max() - X.min(), (Y.max() - Y.min()) * W / H); s = W / span
    idb = _zbuf(X * s + W / 2, H / 2 - Y * s, Z, W, H)
    img = np.ones((H, W, 3)) * np.array([0.97, 0.97, 0.98])
    m = idb >= 0; k = idb[m]
    light = 0.35 * view + 0.55 * up + 0.3 * right; light /= np.linalg.norm(light)
    sh = 0.45 + 0.55 * np.clip(n[k] @ light, 0, 1)
    img[m] = np.clip(CLASS_RGB[cls[k]] * sh[:, None] + 0.1 * (1 - sh[:, None]), 0, 1)
    return img


def sheet(R, maps, P_):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    def classes(k):
        f = maps[k]; top, bot, side, none = f['top'], f['bot'], f['side'], f['none']
        c = np.full(len(top), 2); c[top & ~bot] = 0; c[bot & ~top] = 1; c[side] = 3; c[none] = 4; return c
    views = [('case', 35, 32, 'Case from above: the bezel from the top setup (blue)'),
             ('case', 215, -32, 'Case from below: the back setup (orange); purple, the hinges\' seats and taps'),
             ('lug12', 200, 38, 'Swivel (12 o\'clock) from above and outside'),
             ('lug12', 160, -38, 'Swivel from below; purple, the hinge bores; black, the spring bars\' holes')]
    import textwrap
    fig = plt.figure(figsize=(15.2, 15.0))
    fig.text(0.01, 0.982, ('v3.2' if V32 else 'v3') + ' on the Makera Carvera Air: what each setup reaches', fontsize=16, weight='bold')
    fig.legend(handles=[Patch(color=CLASS_RGB[0], label='top setup only'), Patch(color=CLASS_RGB[1], label='back / underside setup only'),
                        Patch(color=CLASS_RGB[2], label='either'), Patch(color=CLASS_RGB[3], label='only from a side (4th axis)'),
                        Patch(color=CLASS_RGB[4], label='nothing reaches')], loc='upper left', bbox_to_anchor=(0.005, 0.975), ncol=5, fontsize=11, frameon=False)
    for i, (k, az, el, t) in enumerate(views):
        M = maps[k]; img = render_classes(M['P'], M['n'], classes(k), az, el)
        ax = fig.add_axes([0.01 + 0.5 * (i % 2), 0.585 - 0.325 * (i // 2), 0.48, 0.32]); ax.imshow(img); ax.set_axis_off(); ax.set_title(t, fontsize=11, loc='left')
    txt = []
    for p in P_['parts']:
        txt.append(f"{p['part']}: {p['stock']}")
        txt.append('   setups: ' + ' | '.join(', '.join(s.split(', ')[:2]) for s, ops in p['setups']))
    for d in P_['decisions']: txt += textwrap.wrap('DECISION: ' + d['q'], 150)
    txt += textwrap.wrap('New tools: ' + ', '.join(t for t in P_['tools'] if '(new' in t), 150)
    fig.text(0.01, 0.245, '\n'.join(txt), fontsize=9.5, va='top', family='monospace')
    fig.savefig(os.path.join(STEP, SLUG + '-machine-sheet.png'), dpi=100); plt.close(fig)


def main():
    load = lambda k: cq.importers.importStep(os.path.join(STEP, '%s-%s.step' % (SLUG, k))).val()
    parts = {'case': (load('case'), dict(top=(0, 0, 1), bottom=(0, 0, -1), plus_x=(1, 0, 0), minus_x=(-1, 0, 0))),
             'lug12': (load('lug12'), dict(top=(0, 0, 1), bottom=(0, 0, -1), plus_x=(1, 0, 0), minus_x=(-1, 0, 0), plus_y=(0, 1, 0))),
             'back': (load('back'), dict(top=(0, 0, 1), bottom=(0, 0, -1), **(dict(plus_x=(1, 0, 0), minus_x=(-1, 0, 0)) if SLEEVE else {})))}   # (v3.3's bosses are tapped from the sides)
    rep = {}; maps = {}
    for k, (sh, sides) in parts.items():
        print('checking', k, flush=True)
        r, M, m = check(k, sh, sides); r['stock'] = stock_for(r['size']); rep[k] = r; maps[k] = (M, m)
        print('  reach', r['reach'], 'wall_min', r['wall_min'], 'concave min', r['concave'][0]['r'] if r['concave'] else None, flush=True)
    for k in ('crystal', 'ring', 'dial'):
        Mf = mesh(load(k), 0.05, 0.3); sz = [round(float(v), 2) for v in Mf['V'].max(0) - Mf['V'].min(0)]
        rep[k] = dict(part=k, size=sz, stock=stock_for(sz, 3.0))
    P_ = plan(rep); rep['plan'] = P_
    json.dump(rep, open(os.path.join(STEP, SLUG + '-machine.json'), 'w'), indent=1)
    sheet(rep, {k: {**m, 'P': M['P'], 'n': M['n']} for k, (M, m) in maps.items()}, P_)
    print('wrote exports/%s/%s-machine.json and the sheet' % (SLUG, SLUG), flush=True)
    for ln in P_['lines']: print(('  ! ' if ln.get('bad') else '    ') + ln['text'])


if __name__ == '__main__':
    main()
