import json, math
import numpy as np
T = json.load(open('gray421_trace.json')); cx, cy = T['cx'], T['cy']
P = np.array(T['pts'], float)
# wrist frame: Y across the wrist toward the ulna (image +x), Z up = dorsal (image +y, the extensors are at the bottom of Gray's figure)
Y, Z = P[:, 0] - cx, P[:, 1] - cy
th = np.arctan2(Z, Y); r = np.hypot(Y, Z)
o = np.argsort(th); th, r = th[o], r[o]
# robust: a circular median filter (removes the leader-line spikes and tendon nicks), then a low Fourier series
k = 7; rm = np.array([np.median(np.take(r, range(i - k, i + k + 1), mode='wrap')) for i in range(len(r))])
bad = np.abs(r - rm) > 0.06 * rm
thf, rf = th[~bad], r[~bad]
N = 6; A = np.column_stack([np.ones_like(thf)] + [f(n * thf) for n in range(1, N + 1) for f in (np.cos, np.sin)])
c, *_ = np.linalg.lstsq(A, rf, rcond=None)
tt = np.linspace(-math.pi, math.pi, 721)[:-1]; At = np.column_stack([np.ones_like(tt)] + [f(n * tt) for n in range(1, N + 1) for f in (np.cos, np.sin)])
rr = At @ c; Ys, Zs = rr * np.cos(tt), rr * np.sin(tt)
per = np.sum(np.hypot(np.diff(np.r_[Ys, Ys[:1]]), np.diff(np.r_[Zs, Zs[:1]])))
Wpx, Dpx = Ys.max() - Ys.min(), Zs.max() - Zs.min()
print('traced (px): width %.0f depth %.0f ratio %.3f perimeter %.0f; %d of %d points dropped as spikes' % (Wpx, Dpx, Dpx / Wpx, per, bad.sum(), len(r)))
# scale: keep Gray's shape, set depth/width to Kamolz 2004's 0.68 (controls, n=50), and the perimeter to Adam's 7.5 in
ratio_target, C = 0.68, 7.5 * 25.4
Zs2 = Zs * (ratio_target / (Dpx / Wpx))
per2 = np.sum(np.hypot(np.diff(np.r_[Ys, Ys[:1]]), np.diff(np.r_[Zs2, Zs2[:1]])))
s = C / per2; Yw, Zw = Ys * s, Zs2 * s
Wmm, Dmm = Yw.max() - Yw.min(), Zw.max() - Zw.min()
# the same shape at ANSUR II's mean man (176 mm) to check against the measured 5.6-5.9 x 3.8
s176 = 176.0 / per2
print('at 7.5 in (190.5): width %.1f, depth %.1f mm;  at the ANSUR II mean (176): width %.1f, depth %.1f (measured: 56-59 x 38)' % (Wmm, Dmm, (Ys.max() - Ys.min()) * s176, (Zs2.max() - Zs2.min()) * s176))
# put the wrist's dorsal apex at z 0 and fit two arcs to its dorsal surface, meeting level at the apex (the watch's back sits here)
iap = np.argmax(Zw); ya, za = Yw[iap], Zw[iap]
Yd, Zd = Yw - ya, Zw - za
def fit_side(sel):
    y, z = Yd[sel], Zd[sel]            # circle tangent level at the apex: z = -R + sqrt(R^2 - y^2)  ->  y^2 + z^2 + 2Rz = 0
    R = -np.sum((y ** 2 + z ** 2) * z) / (2 * np.sum(z * z))
    res = np.sqrt(y ** 2 + (z + R) ** 2) - R
    return R, np.abs(res).max()
dors = Zd > -12                          # the upper 12 mm of the wrist, under the watch and its lugs
for span in (20, 26, 32):
    Rr, er = fit_side(dors & (Yd < 0) & (Yd > -span)); Ru, eu = fit_side(dors & (Yd > 0) & (Yd < span))
    print('dorsal two-arc fit over +-%d mm: radial side R %.1f (err %.2f), ulnar side R %.1f (err %.2f)' % (span, Rr, er, Ru, eu))
print('dorsal apex %.1f mm toward the radius from the wrist centre (of a %.1f wide wrist)' % (-ya, Wmm))
# where the surface drops, side by side: height below the apex at +-10, 20, 26, 30 mm
for d in (10, 20, 26, 30):
    zr = np.interp(-d, Yd[(Zd > -25) & (Yd < 0)][::-1] if False else np.sort(Yd[(Zd > -25) & (Yd < 0)]), Zd[(Zd > -25) & (Yd < 0)][np.argsort(Yd[(Zd > -25) & (Yd < 0)])])
    zu = np.interp(d, np.sort(Yd[(Zd > -25) & (Yd > 0)]), Zd[(Zd > -25) & (Yd > 0)][np.argsort(Yd[(Zd > -25) & (Yd > 0)])])
    print('  %2d mm out: radial side %.1f below the apex, ulnar side %.1f' % (d, -zr, -zu))
json.dump({'Y': list(Yd), 'Z': list(Zd), 'width': Wmm, 'depth': Dmm, 'apex_offset': -ya}, open('wrist_7p5.json', 'w'))
