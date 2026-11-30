# CAM handoff: making the programs for the HEMISTICH calibre

For the Claude who runs this. Hudson commits his filled-in shop report to `packages/hemistich-calibre-001/shop_report.json`
(he works in the repo on Adam's GitHub account). Your job: make the programs for the Air from the report, check every one in
the simulator, and commit back programs and setup sheets that are safe to run. Read this whole file before you run anything.

It goes in two rounds:
1. **First report** (chuck, bits, stock, no fits yet): make **J00, the fit coupon**, and **J01, the fixture plate**. Nothing
   else: every other part has press fits that come from the coupon.
2. **Second report** (the coupon read, `fits` filled in): make the parts: the sheets, D1's two sides, the stem, the jigs.

## What to read first
- `VISION.md`: the entries "v3.3" through "the production package". They cover what the calibre is and why each part is shaped as it is.
- `tools/cam/*.py`: the CAM library. Each file's header says what it does and why.
- The shop report (`packages/hemistich-calibre-001/shop_report.json`): Hudson's measured bits, stock, fits, and what's done.
- **The chuck numbers.** Hudson measures them on the claude.ai page "Air Chuck Measurements"
  (https://claude.ai/artifact/DbkxRjW6Xj9WQw7owWpaxB). It saves to its own store: read it with the ArtifactData tool,
  `get`, collection `sheets`, doc `chuck`. The `values` keys match the page's drawings: A1 is the jaw position; D1 and D2
  run from the headstock's right edge to the chuck face and to the jaw face; E1–E5 give the jaws' outside reach on 3/8" rod
  and 1/2" square; F1–F5 are the tailstock. If he worked offline, the same numbers are in the report under
  `machine.chuck`. Every 4th-axis program (the stem now, the case later) needs **D2**, because X is measured from the
  headstock's edge, and **E2/E4**, because the cutter keeps at least 2 mm clear of the jaws. Without them, don't make a
  rotary program.
- **What Makera publishes about the chuck** (checked 2026-11-30): SAN OU K02-50, 50 mm, M14×1, four reversible jaws.
  "Standard" is for small stock and "reversed" for large; it ships reversed. There's no official grip range; seller listings
  say about 1–33 and 16–50 mm. The stem's 3/8" rod most likely wants the jaws in standard.

## The one command
```
python3 tools/cam/calibre.py --report packages/hemistich-calibre-001/shop_report.json --material delrin
```
It writes `packages/hemistich-calibre-001/jobs/<job>/` for each job: `<job>.nc` (the program), `<job>-sim.png` (the simulated
cut), `<job>-setup.png` (the setup sheet), and `<job>.json` (what was checked). Use `--jobs J05,J06` for some of them, and
`--material brass` for the brass build.

## Rules that are never bent
1. **Every program is simulated before it goes out.** `<job>.json` → `sim` must be `{}`. Any `crash` (a rapid through
   material), `shank` (the 1/8" shank rubbing: the bit can't reach there), `fixture` (cutting too deep into the fixture) or
   `keepout` (a pin or screw head in the path) stops that job. Fix the cause; never hand it over with a flag.
2. **Unreached material is reported, never hidden.** `unreached` lists what no bit got to, with where and how deep. A tab
   nub is expected (`tab_nubs`). Anything else gets explained to Hudson, or the design gets a fix in the sim first.
3. **Pilots are hand work.** `pilots` lists holes milled only part of the way, because no bit reaches through. Hudson
   drills those through by hand and taps them. Each one goes on the setup sheet.
4. **mm only.** G20 (inches) halts the Air. The post never writes it; don't add it.
5. **The measured numbers win.** If the report says the 1/8" sheet is 3.28 thick, that's the thickness. Through cuts go 0.10
   past it, and the stack heights in the assembly notes change. Tell Hudson what changed.
6. **Fits come from the coupon.** Until `fits` in the report is filled in, every press fit is a placeholder. Re-make the
   plates after the coupon, not before.
7. **Don't run anything on the machine yourself.** You make programs; Hudson runs them.

## The conventions every program follows
- **Origin:** the blank's front-left corner, at Anchor 1 plus the blank's offset on the fixture. Z0 is the blank's top (Auto
  Z Probe). The setup sheet gives the offsets.
- **Workholding:** the J01 fixture plate. Blanks are screwed down through holes the first op drills while top clamps hold
  them. The program pauses (`M600`) to screw down and unclamp.
- **The flip (D1):** two 1/8" dowel pins, symmetric about the blank's centre line. The blank turns over left to right
  onto the same pins.
- **Cut order in a flat job:** engrave, the insides (largest bit first, each smaller bit cutting only what's left), holes,
  then the outsides down to the tabs.
- **Tool changes:** `M6 T#`. The controller asks for the bit and measures it. The header lists every T number and bit.

## What to commit back
- The `jobs/` folder: programs, setup sheets, simulations.
- A short note listing what changed from the last set (fits, thicknesses, bits) and every flag that needs hands: pilots,
  tab nubs to file, anything unreached.
- Questions for Adam about anything that would change a part's shape. Those decisions are his.
