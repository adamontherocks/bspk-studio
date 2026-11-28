# v3's sim project (2026-11-27): Beta 2 · layered inside the v3 case. The curved parts (the case, the two lug yokes, their spring bars
# and the screws) are mesh parts from tools/v3/model.py's STLs; the flat ones (back plate, crystal, ring, dial plate) are drawn parts
# with sketches, so the sim cuts, engraves and machines them as it does the H-88's.
#   .venv/bin/python tools/v3/model.py && python3 tools/v3/project.py
import copy, json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from params import *
from shapely.geometry import Polygon, box as sbox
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
    json.dump(S, open(os.path.join(PROJ, SLUG + '.json'), 'w'), indent=1)
    print(SLUG + ':', rep)
