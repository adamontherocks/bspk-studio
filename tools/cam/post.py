# G-code for the Carvera Air (generic; any job). VISION.md: the production package (2026-11-30).
#
# What the Air's controller takes (wiki.makera.com/en/supported-codes and the community firmware docs, read 2026-11-30): Smoothieware
# G-code. G0/G1 (G2/G3 exist; we write chords, which every firmware reads alike), G21 mm (G20 inches HALTS the machine: never written),
# G90 absolute, G17, G54 work offsets, M3 S / M5 spindle, M6 T# tool change (the controller prompts and measures the new bit's
# length), M7/M9 air (only with the air-assist module, so it's left out), M600 pause (waits for Resume: used for flips and hand
# steps), A words for the 4th axis. There are no canned drilling cycles; pecks are written out.
#
# The program assumes the controller's own setup, as Makera's examples do: work origin set (Anchor 1 plus the X/Y offsets the setup
# sheet gives), "Auto Z Probe" ticked so Z0 is the top of the stock at the probe point. Every program says so in its header.
import datetime, math

def fmt(v): return f'{v:.4f}'.rstrip('0').rstrip('.') if abs(v) >= 1e-5 else '0'

def header_lines(job):
    L = [f"({job['title']})",
         f"(Job {job['id']} of {job['package']}. Made by tools/cam on {datetime.date.today().isoformat()}; check the setup sheet before running.)",
         f"(Stock: {job['stock_text']}.)",
         f"(Origin: {job['origin_text']}.)",
         "(Units mm. Run 'Auto Z Probe' on the stock's top. Watch the first minute of every tool with a hand on the stop.)"]
    for t in job['tools_used']:
        L.append(f"(T{t['T']}: {t['label']}, rpm {t['rpm']}, feed {t['feed']}, {t['minutes']:.0f} min)")
    return L

def write(job, toolpaths, path, z_safe=6.0):
    """job: dict(id, title, package, stock_text, origin_text, pauses={index: text}); toolpaths in cutting order (each .T set).
    A job may hold items that aren't toolpaths: ('pause', text) and ('rotate', A degrees)."""
    out = header_lines(job)
    out += ['G21 G90 G17 G94', 'G54']
    cur_tool = None; first = True
    for item in toolpaths:
        if isinstance(item, tuple) and item[0] == 'pause':
            out += ['M5', f'G0 Z{fmt(z_safe + 10)}', f'({item[1]})', 'M600']; cur_tool = None; continue
        if isinstance(item, tuple) and item[0] == 'rotate':
            out += [f'G0 Z{fmt(z_safe + 10)}', f'G0 A{fmt(item[1])}']; continue
        tp = item
        if tp.T != cur_tool:
            out += ['M5', f'G0 Z{fmt(z_safe + 10)}', f"(Tool T{tp.T}: {tp.tool['label']})", f'M6 T{tp.T}',
                    f"M3 S{tp.fd['rpm']}", 'G4 P3']
            cur_tool = tp.T
        out.append(f'({tp.label})')
        si = dict(tp.sections); last = [None, None, None, None]
        for i, (c, x, y, z, f) in enumerate(tp.moves):
            if i in si: out.append(f'({si[i]})')
            words = [f'G{c}']
            for k, (ax, v) in enumerate((('X', x), ('Y', y), ('Z', z))):
                if last[k] is None or abs(v - last[k]) > 1e-5: words.append(f'{ax}{fmt(v)}')
            if c == 1 and (last[3] is None or abs(f - last[3]) > 1e-6): words.append(f'F{fmt(f)}'); last[3] = f
            if len(words) > 1 or first: out.append(' '.join(words)); first = False
            last[:3] = [x, y, z]
    out += ['M5', f'G0 Z{fmt(z_safe + 10)}', 'G0 X0 Y0' if False else '(end: spindle stopped, bit raised)', 'M30', '']
    with open(path, 'w') as fh: fh.write('\n'.join(out))
    return len(out)
