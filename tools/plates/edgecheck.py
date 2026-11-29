# Edge check (generic; any resolved plate). What Adam pins as "bad wall radius", "dent", "ledge", found by rule, so a build reports
# them before anyone has to look (2026-11-28, Adam: "your rules keep crashing edges... maybe look into that rather than us chasing it
# every time"). Per floor of a resolved plate:
#   hook  - air the end mill can't reach: a spur or flap finer than the cutter where two floors' walls meet
#   thin  - plate narrower than minWall left standing on a floor (a corner sharper than the shop's round)
#   ledge - a shelf narrower than LEDGE between two floors that is thin all along: one wall drawn twice a hair apart
#   taper - a shelf's thin end running into a wide one: a ledge easing out into the wall below. Not a flaw (Adam likes them:
#           seamless transitions); counted so a change in them shows
# On v3.3 before the resolver's step 5 (legalize): 54 hooks, 28 thin, 4 ledges; after: 0, 1, 1.
#   python3 edgecheck.py SCENE.json [PINS.json] [PID,PID...] [-v]
import json, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyclipper as pc
from geo import P, F, S, union, diff, inter, offset, opening, BOX, ar, pos
LEDGE = 0.14
def regions(d):
    R = d['resolved']; T = d['thickness']
    outline = [P(R['outline'])]; outside = diff(BOX, outline)
    tl = sorted(R['tiers'], key=lambda t: -t['depth'])      # deepest (through) first
    out = []
    for t in tl:
        air = union(outside, [P(p) for p in t['paths']])
        out.append((t['depth'], air))
    # cumulative: a shallower floor's air includes the deeper ones
    acc = []
    for i, (dep, a) in enumerate(out):
        a = union(a, acc[-1][1]) if acc else a
        acc.append((dep, a))
    return outline, acc
def significant(a, w=0.004, amin=2e-4):
    return [q for q in pos(a) if ar(q) >= amin and opening([q], w)]
def cen(q): Q = F(q); return float(Q[:, 0].mean()), float(Q[:, 1].mean())
def summary(d):
    c = {}
    for k, *_ in check(d): c[k] = c.get(k, 0) + 1
    return c
def check(d, tag=''):
    shop = d['resolved'].get('shop', {}); rc = shop.get('cutter', 1.0) / 2; R = shop.get('minWall', 0) / 2
    outline, acc = regions(d); near = offset(outline, 0.2); inside = offset(outline, -0.02)
    found = []
    for i, (dep, air) in enumerate(acc):
        miss = inter(diff(air, opening(air, rc - 0.01)), near)
        for q in significant(miss): found.append(('hook', dep, cen(q), ar(q)))
        if R > 0:
            plate = inter(diff(BOX, air), inside)
            thin = diff(plate, opening(plate, R - 0.03))
            for q in significant(thin, 0.01): found.append(('thin', dep, cen(q), ar(q)))
        if i > 0:
            shelf = inter(diff(air, acc[i - 1][1]), inside)
            wide = opening(shelf, LEDGE / 2); th = diff(shelf, wide); wide2 = offset(wide, 0.003)
            for q in significant(th):
                k = 'taper' if inter([q], wide2) else 'ledge'       # a taper's thin end runs into the wide shelf; a parallel copy is thin all along
                found.append((k, dep, cen(q), ar(q)))
    return found
if __name__ == '__main__':
    J = json.load(open(sys.argv[1])); pins = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else []
    parts = sys.argv[3].split(',') if len(sys.argv) > 3 else None
    tot = {}
    for d in J['state']['drawn']:
        if not d.get('resolved') or (parts and d['id'] not in parts): continue
        f = check(d)
        c = {}
        for k, dep, (x, y), a in f: c[k] = c.get(k, 0) + 1
        print(d['id'], c)
        for k, dep, (x, y), a in f:
            pn = [p['id'] for p in pins if p['part'] == d['id'] and np.hypot(p['at'][0] - x, p['at'][1] - y) < 0.6]
            if pn or '-v' in sys.argv: print(f'   {k:5s} depth {dep:6.3f} at ({x:7.3f},{y:7.3f}) {a*1000:7.2f}e-3 mm²  {" ".join(pn)}')
        for k, v in c.items(): tot[k] = tot.get(k, 0) + v
    print('TOTAL', tot)
