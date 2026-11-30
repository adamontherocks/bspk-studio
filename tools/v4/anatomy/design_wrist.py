import json, math, sys
import numpy as np
sys.path.insert(0, '/Users/adam/BSPK/bspk-studio/tools/v4')
import params as P
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D = json.load(open('median.json'))
# the design wrist (watch level, 7.5 in): the back as two arcs level at the peak, R 75 toward the radius, R 44 toward the ulna; shoulders R 20
RT6, RT12, RS = 75.0, 44.0, 20.0
C6, C12 = np.array([0, -RT6]), np.array([0, -RT12])
def shoulder_centre(C, RT, ang):          # a circle RS inside the top arc, touching it where the top arc's normal points at ang (deg)
    a = math.radians(ang); return C + (RT - RS) * np.array([math.cos(a), math.sin(a)])
# place the shoulders where the watch-level section turns 45° (Gray: radial (-33.3, -7.7), ulnar (24.6, -8.1))
def best_ang(C, RT, p45):
    best = None
    for a in np.arange(60, 150, 0.1) if p45[0] < 0 else np.arange(30, 120, 0.1):
        S_ = shoulder_centre(C, RT, a); q = S_ + RS * np.array([math.copysign(math.sqrt(0.5), p45[0]), math.sqrt(0.5)])
        e = np.hypot(*(q - np.array(p45)))
        if best is None or e < best[0]: best = (e, a, S_)
    return best
e6, a6, S6 = best_ang(C6, RT6, (-33.3, -7.7)); e12, a12, S12 = best_ang(C12, RT12, (24.6, -8.1))
print('design wrist: shoulders centred (%.1f, %.1f) and (%.1f, %.1f), R %.0f (miss %.1f / %.1f mm)' % (S6[0], S6[1], S12[0], S12[1], RS, e6, e12))
# bean lugs: inner edge = shoulder + GAP (concentric); big circle R1 at the pivot, small R2 at the pin; outer edge tangent to both
GAP, R1, R2, SPAN = 1.2, 3.5, 2.8, 48.0
ya, za = P.U_APEX
beans = {}
for k, Sc in ((6, S6), (12, S12)):
    L = P.LUG[k]; piv0 = np.array([L['yp'] - ya, L['zp'] - za]); Ri = RS + GAP
    a_p = math.atan2(*(piv0 - Sc)[::-1]); piv = Sc + (Ri + R1) * np.array([math.cos(a_p), math.sin(a_p)])
    a_b = a_p + math.radians(SPAN) * (1 if k == 6 else -1); pin = Sc + (Ri + R2) * np.array([math.cos(a_b), math.sin(a_b)])
    Ro = Ri + 2 * R1 + 9.0; d = np.linalg.norm(pin - piv); ra, rb = Ro - R1, Ro - R2
    aa = (ra ** 2 - rb ** 2 + d ** 2) / (2 * d); h = math.sqrt(max(ra ** 2 - aa ** 2, 0)); m = piv + aa * (pin - piv) / d; n = np.array([-(pin - piv)[1], (pin - piv)[0]]) / d
    O = min((m + h * n, m - h * n), key=lambda o: np.linalg.norm(o - Sc))
    beans[k] = dict(S=Sc, Ri=Ri, piv=piv, pin=pin, O=O, Ro=Ro, a_p=a_p, a_b=a_b)
    print('%2d bean: pivot (%.1f, %.1f) moved %.2f from v4.2\'s; pin (%.1f, %.1f); inner R %.1f, outer R %.1f' % (k, piv[0], piv[1], np.hypot(*(piv - piv0)), pin[0], pin[1], Ri, Ro))
fig, ax = plt.subplots(figsize=(16, 9.5))
for k, (Y, Z) in D['shapes'].items():
    if k == 'graphic': continue
    ax.plot(np.r_[Y, Y[:1]], np.r_[Z, Z[:1]], color='#a0673a', lw=2.0 if k == 'gray421' else 0.7, alpha=0.9 if k == 'gray421' else 0.45)
# design wrist outline (top two arcs + shoulders)
yy6 = np.linspace(-34, 0, 80); yy12 = np.linspace(0, 26, 80)
ax.plot(yy6, C6[1] + np.sqrt(RT6 ** 2 - yy6 ** 2), color='#1a8f6f', lw=2.4); ax.plot(yy12, C12[1] + np.sqrt(RT12 ** 2 - yy12 ** 2), color='#1a8f6f', lw=2.4)
t = np.linspace(0, 2 * math.pi, 200)
for Sc in (S6, S12): ax.plot(Sc[0] + RS * np.cos(t), Sc[1] + RS * np.sin(t), color='#1a8f6f', lw=1.2, ls='--')
# proposed case: v4.2 with its underside on the design wrist's top arcs
ys = np.linspace(P.Y6, P.Y12, 300)
def under(y): yy = y - ya; R = RT6 if yy <= 0 else RT12; return -R + math.sqrt(max(R ** 2 - yy ** 2, 0))
top = [(P.Y6 - ya, P.Z_TOP6 - za), (P.Y_PK - ya, P.Z_PK - za), (P.Y12 - ya, P.Z_TOP12 - za)]
case = top + [(y - ya, under(y)) for y in ys[::-1]]
c_ = np.array(case + case[:1]); ax.fill(c_[:, 0], c_[:, 1], color='#33456b', alpha=0.2); ax.plot(c_[:, 0], c_[:, 1], color='#33456b', lw=1.8)
gy, gz = np.meshgrid(np.linspace(-52, 45, 800), np.linspace(-30, 12, 400))
for k, b in beans.items():
    io = np.hypot(gy - b['O'][0], gz - b['O'][1]) <= b['Ro']; oi = np.hypot(gy - b['S'][0], gz - b['S'][1]) >= b['Ri']
    ang = np.arctan2(gz - b['S'][1], gy - b['S'][0]); a0, a1 = sorted((b['a_p'], b['a_b'])); sw = (ang >= a0) & (ang <= a1)
    bean = (io & oi & sw) | (np.hypot(gy - b['piv'][0], gz - b['piv'][1]) <= R1) | (np.hypot(gy - b['pin'][0], gz - b['pin'][1]) <= R2)
    ax.contourf(gy, gz, bean.astype(float), levels=[0.5, 1.5], colors=['#c0661a'], alpha=0.5); ax.contour(gy, gz, bean.astype(float), levels=[0.5], colors=['#8a4512'], linewidths=1.5)
    ax.plot(*b['piv'], 'o', color='#4a2206'); ax.plot(*b['pin'], 'o', color='#4a2206')
ax.set_aspect('equal'); ax.grid(alpha=0.2); ax.set_xlim(-50, 42); ax.set_ylim(-28, 22)
ax.set_xlabel('mm across a 7.5 in wrist: radius, your 6 side <-   -> ulna, your 12 side;  0 = the back of the wrist\'s peak')
ax.set_title('Proposal: the design wrist (green: back R 75 / R 44, shoulders R 20), the case on it, symmetric bean lugs (R 3.5 at the case, R 2.8 at the strap)', loc='left', fontsize=10)
plt.tight_layout(); plt.savefig('proposal_v43.png', dpi=82)
json.dump({'RT6': RT6, 'RT12': RT12, 'RS': RS, 'S6': list(S6), 'S12': list(S12), 'GAP': GAP, 'R1': R1, 'R2': R2, 'SPAN': SPAN,
           'beans': {k: {kk: (list(v) if hasattr(v, '__len__') else v) for kk, v in b.items()} for k, b in beans.items()}}, open('design_wrist.json', 'w'), indent=1)
