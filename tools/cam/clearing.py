# Clearing a job's parts with a chain of cutters (generic; any job). VISION.md: the production package (2026-11-30).
#
# The order a machinist would use, and why:
#   1. inside every part (pockets, windows, bores over 3.2): every cutter, largest first, each smaller one cutting only what the
#      bigger ones couldn't reach (rest machining), each only as deep as its flute and the 1/8" shank above it allow;
#   2. drilled holes (3.2 and under): helically, with the cutter that fits; deeper than a cutter reaches, milled as a pilot and
#      flagged to drill through by hand;
#   3. round the outside of every part last (the moat), down through the stock but for the tabs, so each part stays solid while
#      it's cut and comes free only on its tabs at the very end.
# What no cutter reaches is reported (where, how deep, how much), never silently left.
import math
import numpy as np
import pyclipper as pc
import paths as PA
from geo import P, F, union, diff, inter, offset, S
from tooling import SHANK

OVER = 0.10           # mm a through cut goes past the part's bottom (into the spoil board)
TAB_H = 0.6           # tab height
TAB_W = 1.0           # tab width (along the outline)

def specks_out(paths, min_area=0.0005):
    return [q for q in paths if abs(pc.Area(q)) / S / S >= min_area]

def band_air(m, s):
    """the air inside model m at depth s below its milled face (s past its thickness: the through air)"""
    T = m['T']
    if s > T: s = T
    for a, b, air in m['bands']:
        if a - 1e-9 < s <= b + 1e-9: return air
    return []

def tab_zones(m, n, W, at=None):
    """n small bridges straddling the part's outline, out across the moat (W wide); at: arc-length fractions, else even (gears: tooth tips)"""
    from shapely.geometry import LineString
    o = max([F(p) for p in m['outline']], key=lambda a: abs(pc.Area(P(a))))
    ring = np.vstack([o, o[:1]])
    seg = np.sqrt((np.diff(ring, axis=0) ** 2).sum(1)); s = np.r_[0, np.cumsum(seg)]; L = s[-1]
    c = o.mean(0)
    if m.get('gear'):
        # tooth tips: the vertices farthest out, n of them spread round
        rr = np.hypot(o[:, 0] - c[0], o[:, 1] - c[1]); tips = np.where(rr > rr.max() - 0.02)[0]
        picks = [tips[int(len(tips) * (k + 0.5) / n)] for k in range(n)] if len(tips) >= n else list(tips)
        pts = [o[i] for i in picks]
    else:
        fr = at or [(k + 0.5) / n for k in range(n)]
        pts = [np.array([np.interp(u * L, s, ring[:, 0]), np.interp(u * L, s, ring[:, 1])]) for u in fr]
    zones = []
    ccw = pc.Orientation(P(o))
    for p in pts:
        # square to the outline there: the chord across ±0.4 mm of outline, turned outward
        i = int(np.argmin(((o - p) ** 2).sum(1)))
        si = s[i]; a_ = np.array([np.interp((si - 0.4) % L, s, ring[:, 0]), np.interp((si - 0.4) % L, s, ring[:, 1])])
        b_ = np.array([np.interp((si + 0.4) % L, s, ring[:, 0]), np.interp((si + 0.4) % L, s, ring[:, 1])])
        t = b_ - a_; t = t / max(np.linalg.norm(t), 1e-9)
        v = np.array([t[1], -t[0]]) if ccw else np.array([-t[1], t[0]])          # outward: right of travel on an anticlockwise loop
        if m.get('gear'):                       # a tooth tip: straight out from the axis, from the tip only, narrow (no tooth space under it)
            v = (p - c) / max(np.linalg.norm(p - c), 1e-9)
            ln = LineString([tuple(p - v * 0.02), tuple(p + v * (W + 0.8))]).buffer(0.25, cap_style=2)
            zones.append(P(np.array(ln.exterior.coords)[:-1])); continue
        ln = LineString([tuple(p - v * 0.3), tuple(p + v * (W + 0.8))]).buffer(TAB_W / 2, cap_style=2)
        zones.append(P(np.array(ln.exterior.coords)[:-1]))
    return union(zones), pts

class Job:
    def __init__(self, models, stock_T, keepouts=(), moat_w=2.6, tabs=None):
        self.models = models; self.stock_T = stock_T; self.moat_w = moat_w
        self.keep = union([P([[x + (r + 0.6) * math.cos(a), y + (r + 0.6) * math.sin(a)] for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)])
                           for (x, y, r, *_rest) in keepouts]) if keepouts else []
        self.bodies = union(*[m['outline'] for m in models])
        self.tabs = {}
        for m in models:
            n = (tabs or {}).get(m['pid'], 3 if not m.get('gear') else 3)
            self.tabs[m['pid']], _ = tab_zones(m, n, moat_w)
        self.depth = max(m['T'] for m in models) + OVER

    def interior(self, s):
        """the air inside the parts at depth s, plus the bit of the moat beside it: where a pocket runs out to the part's edge in a
        wedge narrower than any cutter, the cutter comes at it from outside the edge (waste there anyway). Never below the tabs' top,
        so nothing is cut free early."""
        out = []
        for m in self.models:
            if s > m['T'] + OVER + 1e-9: continue
            air = band_air(m, s)
            if not air: continue
            out += air
            if s <= m['T'] - TAB_H + 1e-9:
                ring = diff(offset(m['outline'], self.moat_w), m['outline'])
                out += inter(ring, offset(air, 1.2))
        if not out: return []
        return diff(diff(union(out), diff(self.bodies, union(out))), self.keep)

    def moat(self, s):
        rings = []
        for m in self.models:
            if s > m['T'] + OVER + 1e-9: continue
            ring = diff(offset(m['outline'], self.moat_w), m['outline'])
            if s > m['T'] - TAB_H + 1e-9: ring = diff(ring, self.tabs[m['pid']])
            rings += ring
        if not rings: return []
        return diff(diff(union(rings), self.bodies), self.keep)

    def floors(self):
        fl = set()
        for m in self.models:
            for a, b, _ in m['bands']: fl.add(round(b, 4))
            fl.add(round(m['T'] + OVER, 4)); fl.add(round(m['T'] - TAB_H, 4))
        return sorted(fl)

def _cleared(swept, s):
    out = []
    for lst in swept:
        cand = [(sk, sw) for sk, sw in lst if sk >= s - 1e-9]
        if cand: out += min(cand, key=lambda t: t[0])[1]
    return union(out) if out else []

def clear(region, floors, tps, max_depth, label, report, matters=None, tabs=None):
    """clear region(s) (a function of depth) with the toolpaths' cutters in order, largest first. Appends to report['unreached']."""
    swept = []
    for k, tp in enumerate(tps):
        r = tp.tool['r']; flute = tp.tool.get('flute', 99.0)
        zs = PA.depth_levels(-max_depth, tp.fd['doc'], 0.0, extra=[-f for f in floors])
        mine = []; z_prev = 0.0; started = False
        tp.section(f'{label}: {tp.tool["label"]}')
        for z in zs:
            s = -z
            R = region(s)
            if not R: continue
            C = offset(R, -(r - PA.SKIM))
            if C and s > flute - 0.2 and tp.tool['d'] < SHANK - 1e-6:
                Rs = region(max(0.0, s - flute + 0.2))
                C = inter(C, offset(Rs, -(SHANK / 2 + 0.05))) if Rs else []
            if C and k > 0:
                cl = _cleared(swept, s)
                rest = specks_out(diff(R, offset(cl, -0.003)) if cl else R)
                C = inter(C, offset(rest, r + 0.05)) if rest else []
            C = specks_out(C, 1e-6) if C else []
            if not C: continue
            PA.pocket_level(tp, C, z_prev, z)
            mine.append((s, offset(C, r))); z_prev = z; started = True
        tp.up()
        swept.append(mine)
    for f in sorted(set(floors + [max_depth])):
        R = region(f)
        if not R: continue
        left = specks_out(diff(R, offset(_cleared(swept, f), -0.003)), 0.002)
        if left and matters is not None: left = specks_out(inter(left, matters), 0.002)     # only what touches a part matters
        if left and tabs:                                                                   # beside a tab: the nub a tab leaves, filed off
            nubs = specks_out(inter(left, offset(tabs, 0.35)), 0.002)
            if nubs:
                report.setdefault('tab_nubs', []).append({'where': label, 'depth': round(f, 3), 'mm2': round(sum(abs(pc.Area(q)) for q in nubs) / S / S, 4)})
            left = specks_out(diff(left, offset(tabs, 0.35)), 0.002)
        if left:
            a = sum(abs(pc.Area(q)) for q in left) / S / S
            c = F(max(left, key=lambda q: abs(pc.Area(q)))).mean(0)
            report.setdefault('unreached', []).append({'where': label, 'depth': round(f, 3), 'mm2': round(a, 4), 'at': [round(c[0], 2), round(c[1], 2)]})
    return swept

def drill(job, tps, report, z_top=0.0):
    """every drilled hole with the largest cutter that can helix it (or peck it if it's the cutter's size); deeper than reach -> pilot"""
    for m in job.models:
        for h in m['holes']:
            if not h['from_milled']:
                report.setdefault('other_face_holes', []).append({'part': m['pid'], 'at': [round(v, 2) for v in h['at']], 'd': h['d']}); continue
            d = h['d']; depth = (m['T'] + OVER) if h['through'] else h['depth']
            # start at the floor the hole opens from: the deepest band whose air holds the hole's centre (a pocket or a plate's well)
            s_floor = 0.0
            ctr = (int(round(h['at'][0] * S)), int(round(h['at'][1] * S)))
            for a, b, air in m['bands']:
                if b < depth - 1e-6 and any(pc.PointInPolygon(ctr, q) == 1 for q in air) and b > s_floor: s_floor = b
            z0 = z_top - s_floor
            cands = [tp for tp in tps if tp.tool['d'] <= d - 0.1 or abs(tp.tool['d'] - d) <= 0.04]
            if not cands:
                report.setdefault('holes_no_cutter', []).append({'part': m['pid'], 'd': d}); continue
            need = depth - s_floor
            reaching = [t for t in cands if t.tool.get('flute', 99.0) - 0.2 >= need or t.tool['d'] >= SHANK - 1e-6]
            tp = (max(reaching, key=lambda t: t.tool['d']) if reaching            # the largest that fits and reaches;
                  else max(cands, key=lambda t: (t.tool.get('flute', 99.0), t.tool['d'])))   # else the longest reach, as a pilot
            if h.get('seat') and h['seat'].get('d', 0) > d:
                sd = h['seat']['d']; sdep = h['seat']['depth']
                PA.bore(tp, h['at'], sd, z0 - sdep, z0)
            reach = tp.tool.get('flute', 99.0) - 0.2
            if need > reach and d < SHANK:
                report.setdefault('pilots', []).append({'part': m['pid'], 'at': [round(v, 2) for v in h['at']], 'd': d, 'milled_to': round(s_floor + reach, 2),
                                                        'needs': round(depth, 2), 'tool': tp.tool['id']})
                depth = s_floor + reach
            tp.section(f"{m['pid']}: hole Ø{d:g} from {s_floor:.2f} to {depth:.2f}")
            PA.bore(tp, h['at'], d, z_top - depth, z0)
