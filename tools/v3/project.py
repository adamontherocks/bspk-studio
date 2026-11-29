# v3's sim project (2026-11-27): Beta 2 · layered inside the v3 case. The curved parts (the case, the two lug yokes, their spring bars
# and the screws) are mesh parts from tools/v3/model.py's STLs; the flat ones (back plate, crystal, ring, dial plate) are drawn parts
# with sketches, so the sim cuts, engraves and machines them as it does the H-88's.
#   .venv/bin/python tools/v3/model.py && python3 tools/v3/project.py
import copy, json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from params import *
from shapely.geometry import Point, Polygon, box as sbox
CK = json.load(open(os.path.join(ROOT, 'exports', SLUG, SLUG + '-checks.json')))   # model.py's checks (it runs first; V3_VARIANT picks v3 or v3.2)
UP_STOP = CK.get('up_stop_deg') or 10.0           # (none within the 20° scanned: the slider stops at 10° up)
SWING_MAX = min(SWING_SLIDER, (CK.get('down_free_to_deg') or 20.0) - 3.0)   # the Swing slider: to the free swing, less 3°

PROJ = os.path.join(ROOT, 'sim', 'projects')
VER = 19     # bump with each rebuild of the STLs, so a browser doesn't show a cached one


def poly_dots(poly):
    xy = list(poly.exterior.coords)[:-1]
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(xy, xy[1:] + xy[:1]))
    if a < 0: xy = xy[::-1]
    return [{'u': round(x, 4), 'v': round(y, 4), 'smooth': False} for x, y in xy]


def rr(hw, hh, r): return sbox(-hw + r, -hh + r, hw - r, hh - r).buffer(r, 48)


def octagon(off):
    s = HX + HY - MOV_CH + off * math.sqrt(2); X, Y = HX + off, HY + off
    return Polygon([(X, s - X), (s - Y, Y), (-(s - Y), Y), (-X, s - X), (-X, -(s - X)), (-(s - Y), -Y), (s - Y, -Y), (X, -(s - X))])


def cushion_movement(st):
    """v3.3: Beta 2's plates cut to its cushion outline, and the screws its corners reach moved in (in every part that carries them, so the
    plates still line up). Returns (moved screws, clipped parts)."""
    from shapely.geometry import Point
    mov = Polygon(mov_outline(0)); sk = {k['id']: k for k in st['sketches']}
    groups = {}
    for d in st['drawn']:
        if d.get('mesh'): continue
        for c in d.get('cuts') or []:
            if c.get('kind') in ('pilot', 'clear', 'screw') and c.get('at'):
                groups.setdefault((round(c['at'][0], 2), round(c['at'][1], 2)), []).append(c)
    moved = []
    for (x, y), cs in groups.items():
        m2 = any((c['kind'] == 'pilot' and c['d'] >= 1.5) or (c['kind'] != 'pilot' and c['d'] >= 2.2) for c in cs)
        r = (2.0 if m2 else 1.5) + 0.6                                # the head, and 0.6 of plate round it
        pt = Point(x, y); q = mov.exterior.interpolate(mov.exterior.project(pt))
        dist = q.distance(pt) * (1 if mov.contains(pt) else -1); need = r - dist
        if need <= 0: continue
        nx, ny = (x - q.x, y - q.y) if dist > 1e-9 else (-x, -y); L = math.hypot(nx, ny)
        if dist < 0: nx, ny = -nx, -ny
        new = (round(x + nx / L * (need if dist >= 0 else need), 4), round(y + ny / L * (need if dist >= 0 else need), 4))
        for c in cs: c['at'] = [new[0], new[1]]
        moved.append(((x, y), new, round(need, 2)))
    clipped = []
    for d in st['drawn']:
        if d.get('mesh') or d.get('turn'): continue
        k = sk.get(d.get('sketch'))
        if not k or k['plane']['axis'] != 'z': continue
        poly = Polygon([(q['u'], q['v']) for q in k['points']]).buffer(0)
        if poly.difference(mov).area < 1e-4: continue
        new = poly.intersection(mov)
        if new.geom_type != 'Polygon': new = max(new.geoms, key=lambda g: g.area)
        k['points'] = poly_dots(new.simplify(0.005)); clipped.append(d['id'])
    return moved, clipped


HOUR_DISC_AT, HOUR_DISC_R = (-10.4, 0.0), 9.5      # (set from the project in build(): the hour arbor's place, the disc's radius)


def calibre_marks(st):
    """v3.3's calibre, signed (Adam, 2026-11-28). The front marks sit in the two boxes he traced on the top plate (P3, P4: the labels a
    skeleton display shows). The back is the main plate's untouched wrist face, for a clear caseback or a movement held in the hand. His
    second pass ("a bit like a taylor swift fan's $13 tattoo collection... the perimeter is the appealing words, but they would be hidden
    when in a case... perimeter around the worm window, or the bearings is what i meant"): his words ring the four bearings, a phrase to
    each, in place of plain chaton rings; the calibre's name and its serial stay in his zones; the logo, the year and the studio line are
    gone. Each mark is checked clear of every hole through that face and of the others."""
    from shapely.geometry import Point, box as sb
    sk = {k['id']: k for k in st['sketches']}
    d1 = next(d for d in st['drawn'] if d['id'] == 'D1')
    holes = []                                                            # what pierces the main plate's wrist face: bores, rods, taps, windows
    for c in d1.get('cuts') or []:
        if c.get('depth') is not None: continue
        if c.get('at') and c.get('d'): holes.append(Point(*c['at']).buffer(c['d'] / 2, 48))
        elif c.get('sketch') in sk: holes.append(Polygon([(q['u'], q['v']) for q in sk[c['sketch']]['points']]).buffer(0))
    bores = {tuple(c['at']): c['d'] for c in d1['cuts'] if c.get('kind') == 'bearing' and c.get('fit') == 'bearing'}
    F = '"Orbitron"'
    CAP_RING, GAP = 0.65, 0.35                                            # the ring's letters, and their clearance from the bore
    words = [((0.0, 5.36), 'IDEAS DESERVE PROTOTYPES'),                   # the second intermediate (top centre): the motto
             ((0.0, -4.54), 'ZERO HZ · NO PAT. PENDING'),                 # the first intermediate (centre)
             ((-10.4, 0.0), '5 BEARINGS · UNADJUSTED'),                   # the hour arbor (seen from the back: on the right)
             ((8.9008, -8.8743), 'HAND SET · MAKER MADE · USA')]          # the transfer arbor (seen from the back: lower left)
    tb = lambda x, y, w, cap: sb(x - w / 2, y - cap / 2, x + w / 2, y + cap / 2)   # a line of type's box (its width: maxw)
    marks = []
    for (x, y), text in words:
        d = min(bores.items(), key=lambda kv: math.hypot(kv[0][0] - x, kv[0][1] - y))
        (bx, by), bd = d
        r = bd / 2 + GAP + CAP_RING / 2                                     # the letters' middle line
        pts = [[round(bx + r * math.cos(math.radians(90 - a)), 4), round(by + r * math.sin(math.radians(90 - a)), 4)] for a in range(0, 360, 4)]   # from 12, clockwise
        ring = Point(bx, by).buffer(r + CAP_RING / 2 + 0.05, 64).difference(Point(bx, by).buffer(r - CAP_RING / 2 - 0.05, 64))
        marks.append(({'kind': 'pathtext', 'text': text + ' · ', 'pts': pts, 'cap': CAP_RING, 'font': F, 'weight': 600, 'fit': True}, ring, (bx, by)))
    marks += [
        ({'kind': 'text', 'text': 'BSPK', 'at': [-8.9, -6.9], 'cap': 1.7, 'font': F, 'weight': 700, 'maxw': 7.4}, tb(-8.9, -6.9, 7.4, 1.7), None),     # P5
        ({'kind': 'text', 'text': 'No. 001', 'at': [-8.9, -9.1], 'cap': 0.8, 'font': F, 'weight': 600, 'maxw': 7.4}, tb(-8.9, -9.1, 7.4, 0.8), None)]   # (Adam: CALIBRE 01 -> No. 001, no POM)
    report = []
    for i, (it, shp, own) in enumerate(marks):                             # clear of every hole (a ring: of all but its own bore), and of each other
        hs = [h for h in holes if not (own and h.contains(Point(*own)))]
        hole_gap = min(shp.distance(h) for h in hs)
        own_gap = min((shp.distance(h) for h in holes if own and h.contains(Point(*own))), default=None)
        others = sum(1 for j, (m, s2, _) in enumerate(marks) if j != i and s2.intersects(shp))
        report.append((it.get('text', it['kind'])[:26], round(hole_gap, 2), others) + ((round(own_gap, 2),) if own_gap is not None else ()))
    bad = [r for r in report if r[1] < 0.2 or r[2]]
    # the front (his third pass: "BSPK at the 12 oclock on the hour disc.. like 1mm distance from the disc... then maker made at 6 same
    # distance"): each word follows the disc's round, its near edge 1.0 off the disc's rim; MAKER MADE read from inside, so it stands upright
    hx, hy = HOUR_DISC_AT; R_DISC = HOUR_DISC_R; OFF = 1.0
    circ = lambda r, a0: [[round(hx + r * math.cos(math.radians(a0 - a)), 4), round(hy + r * math.sin(math.radians(a0 - a)), 4)] for a in range(0, 360, 2)]
    C_TOP, C_BOT = 1.0, 0.6
    front = [{'kind': 'pathtext', 'text': 'BSPK', 'pts': circ(R_DISC + OFF + C_TOP / 2, 90), 'align': 'center', 'cap': C_TOP, 'font': F, 'weight': 700, 'spacing': 0.12},
             {'kind': 'pathtext', 'text': 'MAKER MADE', 'pts': circ(R_DISC + OFF + C_BOT / 2, 270), 'align': 'center', 'ccw': True, 'cap': C_BOT, 'font': F, 'weight': 500, 'spacing': 0.08}]
    return {'D5': {'face': 'top', 'items': front}, 'D1': {'face': 'bottom', 'items': [m for m, _, _ in marks]}}, report, bad


def build():
    S = json.load(open(os.path.join(PROJ, 'beta2-layered.json')))
    H88 = json.load(open(os.path.join(PROJ, 'h88-case.json')))
    P, st = S['project'], S['state']
    # ---- the discs' faces: the words along the radii, as the H-88 (Orbitron, O'FIVE)
    faces = {h['id']: h for h in H88['project']['hands']}
    for h in P['hands']:
        if h['id'] in faces:
            for k in ('marks', 'labels', 'indicator', 'role', 'pointer', 'words'):
                if k in faces[h['id']]: h[k] = copy.deepcopy(faces[h['id']][k])
    # ---- the crown: Beta 2's stem made longer, so the crown stands CROWN_GAP proud of the 3 o'clock flank; its neck fattened to Ø2.4
    # from just outside the plates to the crown (stiffer over the longer reach), through the slit
    stem = next(d for d in st['drawn'] if d['id'] == 'D6'); kst = next(k for k in st['sketches'] if k['id'] == stem['sketch'])
    zw = stem['turn']['v']; prof = [(p['u'], p['v']) for p in kst['points']]
    crown_x0 = min(u for u, v in prof if v > 2.0 and u > 20)
    dx_c = CROWN_X0 - crown_x0; neck_from = HX + 0.6
    pts = []
    for q in kst['points']:
        u, v = q['u'], q['v']
        if abs(u - crown_x0) < 1e-6 and abs(v - zw - 0.9) < 1e-3:
            pts += [{'u': round(neck_from, 4), 'v': round(zw + 0.9, 4), 'smooth': False}, {'u': round(neck_from + 0.3, 4), 'v': round(zw + NECK_R, 4), 'smooth': False},
                    {'u': round(u + dx_c, 4), 'v': round(zw + NECK_R, 4), 'smooth': False}]
            continue
        pts.append({**q, 'u': round(u + dx_c, 4) if u >= crown_x0 - 1e-6 else u})
    kst['points'] = pts
    if stem.get('flutes'): stem['flutes'] = {**stem['flutes'], 'from': round(stem['flutes']['from'] + dx_c, 4), 'to': round(stem['flutes']['to'] + dx_c, 4)}
    stem['name'] = ('Crown, stem and worm (one piece of 3/8" black delrin rod, cut on the 4th axis): in v3 the stem is %.2f longer, so the crown stands %.1f proud '
                    'of the cushion\'s 3 o\'clock side, between the two lug knuckles; its neck Ø%.1f through the case\'s slit' % (dx_c, CROWN_GAP, 2 * NECK_R))
    # ---- the parts
    src = lambda k: f'projects/assets/{SLUG}/{k}.stl?v={VER}'
    sks, parts = [], []
    kn = [500]
    def newk(): kn[0] += 1; return f'K{kn[0]}'
    def flat(pid, name, outline, z0, t, cuts=None, **kw):
        k = newk(); sks.append({'id': k, 'name': name.split(' (')[0] + ' outline', 'plane': {'axis': 'z', 'offset': round(z0, 5)}, 'closed': True, 'points': poly_dots(outline)})
        parts.append({'id': pid, 'name': name, 'sketch': k, 'thickness': round(t, 5), 'grow': 'plus', 'mill': 'back', 'minWall': 0.6, **({'cuts': cuts} if cuts else {}), **kw})
    def pocket(hid, name, poly, frm='front', depth=None):
        k = newk(); sks.append({'id': k, 'name': name, 'plane': {'axis': 'z', 'offset': 0.0}, 'closed': True, 'points': poly_dots(poly)})
        return {'id': f'h{hid}', 'kind': 'pocket', 'name': name, 'sketch': k, 'from': frm, 'depth': depth}
    pivot = lambda sy: [0.0, round(sy * PIVOT_Y, 4), round(PIVOT_Z, 4)]
    parts += [
        {'id': 'D9', 'name': 'Case (one piece of delrin, a cushion: one section swept round eight tangent arcs; 3D-finished on the Air with the 4th axis)', 'mesh': {'src': src('case')}},
        {'id': 'D10', 'name': 'Lug swivel, 12 o\'clock (delrin): a rolled band round the cushion, proud on its sides, its knuckles on shoulder screws beside the crown; two lugs reach north off it, the spring bar between their tips', 'mesh': {'src': src('lug12')},
         'hinge': {'pivot': pivot(1), 'axis': [-1.0, 0.0, 0.0], 'min': -UP_STOP, 'max': SWING_MAX, 'with': ['D12']}},
        {'id': 'D11', 'name': 'Lug swivel, 6 o\'clock (the 12\'s mirror, its lugs reaching south)', 'mesh': {'src': src('lug6')},
         'hinge': {'pivot': pivot(-1), 'axis': [1.0, 0.0, 0.0], 'min': -UP_STOP, 'max': SWING_MAX, 'with': ['D13']}},
        {'id': 'D12', 'name': 'Spring bar, 24 mm (12 o\'clock): Ø1.5 tube, Ø0.8 tips in blind holes in the horns', 'mesh': {'src': src('bar12')}},
        {'id': 'D13', 'name': 'Spring bar, 24 mm (6 o\'clock)', 'mesh': {'src': src('bar6')}},
        {'id': 'D14', 'name': 'Screws: four M1.6 shoulder screws (the hinges, McMaster 90270A214) and four M1.6 x 4 countersunk (the back plate)', 'mesh': {'src': src('screws')}},
    ]
    parts.append({'id': 'D15', 'name': ('Back (delrin, a cup): the pill\'s bottom up to z %.1f, and a %.1f sleeve rising inside the case to z %.1f, thicker (%.1f) at the four hinges, '
                                        'where the hinge screws\' threads bite %.1f in: the hinges hold case and back together (Adam\'s Hemistich closure). A tongue fills the case\'s slit '
                                        'under the crown\'s neck, so the neck runs through a closed hole' % (Z_JOINT, SLEEVE['t'], SLEEVE['top'], SLEEVE['boss_t'], SLEEVE['engage'])) if SLEEVE else
                  'Back plate (delrin, %.1f): the cushion\'s bottom slice, its edge carrying the roll; four M1.6 x 4 countersunk screws up into the 12 and 6 walls' % BACK_T,
                  'mesh': {'src': src('back')}})
    if V33:
        for d in parts:
            if d['id'] == 'D14': d['name'] = (('Screws: four M1.6 shoulder screws (the hinges), %s: the Ø2 x %.0f shoulder through the arm and %.2f into a snug socket in the case '
                                              '(it takes the strap\'s pull), then the stock %.1f of thread through the case\'s clearance hole and %.2f into the back\'s boss'
                                              % (SHOULDER['part'], SHOULDER['len'], X_SURF_PIVOT - SPOT_X, SHOULDER['thread'], SLEEVE['engage'])) if SHOULDER.get('pilot') else
                                             ('Screws: four M1.6 shoulder screws (the hinges): the Ø2 shoulder through the arm to the case\'s seat, then %.1f+ of thread through the '
                                             'case\'s clearance hole into the back\'s boss (more thread is fine; grind any excess)' % SHOULDER['thread_need']))
            if d['id'] == 'D9': d['name'] = 'Case (one piece of delrin, a true pill: one full round, R %.2f, swept round the cushion; 3D-finished on the Air)' % R_PILL
    cush = lambda d: Polygon(cushion_pts(d, 0.3))
    flat('D16', 'Crystal (1/16" acrylic, %.1f): the window\'s bowed shape + 0.9, pressed in from the front onto the ledge, %.2f interference a side' % (CRYSTAL_T, CRY_PRESS),
         cush(S_CRY + CRY_PRESS), Z_CRY0, CRYSTAL_T, glass=True)
    ring_out = Polygon(mov_outline(RING_CLR)) if V33 else octagon(RING_CLR)
    win = cush(S_WIN)
    flat('D17', 'Ring (delrin, %.2f): between Beta 2\'s top plates and the ledge; holds the movement down and shows its whole top (swaps with the dial plate)' % RING_T,
         ring_out, Z_PLATES, RING_T, [pocket(1, 'Window (as the case\'s)', win)])
    flat('D18', 'Dial plate (delrin, %.2f, the ring\'s alternate): the same outline, solid, the discs turning in its apertures; BSPK and the name engraved' % RING_T,
         ring_out, Z_PLATES, RING_T, [{'id': f'h{i + 1}', 'kind': 'hole', 'name': 'Disc aperture (the disc + 0.3)', 'at': [round(sx * DISC_X, 4), 0.0], 'd': round(2 * DIAL_HOLE_R, 4),
                                       'from': 'front', 'depth': None} for i, sx in enumerate((-1, 1))])
    if V33:
        mv, cl = cushion_movement(st)
        print('  v3.3: Beta 2 cut to its cushion outline:', cl, '; screws moved in:', mv)
        # Adam (P2, 2026-11-28): "could we mirror a window to the hour hand the way we have a window to the crowns worm screw on the other side?
        # ... a small sacrifice to symmetry for some bigger symmetry with the windows"; then "narrow it is": the worm's through window in the
        # main plate, mirrored to 9 o'clock and narrowed to keep 0.6 of plate round the hour bearing's seat (its outer edge mirrors the worm's)
        from shapely.affinity import scale as _scale
        d1 = next(d for d in st['drawn'] if d['id'] == 'D1'); skd = {k['id']: k for k in st['sketches']}
        worm = next(c for c in d1['cuts'] if c.get('name') == 'Worm')
        seat = next(c for c in d1['cuts'] if c['kind'] == 'bearing' and c.get('at') and abs(c['at'][0] + 10.4) < 0.01 and c['d'] > 7)
        x_in = seat['at'][0] - seat['d'] / 2 - 0.6
        win = _scale(Polygon([(q['u'], q['v']) for q in skd[worm['sketch']]['points']]).buffer(0), -1, 1, origin=(0, 0)).intersection(sbox(-40, -40, x_in, 40))
        st['sketches'].append({'id': 'K590', 'name': 'Main plate: hour wheel window', 'plane': dict(skd[worm['sketch']]['plane']), 'closed': True, 'points': poly_dots(win)})
        n_h = max(int(c['id'][1:]) for c in d1['cuts'] if c['id'][1:].isdigit()) + 1
        d1['cuts'].append({'id': 'h%d' % n_h, 'kind': 'pocket', 'name': 'Hour wheel window (the worm window mirrored; narrowed to keep 0.6 round the hour bearing)',
                           'sketch': 'K590', 'from': worm.get('from', 'back'), 'depth': worm.get('depth')})
        print('  v3.3: hour wheel window x %.2f..%.2f (%.1f wide)' % (win.bounds[0], win.bounds[2], win.bounds[2] - win.bounds[0]))
        # Adam (P11-P16, 2026-11-28): the NE plate's window over the crown arbor wheel left 0.46-0.76 of wall at the plate's east edge, under
        # the 0.6 the resolver keeps, so its arm came loose and hung 15 mm from its west end ("feels like a fragile part"). Simpler won ("a
        # clean bridge between the two parts... your call on thickness and profile"): the window kept an even 1.2 in from the plate's edge all
        # round, the width the arm already has, so the arm closes into a frame round the window again (corners rounded to the 0.5 cutter).
        # The ring covers that strip in the case. And the transfer plate's sliver beside the minute bridge's well, thinner than 0.6 and so
        # lowered to the well's floor (the ledge at P15), is trimmed away.
        from shapely.ops import unary_union
        def _largest(g): return g if g.geom_type == 'Polygon' else max(g.geoms, key=lambda q: q.area)
        def _pieces(g): return [q for q in ([g] if g.geom_type == 'Polygon' else getattr(g, 'geoms', [])) if q.geom_type == 'Polygon' and q.area > 1e-3]
        def _poly(kid): return Polygon([(q['u'], q['v']) for q in skd[kid]['points']]).buffer(0)
        def _cut(d, start): return next(c for c in d['cuts'] if c.get('name', '').startswith(start))
        def _dots(g, step=0.2, corner=35.0):
            """an outline as sketch dots for a wall that shades as one curve (Adam, P46/P47: "wall surface looks like ridges"): resampled into
            even 0.2 steps and lightly smoothed between its true corners (a turn sharper than `corner`), so the sim's wall shading (normals
            blended within 35°) runs smooth instead of showing uneven flat facets"""
            xy = list(g.exterior.simplify(0.01).coords)[:-1]
            if sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(xy, xy[1:] + xy[:1])) < 0: xy = xy[::-1]
            n = len(xy)
            def turn(i):
                (ax, ay), (bx_, by_), (cx, cy) = xy[i - 1], xy[i], xy[(i + 1) % n]
                a1, a2 = math.atan2(by_ - ay, bx_ - ax), math.atan2(cy - by_, cx - bx_)
                return abs(math.degrees((a2 - a1 + math.pi) % (2 * math.pi) - math.pi))
            cor = [i for i in range(n) if turn(i) > corner]
            runs = [list(range(n)) + [0]] if not cor else [[(cor[k] + j) % n for j in range(((cor[(k + 1) % len(cor)] - cor[k]) % n or n) + 1)] for k in range(len(cor))]
            out = []
            for run in runs:
                line = [xy[i] for i in run]
                seg = [math.hypot(x1 - x0, y1 - y0) for (x0, y0), (x1, y1) in zip(line, line[1:])]; tot = sum(seg)
                m = max(1, round(tot / step)); pts = []
                for j in range(m):                                   # evenly along the run (its end is the next run's start)
                    tgt, acc, k = tot * j / m, 0.0, 0
                    while k < len(seg) - 1 and acc + seg[k] < tgt: acc += seg[k]; k += 1
                    f = (tgt - acc) / seg[k] if seg[k] > 1e-12 else 0.0
                    pts.append((line[k][0] + (line[k + 1][0] - line[k][0]) * f, line[k][1] + (line[k + 1][1] - line[k][1]) * f))
                for _ in range(2):                                   # a light smoothing, the corners held
                    pts = [pts[0]] + [(0.25 * pts[j - 1][0] + 0.5 * pts[j][0] + 0.25 * pts[j + 1][0], 0.25 * pts[j - 1][1] + 0.5 * pts[j][1] + 0.25 * pts[j + 1][1]) for j in range(1, len(pts) - 1)] + ([pts[-1]] if len(pts) > 1 else [])
                for j, (x, y) in enumerate(pts): out.append({'u': round(x, 4), 'v': round(y, 4), 'smooth': False})   # (straight and even: a spline's 24 steps per dot snap to the resolver's grid as zigzags)
            return out
        def _set_cut(d, c, g):             # a cut's outline replaced; a cut that falls into pieces becomes one cut per piece
            ps = sorted(_pieces(g.buffer(0)), key=lambda q: -q.area)
            skd[c['sketch']]['points'] = _dots(ps[0])
            for q in ps[1:]:
                kn = 'K%d' % (max(int(k['id'][1:]) for k in st['sketches'] if k['id'][1:].isdigit()) + 1)
                st['sketches'].append({'id': kn, 'name': skd[c['sketch']]['name'] + ' (piece)', 'plane': dict(skd[c['sketch']]['plane']), 'closed': True, 'points': _dots(q)})
                skd[kn] = st['sketches'][-1]
                hn = 'h%d' % (max(int(x['id'][1:]) for x in d['cuts'] if x['id'][1:].isdigit()) + 1)
                d['cuts'].append({**{k: v for k, v in c.items() if k not in ('id', 'sketch')}, 'id': hn, 'sketch': kn})
        def _set_outline(d, g): skd[d['sketch']]['points'] = _dots(_largest(g.buffer(0)))
        def _near_smooth(g, at, r, rad):   # round g's corners (both ways) within r of a point, the rest as it is
            zone = Point(*at).buffer(r, 64); sm = g.buffer(rad, 64).buffer(-2 * rad, 64).buffer(rad, 64)
            return _largest(g.difference(zone).union(sm.intersection(zone)).buffer(0))
        dd = {d['id']: d for d in st['drawn']}
        d1, d2, d3, d4, d5, d7, d8 = (dd[k] for k in ('D1', 'D2', 'D3', 'D4', 'D5', 'D7', 'D8'))
        pos = P['defaults']['pos']; ex, ey = pos['e']; bx, by = pos['b']; mx, my = pos['minute']
        R_WHEEL, R_PINION, CLR_TURN = 5.82, 4.38, 0.3      # tips: the crown and transfer arbors' 18-tooth wheels, the minute pinion (m0.6); what turns keeps 0.3
        wheel_e = Point(ex, ey).buffer(R_WHEEL + CLR_TURN, 64)
        turning = unary_union([wheel_e, Point(bx, by).buffer(R_WHEEL + CLR_TURN, 64), Point(mx, my).buffer(R_PINION + CLR_TURN, 64)])
        o1, o2, o3, o4, o5, o7, o8 = (_poly(d['sketch']) for d in (d1, d2, d3, d4, d5, d7, d8))

        # (Adam's house cleaning, 2026-11-28: P17-P26 "found some mods... little well deserved house cleaning", then P27-P47 "a bunch more notes")
        # P25/P26: two main-plate pockets met with floors 6 µm apart (the transfer pinion's 6.7437, the first intermediate wheel's 6.75): one floor
        tp_, fw_ = _cut(d1, 'Transfer pinion'), _cut(d1, 'First intermediate wheel')
        tp_['depth'] = fw_['depth'] = max(tp_['depth'], fw_['depth'])
        # P23/P24: twelve "strips lowered into the floor" left in the secondary plate by an older pass read as dents: gone, and (P40-P42:
        # "residual trace floating here?") their sketches with them
        strips = [c for c in d2['cuts'] if c.get('name', '').startswith('Strip lowered')]; gone = {c['sketch'] for c in strips}
        d2['cuts'] = [c for c in d2['cuts'] if c not in strips]
        used = {x.get('sketch') for d in st['drawn'] for x in [d] + list(d.get('cuts') or [])}
        st['sketches'] = [k for k in st['sketches'] if not (k['id'] in gone and k['id'] not in used)]; skd = {k['id']: k for k in st['sketches']}

        # P34-P39 (Adam: "this wall originally followed a symetrical cut out... I liked that symetrical opening here over the crown and all
        # these edits has lost that... there was a raised wall here before that matched the P38 profile"): Beta 2's own design. The NE
        # plate's edge dips to a point at (19.4, +3.9) and rises to the movement's edge at +5.0; the transfer plate's corner mirrors it at
        # -3.9 / -5.0, round the crown's stem. Both kept as drawn: the NE plate's tip without the bump an earlier pass gave it (P37), the
        # transfer plate's corner standing at full height. Cut off from the plate's top by the minute bridge's well it stands as a 7 mm²
        # island, which the resolver brings down under 40 mm²; this part's island size is 5, so the raised rim on its floor stands.
        d3['towerA'] = 5.0
        d2['towerA'] = 5.0       # (and the secondary plate's top showing in that opening, boxed in by the plates' recesses, the worm's window and the edge, stays at its height: P35 level with P36)

        # P21/P22, P28-P30 (Adam: "this peninsula would cover this profile of the peninsula below it... not including p29's overhanging
        # nothing part"): the NE plate's root covers the secondary plate's island below it (its top boxed in by pockets, which the resolver
        # had lowered into a shelf), and no more; where it meets the arm the corner is filleted (P30: "dent in the wall here")
        keep_off = unary_union([turning.difference(wheel_e), o5.buffer(0.2), o3.buffer(0.2), o7.buffer(0.2)])
        top2 = o2
        for c in d2['cuts']:
            if c.get('name', '').startswith('Well for'): continue
            if c.get('sketch') in skd: top2 = top2.difference(_poly(c['sketch']))
            elif c.get('at') and c.get('d'): top2 = top2.difference(Point(*c['at']).buffer(c['d'] / 2, 32))
        isl = [q for q in _pieces(top2) if q.distance(Point(8.4, 6.45)) < 0.05]
        root = isl[0].intersection(sbox(6.0, 3.0, 10.6, 10.6)).difference(o4).difference(keep_off) if isl else Polygon()
        joined = o4.union(root)
        fill = joined.buffer(0.6, 64).buffer(-0.6, 64).difference(joined).intersection(root.buffer(1.2)) if not root.is_empty else Polygon()
        o4n = _largest(joined.union(fill).intersection(o1).difference(keep_off).buffer(0))
        whc = _cut(d4, 'Crown arbor wheel'); _set_cut(d4, whc, _poly(whc['sketch']).union(wheel_e.intersection(o4n.buffer(0.3))))

        # The NE plate redrawn (Adam, 2026-11-29: "lets find a new design for the ne plate that has unique and quality design elements
        # but doesnt compromise your rules and resolver... symmetry, even smooth transitions, continuous radius"; "Build it"). Every edge is
        # one radius from a wheel it serves. The arm keeps Beta 2's own line, a band round the minute arbor (its lower edge measures r
        # 9.78-9.81; the window's side of it is r 11.0, 1.2 wide). The window's outer edge is r 5.25 round the crown arbor wheel, so it
        # frames that wheel evenly, just inside its tips (5.82), and leaves the rim at least 1.2 at the case, the arm's width. Between the
        # two arcs the window is a crescent symmetric about the line from the minute arbor to the crown arbor, its tips rounded 0.6 (half
        # the arm). This replaces the window kept 1.2 from the plate's edge and eased (P11-P16, P19, P76, P27): it wandered 5.26-6.11 from
        # the wheel ("the window doesnt match the radius of the gear it is framing")
        R_ARM_OUT, R_WIN, R_TIP = 11.0, 5.25, 0.6
        wc = _cut(d4, 'Window over the crown arbor wheel'); w0 = _poly(wc['sketch'])
        lune = Point(ex, ey).buffer(R_WIN, 256).difference(Point(mx, my).buffer(R_ARM_OUT, 512))
        w1 = _largest(lune.buffer(-R_TIP, 256).buffer(R_TIP, 256).buffer(0))
        if w1.difference(o4n.buffer(-0.8, 64)).area > 1e-4: print('  !! the NE window comes within 0.8 of the plate edge')
        _set_cut(d4, wc, w1)
        # ... and the crescent where the crown wheel all but meets the case (its clearance r 6.12, the case 0.35-0.55 beyond it from -14 deg
        # to 58 deg): both plates had a sliver there, each rounded by the resolver on its own, so their ends tapered apart (P58 four times,
        # P80/P81). Where the plate between the wheel's pocket and the case would be under 0.8 it opens to the case, in the secondary plate
        # and the NE plate's underside alike: one shape, its ends full rounds of 0.4, rounder than the resolver's own 0.3, so it has
        # nothing to round and the two plates' walls stay one
        R_END = 0.4
        band_c = o1.difference(wheel_e).intersection(Point(ex, ey).buffer(8.0, 256))
        thin_c = band_c.difference(band_c.buffer(-R_END, 256).buffer(R_END, 256))
        thin_c = unary_union([q for q in _pieces(thin_c) if q.area > 0.05])
        if not thin_c.is_empty:
            crescent = thin_c.union(thin_c.buffer(0.3, 64).difference(o1))           # (and past the case edge, so no hairline is left along it)
            crescent = crescent.union(wheel_e.buffer(0.01, 256).intersection(crescent.buffer(0.02, 64)))   # (and 10 µm into the wheel's circle: one cut, no seam)
            _set_cut(d4, whc, _poly(whc['sketch']).union(crescent))
            cw2 = _cut(d2, 'Crown arbor wheel'); _set_cut(d2, cw2, _poly(cw2['sketch']).union(crescent))

        # P17 (Adam: "shouldnt this surface go up to the bottom of the minute bridge to support the minute bridge?"): the transfer plate grows
        # under the bridge as its seat (5.86) wherever nothing turns beneath it; the bridge's well is the bridge plus its 0.1 fit (P43-P45 kept
        # the hour bridge's the same way)
        under = o7.buffer(0.1).difference(o3).difference(turning).difference(o4n.buffer(0.2)).difference(o5.buffer(0.2))
        seat = unary_union([q for q in _pieces(under) if q.area > 0.5 and q.distance(o3) < 0.05])
        o3n2 = _largest(o3.union(seat).buffer(0)) if not seat.is_empty else o3
        # P64/P65 (Adam: "the surface of the transfer plate should follow the profile of secondary plate below it here... this height
        # carried over onto the secondary plate matching the curve around the wheels relief. this is just a design thing"): within his
        # trace the transfer plate's edge left the transfer wheel's clearance circle (r 6.12 round its arbor, the secondary plate's pocket
        # wall) by up to 0.57 and the secondary plate showed in the gap. The plate now runs out to that circle there, at the bridge seat's
        # height (5.86), so the pocket wall below and the plate's edge are one wall round the wheel
        T64 = Polygon([(14.3099, -5.9481), (14.6227, -6.6074), (14.8501, -7.4719), (15.0072, -9.2805), (16.0303, -8.4295), (14.3384, -5.8564)]).buffer(0)
        band = T64.buffer(0.5, 64).intersection(o2).difference(turning).difference(o3n2)
        band = unary_union([q for q in _pieces(band) if q.area > 0.01 and q.distance(o3n2) < 0.01])
        if not band.is_empty:
            o3n2 = _largest(o3n2.union(o3n2.union(band).buffer(0.3, 64).buffer(-0.3, 64).intersection(band.buffer(0.5, 64))).difference(turning).buffer(0))
        bm = _cut(d3, 'Well for the bm plate')
        _set_cut(d3, bm, o7.buffer(0.1, 64).union(band.buffer(0.15, 64)).intersection(o3n2) if not band.is_empty else o7.buffer(0.1, 64).intersection(o3n2))

        # P32/P31 (Adam: "really bad corner profile.. should be a smooth radius"; "this should match the radius above it"): the top plate's
        # 88° corner at the second intermediate's pad rounded (R 0.8), and the main plate's well for it follows
        o5n = _near_smooth(o5, (-6.91, 7.77), 1.6, 0.8)
        # P20, P43-P45 (Adam: "shouldent this surface go up to support the hour bridge?"; "questionable edge profile"): under the hour bridge
        # the lowered arms pocket comes back up to the bridge's seat, and the bridge's well is the bridge plus its 0.1 fit, so its edges are
        # an even offset of the bridge
        lifted = 0.0
        for c in list(d5['cuts']):
            if c.get('name', '').startswith('The arms and the second intermediate') and c.get('sketch') in skd:
                g = _poly(c['sketch'])
                if g.intersects(o8): lifted += g.intersection(o8.buffer(0.1)).area; _set_cut(d5, c, g.difference(o8.buffer(0.1, 64)))
        _set_cut(d5, _cut(d5, 'Well for the bh plate'), o8.buffer(0.1, 64).intersection(o5n))

        _set_outline(d3, o3n2); _set_outline(d4, o4n); _set_outline(d5, o5n)
        # P18 (Adam: "a little step that should be congruent with the rest of the surface"), P33 ("bad corner profile"): each recess under a
        # plate is that plate plus its 0.05 fit, smooth, so no recess floor shows past a plate
        for dpart, start, plate in ((d2, 'Well for the ne plate', o4n), (d2, 'Well for the tp plate', o3n2), (d1, 'Well for the top plate', o5n)):
            _set_cut(dpart, _cut(dpart, start), plate.buffer(0.05, 64))
        # (The slivers the last round sank by hand, P24 and P31, are gone: they were sunk with mitred corners and dented the walls beside
        # them, P48/P49. The resolver now lowers plate thinner than 0.6 on every floor alike, tools/plates/resolve.py step 5.)
        # P58 (Adam, the fourth time: "why for the love of god wont you raise the surface of this ledge to match p59"; P10, P18, P35 before):
        # where the NE plate's recess shows as a strip narrower than 1.0 (between the crown arbor wheel's pocket and the plate's edge),
        # the secondary plate keeps its top (4.6) and the NE plate, milled from underneath anyway, takes a 0.325 relief over it instead
        # (what stays up plus its 0.05 fit; P81: not a piece cut off from the rest of its top, which the resolver lowers as an island). P60/P66 ("some sort of stepped ledge thing", "another new ledge thing"): only what can stand
        # stays up. Where the strip is narrower than the 0.6 wall the resolver keeps, it comes down to the pocket floor anyway, and a relief
        # over it was a step over nothing (P66 at the strip's top end, P60 over a bit by the plate's root nobody asked to raise)
        def _g(c): return _poly(c['sketch']) if c.get('sketch') in skd else Point(*c['at']).buffer(c['d'] / 2, 32)
        wne = _cut(d2, 'Well for the ne plate'); W = o4n.buffer(0.05, 64)
        deeper2 = unary_union([_g(c) for c in d2['cuts'] if c is not wne and not c.get('name', '').startswith('Well for')
                               and (c.get('sketch') in skd or (c.get('at') and c.get('d'))) and (c.get('depth') is None or c['depth'] > wne['depth'])])
        vis = W.intersection(o2).difference(deeper2)
        strip = unary_union([q for q in _pieces(vis.difference(vis.buffer(-0.5, 64).buffer(0.5, 64))) if q.area >= 0.2])
        if not strip.is_empty:              # what stands: the secondary plate's top there, opened by a little more than the resolver's 0.3
            top_ = o2.difference(deeper2).difference(W.difference(strip.buffer(0.05, 64)))
            stand = [q for q in _pieces(top_.buffer(-0.32, 64).buffer(0.32, 64)) if q.area >= 5.0]   # (P81: and not cut off from the rest of the top: the
            strip = unary_union([q for q in _pieces(unary_union(stand).intersection(strip.buffer(0.05, 64))) if q.area >= 0.2]) if stand else Polygon()   # resolver lowers an island under 5 mm², and the relief hung over nothing)
        n_strip = len(_pieces(strip)) if not strip.is_empty else 0
        if n_strip:
            _set_cut(d2, wne, W.difference(strip.buffer(0.05, 64)))
            relief = strip.buffer(0.10, 64).intersection(o4n)
            kn = 'K%d' % (max(int(k['id'][1:]) for k in st['sketches'] if k['id'][1:].isdigit()) + 1)
            st['sketches'].append({'id': kn, 'name': "NE plate: relief over the secondary plate's top strip", 'plane': dict(skd[whc['sketch']]['plane']),
                                   'closed': True, 'points': _dots(_largest(relief))}); skd[kn] = st['sketches'][-1]
            rc_ = {'id': 'h%d' % (max(int(x['id'][1:]) for x in d4['cuts'] if x['id'][1:].isdigit()) + 1), 'kind': 'pocket',
                   'name': "Relief over the secondary plate's top (where its recess would show as a strip under 1.0: P58)",
                   'sketch': kn, 'from': 'front', 'depth': wne['depth']}
            d4['cuts'].append(rc_); _set_cut(d4, rc_, relief)
        print('  v3.3 cleaning: one floor under the transfer arbor; %d strips gone (and their sketches); the crown opening as drawn (transfer plate '
              'island 5); NE plate root +%.1f mm2 (the island under it); window %.1f -> %.1f mm2 (a crescent round the crown wheel); minute bridge seat +%.1f mm2; '
              'hour bridge seat +%.1f mm2; top plate corner rounded; NE recess strips kept at the top: %d (%.1f mm2, the NE plate relieved over them)'
              % (len(strips), o4n.area - o4.area, w0.area, w1.area, o3n2.area - o3.area, lifted, n_strip, strip.area if n_strip else 0.0))
        for d in st['drawn']:
            if d['id'] in cl: d['name'] = d['name'] + ' [v3.3: its outline the cushion\'s]'
    st['sketches'] += sks; st['drawn'] += parts
    # ---- the project
    P['id'] = 'v3'; P['name'] = 'v3 · cushion case'; P['title'] = 'v3: a cushion case for Beta 2, from one image'
    P['blurb'] = ('v3, from one reference image and a conversation: a cushion case round Beta 2 · layered (%.1f x %.1f, %.2f thick), all delrin, '
                  'every side bowed and rolled. Two U-shaped lug yokes stand proud on its sides (%.1f across them): their knuckles turn on shoulder screws beside '
                  'the crown; off each swivel two lugs reach %.1f past the case\'s ends and carry the 24 mm spring bar %.1f clear of it (%.1f lug to lug). They swing freely '
                  'down toward the wrist (nothing touches until %.0f°) and stop at %.1f° up, so the watch wraps the wrist on four axes with the spring bars. The crystal presses in from the front; '
                  'the back plate, the cushion\'s bottom slice, screws on from the back. A thin ring holds the movement and shows its whole top; the dial plate swaps in for it.'
                  % (2 * CUSH['A'], 2 * CUSH['B'], Z_CREST - Z_BOT, CK['width_over_arms'], CK['lug_to_lug'] / 2 - CUSH['B'], BAR['y'] - CUSH['B'], CK['lug_to_lug'], CK.get('down_free_to_deg', SWING_DOWN), UP_STOP))
    if V32:
        P['id'] = 'v3-2'; P['name'] = 'v3.2 · lugs on the centre line'; P['title'] = 'v3.2: the cushion case with its lugs raised'
        P['blurb'] = ('v3.2, v3 with its lugs raised (Adam: "taller and sit higher around the case"): the hinges on the case\'s centre line (z %.2f, halfway up its %.2f), '
                      'the swivels %.1f tall (v3: 6.8), wrapping from just under the crown\'s axis up past the case\'s widest point onto the bezel\'s roll. The lugs keep '
                      'v3\'s plan, its compound flank and its tip, their side profile scaled 1.26x to the new height; the spring bar rises with them (z %.2f), %.1f past the case\'s ends '
                      '(%.1f lug to lug, %.1f across the arms). With the hinge this high, the swivel\'s lower inside edge would sweep through the back plate\'s edge, so its inner face '
                      'is cleared all the way round: 0.5 off the case at the top, about 0.6 at mid-height, opening low on the inside at the corners and ends; between the lugs the cross bar '
                      'starts higher (z %.1f) so it keeps its thickness. They swing freely to %.0f° down and stop at %.1f° up. '
                      'The case, crystal, ring, dial plate and back plate are v3\'s.'
                      % (PIVOT_Z, Z_CREST - Z_BOT, 2 * KNUCKLE_R, BAR['z'], BAR['y'] - CUSH['B'], CK['lug_to_lug'], CK['width_over_arms'], BAR_Z0, CK.get('down_free_to_deg', SWING_DOWN), UP_STOP))
        for d in parts:
            if d['id'] == 'D10': d['name'] = ('Lug swivel, 12 o\'clock (delrin), v3.2: %.1f tall, its knuckles on shoulder screws on the case\'s centre line beside the crown; two lugs reach north off it, '
                                             'the spring bar between their tips' % (2 * KNUCKLE_R))
    if V33:
        P['id'] = 'v3-3'; P['name'] = 'v3.3 · the pill'; P['title'] = 'v3.3: a true pill case round a cushion movement'
        P['blurb'] = ('v3.3 (Adam: "a true symmetrical pill shape from the side... what if the movement were to be more cushion shaped like the case"): the case\'s section is one '
                      'full round, R %.2f, top and bottom alike, swept round its cushion plan (%.1f x %.1f, %.2f thick: v3\'s area). Beta 2\'s outline is a cushion now, bowed like the case, '
                      'so the wall runs even all round; three plate screws moved in for it. The bezel is %.2f wide, so the crystal keeps a 1.0 lip where the round curls in. v3.2\'s raised lugs '
                      'ride on it, their plan carried with the case\'s corner: the hinges on the centre line, the swivels %.1f tall. The round pulls the back\'s edge in, so the swivels '
                      'swing freely to %.0f° down (v3.2: 23°). The back is a cup (Adam\'s Hemistich closure): its sleeve rises inside the case past the hinge line, and the four hinge '
                      'screws pass through the case into its bosses, so the hinges hold case and back together and nothing else shows. A tongue on the back closes the crown\'s slit under '
                      'the neck (dust-proof).'
                      % (R_PILL, 2 * CUSH['A'], 2 * CUSH['B'], Z_CREST - Z_BOT, -S_WIN, 2 * KNUCKLE_R, CK.get('down_free_to_deg', SWING_DOWN)))
        for d in parts:
            if d['id'] == 'D10': d['name'] = d['name'].replace('v3.2', 'v3.3')
    P['source'] = list(P.get('source') or []) + ['v3 case: Claude, 2026-11-27, from Adam\'s wrist image (exports/v3-refs/ref-wrist-1.webp) and brief; tools/v3/.'
                                                 + (' v3.2 (V3_VARIANT=3.2): the lugs raised, same day.' if V32 else '')
                                                 + (' v3.3 (V3_VARIANT=3.3): the true pill, Beta 2 a cushion, same day.' if V33 else '')]
    P['plate']['z'] = round(Z_BOT - 1.5, 4)
    P['groups']['drawn'] = 'Movement plates, stem and case'
    P['startHidden'] = ['D18']
    case_ids = ['D9', 'D10', 'D11', 'D12', 'D13', 'D14', 'D15', 'D16', 'D17', 'D18']
    P['focus'] = [{'id': 'case', 'label': 'The case: cushion, lug yokes, crystal, ring or dial plate, back plate', 'parts': case_ids + ['D6']},
                  {'id': 'stack', 'label': 'Everything', 'parts': ['D%d' % i for i in range(1, 19)]}] + [f for f in P.get('focus') or [] if f['id'] in ('train',)]
    P['decor'] = {**(P.get('decor') or {}), 'engrave': {
        'D18': {'face': 'top', 'z': round(Z_LEDGE0, 4), 'items': [
            {'kind': 'text', 'text': 'BSPK', 'at': [0.0, 11.4], 'cap': 1.5, 'font': '"Orbitron"', 'weight': 700},
            {'kind': 'text', 'text': 'HEMISTICH', 'at': [0.0, -11.4], 'cap': 0.9, 'font': '"Orbitron"', 'weight': 500},
            {'kind': 'text', 'text': '–', 'at': [0.0, 0.0], 'cap': 1.1, 'font': '"Orbitron"', 'weight': 500, 'maxw': 0.9}]}}}
    if V33:   # the calibre signed: BSPK and MAKER MADE round the hour disc, the main plate's wrist face engraved (Adam, 2026-11-28)
        global HOUR_DISC_AT, HOUR_DISC_R
        HOUR_DISC_AT = tuple(P['defaults']['pos']['hour']); HOUR_DISC_R = P['defaults']['hands']['hour_disc']['length']
        marks, rep, bad = calibre_marks(st)
        P['decor']['engrave'].update(marks)
        for r in rep: print('  mark %-26s holes %.2f  overlaps %d' % r[:3] + ('  own bore %.2f' % r[3] if len(r) > 3 else ''))
        if bad: print('  ! marks too close:', bad)
    # ---- the generator's checks (tools/v3/model.py), shown in the sim's checks
    ck = CK
    sw = ck['lug_vs_case_by_swing_deg']; down = [float(a) for a, v in sw.items() if float(a) >= 0]
    clash = [a for a, v in sw.items() if float(a) >= 0 and v > 1e-3]
    lines = [{'text': f"Lug yokes against the case, 0° to {max(down):g}° down: {'no overlap' if not clash else 'OVERLAP at ' + ', '.join(clash)}; free to {ck.get('down_free_to_deg')}°"
              + (f" (cleared for {U_SWING[1]:g}°)" if V32 else ''), 'bad': bool(clash)},
             {'text': f"Up-stop: the yokes' top inner edges meet the case's ends at {ck['up_stop_deg']}° up" if ck['up_stop_deg'] else "Up: nothing touches within 20° (the strap stops them; the slider stops at 10°)"},
             {'text': f"Crown between the knuckles: {ck['crown_to_knuckles']} clear each side, {'clear of the case and lugs' if not ck['crown_vs_case_and_lugs'] else 'TOUCHES'}", 'bad': bool(ck['crown_vs_case_and_lugs'])},
             {'text': f"Strap's loop (Ø3.8 round the bar) against the case through the swing: {'clear' if not any(ck['strap_loop_vs_case_by_swing'].values()) else 'TOUCHES'}", 'bad': any(ck['strap_loop_vs_case_by_swing'].values())},
             {'text': f"Beta 2 (its outline, back to top plates) inside the cavity: {'clear' if not ck['movement_vs_case'] else 'OVERLAP'}", 'bad': bool(ck['movement_vs_case'])},
             {'text': f"Discs under the ledge and in the dial plate's apertures: {'clear' if not (ck['discs_vs_case'] or ck['discs_vs_dial']) else 'OVERLAP'}", 'bad': bool(ck['discs_vs_case'] or ck['discs_vs_dial'])},
             ({'text': f"Hinge screws: the shoulder piloted {X_SURF_PIVOT - SPOT_X:.2f} into a Ø{SHOULDER['spot_d']} socket in the case (it takes the strap's pull); the thread through the case ({SLEEVE['clear']} clearance, {SHELL_AT_HINGE} of shell), {SLEEVE['engage']} into the back's bosses (tapped through); the stock screw ends {SHOULDER['end_to_cup']} inside the cup, {SHOULDER['end_to_cup'] + CLR:.2f} from the movement ({'clear' if not ck.get('screws_vs_movement') else 'TOUCHES'})", 'bad': bool(ck.get('screws_vs_movement'))} if SLEEVE and SHOULDER.get('pilot') else
              {'text': f"Hinge screws: through the case ({SLEEVE['clear']} clearance, {SHELL_AT_HINGE} of shell), " + (f"the back's bosses tapped through ({SLEEVE['boss_t']}); each screw ground to end 0.1 inside the cup, {SLEEVE['boss_t'] - SLEEVE['engage'] + CLR:.1f} from the movement ({'clear' if not ck.get('screws_vs_movement') else 'TOUCHES'}); "
                       if SLEEVE.get('through') else f"tapped {SLEEVE['engage']} into the back's bosses ({SLEEVE['boss_t'] - SLEEVE['engage']:.1f} to the cavity); ") + f"{SHOULDER['thread_need']} of thread past the shoulder", 'bad': bool(ck.get('screws_vs_movement'))} if SLEEVE else
              {'text': f"Shoulder screw tap: {ck['pivot_tap_to_cavity']} mm to the cavity" + (f"; the back screws' taps {abs(BACK_SCREWS[0][1]) - BACK_SCREW['tap'] / 2 - (HY + CLR):.2f} off it (12 and 6 walls)" if BACK_SCREWS else '; no back screws (the back presses in)')}),
             {'text': f"Strap's loop clear of the swivel band: {'yes' if not ck['strap_loop_vs_yoke'] else 'NO'}", 'bad': bool(ck['strap_loop_vs_yoke'])},
             {'text': f"Crystal pressed {CRY_PRESS} a side ({ck['crystal_vs_case (press, expect small)']} mm³ of interference)"},
             ({'text': f"Ring against the case: {'clear' if not ck['ring_vs_case'] else 'OVERLAP'}; the back's cup slides in ({SLEEVE['fit']} a side): {'no overlap' if not ck['back_vs_case'] else 'OVERLAP'}; "
                       f"the screws clear the case: {'yes' if not ck.get('screws_vs_case') else 'NO'}", 'bad': bool(ck['ring_vs_case'] or ck['back_vs_case'] or ck.get('screws_vs_case'))}
              if SLEEVE else
              {'text': f"Ring against the case: {'clear' if not ck['ring_vs_case'] else 'OVERLAP'}; the back pressed in {BACK_LIP['press']} a side ({ck['back_vs_case']} mm³ of interference)", 'bad': bool(ck['ring_vs_case'])}
              if BACK_LIP else
              {'text': f"Ring and back plate against the case: {'clear' if not (ck['ring_vs_case'] or ck['back_vs_case']) else 'OVERLAP'}", 'bad': bool(ck['ring_vs_case'] or ck['back_vs_case'])})]
    P['meshChecks'] = lines; P['meshChecksBy'] = 'tools/v3/model.py'
    mj = os.path.join(ROOT, 'exports', SLUG, SLUG + '-machine.json')       # the production check (tools/v3/machine.py), when it has run
    if os.path.exists(mj):
        P['machineChecks'] = json.load(open(mj))['plan']['lines']; P['machineChecksBy'] = 'tools/v3/machine.py'
    S['savedAt'] = time.strftime('%Y-%m-%dT%H:%M:%S')
    return S, {'crown_dx': round(dx_c, 3), 'parts': len(st['drawn'])}


def resolve_flat(S):
    """every flat part with cuts resolved for the machine (tools/plates/resolve.py, as the sim's Resolve button), so the view and the
    checks show what the cutter will leave (the production check, 2026-11-27)"""
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'plates'))
    import resolve as RS
    log = []
    for d in S['state']['drawn']:
        k = next((s for s in S['state']['sketches'] if s['id'] == d.get('sketch')), None)
        if d.get('mesh') or not d.get('cuts') or not RS.resolvable(d, k): continue
        RS.resolve_part(S, d['id'], log)
    return log


if __name__ == '__main__':
    S, rep = build()
    for ln in resolve_flat(S): print('  resolved', ln[:150])
    # P61/P62 (Adam: "this wall doesnt match the wall above it. this is a ledge"): one wall across plates, on the resolved stack (a floor
    # strip under 0.6 beside a plate's edge is cut down to the floor beside it), then those plates resolved again. The ring and the dial
    # plate are the case's and swap with each other, so the calibre's walls don't follow them
    import stackwall as SW, resolve as RS
    # P80, P81 (Adam: "refer to photo": the NE plate's root over a slot, its arm's tip over the secondary plate's band end): the other way
    # round too, a plate's underside sticking out past the plate under it by a sliver under 0.3 is trimmed back to the wall below. The two
    # take three rounds together. Where two thin ends meet, each rounded by its own plate's resolver (P81's tip), they settle to a few
    # hundredths, not to zero: a snap of one to the other, a shared end cut into both, and the band's end drawn into both pockets were each
    # tried (2026-11-29) and each left new hooks and ledges elsewhere. Exact shared ends need a resolver that rounds stacked plates together
    for rnd in range(3):                        # (both found on the same plates, then made together, so neither chases the other)
        strips = SW.find(S, skip=('D17', 'D18')); found = SW.find_overhangs(S, skip=('D17', 'D18'))
        if not strips and not found: break
        for s in strips: print('  one wall: %s floor z %.3f beside %s at (%.2f, %.2f), %.3f mm², down to %s' % (s['L'], s['h'], '+'.join(s['ups']), s['at'][0], s['at'][1], s['area'], 'through' if s['through'] else 'z %.3f' % s['z']))
        for s in found: print('  trimmed: %s past %s at (%.2f, %.2f), %.3f mm², %s' % (s['U'], '+'.join(s['Ls']), s['at'][0], s['at'][1], s['area'], 'through' if s.get('depth') is None else 'its cut beside, %.4f deep' % s['depth']))
        for pid in sorted(SW.apply(S, strips) | SW.apply_overhangs(S, found)): print('  resolved again', RS.resolve_part(S, pid)['log'][:120])
    import edgecheck as EC                      # (what Adam would pin as a bad radius, dent or ledge, counted per build; tapers aren't flaws)
    for d in S['state']['drawn']:
        if d.get('resolved'):
            c = EC.summary(d); bad = {k: v for k, v in c.items() if k != 'taper'}
            if bad: print('  edge check %s: %s' % (d['id'], ', '.join('%d %s' % (v, k) for k, v in sorted(bad.items()))))
    json.dump(S, open(os.path.join(PROJ, SLUG + '.json'), 'w'), indent=1)
    print(SLUG + ':', rep)
