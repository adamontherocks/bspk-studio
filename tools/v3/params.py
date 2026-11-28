# v3 (2026-11-27): a cushion case for Beta 2 from one reference image (exports/v3-refs/ref-wrist-1.webp) and Adam's brief.
# Every number for the model (tools/v3/model.py, CadQuery) and the sim project (tools/v3/project.py) lives here, in mm, in Beta 2's frame:
# x toward 3 o'clock, y toward 12, z up from the movement's datum (its back face is z -3.6625, its top plates 7.45, its discs 7.75-9.3375).
#
# Second pass (Adam on the first: "you favored compactness over likeness... the lugs... should attach to the outside of a pillbox case,
# not be blended into it... your current model is suitcase and not cushion... currently your spring bar sits up under the face, while the
# render shows them extending away from the case"; "screws closer to the crown. like the render... i design, you engineer around the design"):
#   case     a true cushion: one section swept round a plan of eight tangent arcs (every side bowed, soft corners). The section rolls from
#            the window's edge over the bezel and down the side to its widest at z 6, then tucks in toward the back. The back plate is the
#            cushion's bottom slice (its edge carries the roll), four countersunk screws up into the case's corners.
#   lugs     two U-shaped yokes standing proud on the outside of the case. Each arm's knuckle turns on a shoulder screw beside the crown
#            (y +-8.5, the crown between the two knuckles at 3 o'clock, as the render), seated on a shallow round landing cut in the case's
#            flank. The arms run back past the corners into broad horns that reach 6.6 past the case's ends and carry the 24 mm spring
#            bar 4.6 clear of the case; a crossbar under the strap's root joins each pair of horns. The yokes are three-view parts (plan,
#            side and front profiles intersected): every face is cut square to one of the Air's 4th-axis indexes.
#   crystal  1.5 acrylic pressed in from the front onto a 0.9 ledge; the window follows the cushion (a bowed "TV" window).
#   ring     a thin ring between the movement's top plates and the ledge shows the movement's whole top; the dial plate swaps in for it.
import math, os

# ---- which build: v3, or v3.2 (2026-11-27, Adam: "currently the lugs sit really low on the sides. down beside the crown. id like to
# increase the z height of the lugs, have them wrap around the side of the case and swivel more on the center line of the z height of
# the case... primary goal is the lugs keep the same profile, compound curve, etc."). V3_VARIANT=3.2 in the environment builds v3.2 to its
# own exports, meshes and sim project; without it, v3 builds exactly as before.
VARIANT = os.environ.get('V3_VARIANT', '3')
V33 = VARIANT == '3.3'                      # v3.3 (2026-11-27): v3.2's raised lugs on a true pill case round a cushion-shaped movement
V32 = VARIANT in ('3.2', '3.3')             # (the raised lugs: v3.2 and v3.3)
SLUG = {'3.2': 'v3-2', '3.3': 'v3-3'}.get(VARIANT, 'v3')

# ---- Beta 2 (fixed)
HX, HY, MOV_CH = 22.75, 16.2, 4.5          # movement outline half-sizes, its corner chamfers
Z_BACK, Z_PLATES = -3.6625, 7.45            # its back face, its top plates
Z_DISC0, Z_DISC1, DISC_R, DISC_X = 7.75, 9.3375, 9.5, 10.4
STEM_Z = 0.425                              # the stem's axis (along +x at y 0)
CROWN_R = 4.25
CLR = 0.2                                   # movement to cavity, all round

# ---- heights
BACK_T = 1.6                                # back plate (delrin), the cushion's bottom slice
Z_BOT = Z_BACK - BACK_T                     # -5.2625: the watch's underside
CRYSTAL_T = 1.5                             # 1/16" acrylic (McMaster 4615T63 extruded: -0.23/+0.10)
DISC_TO_CRYSTAL = 0.3
Z_CRY0 = Z_DISC1 + DISC_TO_CRYSTAL          # 9.6375
Z_CRY1 = Z_CRY0 + CRYSTAL_T                 # 11.1375
LEDGE_T = 0.9
Z_LEDGE0 = Z_CRY0 - LEDGE_T                 # 8.7375: the ledge's underside = the ring's top

# ---- the cushion's plan (its widest outline, at Z_EQ): eight tangent arcs, every side bowed
CUSH = dict(A=27.2, B=21.4, Rs=60.0, Re=100.0, Rc=10.0)   # half-width, half-length, the 3/9 sides' radius, the 12/6 ends', the corners'
# v3.3 (Adam: "hemistich's desired case shape is a true symmetrical pill shape from the side... what if the movement were to be more cushion
# shaped like the case"; then "true pill for sure... keep 16.9, pill only"): the section is one full round (R half the height), and Beta 2's
# outline becomes a cushion bowed like the case's own (MOV_CUSH). Sized against: 1.0 of wall at the movement's back face, a 1.0 lip over the
# crystal, the window showing the discs, v3.2's hinge taps: 55.4 x 41.9 (v3: 54.4 x 42.8, the same area).
MOV_CUSH = dict(A=22.75, B=16.2, Rs=60.0 - (27.2 - 22.75), Re=100.0 - (21.4 - 16.2), Rc=8.0)   # Beta 2 as a cushion: its sides and ends
#   bowed like v3's case (concentric with it), its corners R8; its full 45.5 x 32.4 at the middle of each side
if V33:
    CUSH = dict(A=27.7, B=20.95, Rs=60.0, Re=100.0, Rc=10.0)
# ---- the cushion's section (s: outward from that outline, z: up)
Z_EQ = 6.0                                  # the widest, high on the side (the bezel's fullness)
UP = dict(a=4.6, b=5.65)                    # the roll over the top: an ellipse from the widest point (s 0) over the bezel's crest at s -4.6
Z_CREST = Z_EQ + UP['b']                    # 11.65: the bezel's crest
LOW = dict(a=2.4, b=13.0)                   # the tuck toward the back: an ellipse from the widest point down (s -1.2 at the underside)
S_CRY = -5.7                                # the crystal's pocket (the window + 0.9 ledge)
S_WIN = -6.6                                # the window: the bezel is 6.6 wide all round (the ring keeps 1.5 on the movement at 12/6)
S_IN = -7.1                                 # the swept section's inner side below the ledge (the cavity is cut inside it)
CRY_PRESS = 0.03                            # the crystal's interference in its pocket, per side
BOT_ROUND = 0.4                             # the underside's outer edge softened this far in
if V33:   # the pill: the window narrower, so the crystal keeps a 1.0 lip where the round curls in (the bezel 7.46 wide); the inner side under the
          # ledge inside the round's foot; no softened edge (the round is the edge)
    S_WIN = -7.46; S_CRY = S_WIN + 0.9; S_IN = -8.6; BOT_ROUND = 0.0

# ---- the hinge: shoulder screws beside the crown
PIVOT_Y = 8.5                               # +-8.5: the crown (Ø8.5) sits between the two knuckles, 0.85 clear of each
PIVOT_Z = -0.53
KNUCKLE_R = 3.4                             # the arms are 6.8 tall, ending in half-rounds about their pivots
if V32:
    # v3.2: the hinge on the case's centre line (halfway from the underside to the crest), the swivels 8.6 tall (from 6.8), wrapping from
    # just under the crown's axis up past the widest point (z 6) onto the bezel's roll; the knuckle's round stays half the height, centred
    # on the pivot, so it never sweeps; the knuckles move out to keep the crown 0.85 clear (their axes 9.42 apart)
    PIVOT_Z = round((Z_BOT + Z_CREST) / 2, 2)          # 3.19
    KNUCKLE_R = 4.3
    PIVOT_Y = 9.0
ZK = KNUCKLE_R / 3.4                        # v3.2's heights over v3's (1.26): the lugs' side profile is v3's scaled by this about the pivot
def zs(z):
    """a height in v3's side profile, where it falls in this build's"""
    return PIVOT_Z + (z + 0.53) * ZK
X_FLOOR = 26.4                              # the round landing on the case's flank (radius KNUCKLE_R + 0.3), cut flat at x +-26.4
GAP = 0.25                                  # the arm's inner face off the landing (the shoulder sets it)
ARM_IN = X_FLOOR + GAP                      # 26.65
ARM_T = 2.6
ARM_OUT = ARM_IN + ARM_T                    # 29.25: 2.05 proud of the cushion's widest outline at 3/9, more toward the corners
SHOULDER = dict(d=2.0, bore=2.05, len=2.0, head_d=3.0, head_h=1.0, seat_d=3.2, seat_depth=1.05, spot_d=2.2, tap=1.25, tap_depth=2.4)
#   M1.6 shoulder screw, McMaster 90270A214 (Ø2.0 x 2.0 shoulder, slotted head Ø3 x 1.0): the head sunk 1.05 into the arm, 1.55 of arm
#   under it, the 0.25 gap, then the shoulder's end seats 0.15 down a Ø2.2 spot face in the landing; tapped 2.4 beyond (0.9 to the cavity)
SHOULDER['spot_depth'] = SHOULDER['len'] - (ARM_T - SHOULDER['seat_depth']) - GAP - 0.05   # (the old landing's stack; superseded below)
SWING_DOWN = 20.0                           # the swing the checks step through in detail (the free range is found and reported: ~86°)
SWING_SLIDER = 80.0                         # the sim's Swing slider runs to here (the arms' knuckle ends meet the back plate's edge at ~86°)

# ---- the yokes (third pass, Adam: "the part that connects the lugs, closest to the case is interfering with the case. that should now
# follow the profile of the cushion case... the extensions coming off swivel part that should extend to become the actual lugs and home
# for the spring bar holes... extending away from the case north on the north lug swivel, and south on the south"):
#   swivel   a band with rolled edges round the cushion (its outline grown BAND_D), its arms down the sides to the knuckles; its inner face
#            follows the case's own section (the tuck included) G_TOP to G_BOT off it, so it reads as one family with the case
#   lugs     two extensions off each swivel at the strap's edges, reaching away from the case (north on the 12 swivel, south on the 6), the
#            spring bar between their tips
YOKE_Z = (PIVOT_Z - KNUCKLE_R, PIVOT_Z + KNUCKLE_R)      # -3.93 .. 2.87
BAND_D = 2.66                               # the swivel's outer outline: the cushion's grown 2.66 (the arms 2.6 thick at the hinge)
BAND_ROLL = (2.0, 1.2)                      # its outer top and bottom edges rolled
BAND_ROLL_Z = (BAND_ROLL[0] * ZK, BAND_ROLL[1] * ZK)   # their heights (v3.2's rolls are taller, as its profile; their widths stay)
if V32:
    ARM_OUT = (CUSH['A'] - CUSH['Rs']) + math.sqrt((CUSH['Rs'] + BAND_D) ** 2 - PIVOT_Y ** 2)   # the arm's outside at the hinge: 29.21
    ARM_IN = ARM_OUT - ARM_T
G_TOP, G_BOT = 0.3, 0.55                    # its inner face off the case's section, at its top and its bottom (swinging down, the bottom closes in)
LAND_RAMP = (1.5, 0.6, 2.0, 0.8)            # the landing's edges ramped, not stepped (Adam, P11: "90 degree angle here"): the case's widens 1.5
#   over 0.6 out, the arm's inner wall eases 2.0 over 0.8 in from the flat
LAND_R = KNUCKLE_R + 0.3                    # the landing's radius: inside it the arm's inner face is flat (it turns on the landing); outside
#   it the arm follows the case's own section, as the rest of the swivel (Adam, P7: "this inner wall of the lug should follow the same profile as the case")
BAND_D_STRAP = 2.0                          # across the strap, between the lugs, the swivel is thinner (grown 2.0), so the strap's loop clears it
# the lugs (fourth pass, from the render's lug blocks and Adam's traces P2-P5): each rises off the swivel at the strap's edge
LUG_TIP = (25.7, zs(-0.9), 2.0)             # side view: the tip is a round (R2.0) centred on the spring bar (y, z), between Adam's P3 and P4
#   (v3.2: the bar rises with the lug, to z 2.72; its reach, and the tip's plan, stay)
LUG_TOP_ROOT = 21.0                         # its top falls straight from the swivel's top (here, inside the band) onto that round (P2)
LUG_LOW_FRONT = 25.0                        # its underside stays flat to here, then rolls up into the tip
LUG_FLANK = [(15.9, 27.0), (16.6, 26.3), (17.15, 25.3), (17.7, 24.45), (18.35, 23.6), (19.05, 22.7)]
LUG_MERGE_NEAR = (21.6, 21.2)               # the flank runs tangent into the swivel's outline at its point nearest here (Adam, P9/P10: no dents)
if V33:   # v3.3's case is 0.5 wider a side and 0.45 shorter an end: the lugs keep their plan, carried with the case's corner (the tip with the
          # end, the flank's root with the corner), so they sit on it as they did on v3's
    _dA, _dB = CUSH['A'] - 27.2, CUSH['B'] - 21.4
    LUG_TIP = (LUG_TIP[0] + _dB, LUG_TIP[1], LUG_TIP[2])
    LUG_FLANK = [(x + _dA * i / (len(LUG_FLANK) - 1), y + _dB) for i, (x, y) in enumerate(LUG_FLANK)]
    LUG_MERGE_NEAR = (LUG_MERGE_NEAR[0] + _dA, LUG_MERGE_NEAR[1] + _dB)
LUG_SEAM_R = 1.2                            # the lug's seams with the swivel blended (P6, P8)
#   plan view (x, y): the outer flank sweeping back from the tip into the swivel's corner (P5, smoothed); the inside face flat at the strap
LUG_TIP_PLAN = (0.7, 1.4)                   # plan view: the tip's inner and outer corner rounds
LUG_EDGE_R = (2.0, 1.2)                     # the lug's outer top and bottom edges rolled as the swivel's are (BAND_ROLL), so where its flank runs
#   into the swivel the two rolls meet as one (Adam, P6/P8: "smooth geometry through all the transitions")
# ---- the corners as one surface (2026-11-27, Adam: "Rebuild the corners"): from each arm round the corner to the strap's edge, the swivel
# is a loft through cross-sections square to its outline. Each is the swivel's rolled section, grown outward where the lug's plan (P5)
# reaches past it, its top falling and its nose rounding into the lug's tip (P2) as it grows. Top, flank and foot are one skin, so
# nothing is joined there.
LOFT_JOIN_Y = 12.5                          # the loft takes over from the swept arm here (a plane square to the outline)
LOFT_FALL = (-2.2, 0.377 * ZK)              # the lug's top: falls from 2.2 inside the swivel's outline at this slope (per mm, at full growth)
LOFT_FULL = 4.4                             # the growth (past the swivel's outline) at which a section is the full lug (P2's tip)
LOFT_NOSE_LUG = dict(top=2.0, face_top=zs(-0.8), face_bot=zs(-1.0), bot=2.7)   # the full lug's nose: the tip round, a 0.2 front, the lower roll
LOFT_SECTIONS = 28

# ---- no landing on the case (2026-11-27, Adam, P12/P13: "the lug should follow this profile, not indent the side of the case... no
# indentation here... change the lug"): the case's flank stays whole. The arm's inner face follows the case's own section, carved by the
# case's sweep about the hinge, so it clears through the swing; the shoulder's end seats on a Ø2.2 spot face (hidden under the knuckle)
X_SURF_PIVOT = None                         # set below: the case's surface where the hinge's axis meets it
SWING_SWEEP = (-4.5, 45.0, 2.5)             # (the old carve: the case's sweep, unioned copies; superseded by ARM_FIELD below)

# ---- the arm's inner face as one surface (2026-11-27, Adam, P15: "there is still this outcropping, and not congruent with the case
# wall"): the union of swept copies met the plain face in kinks and a jog under the knuckle. Now the face is x = F(y, z): the case's own
# section grown by the resting gap (G_TOP..G_BOT), or, where the swing needs more, by what keeps ARM_RUN_CLR clear all the way down
# (touching at the up-stop). That need is grown and blurred, so the gap widens smoothly toward the knuckle's foot instead of stepping.
SWING_FIELD = (-4.5, 62.0, 0.25)            # the swing the face is cleared for (degrees up..down, step)
ARM_RUN_CLR = 0.15                          # the least gap anywhere through the swing down
ARM_FIELD = dict(y0=3.6, y1=17.5, taper=1.5, grow=0.8, blur=0.5, step=0.4)   # its span along the arm (to the corner, where the
#   plain face takes over), the need grown and blurred by (mm), and the loft's station spacing

# ---- v3.2: the whole swivel's inner face as one surface. With the hinge on the case's centre line, the swivel's lower half stays beside
# the case for more of its swing, and at the corners and the 12/6 ends its lower inside edge sweeps an arc through the back plate's edge.
# So the face is cleared all the way round the U (knuckle, corner, end, corner, knuckle), not only down the arms: the case's own section
# grown by the resting gap, or by what keeps ARM_RUN_CLR clear through U_SWING. Its top stays at the resting gap at any swing (the upper
# half swings away from the case); the gap opens only low on the inside, toward the bottom edge at the corners and ends. It costs:
#   swing down   gap at the ends, bottom / mid-height / top     band left at the corner's bottom
#   20°          1.6 / 0.55 / 0.3                               1.4
#   30°          2.0 / 1.2 / 0.3   (a visible gap mid-height)   1.0
# so v3.2 is cleared for 20° down (enough to wrap a wrist; one number to change).
U_SWING = (-4.5, 20.0, 0.5)                 # degrees up..down, step
if V33:   # v3.3's pill curls in at the bottom, so the back's edge no longer meets the swinging swivels: the ends and corners keep their resting
          # gap even at 50°; only under the knuckle does the gap open (0.7 at 20°, 1.1 at 40°). Cleared for 40° down
    U_SWING = (-4.5, 40.0, 0.5)
U_FIELD = dict(y0=3.6, step=0.5, nz=36, grow=0.8, blur=0.5)   # where the U starts down each arm; station spacing; heights; smoothing
# Above the case's widest point the face rises straight (it doesn't lean in over the bezel's roll), so the swivel's top inside edge stays
# square; the gap there grows from 0.3 to 0.5. Between the lugs the cross bar is only BAND_D_STRAP deep (the strap's loop sets it), so
# where the gap opens low on the inside it would thin to a knife edge: v3.2's cross bar starts higher, at BAR_Z0 (still behind the loop).
BAR_Z0 = 2.0 if V32 else None
BAR_ROLL = (1.0, 0.6) if V32 else BAND_ROLL   # the cross bar's own rolls mid-span: on v3.2's narrower bar (1.2-1.7 deep under the vertical
#   inside face) the swivel's 2.0 / 1.2 left no flat, only acute inside edges; these leave a flat top and bottom

# ---- the cross bar between the lugs (2026-11-27, Adam, P14: "there is a ledge here where the lug sides meet this cross bar"): mid-span
# it is the plain rolled band (grown BAND_D_STRAP); over its last BAR_BLEND before each lug its top turns into the lug's own falling top
# and its rolls tighten to BAR_EDGE_R, so it meets the lug flush, with no strip of the lug's inside face standing above it
BAR_BLEND = 3.0
BAR_EDGE_R = 0.5

# ---- the strap
STRAP_W = 24.0
STRAP_GAP = 0.1                             # each side
BAR = dict(y=LUG_TIP[0], z=LUG_TIP[1], tip_d=0.85, tip_depth=1.2, tube_d=1.5, holes='by hand')   # 24 mm spring bar (Strapcode DIA150: tube 1.5, tips Ø0.8); its loop 0.4 off the thinned swivel.
#   The tip holes face each other across the slot, so no cutter reaches them: Adam drills them by hand (2026-11-27, "ill do it by hand")
LOOP_R = 1.9                                # the strap's loop round the bar (tube + ~1.15 leather a side)

# ---- the back plate's screws (M1.6 x 4 DIN 965 countersunk, head Ø3.0 x 0.96), up into the 12 and 6 walls: the thickest wall the cushion
# leaves round the movement (its corners are too round to take a head inside the underside's edge). The production check (2026-11-27)
# found the taps 0.58 off the cavity, too thin round a thread: now at x ±4.0 (where the end bows out most) and y ±18.0, the tap is 0.98
# off the cavity and 1.8 inside the case's side, and the head 0.17 inside the underside's edge.
BACK_SCREWS = [(sx * 4.0, sy * 18.0) for sx in (1, -1) for sy in (1, -1)]
Z_JOINT = Z_BACK                            # where the back meets the case (v3, v3.2: the movement's back face)
BACK_LIP = None
if V33:   # the pill curls in so hard at the bottom that at the movement's back face its wall is 1.0 (a screw can't go there), and a screw's
          # head anywhere on the lower curve would stand out of it. So the back is a shallow tray to z -1.6 (the wall 3.1-3.3 there, the joint
          # just under the swivels), pressed in: a lip inside the case's cavity grips with PRESS interference, as the crystal does
    BACK_SCREWS = []
    Z_JOINT = -1.6
    BACK_LIP = dict(t=0.8, h=1.2, press=0.05)
# v3.3's closure, Adam's own Hemistich (2026-11-28: "the inner tab/seat/collar/shelf that rides up beside the movement from the back panel goes
# further up and becomes more meat the threads from the 1.6 shoulder screws holding the lugs to the case can engage with... put through holes in
# the front case so the actual thread engagement occurs in that back case sleeve to shoulder the main case in place and anchor the lugs"; "its
# ok for the screw to have more thread than shoulder as engagement matters more here"; and for the crown, "a little male part to the bottom
# that fills in the lower part of the front cases cutout... now its dust proof"). The back is a cup: its sleeve rises inside the case past the
# hinge line, thicker bosses at the four hinges take the shoulder screws' threads, and the case has clearance holes there, so tightening the
# hinges clamps the case's shell between each shoulder and the back. Nothing else holds case and back together; the press lip goes.
# The joint rises to the swivels' bottom edge (z -1.1): the bosses' channels in the case run open down to the joint (the case slides on
# from below), and at -1.6 the case's wall under a hinge would have been 0.8.
SLEEVE = None
if V33:
    BACK_LIP = None
    Z_JOINT = -1.1
    SLEEVE = dict(t=1.4, top=6.0, fit=0.05, boss_t=2.2, boss_w=7.0, engage=2.1, clear=1.8, tongue_fit=0.05, through=True)
    # (2026-11-28, Adam: "couldnt we just cut through holes in the cup walls for the lug screws to engage? its easier for me to run a tap through
    # those walls vs having a dead stop... just some finish work on the screws to match the depth of the interior cup wall": the bosses are
    # tapped through, and each screw is ground to end 0.1 inside the cup's wall, 0.3 from the movement; the thread takes 2.1 of the boss)
BACK_SCREW = dict(clear=1.8, csk_d=3.1, tap=1.25, tap_depth=2.7)

# ---- the crown: Beta 2's stem made longer so the crown stands 0.4 proud of the case's side at 3 o'clock
CROWN_GAP = 0.4
NECK_R = 1.2
SLIT_R = NECK_R + 0.1

# ---- ring and dial plate (they swap)
RING_T = Z_LEDGE0 - Z_PLATES                # 1.2875
RING_CLR = 0.1
DIAL_HOLE_R = DISC_R + 0.3


# ---------------------------------------------------------------- the cushion's plan and section, as numbers
def cushion_arcs(d=0.0, C=None):
    """the plan outline grown by d (negative: inward) as nine arcs anticlockwise from (A + d, 0): [(cx, cy, r, a0, a1)] in degrees.
    Offsets of tangent arcs about the same centres stay tangent, so every offset is the same eight arcs, smaller or larger. C: another
    cushion's numbers (v3.3's movement), else the case's."""
    C = C or CUSH
    A, B, Rs, Re, Rc = C['A'], C['B'], C['Rs'], C['Re'], C['Rc']
    cs, ce = (A - Rs, 0.0), (0.0, B - Re)
    r1, r2 = Rs - Rc, Re - Rc                  # the corner's centre: on both
    dx, dy = ce[0] - cs[0], ce[1] - cs[1]; L = math.hypot(dx, dy)
    a = (r1 * r1 - r2 * r2 + L * L) / (2 * L); h = math.sqrt(r1 * r1 - a * a)
    px, py = cs[0] + a * dx / L, cs[1] + a * dy / L
    cands = [(px + h * dy / L, py - h * dx / L), (px - h * dy / L, py + h * dx / L)]
    cc = max(cands, key=lambda c: c[0] + c[1])                       # the NE corner
    ang = lambda c, p: math.degrees(math.atan2(p[1] - c[1], p[0] - c[0]))
    a_s = ang(cs, cc); a_e = ang(ce, cc)                              # the tangent directions from each centre through the corner's
    out = []
    def arc(c, r, a0, a1): out.append((c[0], c[1], r + d, a0, a1))
    arc(cs, Rs, 0.0, a_s)                                             # 3 o'clock side, upper half
    arc(cc, Rc, a_s, a_e)                                             # NE corner
    arc(ce, Re, a_e, 180 - a_e)                                       # 12 o'clock end
    arc((-cc[0], cc[1]), Rc, 180 - a_e, 180 - a_s)                    # NW corner
    arc((-cs[0], 0.0), Rs, 180 - a_s, 180 + a_s)                      # 9 o'clock side
    arc((-cc[0], -cc[1]), Rc, 180 + a_s, 180 + a_e)                   # SW corner
    arc((0.0, -ce[1]), Re, 180 + a_e, 360 - a_e)                      # 6 o'clock end
    arc((cc[0], -cc[1]), Rc, 360 - a_e, 360 - a_s)                    # SE corner
    arc(cs, Rs, 360 - a_s, 360.0)                                     # 3 o'clock side, lower half
    return out


def cushion_pts(d=0.0, step=0.4, C=None):
    """the plan outline grown by d, as points anticlockwise (for the sim's sketches)"""
    pts = []
    for cx, cy, r, a0, a1 in cushion_arcs(d, C):
        n = max(2, int(math.ceil(abs(math.radians(a1 - a0)) * r / step)))
        for i in range(n):
            a = math.radians(a0 + (a1 - a0) * i / n); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def s_low(z):
    """the side below the widest point: s (<= 0) at height z"""
    t = min(1.0, (Z_EQ - z) / LOW['b']); return -LOW['a'] + LOW['a'] * math.sqrt(max(0.0, 1 - t * t))


def s_at(z):
    """the side's s at height z, anywhere from the underside up to the crest"""
    if z <= Z_EQ: return s_low(z)
    t = min(1.0, (z - Z_EQ) / UP['b']); return -UP['a'] + UP['a'] * math.sqrt(max(0.0, 1 - t * t))


def section_outer(n_low=14, n_up=16):
    """the section's outer curve from the underside's edge up over the crest to the crystal's pocket: [(s, z)]"""
    pts = [(s_low(Z_BOT) - BOT_ROUND, Z_BOT)]
    for i in range(n_low + 1):
        z = Z_BOT + 0.45 + (Z_EQ - Z_BOT - 0.45) * (i / n_low) ** 0.8
        pts.append((s_low(z), z))
    c = -UP['a']; th_end = math.acos((S_CRY - c) / UP['a'])         # over the top: from the widest point round past the crest to the pocket
    for i in range(1, n_up + 1):
        th = th_end * i / n_up
        pts.append((c + UP['a'] * math.cos(th), Z_EQ + UP['b'] * math.sin(th)))
    return pts

if V33:
    R_PILL = (Z_CREST - Z_BOT) / 2; Z_MID = (Z_CREST + Z_BOT) / 2       # 8.456 about z 3.194: one round from the underside to the crest

    def s_at(z):
        """the pill's side: s at height z (0 at the centre line, -R at the underside and the crest)"""
        return -R_PILL + math.sqrt(max(0.0, R_PILL ** 2 - (z - Z_MID) ** 2))
    s_low = s_at

    def section_outer(n=48):
        """the pill's outer curve from the underside's edge round to the crystal's pocket"""
        th_end = math.acos((S_CRY + R_PILL) / R_PILL)
        return [(-R_PILL + R_PILL * math.cos(th), Z_MID + R_PILL * math.sin(th))
                for th in [-math.pi / 2 + (th_end + math.pi / 2) * i / n for i in range(n + 1)]]


def mov_outline(off=0.0):
    """Beta 2's outline grown by off: v3's octagon (chamfered corners), or v3.3's cushion"""
    if V33: return cushion_pts(off, 0.25, MOV_CUSH)
    s = HX + HY - MOV_CH + off * math.sqrt(2); X, Y = HX + off, HY + off
    return [(X, s - X), (s - Y, Y), (-(s - Y), Y), (-X, s - X), (-X, -(s - X)), (-(s - Y), -Y), (s - Y, -Y), (X, -(s - X))]

def mov_x_at(y, off=0.0):
    """x of Beta 2's outline grown by off, at height y on the 3 o'clock side"""
    pts = [(x, yy) for x, yy in mov_outline(off) if x > 0]
    best = min(pts, key=lambda q: abs(q[1] - y)); return best[0]

X_SURF_PIVOT = CUSH['A'] - (CUSH['Rs'] - math.sqrt(CUSH['Rs'] ** 2 - PIVOT_Y ** 2)) + s_at(PIVOT_Z)   # 26.27
CROWN_X0 = CUSH['A'] + s_at(STEM_Z) + CROWN_GAP   # the crown's inner face: CROWN_GAP off the side at the stem's axis
if V33:   # the pill is widest at the hinge line, 2.8 above the stem's axis and inside the crown's radius: the crown clears the widest point in its
          # own height instead (0.47 further out)
    CROWN_X0 = CUSH['A'] + max(s_at(STEM_Z + CROWN_R * k / 20) for k in range(-20, 21)) + CROWN_GAP
# the shoulder's end seat (production check, 2026-11-27): at 26.25 the flat only met 56% of the shoulder's Ø2 end (the flank bows and
# leans away under it). It goes down to just above the flank's lowest point under that end, so the end meets 98% of it; the tap stays
# 2.4 deep (flat-bottomed: drill, then a Ø1.0 end mill to square it) and keeps 0.75 to the cavity. The head sinks to suit, standing 0.05
# off its seat as before.
if V33:   # v3.3's hinge screws piloted (Adam, 2026-11-28: keep the Ø2): McMaster 90270A216, the 3 mm sibling of 90270A214 (Ø2 x 3.0
          # shoulder, M1.6 x 3.2 thread, head Ø3 x 1.0). The head stays where it was; the extra 1.0 of shoulder runs into a snug Ø2.03 socket
          # in the case, so the strap's pull goes arm -> shoulder -> case and the thread only clamps. The stock 3.2 of thread takes ~2.1 of the boss
    SHOULDER.update(len=3.0, spot_d=2.03, thread=3.2, part='McMaster 90270A216', pilot=True)
_end = [(PIVOT_Y + 1.0 * math.cos(math.radians(a)) * r, PIVOT_Z + 1.0 * math.sin(math.radians(a)) * r) for a in range(0, 360, 10) for r in (0.5, 1.0)]
SPOT_X = round(min(CUSH['A'] - (CUSH['Rs'] - math.sqrt(CUSH['Rs'] ** 2 - y * y)) + s_at(z) for y, z in _end) + 0.02, 2)   # 26.10
if V32:   # v3.2: the side bulges 0.27 further out at the new hinge height, so the arm is thinner there; the seat goes deeper, so the
          # screw's head still sinks 0.2 under the arm's outside
    SPOT_X = round(min(SPOT_X, ARM_OUT - 0.2 - SHOULDER['head_h'] - (SHOULDER['len'] - 0.05)), 2)                  # 26.06
SHOULDER['seat_depth'] = round(ARM_OUT - (SPOT_X + SHOULDER['len'] - 0.05), 3)                                        # 1.20
if SLEEVE:   # the screw's thread past its shoulder: through the case's shell under the seat, then SLEEVE['engage'] into the boss (more is fine:
             # it sits idle under the case's wall, or is ground off)
    BOSS_X = mov_x_at(PIVOT_Y, CLR + SLEEVE['boss_t'])                # the boss's outer face at the hinge
    SHELL_AT_HINGE = round(SPOT_X - (BOSS_X + SLEEVE['fit']), 2)
    SHOULDER['thread_need'] = round(SHELL_AT_HINGE + SLEEVE['engage'], 2)
    if SHOULDER.get('pilot'):                                         # the stock screw's thread decides what it takes of the boss and where it ends
        SHOULDER['thread_need'] = SHOULDER['thread']
        SLEEVE['engage'] = round(BOSS_X - (SPOT_X - SHOULDER['thread']), 2)                            # 2.07
        SHOULDER['end_to_cup'] = round(SPOT_X - SHOULDER['thread'] - (BOSS_X - SLEEVE['boss_t']), 2)   # 0.13 short of the cup's inside face
