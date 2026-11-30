# Toolpaths for 2.5D work on the Air (generic; any job). VISION.md: the production package (2026-11-30).
#
# Everything here is in the job's frame: X right, Y toward the back of the machine, Z up, the origin at the stock's front-left
# corner on its top face (Z0 = the top of the stock, the face the Air's auto Z probe touches). Depths are negative Z.
# Regions are pyclipper paths at geo.S (0.1 µm), the same kernel the resolver uses, so a toolpath follows the resolved walls exactly.
#
# The rules a veteran would want, and how they're kept:
# - climb milling throughout (CW spindle): pocket walls run anticlockwise, outside walls and islands clockwise;
# - no plunging: every new depth is entered on a ramp along the first loop (at most RAMP_DEG), several laps on a small loop;
# - a link at depth only where the straight line stays inside the area the cutter may visit at that depth; anything else retracts;
# - travels at CLEAR (above screw heads); a cutter only drops to the stock at a point where it's about to cut;
# - profiles keep tabs on their last passes so a part never comes loose under the cutter.
import math, os, sys
import numpy as np
import pyclipper as pc
from shapely.geometry import Polygon, LineString
from shapely.prepared import prep

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'plates'))
from geo import P, F, union, diff, inter, offset, S          # noqa: E402

CLEAR = 6.0          # mm above the stock's top for travels: over M3 cheese heads (2.0) with washers, and the dowel pins' tops
ABOVE = 0.5          # mm above a surface to stop a rapid before feeding down onto it
RAMP_DEG = 12.0      # steepest ramp into material
SKIM = 0.005         # mm: tool-centre regions are offset by r - SKIM, so a slot exactly the cutter's width is still cut (5 µm over)


class Toolpath:
    """one tool's work in one job: moves (code 0 rapid / 1 feed, x, y, z, feed), and the sections they belong to"""
    def __init__(self, tool, fd, label):
        self.tool, self.fd, self.label = tool, fd, label
        self.moves, self.sections, self.notes = [], [], []

    def section(self, text): self.sections.append((len(self.moves), text))
    def pos(self): return self.moves[-1][1:4] if self.moves else None
    def g0(self, x, y, z): self.moves.append((0, float(x), float(y), float(z), None))
    def g1(self, x, y, z, f=None): self.moves.append((1, float(x), float(y), float(z), float(f or self.fd['feed'])))

    def up(self):
        p = self.pos()
        if p is not None and p[2] < CLEAR - 1e-9: self.g0(p[0], p[1], CLEAR)

    def go(self, x, y, z_surface):
        """from wherever we are, at CLEAR, to just above (x, y) on a surface at z_surface"""
        self.up(); self.g0(x, y, CLEAR); self.g0(x, y, z_surface + ABOVE); self.g1(x, y, z_surface, self.fd['plunge'])

    def length(self):
        L = 0.0; T = 0.0; p = None
        for c, x, y, z, f in self.moves:
            if p is not None:
                d = math.dist(p, (x, y, z)); L += d
                T += d / (f if c == 1 else 3000.0)
            p = (x, y, z)
        return L, T                       # mm, minutes (rapids at about 3,000 mm/min)


# ---------------------------------------------------------------- regions

def tree(paths):
    """pyclipper paths -> [(outer, [holes])], each outer with the holes directly inside it (islands within holes start new outers)"""
    if not paths: return []
    c = pc.Pyclipper(); c.AddPaths(paths, pc.PT_SUBJECT, True)
    root = c.Execute2(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO)
    out = []
    def walk(node):
        for ch in node.Childs:            # outers
            holes = [h.Contour for h in ch.Childs]
            out.append((ch.Contour, holes))
            for h in ch.Childs: walk(h)
    walk(root)
    return out

def shp(paths):
    """pyclipper paths -> one shapely geometry (for containment tests)"""
    polys = []
    for o, hs in tree(paths):
        if len(o) < 3: continue
        try: polys.append(Polygon(F(o), [F(h) for h in hs if len(h) >= 3]).buffer(0))
        except Exception: pass
    if not polys: return None
    g = polys[0]
    for q in polys[1:]: g = g.union(q)
    return g

THIN = 0.002         # mm: a loop's points thinned (Douglas-Peucker) to within 2 µm of the true path

def _thin(a, eps=THIN):
    if len(a) < 8: return a
    from shapely.geometry import LinearRing
    try:
        r = LinearRing(a).simplify(eps, preserve_topology=False)
        b = np.array(r.coords)[:-1]
        return b if len(b) >= 3 else a
    except Exception:
        return a

def ring_xy(path, ccw=True):
    """a closed ring as an (n+1)x2 array, turned to run anticlockwise (ccw) or clockwise, its points thinned to THIN"""
    a = F(path)
    if pc.Orientation(path) != ccw: a = a[::-1]
    a = _thin(a)
    return np.vstack([a, a[:1]])

def roll_to(ring, xy):
    """the closed ring started at its vertex nearest xy"""
    a = ring[:-1]; i = int(np.argmin(((a - np.asarray(xy)) ** 2).sum(1)))
    a = np.vstack([a[i:], a[:i]]); return np.vstack([a, a[:1]])

def perim(r): return float(np.sqrt((np.diff(r, axis=0) ** 2).sum(1)).sum())


# ---------------------------------------------------------------- the moves of one loop

def loop(tp, ring, z_from, z_to, f):
    """cut along a closed ring from its first point: ramp from z_from down to z_to along it (laps if it's short), then one full lap at z_to.
    Leaves the cutter back at the ring's first point, at z_to."""
    L = perim(ring)
    if L < 1e-6: tp.g1(ring[0][0], ring[0][1], z_to, f); return
    dz = z_from - z_to
    if dz > 1e-6:
        laps = max(1, math.ceil(dz / (L * math.tan(math.radians(RAMP_DEG)))))
        tot = laps * L; s = 0.0
        for _ in range(laps):
            for a, b in zip(ring[:-1], ring[1:]):
                s += math.dist(a, b); tp.g1(b[0], b[1], z_from - dz * s / tot, min(f, tp.fd['feed']))
    for b in ring[1:]: tp.g1(b[0], b[1], z_to, f)


def link_ok(allowed, a, b):
    return allowed is not None and allowed.covers(LineString([tuple(a), tuple(b)]))


# ---------------------------------------------------------------- pockets

def offsets(C, step):
    """the contour-parallel loops of a tool-centre region C: C, C-step, C-2 step ... as lists of rings, outermost level first"""
    levels = []; cur = C
    while cur:
        levels.append(cur); cur = offset(cur, -step)
    return levels

def pocket_level(tp, C, z_prev, z, allowed_prev=None, cleared_prev=None):
    """clear one depth: C is where the cutter's centre may go at depth z (pyclipper paths). z_prev: the floor already cut over C
    (0 at the top). Each separate area of C is cleared from its innermost loop out, entered on a ramp."""
    step = tp.fd['step'] * tp.tool['d']
    f = tp.fd['feed']
    for outer, holes in tree(C):
        comp = [outer] + holes
        A = shp(comp)
        if A is None: continue
        A_ok = prep(A.buffer(1e-4))
        levels = offsets(comp, step)
        rings = []                                     # innermost first; each ring as an array, outers anticlockwise, holes clockwise
        for lev in reversed(levels):
            for o, hs in tree(lev):
                if len(o) >= 2: rings.append(ring_xy(o, True))
                for h in hs:
                    if len(h) >= 2: rings.append(ring_xy(h, False))
        if not rings: continue
        cur = tp.pos(); first = True
        for r in rings:
            if cur is not None: r = roll_to(r, cur[:2])
            start = r[0]
            if first:
                # enter: if we're down in this area already (the floor above, z_prev), slide over at z_prev; else come in from CLEAR
                if cur is not None and abs(cur[2] - z_prev) < 1e-6 and cleared_prev is not None and link_ok(cleared_prev, cur[:2], start):
                    tp.g1(start[0], start[1], z_prev, f)
                else:
                    tp.go(start[0], start[1], z_prev)
                loop(tp, r, z_prev, z, f); first = False
            else:
                if link_ok(A_ok, cur[:2], start): tp.g1(start[0], start[1], z, f)
                else:
                    tp.up(); tp.go(start[0], start[1], z_prev); loop(tp, r, z_prev, z, f); cur = tp.pos(); continue
                loop(tp, r, z, z, f)
            cur = tp.pos()

def depth_levels(z_floor, doc, z_top=0.0, extra=()):
    """the depths to cut down to z_floor (negative), doc at a time, with any floors in `extra` (between) cut exactly"""
    zs = set(round(z, 4) for z in extra if z_floor - 1e-9 <= z < z_top - 1e-9)
    n = max(1, math.ceil((z_top - z_floor) / doc - 1e-9))
    zs.update(round(z_top - (z_top - z_floor) * i / n, 4) for i in range(1, n + 1))
    return sorted(zs, reverse=True)


# ---------------------------------------------------------------- outside walls with tabs

def profile(tp, outline_paths, z_floor, tabs=3, tab_w=1.2, tab_h=0.6, through=0.10, z_top=0.0, tab_at=None):
    """cut a part free round its outline (pyclipper paths: the part's region): the cutter outside it, clockwise (climb), down to
    z_floor - through, leaving `tabs` bridges tab_w wide and tab_h tall on the last passes. tab_at: preferred arc-length fractions."""
    r = tp.tool['r']
    C = offset(outline_paths, r - SKIM)
    outers = [o for o, _ in tree(C)]
    if not outers: return
    zb = z_floor - through
    zs = depth_levels(zb, tp.fd['doc'], z_top, extra=(z_floor + tab_h,))
    z_tab = z_floor + tab_h
    for o in outers:
        ring = ring_xy(o, False)                       # clockwise round the outside: climb
        L = perim(ring)
        # tabs: lifted stretches of the path, tab_w + d long, centred at even fractions of the perimeter
        fr = tab_at if tab_at else [(i + 0.5) / tabs for i in range(tabs)]
        half = (tab_w + tp.tool['d']) / 2
        lifts = [((u * L - half) % L, (u * L + half) % L) for u in fr] if tabs else []
        def in_tab(s):
            for a, b in lifts:
                if (a <= b and a <= s <= b) or (a > b and (s >= a or s <= b)): return True
            return False
        # densify so tab edges fall on vertices
        pts = [ring[0]]; ss = [0.0]; s = 0.0
        cuts = sorted([v for ab in lifts for v in ab])
        for a, b in zip(ring[:-1], ring[1:]):
            seg = math.dist(a, b)
            marks = [c for c in cuts if s < c < s + seg]
            for c in marks:
                t = (c - s) / seg; pts.append(a + (b - a) * t); ss.append(c)
            s += seg; pts.append(b); ss.append(s)
        pts = np.array(pts)
        tp.section(f'{tp.label}: profile, {len(fr) if tabs else 0} tabs')
        z_prev = z_top
        tp.go(pts[0][0], pts[0][1], z_top)
        total = ss[-1]
        ssa = np.array(ss)
        def point(s_):
            s_ = s_ % total; k = int(np.searchsorted(ssa, s_, side='right')) - 1; k = min(max(k, 0), len(pts) - 2)
            t = (s_ - ssa[k]) / max(ssa[k + 1] - ssa[k], 1e-12); return pts[k] + (pts[k + 1] - pts[k]) * t
        def walk(s0, s1, zf, low):
            """along the ring from arc length s0 to s1 (may pass the start), z from zf(s), lifted over tabs on low passes"""
            marks = [s0] + [v + total * k for k in range(int(s1 // total) + 2) for v in ssa[1:] if s0 < v + total * k < s1] + [s1]
            for s_ in sorted(set(marks))[1:]:
                p = point(s_); zz = zf(s_)
                if low and in_tab(s_ % total) and zz < z_tab: zz = z_tab
                tp.g1(p[0], p[1], zz, tp.fd['feed'])
        s_at = 0.0
        for z in zs:
            low = z < z_tab - 1e-9
            # each pass: ramp down over the next stretch, once round at depth, and over the ramped stretch again so its floor
            # isn't left sloped; the next pass starts where this one ends
            ramp_len = min(total, max((z_prev - z) / math.tan(math.radians(RAMP_DEG)), 1e-6))
            zf = (lambda zp, zz_, s0, rl: (lambda s_: max(zz_, zp - (zp - zz_) * (s_ - s0) / rl)))(z_prev, z, s_at, ramp_len)
            walk(s_at, s_at + total + ramp_len, zf, low)
            s_at = (s_at + ramp_len) % total
            z_prev = z
        tp.up()


# ---------------------------------------------------------------- holes

def bore(tp, c, d, z_floor, z_top=0.0, pitch=None):
    """a round hole of diameter d down to z_floor: helical interpolation anticlockwise (climb in a hole), a full circle at the bottom,
    back to the centre, out. A hole within 0.04 of the cutter's size is pecked straight down instead."""
    r = (d - tp.tool['d']) / 2
    pitch = pitch or tp.fd['doc']
    cx, cy = c
    if r < 0.02:
        tp.go(cx, cy, z_top)
        z = z_top; peck = max(pitch, 0.3)
        while z > z_floor + 1e-9:
            z = max(z_floor, z - peck)
            tp.g1(cx, cy, z, tp.fd['plunge']); tp.g0(cx, cy, z_top + ABOVE)
            if z > z_floor + 1e-9: tp.g0(cx, cy, z + 0.05)
        tp.up(); return
    n = max(24, int(2 * math.pi * r / 0.05))                  # chords of at most 50 µm
    tp.go(cx + r, cy, z_top)
    turns = max(1, math.ceil((z_top - z_floor) / pitch))
    for k in range(turns * n):
        a = 2 * math.pi * (k + 1) / n
        z = z_top - (z_top - z_floor) * (k + 1) / (turns * n)
        tp.g1(cx + r * math.cos(a), cy + r * math.sin(a), z, tp.fd['feed'] * 0.7)
    for k in range(n):
        a = 2 * math.pi * (k + 1) / n
        tp.g1(cx + r * math.cos(a), cy + r * math.sin(a), z_floor, tp.fd['feed'] * 0.7)
    tp.g1(cx, cy, z_floor, tp.fd['feed'] * 0.7)
    tp.up()


# ---------------------------------------------------------------- engraving and facing

def engrave(tp, strokes, depth, z_top=0.0):
    """follow each stroke (an Nx2 array) at `depth` below z_top; strokes in a sensible order (nearest next)"""
    todo = [np.asarray(s, float) for s in strokes if len(s) >= 2]
    cur = np.array([0.0, 0.0])
    while todo:
        i = min(range(len(todo)), key=lambda k: min(np.sum((todo[k][0] - cur) ** 2), np.sum((todo[k][-1] - cur) ** 2)))
        s = todo.pop(i)
        if np.sum((s[-1] - cur) ** 2) < np.sum((s[0] - cur) ** 2): s = s[::-1]
        p = tp.pos()
        if p is not None and abs(p[2] - (z_top + ABOVE)) < 1e-6 and math.dist(p[:2], s[0]) < 1.5:
            tp.g0(s[0][0], s[0][1], z_top + ABOVE); tp.g1(s[0][0], s[0][1], z_top - depth, tp.fd['plunge'])
        else:
            tp.go(s[0][0], s[0][1], z_top); tp.g1(s[0][0], s[0][1], z_top - depth, tp.fd['plunge'])
        for q in s[1:]: tp.g1(q[0], q[1], z_top - depth)
        tp.g0(s[-1][0], s[-1][1], z_top + ABOVE)
        cur = s[-1]
    tp.up()

def vcarve(tp, lines, z_top=0.0):
    """V-carve: follow each line (N x 3: x, y, depth below z_top), nearest next, lifting between lines"""
    todo = [np.asarray(l, float) for l in lines if len(l) >= 2]
    cur = np.array([0.0, 0.0])
    while todo:
        i = min(range(len(todo)), key=lambda k: min(np.sum((todo[k][0, :2] - cur) ** 2), np.sum((todo[k][-1, :2] - cur) ** 2)))
        l = todo.pop(i)
        if np.sum((l[-1, :2] - cur) ** 2) < np.sum((l[0, :2] - cur) ** 2): l = l[::-1]
        p = tp.pos()
        if p is not None and abs(p[2] - (z_top + ABOVE)) < 1e-6 and math.dist(p[:2], l[0, :2]) < 2.0:
            tp.g0(l[0, 0], l[0, 1], z_top + ABOVE)
        else:
            tp.up(); tp.g0(l[0, 0], l[0, 1], CLEAR); tp.g0(l[0, 0], l[0, 1], z_top + ABOVE)
        tp.g1(l[0, 0], l[0, 1], z_top - l[0, 2], tp.fd['plunge'])
        for q in l[1:]: tp.g1(q[0], q[1], z_top - q[2])
        tp.g0(l[-1, 0], l[-1, 1], z_top + ABOVE)
        cur = l[-1, :2]
    tp.up()

def face(tp, x0, y0, x1, y1, depth, z_top=0.0):
    """face a rectangle flat, `depth` off, in passes of doc, a raster along X stepping in Y"""
    r = tp.tool['r']; step = tp.fd['step'] * tp.tool['d']
    zs = depth_levels(z_top - depth, tp.fd['doc'], z_top)
    for z in zs:
        y = y0 - r * 0.5; fwd = True
        tp.go(x0 - r - 1, y, z + 0.0 if False else z_top)
        tp.g1(x0 - r - 1, y, z, tp.fd['plunge'])
        while y <= y1 + r * 0.5:
            xa, xb = (x0 - r - 1, x1 + r + 1) if fwd else (x1 + r + 1, x0 - r - 1)
            tp.g1(xa, y, z); tp.g1(xb, y, z)
            y += step; fwd = not fwd
            if y <= y1 + r * 0.5: tp.g1(xb, y, z)
        tp.up()
