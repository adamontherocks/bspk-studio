# One job on the Air: stock, parts placed on it, the cuts in order, the program, the simulation, the pictures (generic).
# VISION.md: the production package (2026-11-30).
#
# Order of work in every flat job (a machinist's order):
#   1. engrave (V-bit) while the face is whole and the stock is stiff
#   2. inside the parts, every cutter largest first (rest machining)
#   3. drilled holes with the cutters that fit
#   4. round the outside last, down to the tabs
# One program per job, tool changes in that order, each tool's work kept together.
import json, math, os, time
import numpy as np
import parts as PT, clearing as CL, paths as PA, tooling as TL, sim, post, engrave as EN
from geo import F, union, offset

def make_tp(tid, T, material='delrin', report=None, label=None):
    tp = PA.Toolpath(TL.tool(tid, report), TL.feeds(tid, material, report), label or tid); tp.T = T; return tp

def split_at(tp, prefix):
    i = next((i for i, s in tp.sections if s.startswith(prefix)), len(tp.moves))
    a = PA.Toolpath(tp.tool, tp.fd, tp.label); a.moves = tp.moves[:i]; a.T = tp.T; a.sections = [(k, s) for k, s in tp.sections if k < i]
    b = PA.Toolpath(tp.tool, tp.fd, tp.label); b.moves = tp.moves[i:]; b.T = tp.T; b.sections = [(k - i, s) for k, s in tp.sections if k >= i]
    return a, b

def engraving_lines(m, which='milled', sgn_by_hand=None):
    """V-carve lines (job frame) for a placed model's engraving on its milled face (or 'other')"""
    items = m['engrave'][which]
    if not items: return [], set()
    bottom = (m['face'] == 'front') if which == 'milled' else (m['face'] == 'back')
    its = []
    for it in items:
        if it.get('kind') == 'disc-words':
            h = it['hand']; it = dict(it, R=m.get('R', 9.5), sgn=(sgn_by_hand or {}).get(h['id'], -1))
        its.append(it)
    polys, strokes, notes = EN.layout(its, bottom=bottom)
    lines = EN.vcarve(polys, strokes)
    dx, dy, rot = m.get('place', (0, 0, 0)); c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    out = [np.c_[dx + c * l[:, 0] - s * l[:, 1], dy + s * l[:, 0] + c * l[:, 1], l[:, 2]] for l in lines]
    return out, notes

def shelf(models, W, gap, margin=6.0):
    """lay the models out in rows on a sheet W wide; returns placed models and the sheet's height"""
    x, y, rowh = margin, margin, 0.0; out = []
    for m in sorted(models, key=lambda m: -(PT.bbox(m)[3] - PT.bbox(m)[1])):
        x0, y0, x1, y1 = PT.bbox(m); w, h = x1 - x0, y1 - y0
        if x + w > W - margin and x > margin: x = margin; y += rowh + gap; rowh = 0.0
        out.append(PT.placed(m, x - x0, y - y0)); x += w + gap; rowh = max(rowh, h)
    return out, y + rowh + margin

def build(jobdef, outdir, material='delrin', report=None, simulate=True, sgn_by_hand=None, log=print):
    """jobdef: id, title, package, stock (W, H, T), placed models, keepouts [(x, y, r, ztop, label)], tools {inside, holes, outside, engrave},
    origin_text, stock_text. Writes <id>.nc, <id>-sim.png, <id>.json (the report) into outdir."""
    t0 = time.time()
    W, H, T = jobdef['stock']
    moat = max(TL.tool(t, report)['d'] for t in jobdef['tools'].get('outside', ['F2'])) + 0.6     # the moat fits the largest outside cutter
    job = CL.Job(jobdef['models'], T, keepouts=jobdef.get('keepouts', ()), tabs=jobdef.get('tabs'), moat_w=moat)
    rep = {'job': jobdef['id'], 'notes': []}
    tl = jobdef['tools']; nums = {}
    order_ids = []
    for key in ('engrave', 'inside', 'holes', 'outside'):
        for tid in tl.get(key, []):
            if tid not in order_ids: order_ids.append(tid)
    # one Toolpath per (tool, phase) so the program can keep a tool's work together without mixing phases
    def tp_for(tid, phase):
        nums.setdefault(tid, len(nums) + 1)
        return make_tp(tid, nums[tid], material, report, f"{jobdef['id']} {phase} {tid}")
    program = []
    # 1. engraving
    eng = []
    for m in job.models:
        lines, notes = engraving_lines(m, 'milled', sgn_by_hand)
        if lines: eng += lines; rep['notes'] += [f'font: {n}' for n in notes]
    if eng and tl.get('engrave'):
        tp = tp_for(tl['engrave'][0], 'engrave'); tp.section('engrave'); PA.vcarve(tp, eng); program.append(tp)
    # 2. inside
    inside = [tp_for(t, 'inside') for t in tl.get('inside', [])]
    CL.clear(job.interior, job.floors(), inside, job.depth, 'inside', rep, matters=job.bodies)
    # 3. holes (on the same toolpaths as the inside work where the tool is shared, else new)
    holes = {t: (next((p for p in inside if p.tool['id'] == t), None) or tp_for(t, 'holes')) for t in tl.get('holes', [])}
    CL.drill(job, list(holes.values()), rep)
    # 4. outside
    outside = [tp_for(t, 'outside') for t in tl.get('outside', [])]
    CL.clear(job.moat, job.floors(), outside, job.depth, 'outside', rep, matters=offset(job.bodies, 0.3), tabs=union(*job.tabs.values()))
    # program order: inside tools (with their holes), any hole-only tools, then outside tools
    for tp in inside: program.append(tp)
    for t, tp in holes.items():
        if tp not in inside: program.append(tp)
    program += outside
    program = [tp for tp in program if tp.moves]
    # per-tool summary
    used = {}
    for tp in program:
        L, minutes = tp.length(); u = used.setdefault(tp.T, {'T': tp.T, 'label': tp.tool['label'], 'rpm': tp.fd['rpm'], 'feed': tp.fd['feed'], 'minutes': 0.0, 'moves': 0})
        u['minutes'] += minutes; u['moves'] += len(tp.moves)
    rep['tools'] = sorted(used.values(), key=lambda u: u['T']); rep['minutes'] = round(sum(u['minutes'] for u in used.values()), 1)
    jd = dict(jobdef, tools_used=rep['tools'])
    os.makedirs(outdir, exist_ok=True)
    rep['nc_lines'] = post.write(jd, program, os.path.join(outdir, f"{jobdef['id']}.nc"))
    rep['build_s'] = round(time.time() - t0, 1)
    if simulate:
        t1 = time.time()
        st = sim.Stock(0, 0, W, H, 0.0, -T, res=jobdef.get('res', 0.02))
        st.keepouts = list(jobdef.get('keepouts', ()))
        for tp in program: st.run(tp)
        rep['sim'] = st.summary(); rep['sim_s'] = round(time.time() - t1, 1)
        ov = [(np.vstack([F(p), F(p)[:1]]), dict(color='orange', lw=0.4)) for m in job.models for p in m['outline']]
        for (x, y, r, z, lab) in jobdef.get('keepouts', ()):
            a = np.linspace(0, 2 * math.pi, 60); ov.append((np.c_[x + r * np.cos(a), y + r * np.sin(a)], dict(color='deepskyblue', lw=0.8)))
        st.render(os.path.join(outdir, f"{jobdef['id']}-sim.png"), jobdef['title'] + ' (simulated cut)', overlays=ov,
                  marks=[(e[2], e[3], e[0], 'red') for e in st.events[:40]])
        rep['stock_after'] = f"{jobdef['id']}-sim.png"
        jobdef['_stock'] = st
    json.dump({k: v for k, v in rep.items()}, open(os.path.join(outdir, f"{jobdef['id']}.json"), 'w'), indent=1, default=str)
    log(f"{jobdef['id']}: {rep['minutes']} min, {rep['nc_lines']} lines, build {rep['build_s']} s, sim {rep.get('sim_s')} s, events {rep.get('sim')}, "
        f"unreached {len(rep.get('unreached', []))}, pilots {len(rep.get('pilots', []))}")
    return rep, program
