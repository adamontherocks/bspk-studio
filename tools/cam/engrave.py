# Engraving on the Air: the sim's own text layout, cut with a V-bit (generic; any project). VISION.md: the production package (2026-11-30).
#
# Layout follows the sim exactly (sim/mechanism.js engrave(), index.html discFace()): 'text' (cap height measured off the H, centred
# on `at`, narrowed to maxw), 'pathtext' (along a loop: clockwise with the tops out, or anticlockwise with the tops in; spread to fit,
# or centred on the loop's first point), 'circle' (a ring), and the display discs' radial words. A bottom face is laid out as it's
# seen from below (x runs the other way), which is also how it sits on the machine once flipped.
#
# Cutting: V-carving. Each letter's centre line (its medial axis) is followed with the 30° V-bit, as deep at each point as makes the
# groove as wide as the stroke there (depth = (half-width - tip/2) / tan 15°), so a letter keeps its weight and its corners. Strokes
# narrower than the tip go at MIN_DEPTH (the groove is then the tip's width).
#
# The font file: Orbitron (SIL Open Font License) is the sim's face. Until tools/cam/fonts/ holds it, DIN Alternate Bold stands in and
# every program that engraves says so.
import math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, 'fonts')
STAND_IN = '/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf'
RES = 0.004            # mm per pixel for the medial axis
MIN_DEPTH = 0.04
MAX_DEPTH = 0.40

_fonts = {}

def font_for(family, weight):
    """(TTFont at that weight, path, stand-in?) for a family like '"Orbitron"' and a weight"""
    from fontTools.ttLib import TTFont
    fam = (family or '').strip().strip('"').strip("'")
    key = (fam, int(weight or 600))
    if key in _fonts: return _fonts[key]
    path = None
    if os.path.isdir(FONT_DIR):
        for fn in sorted(os.listdir(FONT_DIR)):
            if fn.lower().startswith(fam.lower().replace(' ', '')) and fn.lower().endswith(('.ttf', '.otf')): path = os.path.join(FONT_DIR, fn); break
    stand_in = path is None
    f = TTFont(path or STAND_IN)
    if 'fvar' in f:
        from fontTools.varLib import instancer
        axes = {a.axisTag: a for a in f['fvar'].axes}
        if 'wght' in axes:
            w = max(axes['wght'].minValue, min(axes['wght'].maxValue, key[1]))
            f = instancer.instantiateVariableFont(f, {'wght': w})
    _fonts[key] = (f, path or STAND_IN, stand_in)
    return _fonts[key]

def _flatten(pen_value, seg=24):
    """a RecordingPen's value -> closed polygons (lists of (x, y)) in font units"""
    polys, cur = [], []
    def q2(p0, p1, p2):
        return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
                for t in np.linspace(0, 1, seg + 1)[1:]]
    def c3(p0, p1, p2, p3):
        return [(((1 - t) ** 3) * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t * t * p2[0] + t ** 3 * p3[0],
                 ((1 - t) ** 3) * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t * t * p2[1] + t ** 3 * p3[1]) for t in np.linspace(0, 1, seg + 1)[1:]]
    for op, args in pen_value:
        if op == 'moveTo': cur = [args[0]]
        elif op == 'lineTo': cur.append(args[0])
        elif op == 'qCurveTo':
            pts = list(args); p0 = cur[-1]
            # TrueType implied on-curve points between consecutive off-curve points
            offs, end = pts[:-1], pts[-1]
            for i, c in enumerate(offs):
                nxt = end if i == len(offs) - 1 else ((c[0] + offs[i + 1][0]) / 2, (c[1] + offs[i + 1][1]) / 2)
                cur += q2(p0, c, nxt); p0 = nxt
        elif op == 'curveTo': cur += c3(cur[-1], *args)
        elif op in ('closePath', 'endPath'):
            if len(cur) >= 3: polys.append(cur)
            cur = []
    if len(cur) >= 3: polys.append(cur)
    return polys

class Face:
    def __init__(self, family, weight):
        self.f, self.path, self.stand_in = font_for(family, weight)
        self.gs = self.f.getGlyphSet(); self.cmap = self.f.getBestCmap(); self.upm = self.f['head'].unitsPerEm
        hhea = self.f['hhea']; self.asc, self.desc = hhea.ascent, hhea.descent
        self.capH = self.glyph_bbox('H')[3] or self.upm * 0.7

    def gname(self, ch): return self.cmap.get(ord(ch)) or self.cmap.get(ord('?'))
    def advance(self, ch): return self.f['hmtx'][self.gname(ch)][0]
    def outline(self, ch):
        from fontTools.pens.recordingPen import RecordingPen
        p = RecordingPen(); self.gs[self.gname(ch)].draw(p); return _flatten(p.value)
    def glyph_bbox(self, ch):
        pts = [q for poly in self.outline(ch) for q in poly]
        if not pts: return (0, 0, 0, 0)
        a = np.array(pts); return (a[:, 0].min(), a[:, 1].min(), a[:, 0].max(), a[:, 1].max())

def _glyphs(face, text, cap, spacing_em=0.0):
    """polygons of a line of text in mm: baseline 'middle' at y=0 (the sim's textBaseline), x from 0; returns polys, width"""
    k = cap / face.capH
    mid = (face.asc + face.desc) / 2 * k
    x = 0.0; polys = []
    sp = spacing_em * (face.upm * k)
    for ch in text:
        for poly in face.outline(ch):
            polys.append([(x + px * k, py * k - mid) for px, py in poly])
        x += face.advance(ch) * k + sp
    return polys, x

def _xf(polys, ox, oy, ang, sx=1.0, dx=0.0):
    c, s = math.cos(ang), math.sin(ang)
    return [[(ox + c * ((px + dx) * sx) - s * py, oy + s * ((px + dx) * sx) + c * py) for px, py in p] for p in polys]

def layout(items, bottom=False):
    """the sim's engraving items -> (glyph polygons in the face's own view, mm; notes). Text only; rings come back as strokes."""
    polys, strokes, notes = [], [], set()
    fx = (lambda x: -x) if bottom else (lambda x: x)
    for it in items:
        kind = it.get('kind')
        if kind == 'text':
            face = Face(it.get('font'), it.get('weight', 600)); notes.add(face.path)
            cap = it.get('cap') or (it.get('size', 1.5) * 0.7)
            g, w = _glyphs(face, it['text'], cap, it.get('spacing', 0.0))
            nr = it.get('narrow') if 0 < (it.get('narrow') or 0) < 1 else 1.0
            if (it.get('maxw') or 0) > 0: nr = min(nr, it['maxw'] / max(w - it.get('spacing', 0.0) * cap, 1e-9))
            ax, ay = fx(it['at'][0]), it['at'][1]
            polys += _xf(g, ax, ay, math.radians(it.get('angle', 0.0)), nr, -w / 2)
        elif kind == 'pathtext':
            face = Face(it.get('font'), it.get('weight', 600)); notes.add(face.path)
            Q = np.array([(fx(x), y) for x, y in it['pts']], float)
            area = 0.5 * np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1])
            want_ccw = bool(it.get('ccw'))
            if (area > 0) != want_ccw: Q = np.vstack([Q[:1], Q[1:][::-1]])
            ring = np.vstack([Q, Q[:1]]); seg = np.sqrt((np.diff(ring, axis=0) ** 2).sum(1)); L = np.r_[0, np.cumsum(seg)]; total = L[-1]
            def at(s0):
                t = s0 % total
                return np.array([np.interp(t, L, ring[:, 0]), np.interp(t, L, ring[:, 1])])
            cap = it.get('cap') or 0.65
            k = cap / face.capH
            chars = list(it['text']); ws = [face.advance(ch) * k for ch in chars]; natural = sum(ws)
            gap = max(0.0, (total - natural) / len(chars)) if it.get('fit') else it.get('spacing', 0.0) * face.upm * k
            s = it.get('start', 0.0) - ((natural + gap * (len(chars) - 1)) / 2 if it.get('align') == 'center' else 0.0)
            for ch, w in zip(chars, ws):
                c = at(s + w / 2); p0 = at(s); p1 = at(s + w)
                ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
                g, gw = _glyphs(face, ch, cap)
                polys += _xf(g, c[0], c[1], ang, 1.0, -gw / 2)
                s += w + gap
        elif kind == 'circle':
            cx, cy = fx(it['c'][0]), it['c'][1]; r = it['r']
            strokes.append({'pts': [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 181)], 'width': it.get('w', 0.12)})
        elif kind == 'disc-words':
            h = it['hand']; W = h['words']; R = it.get('R', 9.5); sgn = it.get('sgn', -1)
            face = Face(W.get('font'), W.get('weight', 500)); notes.add(face.path)
            r0 = W['r0'] if W.get('r0', 0) > 0 else R * 0.27; r1 = min(W['r1'], R) if W.get('r1', 0) > 0 else R - 0.6
            cap = W.get('cap') or 1.1; ind = h.get('indicator') or 0.0; labels = h.get('labels') or []
            out = math.cos(ind) > -1e-6
            for k_, txt in enumerate(labels):
                a = ind - sgn * 2 * math.pi * k_ / len(labels)
                g, w = _glyphs(face, str(txt), cap, W.get('spacing', 0.0))
                span = r1 - r0; sx = min(1.0, span / w) if w > 0 else 1.0
                x, y = r1 * math.cos(a), r1 * math.sin(a)
                if out: polys += _xf(g, x, y, a, sx, -w)          # reads outward from the hub, ending at r1
                else: polys += _xf(g, x, y, a + math.pi, sx, 0.0)  # reads inward from the rim, starting at r1
        else:
            notes.add(f'not engraved: {kind}')
    return polys, strokes, notes

# ---------------------------------------------------------------- V-carving

def _even_odd_mask(polys, x0, y0, nx, ny, res):
    from matplotlib.path import Path as MP
    m = np.zeros((ny, nx), bool)
    xs = x0 + (np.arange(nx) + 0.5) * res; ys = y0 + (np.arange(ny) + 0.5) * res
    for p in polys:
        a = np.array(p); i0 = max(0, int((a[:, 0].min() - x0) / res) - 1); i1 = min(nx, int((a[:, 0].max() - x0) / res) + 2)
        j0 = max(0, int((a[:, 1].min() - y0) / res) - 1); j1 = min(ny, int((a[:, 1].max() - y0) / res) + 2)
        if i0 >= i1 or j0 >= j1: continue
        X, Y = np.meshgrid(xs[i0:i1], ys[j0:j1])
        inside = MP(a).contains_points(np.c_[X.ravel(), Y.ravel()]).reshape(X.shape)
        m[j0:j1, i0:i1] ^= inside
    return m

def _trace(sk):
    """skeleton pixels -> polylines of (row, col), walking from ends and junctions, then any loops left"""
    pts = set(zip(*np.nonzero(sk)))
    nb = lambda p: [(p[0] + a, p[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and (p[0] + a, p[1] + b) in pts]
    deg = {p: len(nb(p)) for p in pts}
    used = set(); lines = []
    def edge_key(a, b): return (a, b) if a <= b else (b, a)
    for start in [p for p in pts if deg[p] != 2]:
        for n in nb(start):
            if edge_key(start, n) in used: continue
            line = [start, n]; used.add(edge_key(start, n)); prev, cur = start, n
            while deg.get(cur, 0) == 2:
                nxt = [q for q in nb(cur) if q != prev and edge_key(cur, q) not in used]
                if not nxt: break
                used.add(edge_key(cur, nxt[0])); prev, cur = cur, nxt[0]; line.append(cur)
            lines.append(line)
    for p in pts:                      # loops (an O's centre line): every pixel degree 2, none visited
        for n in nb(p):
            if edge_key(p, n) in used: continue
            line = [p, n]; used.add(edge_key(p, n)); prev, cur = p, n
            while True:
                nxt = [q for q in nb(cur) if q != prev and edge_key(cur, q) not in used]
                if not nxt: break
                used.add(edge_key(cur, nxt[0])); prev, cur = cur, nxt[0]; line.append(cur)
            lines.append(line)
    return lines

def vcarve(polys, strokes=(), tip=0.1, angle=30.0, res=RES):
    """glyph polygons (mm) -> toolpath lines [(N x 3: x, y, depth)] for a V-bit"""
    from skimage.morphology import medial_axis
    out = []
    ha = math.radians(angle / 2)
    if polys:
        a = np.vstack([np.array(p) for p in polys]); pad = 0.05
        x0, y0 = a[:, 0].min() - pad, a[:, 1].min() - pad; x1, y1 = a[:, 0].max() + pad, a[:, 1].max() + pad
        nx, ny = int((x1 - x0) / res) + 1, int((y1 - y0) / res) + 1
        mask = _even_odd_mask(polys, x0, y0, nx, ny, res)
        sk, dist = medial_axis(mask, return_distance=True)
        for line in _trace(sk):
            if len(line) < 2: continue
            rc = np.array(line, float)
            xy = np.c_[x0 + (rc[:, 1] + 0.5) * res, y0 + (rc[:, 0] + 0.5) * res]
            hw = dist[rc[:, 0].astype(int), rc[:, 1].astype(int)] * res
            dep = np.clip((hw - tip / 2) / math.tan(ha), MIN_DEPTH, MAX_DEPTH)
            pts = np.c_[xy, dep]
            out.append(_rdp3(pts, 0.004))
    for st in strokes:
        dep = max(MIN_DEPTH, min(MAX_DEPTH, (st['width'] / 2 - tip / 2) / math.tan(ha)))
        out.append(np.c_[np.array(st['pts']), np.full(len(st['pts']), dep)])
    return out

def _rdp3(p, eps):
    """Douglas-Peucker on (x, y, depth), keeping a point if dropping it moves the path or the depth by more than eps"""
    if len(p) < 3: return p
    keep = np.zeros(len(p), bool); keep[0] = keep[-1] = True
    stack = [(0, len(p) - 1)]
    while stack:
        i, j = stack.pop()
        a, b = p[i], p[j]; ab = b - a; L2 = float(ab @ ab)
        seg = p[i + 1:j]
        if not len(seg): continue
        t = np.clip(((seg - a) @ ab) / L2, 0, 1) if L2 > 0 else np.zeros(len(seg))
        d = np.linalg.norm(seg - (a + t[:, None] * ab), axis=1)
        k = int(np.argmax(d))
        if d[k] > eps: keep[i + 1 + k] = True; stack += [(i, i + 1 + k), (i + 1 + k, j)]
    return p[keep]
