# v4's sim project: the wedge case (its movement to be chosen; the GFL-2826 was too tall), every part a mesh from tools/v4/model.py's STLs (until
# Adam measures his). The lugs swing on their shoulder screws (Swing sliders), each pair's pin with it.
#   .venv/bin/python tools/v4/model.py && python3 tools/v4/project.py
import json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from params import *

PROJ = os.path.join(ROOT, 'sim', 'projects')
VER = 26      # bump with each rebuild of the STLs, so a browser doesn't show a cached one
CK = json.load(open(os.path.join(ROOT, 'exports', SLUG, SLUG + '-checks.json')))


def build():
    src = lambda k: f'projects/assets/{SLUG}/{k}.stl?v={VER}'
    piv = lambda k: [0.0, round(LUG[k]['yp'], 4), round(LUG[k]['zp'], 4)]
    ENV = CK['movement_envelope (diameter: tallest, dial to back incl. hands; its centre along the dial from the crystal centre, + toward 12)']
    parts = [
        {'id': 'D1', 'name': ('Back (delrin): the band under the head, %.0f wide and flush with it, %.1f thick. Its underside is two arcs meeting level at a '
                              'peak: R %.0f toward 6 and R %.0f toward 12 (Adam\'s P14). Its bottom corners, the nose\'s too, rounded R %.1f, one curve with the head; '
                              'the wheel wells cut through it; four countersunk screws up into the head' % (2 * BACK_HX, T_BACK, R6_CASE, R12_CASE, R_END)), 'mesh': {'src': src('back')}},
        {'id': 'D2', 'name': ('Frame (delrin): the head\'s body, %.0f wide and %.1f long. At 6 a nose between the lugs (Adam\'s P16, P17): its front leaning in %.1f° '
                              'toward the wrist, its corners angled back and rounded R %.1f; at 12 an upright end. The movement\'s room in its middle; a wheel well each side '
                              'of each end, where the %.1f lug arms swing on screws %.1f in from the ends; a side panel set into each side; the crown comes with the movement'
                              % (2 * CASE_HX, CK['head_length'], math.degrees(math.atan((NOSE_F1[0] - NOSE_F0[0]) / (NOSE_F0[1] - NOSE_F1[1]))), CASE_R, ARM['t'], PIV_IN)), 'mesh': {'src': src('frame')}},
        {'id': 'D3', 'name': ('Bezel (delrin): the crystal\'s frame and the case\'s top: %.1f° up to a peak %.2f high, %.0f° down off 12, the top corners rounded R %.1f; '
                              'its 12 cap %.1f under the 12 slope; toward 6 its seam leaves the crystal\'s plane and crosses the nose\'s front %.1f under its top round. Four jewel screws hold it and the crystal down' % (THETA, Z_PK, BETA12, R_TOP, CAP_T, SEAM6_DROP)), 'mesh': {'src': src('bezel')}},
        {'id': 'D4', 'name': 'Crystal (1/16" acrylic, %.1f; sapphire later): %.1f x %.1f, on the frame\'s top, under the bezel\'s %.1f lip' % (CRY_T, 2 * CRY['hx'], 2 * CRY['hv'], BEZ_LIP),
         'mesh': {'src': src('crystal')}, 'glass': True},
        {'id': 'D6', 'name': 'Side panels (delrin now; carbon fibre later): the frame\'s side face between the wheel wells, %.1f in from the bezel, the back\'s seam and the wells (their ends arcs round the lugs\' pivots), corners R %.1f, %.1f deep' % (PANEL['m'], PANEL['r'], PANEL['d']), 'mesh': {'src': src('panels')}},
        {'id': 'D7', 'name': ('Movement envelope (no movement chosen): the room the case leaves, square to the crystal, from %.2f under it down to '
                              'the back\'s %.1f skin, inside the well (%.1f x %.1f). The tallest movement it takes: %s' % (CRY_GAP, BACK_WALL, 2 * WELL['hx'], 2 * WELL['hv'],
                              ', '.join('Ø%s %.2f' % (d, e['height']) for d, e in ENV.items() if e))), 'mesh': {'src': src('envelope')}, 'glass': True},
        {'id': 'D9', 'name': ('Lug arm, 12 o\'clock, 3 side (delrin, %.1f thick): a bean %.1f long, a lobe R %.1f round its shoulder screw (midway up the case) and R %.1f '
                              'round the strap pin, its underside R %.0f, its back R %.1f. It swings in its wheel well: the case stops it at rest going up, and going down '
                              'when the line through its two holes stands vertical (%.1f°)' % (ARM['t'], LEN12, R1, R2, R_UNDER, LUG[12]['Ro'], lug_stop(12))), 'mesh': {'src': src('arm12r')},
         'hinge': {'pivot': piv(12), 'axis': [-1.0, 0.0, 0.0], 'min': -20.0, 'max': 60.0, 'with': ['D10', 'D11'], 'label': 'Swing, 12 (down +)'}},
        {'id': 'D10', 'name': 'Lug arm, 12 o\'clock, 9 side (the mirror)', 'mesh': {'src': src('arm12l')}},
        {'id': 'D11', 'name': ('Screw pin, 12 o\'clock: %.1f long (a screw pin as the eBay one, in a longer size, or a Ø1.1 tube cut to length with its two '
                               'screws), through the strap\'s %.0f mm end: the only thing joining the two arms' % (PIN['length'], STRAP_END_W)), 'mesh': {'src': src('pin12')}},
        {'id': 'D12', 'name': ('Lug arm, 6 o\'clock, 3 side: the 12 one\'s twin, on its own axis; at rest the line through its holes %.1f° below level, so it swings '
                               '%.1f° down to vertical' % (math.degrees(math.atan2(LUG[6]['zp'] - LUG[6]['zb'], abs(LUG[6]['yp'] - LUG[6]['yb']))), lug_stop(6))), 'mesh': {'src': src('arm6r')},
         'hinge': {'pivot': piv(6), 'axis': [1.0, 0.0, 0.0], 'min': -20.0, 'max': 60.0, 'with': ['D13', 'D14'], 'label': 'Swing, 6 (down +)'}},
        {'id': 'D13', 'name': 'Lug arm, 6 o\'clock, 9 side (the mirror)', 'mesh': {'src': src('arm6l')}},
        {'id': 'D14', 'name': 'Screw pin, 6 o\'clock (the same)', 'mesh': {'src': src('pin6')}},
        {'id': 'D15', 'name': ('Screws: four M1.6 shoulder screws for the lugs (%s: Ø2 x 3 shoulder; the head sunk %.2f into the arm, %.1f of thread in the case) '
                               'and four M1.6 countersunk from the back, up into the head' % (SHOULDER['part'], SHOULDER['seat_depth'], SHOULDER['thread'])), 'mesh': {'src': src('screws')}},
        {'id': 'D16', 'name': 'Bezel screws, 9 side (red jewel heads): M1.6, one square to the 12 slope, one in the 6 end\'s top, through the bezel into the frame, %.1f off the centre line' % JEWEL['x'], 'mesh': {'src': src('jewels_red')}},
        {'id': 'D17', 'name': 'Bezel screws, 3 side (blue jewel heads)', 'mesh': {'src': src('jewels_blue')}},
    ]
    WELL['hx'] += 0.6; ENV274 = envelope(27.4)[0]; WELL['hx'] -= 0.6
    sw12, sw6 = CK['lug12_free_swing_deg (pin and strap loop with it)'], CK['lug6_free_swing_deg (pin and strap loop with it)']
    clear = lambda d: not any(v for v in d.values())
    WW = CK['wheel_wells (v4.11)']
    lines = [
        {'text': 'Parts against each other: %s' % ('no overlap' if clear(CK['parts_overlap']) else CK['parts_overlap']), 'bad': not clear(CK['parts_overlap'])},
        {'text': 'Lugs at rest against the case: %s' % ('clear' if clear(CK['arms_at_rest_vs_case']) else CK['arms_at_rest_vs_case']), 'bad': not clear(CK['arms_at_rest_vs_case'])},
        {'text': 'Lugs swing (with the pin and the strap\'s loop) in their wheel wells: 12 down %s° up %s°, 6 down %s° up %s°. The case stops them: at rest going up; going down when the line through their two holes stands vertical (%.1f° and %.1f° by design)' % (sw12['down'], sw12['up'], sw6['down'], sw6['up'], lug_stop(12), lug_stop(6))},
        {'text': 'Screws against the movement\'s room and the crystal: %s' % ('clear' if clear(CK['screws_vs']) and clear(CK['jewels_vs']) else str((CK['screws_vs'], CK['jewels_vs']))), 'bad': not (clear(CK['screws_vs']) and clear(CK['jewels_vs']))},
        {'text': 'Wheel wells: %.1f of wall to the movement\'s room at 6, %.1f at 12; the panels %.1f clear of them; the strap loops clear of the case' % (WW['wall_to_movement_room (side view, at the floor)']['6'], WW['wall_to_movement_room (side view, at the floor)']['12'], PANEL['m'])},
        {'text': 'MOVEMENT ENVELOPE (none chosen): the tallest movement, dial to back with its hands, that fits square to the crystal %.2f under it, the back\'s %.1f skin under it: %s. Widening the well (the walls behind the panels from 2.2 to 1.6) takes Ø27.4 at %.2f (an NH35 class movement)' % (
            CRY_GAP, BACK_WALL, ', '.join('Ø%s: %.2f' % (d, e['height']) for d, e in ENV.items() if e), ENV274)},
        {'text': 'Size: %.1f wide, %.1f long with the nose, %.2f at the peak; %.1f lug to lug, %.1f over the arms, %.1f between them (a 24 mm strap)' % (
            2 * CASE_HX, CK['head_length'], Z_PK, CK['lug_to_lug'], CK['width_over_arms'], 2 * ARM['x0'])},
    ]
    blurb = ('The wedge (v4.17, swept clean): a case for a movement still to be chosen, its dial turned %.1f° toward the wearer, its underside arched over the wrist '
             '(R %.0f / R %.0f); a nose at 6 between the lugs; swivel bean lugs %.1f thick in wheel wells that stop them at rest and at vertical; %.0f wide, '
             'the back flush. Built with Adam from his renders, traces and pins (P1-P18) on 2026-11-29; the steps are in VISION.md.' % (THETA, R6_CASE, R12_CASE, ARM['t'], 2 * CASE_HX))
    proj = {'format': 'bspk-studio-project', 'id': SLUG, 'name': 'v4 · the wedge', 'title': 'v4.17: the wedge (its movement to be chosen)', 'blurb': blurb,
            'source': ["Claude, 2026-11-29, from Adam's four renders and brief (wedge, arched back, swivel lugs on a screw pin, strap 24, crown at 3)"],
            'plate': {'name': 'Bench', 'z': -7.0, 'role': 'Just a floor under the watch.'},
            'groups': {'drawn': 'The case, lugs and movement'},
            'focus': [{'id': 'case', 'label': 'The case: back, frame, bezel, crystal, panels, screws', 'parts': ['D1', 'D2', 'D3', 'D4', 'D6', 'D15', 'D16', 'D17']},
                      {'id': 'lugs', 'label': 'The lugs: four arms and two screw pins', 'parts': ['D9', 'D10', 'D11', 'D12', 'D13', 'D14', 'D15']},
                      {'id': 'movement', 'label': 'The movement\'s room: the back, the frame and the envelope', 'parts': ['D1', 'D2', 'D7']}],
            'arbors': [], 'hands': [], 'stages': {}, 'targets': [], 'rate': None, 'rules': {},
            'shop': {'machine': 'Makera Carvera Air, 4th axis', 'cutter': 0.5, 'note': 'black delrin first; brass later'},
            'defaults': {'movementD': 70, 'minGap': 0.3, 'zMax': 26, 'view': {'height': 34, 'mid': 10.0}, 'stages': {}, 'pos': {}, 'fits': {}},
            'startHidden': [], 'meshChecks': lines, 'meshChecksBy': 'tools/v4/model.py'}
    S = {'format': 'bspk-studio-scene', 'version': 1, 'savedAt': time.strftime('%Y-%m-%dT%H:%M:%S'),
         'state': {'pos': {}, 'sketches': [], 'drawn': parts, 'fits': {}}, 'project': proj}
    return S


if __name__ == '__main__':
    base = json.load(open(os.path.join(PROJ, 'v3-3-rotary.json')))
    S = build(); S['format'], S['version'] = base['format'], base['version']
    json.dump(S, open(os.path.join(PROJ, SLUG + '.json'), 'w'), indent=1)
    print('wrote', os.path.join(PROJ, SLUG + '.json'), len(S['state']['drawn']), 'parts')
