# Cut simulation and checks for Air programs (generic; any job). VISION.md: the production package (2026-11-30).
#
# A height map of the stock (one height per cell, RES apart) is swept by every move in order, the cutter's true shape (flat, ball,
# V with its tip). What it catches, before Hudson ever loads a program:
#   crash   - a rapid (G0) passing through material
#   shank   - the 1/8" shank (above the flute) touching material: the cutter can't reach that deep there
#   fixture - cutting deeper into the fixture than the through-cut allowance
#   keepout - a clamp screw head or dowel pin in the cutter's path
# and, against the part's own floors (a target height map), gouges (cut below a floor) and stock left (above a floor), with where.
import math
import numpy as np

RES = 0.02

class Stock:
    def __init__(self, x0, y0, x1, y1, z_top=0.0, z_bottom=-3.175, res=RES, allow=0.3):
        self.res = res; self.x0, self.y0 = x0, y0
        self.nx = int(math.ceil((x1 - x0) / res)); self.ny = int(math.ceil((y1 - y0) / res))
        self.h = np.full((self.ny, self.nx), float(z_top))
        self.z_top, self.z_bottom, self.allow = z_top, z_bottom, allow
        self.keepouts = []            # (x, y, r, z_top, label)
        self.events = []              # (kind, move index, x, y, z, detail)
        self.xs = x0 + (np.arange(self.nx) + 0.5) * res
        self.ys = y0 + (np.arange(self.ny) + 0.5) * res

    def window(self, xa, ya, xb, yb, R):
        i0 = max(0, int((min(xa, xb) - R - self.x0) / self.res)); i1 = min(self.nx, int((max(xa, xb) + R - self.x0) / self.res) + 2)
        j0 = max(0, int((min(ya, yb) - R - self.y0) / self.res)); j1 = min(self.ny, int((max(ya, yb) + R - self.y0) / self.res) + 2)
        return i0, i1, j0, j1

    @staticmethod
    def profile(tool, rho):
        """height of the cutter's surface above its tip at radius rho (inf outside it)"""
        r = tool['d'] / 2
        if tool['kind'] == 'flat': z = np.where(rho <= r, 0.0, np.inf)
        elif tool['kind'] == 'ball': z = np.where(rho <= r, r - np.sqrt(np.clip(r * r - rho * rho, 0, None)), np.inf)
        else:
            tr = tool.get('tip', 0.0) / 2; ha = math.radians(tool.get('angle', 30.0) / 2)
            z = np.where(rho <= r, np.clip(rho - tr, 0, None) / math.tan(ha), np.inf)
        return z

    def sweep(self, tool, a, b, rapid=False, idx=0, shank=3.175):
        xa, ya, za = a; xb, yb, zb = b
        R = max(tool['d'], shank) / 2 + self.res
        i0, i1, j0, j1 = self.window(xa, ya, xb, yb, R)
        if i0 >= i1 or j0 >= j1: return
        X, Y = np.meshgrid(self.xs[i0:i1], self.ys[j0:j1])
        dx, dy = xb - xa, yb - ya; L2 = dx * dx + dy * dy
        if L2 < 1e-12:
            t = np.zeros_like(X)
        else:
            t = np.clip(((X - xa) * dx + (Y - ya) * dy) / L2, 0, 1)
        cx = xa + t * dx; cy = ya + t * dy
        rho = np.hypot(X - cx, Y - cy)
        ztip = za + t * (zb - za)
        if L2 < 1e-12: ztip = np.full_like(X, min(za, zb))
        if tool['kind'] == 'flat' and L2 >= 1e-12:
            # exact lower envelope for a flat cutter along a sloped move: lowest z over the stretch of the move within r of the cell
            L = math.sqrt(L2); r = tool['d'] / 2
            perp = np.abs((X - xa) * dy - (Y - ya) * dx) / L
            tc = ((X - xa) * dx + (Y - ya) * dy) / L2
            hh = np.sqrt(np.clip(r * r - perp * perp, 0, None)) / L
            tlo = np.clip(tc - hh, 0, 1); thi = np.clip(tc + hh, 0, 1)
            ztip = np.minimum(za + tlo * (zb - za), za + thi * (zb - za))
            inside = (perp <= r) & (tc + hh >= 0) & (tc - hh <= 1)
            cut = np.where(inside, ztip, np.inf)
        elif L2 >= 1e-12 and abs(zb - za) > 1e-9:
            # a ball or V cutter on a sloped move: the lowest of its surface over several points along the move (the nearest point
            # alone under-cuts beside a steep stretch, and a later straight retract would then read as a crash)
            cut = ztip + self.profile(tool, rho)
            for tt in np.linspace(0, 1, 9):
                px_, py_ = xa + tt * dx, ya + tt * dy
                cut = np.minimum(cut, za + tt * (zb - za) + self.profile(tool, np.hypot(X - px_, Y - py_)))
        else:
            cut = ztip + self.profile(tool, rho)
        H = self.h[j0:j1, i0:i1]
        # shank: material above the flute, within the shank's radius, at the closest point
        top_of_flute = ztip + tool.get('flute', 99.0)
        shank_hit = (rho <= shank / 2) & (H > top_of_flute + 0.01)
        if shank_hit.any():
            k = np.argmax(np.where(shank_hit, H - top_of_flute, -np.inf))
            self.events.append(('shank', idx, float(X.flat[k]), float(Y.flat[k]), float(H.flat[k]),
                                f"shank touches material {float((H - top_of_flute).flat[k]):.2f} above the flute"))
        hit = cut < H - 1e-4
        if rapid and hit.any():
            k = np.argmax(np.where(hit, H - cut, -np.inf))
            self.events.append(('crash', idx, float(X.flat[k]), float(Y.flat[k]), float(cut.flat[k]), f"rapid through {float((H - cut).flat[k]):.3f} of material"))
        if hit.any():
            np.minimum(H, cut, out=H)
            zmin = float(np.min(np.where(hit, cut, np.inf)))
            if zmin < self.z_bottom - self.allow - 1e-6:
                self.events.append(('fixture', idx, xb, yb, zmin, f"cuts {self.z_bottom - zmin:.2f} into the fixture (allowed {self.allow:.2f})"))
        for (kx, ky, kr, kz, lab) in self.keepouts:
            # nearest approach of the move's centre line to the keep-out's axis, and the cutter's lowest point there
            if L2 < 1e-12: d = math.hypot(xa - kx, ya - ky); zt = min(za, zb)
            else:
                tt = max(0, min(1, ((kx - xa) * dx + (ky - ya) * dy) / L2)); d = math.hypot(xa + tt * dx - kx, ya + tt * dy - ky); zt = za + tt * (zb - za)
            if d < kr + tool['d'] / 2 and zt < kz:
                self.events.append(('keepout', idx, kx, ky, zt, f"{lab}: cutter within {d - kr:.2f} of it, {kz - zt:.2f} below its top"))

    def run(self, tp, start=None):
        """sweep one toolpath's moves in order"""
        p = start
        for i, (c, x, y, z, f) in enumerate(tp.moves):
            q = (x, y, z)
            if p is not None: self.sweep(tp.tool, p, q, rapid=(c == 0), idx=i)
            p = q
        return p

    def compare(self, target, tol=0.02):
        """target: height map like h (nan = don't care). Returns gouge and left areas (mm²) and the worst of each"""
        d = self.h - target
        ok = ~np.isnan(target)
        gouge = ok & (d < -tol); left = ok & (d > tol)
        a = self.res ** 2
        return {'gouge_mm2': float(gouge.sum() * a), 'gouge_max': float(-np.nanmin(np.where(gouge, d, 0))) if gouge.any() else 0.0,
                'left_mm2': float(left.sum() * a), 'left_max': float(np.nanmax(np.where(left, d, 0))) if left.any() else 0.0,
                'gouge_mask': gouge, 'left_mask': left}

    def summary(self):
        kinds = {}
        for e in self.events: kinds.setdefault(e[0], []).append(e)
        return {k: {'count': len(v), 'first': v[0][5], 'at': [round(v[0][2], 2), round(v[0][3], 2)]} for k, v in kinds.items()}

    def render(self, path, title='', overlays=(), marks=None):
        import matplotlib; matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        from matplotlib.colors import LightSource
        h = self.h
        ls = LightSource(azdeg=315, altdeg=40)
        span = max(1e-6, self.z_top - min(float(h.min()), self.z_bottom))
        rgb = ls.shade(h, cmap=plt.cm.bone, vert_exag=6.0 / self.res / 50, blend_mode='soft', vmin=self.z_top - span, vmax=self.z_top)
        W = 8.0; Hh = W * self.ny / self.nx
        fig, ax = plt.subplots(figsize=(W, max(3.0, Hh)), dpi=170)
        ax.imshow(rgb, origin='lower', extent=(self.x0, self.x0 + self.nx * self.res, self.y0, self.y0 + self.ny * self.res), interpolation='nearest')
        for xy, kw in overlays: ax.plot(xy[:, 0], xy[:, 1], **kw)
        if marks:
            for (x, y, txt, col) in marks:
                ax.plot([x], [y], 'o', ms=5, mfc='none', mec=col, mew=1.5); ax.annotate(txt, (x, y), xytext=(4, 4), textcoords='offset points', fontsize=6, color=col)
        ax.set_title(title, fontsize=8); ax.set_xlabel('X mm', fontsize=7); ax.set_ylabel('Y mm', fontsize=7); ax.tick_params(labelsize=6)
        ax.set_aspect('equal'); fig.tight_layout(); fig.savefig(path); plt.close(fig)
