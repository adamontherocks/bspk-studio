# v4's model (CadQuery): the wedge case round Adam's GFL-2826. Every part as an STL for the sim (sim/projects/assets/v4) and a STEP
# (exports/v4), and the checks (exports/v4/v4-checks.json). Numbers: tools/v4/params.py (v4.1: the profile from Adam's traces).
#   .venv/bin/python tools/v4/model.py && python3 tools/v4/project.py
import json, math, os, sys
import numpy as np
import cadquery as cq
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from params import *
from params import _nose_dir as nose_dir

STL_DIR = os.path.join(ROOT, 'sim', 'projects', 'assets', SLUG)
STEP_DIR = os.path.join(ROOT, 'exports', SLUG)
BIG = 90.0
V = cq.Vector


# ---------------------------------------------------------------- primitives
def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

def zcyl(x, y, r, z0, z1):
    return cq.Workplane('XY').workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)

def xcyl(y, z, r, x0, x1):
    return cq.Workplane('YZ').workplane(offset=x0).center(y, z).circle(r).extrude(x1 - x0)

def rrect(hx, hy, r, z0, z1):
    return cq.Workplane('XY').workplane(offset=z0).sketch().rect(2 * hx, 2 * hy).vertices().fillet(r).finalize().extrude(z1 - z0)

def cyl_dir(p, d, r, h):
    return cq.Workplane('XY').add(cq.Solid.makeCylinder(r, h, V(*[float(c) for c in p]), V(*[float(c) for c in d])))

def to_wrist(s):
    """a dial-frame shape into the wrist frame: turned THETA about x (12 up), its origin to the crystal's underside"""
    return s.rotate((0, 0, 0), (1, 0, 0), THETA).translate((0, Y_O, Z_O))

def halfspace(p, n):
    n = np.array(n, float); n /= np.linalg.norm(n)
    b = cq.Workplane('XY').box(4 * BIG, 4 * BIG, 2 * BIG, centered=(True, True, False))
    ax = np.cross([0, 0, 1], n); s = np.linalg.norm(ax)
    if s > 1e-9: b = b.rotate((0, 0, 0), tuple(ax / s), math.degrees(math.atan2(s, n[2])))
    return b.translate(tuple(float(c) for c in p))

def yz_prism(pts, x0, x1):
    return cq.Workplane('YZ').workplane(offset=x0).polyline([tuple(map(float, p)) for p in pts]).close().extrude(x1 - x0)

def yz_profile(segs, x0, x1):
    """a closed y-z outline of lines ('L', end) and three-point arcs ('A', mid, end), from segs[0] (a start point), extruded along x"""
    w = cq.Workplane('YZ').workplane(offset=x0).moveTo(*segs[0])
    for sg in segs[1:]:
        w = w.lineTo(*sg[1]) if sg[0] == 'L' else w.threePointArc(sg[1], sg[2])
    return w.close().extrude(x1 - x0)

def curve_segs(off, y0, y1):
    """the wrist's curve, offset `off`, from y0 to y1 as three-point arcs, split where its arcs meet"""
    br = sorted((b for b in breaks(off) if min(y0, y1) + 1e-6 < b < max(y0, y1) - 1e-6), reverse=y1 < y0)
    pts = [y0] + br + [y1]
    return [('A', ((a + b) / 2, zc((a + b) / 2, off)), (b, zc(b, off))) for a, b in zip(pts, pts[1:])]

def vol(w):
    try: return w.val().Volume() if hasattr(w, 'val') else w.Volume()
    except Exception: return 0.0

def try_fillet(w, sel, r):
    try:
        out = w.edges(sel).fillet(r)
        return out if out.val().isValid() else w
    except Exception: return w

N12 = (0, math.sin(math.radians(BETA12)), math.cos(math.radians(BETA12)))
DIAL_AXIS = np.array([0.0, -S_, C_])


# ---------------------------------------------------------------- the case
def corners():
    """the case's two bottom corners (P6, P7): a circle R_END tangent to the upright end and to the underside there; what lies outside it in
    the corner (between its two radii to the tangent points) comes off the back and the head alike, so the radius is one curve across the seam.
    (v4.10: was cut only from the circle's centre outward, which left a step where a steep underside meets the circle short of its bottom)"""
    cen, tf, tu = nose_bottom_round(); u, ni = nose_dir(); D = nose_meet_arc(0.0)                      # v4.15: at 6, the nose's front and the underside
    uo = ((C6_CASE[0] - tu[0]) / R6_CASE, (C6_CASE[1] - tu[1]) / R6_CASE)
    poly = [cen, tf, (tf[0] - 3 * ni[0], tf[1] - 3 * ni[1]), (D[0] - 3 * ni[0] + 3 * uo[0], D[1] - 3 * ni[1] + 3 * uo[1]), (tu[0] + 3 * uo[0], tu[1] + 3 * uo[1]), tu]
    out = yz_prism(poly, -BIG, BIG).cut(xcyl(cen[0], cen[1], R_END, -BIG, BIG))
    for ye, sy in ((Y12, 1),):
        (cy, cz), R = next((c, r) for c, r, lo, hi in arcs(0.0) if lo <= ye <= hi)
        yc = ye - sy * R_END
        zc_ = cz + math.sqrt((R + R_END) ** 2 - (yc - cy) ** 2)
        t = (cy + R * (yc - cy) / (R + R_END), cz + R * (zc_ - cz) / (R + R_END))                # where it meets the underside
        u = ((cy - t[0]) / R, (cz - t[1]) / R)                                                       # from there, out of the case (toward the arc's centre)
        poly = [(yc, zc_), (ye, zc_), (ye + sy * 2.0, zc_), (ye + sy * 2.0, min(t[1], zu(ye)) - 4.0), (t[0] + 4.0 * u[0], t[1] + 4.0 * u[1]), t]
        c = yz_prism(poly, -BIG, BIG).cut(xcyl(yc, zc_, R_END, -BIG, BIG))
        out = c if out is None else out.union(c)
    return out

def top_corners():
    """the head's two top corners (P14): a circle R_TOP tangent to the upright end and to the top (at 6) or the slope (at 12); what lies
    outside it, between its two radii to the tangent points, comes off (the bezel and the frame alike)"""
    cen, tt, tf = nose_top_round(); u, ni = nose_dir(); Bp = nose_meet_top(); t_ = math.radians(THETA)   # v4.15: at 6, the top and the nose's front
    nu = (-math.sin(t_), math.cos(t_))
    poly = [cen, tt, (tt[0] + 3 * nu[0], tt[1] + 3 * nu[1]), (Bp[0] + 3 * nu[0] - 3 * ni[0], Bp[1] + 3 * nu[1] - 3 * ni[1]), (tf[0] - 3 * ni[0], tf[1] - 3 * ni[1]), tf]
    out = yz_prism(poly, -BIG, BIG).cut(xcyl(cen[0], cen[1], R_TOP, -BIG, BIG))
    for ye, sy in ((Y12, -1),):
        a = math.radians(THETA) if sy > 0 else -math.radians(BETA12)               # the top's slope there (rising toward 12 at 6, falling at 12)
        ztop = top_z if sy > 0 else slope12_z
        cy = ye + sy * R_TOP; cz = ztop(cy) - R_TOP / math.cos(a)
        n = (-math.sin(a), math.cos(a))                                            # square to the top, outward
        B = (cy + R_TOP * n[0], cz + R_TOP * n[1]); A = (ye, cz)
        poly = [(cy, cz), A, (ye - sy * 1.0, cz), (ye - sy * 1.0, ztop(ye) + 3.0), (B[0] + 3.0 * n[0], B[1] + 3.0 * n[1]), B]
        c = yz_prism(poly, -BIG, BIG).cut(xcyl(cy, cz, R_TOP, -BIG, BIG))
        out = c if out is None else out.union(c)
    return out

def head_solid():
    """frame and bezel together (P10): 2 x CASE_HX wide (v4.12: 35), upright ends, the top at THETA to the peak, the slope off 12, over the back (the wrist's
    curve T_BACK up); its top corners rounded R_TOP (P14)"""
    return case_body().intersect(seam_side(True))

_BODY = None
def case_body():
    """v4.15: the head and the back as one body (the back is flush with the head): its side profile with the nose, the upright corners, the
    profile rounds and the nose's corners all cut and rounded together, so every round runs on across the seam"""
    global _BODY
    if _BODY is None:
        assert BACK_HX >= CASE_HX - 1e-6
        D = nose_meet_arc(0.0); B = nose_meet_top()
        segs = [D] + curve_segs(0.0, D[0], Y12) + [('L', (Y12, Z_TOP12)), ('L', (Y_PK, Z_PK)), ('L', B)]
        b = try_fillet(yz_profile(segs, -CASE_HX, CASE_HX), '|Z', CASE_R).cut(corners()).cut(top_corners())
        _BODY = nose_plan(b)
    return _BODY

def seam_side(above):
    """everything above (the head's) or below (the back's) the seam between them: the underside's curve T_BACK up"""
    y0, y1 = Y6 - 15.0, Y12 + 8.0
    segs = [(y0, zh(y0))] + curve_segs(T_BACK, y0, y1) + ([('L', (y1, 60.0)), ('L', (y0, 60.0))] if above else [('L', (y1, -60.0)), ('L', (y0, -60.0))])
    return yz_profile(segs, -BIG, BIG)

def nose_cut():
    """v4.15: what comes off at the 6 end's corners, seen from above: in front of the lines from the nose's front (NOSE_HW a side) back to the
    case's sides (NOSE_SIDE_Y)"""
    out = None
    for sx in (-1, 1):
        far = CASE_HX + 4.0
        poly = [(sx * far, nose_plan_y(far) if False else NOSE_SIDE_Y + (far - CASE_HX) * NOSE_K), (0.0, nose_plan_y(0.0)), (0.0, -60.0), (sx * far, -60.0)]
        c = cq.Workplane('XY').workplane(offset=-30).polyline([tuple(map(float, q)) for q in poly]).close().extrude(80)
        out = c if out is None else out.union(c)
    return out

def nose_plan(s):
    """a part with the nose's corners cut back, then rounded CASE_R all in one go: where they meet the front (the whole chain: the top round's,
    the front's and the bottom round's edges) and where they meet the case's sides"""
    s = s.cut(nose_cut())
    def on_chain(e):
        c = e.Center(); d = abs(c.y - nose_plan_y(c.x)) * math.cos(math.atan(NOSE_K))
        return d < 0.05 and abs(c.x) > 9.0 and c.y < NOSE_FY + 3.6 and not (e.geomType() == 'LINE' and abs(e.tangentAt(0.5).z) < 0.3)
    def at_side(e):
        c = e.Center(); return abs(abs(c.x) - CASE_HX) < 0.4 and abs(c.y - NOSE_SIDE_Y) < 0.6
    sel = [e for e in s.edges().vals() if on_chain(e) or at_side(e)]
    try:
        r = s.newObject(sel).fillet(CASE_R)
        if r.val().isValid(): s = r
        else: print('nose corners: rounding invalid, left sharp')
    except Exception as e: print('nose corners not rounded:', e)
    return s

def bezel_region():
    top = to_wrist(box(-BIG, BIG, -BIG, BIG, W_CRY0, W_CRY0 + BIG))                      # the crystal's frame
    p = np.array([0, Y_PK, Z_PK]) - CAP_T * np.array(N12)
    cap12 = halfspace(tuple(p), N12)                                                     # CAP_T under the 12 slope
    return top.union(seam6()).union(cap12)                                               # (seam6 is under the crystal's plane only toward 6)

def seam6():
    """v4.17: toward 6 the seam leaves the crystal's plane SEAM6_KINK from the crystal's centre and turns down to cross the nose's front
    SEAM6_DROP under the end of its top round, so neither part keeps a sliver of the other's face; the side above it (the bezel's)"""
    def dial(y, z): dy, dz = y - Y_O, z - Z_O; return np.array([dy * C_ + dz * S_, -dy * S_ + dz * C_])
    t = np.array(nose_top_round()[2]); f = np.array(NOSE_F1) - np.array(NOSE_F0); f /= np.linalg.norm(f)
    vk = np.array([-SEAM6_KINK, W_CRY0]); vt = dial(*(t + SEAM6_DROP * f))
    d = vt - vk; n = np.array([d[1], -d[0]]); n = n if n[1] > 0 else -n                    # square to it, toward the top
    yz = lambda a: (a[0] * C_ - a[1] * S_, a[0] * S_ + a[1] * C_)
    p = wrist(*vk)
    return halfspace((0.0, p[0], p[1]), (0.0, *yz(n)))

def cavity():
    """the well under the crystal, square to it, down through the head and into the back (the back stops it at its skin)"""
    return to_wrist(rrect(WELL['hx'], WELL['hv'], WELL['r'], -40, W_CRY0 + 3))

def envelope_solid():
    """the room a movement has: the well (less its clearance) from CRY_GAP under the crystal down to the back's skin"""
    return to_wrist(rrect(WELL['hx'] - CLR_MOV, WELL['hv'] - CLR_MOV, WELL['r'], -40, W_CRY0 - CRY_GAP)).cut(mov_skin())

def pivot_points():
    return [(sx, sy, LUG[k]['yp'], LUG[k]['zp']) for sx in (-1, 1) for k, sy in ((12, 1), (6, -1))]

def mov_skin():
    """the back's skin, BACK_WALL over the underside: the well stops there"""
    out = None
    for (cy, cz), R, lo, hi in arcs(BACK_WALL):
        c = xcyl(cy, cz, R, -BIG, BIG).intersect(box(-BIG, BIG, max(lo, -BIG), min(hi, BIG), -BIG, BIG))
        out = c if out is None else out.union(c)
    return out

def jewel_axes():
    """the bezel's screws: two square to the 12 slope halfway down it, two square to the top at the 6 end; x +-JEWEL x"""
    out = []
    ym = (Y_PK + Y12) / 2; zm = slope12_z(ym); n = np.array(N12)
    for sx in (-1, 1): out.append((np.array([sx * JEWEL['x'], ym, zm]), n, sx))
    y6f = nose_top_round()[1][0]                                                        # (v4.16: the 6 end's top now ends at the nose's top round)
    v6 = (-(WELL['hv'] + 0.9) + (y6f - Y_O + W_BZ1 * S_) / C_) / 2                       # halfway between the crystal's 6 edge and the 6 end's top
    y6, z6 = wrist(v6, W_BZ1)
    for sx in (-1, 1): out.append((np.array([sx * JEWEL['x'], y6, z6]), DIAL_AXIS, sx))
    return out

def panel_corners():
    """v4.16: the side panel's outline, exact: PANEL m in from the frame's side face all round. Its ends are arcs round the lugs' pivots (the
    wells' lobes there, R1 + WELL_LOBE_CLR, plus m), its bottom the seam's curve m up (concentric), its top m under the bezel: the crystal's plane,
    then 3.0 under the 12 slope. Returns the corners A (bottom, 6), B (top, 6), T (the top's apex), C (top, 12), D (bottom, 12), and the arcs'
    radius. (v4.14's outline was traced from a grid, its edges stepped.)"""
    from scipy.optimize import brentq
    mm = PANEL['m']; Rw = R1 + WELL_LOBE_CLR + mm; off = T_BACK + mm
    P6, P12 = (LUG[6]['yp'], LUG[6]['zp']), (LUG[12]['yp'], LUG[12]['zp'])
    yo, zo = wrist(0, W_CRY0); th = math.radians(THETA); b = math.radians(BETA12)
    p1 = (yo + mm * math.sin(th), zo - mm * math.cos(th)); d1 = (math.cos(th), math.sin(th))                        # the crystal's plane, m down
    p2 = (Y_PK - mm * math.sin(b), Z_PK - CAP_T / math.cos(b) - mm * math.cos(b)); d2 = (math.cos(b), -math.sin(b))  # CAP_T under the 12 slope, m down
    def line_circle(p, d, c, r, side):
        fx, fz = p[0] - c[0], p[1] - c[1]; bb = 2 * (fx * d[0] + fz * d[1]); cc = fx * fx + fz * fz - r * r; disc = math.sqrt(bb * bb - 4 * cc)
        pts = [(p[0] + t * d[0], p[1] + t * d[1]) for t in ((-bb + disc) / 2, (-bb - disc) / 2)]
        return max(pts, key=lambda q: side * q[0])
    def curve_circle(c, side):
        f = lambda y: math.hypot(y - c[0], zc(y, off) - c[1]) - Rw
        y = brentq(f, c[0] + side * 0.01, c[0] + side * (Rw + 0.5)); return (y, zc(y, off))
    A = curve_circle(P6, 1); D = curve_circle(P12, -1)
    B = line_circle(p1, d1, P6, Rw, 1); C = line_circle(p2, d2, P12, Rw, -1)
    det = d1[0] * (-d2[1]) - d1[1] * (-d2[0]); s = ((p2[0] - p1[0]) * (-d2[1]) - (p2[1] - p1[1]) * (-d2[0])) / det
    Tp = (p1[0] + s * d1[0], p1[1] + s * d1[1])
    return dict(A=A, B=B, T=Tp, C=C, D=D, P6=P6, P12=P12, Rw=Rw, off=off)

def panel_profile(n=40):
    """the panel's outline as points (for drawings and checks), corners sharp"""
    k = panel_corners(); out = []
    ys = np.linspace(k['A'][0], k['D'][0], 200); out += [(y, zc(y, k['off'])) for y in ys]
    def arc(c, p0, p1, toward):                                                     # the short way round (the side facing the panel)
        a0, a1 = math.atan2(p0[1] - c[1], p0[0] - c[0]), math.atan2(p1[1] - c[1], p1[0] - c[0])
        if abs(a1 - a0) > math.pi: a1 += -2 * math.pi if a1 > a0 else 2 * math.pi
        return [(c[0] + k['Rw'] * math.cos(a), c[1] + k['Rw'] * math.sin(a)) for a in np.linspace(a0, a1, n)]
    out += arc(k['P12'], k['D'], k['C'], -1) + [k['T']] + arc(k['P6'], k['B'], k['A'], 1)
    return out

def panel(sx, recess=False):
    """a side panel (or its recess in the frame): the exact outline (v4.16), its five corners rounded PANEL r, PANEL d deep"""
    k = panel_corners()
    def mid_arc(c, p0, p1):
        u0 = np.array(p0) - c; u1 = np.array(p1) - c; mdir = u0 / np.linalg.norm(u0) + u1 / np.linalg.norm(u1)
        return tuple(np.array(c) + k['Rw'] * mdir / np.linalg.norm(mdir))
    segs = [k['A']] + curve_segs(k['off'], k['A'][0], k['D'][0]) + [('A', mid_arc(k['P12'], k['D'], k['C']), k['C']), ('L', k['T']), ('L', k['B']), ('A', mid_arc(k['P6'], k['B'], k['A']), k['A'])]
    x0, x1 = (CASE_HX - PANEL['d'], CASE_HX + (1.0 if recess else 0.0)) if sx > 0 else (-CASE_HX - (1.0 if recess else 0.0), -CASE_HX + PANEL['d'])
    s = yz_profile(segs, x0, x1)
    corners = [k[q] for q in ('A', 'B', 'T', 'C', 'D')]
    sel = [e for e in s.edges('|X').vals() if min(math.hypot(e.Center().y - q[0], e.Center().z - q[1]) for q in corners) < 0.05]
    try:
        r = s.newObject(sel).fillet(PANEL['r'])
        if r.val().isValid(): s = r
        else: print('panel corners: rounding invalid, left sharp')
    except Exception as ex: print('panel corners not rounded:', ex)
    return s

def frame():
    f = head_solid().cut(bezel_region()).cut(cavity())
    for sx in (-1, 1): f = f.cut(panel(sx, recess=True))
    xe = ARM['x0'] + ARM['t'] - SHOULDER['seat_depth'] - SHOULDER['len']                  # where the shoulder ends, inside the head (v4.11: past the well's floor)
    for sx, sy, yp, zp in pivot_points():
        f = f.cut(cyl_dir((sx * (CASE_HX + 0.5), yp, zp), (-sx, 0, 0), SHOULDER['spot_d'] / 2, CASE_HX + 0.5 - xe))
        f = f.cut(cyl_dir((sx * (xe + 0.01), yp, zp), (-sx, 0, 0), SHOULDER['tap'] / 2, SHOULDER['thread'] + 0.2))
    for x, y in BACK_SCREWS: f = f.cut(zcyl(x, y, BS['tap'], zh(y) - 0.1, zh(y) + BS['tap_depth']))
    for p, n, sx in jewel_axes(): f = f.cut(cyl_dir(tuple(p), tuple(-n), JEWEL['tap'], JEWEL['len'] + 0.5))
    return f

def bezel():
    b = head_solid().intersect(bezel_region())
    b = b.cut(to_wrist(rrect(WIN['hx'], WIN['hv'], WIN['r'], W_CRY0 - 5, W_BZ1 + 5)))
    b = b.cut(to_wrist(rrect(CRY['hx'] + 0.05, CRY['hv'] + 0.05, CRY['r'], W_CRY0 - 1, W_CRY1)))
    b = b.cut(cavity())
    for p, n, sx in jewel_axes():
        b = b.cut(cyl_dir(tuple(p - n * 3), tuple(-n), JEWEL['hole'], 9.0))
        b = b.cut(cyl_dir(tuple(p - n * JEWEL['seat_d']), tuple(n), JEWEL['seat_r'], 3.0))
    return b

def crystal():
    return to_wrist(rrect(CRY['hx'], CRY['hv'], CRY['r'], W_CRY0, W_CRY1))

def back():
    """the arched back: the band between the underside (the wrist's curve) and the head's lower edge (the same curve T_BACK up), BACK_HX a side (v4.12: flush with the head),
    its bottom corners rounded into the upright ends; the well's floor in it"""
    b = case_body().intersect(seam_side(False))                                         # v4.15: the one body below the seam
    b = b.cut(cavity().cut(mov_skin()))                                                 # the well, stopped at the back's skin
    for x, y in BACK_SCREWS:
        b = b.cut(zcyl(x, y, BS['hole'], -10, 20))
        b = b.cut(zcyl(x, y, BS['head_r'], -10, zu(y) + BS['seat']))
    return b


# ---------------------------------------------------------------- the lugs
def bean(k, x0, x1, grow=0.0, lobe_grow=None):
    """a lug's outline (v4.3), extruded x0..x1: lobe R1 round the pivot, lobe R2 round the strap pin, its underside one arc resting under both
    (v4.5), its back the arc round both; grown `grow` all round (v4.11: the wheel wells' clearance), the arcs kept concentric"""
    L = LUG[k]; g = grow; P_, Q_, O, Ro = (L['yp'], L['zp']), (L['yb'], L['zb']), np.array(L['O']), L['Ro']
    U = L['UB']; C = np.array(U['C']); Rb = U['R'] - g
    tp = tuple(C + (np.array(U['tp']) - C) * Rb / U['R']); tq = tuple(C + (np.array(U['tq']) - C) * Rb / U['R'])
    Tp = tuple(O + (np.array(L['Tp']) - O) * (Ro + g) / Ro); Tq = tuple(O + (np.array(L['Tq']) - O) * (Ro + g) / Ro)
    a0 = np.array(tp) - C; a1 = np.array(tq) - C; bm = a0 / np.linalg.norm(a0) + a1 / np.linalg.norm(a1); bmid = tuple(C + Rb * bm / np.linalg.norm(bm))
    up = (np.array(Tp) - O) / np.linalg.norm(np.array(Tp) - O); uq = (np.array(Tq) - O) / np.linalg.norm(np.array(Tq) - O)
    um = (up + uq) / np.linalg.norm(up + uq); mid = tuple(O + (Ro + g) * um)
    segs = [P_, ('L', tp), ('A', bmid, tq), ('L', Q_), ('L', Tq), ('A', mid, Tp)]
    gl = g if lobe_grow is None else lobe_grow
    return yz_profile(segs, x0, x1).union(xcyl(P_[0], P_[1], R1 + gl, x0, x1)).union(xcyl(Q_[0], Q_[1], R2 + gl, x0, x1))

def bean_poly(k, grow=0.0, deg=0.0, n=48, lobe_grow=None):
    """the same outline as polygons in y-z (the main body, the pivot's lobe, the pin's lobe), swung `deg` down about the pivot"""
    L = LUG[k]; g = grow; P_, Q_, O, Ro = np.array([L['yp'], L['zp']]), np.array([L['yb'], L['zb']]), np.array(L['O']), L['Ro']
    U = L['UB']; C = np.array(U['C']); Rb = U['R'] - g
    def arcp(c, r, p0, p1):
        b0, b1 = math.atan2(p0[1] - c[1], p0[0] - c[0]), math.atan2(p1[1] - c[1], p1[0] - c[0])
        if abs(b1 - b0) > math.pi: b1 += -2 * math.pi if b1 > b0 else 2 * math.pi
        return [c + r * np.array([math.cos(t), math.sin(t)]) for t in np.linspace(b0, b1, n)]
    tp = C + (np.array(U['tp']) - C) * Rb / U['R']; tq = C + (np.array(U['tq']) - C) * Rb / U['R']
    Tp = O + (np.array(L['Tp']) - O) * (Ro + g) / Ro; Tq = O + (np.array(L['Tq']) - O) * (Ro + g) / Ro
    main = np.array([P_] + arcp(C, Rb, tp, tq) + [Q_, Tq] + arcp(O, Ro + g, Tq, Tp) + [Tp])
    circ = lambda c, r: np.array([c + r * np.array([math.cos(t), math.sin(t)]) for t in np.linspace(0, 2 * math.pi, 2 * n)])
    a = math.radians(deg) * (1 if k == 6 else -1); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    gl = g if lobe_grow is None else lobe_grow
    return [(q - P_) @ R.T + P_ for q in (main, circ(P_, R1 + gl), circ(Q_, R2 + gl))]

def case_outline_2d():
    """the case's side outline (y, z): the underside, the R_END bottom corners, the upright ends, the R_TOP top corners, the top and the slope"""
    def arcs_(c, r, a0, a1, n=30): return [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.linspace(a0, a1, n)]
    def bc(ye, sy):
        (cy0, cz0), R = next((c, r) for c, r, lo, hi in arcs(0.0) if lo <= ye <= hi)
        yc = ye - sy * R_END; zc_ = cz0 + math.sqrt((R + R_END) ** 2 - (yc - cy0) ** 2)
        return (yc, zc_), (cy0 + R * (yc - cy0) / (R + R_END), cz0 + R * (zc_ - cz0) / (R + R_END))
    def tc(ye, sy):
        a = math.radians(THETA) if sy > 0 else -math.radians(BETA12); zt = top_z if sy > 0 else slope12_z
        cy = ye + sy * R_TOP; cz = zt(cy) - R_TOP / math.cos(a); n_ = (-math.sin(a), math.cos(a))
        return (cy, cz), (cy + R_TOP * n_[0], cz + R_TOP * n_[1])
    (c6, t6), (c12, t12) = bc(Y6, -1), bc(Y12, 1); (k6, s6), (k12, s12) = tc(Y6, 1), tc(Y12, -1)
    out = [(y, zu(y)) for y in np.linspace(t6[0], t12[0], 300)]
    out += arcs_(c12, R_END, math.atan2(t12[1] - c12[1], t12[0] - c12[0]), 0.0)
    out += [(Y12, k12[1])] + arcs_(k12, R_TOP, 0.0, math.atan2(s12[1] - k12[1], s12[0] - k12[0]))
    a6 = math.atan2(t6[1] - c6[1], t6[0] - c6[0]); a6 = a6 + 2 * math.pi if a6 < 0 else a6
    out += [(Y_PK, Z_PK)] + arcs_(k6, R_TOP, math.atan2(s6[1] - k6[1], s6[0] - k6[0]), math.pi) + [(Y6, c6[1])] + arcs_(c6, R_END, math.pi, a6)
    return np.array(out)

def case_outline_nose_2d():
    """the case's side outline through its middle (v4.15: with the nose)"""
    def arcs_(c, r, a0, a1, n=30): return [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.linspace(a0, a1, n)]
    old = case_outline_2d(); bc, bf, bu = nose_bottom_round(); tc, tt, tf = nose_top_round()
    kp = next(i for i, q in enumerate(old) if abs(q[0] - Y_PK) < 1e-6 and abs(q[1] - Z_PK) < 1e-6)
    out = [(y, zu(y)) for y in np.linspace(bu[0], old[0][0], 40)] + [tuple(q) for q in old[1:kp + 1]] + [tt]
    b0, b1 = math.atan2(tt[1] - tc[1], tt[0] - tc[0]), math.atan2(tf[1] - tc[1], tf[0] - tc[0])
    if b1 < b0: b1 += 2 * math.pi                                                       # the short way round (counter-clockwise, top to front)
    out += arcs_(tc, R_TOP, b0, b1) + [tf, bf]
    a0, a1 = math.atan2(bf[1] - bc[1], bf[0] - bc[0]), math.atan2(bu[1] - bc[1], bu[0] - bc[0])
    if a1 < a0: a1 += 2 * math.pi
    return np.array(out + arcs_(bc, R_END, a0, a1))

def _circ_x(c1, r1, c2, r2, near):
    """where two circles cross, the crossing nearer `near`"""
    d = math.hypot(c2[0] - c1[0], c2[1] - c1[1]); a = (r1 * r1 - r2 * r2 + d * d) / (2 * d); h = math.sqrt(max(r1 * r1 - a * a, 0.0))
    mx, mz = c1[0] + a * (c2[0] - c1[0]) / d, c1[1] + a * (c2[1] - c1[1]) / d; ux, uz = -(c2[1] - c1[1]) / d, (c2[0] - c1[0]) / d
    return min(((mx + h * ux, mz + h * uz), (mx - h * ux, mz - h * uz)), key=lambda q: math.hypot(q[0] - near[0], q[1] - near[1]))

def _swung(k, q, deg):
    L = LUG[k]; a = math.radians(deg) * (1 if k == 6 else -1); dy, dz = q[0] - L['yp'], q[1] - L['zp']
    return (L['yp'] + dy * math.cos(a) - dz * math.sin(a), L['zp'] + dy * math.sin(a) + dz * math.cos(a))

def rim_rounds(k):
    """v4.16: the wells' rim corners rounded exactly (they were traced from a grid): each a circle tangent to the case's curve and the well's
    curve there, and the corner outside it, between its radii to the two tangent points. Low: the case's underside against the lug's underside at
    its inward stop (R WELL_RIM_R). High, at 12: the 12 end against the lug's back at rest (R WELL_RIM_TOP). (The 6's high corner is on the nose's
    angled face now, not an end face, so it has none.)"""
    L = LUG[k]; out = []
    # low: the case's underside arc (the case outside it) and the swung lug's underside arc (the case inside it)
    (Cc, Rc) = (C6_CASE, R6_CASE) if k == 6 else (C12_CASE, R12_CASE)
    Cu = _swung(k, L['UB']['C'], lug_stop(k)); Ru = R_UNDER; r = WELL_RIM_R[k]
    J = _circ_x(Cc, Rc, Cu, Ru, (L['yp'] + (3.0 if k == 6 else -3.0), L['zp'] - 5.0))
    c = _circ_x(Cc, Rc + r, Cu, Ru - r, J)
    n1 = ((c[0] - Cc[0]) / (Rc + r), (c[1] - Cc[1]) / (Rc + r)); t1 = (Cc[0] + n1[0] * Rc, Cc[1] + n1[1] * Rc)            # n1: into the case at t1
    n2 = ((Cu[0] - c[0]) / (Ru - r), (Cu[1] - c[1]) / (Ru - r)); t2 = (Cu[0] - n2[0] * Ru, Cu[1] - n2[1] * Ru)            # n2: into the case at t2
    nm = (n1[0] + n2[0], n1[1] + n2[1]); nn = math.hypot(*nm); nm = (nm[0] / nn, nm[1] / nn)
    out.append(([c, t1, (t1[0] - 3 * n1[0], t1[1] - 3 * n1[1]), (J[0] - 3 * nm[0], J[1] - 3 * nm[1]), (t2[0] - 3 * n2[0], t2[1] - 3 * n2[1]), t2], c, r))
    if k == 12:                                                                     # high: the 12 end (the case below y Y12) and the back at rest (the case outside it)
        Cb, Rb = L['O'], L['Ro']; r = WELL_RIM_TOP
        zj = Cb[1] + math.sqrt(max(Rb * Rb - (Y12 - Cb[0]) ** 2, 0.0)); J = (Y12, zj)
        cz = Cb[1] + math.sqrt((Rb + r) ** 2 - (Y12 - r - Cb[0]) ** 2); c = (Y12 - r, cz)
        n1 = (-1.0, 0.0); t1 = (Y12, cz)
        n2 = ((c[0] - Cb[0]) / (Rb + r), (c[1] - Cb[1]) / (Rb + r)); t2 = (Cb[0] + n2[0] * Rb, Cb[1] + n2[1] * Rb)
        nm = (n1[0] + n2[0], n1[1] + n2[1]); nn = math.hypot(*nm); nm = (nm[0] / nn, nm[1] / nn)
        out.append(([c, t1, (t1[0] - 3 * n1[0], t1[1] - 3 * n1[1]), (J[0] - 3 * nm[0], J[1] - 3 * nm[1]), (t2[0] - 3 * n2[0], t2[1] - 3 * n2[1]), t2], c, r))
    return out

_WELL2D = {}
def well_2d(k, H=0.03):
    """the well in the side view, on a grid: (ys, zs, the case, the swept well inside it, the rim's rounding slivers)"""
    if k in _WELL2D: return _WELL2D[k]
    from matplotlib.path import Path
    from scipy import ndimage
    L = LUG[k]; A = lug_stop(k); Rr = math.hypot(L['yp'] - L['yb'], L['zp'] - L['zb']) + R2 + WELL_CLR + 4.0
    ys = np.arange(max(L['yp'] - Rr, Y6 - 1.0), min(L['yp'] + Rr, Y12 + 1.0), H); zs = np.arange(-4.0, Z_PK + 1.0, H)
    GY, GZ = np.meshgrid(ys, zs); pts = np.c_[GY.ravel(), GZ.ravel()]
    msk = lambda poly: Path(poly).contains_points(pts).reshape(GY.shape)
    CASE = msk(case_outline_2d()); W = np.zeros_like(CASE)
    for d in np.arange(0.0, A + 1e-9, 1.0):
        for poly in bean_poly(k, 0.0, d, lobe_grow=WELL_LOBE_CLR): W |= msk(poly)
    W &= CASE; M = CASE & ~W; near = ndimage.distance_transform_edt(~W) <= 3.0 / H
    SL = np.zeros_like(CASE)
    for r_mm, below in ((WELL_RIM_R[k], True), (WELL_RIM_TOP, False)):                               # the rim's corners: R 1.5 / 1.25 low, R 0.5 high
        r = r_mm / H; er = ndimage.distance_transform_edt(M) > r; op = ndimage.distance_transform_edt(~er) <= r   # an opening by a disc
        cut = M & ~op & near; lab, nl = ndimage.label(cut)
        for i in range(1, nl + 1):
            part = lab == i; zc_ = GZ[part].mean()
            if (zc_ < L['zp']) == below: SL |= part
    _WELL2D[k] = (ys, zs, CASE, W, SL); return _WELL2D[k]

def well_solid(k, sx):
    """a wheel well (v4.11): the lug's sweep (grown WELL_CLR) from rest down to its inward stop, from the well's floor out through the side, its rim
    corners rounded WELL_RIM_R (the side profile)"""
    import contourpy
    from scipy import ndimage
    A = lug_stop(k); n = int(math.ceil(A / 2.0)) + 1
    x0, x1 = (X_WELL, CASE_HX + 2.0) if sx > 0 else (-(CASE_HX + 2.0), -X_WELL)
    base = bean(k, x0, x1, grow=0.0, lobe_grow=WELL_LOBE_CLR)   # the stop walls exactly the lug's outline at rest and at vertical
    sh = [turn_lug(base, k, a).val() for a in np.linspace(0.0, A, n)]
    s = sh[0].fuse(*sh[1:]).clean()
    for poly, c, r in rim_rounds(k):                                                # the rim's corners, exact (v4.16)
        s = s.fuse(yz_prism(poly, x0, x1).cut(xcyl(c[0], c[1], r, x0 - 1, x1 + 1)).val())
    return cq.Workplane('XY').add(s.clean())

_WELLS = None
def wells():
    global _WELLS
    if _WELLS is None:
        ws = [well_solid(k, sx).val() for k in (6, 12) for sx in (-1, 1)]
        _WELLS = cq.Workplane('XY').add(ws[0].fuse(*ws[1:]).clean())
    return _WELLS

def fit_panels():
    """v4.11: the side panels stop 0.8 short of the wells, over their whole height"""
    from scipy import ndimage
    def seam(y):
        v = (y - Y_O + W_CRY0 * S_) / C_; return Z_O + v * S_ + W_CRY0 * C_
    for k in (6, 12):
        ys, zs, CASE, W, SL = well_2d(k); H = ys[1] - ys[0]
        Wd = ndimage.distance_transform_edt(~(W | SL)) <= 0.8 / H
        GY, GZ = np.meshgrid(ys, zs)
        band = (GZ >= np.vectorize(zh)(GY) + PANEL['m']) & (GZ <= np.vectorize(seam)(GY) - PANEL['m'])
        hit = Wd & band
        if hit.any():
            if k == 6: PANEL['y0'] = max(PANEL['y0'], float(GY[hit].max()))
            else: PANEL['y1'] = min(PANEL['y1'], float(GY[hit].min()))

def arm(k, sx):
    """a bean (v4.3; Adam's P8, P9 made exact): flat, outside the flank, on its shoulder screw; the strap pin through its small lobe"""
    L = LUG[k]
    x0, x1 = ARM['x0'], ARM['x0'] + ARM['t']
    a = bean(k, x0, x1)
    a = try_fillet(a, '>X', 0.4)                                                        # the outline (v4.17: before the seats, whose rims stay sharp;
    a = a.cut(xcyl(L['yp'], L['zp'], SHOULDER['bore'] / 2, 0, BIG))                     # the 0.4 round left the 0.5 pin seat 0.1 of wall)
    a = a.cut(xcyl(L['yp'], L['zp'], SHOULDER['seat_d'] / 2, x1 - SHOULDER['seat_depth'], BIG))
    a = a.cut(xcyl(L['yb'], L['zb'], PIN['hole_r'], 0, BIG))
    a = a.cut(xcyl(L['yb'], L['zb'], PIN['seat_r'], x1 - PIN['head_h'], BIG))
    return a if sx > 0 else a.mirror('YZ')

def pin(k):
    L = LUG[k]; L2 = PIN['length'] / 2
    p = xcyl(L['yb'], L['zb'], PIN['tube_r'], -L2 + PIN['head_h'], L2 - PIN['head_h'])
    return p.union(xcyl(L['yb'], L['zb'], PIN['head_r'], L2 - PIN['head_h'], L2)).union(xcyl(L['yb'], L['zb'], PIN['head_r'], -L2, -L2 + PIN['head_h']))

def screws():
    s = None
    for sx, sy, yp, zp in pivot_points():
        xo = sx * (ARM['x0'] + ARM['t'] - SHOULDER['seat_depth'])
        part = cyl_dir((xo, yp, zp), (sx, 0, 0), SHOULDER['head_d'] / 2, SHOULDER['head_h']).union(
            cyl_dir((xo, yp, zp), (-sx, 0, 0), SHOULDER['d'] / 2, SHOULDER['len'])).union(
            cyl_dir((xo - sx * SHOULDER['len'], yp, zp), (-sx, 0, 0), 0.8, SHOULDER['thread']))
        s = part if s is None else s.union(part)
    for x, y in BACK_SCREWS:
        z0 = zu(y) + BS['seat']
        s = s.union(zcyl(x, y, BS['head_r'] - 0.05, z0 - 1.0, z0).union(zcyl(x, y, 0.8, z0, zh(y) + BS['tap_depth'] - 0.2)))
    return s

def back_screw_taps():
    s = None
    for x, y in BACK_SCREWS:
        c = zcyl(x, y, BS['tap'], zu(y), zh(y) + BS['tap_depth']); s = c if s is None else s.union(c)
    return s

def jewels(sx_want):
    s = None
    for p, n, sx in jewel_axes():
        if sx != sx_want: continue
        b = p - n * JEWEL['seat_d']
        head = cyl_dir(tuple(b), tuple(n), JEWEL['head_r'], JEWEL['head_h'])
        dome = cq.Workplane('XY').add(cq.Solid.makeSphere(JEWEL['head_r'] * 0.7, V(*[float(c) for c in b + n * JEWEL['head_h']]))).intersect(cyl_dir(tuple(b), tuple(n), JEWEL['head_r'], 3.0))
        part = head.union(dome).union(cyl_dir(tuple(b), tuple(-n), 0.8, 7.0))
        s = part if s is None else s.union(part)
    return s


# ---------------------------------------------------------------- build and check
def turn_lug(shape, k, deg):
    """swing a lug about its pivot line; +deg swings it down toward the wrist"""
    L = LUG[k]; sy = 1 if k == 12 else -1
    return shape.rotate((0, L['yp'], L['zp']), (1, L['yp'], L['zp']), -sy * deg)

def main():
    os.makedirs(STL_DIR, exist_ok=True); os.makedirs(STEP_DIR, exist_ok=True)
    for f in os.listdir(STL_DIR):
        if f.endswith('.stl'): os.remove(os.path.join(STL_DIR, f))
    P = {}
    WL = wells()
    P['back'] = back().cut(WL); P['frame'] = frame().cut(WL); BZ0 = bezel(); P['bezel'] = BZ0.cut(WL); P['crystal'] = crystal(); P['envelope'] = envelope_solid()
    pn = panel(1).union(panel(-1)); P['panels'] = pn.cut(WL); panel_cut = round(vol(pn) - vol(P['panels']), 4)
    for k in (12, 6):
        P[f'arm{k}r'] = arm(k, 1); P[f'arm{k}l'] = arm(k, -1); P[f'pin{k}'] = pin(k)
    P['screws'] = screws(); P['jewels_red'] = jewels(-1); P['jewels_blue'] = jewels(1)
    for k, w in P.items():
        fine = k in ('back', 'frame', 'bezel')
        cq.exporters.export(w, os.path.join(STL_DIR, k + '.stl'), tolerance=0.01 if fine else 0.02, angularTolerance=0.05 if fine else 0.1)
        cq.exporters.export(w, os.path.join(STEP_DIR, SLUG + '-' + k + '.step'))
        print(k, round(vol(w), 1), flush=True)
    case = P['back'].union(P['frame']).union(P['bezel'])
    rep = {'volumes': {k: round(vol(w), 2) for k, w in P.items()}}
    def round_starts():                                                                 # where each end's bottom round leaves the underside (y)
        ye = Y12; (cy, cz), R = next((c, r) for c, r, lo, hi in arcs(0.0) if lo <= ye <= hi)
        yc = ye - R_END; zc_ = cz + math.sqrt((R + R_END) ** 2 - (yc - cy) ** 2)
        return nose_bottom_round()[2][0], cy + R * (yc - cy) / (R + R_END)
    r6, r12 = round_starts()
    rep['back_screw_seats_on_the_flat (v4.17: mm clear of the end rounds; 6, 12)'] = [round(min(y - BS['head_r'] - r6 for x, y in BACK_SCREWS if y < 0), 2),
                                                                                      round(min(r12 - y - BS['head_r'] for x, y in BACK_SCREWS if y > 0), 2)]
    rep['wells_into_the_bezel_mm3 (v4.17: its seam crosses the wells\' tops; 12 cap and 6 alike)'] = round(vol(BZ0) - vol(P['bezel']), 4)
    I = lambda a, b: round(vol(P[a].intersect(P[b])), 4)
    rep['envelope_vs_case (the room is empty)'] = {k: I('envelope', k) for k in ('back', 'frame', 'bezel', 'crystal', 'panels')}
    rep['parts_overlap'] = {f'{a}-{b}': I(a, b) for a, b in (('back', 'frame'), ('frame', 'bezel'), ('back', 'bezel'), ('bezel', 'crystal'), ('frame', 'panels'), ('back', 'panels'), ('bezel', 'panels'))}
    rep['panels_outside_the_case_mm3 (v4.14)'] = round(vol(P['panels'].cut(head_solid().union(back()))), 4)
    rep['arms_at_rest_vs_case'] = {k: round(vol(P[k].intersect(case)), 4) for k in ('arm12r', 'arm12l', 'arm6r', 'arm6l')}
    rep['screws_vs'] = {k: I('screws', k) for k in ('envelope', 'crystal')}
    rep['screws_in (thread, expect some)'] = {k: I('screws', k) for k in ('frame', 'back')}
    J = P['jewels_red'].union(P['jewels_blue'])
    rep['jewels_in_frame (thread, expect some)'] = round(vol(J.intersect(P['frame'])), 4)
    rep['jewels_vs'] = {'envelope': round(vol(J.intersect(P['envelope'])), 4), 'crystal': round(vol(J.intersect(P['crystal'])), 4)}
    fat = None                                                                          # the shoulder screws' taps, 0.6 fatter: walls under 0.6 show
    for sx, sy, yp, zp in pivot_points():
        xe = ARM['x0'] + ARM['t'] - SHOULDER['seat_depth'] - SHOULDER['len']
        c = cyl_dir((sx * (CASE_HX + 0.5), yp, zp), (-sx, 0, 0), SHOULDER['tap'] / 2 + 0.6, CASE_HX + 0.5 - xe + SHOULDER['thread'] + 0.2)
        fat = c if fat is None else fat.union(c)
    rep['walls_under_0.6_round_the_shoulder_screws (jewels, back screws, the well)'] = {'jewels': round(vol(fat.intersect(J)), 4),
        'back_screws': round(vol(fat.intersect(back_screw_taps())), 4),
        'well': round(vol(fat.intersect(cavity())), 4)}
    for k in (12, 6):
        L = LUG[k]
        lug = P[f'arm{k}r'].union(P[f'arm{k}l']).union(P[f'pin{k}']).union(xcyl(L['yb'], L['zb'], LOOP_R, -STRAP_END_W / 2, STRAP_END_W / 2))
        hit = lambda a: vol(turn_lug(lug, k, a).intersect(case)) > 1e-3
        free = {}
        for sgn, name in ((1, 'down'), (-1, 'up')):
            a = 0.0
            while a < 90 and not hit(sgn * (a + 2.5)): a += 2.5
            lo, hi = a, a + 2.5
            for _ in range(5):
                mid = (lo + hi) / 2
                if hit(sgn * mid): hi = mid
                else: lo = mid
            free[name] = round(lo, 1) if a < 90 else '90+'
            if a < 90:
                bb = turn_lug(lug, k, sgn * hi).intersect(case).val().BoundingBox()
                free[name + '_first_touch'] = [round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)]
        rep[f'lug{k}_free_swing_deg (pin and strap loop with it)'] = free
        rep[f'strap_loop{k}_vs_case_at_rest'] = round(vol(xcyl(L['yb'], L['zb'], LOOP_R, -STRAP_END_W / 2, STRAP_END_W / 2).intersect(case)), 4)
    env = {}
    for D in ENV_D:
        e = envelope(D); env['%.1f' % D] = {'height': round(e[0], 2), 'centre_v': round(e[1], 2)} if e else None
    rep['movement_envelope (diameter: tallest, dial to back incl. hands; its centre along the dial from the crystal centre, + toward 12)'] = env
    rep['envelope_volume_mm3'] = round(vol(P['envelope']), 1)
    allb = [P[k].val().BoundingBox() for k in P if k != 'envelope']
    rep['lug_to_lug'] = round(max(b.ymax for b in allb) - min(b.ymin for b in allb), 2)
    rep['head_length'] = round(Y12 - min(q[0] for q in case_outline_nose_2d()), 2)
    rep['nose (v4.15)'] = {'front_y_at_the_top_round': round(min(q[0] for q in case_outline_nose_2d()), 2), 'front_half_width (from above, at the top)': NOSE_HW,
        'corners_meet_the_sides_at_y': NOSE_SIDE_Y, 'front_leans_deg': round(math.degrees(math.atan((NOSE_F1[0] - NOSE_F0[0]) / (NOSE_F0[1] - NOSE_F1[1]))), 1),
        'glass_moved_toward_6': GLASS_SHIFT, 'movement_room_corner_R': WELL['r']}
    rep['width_over_arms'] = round(P['arm12r'].val().BoundingBox().xmax * 2, 2)
    rep['heights'] = {'peak': Z_PK, 'top_at_6_end': round(Z_TOP6, 2), 'top_at_12_end': round(Z_TOP12, 2), 'underside_apex (v4.7: P14)': CASE_PEAK, 'top_corners_R': R_TOP, 'underside_at_ends': [round(zu(Y6), 2), round(zu(Y12), 2)]}
    bands = {}
    for k, ye, zt in ((6, Y6, Z_TOP6), (12, Y12, Z_TOP12)):
        bb = P[f'arm{k}r'].intersect(box(-BIG, BIG, ye - 0.01, ye + 0.01, -BIG, BIG)).val().BoundingBox()
        bands[k] = round(zt - bb.zmax, 2)
    rep['band_over_lugs_at_end_faces (case top - lug top)'] = bands
    bb = P['arm6r'].intersect(box(-BIG, BIG, Y6_DROP - 0.01, Y6_DROP + 0.01, -BIG, BIG)).val().BoundingBox()
    rep['band_over_lug6_at_the_old_end (v4.6: y %.2f, before the extension)' % Y6_DROP] = round(top_z(Y6_DROP) - bb.zmax, 2)
    ext = [min(P['arm6r'].val().BoundingBox().ymin, P['pin6'].val().BoundingBox().ymin), max(P['arm12r'].val().BoundingBox().ymax, P['pin12'].val().BoundingBox().ymax)]
    rep['lug_tips_inside_the_wrist (6, 12: mm inside its widest point)'] = [round(ext[0] - W_EDGE6, 2), round(W_EDGE12 - ext[1], 2)]
    rep['lug_lengths_overall (v4.5: 6, 12; centres, lobes)'] = {k: {'overall': round(math.hypot(LUG[k]['yp'] - LUG[k]['yb'], LUG[k]['zp'] - LUG[k]['zb']) + R1 + R2, 2),
        'centres': round(math.hypot(LUG[k]['yp'] - LUG[k]['yb'], LUG[k]['zp'] - LUG[k]['zb']), 2), 'lobes': [R1, R2], 'underside_R': LUG[k]['UB']['R']} for k in (6, 12)}
    rep['lug_size_yz (6, 12: along y, along z, at rest)'] = {k: [round(P[f'arm{k}r'].val().BoundingBox().ylen, 2), round(P[f'arm{k}r'].val().BoundingBox().zlen, 2)] for k in (6, 12)}
    rep['wrist_M-L (design wrist, 7.5 in)'] = round(W_EDGE12 - W_EDGE6, 2)
    rep['lug_outer_arcs'] = {k: round(LUG[k]['Ro'], 2) for k in (6, 12)}
    ys_w = np.linspace(W_EDGE6 + 1e-3, W_EDGE12 - 1e-3, 400)                            # the design wrist as a solid (chords: a hair inside its curve)
    wrist_s = yz_prism([(y, zw(y)) for y in ys_w] + [(W_EDGE12, -30), (W_EDGE6, -30)], -BIG, BIG)
    rep['lugs_into_the_design_wrist_at_rest (mm3; ~0: the pin lobes rest on it)'] = {k: round(vol(P[f'arm{k}r'].intersect(wrist_s)), 4) for k in (6, 12)}
    rep['case_into_the_design_wrist (mm3)'] = round(vol(case.intersect(wrist_s)), 4)
    rep['case_6_end_off_the_design_wrist (v4.4, P11)'] = round(zu(Y6) - zw(Y6), 2)
    ys_c = np.linspace(Y6 + 0.6, Y12 - 0.6, 300); g = np.array([zu(y) - zw(y) for y in ys_c]); i = int(np.argmin(g))
    rep['case_on_the_design_wrist (v4.7: seated straight down: where it touches, air under the wrist peak)'] = {'touches_at_y': round(float(ys_c[i]), 2),
        'air_under_the_wrist_peak': round(float(zu(W_PEAK[0]) - zw(W_PEAK[0]) - g[i]), 2), 'min_gap_as_built': round(float(g[i]), 2)}
    rep['lug_underside_arcs (v4.5)'] = {k: round(LUG[k]['UB']['R'], 2) for k in (6, 12)}
    rep['wheel_wells (v4.11)'] = {'arm_thickness': ARM['t'], 'floor_x': round(X_WELL, 2), 'clearance (floor; lobes)': [WELL_CLR, WELL_LOBE_CLR], 'rim_R (low, by lug; high)': [WELL_RIM_R, WELL_RIM_TOP],
        'designed_inward_stop_deg (the holes\' line vertical)': {k: round(lug_stop(k), 2) for k in (6, 12)},
        'wells_vs_movement_room_mm3': round(vol(WL.intersect(cavity())), 4), 'panels_cut_by_wells_mm3': panel_cut,
        'panels_y': [round(min(q[0] for q in panel_profile()), 2), round(max(q[0] for q in panel_profile()), 2)], 'strap_between_arms': round(STRAP_END_W, 2)}
    from scipy import ndimage
    wall = {}
    for k in (6, 12):                                                                   # the wall left to the movement's room, in the side view at the well's floor
        ys, zs, CASE, Wm, SLm = well_2d(k); H = ys[1] - ys[0]; GY, GZ = np.meshgrid(ys, zs)
        d = WELL; xr = d['hx'] - d['r']; vcut = d['r'] - math.sqrt(max(d['r'] ** 2 - max(X_WELL - xr, 0) ** 2, 0)) if X_WELL > xr else 0
        Vv = (GY - Y_O) * C_ + (GZ - Z_O) * S_; Ww = -(GY - Y_O) * S_ + (GZ - Z_O) * C_
        CAV = (np.abs(Vv) <= d['hv'] - vcut) & (Ww <= W_CRY0 + 3) & (GZ >= np.vectorize(zu)(GY) + BACK_WALL)
        dw = ndimage.distance_transform_edt(~(Wm | SLm)) * H; best = 99.0                   # 3D: across the room's rounded corner too
        base = (Ww <= W_CRY0 + 3) & (GZ >= np.vectorize(zu)(GY) + BACK_WALL)
        for x in np.linspace(d['hx'] - d['r'], min(d['hx'], X_WELL), 14):
            vc = d['r'] - math.sqrt(max(d['r'] ** 2 - max(x - xr, 0) ** 2, 0)); cav = base & (np.abs(Vv) <= d['hv'] - vc)
            if cav.any(): best = min(best, float(math.hypot(max(X_WELL - x, 0), dw[cav].min())))
        wall[k] = round(best, 2)
    rep['wheel_wells (v4.11)']['wall_to_movement_room (side view, at the floor)'] = wall
    rep['movement'] = 'none chosen (the GFL-2826 was too tall); the envelope above is what the case takes'
    json.dump(rep, open(os.path.join(STEP_DIR, SLUG + '-checks.json'), 'w'), indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k != 'volumes'}, indent=1))


if __name__ == '__main__':
    main()
