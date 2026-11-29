# One wall across plates (generic; any stack of resolved plates milled from their tops). 2026-11-28, Adam's P61/P62: "this wall doesnt
# match the wall above it. this is a ledge". Where a plate sits on a floor of the plate below and that floor shows beside its edge as a
# strip narrower than STRIP (thin all along, not a ledge easing out), and on the strip's far side the plate below drops away into a deeper
# cut, the lower plate's wall moves out to the upper plate's edge: the strip is cut down to the floor beside it, so the walls line up.
# A fit gap round a part set into a well (the floor beside it rising into the well's wall) is a clearance and is left alone; so is the
# floor in the joint between two plates side by side. A plate's edge inside the stack can be cut back to the plate above (P61), but
# never within 0.5 of the stack's outer edge, which is the case's fit.
#   find(S) -> the strips; apply(S, strips) adds one pocket per strip to the plate below and returns the parts changed (resolve them again)
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from geo import P, F, union, diff, inter, offset, opening, BOX, ar, pos, simplify
import edgecheck as E

STRIP = 0.6          # a floor strip narrower than this beside a plate's edge is a ledge
LIP = 0.3            # an underside sticking out past the wall below by less than this is a mismatch to trim; wider is a lip someone
                     # drew (the secondary plate's 0.45 over the main plate's worm window, 2026-11-28)
MIN_A = 0.005        # (mm²) smaller pieces are corners, left to the resolver
NOISE = 0.01         # ... and a piece nowhere 20 µm wide is the cutter's rounding, not a ledge (a tip two plates share was nibbled
                     # round after round: 2026-11-29)
LAP = 0.01           # a new cut overlaps the cut beside it by this much, so no seam is left

def plates(S, skip=()):
    SK = {k['id']: k for k in S['state']['sketches']}; out = {}
    for d in S['state']['drawn']:
        if not d.get('resolved') or d['id'] in skip: continue
        o, acc = E.regions(d); z0 = SK[d['sketch']]['plane']['offset']
        out[d['id']] = dict(z0=z0, z1=z0 + d['thickness'], face=d['resolved'].get('face', 'back'), outline=o, acc=acc, d=d)
    return out

def section(pl, z):
    """the plate's solid at height z"""
    dd = (pl['z1'] - z) if pl['face'] == 'back' else (z - pl['z0']); air = None
    for dep, a in pl['acc']:
        if dep > dd + 1e-9: air = a
    return diff(pl['outline'], air) if air else pl['outline']

def floors_below(pl, h):
    """the floor heights of a top-milled plate below h, highest first, and the bottom (through)"""
    hs = sorted({round(pl['z1'] - dep, 5) for dep, _ in pl['acc'] if pl['z1'] - dep < h - 1e-6 and dep < pl['z1'] - pl['z0'] - 1e-6}, reverse=True)
    return hs + [pl['z0']]

def find(S, skip=('D18',)):
    PL = plates(S, skip); out = []
    inner = offset(union(*[p['outline'] for p in PL.values()]), -0.5)     # the stack's outer edge is the case's fit: never cut back within 0.5 of it
    for L, pl in PL.items():
        if pl['face'] != 'back': continue
        hs = sorted({round(pl['z1'] - dep, 5) for dep, _ in pl['acc'] if dep < pl['z1'] - pl['z0'] - 1e-6} | {round(pl['z1'], 5)})
        for h in hs:
            ups = [U for U, pu in PL.items() if U != L and abs(pu['z0'] - h) < 1e-3]
            if not ups: continue
            below, above = section(pl, h - 0.002), (section(pl, h + 0.002) if h < pl['z1'] - 1e-6 else [])
            surface = diff(below, above) if above else below
            cover = union(*[section(PL[U], h + 0.002) for U in ups])
            vis = diff(surface, cover); wide = opening(vis, STRIP / 2); wide2 = offset(wide, 0.003)
            air_below = inter(diff(BOX, below), union(offset(pl['outline'], -0.002), inner)); rising = above   # (its own pockets anywhere; beyond its edge only inside)
            for q in pos(diff(vis, wide)):
                if ar(q) < MIN_A or not opening([q], NOISE) or inter([q], wide2): continue      # a corner, or a ledge easing out
                N = diff(diff(offset([q], 0.04), offset([q], 0.002)), offset(cover, 0.002))
                contact = inter(N, air_below)
                down = sum(ar(x) for x in pos(contact)); up = sum(ar(x) for x in pos(inter(N, rising))) if rising else 0.0
                Q = F(q); length = 0.5 * float(np.hypot(*(np.roll(Q, -1, 0) - Q).T).sum()); w = ar(q) / max(length, 1e-9)
                if down <= up: continue                                                         # a fit gap: the far side rises
                if down / 0.038 < max(0.5, 3 * w): continue     # it drops away only across an end: the floor in a joint between two plates
                q = inter([q], offset(contact, STRIP + 0.05))   # the stretch of it whose far side drops away (not where it runs on along
                if sum(ar(x) for x in pos(q)) < MIN_A: continue # the case's edge)
                N = inter(N, offset(q, 0.04))
                # the floor beside it: each deeper floor's surface (or the bottom) next to the strip; split between them by nearness
                regs = []
                for z in floors_below(pl, h):
                    Fz = inter(diff(BOX, section(pl, z + 0.002)), union(offset(pl['outline'], -0.002), inner)) if z <= pl['z0'] + 1e-6 else diff(section(pl, z - 0.002), section(pl, z + 0.002))
                    c = sum(ar(x) for x in pos(inter(N, Fz)))
                    if c > 1e-5: regs.append((z, Fz, c))
                regs = [(z, Fz) for z, Fz, c in regs if c >= 0.15 * down]       # (a floor touching it only at a corner gets no share)
                if not regs: continue
                parts = [[] for _ in regs]; left = q
                for r in np.arange(0.02, STRIP + 0.2, 0.02):
                    if not left: break
                    for k, (z, Fz) in enumerate(regs):
                        got = inter(left, offset(Fz, r))
                        if got: parts[k] = union(parts[k], got); left = diff(left, got)
                for k, (z, Fz) in enumerate(regs):
                    if parts[k]:
                        cut = union(parts[k], inter(offset(parts[k], LAP), Fz))     # (overlapping the floor beside it, so no seam is left)
                        out.append(dict(L=L, h=h, ups=ups, z=z, through=z <= pl['z0'] + 1e-6, depth=round(pl['z1'] - z, 4), paths=cut,
                                        area=sum(ar(x) for x in pos(parts[k])), at=tuple(F(pos(parts[k])[0]).mean(0).round(2))))
    return out

def apply(S, strips, names=None):
    st = S['state']; SK = {k['id']: k for k in st['sketches']}; D = {d['id']: d for d in st['drawn']}; changed = set()
    for s in strips:
        d = D[s['L']]
        for q in pos(s['paths']):
            if ar(q) < MIN_A: continue
            Q = simplify(np.vstack([F(q), F(q)[:1]]), 0.001)[:-1]
            kn = 'K%d' % (max(int(k['id'][1:]) for k in st['sketches'] if k['id'][1:].isdigit()) + 1)
            st['sketches'].append({'id': kn, 'name': '%s: one wall with the %s above' % (s['L'], '/'.join(s['ups'])), 'plane': dict(SK[d['sketch']]['plane']),
                                   'closed': True, 'points': [{'u': round(float(x), 4), 'v': round(float(y), 4), 'smooth': False} for x, y in Q]})
            SK[kn] = st['sketches'][-1]
            hn = 'h%d' % (max([int(x['id'][1:]) for x in d['cuts'] if x['id'][1:].isdigit()] + [0]) + 1)
            d['cuts'].append({'id': hn, 'kind': 'pocket', 'from': d['resolved'].get('face', 'back'), 'sketch': kn, 'depth': None if s['through'] else s['depth'],
                              'name': 'One wall with the plate above (a floor strip %.2f mm² showed beside %s; cut down to the floor beside it)' % (s['area'], '/'.join(s['ups']))})
            changed.add(s['L'])
    return changed

def find_overhangs(S, skip=('D18',)):
    """the other half of one wall across plates (2026-11-28, Adam's P80, P81): where a plate's underside sticks out past the plate under it
    in a sliver narrower than LIP along a wall of that underside (seen from the side, a slot under its edge or a lip over a pocket), the
    upper plate is trimmed back to the wall below: by a through cut at its outer edge, or by the cut beside it carried out (a pocket from
    underneath keeps its depth: P81, the NE plate's wheel pocket at its arm's tip). Right up to the case's edge too: a trim only makes the
    upper plate smaller, never the fit. A plate spanning a pocket below, the strip touching none of its walls, is a bridge"""
    PL = plates(S, skip); out = []
    for U, pu in PL.items():
        h = pu['z0']; Ls = [L for L, pl in PL.items() if L != U and pl['z0'] < h - 1e-3 and pl['z1'] > h - 1e-3]
        if not Ls: continue
        support = union(*[section(PL[L], h - 0.002) for L in Ls]); foot = section(pu, h + 0.002)
        over = diff(foot, support); wide = opening(over, LIP / 2); wide2 = offset(wide, 0.003)
        rim = diff(offset(foot, 0.01), offset(foot, -0.01))                      # every wall of its underside
        T = pu['z1'] - pu['z0']; beside = [(None, diff(BOX, section(pu, pu['z1'] - 0.002)))]     # through: air all the way up
        if pu['face'] == 'front':                                              # its own pockets from underneath, each with its depth
            for dep in sorted({dep for dep, _ in pu['acc'] if dep < T - 1e-6}):
                beside.append((dep, diff(section(pu, h + dep + 0.002), section(pu, h + dep - 0.002))))
        for q in pos(diff(over, wide)):
            if ar(q) < MIN_A or not opening([q], NOISE) or inter([q], wide2): continue
            if sum(ar(x) for x in pos(inter(offset([q], 0.005), rim))) < 0.004 * 0.5: continue      # touching none of its walls: a bridge
            N = diff(diff(offset([q], 0.04), offset([q], 0.002)), foot)
            regs = [(dep, C, sum(ar(x) for x in pos(inter(N, C)))) for dep, C in beside]
            tot = sum(c for *_, c in regs); regs = [(dep, C) for dep, C, c in regs if tot > 0 and c >= 0.15 * tot]
            if not regs: continue
            parts = [[] for _ in regs]; left = [q]
            for r in np.arange(0.02, LIP + 0.2, 0.02):
                if not left: break
                for k, (dep, C) in enumerate(regs):
                    got = inter(left, offset(C, r))
                    if got: parts[k] = union(parts[k], got); left = diff(left, got)
            for k, (dep, C) in enumerate(regs):
                if not parts[k]: continue
                cut = diff(union(parts[k], inter(offset(parts[k], LAP), C)), support)   # (into the cut beside it, never into the support)
                out.append(dict(U=U, Ls=Ls, paths=cut, depth=dep, area=sum(ar(x) for x in pos(parts[k])), at=tuple(F(pos(parts[k])[0]).mean(0).round(2)), face=pu['face']))
    return out

def apply_overhangs(S, found):
    st = S['state']; SK = {k['id']: k for k in st['sketches']}; D = {d['id']: d for d in st['drawn']}; changed = set()
    for s in found:
        d = D[s['U']]
        for q in pos(s['paths']):
            if ar(q) < MIN_A: continue
            Q = simplify(np.vstack([F(q), F(q)[:1]]), 0.001)[:-1]
            kn = 'K%d' % (max(int(k['id'][1:]) for k in st['sketches'] if k['id'][1:].isdigit()) + 1)
            st['sketches'].append({'id': kn, 'name': '%s: trimmed back to the wall below' % s['U'], 'plane': dict(SK[d['sketch']]['plane']), 'closed': True,
                                   'points': [{'u': round(float(x), 4), 'v': round(float(y), 4), 'smooth': False} for x, y in Q]}); SK[kn] = st['sketches'][-1]
            hn = 'h%d' % (max([int(x['id'][1:]) for x in d['cuts'] if x['id'][1:].isdigit()] + [0]) + 1)
            d['cuts'].append({'id': hn, 'kind': 'pocket', 'from': s['face'], 'sketch': kn, 'depth': s.get('depth'),
                              'name': 'Trimmed back to the wall below (its underside stuck out %.3f mm² past %s: a slot under it)' % (s['area'], '/'.join(s['Ls']))})
            changed.add(s['U'])
    return changed
