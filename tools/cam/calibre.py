# HEMISTICH calibre No. 001: the production package (the v3.3 calibre, delrin first). VISION.md: the production package (2026-11-30).
#
#   python3 tools/cam/calibre.py [--report shop_report.json] [--material delrin|brass] [--jobs J01,J05,...] [--nosim]
#
# Writes packages/hemistich-calibre-001/jobs/<job>/ : <job>.nc (the program), <job>-sim.png (the simulated cut), <job>.json (what was
# checked, times, flags). The shop report (Hudson's measured bits, stock thicknesses, fits) overrides the defaults; without it the
# programs use the catalogue numbers and say so.
#
# Workholding (one system for every flat job):
#   - J01 makes a FIXTURE PLATE: 1/2" MDF (or HDPE), FIX_W x FIX_H, pushed into the Air's L-bracket at Anchor 1 and held with the
#     top clamps. It's faced flat, then every job's dowel-pin holes (1/8", pecked with the 1/8" end mill, so a 1/8" pin slips in
#     snug) and screw pilots are cut in it, true to the machine. It stays on the machine for the whole package.
#   - Each job's blank sits at its own place on the fixture (scribed by J01). A job's program origin is its blank's front-left corner
#     (Anchor 1 + the blank's offset): the Air's Auto Z Probe then touches the blank, not the fixture.
#   - Blanks are held by #4 pan-head wood screws through clearance holes in their waste, into the fixture's pilots. The first op of a
#     job drills those holes while top clamps hold the blank; the program pauses (M600) to screw it down and take the clamps off.
#   - D1's flip: two 1/8" dowel pins, symmetric about the blank's centre line, through the blank into the fixture. Turn the blank over
#     left to right and it drops back onto the same pins: the second side is registered to the first within the pins' fit.
import argparse, json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import numpy as np
import parts as PT, clearing as CL, paths as PA, tooling as TL, sim, post, engrave as EN, job as JB
from geo import F, P, union, offset

PKG = 'hemistich-calibre-001'
OUT = os.path.join(ROOT, 'packages', PKG)
SCENE = os.path.join(ROOT, 'sim', 'projects', 'v3-3.json')
SIMD = os.path.join(HERE, 'data', 'v3-3-calibre-sim.json')

# The fixture: one of Adam's 1/2" MDF craft boards (eBay, three of 6.5 x 8.5 x 1/2 in, 2026-11-30), 8.5" along X. The shop
# report's 'fixture' {W, H, T} (measured) overrides these.
FIX_W, FIX_H, FIX_T = 215.9, 165.1, 12.7
FACE_Y = 12.0          # the top clamps hold the board's front and back edges: facing stays this far in from both
CLAMPS = [(120.0, -3.0, 30.0, 8.0), (178.0, -3.0, 30.0, 8.0), (40.0, FIX_H - 5.0, 30.0, 8.0), (150.0, FIX_H - 5.0, 30.0, 8.0)]   # (x, y, w, h)
PIN_D = 3.175          # 1/8" steel dowel pins, 1/2" long
SCREW = dict(clear=3.4, pilot=2.0, head_r=2.9, head_h=2.4, label='#4 pan-head wood screw (3/4" for D1, 1/2" for 1/8" sheet, 3/8" for 1/16" sheet)')

# where each blank sits on the fixture: front-left corner (x, y) in fixture coordinates, and its size. All inside the faced band.
# Planned for the jobs still to come: the 1/8" sheet at (100, 16), the 1/16" sheet at (14, 90), the fit coupon at (130, 90).
BLANKS = {
    'D1':  dict(x=14.0, y=16.0, W=76.0, H=58.0, T=9.525, stock='3/8" (9.525) black delrin'),
}

def fix_dims(report):
    f = (report or {}).get('fixture') or {}
    return (float(f.get('W') or FIX_W), float(f.get('H') or FIX_H), float(f.get('T') or FIX_T))

def d1_holds():
    b = BLANKS['D1']; xc, yc = b['W'] / 2, b['H'] / 2
    pins = [(xc - 33.0, yc), (xc + 33.0, yc)]
    screws = [(xc + sx * 33.0, yc + sy * 23.5) for sx in (-1, 1) for sy in (-1, 1)]
    return pins, screws

def keepouts(pins, screws, T):
    return [(x, y, SCREW['head_r'], SCREW['head_h'], 'screw head') for x, y in screws] + [(x, y, PIN_D / 2, -2.5, 'dowel pin') for x, y in pins]

def origin_text(name):
    b = BLANKS[name]
    return (f"the blank's front-left corner: Anchor 1 + X {b['x']:.1f}, Y {b['y']:.1f} (the fixture's corner sits in the L-bracket at Anchor 1). "
            f"Z0 = the blank's top (Auto Z Probe)")

# ---------------------------------------------------------------- J01: the fixture plate

def j01(material, report, outdir, simulate=True):
    """face the MDF, cut every job's pin holes and screw pilots, scribe each blank's outline"""
    W, H, Tf = fix_dims(report)
    t = {tid: JB.make_tp(tid, i + 1, material, report, f'J01 {tid}') for i, tid in enumerate(['F3', 'F2', 'V30'])}
    F3, F2, V = t['F3'], t['F2'], t['V30']
    # the fixture is MDF: feeds as for delrin are gentle for it. Faced across its whole width, between the clamps' edges.
    F3.section(f'face the fixture flat, 0.5 off, {FACE_Y:.0f} in from the clamped front and back edges'); PA.face(F3, 0, FACE_Y, W, H - FACE_Y, 0.5)
    holes = []
    pins, screws = d1_holds(); b = BLANKS['D1']
    for x, y in pins: holes.append(('pin', b['x'] + x, b['y'] + y))
    for x, y in screws: holes.append(('screw', b['x'] + x, b['y'] + y))
    F3.section('dowel-pin holes, 1/8", 6 deep')
    for kind, x, y in holes:
        if kind == 'pin': PA.bore(F3, (x, y), PIN_D, -0.5 - 6.0, -0.5)
    F2.section('screw pilots, 2.0, 7.5 deep (the 2 mm cutter reaches 7.8; the screw cuts its own way on)')
    for kind, x, y in holes:
        if kind == 'screw': PA.bore(F2, (x, y), SCREW['pilot'], -0.5 - 7.5, -0.5)
    V.section('scribe each blank outline, a notch at its front-left corner')
    lines = []
    for name, bb in BLANKS.items():
        x0, y0, x1, y1 = bb['x'], bb['y'], bb['x'] + bb['W'], bb['y'] + bb['H']
        lines.append(np.array([[x0, y0, 0.15], [x1, y0, 0.15], [x1, y1, 0.15], [x0, y1, 0.15], [x0, y0, 0.15]]))
        lines.append(np.array([[x0 + 4, y0, 0.15], [x0, y0 + 4, 0.15]]))
    PA.vcarve(V, [np.c_[l[:, 0], l[:, 1], l[:, 2]] for l in lines], z_top=-0.5)
    prog = [F3, F2, V]
    jd = dict(id='J01', title=f'HEMISTICH calibre No. 001 · J01 · the fixture plate', package=PKG,
              stock_text=f'1/2" MDF board, {W:.1f} x {H:.1f}', origin_text="the fixture's front-left corner, in the L-bracket at Anchor 1. Z0 = the fixture's top (Auto Z Probe)")
    keep = [(x + h / 2 + k * (w - h) / 4, y + h / 2, h / 2, 20.0, 'top clamp') for (x, y, w, h) in CLAMPS for k in range(5)]   # each bar as 5 discs
    rep = _finish(jd, prog, outdir, (W, H, Tf), simulate, keep=keep, res=0.05)
    _sheet_j01(outdir, rep, report)
    return rep

# ---------------------------------------------------------------- J05 / J06: the main plate, both faces

def j05(J, material, report, outdir, simulate=True):
    """D1 side A: clamped, drill its pin and screw holes, pause to pin and screw it down, engrave the wrist face (mirrored)"""
    b = BLANKS['D1']; T = b['T']; pins, screws = d1_holds()
    F3 = JB.make_tp('F3', 1, material, report, 'J05 F3'); V = JB.make_tp('V30', 2, material, report, 'J05 V30')
    F3.section('dowel-pin holes through the blank (onto the fixture\'s pin holes)')
    for x, y in pins: PA.bore(F3, (x, y), PIN_D, -T - 0.3)
    F3.section('screw clearance holes in the corners')
    for x, y in screws: PA.bore(F3, (x, y), SCREW['clear'], -T - 0.3)
    m = PT.plate_model(J, 'D1')
    # the wrist face as seen from below (x the other way), centred on the blank: after the flip it lands on side B's layout
    polys, strokes, notes = EN.layout(m['engrave']['other'], bottom=True)
    lines = EN.vcarve(polys, strokes)
    xc, yc = b['W'] / 2, b['H'] / 2
    lines = [np.c_[xc + l[:, 0], yc + l[:, 1], l[:, 2]] for l in lines]
    V.section("engrave the wrist face: the bearing rings' words, BSPK, No. 001"); PA.vcarve(V, lines)
    prog = [F3, ('pause', 'PAUSE: push the two 1/8 in. dowel pins down through the blank into the fixture, drive the 4 screws, take the top clamps off, then Resume'), V]
    jd = dict(id='J05', title='HEMISTICH calibre No. 001 · J05 · main plate (D1), side A: the wrist face', package=PKG,
              stock_text=f'{b["W"]:.0f} x {b["H"]:.0f} x {b["stock"]}', origin_text=origin_text('D1'), notes=[f'font: {n}' for n in notes])
    rep = _finish(jd, prog, outdir, (b['W'], b['H'], T), simulate, keep=(), res=0.02)
    _sheet_j05(J, outdir, rep, report)
    return rep

def j06(J, material, report, outdir, simulate=True):
    """D1 side B: turned over left to right onto the pins, screwed down; everything from the top, cut out on tabs"""
    b = BLANKS['D1']; pins, screws = d1_holds()
    m = PT.plate_model(J, 'D1')
    placed = [PT.placed(m, b['W'] / 2, b['H'] / 2)]
    jd = dict(id='J06', title='HEMISTICH calibre No. 001 · J06 · main plate (D1), side B: everything else', package=PKG,
              stock=(b['W'], b['H'], b['T']), models=placed, keepouts=keepouts(pins, screws, b['T']),
              stock_text=f'the J05 blank, turned over left to right onto the pins', origin_text=origin_text('D1'),
              tools={'inside': ['F3', 'F2', 'F1', 'F05'], 'holes': ['F2', 'F1', 'F05'], 'outside': ['F3', 'F05']}, tabs={'D1': 4})
    rep, prog = JB.build(jd, outdir, material, report)
    _sheet_j06(J, outdir, rep, report)
    return rep

# ---------------------------------------------------------------- setup sheets

def _d1_outlines(J, seen_from_below):
    from geo import F as _F
    b = BLANKS['D1']; m = PT.plate_model(J, 'D1'); s = -1 if seen_from_below else 1
    return [np.c_[b['W'] / 2 + s * _F(p)[:, 0], b['H'] / 2 + _F(p)[:, 1]] for p in m['outline']]

def _sheet_j01(outdir, rep, report):
    import sheets as SH
    W, H, _ = fix_dims(report); pins, screws = d1_holds()
    blanks = [np.array([[bb['x'], bb['y']], [bb['x'] + bb['W'], bb['y']], [bb['x'] + bb['W'], bb['y'] + bb['H']], [bb['x'], bb['y'] + bb['H']]]) for bb in BLANKS.values()]
    b = BLANKS['D1']
    SH.sheet(os.path.join(outdir, 'J01-setup.png'), {'id': 'J01', 'title': 'J01 · The fixture plate', 'sub': 'cut once; it stays on the machine for the whole package'},
             (W, H), {'x': 0, 'y': 0, 'W': W, 'H': H, 'label': f'1/2" MDF board, {W:.0f} x {H:.0f} (8.5" along X)'},
             parts=blanks, pins=[(b['x'] + x, b['y'] + y) for x, y in pins], screws=[(b['x'] + x, b['y'] + y) for x, y in screws],
             clamps=CLAMPS, tools=rep['tools'],
             steps=['Mount the L-bracket at Anchor 1 (Makera manual: two 4 mm dowel pins, three M5 screws).',
                    "Measure the board: width, depth, and thickness at the corners. Write them on the shop report (fixture).",
                    "Lay the board on the bed, 8.5\" side along X. Push its front-left corner into the bracket. Clamp it with the four top clamps on its front and back edges where the sheet shows (hatched), no more than 8 mm onto the board.",
                    "In the controller: work origin = Anchor 1, offsets 0, 0. Tick Auto Z Probe.",
                    f"Fit T1 (1/8\" end mill) when asked. Run. It faces the board 0.5 flat, {FACE_Y:.0f} mm in from the clamped edges, then pecks the dowel-pin holes.",
                    "T2 (2 mm) drills the screw pilots. T3 (V-bit) scribes each job's blank outline with a notch at its front-left corner.",
                    "Vacuum. Leave the board clamped for every job that follows. If it ever comes off, re-run this job on a fresh board."],
             checks=['A 1/8" dowel pin slides into each pin hole by hand with no shake.', 'The faced top is flat: no ridge where the passes meet (run a fingernail across).'],
             sim_png=os.path.join(outdir, 'J01-sim.png'), note='The board is the sacrificial base: through cuts go 0.1 into it. Three came in the pack, so there are spares.')

def _sheet_j05(J, outdir, rep, report):
    import sheets as SH
    W, H, _ = fix_dims(report); b = BLANKS['D1']; pins, screws = d1_holds()
    SH.flip_diagram(os.path.join(outdir, 'D1-flip.png'), 'Main plate (D1): the flip from side A to side B', b['W'], b['H'], pins, _d1_outlines(J, True), _d1_outlines(J, False))
    SH.sheet(os.path.join(outdir, 'J05-setup.png'), {'id': 'J05', 'title': 'J05 · Main plate (D1), side A: the wrist face', 'sub': '3/8" delrin blank; pinned and screwed for the flip'},
             (W, H), {'x': b['x'], 'y': b['y'], 'W': b['W'], 'H': b['H'], 'label': f"{b['W']:.0f} x {b['H']:.0f} x 3/8\" black delrin"},
             parts=_d1_outlines(J, True), pins=pins, screws=screws, clamps=[(20, -3, 14, 7), (42, -3, 14, 7), (20, b['H'] - 4, 14, 7), (42, b['H'] - 4, 14, 7)], tools=rep['tools'],
             steps=["Measure the blank's thickness at its four corners; write the smallest on the shop report.",
                    'Set the blank in its scribed outline on the fixture, notch at the front-left. Clamp it with four top clamps on its front and back edges (hatched), clear of the corners.',
                    f"Work origin = Anchor 1 + X {b['x']:.1f}, Y {b['y']:.1f}. Tick Auto Z Probe (it touches the blank).",
                    'Run. T1 (1/8" end mill) pecks the two pin holes and drills the four corner screw holes.',
                    'PAUSE: push the two 1/8" dowel pins down through the blank into the fixture. Drive the four #4 x 3/4" screws snug. Take the clamps off. Resume.',
                    "T2 (V-bit) engraves the wrist face: the four bearing rings' words, BSPK, No. 001. It reads correctly from where you stand.",
                    'Leave everything in place if J06 follows now; otherwise unscrew, lift the blank off the pins, and keep the pins with it.'],
             checks=['The engraving is crisp and the rings sit evenly round where the bearings will go.', "The pins are flush or below the blank's top."],
             sim_png=os.path.join(outdir, 'J05-sim.png'))

def _sheet_j06(J, outdir, rep, report):
    import sheets as SH
    W, H, _ = fix_dims(report); b = BLANKS['D1']; pins, screws = d1_holds()
    pil = rep.get('pilots', [])
    SH.sheet(os.path.join(outdir, 'J06-setup.png'), {'id': 'J06', 'title': 'J06 · Main plate (D1), side B: everything else', 'sub': 'the J05 blank turned over left to right onto the pins'},
             (W, H), {'x': b['x'], 'y': b['y'], 'W': b['W'], 'H': b['H'], 'label': 'the J05 blank, side B up'},
             parts=_d1_outlines(J, False), pins=pins, screws=screws, tools=rep['tools'],
             steps=['Unscrew the four screws. Lift the blank off; the pins stay in the fixture.',
                    'Turn the blank over LEFT TO RIGHT (see the flip diagram): the corner notch goes from front-left to front-right. Brush the fixture clean first: a chip under the blank tilts it.',
                    'Drop the blank over the pins. Drive the four screws snug.',
                    f"Same work origin as J05 (Anchor 1 + X {b['x']:.1f}, Y {b['y']:.1f}). Tick Auto Z Probe: it now touches side B.",
                    "Run. T1 (1/8\") clears the big pockets and cuts the outline down to the tabs; T2, T3 and T4 clean up what the bigger bits couldn't reach. Vacuum between bits if chips pile up.",
                    f"After the program: {len(pil)} tap holes are milled only part way (no bit reaches through). Drill them through by hand: Ø1.25 for M1.6, Ø1.6 for M2, then tap.",
                    'Cut the four tabs with a flush cutter, file the nubs flush, deburr every edge with a scraper.'],
             checks=['A 3 x 6 bearing presses into each seat with thumb pressure (after the coupon has set the fit).', 'The engraving on the wrist face is centred in its rings around the bearing bores.'],
             sim_png=os.path.join(outdir, 'J06-sim.png'),
             note="The hour-wheel window's bottom corners (the wrist side) come out about R1.0, not R0.25: only the 1/8\" bit's shank fits down that 3.9-wide window. Adam to decide: keep, or give the window R1.05 corners like the worm window.")

# ---------------------------------------------------------------- shared

def _finish(jd, prog, outdir, stock, simulate, keep=(), res=0.02):
    prog = [p for p in prog if isinstance(p, tuple) or p.moves]
    used = {}
    for tp in prog:
        if isinstance(tp, tuple): continue
        L, minutes = tp.length(); u = used.setdefault(tp.T, {'T': tp.T, 'label': tp.tool['label'], 'rpm': tp.fd['rpm'], 'feed': tp.fd['feed'], 'minutes': 0.0, 'moves': 0})
        u['minutes'] += minutes; u['moves'] += len(tp.moves)
    rep = {'job': jd['id'], 'tools': sorted(used.values(), key=lambda u: u['T']), 'minutes': round(sum(u['minutes'] for u in used.values()), 1), 'notes': jd.get('notes', [])}
    jd['tools_used'] = rep['tools']
    os.makedirs(outdir, exist_ok=True)
    rep['nc_lines'] = post.write(jd, prog, os.path.join(outdir, f"{jd['id']}.nc"))
    if simulate:
        W, H, T = stock
        st = sim.Stock(0, 0, W, H, 0.0, -T, res=res); st.keepouts = list(keep)
        for tp in prog:
            if not isinstance(tp, tuple): st.run(tp)
        rep['sim'] = st.summary()
        st.render(os.path.join(outdir, f"{jd['id']}-sim.png"), jd['title'] + ' (simulated cut)', marks=[(e[2], e[3], e[0], 'red') for e in st.events[:40]])
    json.dump(rep, open(os.path.join(outdir, f"{jd['id']}.json"), 'w'), indent=1, default=str)
    print(f"{jd['id']}: {rep['minutes']} min, {rep['nc_lines']} lines, sim {rep.get('sim')}")
    return rep

HANDOFF = os.path.join(HERE, 'handoff')

def handoff():
    """copy the handoff papers (START_HERE, the chuck page's offline copy, the shop report template, CAM_HANDOFF) into the package"""
    import shutil
    os.makedirs(OUT, exist_ok=True)
    for fn in sorted(os.listdir(HANDOFF)):
        shutil.copy2(os.path.join(HANDOFF, fn), os.path.join(OUT, fn))
    print('handoff papers copied:', ', '.join(sorted(os.listdir(HANDOFF))))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--report'); ap.add_argument('--material', default='delrin'); ap.add_argument('--jobs', default='J01,J05,J06'); ap.add_argument('--nosim', action='store_true')
    a = ap.parse_args()
    report = json.load(open(a.report)) if a.report else None
    J = json.load(open(SCENE))
    want = a.jobs.split(',')
    base = os.path.join(OUT, 'jobs')
    handoff()
    if 'J01' in want: j01(a.material, report, os.path.join(base, 'J01'), not a.nosim)
    if 'J05' in want: j05(J, a.material, report, os.path.join(base, 'J05'), not a.nosim)
    if 'J06' in want: j06(J, a.material, report, os.path.join(base, 'J06'), not a.nosim)

if __name__ == '__main__':
    main()
