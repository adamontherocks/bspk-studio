import json, math, sys
import numpy as np
sys.path.insert(0, '/Users/adam/BSPK/bspk-studio/tools/v4')
import params as P
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D = json.load(open('median.json')); rows = D['rows']
def shoulder(Y, Z, side):
    """the wrist's shoulder: where its surface (coming down from the peak) turns 45°; the radius of a circle fitted to 12 mm of outline there"""
    Y, Z = np.array(Y), np.array(Z)
    n = len(Y); i0 = np.argmax(Z)
    step = -1 if side == 'radial' else 1                  # walk from the peak toward the side (the outline runs anticlockwise from -pi)
    # find the walking direction that decreases Y for radial
    j = (i0 + step) % n
    if (Y[j] - Y[i0]) * (-1 if side == 'radial' else 1) < 0: step = -step
    pts, i, s = [], i0, 0.0
    while s < 60:
        k = (i + step) % n; s += math.hypot(Y[k] - Y[i], Z[k] - Z[i]); i = k; pts.append((Y[i], Z[i], s))
    pts = np.array(pts); ang = np.degrees(np.arctan2(-np.gradient(pts[:, 1]), np.abs(np.gradient(pts[:, 0])) + 1e-9))
    k45 = np.argmax(ang >= 45) if (ang >= 45).any() else len(ang) - 1
    s45 = pts[k45, 2]; sel = np.abs(pts[:, 2] - s45) <= 6
    y, z = pts[sel, 0], pts[sel, 1]; M = np.c_[2 * y, 2 * z, np.ones_like(y)]; c, *_ = np.linalg.lstsq(M, y ** 2 + z ** 2, rcond=None)
    return math.sqrt(c[2] + c[0] ** 2 + c[1] ** 2), (pts[k45, 0], pts[k45, 1])
out = {}
for k, (Y, Z) in D['shapes'].items():
    rr, pr = shoulder(Y, Z, 'radial'); ru, pu = shoulder(Y, Z, 'ulnar'); out[k] = (rr, ru, pr, pu)
    print('%-10s shoulders: radial R %4.1f at (%.1f, %.1f), ulnar R %4.1f at (%.1f, %.1f)' % (k, rr, pr[0], pr[1], ru, pu[0], pu[1]))
use = ['textbook', 'netter', 'diagram', 'histology']
print('median (4 carpal): radial R %.1f, ulnar R %.1f;  gray421 (watch level): radial R %.1f, ulnar R %.1f' % (
    np.median([out[k][0] for k in use]), np.median([out[k][1] for k in use]), out['gray421'][0], out['gray421'][1]))
# figure: all six, aligned at the back of the wrist's peak, with the median top and v4.2
fig, ax = plt.subplots(figsize=(15, 9.5))
cols = {'textbook': '#7a5c99', 'netter': '#2a7fbf', 'diagram': '#1a8f6f', 'histology': '#c0661a', 'graphic': '#999999', 'gray421': '#a0673a'}
for k, (Y, Z) in D['shapes'].items():
    Y, Z = np.array(Y), np.array(Z)
    ax.plot(np.r_[Y, Y[:1]], np.r_[Z, Z[:1]], color=cols[k], lw=2.6 if k == 'gray421' else 1.3, ls='--' if k == 'graphic' else '-',
            label={'gray421': "Gray Fig. 421, the watch's level (ends of radius and ulna)", 'graphic': 'carpal tunnel graphic (perspective: not used)'}.get(k, k + ' (carpus)'))
gy, gz = D['median_top']; ax.plot(gy, gz, color='k', lw=3, alpha=0.6, label='median top of the four carpal sections')
ya, za = P.U_APEX; ys = np.linspace(P.Y6, P.Y12, 300)
case = [(P.Y6, P.Z_TOP6), (P.Y_PK, P.Z_PK), (P.Y12, P.Z_TOP12), (P.Y12, P.zu(P.Y12))] + [(y, P.zu(y)) for y in ys[::-1]] + [(P.Y6, P.zu(P.Y6))]
c_ = np.array([(y - ya, z - za) for y, z in case + case[:1]]); ax.fill(c_[:, 0], c_[:, 1], color='#33456b', alpha=0.15); ax.plot(c_[:, 0], c_[:, 1], color='#33456b', lw=1.4, label='v4.2 (its underside peak on the wrist\'s)')
ax.set_aspect('equal'); ax.grid(alpha=0.2); ax.set_xlim(-50, 45); ax.set_ylim(-52, 22); ax.legend(loc='lower right', fontsize=9)
ax.set_xlabel('mm across a 7.5 in wrist (each section scaled to 190.5 round): radius, your 6 side <-   -> ulna, your 12 side;  0 = the back of the wrist\'s peak')
ax.set_title('Six wrist sections, all turned the same way (the back of the wrist up, the radius left) and aligned at the peak', loc='left')
plt.tight_layout(); plt.savefig('six_sections.png', dpi=80)
json.dump({k: v[:2] for k, v in out.items()}, open('shoulders.json', 'w'))
