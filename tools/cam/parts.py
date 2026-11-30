# Parts as the cutter sees them (generic; any project). VISION.md: the production package (2026-11-30).
#
# Every flat part becomes one model, seen from the face that's milled (looking down at it on the machine):
#   outline  - the part's region (pyclipper paths)
#   bands    - [(s0, s1, air)]: between depths s0 and s1 below the milled face, the air inside the outline
#   holes    - drilled holes (d <= 3.2): at, d, depth, seat {d, depth}, through, from_milled (False: needs the other face)
#   engrave  - {'milled': [...], 'other': [...]} the sim's engraving items for each face
#   T, face, mirror (True when the milled face is the part's -z face, so x is flipped to read it from that side)
# Plates come from the plate exporter's plan (tools/plates/export_step.plan: the resolved floors made exact); gears from the gear
# resolver with the sim's own numbers (tools/cam/data/*-sim.json, read from the sim's gearSpec()); discs from the sim's hands.
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PLATES = os.path.join(os.path.dirname(HERE), 'plates')
sys.path.insert(0, PLATES)
from geo import P, F, union, diff, inter, offset          # noqa: E402

def _bands_from_tiers(outline_paths, tiers, T):
    cuts = sorted({min(T, t['depth']) for t in tiers})
    bounds = sorted(set([0.0] + cuts + [T]))
    out = []
    for s0, s1 in zip(bounds, bounds[1:]):
        air = union([P(r) for t in tiers if t['depth'] >= s1 - 1e-6 for r in t['paths']])
        out.append((s0, s1, inter(outline_paths, air) if air else []))
    return out

def _mirror_paths(paths): return [[[-x, y] for x, y in p][::-1] for p in paths]

def plate_model(J, pid):
    import export_step as XS
    st = J['state']
    d = next(x for x in st['drawn'] if x['id'] == pid)
    pl = XS.plan(J, pid)
    T = pl['T']; mz = pl['mill_z']
    # the outline from the slabs themselves (the outer edge of all their material), not the raw resolved outline: the slabs were cut
    # from a unified copy, and the two differ by microns, which would leave a hairline "pocket" round every edge
    import pyclipper as pc
    allmat = union(*[[P(r) for r in sl['rings']] for sl in pl['slabs']])
    outline = union([q for q in allmat if pc.Orientation(q)])
    bands = []
    for sl in pl['slabs']:
        s0 = round(min(abs(sl['z0'] - mz), abs(sl['z1'] - mz)), 4); s1 = round(max(abs(sl['z0'] - mz), abs(sl['z1'] - mz)), 4)
        mat = union([P(r) for r in sl['rings']])
        bands.append((s0, s1, diff(outline, mat)))
    # bands with no material at all (everything inside the outline is air there) are missing from the slabs: fill the gaps
    bands.sort(key=lambda b: b[0])
    full = []; s = 0.0
    for b in bands:
        if b[0] > s + 1e-6: full.append((s, b[0], outline))
        full.append(b); s = b[1]
    if s < T - 1e-6: full.append((s, T, outline))
    holes = []
    for h in pl['holes']:
        holes.append({'at': tuple(h['at']), 'd': h['d'], 'depth': h['depth'], 'seat': h.get('seat'), 'through': h['through'],
                      'from_milled': abs(h['z'] - mz) < 1e-6 or h['through']})
    face = (d.get('resolved') or {}).get('face', 'back')
    eng = ((J.get('project') or {}).get('decor') or {}).get('engrave', {}).get(pid)
    milled_word = 'top' if face == 'back' else 'bottom'
    engrave = {'milled': [], 'other': []}
    if eng: engrave['milled' if eng.get('face', 'top') == milled_word else 'other'] = eng['items']
    m = {'pid': pid, 'name': d.get('name') or pid, 'T': T, 'face': face, 'mirror': face == 'front',
         'outline': outline, 'bands': full, 'holes': holes, 'engrave': engrave, 'chamfers': len(pl['chamfers']) + (1 if pl['edge'] else 0)}
    if m['mirror']: _mirror_model(m)
    return m

def _mirror_model(m):
    m['outline'] = union(_mirror_paths(m['outline']))
    m['bands'] = [(a, b, union(_mirror_paths(air)) if air else []) for a, b, air in m['bands']]
    for h in m['holes']: h['at'] = (-h['at'][0], h['at'][1])

def gear_model(spec):
    import gears as G
    Ls, geo, face, T = G.stack(spec)
    res = G.resolve_spec(spec)
    outline = union([P(res['outline'])])
    bands = _bands_from_tiers(outline, res['tiers'], T)
    bore = spec.get('bore') or 0
    holes = [{'at': (0.0, 0.0), 'd': bore, 'depth': T, 'seat': None, 'through': True, 'from_milled': True}] if 0 < bore <= G.DRILL_MAX else []
    m = {'pid': spec['id'], 'name': spec['name'], 'T': T, 'face': face, 'mirror': face == 'front', 'outline': outline, 'bands': bands,
         'holes': holes, 'engrave': {'milled': [], 'other': []}, 'chamfers': 0, 'gear': True, 'log': res['log'],
         'tips': [L for L in Ls]}
    if m['mirror']: _mirror_model(m)
    return m

def disc_model(hand, hs, bore, n=720):
    """a display disc: a plain round blank, the arbor's post pressed through its centre, its words engraved on the top"""
    R = hs['length']
    ring = [[R * math.cos(2 * math.pi * i / n), R * math.sin(2 * math.pi * i / n)] for i in range(n)]
    outline = union([P(ring)])
    T = hs['t']
    return {'pid': hand['id'], 'name': hand['name'], 'T': T, 'face': 'back', 'mirror': False, 'outline': outline,
            'bands': [(0.0, T, [])], 'holes': [{'at': (0.0, 0.0), 'd': bore, 'depth': T, 'seat': None, 'through': True, 'from_milled': True}],
            'engrave': {'milled': [{'kind': 'disc-words', 'hand': hand}], 'other': []}, 'chamfers': 0, 'disc': True}

# ---------------------------------------------------------------- placing a model in a job

def placed(m, dx, dy, rot_deg=0.0):
    """a copy of model m turned rot_deg about its own origin and moved to (dx, dy) in the job's frame"""
    c, s = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))
    def tf(x, y): return (dx + c * x - s * y, dy + s * x + c * y)
    def tp(paths): return [[[int(round(v)) for v in (np.array(tf(*(np.array(q) / 1e4))) * 1e4)] for q in p] for p in paths]
    out = dict(m)
    out['outline'] = tp(m['outline'])
    out['bands'] = [(a, b, tp(air) if air else []) for a, b, air in m['bands']]
    out['holes'] = [dict(h, at=tf(*h['at'])) for h in m['holes']]
    out['place'] = (dx, dy, rot_deg)
    return out

def bbox(m):
    a = np.vstack([F(p) for p in m['outline']])
    return a[:, 0].min(), a[:, 1].min(), a[:, 0].max(), a[:, 1].max()
