# The wrist v4 is shaped round (2026-11-29)

- `gray421_trace.json`: the skin outline of Gray's Anatomy Fig. 421 (public domain; Wikimedia Commons, "Transverse section across distal
  ends of radius and ulna", where a watch sits), traced from its pixels: 180 rays from the section's centre to its outline. The palm side is
  at the image's top; the radius on its left.
- `wrist_model.py`: drops the points that catch label leaders and tendon nicks (a median filter), fits a smooth outline (6 Fourier
  harmonics), sets depth/width to 0.68 (Kamolz et al. 2004, healthy wrists: 3.8 x 5.6 cm at the crease) and the girth to Adam's 7.5 in
  (190.5 mm; the US Army ANSUR II mean man is 176), then fits two arcs to the back of the wrist, meeting level at its peak.
- `wrist_7p5.json`: the result, in mm, the back of the wrist's peak at (0, 0), y toward the ulna (the watch's 12), z up.

At 7.5 in: 69.7 wide, 47.4 deep (Gray's drawing is rounder than real wrists: measured widths and girths say a squarer section, about
63.9 x 43.3 with corners R 14 at 7.5 in). The peak sits 4-5 mm toward the ulna from the middle. From the peak the back of the wrist falls
as R 69 toward the radius and R 45 toward the ulna (over the case's span), and turns down round the edges as R 19 (radial) and R 17 (ulnar).

## Six sections (Adam's five, 2026-11-29, plus Gray 421)

`median.py` orients every section the same way (the back of the wrist up, the radius left: Adam, "several of the images are upside down of
each other"), scales each to 7.5 in, and measures it alike; `shoulders.py` measures where each turns 45°; `design_wrist.py` builds the wrist
v4.3 is shaped round. Five of Adam's are carpal sections (the hand side of the crease, ~2 cm from where a watch sits); the carpal-tunnel
graphic is drawn in perspective (0.42 deep) and only its asymmetry is used. The histology section's radius is on its left (its thenar
block); first read the other way, then corrected.

| | carpal median (4) | watch level (Gray 421) |
|---|---|---|
| peak toward the ulna | 4.6 | 5.7 |
| back of the wrist, radial / ulnar | R 49-53 / R 36-39 | R 76 / R 44 |
| 26 mm out, down: radial / ulnar | 7.1 / 11.3 | 3.3 / 9.7 |
| shoulders (45°), radial / ulnar | R 26 / R 25 | R 19 / R 18 |
| reach from the peak, radial / ulnar | 39-48 / 25-34 | 41 / 30 |

All six agree: the peak sits toward the ulna, the ulnar side falls faster, the radial side is the flatter and longer one. The shoulders turn
alike on both sides, so the lugs can be one shape, mirrored. The design wrist: the back R 75 (radial) and R 44 (ulnar) meeting level at the
peak; shoulders R 20.
