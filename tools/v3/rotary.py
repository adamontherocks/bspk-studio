# v3.3's case and back on the Air's 4th axis: each in one chucking, no flip (Adam, 2026-11-28: "oh i sure as hell wanna see it"; then
# "Yes, the back").
#
# The hinge line (z PIVOT_Z, the pill's equator) is the rotary's axis for both parts. Both start as the same blank (60 x 82 of 3/4" delrin,
# its middle on the hinge line) with the same 1/2"-square handles at the 6 (in the 4-jaw chuck) and the 12 (on the tailstock's centre), so
# both chuck the same way and the back's tap holes sit on the same line as the case's sockets.
#   The case: locked at 90 and 270 the mill drills the hinge sockets into the blank's flat sides; locked at 180 and 0 it cuts the insides;
#   turning, a rotation relief cuts the whole pill, above and below the equator in one pass, so there's no seam. Necked to Ø3 at its ends.
#   The back: every face looks up or down, so it needs no turning pass: locked at 0 the sleeve and the cup's inside, at 90 and 270 the
#   tap holes through the bosses, at 180 the cup's outside. Necked to Ø4 at the sleeve's ends, which the case hides.
#
# Writes: the setups' meshes (sim/projects/assets/v3-3-rotary/), two sim projects (v3-3-rotary, v3-3-rotary-back), the reach of each part
# (machine.py's heightmaps; for the relief, wrapped round the axis) and an angle-by-angle sheet for each (exports/v3-3/v3-3-rotary*).
#   V3_VARIANT=3.3 .venv/bin/python tools/v3/rotary.py
import json, math, os, sys, time
os.environ.setdefault('V3_VARIANT', '3.3')
import numpy as np
import cadquery as cq
from params import *
import machine as MC

assert V33, 'the rotary setups are drawn for v3.3 (V3_VARIANT=3.3)'
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
VER = 2                                         # these setups' meshes (the case's and back's own come from v3-3.json, at its VER)
PROJ = os.path.join(ROOT, 'sim', 'projects'); ASSETS = os.path.join(PROJ, 'assets', 'v3-3-rotary'); OUT = os.path.join(ROOT, 'exports', SLUG)

ZA = PIVOT_Z                                    # the rotary's axis: x 0, z 3.19 (the hinge line; the pill's round is centred on it)
STOCK_T = 19.05                                 # 3/4" delrin, its middle on the axis
BLANK_W = 60.0                                  # across the hinges (the case is 55.4, the back 53.4)
HANDLE = 12.7                                   # 1/2" square (Makera doesn't publish the K02-50's grip range; 1/2" is well inside it)
G_CHUCK, G_TAIL = 15.0, 12.0                    # the case's ends to the jaws' faces / to the handle's end: room for the spindle there
BLANK_L = 82.0
NECK_L = 3.0                                    # the handles' square ends this far past the case's ends (both parts: one handle shape)
ENV_D, ENV_L = 92.0, 200.0                      # the Air's 4th axis: Ø92 x 200 work envelope (Makera)
CHUCK_D, CHUCK_L, JAW_W, JAW_OUT = 50.0, 25.0, 8.0, 21.0   # K02-50: a Ø50 body (from its name); jaws drawn plain
BALL = 3.175
TAP_D = 1.25                                    # M1.6's tap drill


def ycyl(r, y0, y1): return cq.Solid.makeCylinder(r, y1 - y0, cq.Vector(0, y0, ZA), cq.Vector(0, 1, 0))
def ycone(r0, r1, y0, y1): return cq.Solid.makeCone(r0, r1, y1 - y0, cq.Vector(0, y0, ZA), cq.Vector(0, 1, 0))
def boxc(x0, x1, y0, y1, z0, z1): return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)).val()


def slice_mesh(P, axis, val):
    d = P[..., axis] - val; cross = (d.max(1) > 0) & (d.min(1) < 0); segs = []
    for tri, dd in zip(P[cross], d[cross]):
        pts = [tri[i] + dd[i] / (dd[i] - dd[(i + 1) % 3]) * (tri[(i + 1) % 3] - tri[i]) for i in range(3) if (dd[i] > 0) != (dd[(i + 1) % 3] > 0)]
        if len(pts) == 2: segs.append(pts)
    return np.array(segs)


def rotary_reach(M, h=0.05, R0=25.0, tol=0.03, off=0.1):
    """which triangles a rotation relief reaches: the cutter always points at the axis, so it cuts the outermost skin along each ray out from
    the axis. machine.py's heightmap, wrapped: rays (y, angle) -> the largest radius there; a triangle is reached when it faces out (or square
    to the ray, the ball's flank) and nothing lies further out on its ray."""
    P = M['P']; y = P[..., 1]; th = np.arctan2(P[..., 0], P[..., 2] - ZA); r = np.hypot(P[..., 0], P[..., 2] - ZA)
    wrap = (th.max(1) - th.min(1)) > math.pi; th[wrap] = np.where(th[wrap] < 0, th[wrap] + 2 * math.pi, th[wrap])
    U = np.ascontiguousarray(np.concatenate([y, y, y])); V = np.ascontiguousarray(np.concatenate([th, th + 2 * math.pi, th - 2 * math.pi]) * R0)
    H = np.ascontiguousarray(np.concatenate([r, r, r]))
    u0, v0 = y.min() - 1, (-math.pi - 0.3) * R0; nu = int((y.max() + 1 - u0) / h) + 1; nv = int(((math.pi + 0.3) * R0 - v0) / h) + 1
    Z = MC._raster(U, V, H, u0, v0, h, nu, nv)
    c, n = M['c'], M['n']; q = c + off * n
    qx, qz = q[:, 0], q[:, 2] - ZA; qr = np.hypot(qx, qz); rh = np.stack([qx / qr, np.zeros_like(qr), qz / qr], 1)
    i = np.clip(((q[:, 1] - u0) / h).astype(int), 0, nu - 1); j = np.clip(((np.arctan2(qx, qz) * R0 - v0) / h).astype(int), 0, nv - 1)
    face = np.einsum('ij,ij->i', n, rh)
    return (face > -0.1) & (qr >= Z[i, j] - tol), face


def holes_mask(c, r, x0, x1):
    """the triangles of the four hinge holes (along x, at y +-PIVOT_Y on the axis)"""
    d = np.minimum(np.hypot(c[:, 1] - PIVOT_Y, c[:, 2] - ZA), np.hypot(c[:, 1] + PIVOT_Y, c[:, 2] - ZA))
    return (d < r + 0.06) & (np.abs(c[:, 0]) > x0) & (np.abs(c[:, 0]) < x1)


# ---------------------------------------------------------------- the two parts
def case_steps(room):
    return [
        'Prep, on the flat bed: cut a %.0f x %.0f blank from 3/4" delrin; mill each end to a 1/2" square handle centred on the hinge line '
        '(the blank\'s middle: z %.2f, the pill\'s equator); centre-punch the 12\'s end for the tailstock' % (BLANK_W, BLANK_L, ZA),
        'Chuck the 6\'s handle (%.0f in the jaws), the tailstock into the 12\'s: the hinge line is now the rotary\'s axis. Nothing is unclamped '
        'until the snip' % room['grip'],
        'Locked at 90° and 270°: the four hinge sockets into the blank\'s flat sides (no drill walking on the curve; Adam\'s datum-first order): '
        'Ø%.2f, %.2f deep from the blank\'s face (%.2f of it waste), 1.5 flat end mill in a helix; then Ø1.8 through the %.2f shell'
        % (SHOULDER['spot_d'], room['hole_from_blank_face'], room['hole_entry_above_surface'], SHELL_AT_HINGE),
        'Locked at 180° (the back up): face to the joint (z %.1f); rough the movement\'s cavity and the crown\'s slit, 0.3 left' % Z_JOINT,
        'Locked at 0° (the top up): rough the crystal\'s pocket and the window, 0.3 left',
        'Turning (rotation relief), rough: the outside all round, 0.3 left. It needs a model with the openings filled, or it dives into them',
        'Turning, finish (Ø1/8" ball): the pill in one continuous pass, above and below the equator: no seam. Raster along the axis, so the '
        'steep 12 and 6 ends are cut down the pass, not terraced',
        'Locked at 180° and 0°: finish the cavity, the slit, the crystal\'s pocket and its 0.9 ledge (the insides last, so the walls are '
        'thickest while the outside is cut)',
        'Neck each handle to Ø%.0f at the case\'s end (behind the swivels), snip, sand' % room['neck'][0]]


def back_steps(room):
    return [
        'Prep, the same as the case\'s: a %.0f x %.0f blank of 3/4" delrin, 1/2" square handles on the hinge line (z %.2f, the blank\'s middle), '
        'centre-punch the 12. The back is %.2f tall: it sits %.2f above the blank\'s bottom, with %.1f of waste over its sleeve'
        % (BLANK_W, BLANK_L, ZA, room['part_h'], room['under'], room['over']),
        'Chuck it exactly like the case (the same handles, jaws and axis), so the back\'s tap holes sit on the same line as the case\'s sockets',
        'Locked at 0° (the inside up): face the %.1f off the top; rough, then finish the sleeve (%.1f, the bosses %.1f), its outside down to the '
        'joint face (z %.1f), the cup\'s inside and the crown\'s tongue' % (room['over'], SLEEVE['t'], SLEEVE['boss_t'], Z_JOINT),
        'Locked at 90° and 270°: Ø%.2f through the four bosses (%.2f each). After the sleeve\'s outside, so the drill meets the boss\'s face, '
        'not %.1f of waste first' % (TAP_D, SLEEVE['boss_t'], room['hole_entry_above_surface']),
        'Locked at 180° (the bottom up): rough, then finish the cup\'s outside, the pill\'s round and its flat, with the Ø1/8" ball; the steepest '
        'is the 59.5° at the rim. No turning pass: every face of the back looks up or down',
        'Neck each handle to Ø%.0f at the sleeve\'s end (inside the case once it\'s assembled), finish round it, snip, sand flush: proud would '
        'bind in the %.2f slip fit, a hair low doesn\'t matter' % (room['neck'][0], SLEEVE['fit']),
        'Tap the four holes M1.6 by hand (the plug tap: they\'re through)',
        'Try it on the case: both outsides were cut on the same hinge line, so the joint should meet within the rotary\'s accuracy; sand the '
        'seam assembled if it doesn\'t']


PARTS = {
    'case': dict(id='D9', step='case', neck_d=3.0, hole=(SHOULDER['spot_d'] / 2, SPOT_X - SHELL_AT_HINGE - 0.1, X_SURF_PIVOT + 0.2), steps=case_steps,
                 project='v3-3-rotary', handles='handles', sheet=SLUG + '-rotary-sheet.png', menu='v3.3 · the case on the 4th axis',
                 title='v3.3 on the rotary: the case in one chucking, no flip'),
    'back': dict(id='D15', step='back', neck_d=4.0, hole=(TAP_D / 2, BOSS_X - SLEEVE['boss_t'] - 0.1, BOSS_X + 0.2), steps=back_steps,
                 project='v3-3-rotary-back', handles='handles-back', sheet=SLUG + '-rotary-back-sheet.png', menu='v3.3 · the back on the 4th axis',
                 title='v3.3 on the rotary: the back, chucked like the case'),
}


def build():
    t0 = time.time()
    shapes = {k: cq.importers.importStep(os.path.join(OUT, '%s-%s.step' % (SLUG, p['step']))).val() for k, p in PARTS.items()}
    MS = {k: MC.mesh(s) for k, s in shapes.items()}                           # (the meshes' own extents: OCC's bounding boxes run loose)
    ext = {k: (M['V'][M['T']].reshape(-1, 3).min(0), M['V'][M['T']].reshape(-1, 3).max(0)) for k, M in MS.items()}
    YE = round(float(max(ext['case'][1][1], -ext['case'][0][1])), 3)          # the case's 12 and 6 ends (y +-20.95, on the axis)
    G = dict(YE=YE, y_jaw=-(YE + G_CHUCK), y_ht=YE + G_TAIL); G['y_hc'] = G['y_ht'] - BLANK_L; G['grip'] = G['y_jaw'] - G['y_hc']; G['sq'] = YE + NECK_L
    G['tip'] = G['y_ht'] - 1.2 / math.tan(math.radians(30)); G['cone_l'] = 6.0 / math.tan(math.radians(30))
    hh = HANDLE / 2
    # ---- the setup's shared solids, in the parts' own frame
    blank = boxc(-BLANK_W / 2, BLANK_W / 2, G['y_hc'], G['y_ht'], ZA - STOCK_T / 2, ZA + STOCK_T / 2)
    chuck = ycyl(CHUCK_D / 2, G['y_hc'] - CHUCK_L, G['y_hc'])
    for ux, uz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        chuck = chuck.fuse(boxc(*(sorted((ux * hh, ux * JAW_OUT)) if ux else (-JAW_W / 2, JAW_W / 2)), G['y_hc'], G['y_jaw'],
                                *(sorted((ZA + uz * hh, ZA + uz * JAW_OUT)) if uz else (ZA - JAW_W / 2, ZA + JAW_W / 2))))
    tail = ycone(0, 6.0, G['tip'], G['tip'] + G['cone_l']).fuse(ycyl(6.0, G['tip'] + G['cone_l'], G['tip'] + 25)).fuse(ycyl(11.0, G['tip'] + 25, G['tip'] + 55))
    env = ycyl(ENV_D / 2, G['y_jaw'], G['y_jaw'] + ENV_L)
    z_tip = ZA + STOCK_T / 2 + 1.0
    tool = cq.Solid.makeSphere(BALL / 2, cq.Vector(0, 0, z_tip + BALL / 2)).fuse(cq.Solid.makeCylinder(BALL / 2, 38, cq.Vector(0, 0, z_tip + BALL / 2), cq.Vector(0, 0, 1)))
    os.makedirs(ASSETS, exist_ok=True)
    for f in os.listdir(ASSETS):
        if f.endswith('.stl'): os.remove(os.path.join(ASSETS, f))
    meshes = [('blank', blank, 0.05), ('chuck', chuck, 0.05), ('tailstock', tail, 0.03), ('envelope', env, 0.2), ('tool', tool, 0.01)]
    out = {}
    for k, p in PARTS.items():
        M = MS[k]; c = M['c']; lo, hi = ext[k]; ye = float(max(hi[1], -lo[1]))
        near = (np.abs(c[:, 0]) < 1.0) & (np.abs(c[:, 2] - ZA) < 1.6)
        y_end = round(float(c[near, 1].max()), 2)                              # the part's face at the 12 on the axis (the case's end; the back's sleeve)
        centre = ycone(0, 1.2, G['tip'], G['y_ht'])                            # a 60° centre in the 12's handle (punched; the delrin beds it)
        nd = p['neck_d']
        handles = (boxc(-hh, hh, G['y_hc'], -G['sq'], ZA - hh, ZA + hh).fuse(ycyl(nd / 2, -G['sq'], -(y_end - 0.6)))
                   .fuse(boxc(-hh, hh, G['sq'], G['y_ht'], ZA - hh, ZA + hh)).fuse(ycyl(nd / 2, y_end - 0.6, G['sq'])).cut(centre))
        meshes.append((p['handles'], handles, 0.02))
        P = M['P']
        room = dict(axis_z=ZA, blank=[BLANK_W, BLANK_L, STOCK_T], blank_swing_d=round(2 * math.hypot(BLANK_W / 2, STOCK_T / 2), 1),
                    part_swing_d=round(2 * float(np.hypot(P[..., 0], P[..., 2] - ZA).max()), 1), envelope=[ENV_D, ENV_L],
                    length_used=round(G['y_ht'] - G['y_jaw'], 1), gap_chuck=round(-(G['y_jaw'] + ye), 1), gap_tail=round(G['y_ht'] - ye, 1),
                    grip=round(G['grip'], 1), handle=HANDLE, neck=[nd, round(G['sq'] - y_end, 2)], end_on_axis=y_end,
                    part_h=round(float(hi[2] - lo[2]), 2), under=round(float(lo[2]) - (ZA - STOCK_T / 2), 2), over=round(ZA + STOCK_T / 2 - float(hi[2]), 2),
                    hole_from_blank_face=round(BLANK_W / 2 - (p['hole'][1] + 0.1), 2) if k == 'back' else round(BLANK_W / 2 - SPOT_X, 2),
                    hole_entry_above_surface=round(BLANK_W / 2 - (p['hole'][2] - 0.2), 2))
        # ---- reach
        rad, face = rotary_reach(M); a = M['a']; A = a.sum(); pc = lambda m: round(100 * float(a[m].sum() / A), 2)
        top, bot = MC.seen_from(M, (0, 0, 1)), MC.seen_from(M, (0, 0, -1)); side = MC.seen_from(M, (1, 0, 0)) | MC.seen_from(M, (-1, 0, 0))
        hole = holes_mask(c, *p['hole'])
        if k == 'case':
            steep = rad & (face < math.cos(math.radians(75)))
            cls = np.full(len(a), 4); cls[rad] = 0; cls[steep] = 2; cls[~rad & (top | bot)] = 1; cls[~rad & ~(top | bot) & side] = 3
            cls[hole] = 3; rad = rad & ~hole; steep = steep & ~hole             # (the sockets point straight out from the axis, but they're drilled locked)
            reach = dict(relief=pc(rad), relief_steep=pc(steep), locked_0_180=pc(cls == 1), locked_90_270=pc(cls == 3), none=pc(cls == 4),
                         steep_near_ends=round(float(a[steep & (np.abs(c[:, 1]) > YE - 4)].sum() / max(a[steep].sum(), 1e-9)), 2))
        else:
            cls = np.full(len(a), 4); cls[top & ~bot] = 0; cls[bot & ~top] = 1; cls[top & bot] = 2; cls[~top & ~bot & side] = 3; cls[hole] = 3
            reach = dict(locked_0=pc(cls == 0), locked_180=pc(cls == 1), either=pc(cls == 2), locked_90_270=pc(cls == 3), none=pc(cls == 4),
                         relief_would=pc(rad & ~hole))
        print(k, 'room', room, '\n  reach', reach, flush=True)
        out[k] = dict(room=room, reach=reach)
        sheet(k, p, M, cls, room, reach, G)
        project(k, p, room, reach)
    for k, s, tol in meshes:
        cq.exporters.export(cq.Workplane().add(s), os.path.join(ASSETS, k + '.stl'), tolerance=tol, angularTolerance=0.1)
    json.dump(out, open(os.path.join(OUT, SLUG + '-rotary.json'), 'w'), indent=1)
    print('done (%.0fs)' % (time.time() - t0), flush=True)
    return out


def project(k, p, room, reach):
    base = json.load(open(os.path.join(PROJ, SLUG + '.json')))
    part_src = next(d['mesh']['src'] for d in base['state']['drawn'] if d['id'] == p['id'])
    src = lambda m: 'projects/assets/v3-3-rotary/%s.stl?v=%d' % (m, VER)
    pid = p['id']
    A = {'pivot': [0.0, 0.0, round(ZA, 4)], 'axis': [0.0, 1.0, 0.0], 'min': -180, 'max': 180, 'with': ['D2', 'D3', pid], 'label': 'Rotary (A)'}
    what = 'case' if k == 'case' else 'back'
    end = 'the case\'s ends' if k == 'case' else 'the sleeve\'s ends (the case hides them)'
    drawn = [
        {'id': 'D1', 'name': 'The 4-jaw chuck (K02-50) on the Air\'s 4th axis: turn it with Rotary (A) and the handles, blank and %s turn with it' % what, 'mesh': {'src': src('chuck')}, 'hinge': A},
        {'id': 'D2', 'name': 'Handles: 1/2" square, left on the blank at the 6 and 12; the 6\'s in the jaws (%.0f), the 12\'s on the tailstock\'s centre. '
                            'Drawn as they end: necked to Ø%.0f at %s for the snip' % (room['grip'], room['neck'][0], end), 'mesh': {'src': src(p['handles'])}},
        {'id': 'D3', 'name': 'Blank: %.0f x %.0f of 3/4" delrin, its middle on the hinge line (z %.2f): the same for the case and the back' % (BLANK_W, BLANK_L, ZA), 'mesh': {'src': src('blank')}, 'glass': True},
        {'id': pid, 'name': ('Case (v3.3, the pill): its hinge line on the rotary\'s axis' if k == 'case' else
                             'Back (v3.3, the cup): chucked like the case, its tap holes on the same line'), 'mesh': {'src': part_src}},
        {'id': 'D4', 'name': 'Tailstock\'s live centre (a review says the Air\'s 4th-axis kit includes the tailstock: check yours)', 'mesh': {'src': src('tailstock')}},
        {'id': 'D5', 'name': 'The 4th axis\'s work envelope: Ø%.0f x %.0f (Makera), from the jaws\' faces' % (ENV_D, ENV_L), 'mesh': {'src': src('envelope')}, 'glass': True},
        {'id': 'D6', 'name': 'Ø1/8" ball end mill, for scale (the spindle above it isn\'t drawn)', 'mesh': {'src': src('tool')}},
    ]
    if k == 'case':
        blurb = ('Adam\'s idea, taken all the way: the case never comes off the rotary. The hinge line (z %.2f, the pill\'s equator) is the axis; '
                 'the blank keeps a 1/2" square handle at the 6 (in the chuck) and the 12 (on the tailstock). Locked at 90° and 270° the mill drills the '
                 'hinge sockets; at 180° and 0° it cuts the insides; turning, a rotation relief cuts the whole pill, above and below the equator in one '
                 'pass, so there is no seam to blend. Turn it with Rotary (A) on the chuck. The blank swings Ø%.0f in the Ø%.0f envelope and uses %.0f of '
                 'its %.0f.' % (ZA, room['blank_swing_d'], ENV_D, room['length_used'], ENV_L))
        checks = [{'text': 'Rotation relief reaches %.1f%% of the case, the whole outside; %.1f%% of the case is steep to it (cut by the ball\'s flank), '
                           '%.0f%% of that at the 12 and 6 ends round the handles' % (reach['relief'], reach['relief_steep'], 100 * reach['steep_near_ends'])},
                  {'text': 'Locked at 0°/180° (the insides): %.1f%%; at 90°/270° (the hinge sockets): %.1f%%; nothing reaches: %.2f%%' % (reach['locked_0_180'], reach['locked_90_270'], reach['none'])}]
    else:
        blurb = ('The back on the same blank, the same handles and the same axis as the case, so its tap holes sit on the line the case\'s sockets do. '
                 'Every face of the back looks up or down, so it needs no turning pass: locked at 0° the sleeve and the cup\'s inside, at 90° and 270° the '
                 'tap holes through the bosses, at 180° the cup\'s outside. The handles neck onto the sleeve\'s ends, which the case hides. Turn it with '
                 'Rotary (A) on the chuck.')
        checks = [{'text': 'Locked at 0° (the inside up) reaches %.1f%% of the back; locked at 180° (the bottom up) %.1f%%; both %.2f%%; at 90°/270° '
                           '(the tap holes) %.2f%%; nothing reaches: %.2f%%' % (reach['locked_0'], reach['locked_180'], reach['either'], reach['locked_90_270'], reach['none'])},
                  {'text': 'No turning pass needed: the locked angles reach all of it (a rotation relief would reach %.1f%%, mostly the cup\'s outside)' % reach['relief_would']}]
    checks.append({'text': 'Room: the blank swings Ø%.1f (the %s Ø%.1f) in the Ø%.0f envelope; %.0f of its %.0f long' % (room['blank_swing_d'], what, room['part_swing_d'], ENV_D, room['length_used'], ENV_L)})
    P = {
        'format': base['project'].get('format'), 'id': p['project'], 'name': p['menu'], 'title': p['title'], 'blurb': blurb,
        'source': ['Claude, 2026-11-28, from Adam\'s workholding idea (hinge holes first, on the 4th axis) and the rotary option'],
        'plate': {'name': 'Bench', 'z': round(ZA - ENV_D / 2 - 1, 2), 'role': 'Just a floor under the setup (its height is only for the picture).'},
        'groups': {'drawn': 'The rotary setup'},
        'focus': [{'id': 'setup', 'label': 'The setup: chuck, handles, blank, %s, tailstock' % what, 'parts': ['D1', 'D2', 'D3', pid, 'D4', 'D6']},
                  {'id': 'room', 'label': 'Room: the setup in the Ø92 x 200 envelope', 'parts': ['D1', 'D2', 'D3', pid, 'D4', 'D5']}],
        'arbors': [], 'hands': [], 'stages': {}, 'targets': [], 'rate': None,
        'rules': {}, 'shop': {'machine': 'Makera Carvera Air, 4th axis', 'cutter': 0.5, 'note': 'black delrin; one chucking'},
        'defaults': {'movementD': 120, 'minGap': 0.3, 'zMax': 12, 'view': {'height': 70, 'mid': round(ZA, 2)}, 'stages': {}, 'pos': {}, 'fits': {}},
        'startHidden': ['D5'],
        'meshChecks': checks, 'meshChecksBy': 'tools/v3/rotary.py',
        'machineChecks': [{'text': '%d. %s' % (i, s)} for i, s in enumerate(p['steps'](room))], 'machineChecksBy': 'tools/v3/rotary.py',
    }
    S = {'format': base['format'], 'version': base['version'], 'savedAt': time.strftime('%Y-%m-%dT%H:%M:%S'),
         'state': {'pos': {}, 'sketches': [], 'drawn': drawn, 'fits': {}}, 'project': P}
    json.dump(S, open(os.path.join(PROJ, p['project'] + '.json'), 'w'), indent=1)
    print('  wrote sim/projects/%s.json' % p['project'], flush=True)


def sheet(k, p, M, cls, room, reach, G):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle, Polygon as MPoly, Patch, FancyArrowPatch
    from matplotlib.collections import LineCollection
    import textwrap
    P = M['P']; hh = HANDLE / 2; YE, y_jaw, y_hc, y_ht, tip, cone_l = G['YE'], G['y_jaw'], G['y_hc'], G['y_ht'], G['tip'], G['cone_l']
    nd, y_end = room['neck'][0], room['end_on_axis']
    BLUE, GREY, PURPLE, INK = '#3a78c2', '#9a9aa0', '#8f5cbf', '#1a1a1f'
    what = 'case' if k == 'case' else 'back'
    fig = plt.figure(figsize=(16, 13.6))
    fig.text(0.01, 0.975, 'v3.3 on the 4th axis: the %s in one chucking, no flip' % what, fontsize=17, weight='bold')
    fig.text(0.01, 0.955, ('The rotary\'s axis is the hinge line (z %.2f, the pill\'s equator). Handles at the 6 (chuck) and 12 (tailstock); nothing is unclamped until the snip.' % ZA)
             if k == 'case' else ('The same blank, handles and axis as the case (the hinge line, z %.2f), so the tap holes sit on the line of the case\'s sockets. '
                                  'No turning pass: every face looks up or down.' % ZA), fontsize=11)

    # 1. side view (from 3 o'clock): y across, z up
    ax = fig.add_axes([0.04, 0.53, 0.56, 0.4]); ax.set_aspect('equal')
    ax.add_patch(Rectangle((y_hc - CHUCK_L, ZA - CHUCK_D / 2), CHUCK_L, CHUCK_D, fc='#d9d9de', ec=INK, lw=1))
    for s in (1, -1): ax.add_patch(Rectangle((y_hc, ZA + (hh if s > 0 else -JAW_OUT)), y_jaw - y_hc, JAW_OUT - hh, fc='#c4c4cc', ec=INK, lw=1))
    ax.add_patch(Rectangle((y_hc, ZA - STOCK_T / 2), BLANK_L, STOCK_T, fc='none', ec=GREY, lw=1.2, ls='--'))
    for y0, y1 in ((y_hc, -G['sq']), (G['sq'], y_ht)): ax.add_patch(Rectangle((y0, ZA - hh), y1 - y0, HANDLE, fc='#f2e3c6', ec=INK, lw=1))
    for y0 in (-G['sq'], y_end): ax.add_patch(Rectangle((y0, ZA - nd / 2), G['sq'] - y_end, nd, fc='#f2e3c6', ec=INK, lw=1))
    sg = slice_mesh(P, 0, 0.0); ax.add_collection(LineCollection(sg[:, :, 1:], colors=BLUE, lw=1.6))
    ax.add_patch(MPoly([(tip, ZA), (tip + cone_l, ZA + 6), (tip + 25, ZA + 6), (tip + 25, ZA + 11), (tip + 55, ZA + 11), (tip + 55, ZA - 11), (tip + 25, ZA - 11),
                        (tip + 25, ZA - 6), (tip + cone_l, ZA - 6)], closed=True, fc='#d9d9de', ec=INK, lw=1))
    ax.plot([y_hc - CHUCK_L - 4, y_ht + 70], [ZA, ZA], color=INK, lw=0.8, ls='-.')
    for s in (1, -1): ax.plot([y_jaw, y_ht + 70], [ZA + s * ENV_D / 2] * 2, color=PURPLE, lw=1, ls=':')
    ax.text(y_ht + 69, ZA + ENV_D / 2 + 1.5, 'the envelope, Ø%.0f, runs on to %.0f from the jaws' % (ENV_D, ENV_L), ha='right', fontsize=9, color=PURPLE)
    ax.text(y_hc - CHUCK_L - 3, ZA + 1.2, 'axis = hinge line, z %.2f' % ZA, fontsize=9)
    def dim(y0, y1, z, t):
        ax.annotate('', (y0, z), (y1, z), arrowprops=dict(arrowstyle='<->', lw=0.8)); ax.text((y0 + y1) / 2, z + 1.2, t, ha='center', fontsize=9)
    pe = y_ht - room['gap_tail']                                              # the part's own ends
    dim(y_jaw, -pe, ZA - 16, '%g' % room['gap_chuck']); dim(y_hc, y_jaw, ZA - 26, 'grip %.1f' % room['grip']); dim(pe, y_ht, ZA - 16, '%g' % room['gap_tail'])
    dim(y_hc, y_ht, ZA + 30, 'blank %.0f' % BLANK_L)
    if k == 'back': dim(y_end, G['sq'], ZA + 16, 'neck Ø%.0f x %.1f' % (nd, G['sq'] - y_end))
    ax.text(y_hc - CHUCK_L / 2, ZA - CHUCK_D / 2 - 4, 'chuck (K02-50)', ha='center', fontsize=9); ax.text(tip + 40, ZA - 15, 'tailstock centre', ha='center', fontsize=9)
    ax.text(0, ZA - 13, '%s (section at x 0)' % what, ha='center', fontsize=9, color=BLUE)
    ax.set_xlim(y_hc - CHUCK_L - 6, y_ht + 72); ax.set_ylim(ZA - ENV_D / 2 - 4, ZA + ENV_D / 2 + 5); ax.set_title('From 3 o\'clock: the 6 in the chuck, the 12 on the tailstock (mm)', loc='left', fontsize=11)
    ax.tick_params(labelsize=8)

    # 2. end view (from the 12): x across, z up
    ax = fig.add_axes([0.63, 0.53, 0.35, 0.4]); ax.set_aspect('equal')
    ax.add_patch(Circle((0, ZA), ENV_D / 2, fc='none', ec=PURPLE, lw=1.2, ls=':')); ax.add_patch(Circle((0, ZA), room['blank_swing_d'] / 2, fc='none', ec=GREY, lw=1, ls='--'))
    ax.add_patch(Circle((0, ZA), CHUCK_D / 2, fc='#ececf0', ec='#b0b0b8', lw=0.8))
    ax.add_patch(Rectangle((-BLANK_W / 2, ZA - STOCK_T / 2), BLANK_W, STOCK_T, fc='none', ec=GREY, lw=1.2, ls='--'))
    sg = slice_mesh(P, 1, PIVOT_Y); ax.add_collection(LineCollection(sg[:, :, [0, 2]], colors=BLUE, lw=1.6))
    ax.add_patch(Rectangle((-hh, ZA - hh), HANDLE, HANDLE, fc='#f2e3c6', ec=INK, lw=0.8, alpha=0.7))
    ax.text(0, ZA + ENV_D / 2 - 6, 'envelope Ø%.0f' % ENV_D, ha='center', fontsize=9, color=PURPLE)
    ax.text(0, ZA + room['blank_swing_d'] / 2 + 1.2, 'the blank\'s corners swing Ø%.0f' % room['blank_swing_d'], ha='center', fontsize=9, color='#55555c')
    ax.text(0, ZA - CHUCK_D / 2 - 4, 'chuck Ø%.0f (behind)' % CHUCK_D, ha='center', fontsize=8.5, color='#77777f')
    ax.set_xlim(-50, 50); ax.set_ylim(ZA - 50, ZA + 50); ax.set_title('From the 12: the section at a hinge (y %.0f), the blank and its swing' % PIVOT_Y, loc='left', fontsize=11); ax.tick_params(labelsize=8)

    # 3. reach renders
    rgb = np.array([[0.23, 0.47, 0.76], [0.90, 0.58, 0.0], [0.62, 0.62, 0.66], [0.56, 0.36, 0.75], [0.10, 0.10, 0.12]])
    old = MC.CLASS_RGB.copy(); MC.CLASS_RGB[:] = rgb
    for i, (az, el, t) in enumerate(((35, 30, 'From above'), (215, -30, 'From below'))):
        img = MC.render_classes(P, M['n'], cls, az, el, W=620, H=420)
        ax = fig.add_axes([0.01 + 0.245 * i, 0.26, 0.24, 0.24]); ax.imshow(img); ax.set_axis_off(); ax.set_title(t, fontsize=10, loc='left')
    MC.CLASS_RGB[:] = old
    if k == 'case':
        lab = ['rotation relief (%.1f%%)' % (reach['relief'] - reach['relief_steep']), 'relief, steep: the ball\'s flank (%.1f%%)' % reach['relief_steep'],
               'locked 0° / 180°: the insides (%.1f%%)' % reach['locked_0_180']]
        order = [0, 2, 1]
    else:
        lab = ['locked 0°: the inside up (%.1f%%)' % reach['locked_0'], 'either (%.2f%%)' % reach['either'], 'locked 180°: the bottom up (%.1f%%)' % reach['locked_180']]
        order = [0, 2, 1]
    fig.legend(handles=[Patch(color=rgb[o], label=l) for o, l in zip(order, lab)] +
                       [Patch(color=rgb[3], label='locked 90° / 270°: the hinge %s (%.2f%%)' % ('sockets' if k == 'case' else 'tap holes', reach['locked_90_270'])),
                        Patch(color=rgb[4], label='nothing reaches (%.2f%%)' % reach['none'])],
               loc='upper left', bbox_to_anchor=(0.005, 0.255), ncol=1, fontsize=9.5, frameon=False)

    # 4. the angles, as the mill sees them (the hinge section turned so the cut side faces up)
    sec = slice_mesh(P, 1, PIVOT_Y)
    if k == 'case':
        icons = ((90, 'Locked 90°, then 270°:\nthe hinge sockets', 'socket'), (180, 'Locked 180°:\nthe back, the cavity', 'cavity'),
                 (0, 'Locked 0°:\nthe crystal\'s pocket', 'top'), (None, 'Turning:\nthe pill all round', 'relief'))
    else:
        icons = ((0, 'Locked 0°:\nthe sleeve, the cup\'s inside', 'inside'), (90, 'Locked 90°, then 270°:\nthe tap holes', 'tap'),
                 (180, 'Locked 180°:\nthe cup\'s outside', 'outside'), ('neck', 'Last: neck at the\nsleeve\'s end, snip', 'neck'))
    floor_z = None
    if k == 'back':
        c = M['c']; m = (np.abs(c[:, 0]) < 3) & (np.abs(c[:, 1]) < 3) & (M['n'][:, 2] > 0.9); floor_z = float(c[m, 2].max()) if m.any() else Z_JOINT
    for i, (deg, t, cut) in enumerate(icons):
        ax = fig.add_axes([0.5 + 0.125 * i, 0.3, 0.12, 0.19]); ax.set_aspect('equal'); ax.set_axis_off()
        if cut == 'neck':                                                     # the 12's end, from 3 o'clock
            sg = slice_mesh(P, 0, 0.0); ax.add_collection(LineCollection(sg[:, :, 1:] - [0, ZA], colors=BLUE, lw=1.2))
            ax.add_patch(Rectangle((y_end, -nd / 2), G['sq'] - y_end, nd, fc='#f2e3c6', ec=INK, lw=0.8))
            ax.add_patch(Rectangle((G['sq'], -hh), 8, HANDLE, fc='#f2e3c6', ec=INK, lw=0.8))
            ax.plot([y_end + 0.3] * 2, [-4, 4], color=INK, lw=1.0, ls=':')
            ax.set_xlim(y_end - 14, G['sq'] + 6); ax.set_ylim(-11, 11); ax.set_title(t, fontsize=9); continue
        th = math.radians(deg or 0); R = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]])
        xy = (sec[:, :, [0, 2]] - [0, ZA]) @ R.T
        ax.add_collection(LineCollection(xy, colors=BLUE, lw=1.2))
        bl = np.array([[-BLANK_W / 2, -STOCK_T / 2], [BLANK_W / 2, -STOCK_T / 2], [BLANK_W / 2, STOCK_T / 2], [-BLANK_W / 2, STOCK_T / 2], [-BLANK_W / 2, -STOCK_T / 2]]) @ R.T
        ax.plot(bl[:, 0], bl[:, 1], color=GREY, lw=0.8, ls='--')
        if cut == 'socket': ax.add_patch(Rectangle((-0.75, SPOT_X), 1.5, 40 - SPOT_X, fc=INK, ec=INK))
        elif cut == 'tap': ax.add_patch(Rectangle((-TAP_D / 2, BOSS_X - SLEEVE['boss_t']), TAP_D, 40, fc=INK, ec=INK))
        elif cut == 'cavity': ax.add_patch(Rectangle((-10 - BALL / 2, -3.5), BALL, 40, fc=INK, ec=INK))      # (turned 180°: the joint face is up at +4.3)
        elif cut == 'top': ax.add_patch(Rectangle((-12 - BALL / 2, 9.5 - ZA + 0.5), BALL, 30, fc=INK, ec=INK))
        elif cut == 'inside': ax.add_patch(Rectangle((-12 - BALL / 2, floor_z - ZA), BALL, 40, fc=INK, ec=INK))
        elif cut == 'outside': ax.add_patch(Rectangle((-12 - BALL / 2, -(-5.26 - ZA) + 0.2), BALL, 30, fc=INK, ec=INK))
        else:
            for a0 in range(0, 360, 45):
                a1 = math.radians(a0); ax.add_patch(FancyArrowPatch((36 * math.cos(a1), 36 * math.sin(a1)), (36 * math.cos(a1 + 0.5), 36 * math.sin(a1 + 0.5)),
                                                                    connectionstyle='arc3,rad=0.25', arrowstyle='-|>', mutation_scale=9, color=INK, lw=0.9))
        ax.set_xlim(-40, 40); ax.set_ylim(-40, 42); ax.set_title(t, fontsize=9)

    # 5. the steps
    txt = []
    for i, s in enumerate(p['steps'](room)): txt += textwrap.wrap('%d. %s' % (i, s), 96, subsequent_indent='   ')
    txt += [''] + textwrap.wrap('Room: the blank swings Ø%.1f (the %s alone Ø%.1f) in the rotary\'s Ø%.0f; it uses %.0f of the %.0f length. %.0f between the %s\'s '
                                'ends and the jaws and %.0f to the tailstock\'s end leave the spindle room there.'
                                % (room['blank_swing_d'], what, room['part_swing_d'], ENV_D, room['length_used'], ENV_L, room['gap_chuck'], what, room['gap_tail']), 96)
    fig.text(0.5, 0.275, '\n'.join(txt), fontsize=8.6, va='top', family='monospace')
    fig.savefig(os.path.join(OUT, p['sheet']), dpi=100); plt.close(fig)
    print('  wrote exports/%s/%s' % (SLUG, p['sheet']), flush=True)


if __name__ == '__main__':
    build()
