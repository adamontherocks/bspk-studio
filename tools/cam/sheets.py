# Setup sheets: one page per job, the way a shop hands a job to whoever runs the machine (generic). VISION.md: the production package.
#
# Left: the top view on the Air (the fixture at Anchor 1, the blank's place, the parts in it, dowel pins, screws, clamps, the work
# origin with its X and Y arrows). Right: the bits in order (T number, what it is, speed, feed, minutes) and the numbered steps,
# including every pause and what to check before unclamping. Bottom: the simulated cut.
# Colours never carry meaning alone (Adam reads red and green poorly): pins are filled discs, screws are crossed circles, clamps
# are hatched bars, and every symbol is named in the key.
import math, os, textwrap
import numpy as np

def _setup_mpl():
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import patches
    return plt, patches

INK = '#1d2328'; DIM = '#1f5aa6'; MARK = '#b8670f'; PAPER = '#fbfbf8'; FIXC = '#d9cdb8'; BLANKC = '#2a2f33'

def sheet(path, job, fixture, blank, parts=(), pins=(), screws=(), clamps=(), tools=(), steps=(), checks=(), sim_png=None, note=None):
    """job: {'id', 'title'}; fixture: (W, H) or None; blank: {'x','y','W','H','label'}; parts: list of Nx2 outlines in blank coordinates;
    pins/screws: (x, y) in blank coordinates; clamps: (x, y, w, h) in blank coordinates; tools: rep['tools']; steps/checks: strings"""
    plt, patches = _setup_mpl()
    fig = plt.figure(figsize=(11, 8.5), dpi=150, facecolor=PAPER)
    fig.text(0.04, 0.955, job['title'], fontsize=13, weight='bold', color=INK)
    fig.text(0.04, 0.93, f"Job {job['id']} · {job.get('sub', '')}", fontsize=9, color='#555b60')
    ax = fig.add_axes([0.04, 0.33, 0.52, 0.58]); ax.set_facecolor(PAPER)
    bx, by = blank['x'], blank['y']
    if fixture:
        FW, FH = fixture
        ax.add_patch(patches.Rectangle((0, 0), FW, FH, fc=FIXC, ec=INK, lw=1.0))
        ax.text(FW - 2, FH - 3, 'fixture plate (MDF)', ha='right', va='top', fontsize=7, color=INK)
        # the L-bracket at Anchor 1
        ax.add_patch(patches.Polygon([(-6, -6), (FW * 0.45, -6), (FW * 0.45, -1.5), (-1.5, -1.5), (-1.5, FH * 0.45), (-6, FH * 0.45)], fc='#9aa3a8', ec=INK, lw=0.8))
        ax.text(FW * 0.22, -9.5, "Makera L-bracket: push the fixture's corner into it (Anchor 1)", fontsize=6.5, ha='center', color=INK)
    ax.add_patch(patches.Rectangle((bx, by), blank['W'], blank['H'], fc='#3b4248', ec=INK, lw=1.2, alpha=0.92))
    ax.text(bx + blank['W'] / 2, by + blank['H'] + 2.2, blank.get('label', 'blank'), ha='center', fontsize=7.5, color=INK)
    for o in parts:
        a = np.asarray(o); ax.plot(bx + np.r_[a[:, 0], a[:1, 0]], by + np.r_[a[:, 1], a[:1, 1]], color='#f2efe6', lw=0.9)
    for (x, y, w, h) in clamps:
        ax.add_patch(patches.Rectangle((bx + x, by + y), w, h, fc='none', ec=MARK, lw=1.2, hatch='////'))
    for x, y in pins:
        ax.add_patch(patches.Circle((bx + x, by + y), 1.9, fc=DIM, ec='white', lw=0.8))
    for x, y in screws:
        ax.add_patch(patches.Circle((bx + x, by + y), 2.9, fc='#c9ced1', ec=INK, lw=0.8))
        ax.plot([bx + x - 2, bx + x + 2], [by + y, by + y], color=INK, lw=0.8); ax.plot([bx + x, bx + x], [by + y - 2, by + y + 2], color=INK, lw=0.8)
    # the work origin
    ax.annotate('', (bx + 14, by), (bx, by), arrowprops=dict(arrowstyle='-|>', color=MARK, lw=1.6))
    ax.annotate('', (bx, by + 14), (bx, by), arrowprops=dict(arrowstyle='-|>', color=MARK, lw=1.6))
    ax.text(bx + 15, by - 1, 'X', color=MARK, fontsize=9, weight='bold', va='top'); ax.text(bx - 1, by + 15, 'Y', color=MARK, fontsize=9, weight='bold', ha='right')
    ax.plot([bx], [by], 'o', ms=6, mfc='white', mec=MARK, mew=1.8)
    ax.text(bx - 2, by - 3, 'origin\nX0 Y0', color=MARK, fontsize=6.5, ha='right', va='top')
    pad = 12
    W0 = (fixture[0] if fixture else bx + blank['W']) ; H0 = (fixture[1] if fixture else by + blank['H'])
    ax.set_xlim(-10, W0 + 4); ax.set_ylim(-14, H0 + 6); ax.set_aspect('equal'); ax.axis('off')
    # key
    ky = 0.30
    fig.text(0.04, ky, 'Key:', fontsize=8, weight='bold', color=INK)
    fig.text(0.075, ky, '● dowel pin (1/8")    ⊕ screw (#4 pan head)    ▨ top clamp (first op only)    ○ work origin    light lines: the parts', fontsize=7.5, color=INK)
    # tools
    tx = 0.60; ty = 0.90
    fig.text(tx, ty, 'Bits, in the order the program asks for them', fontsize=9, weight='bold', color=INK); ty -= 0.03
    for t in tools:
        fig.text(tx, ty, f"T{t['T']}", fontsize=8, weight='bold', color=DIM)
        fig.text(tx + 0.03, ty, textwrap.shorten(t['label'], 52), fontsize=7.6, color=INK)
        fig.text(tx + 0.03, ty - 0.017, f"{t['rpm']} rpm · {t['feed']} mm/min · about {t['minutes']:.0f} min", fontsize=7, color='#555b60'); ty -= 0.042
    ty -= 0.01
    fig.text(tx, ty, 'Steps', fontsize=9, weight='bold', color=INK); ty -= 0.028
    for i, s in enumerate(steps, 1):
        lines = textwrap.wrap(s, 62)
        fig.text(tx, ty, f'{i}.', fontsize=7.8, weight='bold', color=INK)
        for j, ln in enumerate(lines): fig.text(tx + 0.022, ty - j * 0.0165, ln, fontsize=7.6, color=INK)
        ty -= 0.0165 * len(lines) + 0.008
    if checks:
        ty -= 0.006; fig.text(tx, ty, 'Check before you unclamp', fontsize=9, weight='bold', color=INK); ty -= 0.026
        for s in checks:
            lines = textwrap.wrap(s, 62)
            fig.text(tx, ty, '□', fontsize=8, color=INK)
            for j, ln in enumerate(lines): fig.text(tx + 0.022, ty - j * 0.0165, ln, fontsize=7.6, color=INK)
            ty -= 0.0165 * len(lines) + 0.006
    if sim_png and os.path.exists(sim_png):
        im = plt.imread(sim_png)
        axi = fig.add_axes([0.04, 0.02, 0.52, 0.25]); axi.imshow(im); axi.axis('off')
        fig.text(0.04, 0.275, 'Simulated cut (what the program leaves)', fontsize=7.5, color='#555b60')
    if note: fig.text(0.60, 0.03, textwrap.fill(note, 70), fontsize=7, color='#555b60')
    fig.savefig(path, facecolor=PAPER); plt.close(fig)

def flip_diagram(path, title, W, H, pins, part_a, part_b, label_a='Side A: wrist face up (engraved)', label_b='Side B: turned over left to right'):
    """two top views: side A, then the blank turned over left to right onto the same pins"""
    plt, patches = _setup_mpl()
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.6), dpi=150, facecolor=PAPER)
    fig.suptitle(title, fontsize=12, weight='bold', color=INK, x=0.04, ha='left')
    for ax, lab, part, side in ((axs[0], label_a, part_a, 'A'), (axs[1], label_b, part_b, 'B')):
        ax.set_facecolor(PAPER)
        ax.add_patch(patches.Rectangle((0, 0), W, H, fc='#3b4248', ec=INK, lw=1.2))
        for o in part:
            a = np.asarray(o); ax.plot(np.r_[a[:, 0], a[:1, 0]], np.r_[a[:, 1], a[:1, 1]], color='#f2efe6', lw=0.9)
        for x, y in pins: ax.add_patch(patches.Circle((x, y), 1.9, fc=DIM, ec='white', lw=0.8))
        # a corner mark that travels with the blank: the notch at side A's front-left corner
        cx, cy = (0, 0) if side == 'A' else (W, 0)
        ax.add_patch(patches.Polygon([(cx, cy), (cx + (6 if side == 'A' else -6), cy), (cx, cy + 6)], fc=MARK, ec=MARK))
        ax.text(W / 2, -5, lab, ha='center', fontsize=9, color=INK)
        ax.plot([W / 2, W / 2], [-2, H + 2], ls='--', color=MARK, lw=0.9)
        ax.set_xlim(-8, W + 8); ax.set_ylim(-10, H + 6); ax.set_aspect('equal'); ax.axis('off')
    fig.text(0.5, 0.52, '⟲  turn over\nleft to right', ha='center', fontsize=11, color=MARK, weight='bold')
    fig.text(0.04, 0.03, "The dashed line is the turning axis: the blank turns end over end about it, so the two pins (blue discs) swap holes and the "
             "notch goes from the front-left corner to the front-right. Pins stay in the fixture; the blank drops back over them.", fontsize=8, color=INK)
    fig.savefig(path, facecolor=PAPER); plt.close(fig)
