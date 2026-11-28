# v3's solids (2026-11-27, second pass), built in CadQuery from tools/v3/params.py: the cushion case and its back plate, the two lug
# yokes, the crystal, the ring and the dial plate, the spring bars and the screws. Writes STL for the sim (sim/projects/assets/v3/) and
# STEP for the shop (exports/v3/), then checks the fits: the yokes against the case through their swing, the movement, the discs, the
# crown and the strap.
#   .venv/bin/python tools/v3/model.py
import json, math, os, sys
import numpy as np
import multiprocessing as mp
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from params import *

STL_DIR = os.path.join(ROOT, 'sim', 'projects', 'assets', SLUG)      # (v3 or v3-2: V3_VARIANT picks the build, params.py)
STEP_DIR = os.path.join(ROOT, 'exports', SLUG)
SIM_MESHES = ('case', 'back', 'lug12', 'lug6', 'bar12', 'bar6', 'screws')   # the sim draws these from STL; the flat parts are drawn parts there
E = 0.01
V = cq.Vector


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def xcyl(y, z, r, x0, x1):
    return cq.Workplane('YZ').workplane(offset=x0).center(y, z).circle(r).extrude(x1 - x0)


def zcyl(x, y, r, z0, z1):
    return cq.Workplane('XY').workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)


def rrect(hw, hh, r, z0, z1):
    return cq.Workplane('XY').workplane(offset=z0).rect(2 * hw, 2 * hh).extrude(z1 - z0).edges('|Z').fillet(r)


def octagon(off):
    s = HX + HY - MOV_CH + off * math.sqrt(2); X, Y = HX + off, HY + off
    return [(X, s - X), (s - Y, Y), (-(s - Y), Y), (-X, s - X), (-X, -(s - X)), (-(s - Y), -Y), (s - Y, -Y), (X, -(s - X))]


def poly_prism(pts, z0, z1):
    return cq.Workplane('XY').workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)


def cushion_wire(d, z=0.0, C=None):
    edges = []
    for cx, cy, r, a0, a1 in cushion_arcs(d, C):
        p = lambda a: V(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)), z)
        edges.append(cq.Edge.makeThreePointArc(p(a0), p((a0 + a1) / 2), p(a1)))
    return cq.Wire.assembleEdges(edges)


def cushion_prism(d, z0, z1, C=None):
    return cq.Workplane('XY').add(cq.Solid.extrudeLinear(cq.Face.makeFromWires(cushion_wire(d, z0, C)), V(0, 0, z1 - z0)))


def mov_prism(off, z0, z1):
    """Beta 2's outline grown by off, as a prism: v3's octagon, or v3.3's cushion from its nine arcs (a polygon of hundreds of facets
    made every boolean against the case crawl)"""
    return cushion_prism(off, z0, z1, MOV_CUSH) if V33 else poly_prism(mov_outline(off), z0, z1)


def fillet_ok(obj, edges, r):
    """whether OCC can fillet these edges: tried in a forked child, since a bad edge can crash the kernel outright, not just fail"""
    def child():
        try: obj.newObject(list(edges)).fillet(r); os._exit(0)
        except Exception: os._exit(1)
    p = mp.get_context('fork').Process(target=child); p.start(); p.join()
    return p.exitcode == 0


def fillet_most(obj, cands, r):
    """fillet as many of the candidate edges as take it together (each alone first, then added one by one); returns (solid, n)"""
    good = [e for e in cands if fillet_ok(obj, [e], r)]
    took = []
    for e in good:
        if fillet_ok(obj, took + [e], r): took.append(e)
    return (obj.newObject(took).fillet(r) if took else obj), len(took)


def fz(op, a, b, tol=1e-4):
    """a boolean with a fuzzy tolerance (op 'common', 'fuse' or 'cut'): the lofted corners meet the other solids on near-coincident
    faces, where the plain booleans sometimes return nothing"""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Fuse, BRepAlgoAPI_Cut
    from OCP.TopTools import TopTools_ListOfShape
    alg = {'common': BRepAlgoAPI_Common, 'fuse': BRepAlgoAPI_Fuse, 'cut': BRepAlgoAPI_Cut}[op]()
    la, lb = TopTools_ListOfShape(), TopTools_ListOfShape()
    for v in a.vals(): la.Append(v.wrapped)
    for v in b.vals(): lb.Append(v.wrapped)
    alg.SetArguments(la); alg.SetTools(lb); alg.SetFuzzyValue(tol); alg.Build()
    return cq.Workplane('XY').add(cq.Shape.cast(alg.Shape()))


def rot_x(shape, deg, sy=1):
    """turn about a yoke's hinge line (along x through y sy*PIVOT_Y, z PIVOT_Z); +deg takes +y toward +z"""
    return shape.rotate((0, sy * PIVOT_Y, PIVOT_Z), (1, sy * PIVOT_Y, PIVOT_Z), deg)


# ---------------------------------------------------------------- the cushion: one section swept round the plan
def cushion_body():
    A = CUSH['A']; P = lambda s, z: V(A + s, 0.0, z)
    outer = section_outer()
    z_cry_edge = outer[-1][1]
    edges = [cq.Edge.makeSpline([P(s, z) for s, z in outer]),          # (end tangents made it overshoot the crest by 0.2)
             cq.Edge.makeLine(P(S_CRY, z_cry_edge), P(S_CRY, Z_CRY0)),
             cq.Edge.makeLine(P(S_CRY, Z_CRY0), P(S_WIN, Z_CRY0)),
             cq.Edge.makeLine(P(S_WIN, Z_CRY0), P(S_WIN, Z_LEDGE0)),
             cq.Edge.makeLine(P(S_WIN, Z_LEDGE0), P(S_IN, Z_LEDGE0)),
             cq.Edge.makeLine(P(S_IN, Z_LEDGE0), P(S_IN, Z_BOT)),
             cq.Edge.makeLine(P(S_IN, Z_BOT), P(*outer[0]))]
    prof = cq.Wire.assembleEdges(edges)
    body = cq.Solid.sweep(prof, [], cushion_wire(0.0), makeSolid=True, isFrenet=False)   # (a fixed binormal gave an empty solid)
    return cq.Workplane('XY').add(body)


def build_case_and_back():
    body = cushion_body()
    back = body.intersect(box(-40, 40, -40, 40, Z_BOT - 1, Z_JOINT)).union(cushion_prism(S_IN + 0.05, Z_BOT, Z_BACK))
    case = body.intersect(box(-40, 40, -40, 40, Z_JOINT, Z_CREST + 1))
    case = case.cut(mov_prism(CLR, Z_BACK - 1, Z_LEDGE0))
    if Z_JOINT > Z_BACK:                                              # v3.3: the back is a shallow tray round the movement's foot ...
        back = back.cut(mov_prism(CLR, Z_BACK, Z_JOINT + 1))
    if BACK_LIP:                                                      # ... pressed into the case by a lip inside its cavity
        t, h, pr = BACK_LIP['t'], BACK_LIP['h'], BACK_LIP['press']
        back = back.union(mov_prism(CLR + t, Z_JOINT, Z_JOINT + h).cut(mov_prism(CLR, Z_JOINT - 1, Z_JOINT + h + 1)))
        case = case.cut(mov_prism(CLR + t - pr, Z_JOINT - 1, Z_JOINT + h + 0.1))
        y6 = CUSH['B'] + s_at(Z_JOINT)                                # a pry notch in the seam at 6 o'clock, for a thumbnail
        case = case.cut(box(-1.0, 1.0, -(y6 + 2), -(y6 - 0.6), Z_JOINT - 0.1, Z_JOINT + 0.4))
    # the crown's slit: through the 3 o'clock side from the cavity, open at the case's underside (the back plate closes it round the neck)
    case = case.cut(box(HX - 1, CUSH['A'] + 1, -SLIT_R, SLIT_R, Z_BACK - 1, STEM_Z)).cut(xcyl(0, STEM_Z, SLIT_R, HX - 1, CUSH['A'] + 1))
    # the yokes' landings: round, flat, square to the hinge (the knuckles turn on them); the shoulders' spot faces and the taps beyond
    for sx in (1, -1):                                                # no landing: the flank stays whole (Adam, P13)
        for sy in (1, -1):
            lo = lambda a, b: (min(sx * a, sx * b), max(sx * a, sx * b))
            case = case.cut(xcyl(sy * PIVOT_Y, PIVOT_Z, SHOULDER['spot_d'] / 2, *lo(SPOT_X, SPOT_X + max(1.5, X_SURF_PIVOT + 1.0 - SPOT_X))))      # the shoulder's seat (v3.3: its pilot socket)
            if not SLEEVE: case = case.cut(xcyl(sy * PIVOT_Y, PIVOT_Z, SHOULDER['tap'] / 2, *lo(SPOT_X - SHOULDER['tap_depth'], SPOT_X + E)))
    if SLEEVE:                                                        # v3.3: the back is a cup whose sleeve the hinge screws thread into (Adam's)
        S_ = SLEEVE; t, top, fit = S_['t'], S_['top'], S_['fit']
        wins = [box(*sorted([0.0, sx * 40.0]), sy * PIVOT_Y - S_['boss_w'] / 2, sy * PIVOT_Y + S_['boss_w'] / 2, Z_JOINT - 1, top + 1)
                for sx in (1, -1) for sy in (1, -1)]
        room = mov_prism(CLR + t + fit, Z_JOINT - 1, top + 0.1)       # the case: room for the sleeve, and channels for the bosses, open at the joint
        for w in wins: room = room.union(mov_prism(CLR + S_['boss_t'] + fit, Z_JOINT - 1, top + 0.1).intersect(w))
        case = case.cut(room)
        cup = mov_prism(CLR + t, Z_JOINT, top)
        for w in wins: cup = cup.union(mov_prism(CLR + S_['boss_t'], Z_JOINT, top).intersect(w))
        back = back.union(cup.cut(mov_prism(CLR, Z_JOINT - 1, top + 1)))
        # the crown: the cup's slot from its rim down to a cradle under the neck, and a tongue filling the case's slit under the neck, so the
        # neck runs through a closed round hole (Adam: "now its dust proof")
        back = back.cut(box(HX - 1, CUSH['A'] + 1, -SLIT_R, SLIT_R, STEM_Z, top + 1))
        tf = S_['tongue_fit']
        z_cap = STEM_Z - SLIT_R * math.cos(math.radians(45))       # (capped where the cradle is at 45°: run up to the slit's corners its sides
        tongue = body.intersect(box(HX - 1, CUSH['A'] + 2, -(SLIT_R - tf), SLIT_R - tf, Z_JOINT, z_cap)).cut(mov_prism(CLR, Z_JOINT - 1, top + 1))   # were knife edges)
        back = back.union(tongue).cut(xcyl(0, STEM_Z, SLIT_R, HX - 1, CUSH['A'] + 2))
        for sx in (1, -1):                                            # the hinges: the screws' threads take the bosses; the case has clearance
            for sy in (1, -1):
                lo = lambda a, b: (min(sx * a, sx * b), max(sx * a, sx * b))
                back = back.cut(xcyl(sy * PIVOT_Y, PIVOT_Z, SHOULDER['tap'] / 2, *lo(BOSS_X - (S_['boss_t'] + 0.5 if S_.get('through') else S_['engage']), BOSS_X + 0.5)))
                case = case.cut(xcyl(sy * PIVOT_Y, PIVOT_Z, S_['clear'] / 2, *lo(BOSS_X - 0.5, SPOT_X + E)))
    for x, y in BACK_SCREWS:
        case = case.cut(zcyl(x, y, BACK_SCREW['tap'] / 2, Z_BACK - E, Z_BACK + BACK_SCREW['tap_depth']))
        back = back.cut(zcyl(x, y, BACK_SCREW['clear'] / 2, Z_BOT - 1, Z_BACK + E))
        h = (BACK_SCREW['csk_d'] - BACK_SCREW['clear']) / 2
        back = back.cut(cq.Workplane('XY').workplane(offset=Z_BOT - E).center(x, y).circle(BACK_SCREW['csk_d'] / 2 + E)
                        .workplane(offset=h + E).circle(BACK_SCREW['clear'] / 2).loft())
    return case, back


# ---------------------------------------------------------------- the yokes: three views intersected
def rolled_band(outline_wire, A, z0, z1, rt, rb, depth=8.0):
    """a section with its outer top and bottom edges rolled, swept round an outline whose 3 o'clock point is (A, 0)"""
    P = lambda s, z: V(A + s, 0.0, z); k = math.sin(math.pi / 4)
    prof = cq.Wire.assembleEdges([
        cq.Edge.makeLine(P(-depth, z0), P(-rb, z0)),
        cq.Edge.makeThreePointArc(P(-rb, z0), P(-rb + rb * k, z0 + rb - rb * k), P(0, z0 + rb)),
        cq.Edge.makeLine(P(0, z0 + rb), P(0, z1 - rt)),
        cq.Edge.makeThreePointArc(P(0, z1 - rt), P(-rt + rt * k, z1 - rt + rt * k), P(-rt, z1)),
        cq.Edge.makeLine(P(-rt, z1), P(-depth, z1)),
        cq.Edge.makeLine(P(-depth, z1), P(-depth, z0))])
    return cq.Workplane('XY').add(cq.Solid.sweep(prof, [], outline_wire, makeSolid=True, isFrenet=False))


def case_keepout(z0, z1, g_top, g_bot, depth=8.0):
    """the case's own section grown g (g_top at z1 down to g_bot at z0), swept round the cushion: what the swivel keeps off"""
    A = CUSH['A']; P = lambda s, z: V(A + s, 0.0, z)
    g = lambda z: g_bot + (g_top - g_bot) * (z - z0) / (z1 - z0)
    zs = [z0 - 0.6 + (z1 - z0 + 1.2) * i / 16 for i in range(17)]
    pts = [P(s_at(min(max(z, Z_BOT), Z_CREST - 0.01)) + g(min(max(z, z0), z1)), z) for z in zs]
    prof = cq.Wire.assembleEdges([cq.Edge.makeSpline(pts), cq.Edge.makeLine(pts[-1], P(-depth, zs[-1])),
                                  cq.Edge.makeLine(P(-depth, zs[-1]), P(-depth, zs[0])), cq.Edge.makeLine(P(-depth, zs[0]), pts[0])])
    return cq.Workplane('XY').add(cq.Solid.sweep(prof, [], cushion_wire(0.0), makeSolid=True, isFrenet=False))


def lug_solid(sw):
    """one lug (the 3 o'clock one on the 12 swivel; mirrored for the others): its plan outline (inside face flat at the strap, the tip
    rounded, the outer flank sweeping back into the swivel's corner) meeting its side profile (the top falling from the swivel's top onto a
    round tip centred on the spring bar, the underside flat then rolling up into the tip), the edges where they meet rolled"""
    z0, z1 = YOKE_Z; yb, zb, r = LUG_TIP; yf = yb + r
    # side view (y, z)
    P0 = (LUG_TOP_ROOT, z1)
    dx, dz = P0[0] - yb, P0[1] - zb; d = math.hypot(dx, dz)
    ta = math.atan2(dz, dx) - math.acos(r / d)                       # the top line's tangent point on the round
    tp = (yb + r * math.cos(ta), zb + r * math.sin(ta)); tm = ta / 2
    ua, uz = yf - LUG_LOW_FRONT, zb - z0
    low = [(LUG_LOW_FRONT + ua * math.cos(math.radians(a)), zb - uz * math.sin(math.radians(a))) for a in range(0, 91, 10)]
    side = (cq.Workplane('YZ').workplane(offset=sw - 1).moveTo(*P0).lineTo(*tp)
            .threePointArc((yb + r * math.cos(tm), zb + r * math.sin(tm)), (yf, zb))
            .spline(low[1:], includeCurrent=True).lineTo(LUG_TOP_ROOT, z0).close().extrude(30))
    # plan view (x, y)
    ri, ro = LUG_TIP_PLAN; fl = LUG_FLANK
    # the flank runs on into the swivel's outline at a tangent (Adam, P9/P10: "two dents in what should be a smooth radius")
    best = None
    for cx, cy, rr, a0, a1 in cushion_arcs(BAND_D):
        for i in range(201):
            a = math.radians(a0 + (a1 - a0) * i / 200); q = (cx + rr * math.cos(a), cy + rr * math.sin(a))
            dd = math.dist(q, LUG_MERGE_NEAR)
            if best is None or dd < best[0]: best = (dd, q, a)
    _, mq, ma = best
    mt = (math.sin(ma), -math.cos(ma)); mn = (math.cos(ma), math.sin(ma))        # along the outline toward 3 o'clock; outward
    m_in = (mq[0] - 1.8 * mn[0], mq[1] - 1.8 * mn[1])
    plan = (cq.Workplane('XY').workplane(offset=z0 - 1).moveTo(sw, 19.0).lineTo(sw, yf - ri)
            .threePointArc((sw + ri - ri * math.cos(math.pi / 4), yf - ri + ri * math.sin(math.pi / 4)), (sw + ri, yf))
            .lineTo(fl[0][0] - ro, yf)
            .spline([(fl[0][0] - ro + ro * math.sin(math.pi / 4), yf - ro + ro * math.cos(math.pi / 4))] + list(fl) + [mq],
                    tangents=[(1.0, 0.0), mt], includeCurrent=True)
            .lineTo(*m_in).lineTo(sw, 19.0).close().extrude(z1 - z0 + 2))
    lug = plan.intersect(side)
    # roll the outer edges: the falling top meeting the flank (the compound edge), the flank's foot, the tip's flanks. Each edge is tried
    # alone first (a tangent seam can't take a fillet), then the good ones together.
    out = lambda e: e.Length() >= 0.05 and e.BoundingBox().xmin >= sw + 0.1 and e.BoundingBox().ymin >= LUG_TOP_ROOT + 0.05
    rt_, rb_ = LUG_EDGE_R; n_all = []
    for r_try in (rt_, 1.6, 1.2):                                     # the top edges as the swivel's roll (or as near as OCC takes)
        cands = [e for e in lug.edges().vals() if out(e) and e.BoundingBox().zmin > zb - 0.2]
        lug2, n = fillet_most(lug, cands, r_try)
        if n: lug = lug2; n_all.append(('top', r_try, n)); break
    for r_try in (rb_, 0.9, 0.6):                                     # the foot
        cands = [e for e in lug.edges().vals() if out(e) and e.BoundingBox().zmax < zb - 0.2 and e.BoundingBox().zmin < z0 + 0.3]
        lug2, n = fillet_most(lug, cands, r_try)
        if n: lug = lug2; n_all.append(('foot', r_try, n)); break
    print('  lug edges rolled:', n_all, flush=True)
    return lug


def blend_seams(y, sw):
    """round the seams where the lugs meet the swivel (Adam, P6/P8: "smooth geometry through all the transitions"): each candidate edge in
    the lugs' root zones is tried alone, then added one by one while the whole still takes the fillet"""
    zone = lambda bb: (sw + 0.1 <= abs(bb.xmin) or sw + 0.1 <= abs(bb.xmax)) and min(abs(bb.xmin), abs(bb.xmax)) >= sw + 0.1 \
        and max(abs(bb.xmin), abs(bb.xmax)) <= 25.5 and bb.ymin >= 19.0 and bb.ymax <= 25.0
    cands = [e for e in y.edges().vals() if e.Length() >= 0.1 and zone(e.BoundingBox())]
    y, n = fillet_most(y, cands, LUG_SEAM_R)
    print('  seams blended: %d of %d candidates' % (n, len(cands)), flush=True)
    return y


def lug_footprint(sw, n_per_edge=60):
    """the lug's plan outline (inside face flat at the strap, the tip rounded, the flank P5 running into the swivel's outline at a
    tangent), as a closed list of points"""
    yb, zb, r = LUG_TIP; yf = yb + r; ri, ro = LUG_TIP_PLAN; fl = LUG_FLANK
    best = None
    for cx, cy, rr, a0, a1 in cushion_arcs(BAND_D):
        for i in range(201):
            a = math.radians(a0 + (a1 - a0) * i / 200); q = (cx + rr * math.cos(a), cy + rr * math.sin(a))
            dd = math.dist(q, LUG_MERGE_NEAR)
            if best is None or dd < best[0]: best = (dd, q, a)
    _, mq, ma = best
    mt = (math.sin(ma), -math.cos(ma)); mn = (math.cos(ma), math.sin(ma))
    m_in = (mq[0] - 1.8 * mn[0], mq[1] - 1.8 * mn[1])
    w = (cq.Workplane('XY').moveTo(sw, 19.0).lineTo(sw, yf - ri)
         .threePointArc((sw + ri - ri * math.cos(math.pi / 4), yf - ri + ri * math.sin(math.pi / 4)), (sw + ri, yf))
         .lineTo(fl[0][0] - ro, yf)
         .spline([(fl[0][0] - ro + ro * math.sin(math.pi / 4), yf - ro + ro * math.cos(math.pi / 4))] + list(fl) + [mq],
                 tangents=[(1.0, 0.0), mt], includeCurrent=True)
         .lineTo(*m_in).lineTo(sw, 19.0).close().wires().val())
    pts = []
    for e in w.Edges():
        for i in range(n_per_edge):
            q = e.positionAt(i / n_per_edge); pts.append((q.x, q.y))
    return pts


def ray_exit(p, d, poly):
    """the farthest distance along d from p at which the ray crosses the polygon's boundary (0 if it never does)"""
    best = 0.0
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        ex, ey = bx - ax, by - ay; den = d[0] * ey - d[1] * ex
        if abs(den) < 1e-12: continue
        t = ((ax - p[0]) * ey - (ay - p[1]) * ex) / den; u = ((ax - p[0]) * d[1] - (ay - p[1]) * d[0]) / den
        if t > 0 and 0 <= u <= 1: best = max(best, t)
    return best


def corner_section(e, sc, z0, z1, s_in=-4.6, n=64):
    """one cross-section of the corner, (s, z) points: the swivel's rolled section (e = 0) grown outward by e, its top falling and its
    nose rounding into the lug's tip (P2) as it grows. Every stretch meets the next at a tangent (no kinks to ring in the spline) and
    the outline is resampled evenly, from the same corner, so neighbouring sections line up and the loft stays taut."""
    u = max(0.0, min(1.0, e / LOFT_FULL)); u = u * u * (3 - 2 * u)
    L = lambda a, b: a + (b - a) * u
    rt, rb = BAND_ROLL; rtz, rbz = BAND_ROLL_Z; nl = LOFT_NOSE_LUG    # (widths and heights: v3.2's rolls are taller, not wider)
    ry_t, z_ft, z_fb, ry_b = L(rt * sc, nl['top']), L(z1 - rtz, nl['face_top']), L(z0 + rbz, nl['face_bot']), L(rb * sc, nl['bot'])
    s_out = e
    s_f0, slope = LOFT_FALL; g = min(1.0, e / 1.5); g = g * g * (3 - 2 * g); w = 1.0
    def ztop(s_):                                                     # flat, then a soft knee (w) into the lug's fall
        d = s_ - s_f0
        if d <= -w: return z1
        if d >= w: return z1 - g * slope * d
        return z1 - g * slope * (d + w) ** 2 / (4 * w)
    def dztop(s_):
        d = s_ - s_f0
        return 0.0 if d <= -w else (-g * slope if d >= w else -g * slope * (d + w) / (2 * w))
    sa = s_out - ry_t; z_te = max(ztop(sa), z_ft + 0.3)
    dense = []
    cr = 0.6                                                          # the inside corners softened (they're cut away later anyway)
    for i in range(12): dense.append((s_in + cr + (s_out - ry_b - s_in - cr) * i / 12, z0))
    for i in range(16):                                               # the lower roll (an ellipse: tangent to the foot and the front)
        a = math.pi * 1.5 + (math.pi / 2) * i / 16; dense.append((s_out - ry_b + ry_b * math.cos(a), z_fb + (z_fb - z0) * math.sin(a)))
    for i in range(4): dense.append((s_out, z_fb + (z_ft - z_fb) * i / 4))
    # the upper roll: a cubic from the front's top (heading up) to the top line (heading along its own slope)
    P0, P3 = (s_out, z_ft), (sa, z_te); hz = z_te - z_ft
    t3 = (-1.0, -dztop(sa)); tl = math.hypot(*t3); t3 = (t3[0] / tl, t3[1] / tl)
    P1 = (s_out, z_ft + 0.55 * hz); P2 = (sa - 0.55 * ry_t * t3[0], z_te - 0.55 * ry_t * t3[1])
    for i in range(20):
        t = i / 20; m = 1 - t
        dense.append((m**3 * P0[0] + 3 * m * m * t * P1[0] + 3 * m * t * t * P2[0] + t**3 * P3[0],
                      m**3 * P0[1] + 3 * m * m * t * P1[1] + 3 * m * t * t * P2[1] + t**3 * P3[1]))
    for i in range(24):
        s_ = sa - (sa - s_in - cr) * i / 24; dense.append((s_, ztop(s_)))
    for i in range(6):                                                # top inside corner
        a = math.pi / 2 + (math.pi / 2) * i / 6; dense.append((s_in + cr + cr * math.cos(a), ztop(s_in) - cr + cr * math.sin(a)))
    for i in range(10): dense.append((s_in, ztop(s_in) - cr - (ztop(s_in) - z0 - 2 * cr) * i / 10))
    for i in range(6):                                                # bottom inside corner
        a = math.pi + (math.pi / 2) * i / 6; dense.append((s_in + cr + cr * math.cos(a), z0 + cr + cr * math.sin(a)))
    # resample evenly by length, from the first point
    seg = [math.dist(a, b) for a, b in zip(dense, dense[1:] + dense[:1])]
    tot = sum(seg); out = []; acc = 0.0; j = 0
    for k in range(n):
        target = tot * k / n
        while acc + seg[j] < target: acc += seg[j]; j += 1
        f = (target - acc) / seg[j] if seg[j] > 0 else 0.0
        a, b = dense[j], dense[(j + 1) % len(dense)]
        out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
    return out


def corner_loft(sw, sx=1):
    """the 3 o'clock corner of the 12 swivel, from the strap's edge (x = sw, the lug's flat inside face) round to LOFT_JOIN_Y on the
    arm: a loft through corner_section()s square to the swivel's outline (the first ones turned to x = sw, so the inside face is
    square to the bar). Returns (solid, join point, join direction)"""
    z0, z1 = YOKE_Z
    poly = cushion_pts(BAND_D, 0.05)                                   # anticlockwise from 3 o'clock: up the 3 side, across the 12 end
    y_end = PIVOT_Y - KNUCKLE_R - 0.6                                 # on down the arm past the knuckle's start (the side profile trims it)
    i0 = min(range(len(poly)), key=lambda i: abs(poly[i][1] - y_end) + (0 if poly[i][0] > 0 else 99))
    i_arm = min(range(len(poly)), key=lambda i: abs(poly[i][1] - LOFT_JOIN_Y) + (0 if poly[i][0] > 0 else 99))
    i1 = min(range(len(poly)), key=lambda i: abs(poly[i][0] - sw) + (0 if poly[i][1] > 0 else 99))
    path = poly[i0:i1 + 1][::-1]                                       # from the strap's edge round to the arm
    path[0] = (sw, path[0][1])
    cum = [0.0]
    for a, b in zip(path, path[1:]): cum.append(cum[-1] + math.dist(a, b))
    Ltot = cum[-1]; foot = lug_footprint(sw)
    L_arm = Ltot - sum(math.dist(a, b) for a, b in zip(poly[i0:i_arm + 1], poly[i0 + 1:i_arm + 1]))   # where the plain arm begins
    def at(sl):
        j = max(1, min(len(path) - 1, next((k for k, c in enumerate(cum) if c >= sl), len(path) - 1)))
        a, b = path[j - 1], path[j]; f = (sl - cum[j - 1]) / max(1e-9, cum[j] - cum[j - 1])
        p = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f); t = ((b[0] - a[0]), (b[1] - a[1])); tl = math.hypot(*t)
        return p, (t[0] / tl, t[1] / tl)
    wires = []; N = LOFT_SECTIONS; NA = 6                             # the corner and lug in N steps, the plain arm in NA more
    st = []
    for k in range(N + NA + 1):
        sl = L_arm * k / N if k <= N else L_arm + (Ltot - L_arm) * (k - N) / NA
        st.append(sl)
    # the lug's growth along the path, faired (a gaussian over 1.2 mm of path): the raw growth has kinks wherever the plan outline
    # changes from line to arc to spline, and the loft turns every kink into a lump (Adam: "the surface anatomy... its lumpy")
    raw = []
    for k, sl in enumerate(st):
        p, t = at(sl); nrm = (-t[1], t[0])
        w = min(1.0, sl / (0.45 * L_arm)); w = w * w * (3 - 2 * w)
        m = ((1 - w) * 1.0 + w * t[0] * (1 if t[0] >= 0 else -1), (1 - w) * 0.0 + w * t[1] * (1 if t[0] >= 0 else -1))
        ml = math.hypot(*m); m = (m[0] / ml, m[1] / ml)
        sd = (m[1], -m[0]) if (m[1] * nrm[0] - m[0] * nrm[1]) > 0 else (-m[1], m[0])
        if sd[0] * nrm[0] + sd[1] * nrm[1] < 0: sd = (-sd[0], -sd[1])
        raw.append(ray_exit(p, sd, foot) if k < N else 0.0)
    sig = 1.2; fair = []
    for k, sl in enumerate(st):
        if k >= N: fair.append(0.0); continue
        num = den = 0.0
        for j, sj in enumerate(st[:N]):
            for sj_ in (sj, -sj):                                     # (mirrored at the strap's edge, so the cap keeps its full growth)
                wgt = math.exp(-0.5 * ((sl - sj_) / sig) ** 2); num += wgt * raw[j]; den += wgt
        fair.append(num / den)
    for k in range(N + NA + 1):
        sl = st[k]
        p, t = at(sl)
        nrm = (-t[1], t[0])                                            # outward: the path runs clockwise round the corner, the case on its right
        w = min(1.0, sl / (0.45 * L_arm)); w = w * w * (3 - 2 * w)     # turn the section planes from x = const to square to the outline
        m = ((1 - w) * 1.0 + w * t[0] * (1 if t[0] >= 0 else -1), (1 - w) * 0.0 + w * t[1] * (1 if t[0] >= 0 else -1))
        ml = math.hypot(*m); m = (m[0] / ml, m[1] / ml)
        sd = (m[1], -m[0]) if (m[1] * nrm[0] - m[0] * nrm[1]) > 0 else (-m[1], m[0])
        if sd[0] * nrm[0] + sd[1] * nrm[1] < 0: sd = (-sd[0], -sd[1])
        sc = 1.0 / max(0.5, sd[0] * nrm[0] + sd[1] * nrm[1])
        e = fair[k]
        pts = [V(sx * (p[0] + s_ * sd[0]), p[1] + s_ * sd[1], z_) for s_, z_ in corner_section(e, sc, z0, z1)]
        if sx < 0: pts = pts[::-1]                                     # (the 9 o'clock corner lofted from mirrored sections: a mirrored solid is invalid)
        wires.append(cq.Wire.assembleEdges([cq.Edge.makeSpline(pts, periodic=True)]))
        if k == N + NA: pj, tj = (sx * p[0], p[1]), (sx * t[0], t[1])
    from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
    from OCP.Approx import Approx_ParametrizationType
    ts = BRepOffsetAPI_ThruSections(True, False, 1e-6)
    ts.SetMaxDegree(5); ts.SetParType(Approx_ParametrizationType.Approx_Centripetal)   # (smoothing crashes OCC; degree 3 overshoots)
    for w_ in wires: ts.AddWire(w_.wrapped)
    ts.Build()
    solid = cq.Solid(ts.Shape())
    return cq.Workplane('XY').add(solid), pj, tj


def x_outline(y, d):
    """x of the plan outline grown by d (arrays welcome) at height y, on the 3 o'clock side and NE corner (y short of the corner's top)"""
    import numpy as np
    (scx, scy, rs, _, a_s), (ccx, ccy, rc, _, _) = cushion_arcs(0.0)[:2]
    side = scx + np.sqrt(np.maximum((rs + d) ** 2 - y ** 2, 0.0))
    corner = ccx + np.sqrt(np.maximum((rc + d) ** 2 - (y - ccy) ** 2, 0.0))
    return np.where(y <= (rs + d) * math.sin(math.radians(a_s)), side, corner)


def arm_field():
    """the arm's inner face on the 3 o'clock side as x = F(y, z), returned as a function (Adam, P15: "not congruent with the case wall").
    It is the case's own section grown by the resting gap, or, where the swing needs more, by what keeps ARM_RUN_CLR clear at every
    angle down (and touching at the up-stop). The need is grown and blurred, so the gap widens smoothly toward the knuckle's foot; it
    fades out toward the corner, just inside the plain face there, so that face takes over without a seam."""
    import numpy as np
    from scipy import ndimage
    z0, z1 = YOKE_Z; h = 0.05; P = ARM_FIELD
    zs = np.linspace(Z_BOT, Z_CREST - 0.01, 400); ss = np.array([s_at(z) for z in zs])
    zb = Z_BOT + 0.45; m = zs < zb; f = (zs[m] - Z_BOT) / 0.45                 # the underside's softened edge (BOT_ROUND), a hair outside
    ss[m] = (s_low(Z_BOT) - BOT_ROUND) * (1 - f) + s_low(zb) * f + 0.05
    s_case = lambda z: np.interp(z, zs, ss, left=np.nan, right=np.nan)
    gap = lambda z: G_BOT + (G_TOP - G_BOT) * (np.clip(z, z0, z1) - z0) / (z1 - z0)
    Y = np.arange(P['y0'] - 1.0, P['y1'] + 1.0 + 1e-9, h); Z = np.arange(z0 - 0.3, z1 + 0.3 + 1e-9, h)
    YY, ZZ = np.meshgrid(Y, Z, indexing='ij')
    base = x_outline(YY, s_case(ZZ) + gap(ZZ))
    need = np.full_like(base, -np.inf)
    a0, a1, da = SWING_FIELD
    for a in np.arange(a0, a1 + 1e-9, da):                            # where each point of the arm sits when the swivel is swung a down
        th = math.radians(-a); dy, dz = YY - PIVOT_Y, ZZ - PIVOT_Z
        yr = PIVOT_Y + dy * math.cos(th) - dz * math.sin(th); zr = PIVOT_Z + dy * math.sin(th) + dz * math.cos(th)
        need = np.fmax(need, x_outline(yr, s_case(zr) + (ARM_RUN_CLR if a > 0 else 0.0)))
    raw = np.nan_to_num(np.maximum(need - base, 0.0), nan=0.0)
    ex = ndimage.gaussian_filter(ndimage.maximum_filter(raw, size=int(2 * P['grow'] / h) | 1, mode='nearest'), P['blur'] / h, mode='nearest')
    lift = max(0.0, float(np.max(raw - ex))) + 0.01
    ex = ex + lift
    t = np.clip((P['y1'] - YY) / P['taper'], 0, 1); t = t * t * (3 - 2 * t)  # fade toward the corner, ending 0.08 inside the plain face
    F = base + ex * t - 0.08 * (1 - t)
    fade = (YY > P['y1'] - P['taper']) & (raw > 0.005)
    print('  arm field: need up to %.3f (at the knuckle foot), blurred lift %.3f, need left in the fade %.3f'
          % (raw.max(), lift, float(raw[fade].max()) if fade.any() else 0.0), flush=True)
    def at(y, z):
        zc = min(max(z, Z[0]), Z[-1])
        i = (y - Y[0]) / h; j = (zc - Z[0]) / h; i0, j0 = int(i), int(j); fi, fj = i - i0, j - j0
        i1, j1 = min(i0 + 1, len(Y) - 1), min(j0 + 1, len(Z) - 1)
        v = ((F[i0, j0] - base[i0, j0]) * (1 - fi) * (1 - fj) + (F[i1, j0] - base[i1, j0]) * fi * (1 - fj)
             + (F[i0, j1] - base[i0, j1]) * (1 - fi) * fj + (F[i1, j1] - base[i1, j1]) * fi * fj)
        return float(x_outline(np.array(y), s_case(np.array(z)) + gap(np.array(z)))) + v   # (beyond the band of heights, the edge's lift)
    return at


def arm_cutter(sx, F):
    """what the arm's inner face leaves: a loft through y = const sections, each bounded by the face x = F(y, z) (sx: which side)"""
    z0, z1 = YOKE_Z; P = ARM_FIELD
    n = int(round((P['y1'] - P['y0']) / P['step'])); wires = []
    for k in range(n + 1):
        y = P['y0'] + (P['y1'] - P['y0']) * k / n
        zs = [z0 - 1.0 + (z1 - z0 + 2.0) * i / 40 for i in range(41)]
        pts = [V(sx * F(y, z), y, z) for z in zs]; xb = sx * 18.0
        wires.append(cq.Wire.assembleEdges([cq.Edge.makeSpline(pts), cq.Edge.makeLine(pts[-1], V(xb, y, zs[-1])),
                                            cq.Edge.makeLine(V(xb, y, zs[-1]), V(xb, y, zs[0])), cq.Edge.makeLine(V(xb, y, zs[0]), pts[0])]))
    return cq.Workplane('XY').add(cq.Solid.makeLoft(wires, ruled=False))


def u_field():
    """v3.2: the swivel's inner face all round its U (from y U_FIELD['y0'] down the 3 o'clock arm, round the corner and the 12 o'clock end,
    to the same point on the 9 o'clock arm), as a plan offset F(station, z) from the cushion's outline. Each point starts at the case's
    section grown by the resting gap and is pushed out until, at every angle of U_SWING, the case stays ARM_RUN_CLR off it (0 swinging up:
    that's the stop). The push is grown and blurred, so the face stays one smooth surface. Returns a dict for u_cutter()."""
    import numpy as np
    from scipy import ndimage
    from scipy.spatial import cKDTree
    z0, z1 = YOKE_Z; P = U_FIELD
    pts, nrm = [], []
    for cx, cy, r, a0, a1 in cushion_arcs(0.0):
        n = max(2, int(abs(math.radians(a1 - a0)) * r / 0.02))
        for i in range(n):
            a = math.radians(a0 + (a1 - a0) * i / n); pts.append((cx + r * math.cos(a), cy + r * math.sin(a))); nrm.append((math.cos(a), math.sin(a)))
    pts, nrm = np.array(pts), np.array(nrm); tree = cKDTree(pts)
    zs = np.linspace(Z_BOT, Z_CREST - 0.01, 600); ss = np.array([s_at(z) for z in zs])
    zb = Z_BOT + 0.45; m = zs < zb; f = (zs[m] - Z_BOT) / 0.45                 # the underside's softened edge, a hair outside
    ss[m] = (s_low(Z_BOT) - BOT_ROUND) * (1 - f) + s_low(zb) * f + 0.05
    s_case = lambda z: np.interp(z, zs, ss, left=np.nan, right=np.nan)
    gap = lambda z: G_BOT + (G_TOP - G_BOT) * (np.clip(z, z0, z1) - z0) / (z1 - z0)
    sel = np.where(pts[:, 1] >= P['y0'])[0]; sel = sel[np.argsort(np.arctan2(pts[sel, 1], pts[sel, 0]))]
    path, pn = pts[sel], nrm[sel]
    cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    su = np.linspace(0, cum[-1], int(round(cum[-1] / P['step'])) + 1)
    sp = np.stack([np.interp(su, cum, path[:, 0]), np.interp(su, cum, path[:, 1])], 1)
    sn = np.stack([np.interp(su, cum, pn[:, 0]), np.interp(su, cum, pn[:, 1])], 1); sn /= np.linalg.norm(sn, axis=1)[:, None]
    Z = np.linspace(z0 - 0.3, z1 + 0.3, P['nz']); base = s_case(Z) + gap(Z)
    g = np.zeros((len(su), len(Z)))
    A = np.arange(U_SWING[0], U_SWING[1] + 1e-9, U_SWING[2]); C = np.where(A > 0, ARM_RUN_CLR, 0.0)
    for it in range(60):
        off = base[None, :] + g
        qx = sp[:, None, 0] + sn[:, None, 0] * off; qy = sp[:, None, 1] + sn[:, None, 1] * off; qz = np.broadcast_to(Z[None, :], off.shape)
        dy, dz = qy - PIVOT_Y, qz - PIVOT_Z; worst = np.full(off.shape, -np.inf)
        for a, c in zip(A, C):
            th = math.radians(-a); yr = PIVOT_Y + dy * math.cos(th) - dz * math.sin(th); zr = PIVOT_Z + dy * math.sin(th) + dz * math.cos(th)
            Q = np.stack([qx.ravel(), yr.ravel()], 1); _, k = tree.query(Q)
            d = np.einsum('ij,ij->i', Q - pts[k], nrm[k]) - s_case(zr.ravel())
            worst = np.maximum(worst, (c - np.where(np.isnan(d), 99.0, d)).reshape(off.shape))
        inc = np.maximum(worst, 0.0)
        if inc.max() < 1e-3: break
        g += inc
    dzs = Z[1] - Z[0]
    ex = ndimage.gaussian_filter(ndimage.maximum_filter(g, size=(int(2 * P['grow'] / P['step']) | 1, int(2 * P['grow'] / dzs) | 1), mode='nearest'),
                                 (P['blur'] / P['step'], P['blur'] / dzs), mode='nearest')
    lift = max(0.0, float(np.max(g - ex))) + 0.01; ex = ex + lift
    ex = np.maximum(ex, ex[::-1])                                     # (the 3 and 9 sides alike: each station takes the larger of it and its mirror)
    F = base[None, :] + ex                                            # the face's plan offset off the outline ...
    up = Z >= Z_EQ; j_eq = int(np.argmax(up))
    F[:, up] = np.maximum.accumulate(np.maximum(F[:, up], F[:, [j_eq]]), axis=1)   # ... rising straight above the widest point
    if V33:   # v3.3: the pill is widest at the hinge line, the swivel's middle, so a face following it both ways is a groove no straight cutter
              # reaches (Adam, 2026-11-28: "agreed then, straight-drop"). Below the widest it drops straight (or stands further out where the swing
              # asks), so the whole face is cut from the swivel's underside; the gap under its lower inside edge opens to about 1.6
        jw = int(np.argmin(np.abs(Z - Z_MID)))
        F[:, :jw + 1] = np.maximum.accumulate(F[:, jw::-1], axis=1)[:, ::-1]
    Fs = ndimage.gaussian_filter1d(F, 0.4 / dzs, axis=1, mode='nearest')   # (the bend into the straight rise eased: a crease there broke OCC's clean)
    F = Fs + np.maximum(0.0, (F - Fs).max(axis=1))[:, None]
    print('  U field: %d stations, need up to %.2f (resting gap kept above it), blurred lift %.3f, %d passes' % (len(su), g.max(), lift, it + 1), flush=True)
    return dict(p=sp, n=sn, Z=Z, F=F, ex=ex, raw=g, s_case=s_case, gap=gap)


def u_cutter(U):
    """what v3.2's inner face leaves: a loft through sections square to the outline, each bounded by the face (plan offset F from it)"""
    import numpy as np
    z0, z1 = YOKE_Z; zz = [z0 - 1.0 + (z1 - z0 + 2.0) * i / 40 for i in range(41)]; wires = []
    for i in range(len(U['p'])):
        p, n = U['p'][i], U['n'][i]
        Z0 = U['Z'][0]; f0 = U['F'][i][0] - float(U['s_case'](Z0) + U['gap'](Z0))   # (below the field it carries on along the case, from its last value)
        F = [float(np.interp(z, U['Z'], U['F'][i])) if z >= Z0 else float(U['s_case'](z) + U['gap'](z) + f0) for z in zz]
        pts = [V(p[0] + n[0] * f, p[1] + n[1] * f, z) for f, z in zip(F, zz)]
        b0, b1 = V(p[0] - 5 * n[0], p[1] - 5 * n[1], zz[0]), V(p[0] - 5 * n[0], p[1] - 5 * n[1], zz[-1])
        wires.append(cq.Wire.assembleEdges([cq.Edge.makeSpline(pts), cq.Edge.makeLine(pts[-1], b1), cq.Edge.makeLine(b1, b0), cq.Edge.makeLine(b0, pts[0])]))
    return cq.Workplane('XY').add(cq.Solid.makeLoft(wires, ruled=False))


def bar_section(x, w, z0, z1, n=64):
    """the cross bar's section in the plane x = const, as (y, z) points (Adam, P14): the plain rolled band (w = 0), its top turning into
    the lug's falling top and its rolls tightening as it reaches the lug (w = 1), where it is the lug's own section cut at the bar's face.
    Laid out as corner_section(): tangent stretches, resampled evenly from the same corner, so the loft stays taut."""
    yc = CUSH['B'] - CUSH['Re']
    y_band = yc + math.sqrt((CUSH['Re'] + BAND_D) ** 2 - x * x)       # the swivel's outline, the lug sections' s = 0
    s_bar = yc + math.sqrt((CUSH['Re'] + BAND_D_STRAP) ** 2 - x * x) - y_band
    rt, rb = BAR_ROLL; r_t = rt + (BAR_EDGE_R - rt) * w; r_b = rb + (BAR_EDGE_R - rb) * w
    r_tz, r_bz = r_t * ZK, r_b * ZK                                   # their heights
    s_f0, slope = LOFT_FALL; kw = 1.0
    def ztop(s_):
        d = s_ - s_f0
        if d <= -kw: return z1
        if d >= kw: return z1 - w * slope * d
        return z1 - w * slope * (d + kw) ** 2 / (4 * kw)
    def dztop(s_):
        d = s_ - s_f0
        return 0.0 if d <= -kw else (-w * slope if d >= kw else -w * slope * (d + kw) / (2 * kw))
    s_in = -4.6; cr = 0.6; dense = []
    sa = s_bar - r_t; z_te = ztop(sa); z_ft = z_te - r_tz
    for i in range(12): dense.append((s_in + cr + (s_bar - r_b - s_in - cr) * i / 12, z0))
    for i in range(16):                                               # the lower roll
        a = math.pi * 1.5 + (math.pi / 2) * i / 16; dense.append((s_bar - r_b + r_b * math.cos(a), z0 + r_bz + r_bz * math.sin(a)))
    for i in range(4): dense.append((s_bar, z0 + r_bz + (z_ft - z0 - r_bz) * i / 4))
    t3 = (-1.0, -dztop(sa)); tl = math.hypot(*t3); t3 = (t3[0] / tl, t3[1] / tl)   # the upper roll: a cubic, as the corners'
    P0, P3 = (s_bar, z_ft), (sa, z_te); P1 = (s_bar, z_ft + 0.55 * r_tz); P2 = (sa - 0.55 * r_t * t3[0], z_te - 0.55 * r_t * t3[1])
    for i in range(20):
        t = i / 20; m = 1 - t
        dense.append((m**3 * P0[0] + 3 * m * m * t * P1[0] + 3 * m * t * t * P2[0] + t**3 * P3[0],
                      m**3 * P0[1] + 3 * m * m * t * P1[1] + 3 * m * t * t * P2[1] + t**3 * P3[1]))
    for i in range(24):
        s_ = sa - (sa - s_in - cr) * i / 24; dense.append((s_, ztop(s_)))
    for i in range(6):
        a = math.pi / 2 + (math.pi / 2) * i / 6; dense.append((s_in + cr + cr * math.cos(a), ztop(s_in) - cr + cr * math.sin(a)))
    for i in range(10): dense.append((s_in, ztop(s_in) - cr - (ztop(s_in) - z0 - 2 * cr) * i / 10))
    for i in range(6):
        a = math.pi + (math.pi / 2) * i / 6; dense.append((s_in + cr + cr * math.cos(a), z0 + cr + cr * math.sin(a)))
    seg = [math.dist(a, b) for a, b in zip(dense, dense[1:] + dense[:1])]
    tot = sum(seg); out = []; acc = 0.0; j = 0
    for k in range(n):
        target = tot * k / n
        while acc + seg[j] < target: acc += seg[j]; j += 1
        f = (target - acc) / seg[j] if seg[j] > 0 else 0.0
        a, b = dense[j], dense[(j + 1) % len(dense)]
        out.append((y_band + a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
    return out


def cross_bar(sw):
    """the strap's stretch between the lugs, x from -sw to sw: a loft through bar_section()s, plain mid-span and blending into each lug's
    top over BAR_BLEND (smoothstep, so it eases in and out)"""
    z0, z1 = YOKE_Z; wires = []; n = int(round(2 * sw / 0.5))
    for k in range(n + 1):
        x = -sw + 2 * sw * k / n
        u = max(0.0, min(1.0, (abs(x) - (sw - BAR_BLEND)) / BAR_BLEND)); w = u * u * (3 - 2 * u)
        pts = [V(x, y_, z_) for y_, z_ in bar_section(x, w, BAR_Z0 if BAR_Z0 is not None else z0, z1)]
        wires.append(cq.Wire.assembleEdges([cq.Edge.makeSpline(pts, periodic=True)]))
    from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
    from OCP.Approx import Approx_ParametrizationType
    ts = BRepOffsetAPI_ThruSections(True, False, 1e-6)
    ts.SetMaxDegree(5); ts.SetParType(Approx_ParametrizationType.Approx_Centripetal)
    for w_ in wires: ts.AddWire(w_.wrapped)
    ts.Build()
    return cq.Workplane('XY').add(cq.Solid(ts.Shape()))


def build_yoke():
    z0, z1 = YOKE_Z; K = KNUCKLE_R; sw = STRAP_W / 2 + STRAP_GAP
    side = (cq.Workplane('YZ').workplane(offset=-40).moveTo(PIVOT_Y, z1).lineTo(40, z1).lineTo(40, z0).lineTo(PIVOT_Y, z0)
            .threePointArc((PIVOT_Y - K, PIVOT_Z), (PIVOT_Y, z1)).close().extrude(80))
    # what the swivel keeps off: the case's own section grown G_TOP to G_BOT; and by the knuckles, the case's sweep about the hinge
    # (Adam, P12: "the lug should follow this profile, not indent the side of the case"): the arm's inner face follows the case's own
    # curves, carved just enough to clear through the swing, and the case isn't touched
    keep = case_keepout(z0, z1, G_TOP, G_BOT)
    F = None if V32 else arm_field()                                  # down the arms: one smooth face, cleared for the swing (P15)
    # each side one loft, from the strap's edge round the corner and down the arm. Each piece is cut by the keep-outs first and trimmed
    # to the knuckle's half-round last (cutting after a fuzzy trim, or a union, silently cut nothing); the 9 o'clock side is the 3's
    # loft mirrored (lofting mirrored sections gave a solid the booleans mangled)
    loft, pj, tj = corner_loft(sw, 1)
    short = box(-40, 40, -40, PIVOT_Y, -20, 20).cut(xcyl(PIVOT_Y, PIVOT_Z, K, -40, 40))   # (cutting this trims cleanly; intersecting the side profile didn't)
    pieces = []
    cut_in = u_cutter(u_field()) if V32 else None                     # v3.2: one face all round the U, cleared for its swing
    for sx, lf in ((1, loft), (-1, loft.mirror('YZ'))):
        pc = lf.cut(cut_in) if V32 else lf.cut(keep).cut(arm_cutter(sx, F))
        tr = pc.cut(short)                                            # the knuckle's half-round: what's short of the hinge line goes, but the round
        if not tr.val().isValid(): tr = pc.cut(short, clean=False)    # (v3.3: OCC's face-merging after this cut broke the solid; unmerged it's whole)
        pieces.append(tr)
    print('  corners: valid %s/%s, %.1f / %.1f mm3' % (pieces[0].val().isValid(), pieces[1].val().isValid(), vol(pieces[0]), vol(pieces[1])), flush=True)
    # the strap's stretch between the lugs: the thinner rolled band, its ends turning into the lugs' tops (P14)
    thin = cross_bar(sw).cut(cut_in if V32 else keep)
    print('  cross bar: valid %s, %.1f mm3' % (thin.val().isValid(), vol(thin)), flush=True)
    y = fz('fuse', fz('fuse', pieces[0], pieces[1]), thin, 1e-3)      # (the bar's ends and the lugs' inside faces share a plane: at 1e-4 they stayed apart)
    y = y.cut(box(-40, 40, -40, 0, -20, 20))
    for sx in (1, -1):
        lo = lambda a, b: (min(sx * a, sx * b), max(sx * a, sx * b))
        y = y.cut(xcyl(BAR['y'], BAR['z'], BAR['tip_d'] / 2, *lo(sw - E, sw + BAR['tip_depth'])))                  # the spring bar's tips
        y = y.cut(xcyl(PIVOT_Y, PIVOT_Z, SHOULDER['bore'] / 2, *lo(ARM_IN - 2, ARM_OUT + 1)))                      # the shoulder's bore
        y = y.cut(xcyl(PIVOT_Y, PIVOT_Z, SHOULDER['seat_d'] / 2, *lo(ARM_OUT - SHOULDER['seat_depth'], ARM_OUT + 1)))  # its head's seat
    return y


# ---------------------------------------------------------------- flat parts and hardware
def build_flat():
    crystal = cushion_prism(S_CRY + CRY_PRESS, Z_CRY0, Z_CRY1)
    ring_out = mov_prism(RING_CLR, Z_PLATES, Z_LEDGE0)
    ring = ring_out.cut(cushion_prism(S_WIN, Z_PLATES - 1, Z_LEDGE0 + 1))
    dial = ring_out
    for sx in (1, -1):
        dial = dial.cut(zcyl(sx * DISC_X, 0, DIAL_HOLE_R, Z_PLATES - 1, Z_LEDGE0 + 1))
    return crystal, ring, dial


def build_hardware():
    sw = STRAP_W / 2 + STRAP_GAP
    bar = xcyl(BAR['y'], BAR['z'], BAR['tube_d'] / 2, -STRAP_W / 2, STRAP_W / 2)
    for sx in (1, -1):
        lo = sorted([sx * STRAP_W / 2, sx * (sw + BAR['tip_depth'] - 0.1)])
        bar = bar.union(xcyl(BAR['y'], BAR['z'], BAR['tip_d'] / 2 - 0.03, *lo))
    screws = None
    for sx in (1, -1):
        for sy in (1, -1):
            yy = sy * PIVOT_Y; x_head = ARM_OUT - SHOULDER['seat_depth'] + 0.05; x_end = SPOT_X
            s = (xcyl(yy, PIVOT_Z, SHOULDER['head_d'] / 2, *sorted([sx * x_head, sx * (x_head + SHOULDER['head_h'])]))
                 .union(xcyl(yy, PIVOT_Z, SHOULDER['d'] / 2, *sorted([sx * x_end, sx * x_head])))
                 .union(xcyl(yy, PIVOT_Z, 0.8, *sorted([sx * x_end, sx * (x_end - (SHOULDER['thread_need'] if SLEEVE else SHOULDER['tap_depth'] - 0.2))]))))
            screws = s if screws is None else screws.union(s)
    for x, yy in BACK_SCREWS:
        h = (BACK_SCREW['csk_d'] - BACK_SCREW['clear']) / 2
        s = (cq.Workplane('XY').workplane(offset=Z_BOT + 0.02).center(x, yy).circle(BACK_SCREW['csk_d'] / 2 - 0.05)
             .workplane(offset=h).circle(0.8).loft().union(zcyl(x, yy, 0.8, Z_BOT + 0.02 + h, Z_BACK + BACK_SCREW['tap_depth'] - 0.3)))
        screws = screws.union(s)
    return bar, screws


def vol(w):
    try:
        return sum(s.Volume() for s in w.solids().vals())
    except Exception:
        return 0.0


def main():
    os.makedirs(STL_DIR, exist_ok=True); os.makedirs(STEP_DIR, exist_ok=True)
    case, back = build_case_and_back(); print('case', round(vol(case), 1), 'back', round(vol(back), 1), flush=True)
    yoke12 = build_yoke(); print('yoke', round(vol(yoke12), 1), flush=True)
    yoke6 = yoke12.mirror('XZ')
    crystal, ring, dial = build_flat()
    bar12, screws = build_hardware(); bar6 = bar12.mirror('XZ')
    parts = {'case': case, 'back': back, 'lug12': yoke12, 'lug6': yoke6, 'crystal': crystal, 'ring': ring, 'dial': dial,
             'bar12': bar12, 'bar6': bar6, 'screws': screws}
    for f in os.listdir(STL_DIR):
        if f.endswith('.stl') and f[:-4] not in SIM_MESHES: os.remove(os.path.join(STL_DIR, f))
    for k, w in parts.items():
        to_sim = k in SIM_MESHES
        fine = k in ('lug12', 'lug6', 'case', 'back')                   # the curved skins finer, so their highlights don't band
        finer = k in ('case', 'back')                                 # (v3.3's pill drew long triangles near 3 o'clock, which read as a dent: Adam's P1)
        cq.exporters.export(w, os.path.join(STL_DIR if to_sim else STEP_DIR, (k if to_sim else SLUG + '-' + k) + '.stl'),
                            tolerance=0.008 if finer else 0.02 if fine else 0.012, angularTolerance=0.03 if finer else 0.05 if fine else 0.1)
        cq.exporters.export(w, os.path.join(STEP_DIR, SLUG + '-' + k + '.step'))
    # ---- checks
    rep = {'volumes': {k: round(vol(w), 2) for k, w in parts.items()}}
    for k in ('case', 'lug12', 'back'):
        bb = parts[k].val().BoundingBox(); rep[k + '_bbox'] = [round(v, 3) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)]
    sw = {}
    for a in ([0, 5, 10, 15, U_SWING[1]] if V32 else [0, 5, 10, 15, SWING_DOWN, 30, 45, 60, 75]):
        r = rot_x(yoke12, -a)
        sw[a] = round(vol(r.intersect(case)) + vol(r.intersect(back)), 4)
    rep['lug_vs_case_by_swing_deg'] = sw
    hit = lambda a: vol(rot_x(yoke12, -a).intersect(case)) + vol(rot_x(yoke12, -a).intersect(back)) > 1e-3
    lo = max([float(a) for a, v in sw.items() if v <= 1e-3 and all(w <= 1e-3 for b, w in sw.items() if float(b) <= float(a))] + [0.0])
    hi = next((a for a in np.arange(lo + 2.5, 90.01, 2.5) if hit(a)), None)   # the free swing down: scanned up to the first contact, then halved
    if hi is None: rep['down_free_to_deg'] = 90.0
    else:
        lo = hi - 2.5
        for _ in range(6):
            mid = (lo + hi) / 2
            if hit(mid): hi = mid
            else: lo = mid
        rep['down_free_to_deg'] = round(lo, 1)
    rep['lug_vs_case_at_rest'] = round(vol(yoke12.intersect(case)), 4)
    rep['up_stop_deg'] = None                            # the up-stop: where the yoke first meets the case swinging up (scanned)
    for i in range(1, 41):
        a = 0.5 * i
        if vol(rot_x(yoke12, a).intersect(case)) > 1e-3:
            lo, hi = a - 0.5, a
            for _ in range(6):
                mid = (lo + hi) / 2
                if vol(rot_x(yoke12, mid).intersect(case)) > 1e-3: hi = mid
                else: lo = mid
            rep['up_stop_deg'] = round(hi, 2); break
    loop = xcyl(BAR['y'], BAR['z'], LOOP_R, -STRAP_W / 2, STRAP_W / 2)
    rep['strap_loop_vs_case_by_swing'] = {a: round(vol(rot_x(loop, -a).intersect(case)) + vol(rot_x(loop, -a).intersect(back)), 4) for a in (0, 10, SWING_DOWN)}
    rep['strap_loop_vs_yoke'] = round(vol(loop.intersect(yoke12)), 4)
    mov = mov_prism(0, Z_BACK, Z_PLATES)
    rep['movement_vs_case'] = round(vol(mov.intersect(case)) + vol(mov.intersect(back)), 4)
    discs = zcyl(DISC_X, 0, DISC_R, Z_DISC0, Z_DISC1).union(zcyl(-DISC_X, 0, DISC_R, Z_DISC0, Z_DISC1))
    rep['discs_vs_case'] = round(vol(discs.intersect(case)), 4)
    rep['discs_vs_dial'] = round(vol(discs.intersect(dial)), 4)
    x0c = CROWN_X0
    crown = xcyl(0, STEM_Z, CROWN_R, x0c, x0c + 4.0)
    rep['crown_vs_case_and_lugs'] = round(vol(crown.intersect(case)) + vol(crown.intersect(yoke12)) + vol(crown.intersect(yoke6)), 4)
    rep['crown_to_knuckles'] = round(math.hypot(PIVOT_Y, PIVOT_Z - STEM_Z) - KNUCKLE_R - CROWN_R, 2)   # (the two axes' distance, less both radii)
    rep['back_vs_case'] = round(vol(back.intersect(case)), 4)
    rep['crystal_vs_case (press, expect small)'] = round(vol(crystal.intersect(case)), 4)
    rep['ring_vs_case'] = round(vol(ring.intersect(case)), 4)
    rep['screws_vs_lugs'] = round(vol(screws.intersect(yoke12)) + vol(screws.intersect(yoke6)), 4)
    rep['screws_vs_case'] = round(vol(screws.intersect(case)), 4)
    rep['screws_vs_back (thread engagement, expect some)'] = round(vol(screws.intersect(back)), 4)
    rep['screws_vs_movement'] = round(vol(screws.intersect(mov_prism(0, Z_BACK, Z_PLATES))), 4)
    if SLEEVE:
        rep['screw_thread_need_past_shoulder'] = SHOULDER['thread_need']; rep['case_shell_at_hinge'] = SHELL_AT_HINGE
        rep['thread_engagement'] = SLEEVE['engage']
        if SHOULDER.get('pilot'): rep['shoulder_pilot_depth'] = round(X_SURF_PIVOT - SPOT_X, 2); rep['screw_end_to_cup'] = SHOULDER['end_to_cup']
    rep['bar_vs_lug'] = round(vol(bar12.intersect(yoke12)), 4)
    rep['pivot_tap_to_cavity'] = round(SPOT_X - SHOULDER['tap_depth'] - (HX + CLR), 2)
    rep['arm_gap_at_hinge'] = round(X_SURF_PIVOT, 3)
    rep['lug_to_lug'] = round(2 * yoke12.val().BoundingBox().ymax, 2); rep['width_over_arms'] = round(yoke12.val().BoundingBox().xmax * 2, 2); rep['thickness'] = round(Z_CREST - Z_BOT, 2)
    rep['bar_past_case'] = round(BAR['y'] - CUSH['B'], 2)
    json.dump(rep, open(os.path.join(STEP_DIR, SLUG + '-checks.json'), 'w'), indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k != 'volumes'}, indent=1))


if __name__ == '__main__':
    main()
