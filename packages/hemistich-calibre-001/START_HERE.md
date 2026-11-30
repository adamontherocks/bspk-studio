# HEMISTICH calibre No. 001: start here

Hudson, this folder is the calibre's production package for the Carvera Air, delrin first. You measure, cut and write down
what you find. Claude makes every program from your numbers. Nothing here asks you to do CAM.

## How it goes: two rounds
1. **Measure.** The 4th axis's chuck, your bits and the stock (below). Commit `shop_report.json` to this folder. Claude
   makes the first two programs from it: **J00, the fit coupon**, and **J01, the fixture plate**.
2. **Cut the coupon and read it.** It tells us which pin holes press, which screw holes bite, and how the gears mesh. Write
   that in the report and commit it again. Claude then makes the real parts (the plates, D1, the wheels, the stem) from
   real numbers.

The programs in `jobs/` now are drafts, checked in the simulator so you can see what's coming. **Don't run them**: they were
made before your measurements.

## Round 1, part 1: measure the 4th axis (about 10 minutes)
Open **Air Chuck Measurements**: https://claude.ai/artifact/DbkxRjW6Xj9WQw7owWpaxB
- It has drawings of the chuck face, one jaw, and the 4th axis from the front, each measurement lettered to match.
- Type each number as you go. It saves itself, and Claude reads it straight from the page.
- The numbers that matter most:
  - **D2:** headstock's right edge to the jaws' front face. Every 4th-axis program's X is measured from that edge.
  - **E2 and E4:** how far the jaws stick out while gripping 3/8" rod and 1/2" square. The cutter keeps out of that zone.
  - **F1–F5:** the tailstock.
- The grip range (section B) is optional: our stock is well inside the chuck's range.
- If the page won't open or won't save, open `air-chuck-measurements.html` from this folder instead (it works offline),
  tap "Copy all as text" and paste the numbers into the shop report under `machine.chuck`.

What's already known, so you don't have to look: the chuck is a SAN OU K02-50 (50 mm, M14×1 onto the headstock, four
reversible jaws, tightened with the two wrenches in the box). Makera ships the jaws "reversed" (for large stock). Our 3/8"
stem rod will most likely want them in "standard". The community guide "4th Axis Chuck Basics" shows the swap.

## Round 1, part 2: the shop report
Copy `shop_report_template.json` to `shop_report.json` in this folder and fill in what you can:
- the firmware version (type `version` in the controller's console);
- the bits you have, measured (cutting diameter, flute length);
- each stock's real thickness, measured at the corners.

Leave anything you didn't measure as `null`. Commit it, and tell Claude it's there.

## What's in this folder
| File | What it's for |
|---|---|
| `START_HERE.md` | This page |
| `air-chuck-measurements.html` | The chuck page, offline copy |
| `shop_report_template.json` | What you measure and commit back |
| `CAM_HANDOFF.md` | For the Claude who makes the programs (you don't need it) |
| `jobs/J01` | The fixture plate (draft): program, setup sheet, simulated cut |
| `jobs/J05`, `jobs/J06` | The main plate (D1), side A then side B, with the flip diagram (drafts) |

## The setup sheets
Each job has a `-setup.png`: a top view of the fixture at Anchor 1 with the blank's place, the dowel pins (filled discs), the
screws (crossed circles) and the clamps (hatched). It also shows the work origin, the bits in the order the program asks
for them, numbered steps (every pause included), and what to check before you unclamp. Read the sheet before you load the
program.
