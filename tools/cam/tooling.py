# The Air's cutters and what they're run at (generic; any job). VISION.md: the production package (2026-11-30).
#
# Speeds and feeds start from Makera's own table (wiki.makera.com/en/speeds-and-feeds, read 2026-11-30): "Plastic" for delrin
# (single-flute non-metal 1 mm: 10,000 rpm, 1,000 mm/min, plunge 300, 0.5 a pass; 3.175: depth 1), "Brass" for brass (single-flute
# metal 1 mm: 12,000 rpm, 300, plunge 100, 0.05 a pass), and the 30° V-bits (plastic: 12,000 rpm, 1,000, plunge 500). Makera lists
# nothing under 1 mm, so the 0.5 mm is derated from the 1 mm: half the depth, 40% of the feed. Makera says start at the low end and
# adjust; so do we: every number here is a first try, and the shop report's notes come back into this table.
#
# Flute lengths: Adam's Ø0.5 has a 5 mm flute (VISION 2026-11-24); the rest are Makera's catalogue bits. Every bit has a 1/8"
# (3.175) shank, the Air's collet. The shop report gives the bits actually in the drawer, measured, and overrides these.

SHANK = 3.175

TOOLS = {
    # id: kind, cutting diameter, flute (cutting) length, label as Hudson finds it in the drawer
    'F3':  dict(kind='flat', d=3.175, flute=17.0, label='1/8" (3.175) single-flute flat end mill, 17 mm flute'),
    'F2':  dict(kind='flat', d=2.0,   flute=8.0,  label='2 mm flat end mill, 8 mm flute'),
    'F1':  dict(kind='flat', d=1.0,   flute=3.0,  label='1 mm flat end mill, 3 mm flute'),
    'F05': dict(kind='flat', d=0.5,   flute=5.0,  label='0.5 mm flat end mill, 5 mm flute'),
    'V30': dict(kind='vee',  d=3.175, flute=3.0, angle=30.0, tip=0.1, label='30° engraving V-bit, 0.1 mm tip'),
    'B3':  dict(kind='ball', d=3.175, flute=10.0, label='1/8" (3.175) ball end mill'),
}

# feed in mm/min, plunge in mm/min, doc = depth a pass (mm), step = stepover as a fraction of the diameter
FEEDS = {
    'delrin': {
        'F3':  dict(rpm=10000, feed=1000, plunge=300, doc=1.0,  step=0.40),
        'F2':  dict(rpm=10000, feed=1000, plunge=300, doc=0.5,  step=0.40),
        'F1':  dict(rpm=10000, feed=900,  plunge=250, doc=0.4,  step=0.40),
        'F05': dict(rpm=12000, feed=400,  plunge=100, doc=0.2,  step=0.40),
        'V30': dict(rpm=12000, feed=600,  plunge=200, doc=0.3,  step=0.30),
        'B3':  dict(rpm=12000, feed=500,  plunge=200, doc=1.0,  step=0.10),
    },
    'brass': {
        'F3':  dict(rpm=12000, feed=300, plunge=100, doc=0.10, step=0.30),
        'F2':  dict(rpm=12000, feed=300, plunge=100, doc=0.10, step=0.30),
        'F1':  dict(rpm=12000, feed=300, plunge=100, doc=0.05, step=0.30),
        'F05': dict(rpm=12000, feed=150, plunge=50,  doc=0.03, step=0.30),
        'V30': dict(rpm=12000, feed=300, plunge=100, doc=0.10, step=0.30),
        'B3':  dict(rpm=12000, feed=500, plunge=200, doc=0.10, step=0.08),
    },
}

def tool(tid, report=None):
    """the bit as the shop report measured it, else the catalogue's"""
    t = dict(TOOLS[tid]); t['id'] = tid
    if report and tid in (report.get('tools') or {}):
        t.update({k: v for k, v in report['tools'][tid].items() if v not in (None, '')})
    t['r'] = t['d'] / 2
    return t

def feeds(tid, material='delrin', report=None):
    f = dict(FEEDS[material][tid])
    if report and tid in ((report.get('feeds') or {}).get(material) or {}):
        f.update(report['feeds'][material][tid])
    return f
