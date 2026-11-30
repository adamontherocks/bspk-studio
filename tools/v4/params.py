# v4 (2026-11-29): the wedge. A case for Adam's GFL-2826 "faux centre tourbillon" (a bought movement: its own hands, no dial), from his
# renders and brief: "this case is wedge shaped... a bit deep at its epicenter to host the... movement. it has a arched case back for
# comfort around the wrist... the wedge... positions the viewing angle of the dial face to be more aligned with the viewers line of site";
# "thin at 6 and thicker at 12 and then angles back down off the back of the case"; swivel lugs without a crossbar, each pair joined only by
# a screw pin through the strap; crown at 3.
#
# v4.1: the side profile from Adam's traces P1-P4 (scenes/v4-adam-traces-P1-P4.json): the back arching UP over the wrist, quarter-ring lugs.
# v4.2 (same day): his traces P5-P10 (scenes/v4-adam-traces-P5-P10.json): "these adjustments are about proportions. material above the front
# and back lugs to the case top being similar. the lugs 'bottoms' following the profile of the bottom of the case back... also following the
# wrist profile. lowering the front plate where the crystal sits to be angled more towards the viewer and also to meet the matching material
# above the lug"; "ignore the movement for now and we will see where the design creates conflict".
#   P10 "new case profile"   the top falls 17° from the peak to a lower 6 end; the underside arches higher, gently toward 6 and faster toward
#                            12 (the wrist: the ulna side falls away), as two arcs meeting level at the apex
#   P6, P7 "new radius on back plate"   the back's bottom corners rounded into the upright ends
#   P5 "lug center moved to p6"          the 6 pivot out to the 6 end
#   P8, P9 "larger/new lug profile"      crescents: an outer arc over the pivot down to the tip, the bottom the underside's own arc carried on
#                                        round the wrist, the inner end a circle round the pivot, the tip a circle round the strap pin
#
# v4.3 (same day, Adam: "what we really need is a general curve for the arch back case shape and getting continuity to the lugs from the
# case and onto the wrist", sized by the 7.5 in wrist): the underside is the design wrist's curve, the lugs beans riding it (below).
# v4.4 (same day, his P11: "is this what you meant by flatter?"; "my drawing and your better trace of that drawing is the better move... it
# just really matches my profile over the anatomy pics do"): the case's 6 side is one flatter arc, its 6 end 3.5 off the design wrist, the
# 6 end's top raised with it (the top 13.4°, was 17°); the R 2.5 end corners kept ("keep the radius at the lug attachments").
#
# mm. Wrist frame: x toward 3, y toward 12, z up. Dial frame: u = x, v along the crystal toward 12, w up square to it from the crystal's
# underside; the wrist frame turned THETA about x (12 up), its origin at (0, Y_O, Z_O). The case's top sets it; a movement fits under it.
import math

# ---- the movement: none chosen. The GFL-2826 (Ø25.85 x 11.8) is out (Adam, 2026-11-29: "its just too tall. i will pick another. we can
# continue wth the case and let the available measuremnts deciede the movments available envelope"). The case sets the envelope below.
CLR_MOV = 0.1                        # a movement in the well, a side

# ---- v4.3: the underside is the wrist. The design wrist at 7.5 in (tools/v4/anatomy/design_wrist.py, from six sections): the back of the wrist
# two arcs meeting level at its peak, R 75 toward the radius (6, the thumb side, near you) and R 44 toward the ulna (12, the pinky side, away);
# shoulders R 20 where it turns down its sides; all four arcs tangent, one curve. The case's underside lies on it (it touches the design
# wrist all along), the back's top is the same curve T_BACK up (concentric), and past the case's ends the lugs' bottoms carry it on round the
# shoulders. (v4.2's two arcs, R 86 / R 45, were Adam's P10 by eye; the anatomy moved the 6 side to R 75 and added the shoulders.)
import json as _json, os as _os
_DW = _json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'anatomy', 'design_wrist.json')))
W_PEAK = (7.5, 5.15)                 # (y, z): the peak of the back of the wrist, where v4.2's underside apex was (the top stays put)
WR6, WR12, WRS = _DW['RT6'], _DW['RT12'], _DW['RS']
W_C6 = (W_PEAK[0], W_PEAK[1] - WR6); W_C12 = (W_PEAK[0], W_PEAK[1] - WR12)                       # the back's arcs' centres
W_S6 = (W_PEAK[0] + _DW['S6'][0], W_PEAK[1] + _DW['S6'][1]); W_S12 = (W_PEAK[0] + _DW['S12'][0], W_PEAK[1] + _DW['S12'][1])   # the shoulders'
W_EDGE6, W_EDGE12 = W_S6[0] - WRS, W_S12[0] + WRS                                                  # the wrist's widest, either side (M-L)
T_BACK = 3.0                         # the back's thickness: the head's lower edge is the same curve, 3.0 up
_ARCS = {}
def warcs(off=0.0):
    """the wrist's curve offset `off` outward (0: the skin): four arcs, 6 to 12, as (centre, radius, y_lo, y_hi)"""
    if off not in _ARCS:
        def meet(C, RT, S):          # where a back arc meets its shoulder (on the line of centres; offsets meet on the same line)
            d = (S[0] - C[0], S[1] - C[1]); n = math.hypot(*d); return C[0] + (RT + off) * d[0] / n
        t6, t12 = meet(W_C6, WR6, W_S6), meet(W_C12, WR12, W_S12)
        _ARCS[off] = [(W_S6, WRS + off, -1e9, t6), (W_C6, WR6 + off, t6, W_PEAK[0]), (W_C12, WR12 + off, W_PEAK[0], t12), (W_S12, WRS + off, t12, 1e9)]
    return _ARCS[off]
def _z(arcs_, y, off):
    for (cy, cz), R, lo, hi in arcs_(off):
        if lo <= y <= hi: return cz + math.sqrt(max(R * R - (y - cy) ** 2, 0.0))
def zw(y, off=0.0): return _z(warcs, y, off)                              # the wrist
# v4.4 (P11) made the case's 6 side one flatter arc (R 150), the 12 side the wrist's own curve.
# v4.7 (Adam's P14: "new profile? it fits your anatomy drawing and i think it does fit the actual human wrist better"): the underside is two
# arcs meeting level at a peak, fitted to his trace (read through his camera onto the case's side; within 0.24 rms): R 121 toward 6, R 30
# toward 12, the peak at (9.54, 6.73), 1.6 higher in the middle than v4.6 with the ends nearly where they were. Its shape is Gray's watch-level
# section's (within 0.46 rms). On the 7.5 in design wrist it rests on its 12 end (1.4 of air under the middle); on Gray's it hugs all along.
CASE_PEAK = (9.54, 6.73)
R6_CASE, R12_CASE = 121.2, 30.1
C6_CASE = (CASE_PEAK[0], CASE_PEAK[1] - R6_CASE); C12_CASE = (CASE_PEAK[0], CASE_PEAK[1] - R12_CASE)
def arcs(off=0.0):
    """the case's underside offset `off` outward (0: the underside; T_BACK: the head's lower edge): 6 to 12, as (centre, radius, y_lo, y_hi)"""
    return [(C6_CASE, R6_CASE + off, -1e9, CASE_PEAK[0]), (C12_CASE, R12_CASE + off, CASE_PEAK[0], 1e9)]
def zc(y, off=0.0): return _z(arcs, y, off)
def zu(y): return zc(y, 0.0)                                              # the underside
def zh(y): return zc(y, T_BACK)                                           # the head's lower edge (where the back meets it)
def breaks(off=0.0): return [a[3] for a in arcs(off)[:-1]]                # where its arcs meet
U_APEX = CASE_PEAK

# ---- the head's profile (P10): upright ends, the top at THETA to a peak, a slope at BETA12 off 12
D_END = 6.4                          # the head's ends sit where the wrist has fallen D_END below its peak: level with each other (v4.2's ends,
                                     # from Adam's traces, sat at 6.5 and 6.3 on the design wrist; his head turns out sized to it)
def _y_at_drop(d, sgn):
    lo, hi = 0.0, WRS + abs(W_S6[0] - W_PEAK[0]) + 5
    for _ in range(60):
        m = (lo + hi) / 2
        if W_PEAK[1] - zw(W_PEAK[0] + sgn * m) < d: lo = m
        else: hi = m
    return W_PEAK[0] + sgn * lo
Y6_DROP, Y12 = _y_at_drop(D_END, -1), _y_at_drop(D_END, 1)   # where the wrist has fallen D_END (v4.3-4.5's ends; the lugs still key off them)
EXT6 = 3.7                           # v4.6 (Adam's P13, "this far": "extend the case at its 6 end... we are not changing the lug position in this move,
                                     # just the case shape"; his pin read through his camera onto the case's side, y -25.6): the 6 end 3.7 further out,
                                     # the top and underside carried on along their own lines
Y6 = Y6_DROP - EXT6
Y_PK, Z_PK = 13.2, 22.65
Z_TOP6_DROP = 14.26                  # v4.4 (P11): the top at the old 6 end, raised with its underside so the end stays about as tall (12.0, was 13.2)
THETA = math.degrees(math.atan((Z_PK - Z_TOP6_DROP) / (Y_PK - Y6_DROP)))   # deg (13.4; P10's 17 before): the top and the crystal, turned toward the wearer
BETA12 = 29.0
th = math.radians(THETA); S_, C_, T_ = math.sin(th), math.cos(th), math.tan(th)
def top_z(y): return Z_PK - (Y_PK - y) * T_
def slope12_z(y): return Z_PK - (y - Y_PK) * math.tan(math.radians(BETA12))
Z_TOP6, Z_TOP12 = top_z(Y6), slope12_z(Y12)   # (v4.6: the 6 end's top, lower down the same line at the extended end)
R_END = 2.5                          # the back's bottom corners (P6, P7)
R_TOP = 2.0                          # v4.7 (P14, "adding 2 more radius on the edge profile. on top of 6 and 12"): the top corners at both ends
CASE_HX, CASE_R = 17.5, 1.2          # 35 wide (v4.12; 33 before); its four upright corners rounded
                                     # (v4.12, Adam: "lets widen the main case 1mm on either side": 35 wide, was 33)

# ---- crystal, bezel, dial collar (dial frame)
CRY_GAP = 0.35                       # the crystal's underside over the movement's top (the hands)
CRY_T = 1.5                          # 1/16" acrylic now (sapphire later)
W_CRY0 = 0.0                         # the crystal's underside (the dial frame's origin): also the frame's top (the bezel sits there)
W_CRY1 = W_CRY0 + CRY_T
BEZ_LIP = 0.5
W_BZ1 = W_CRY1 + BEZ_LIP             # the bezel's top: the case's top line
WELL = dict(hx=13.3, hv=15.0, r=5.0)  # (v4.15: corners R 5, was 2.5, so the glass can move 2 toward 6 and keep 0.9 of wall to the 6 lug wells; a round movement never reaches them)
WIN = dict(hx=WELL['hx'] - 0.8, hv=WELL['hv'] - 0.8, r=1.7)   # the bezel's opening, 0.8 in from the well's walls (its corners kept R 1.7)
CRY = dict(hx=WELL['hx'] + 1.0, hv=WELL['hv'] + 0.9, r=2.0)
GLASS_SHIFT = 2.0                    # v4.15 (Adam: "moving the glass down to balance the addition"; "go 2mm down on the glass"): the crystal, window and
                                     # movement's room 2.0 further toward 6 along the top
V_PK = CRY['hv'] + 0.8 + GLASS_SHIFT  # the crystal's 12 edge 0.8 (+ GLASS_SHIFT) short of the peak
Y_O = Y_PK - V_PK * C_ + W_BZ1 * S_  # so the dial frame's origin (the crystal's underside) sits under the window
Z_O = Z_PK - V_PK * S_ - W_BZ1 * C_
def wrist(v, w): return (Y_O + v * C_ - w * S_, Z_O + v * S_ + w * C_)
BACK_WALL = 1.2                      # the back's skin under a movement

def _depth(v):
    """how far below the crystal's underside (along the dial's axis) a movement's back face can reach at dial position v and keep BACK_WALL
    over the underside"""
    lo, hi = 0.0, 40.0
    for _ in range(40):
        m = (lo + hi) / 2; y, z = wrist(v, -m)
        if z - zu(y) >= BACK_WALL: lo = m
        else: hi = m
    return lo

def envelope(D):
    """the tallest movement of diameter D the case takes: its dial square to the crystal and CRY_GAP under it, its back face BACK_WALL over
    the underside, inside the well. Returns (height, its centre's v), or None if D is wider than the well"""
    r = D / 2 + CLR_MOV
    if r > WELL['hx'] or r > WELL['hv']: return None
    best = None
    for k in range(81):
        vc = -(WELL['hv'] - r) + 2 * (WELL['hv'] - r) * k / 80
        h = min(_depth(vc + r * (j / 20 - 1)) for j in range(41)) - CRY_GAP
        if best is None or h > best[0]: best = (h, vc)
    return best
ENV_D = [20.0, 22.0, 24.0, 25.6, 26.0, 26.4]                              # (26.4: the well's width, less the clearance)

CAP_T = 3.0                          # the bezel's 12 cap: 3.0 deep under the 12 slope (it crosses the 12 wells' tops cleanly; 2.0 grazed their corners)
SEAM6_KINK = CRY['hv'] + 0.05 + 0.5  # v4.17 sweep: toward 6 the bezel's seam leaves the crystal's plane 0.5 past the crystal's seat and turns down
SEAM6_DROP = 0.2                     # (1.0°) to cross the nose's front SEAM6_DROP under its top round: a parting line on the flat, clear of the
                                     # round's tangent and 0.17 over the 6 wells' top corners (on the plane it was 0.06 under the round, a sliver; on the tangent, slivers at the nose's corners; 0.5 down, it grazed the wells).
                                     # It replaces the box over the old 6 end, which stepped across the 6 wells and left a 0.7 sliver each side.
                                     # No seam can clear the 6 wells: the lugs come within 1.8 of the top there and the crystal's plane is 2.06 down.

# ---- the back
BACK_HX = CASE_HX                    # v4.12 (Adam: "widen the backplate too. all walls congruent"): flush with the case's sides (was 15.1, 1.4 in from them)
BACK_FILLET = 1.6                    # its lower long edges rounded to the wrist
BACK_SCREWS = [(sx * 9.0, y) for sx in (-1, 1) for y in (-19.6, 23.0)]   # M1.6 countersunk from the back, up into the head
                                     # (v4.17 sweep: the 6 pair back from -24.5, where their seats sat on the nose's bottom round, to -19.6: on the flat,
                                     # 2.65 clear of that round, with 0.76 of wall to the movement's room and 0.76 to the 6 lugs' shoulder-screw taps)
BS = dict(hole=0.85, tap=0.625, tap_depth=3.0, head_r=1.6, seat=1.0)

# ---- the lugs (v4.3): beans (Adam: "the larger radius is the attachment to the case, and a slightly smaller radius mates with the [strap],
# together forming a bean shape whose arch continues the arch back of the case's bottom plate"). Each a flat arm outside the flank, on a
# shoulder screw; each pair joined only by a screw pin through the strap. One rule at both ends, mirrored:
#   a lobe R1 round the pivot and a lobe R2 round the strap pin, both resting on the wrist's curve (so the bean's underside IS the curve,
#   carried on from the case's underside round the shoulder); its back one arc round both lobes, BAND under the case's top at the end face
#   (Adam: "material above the front and back lugs to the case top being similar"). The R1 lobe is concentric with the pivot, so it never
#   moves against the case as the lug swings.
#   The pivots sit PIV_IN in from the case's ends; the strap pins sit where the lobe's outer edge comes to TIP_IN inside the wrist's widest
#   point, so seen from above nothing hangs past the wrist.
ARM = dict(x0=12.65, t=7.0)          # (v4.11: x0 = 16.5 + 0.15 - 4.0; v4.12: kept where it was when the case widened, so the arms stand 2.15 proud of it)   # v4.11 (Adam: "thicken the lugs to 7mm. the 4mm addition will enter towards the central part of the case"): the arms
                                     # 7.0 thick, their outer faces where they were (x 19.65), their inner faces 4.0 in, inside the case's sides (wheel wells)
STRAP_END_W = 2 * ARM['x0'] - 0.3
LOOP_R = 1.9
# v4.5 (Adam, after moving the lugs in the sim: "i attempted to get them more central in their attachments points to the case. the 6 lug needs
# to be a tad longer than the 12 lug, they both need to be longer than they are. 20 % longer. and the 6 15% longer than the 12. they are both a
# little tall in their z height. the bean is bigger and fuller on the top than it is on their bottom end. they should have the bean shape,
# but not as curved as they are"). His moves put each pivot midway up the case's height there (6: 0.03 off; 12: 0.28), 4.1 and 3.8 in from
# the ends.
R1, R2 = 4.0, 3.5                    # the lobes: at the case, and (a little smaller) at the strap (v4.4: 5.0 / 4.0)
PIV_IN = 4.0                         # the pivots, in from the case's ends (v4.4: 5.0); each midway up the case's height there
LEN12 = round(1.10 * 18.64, 2)       # overall length, tip to tip along the lug: the 12 lug 10% longer than v4.4's 18.64 (v4.5a, Adam: "they are both
                                     # a little too long now, i overestimated that. maybe split the difference": halfway from 18.64 to v4.5's 22.37)
LEN6 = round(1.15 * LEN12, 2)        # the 6 lug still 15% longer than the 12 (v4.4: 20.94; v4.5: 25.73)
R_UNDER = 20.0                       # each lug's underside: one arc resting under both lobes, the wrist's own shoulder radius (less curved than
                                     # v4.4's R 9.1 at 6); the pin's lobe rests on the wrist's shoulder, as worn
BAND = 2.8                           # the case over each lug at its end face, alike at 6 and 12 (v4.2's 2.8 again; v4.3-4.4: 2.2, when the 6 lug couldn't
                                     # go lower). A flatter back than v4.4's (R 13.9 / 11.2)
TIP_IN = None                        # (v4.3-4.4: the tips 1.0 inside the wrist's widest point; the longer lugs reach past it)
LUG_TURN = {6: 0.0, 12: 5.0}         # v4.8 (Adam: "rotate the 6 lugs clockwise about 10 degrees") turned the 6 lug 10° up about its pivot; v4.13 ("roate
                                     # the 6 lugs back down 10 degrees please"): back down, its line through the holes as v4.7's; v4.16 ("swing the 12
                                     # lugs down 5 degrees"): the 12 lug 5° down about its pivot (deg, + = down)
LUG6_AT_END = True                   # v4.9 (Adam's P15: "whatever the distance of the axis for the 12 lug is at the back of the case, move the 6 forward to
                                     # match it on the front"): the 6 lug moved whole (its shape and its v4.8 angle) so its axis is PIV_IN in from the
                                     # extended 6 end, as the 12's is from the 12 end; midway up the case there
LUG6_SAME = True                     # v4.10 (Adam: "now the 6 lugs... make them the same size as the 12 lugs"): the 6 lug the 12's twin (its length and
                                     # back), kept on its own axis and at its v4.9 angle
LUG_BACK_R = {6: 23.06 if LUG6_SAME else 24.33, 12: 23.06}   # v4.7: the lugs' backs held at v4.5-4.6's arcs (Adam: "their side profile is better... we are close"), so the lugs
                                     # keep their shape as they ride up with P14's higher belly (to stay midway up the case); the case over them follows

def _outer_arc(P, Q, X, r1=None, r2=None):
    """an arc round both lobes (each touching it inside), its centre on the wrist side, through X: (centre, radius), or None if X sits
    below the lobes' straight tangent (no arc reaches down to it)"""
    r1 = R1 if r1 is None else r1; r2 = R2 if r2 is None else r2
    P, Q, X = [tuple(map(float, p)) for p in (P, Q, X)]
    d = math.hypot(Q[0] - P[0], Q[1] - P[1])
    def centre(Ro):
        ra, rb = Ro - r1, Ro - r2
        a_ = (ra * ra - rb * rb + d * d) / (2 * d); h = math.sqrt(max(ra * ra - a_ * a_, 0.0))
        mx, mz = P[0] + a_ * (Q[0] - P[0]) / d, P[1] + a_ * (Q[1] - P[1]) / d
        ux, uz = -(Q[1] - P[1]) / d, (Q[0] - P[0]) / d
        c1, c2 = (mx + h * ux, mz + h * uz), (mx - h * ux, mz - h * uz)
        return min((c1, c2), key=lambda c: c[1])                              # the lower one: the wrist side
    f = lambda Ro: math.hypot(X[0] - centre(Ro)[0], X[1] - centre(Ro)[1]) - Ro
    lo, hi = (d + r1 + r2) / 2 + 1e-6, 5000.0
    if f(hi) < 0: return None
    for _ in range(200):
        m = (lo + hi) / 2
        if f(m) < 0: lo = m
        else: hi = m
    return centre(hi), hi

def case_top(y): return top_z(y) if y <= Y_PK else slope12_z(y)
def _lug(k, piv_in=None, band=None, tip_in=None):
    piv_in = PIV_IN if piv_in is None else piv_in; band = BAND if band is None else band
    sy = 1 if k == 12 else -1; ye = Y12 if k == 12 else Y6_DROP; S = W_S12 if k == 12 else W_S6   # (v4.6: the 6 lug keys off the old end: it stays put)
    yp = ye - sy * piv_in; zp = (zu(yp) + case_top(yp)) / 2                                        # the pivot, midway up the case there
    d = (LEN12 if k == 12 else LEN6) - R1 - R2                                                     # pivot to pin
    Rs = WRS + R2; D = math.hypot(yp - S[0], zp - S[1])                                            # the pin: its lobe on the wrist's shoulder,
    a = math.acos(max(-1.0, min(1.0, (Rs * Rs + D * D - d * d) / (2 * Rs * D))))                   # d from the pivot, outboard
    ang = math.atan2(zp - S[1], yp - S[0]) - sy * a
    yb, zb = S[0] + Rs * math.cos(ang), S[1] + Rs * math.sin(ang)
    tw = math.radians(LUG_TURN.get(k, 0.0)) * (1 if k == 6 else -1)                                # (+ swings it down, as the sim's Swing does)
    if tw:
        yb, zb = yp + (yb - yp) * math.cos(tw) - (zb - zp) * math.sin(tw), zp + (yb - yp) * math.sin(tw) + (zb - zp) * math.cos(tw)
    if k == 6 and LUG6_AT_END:                                                                     # v4.9: carried whole to the extended end
        ye = Y6; yn = Y6 + piv_in; zn = (zu(yn) + case_top(yn)) / 2
        yb, zb = yb + (yn - yp), zb + (zn - zp); yp, zp = yn, zn
    if k == 6 and LUG6_SAME:                                                                       # v4.10: the 12's length, along the same line
        dn = LEN12 - R1 - R2; f = dn / math.hypot(yb - yp, zb - zp)
        yb, zb = yp + (yb - yp) * f, zp + (zb - zp) * f
    zt = (Z_TOP12 if k == 12 else (Z_TOP6 if LUG6_AT_END else Z_TOP6_DROP)) - band
    oa = _outer_arc((yp, zp), (yb, zb), (ye, zt))
    if LUG_BACK_R and k in LUG_BACK_R:                                                             # v4.7: the back's radius held instead
        Ro = LUG_BACK_R[k]; dd = math.hypot(yb - yp, zb - zp); ra, rb = Ro - R1, Ro - R2
        a_ = (ra * ra - rb * rb + dd * dd) / (2 * dd); h = math.sqrt(max(ra * ra - a_ * a_, 0.0))
        mx, mz = yp + a_ * (yb - yp) / dd, zp + a_ * (zb - zp) / dd; ux, uz = -(zb - zp) / dd, (yb - yp) / dd
        oa = (min(((mx + h * ux, mz + h * uz), (mx - h * ux, mz - h * uz)), key=lambda c: c[1]), Ro)
        zt = oa[0][1] + math.sqrt(max(Ro * Ro - (ye - oa[0][0]) ** 2, 0.0))                       # where its back crosses the end face
    L = dict(yp=yp, zp=zp, yb=yb, zb=zb, ye=ye, zt=zt, O=None, Ro=None)
    if oa:
        (L['O'], L['Ro']) = oa
        O = L['O']
        L['Tp'] = (O[0] + L['Ro'] * (yp - O[0]) / (L['Ro'] - R1), O[1] + L['Ro'] * (zp - O[1]) / (L['Ro'] - R1))   # where the back leaves each lobe
        L['Tq'] = (O[0] + L['Ro'] * (yb - O[0]) / (L['Ro'] - R2), O[1] + L['Ro'] * (zb - O[1]) / (L['Ro'] - R2))
        def foot(c, r, arcs_):                                                                     # where a lobe rests on a curve
            for (cy, cz), R, lo, hi in arcs_(r):
                if lo <= c[0] <= hi:
                    n = math.hypot(c[0] - cy, c[1] - cz); return (cy + (c[0] - cy) * (n - r) / n, cz + (c[1] - cz) * (n - r) / n)
        L['Fp'], L['Fq'] = foot((yp, zp), R1, arcs), foot((yb, zb), R2, warcs)                     # (where the lobes would rest on each curve)
        # v4.5: the underside, one arc R_UNDER on the wrist side, each lobe resting on it from above
        ra, rb = R_UNDER + R1, R_UNDER + R2; dd = math.hypot(yb - yp, zb - zp)
        a_ = (ra * ra - rb * rb + dd * dd) / (2 * dd); h = math.sqrt(max(ra * ra - a_ * a_, 0.0))
        mx, mz = yp + a_ * (yb - yp) / dd, zp + a_ * (zb - zp) / dd; ux, uz = -(zb - zp) / dd, (yb - yp) / dd
        C = min(((mx + h * ux, mz + h * uz), (mx - h * ux, mz - h * uz)), key=lambda c: c[1])
        tp = (C[0] + R_UNDER * (yp - C[0]) / ra, C[1] + R_UNDER * (zp - C[1]) / ra); tq = (C[0] + R_UNDER * (yb - C[0]) / rb, C[1] + R_UNDER * (zb - C[1]) / rb)
        L['UB'] = dict(C=C, R=R_UNDER, tp=tp, tq=tq)
        if False:
            # v4.4: where the case stands off the wrist (the 6 end, 3.5), the underside can't be one curve with the wrist's. It is one arc,
            # tangent to the case's curve where the pivot's lobe rests on it (the case's underside carried on) and resting on the pin's lobe,
            # which sits on the wrist's shoulder: from the case down onto the wrist with no kink.
            n = (C6_CASE[0] - yp, C6_CASE[1] - zp) if k == 6 else (W_C12[0] - yp, W_C12[1] - zp)
            nn = math.hypot(*n); n = (n[0] / nn, n[1] / nn)
            d = (yp - yb, zp - zb); kk = R1 - R2
            u = (kk * kk - (d[0] ** 2 + d[1] ** 2)) / (2 * (d[0] * n[0] + d[1] * n[1] + kk))
            C = (yp + u * n[0], zp + u * n[1]); Rb = u - R1
            tq = (C[0] + Rb * (yb - C[0]) / (Rb + R2), C[1] + Rb * (zb - C[1]) / (Rb + R2))
            L['UB'] = dict(C=C, R=Rb, tp=L['Fp'], tq=tq)
    return L
LUG = {k: _lug(k) for k in (6, 12)}
SHOULDER = dict(part='McMaster 90270A216', d=2.0, bore=2.05, len=3.0, head_d=3.0, head_h=1.0, seat_d=3.2, seat_depth=1.05 + 4.0,   # (v4.11: the head sunk 4 deeper in the 7.0 arm)
                spot_d=2.03, thread=3.2, tap=1.25)
PIN = dict(tube_r=0.55, hole_r=0.6, head_r=1.1, head_h=0.5, seat_r=1.2, length=2 * (ARM['x0'] + ARM['t']))
JEWEL = dict(x=6.5,                   # (v4.3: in from 14.6 to 10.5; v4.11: to 6.5, clear of the 6 lugs' screws, which now reach x 8.2)
              hole=0.85, tap=0.625, head_r=1.3, head_h=0.9, seat_r=1.4, seat_d=0.5, tap_depth=2.5, len=5.5)

# ---- the side panels: between the lugs' inner ends, the bottom following the head's lower edge, the top the bezel's seam
PANEL = dict(d=1.0, y0=LUG[6]['yp'] + R1 + 1.0, y1=LUG[12]['yp'] - R1 - 1.0, m=0.8, r=1.0)

# ---- v4.11: the wheel wells (Adam: "the case parts need to be adjusted to account for this addition. think of it like wheel wells under a car... the
# case material becomes the 'stops' for the lugs... their current positions are likely the max rotation 'outward'"; "lets drw a invisible line from the
# center of each hole on a lug and that line cant pass vertical"; "the new wheel wells need soft edge on their side profiles"): each well is what the
# lug sweeps, WELL_CLR clear, from where it rests (the outward stop: the case behind its back) down toward the wrist until the line through its two
# holes stands vertical (the inward stop: the well's end wall); its floor WELL_CLR inside the arm's inner face; its rim corners rounded WELL_RIM_R
WELL_CLR = 0.3                       # the well's floor, inside the arm's inner face
WELL_LOBE_CLR = 0.15                 # round the lobes (they turn in the well); the stop walls themselves are the lug's own outline at rest and at vertical
WELL_RIM_R = {6: 1.5, 12: 1.25}      # where the well meets the underside (the 12's: as big as keeps its inward stop at vertical; R 1.5 lets it run to 45°)
WELL_RIM_TOP = 0.5                   # where it meets the end face, under the case over the lug (only ~2 of case left there)
X_WELL = ARM['x0'] - WELL_CLR
def lug_stop(k):
    """how far the lug swings down (deg) before the line through its two holes stands vertical"""
    L = LUG[k]; return 90.0 - math.degrees(math.atan2(L['zp'] - L['zb'], abs(L['yp'] - L['yb'])))

# ---- v4.15: the nose (Adam's P16, P17: "a new nose profile for the front. it angles in and extends between the lugs"). Between the 6 lugs the
# case reaches out to a front leaning in toward the wrist (the line through his P17 points), its top round R_TOP and bottom round R_END (his fit
# R 1.9 and R 2.5); seen from above its corners angle back from a front NOSE_HW a side to meet the case's sides at NOSE_SIDE_Y (his P16).
# The top (13.4°) and the underside (R 121) carry on out to it. Y6 stays the old 6 end: the 6 lugs key off it.
NOSE_F0, NOSE_F1 = (-28.41, 10.75), (-26.80, 3.02)       # the front: a line (y, z) through these
NOSE_HW, NOSE_FY, NOSE_SIDE_Y = 11.665, -28.155, -23.32  # from above: the front's half-width (at the top), there; where the corners meet the sides
NOSE_K = (NOSE_SIDE_Y - NOSE_FY) / (CASE_HX - NOSE_HW)   # the corners' slope (dy/dx) from above
def nose_plan_y(x): return NOSE_SIDE_Y - (CASE_HX - abs(x)) * NOSE_K
def _nose_dir():
    u = (NOSE_F1[0] - NOSE_F0[0], NOSE_F1[1] - NOSE_F0[1]); n = math.hypot(*u); u = (u[0] / n, u[1] / n)
    ni = (u[1], -u[0]); ni = ni if ni[0] > 0 else (-ni[0], -ni[1])                       # into the case (toward 12)
    return u, ni
def nose_meet_arc(off):
    """where the front line meets the 6 side's arc offset `off` (0: the underside; T_BACK: the seam): (y, z)"""
    (u, _), C = _nose_dir(), C6_CASE; R = R6_CASE + off
    f = (NOSE_F0[0] - C[0], NOSE_F0[1] - C[1]); b = 2 * (f[0] * u[0] + f[1] * u[1]); c = f[0] ** 2 + f[1] ** 2 - R * R
    t = max((-b + s * math.sqrt(b * b - 4 * c)) / 2 for s in (1, -1) if True) if False else None
    ts = [(-b + s * math.sqrt(b * b - 4 * c)) / 2 for s in (1, -1)]
    pts = [(NOSE_F0[0] + t * u[0], NOSE_F0[1] + t * u[1]) for t in ts]
    return min(pts, key=lambda q: abs(q[1] - (R6_CASE + off + C[1])))                     # the upper one (the arc's top side)
def nose_meet_top():
    """where the front line meets the top (13.4°)"""
    u, _ = _nose_dir(); t_ = math.tan(math.radians(THETA))
    # f0 + s u on z = Z_PK - (Y_PK - y) T_
    s = (Z_PK - (Y_PK - NOSE_F0[0]) * t_ - NOSE_F0[1]) / (u[1] - u[0] * t_)
    return (NOSE_F0[0] + s * u[0], NOSE_F0[1] + s * u[1])
def nose_bottom_round():
    """the bottom round (R_END) between the front and the underside: (centre, on the front, on the underside)"""
    u, ni = _nose_dir(); C = C6_CASE; r = R_END
    p0 = (NOSE_F0[0] + ni[0] * r, NOSE_F0[1] + ni[1] * r); f = (p0[0] - C[0], p0[1] - C[1])
    b = 2 * (f[0] * u[0] + f[1] * u[1]); c = f[0] ** 2 + f[1] ** 2 - (R6_CASE + r) ** 2
    cands = [(p0[0] + t * u[0], p0[1] + t * u[1]) for t in [(-b + s * math.sqrt(b * b - 4 * c)) / 2 for s in (1, -1)]]
    cen = min(cands, key=lambda q: abs(q[1] - 4.0))
    tf = (cen[0] - ni[0] * r, cen[1] - ni[1] * r); d = math.hypot(cen[0] - C[0], cen[1] - C[1])
    tu = (C[0] + (cen[0] - C[0]) * R6_CASE / d, C[1] + (cen[1] - C[1]) * R6_CASE / d)
    return cen, tf, tu
def nose_top_round():
    """the top round (R_TOP) between the top and the front: (centre, on the top, on the front)"""
    u, ni = _nose_dir(); t = math.radians(THETA); r = R_TOP
    nt = (math.sin(t), -math.cos(t)); dt = (math.cos(t), math.sin(t))                    # down from the top line; along it
    pt = (Y_PK + nt[0] * r, Z_PK + nt[1] * r); pf = (NOSE_F0[0] + ni[0] * r, NOSE_F0[1] + ni[1] * r)
    det = dt[0] * (-u[1]) - dt[1] * (-u[0]); rx, ry = pf[0] - pt[0], pf[1] - pt[1]
    s = (rx * (-u[1]) - ry * (-u[0])) / det; cen = (pt[0] + s * dt[0], pt[1] + s * dt[1])
    return cen, (cen[0] - nt[0] * r, cen[1] - nt[1] * r), (cen[0] - ni[0] * r, cen[1] - ni[1] * r)

SLUG = 'v4'
