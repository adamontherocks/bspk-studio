# BSPK Studio — Vision and Working Record

**Owner:** Adam Williams · **Engineering partner:** Claude · **Written:** 2026-11-06
**Covers:** the full conversation of 2026-11-03 → 2026-11-06 that produced this tool, plus every plan, decision and open question it raised.

This is the source of truth for *what BSPK Studio is for and how we build it*. `SIMULATOR_SPEC.md` (2026-11-03) is superseded by this document; it describes an earlier, Fusion-centred, watch-specific plan that was abandoned (see §4).

Status tags used below:
- **AGREED** — Adam said yes, or it's built and he accepted it.
- **PROPOSED** — discussed, Adam reacted positively, not yet built or not yet confirmed in detail.
- **OPEN** — a question nobody has answered yet.

---

## Contents

1. [The goal](#1-the-goal)
2. [The people and the tools around it](#2-the-people-and-the-tools-around-it)
3. [Working agreements](#3-working-agreements-non-negotiable)
4. [How we got here: decision history](#4-how-we-got-here-decision-history)
5. [What exists today](#5-what-exists-today)
6. [The product model going forward](#6-the-product-model-going-forward)
7. [Build order](#7-build-order)
8. [Open questions](#8-open-questions)
9. [Lessons paid for](#9-lessons-paid-for)
10. [Reference data](#10-reference-data)
11. [Glossary](#11-glossary)

---

## 1. The goal

**Ultimate goal (Adam):** hand Claude a sketch or an image and work together until it's a STEP file. Not "Claude converts a picture to geometry" — that doesn't work and pretending it does is the failure this project exists to get past. Instead: a design surface where Adam shapes parts directly, Claude does the engineering, and both can see the same model.

**What BSPK Studio is:** a universal **parts builder** — a browser simulator where a designer has complete control over the design of parts and their locations, and an engineer (Claude, plus automatic validation built into the sim) checks fit, function and physics, reports conflicts, and proposes or makes corrections.

> "my 'goal' is to build a sim that can bridge engineer with builder. 2 different thought processes and specialties boxed into one user friendly sim."

> "this ui is essentially a bridge or partnership for a designer and engineer. but the designer holds the reins."

**The kind of machine it's for.** Hudson's phrase, which Adam adopted: *Rube Goldberg machines.* Individual, multi-part packages of parts that interact, with strict tolerances, that also "go swoop, and whirr, as the designer sees fit."

> "this isnt going to be a barrel. this is going to be three swirly whirlys that go round and round with multiple transmissions, and may end up wanting to change the size of one because the designer says so and then you have to figure out all the new interferences and transmissions … that size is the new truth and the rest will need to be discussed as it needs repair."

**The watch/clock movement is the beta, not the product.** It's the test bed because it's a strong foundation: gears, transmissions, rates, supports, tight packaging. Everything built for it must be universal (gears, shafts, plates, bridges, sketched parts), with watch-specific logic kept in project data, never in the core.

**Why it matters to Adam.** He is half designer, half engineer:

> "you have no idea what its like to be 50% designer and 50% engineer. i can do both sides, but i cant do either side well. try explaining why the wall needs to go swoopy woopy dippy dive to an engineer and listening to the rebuttal. meanwhile if they can understand it enough to accept my why, im talented enough to hear the actual reasons it cant and what compromises can be made. this ui is potentially the tool that lets me design and build, while being assisted by ai, and automatic validation."

**Speed is the point.** A sketched-part approach that is far faster than Fusion or Plasticity for getting a concept shaped, fitted and checked in context; then export STEP to Fusion/Plasticity for detailing and manufacturing prep.

**Long horizon (Adam, 2026-11-03).** Learn the workflow while the machines arrive and the tech matures: 3D printing now; Makera Z1 (owned) and xHorse WM-100 (on the way) for 3-axis; in 2–5 years 5-axis milling or metal printing (XSnow's ~40-micron metal printer was about to hit Kickstarter). "eventually i want all this learning to land me as a skilled designer and developer for these types of machines."

---

## 2. The people and the tools around it

| Who / what | Role |
|---|---|
| **Adam** | Designer holding the reins. Places and shapes parts, decides what is locked, decides intent. Also does electronics, firmware, materials, CAM. |
| **Claude** | Engineer: research real dimensions, gear math, kinematics, interference and support logic, conflict reports, code for the sim and the CAD export. Asks the engineering questions ("is this going to fabrication? fixed axles or bearings?"). |
| **The sim's built-in engineer** | Deterministic code Claude writes: meshing solver, collision checks, auto-adjust. Fast and exact at geometry, but it is *rules*, not judgment. Judgment needs Claude in the loop (§6.2). |
| **Hudson** | Collaborator; coined "Rube Goldberg machines". |
| **ChatGPT** | Earlier ideation partner: Hemistitch concept artifacts and the Motion Works Study 029 viewer. Good at kinematic animation; blind to geometry, space and manufacturing. |
| **Gemini** | Renders/concepts as inputs. |
| **CadQuery (OpenCASCADE)** | Generates true-B-rep STEP and STL from Python. Replaced Fusion in the generation path (§4, 2026-11-04). |
| **Fusion 360 / Plasticity** | Manual detailing and manufacturing prep *after* export. Optional; one-way handoff (§6.7). |
| **Makera Studio / machine CAM** | Toolpaths. "all the cnc machines im intending to use have ai assisted cad so that helps." |

**Lane boundaries (agreed 2026-11-03):** Claude owns sim architecture, parametric geometry, checks, export. Adam owns electronics selection, firmware, timing scheme, materials, finishing, CAM. Shared: geometry decisions, assembly order, access points.

---

## 3. Working agreements (non-negotiable)

These came from hard corrections. Every future session should read them first.

1. **Listen, ask, research, be available. One step at a time.** "i want this to build slowly, accurately, efficiently, and in single paced steps." Adam: "you usually get an idea from me and attempt to build a skyscraper."
2. **"Can you X" is a capability question, not a go-order.** In exploratory chats answer how it would work; build only on a clear go. Confirm in one sentence when unsure.
3. **Chat before building.** When Adam says "lets just chat" or "dont build yet", produce no code.
4. **The canonical response pattern:**
   > "i want the center wheel larger" → "ok, let me take a look at that.... i see interference at the x. what do you wanna do about that"
   NOT "i saw interference so i rebuilt your whole thing."
5. **Never silently change things.** Every automatic change is logged, explained and undoable. One undo reverses a change and all its automatic fixes.
6. **The designer holds the reins.** The engineer makes the cost of a design choice visible and offers compromises; "no" is reserved for real physics/manufacturing limits and always comes with reasons and options.
7. **No false confidence.** Never claim something works, matches or is validated without checking it in the running sim and, for shapes, comparing against the reference visually. "I validated that JavaScript didn't throw" is not validation.
8. **Reference first.** For any part based on an image, open the reference *before* writing geometry. Describe what you see; Adam corrects; then build; then compare render to reference; iterate.
9. **Words can't carry shape.** "describing tonneau isnt a thing… you have to see it, reference it … produce it, compare it, adjust it, compare, adjust, compare, then validate." Shape needs direct manipulation (control points, polysplines) and image references, not prose specs.
10. **Universal, not watch-specific.** No watch-named folders, primitives or assumptions in the core.
11. **Don't ask Adam for impossible inputs.** "ok human, give me the x,y,z coordinates of a multifaceted chamfer" is not an acceptable ask. Give him tools to show it instead.
12. **Report honestly at the end of a turn:** what changed, what was tested and how, what's not done, what's not verified, what's uncommitted.

---

## 4. How we got here: decision history

### 2026-11-03 — Workflow theory

- **Fusion MCP vs "the API".** No API gives Claude direct sight of geometry; everything is pixels or numbers. Structured state dumps are the real feedback channel; screenshots are the sanity check.
- **Adam's original workflow idea:** ideate with ChatGPT → Claude validates the geometry → Python → STL to print / STEP for the Makera Z1.
- **What "validate" means**, four checks: kinematic (ratios, direction), geometric (involute profiles, module, undercut, centre distance), spatial (fit, interference, clearances), manufacturable (can the printer/mill resolve it).
- **Scale decision:** desktop size for 3D-printed proofs, "inches even… a 8"x1.5" movement package". Electric-motor driven; no balance wheels or springs for now ("i want to prove mech, not make my own oscillating organs"). Makera later to downsize and learn CAM.
- **Gear Composer** artifact built prematurely ([link](https://claude.ai/artifact/L3UrsmLntHYJRhg7twhLCb)). Lesson #2 above was recorded.
- **Hemistitch review** (ChatGPT artifacts): Compact Candidate C1 and Motion Works Study 029 (numbers in §10.4).
- **Simulator idea confirmed:** Adam talks through the design and provides sketches; Claude places parts in a simulator to check spatial relationships, interference and compatibility; converge to a proofed model; then CAD.
- **Image → case parts:** honest self-rating 5–6/10 first pass, 7–8 after iteration. Inventing a mechanism the photos don't show (e.g. how lugs articulate) rated 3–4/10 and must always be flagged.
- **Hemistitch desktop demonstrator concept** (the first project in mind, still **OPEN**): articulating-lug case (case middle, bezel, caseback, 4 lugs, faux crown, optional printed crystal, bought metal screws) plus a custom movement (main plate, bridges, gears, two time-telling discs, dial plate, motor + ESP32 + battery bracket "attached to or inside the movement the way a battery or the barrel spring would. keep the concept cohesive to a true mechanical watch"). Confidence 6–7/10 for a bench demonstrator in 2–4 months of weekend work; electronics the softest piece.
- **Motor "bible"** chosen and ordered (§10.5).
- **AXIS vs Hemistitch:** AXIS (repo `Next-Step-Inc/bspk-axis-v1`) is the *case* reference, scaled ~4× to ~8" wide; the ChatGPT movement was an arbitrary package.
- **Capability list for the sim** (most still valid as a backlog, §6.13): orbit/zoom, view presets, sections, visibility, x-ray, explode, measurement, parametric parts, add/remove/duplicate, groups, locks, colour by function, materials and methods with constraint callouts, interference, clearance targets, articulation sweeps, time-driven gear rotation, save/load JSON, snapshots, undo, export, reference images pinned to planes, SVG import, notes on parts, screenshots. Adam: "yeah, id say all the stuff. undo stack sounds awesome. highlightable labels… click on the label and it highlights the part… or even hide the part(s)… both on demand and save sweeps." Hosting on GitHub so it's accessible anywhere.
- **Universal architecture** (library of primitives + project compositions), repo named `bspk-studio`.
- **v0.1 built** (cushion case, sliders, parts panel, undo, save/load) as an artifact and local files.

### 2026-11-04 — The reset

- **The cushion failure.** v0.1's "cushion case" was a tonneau-proportioned slab, built from the word, without opening the reference images Adam had asked repeatedly to be the ground truth. Adam: this is the same failure as his attempts 6+ months earlier. Lessons 7–9 in §3. Claude's later correction from the reference: Hemistitch case is near-square, big corner radii (~¼ of side), very subtle sagitta on all four sides, lug tabs projecting straight up/down from top and bottom edges (not 45° corners).
- **Repo and hosting set up:** `adamontherocks/bspk-studio` (public; Pages needs public on a free plan), Pages deploys `/sim` through a GitHub Actions workflow. Commit cadence, all three tiers (Adam: "do a and b and c"): `[iter]` granular commits, `[checkpoint] <name>` + tag at rest points, `[session-start]`/`[session-end]` + tag at session boundaries.
- **Adam's core statement of intent** (the message that redefined the project): narrow specs for progress; watch movements are the example vehicle; ultimate goal is image/sketch → STEP together; he wants to say "use this part X", have Claude research real dimensions and build it in the sim; give a picture ("two discs like this"), rough dimensions, then Claude does the watch logic, transmissions and math to fit the package, connects parts and evaluates interference. Plus:
  > "id love to have a way to indicate areas on the model that i want or dont want. or a way to mark something with the mouse so you can 'see' where i am talking about. id love to have the same control over every part in the sim … and be able to add things like polysplines to the parts so i can physically change the parts shape myself … a part doesnt just need to fit, it needs a cool swooping curve that twists and narrows and then gets wide at the end again.... words cant do that.... i need to be able to use a polyspline to change a parts x, y, and z surfaces."
- **Seven layers** Claude proposed, which Adam said were "way more in line": primitives, scene (JSON source of truth), rendering, **marking** (click a face/edge/point and name it so both can refer to it), parameter editing, analysis (interference, transmission, clearance, sections), freeform (polyspline profiles; full 3D control later). Lock/unlock so "one brain doesn't always overrule the other."
- **Pipeline proven:** a parametric involute gear built in Fusion via the MCP bridge, exported STEP; then the same gear in **CadQuery** (pure Python) with identical bounding box; its STEP re-imported to Fusion as one clean body (627 faces).
- **Fusion removed from the generation path (AGREED):** "yeah i see no reason for fusion then. manual if i want it and in that case we just open and export … 90% of this will be 3d printed till we get it going then we add a 3axis to improve material, decrease size of parts, and improve tolerances."
- **Sim restarted from scratch:** single involute gear page with CadQuery export script; browser-computed volume matches CadQuery exactly (207.7252 mm³ for m0.5 z24; 288.7127 mm³ for m0.3 z60). Fixed a too-shallow root that would have interfered by 0.14 mm.
- **Watch train built** at Adam's request: no cannon pinion (each hand on its own arbor), barrel as the motor, faux escape wheel stepping per beat, labels, hover, explode, focus, separated parts. Tooth counts from a sourced 43 mm example (§10.2).
- **"Step 1": sizeable, movable, collaborative gears.** Adam: "the real magic comes when you let me control the parts … if i scale one, it automatically scales the others and avoids interferences … add more gears … define new functions… 'i want this wheel to turn at 1rpm, or 1rph' you can add reductions and teeth as necessary but a living machine. the input and outputs defined by me while the engineering is built by you." Split into: step 1 resize/move with a solver (built), step 2 add gears (not built), step 3 rate targets with teeth/stage synthesis (not built).

### 2026-11-05 — Locks and parts

Adam's feedback on step 1:
1. Thickness control; "future parts will need x, y, z, and scale."
2. The solver rejected his placement (stacking hour wheel, minute wheel and minute hand at 10 mm) and moved his parts. "i want the ui to let me put parts where i want them and the gear train adapt."
3. The minute wheel must be its own gear on its own driven shaft.
4. Reduction gears should adapt to the gears around them.
5. An X/Y/Z move controller; click-dragging was unreliable.

Then: "i would want control over the hand placement so maybe we need a way to lock and unlock parts as user defined vs claude adjustable … lock and unlock control for every part. user defined." Much of his mainplate clashing came from the UI difficulty of moving parts, "especially the minute hand since it was trying to do two things."

**Built and accepted ("this is pretty good… i think we can move forward with this"):** lock per gear and hand; X/Y/Z/scale/thickness per part; move arrows; minute wheel on its own arbor via a minute intermediate; solver that never moves locked parts; logged conflict reports with concrete options; merged repeat edits. Details in §5.

### 2026-11-06 — From clock to parts builder

Adam: thickness changes were buggy on gears with reductions. More importantly, many conflicts are artificial:

> "things like shaft diameter, and where the assembled shafts are presenting are creating potentially unnecessary conflicts. in a watch for instance, bridges and main plates can cantilever those parts so having a main plate suspend all the shafts is creating conflicts … the ui should really be 'parts'. i want control over the parts and their locations, then have you run conflict tests on them … if i were to manufacture these parts i would use shafts, bridges, additional plates, reductions that are attached to their relative gear, etc. how can we proceed, while also releasing these constraints, and still give you conflict resolution opportunities?"

The chat that followed produced the model in §6: a lock-driven workflow, parts-first modelling, the x-ray sketcher and cage modeller, editable sketched parts, STEP export to Fusion/Plasticity, intent notes, and a small-steps build order.

### 2026-11-06/07 — First use of the record and sketcher; quick edit

Adam tried the record and the 2D sketcher on a Hemistitch-style layout: hour and minute wheels enlarged to 18 mm and lifted to 13 mm, off the plate, to isolate them. He liked grid snap and inserting dots anywhere on the polyspline ("epic"). His log showed every remaining clash came from arbors modelled down to the mainplate (the §6.3 problem, now with a real example), and that his 21.46 mm center wheel had been shrunk back to 12.05 mm by later edits because it was unlocked.

He asked for two speed-ups, both built 2026-11-07 (§5):

> "on the label displayed in the orbit viewer, we need to have the ability to lock and unlock there … to move around and then lock again."
>
> "when you select the part to edit, maybe have the adjustments pop up beside it in a small window … a quick edit box when you unlock it and a manual close if you wanna leave it unlocked. or it closes when you lock it. beats having to go over to the right toolbar and scroll."

That evening the Mac's battery ran out mid-session (it hibernated, nothing on disk lost). The sim's autosave restored the layout exactly; only the in-page log and undo history were gone. The full log was recovered from the chat transcript into `scenes/bspk-scene-2026-11-06_1604-recovered.json`.

### 2026-11-07 — Freedom first: axes, not shafts

Claude proposed shafts with real ends as the next step. Adam turned it around:

> "how do we just ignore shafts until i decide i want shaft? techincally all the gears will require them, but i dont know if i want the shaft as a pinion, or the gear on a bearing. i dont know if i want bearings, or jewels. i dont know if i want a bridge or a plate.... how do we remove the shafts and simply add what i need when i decide i need that."
>
> "as the designer and goal of this program, i want freedom to move, add, subtract, create, build any part or any thing i dream up necessary. so no interference unless a part collides is the real start … let me do what i think needs to be done, then i can ask you for guidance or interference resolutions."

Agreed as the rule for the whole tool (§6.0). First step built the same day: arbors became bare **axes** (§5). He also wants a parts library eventually, including saving his own parts to it.

### 2026-11-07 — A colour code for red-green colour blindness

Adam asked why the hour wheel and hour intermediate were clashing. They weren't: the Hours group was pink, and pink reads as red to him.

> "i have a red green color deficiency so the pink shows up as red for me … what about everything is white. selected parts are blue. and interferences are red?"

Built the same day (§5, *Colour code*). Rule from here on: nothing in the tool signals by red vs green (or pink, amber vs red) alone; every colour that means something also has a shape, symbol or word. Cost: transmissions can no longer be told apart by colour; labels name every part and Focus still isolates one transmission.

### 2026-11-07 — Every part is a shape; boundaries are opt-in

The minute wheel was flagged for hanging past the movement edge. Adam: the mainplate "doesnt have a part nature… if i want to bore a hole through it or edit its edge profile i would need some polysplines … i just want total freedom and control to quickly and easily manipulate shapes." Claude proposed one model for every non-gear part (§7 step 3): an outline of sharp/smooth dots, pushed to a thickness, with cuts and edge rounds, all editable; gears share it, with the teeth generated and everything inside them the designer's.

On the edge flag: "technically in this situation i should be checking myself so a perimeter flag on floating parts isnt a normal flag … i would need to assign something as a boundary for it to need to normally flag." Built the same day: the plate edge no longer flags or pulls parts in (§5); a part becomes a boundary only when Adam marks it (§6.0 rule 5). The minimum gap stays a clash. He then floated a project setup box (§8 Q13).

### 2026-11-07 — Sketch to part, slice 1

Adam: "the 3d extrude of the sketch to a part to test the experience with the polyspline edges and how that interfaces and interacts in the orbit view." Two decisions with it: "the hands are like any other part, manual control" (§8 Q11 answered: hands stay put, they don't ride with their wheels), and "any part we import or co-design at project start needs to be editable. so something like the mainplate needs that ability for sure. hands, etc." (§6.0 rule 6). Collisions for drawn parts wait until the design goals are clear ("we can work on collision requirements after we figure the design goals out"). Built the same day (§5, *Drawn parts*).

### 2026-11-07 — The back outline, and what this tool is for

Adam asked whether the new edges an extrusion makes could carry their own dots. Claude split it: the back outline (cheap, a loft) first, the edges running through the thickness (curved walls, Coons patches, medium) second. Built the back outline the same day (§5).

Adam on why this matters, worth keeping as the product's reason to exist:

> "so many projects ive done with you have suffered from not being able to communicate "parts" and youre always suggesting i go produce it in fusion, but 1 i dont have the skills to do a lot of the stuff i want to do, and 2, the parts are always design influenced, meaning i need to be able to manually adjust it around to make it do something complex, or most of all very difficult to use words to explain, and reference images just dont get you to "see" it. so this should be a useful translator. i could see me asking you to build a bridge have it connect to the axis of this gear and attach over here to a perimeter wall. maybe even give you a polyspline or a sketch in the ui as a guide. you make it a "part" and then i can go in and manually adjust it to look good, or do what i wanted it to do, and then you get to fact check it against function."

The loop: Adam asks (words plus a guide sketch or polyspline) → Claude builds the part in the scene → Adam shapes it by hand → Claude checks it against function. Claude can already drive the sim from a session (`window.studio`), so "Claude makes it a part" is reachable once parts can be requested by description.

### 2026-11-09 — A lost scene, a disk copy, and the joining edges

After a weekend away, the Claude app had restarted and the sim's scene (a demo part) was gone: the browser pane's storage doesn't survive an app restart, and "Save scene" can't download from the pane. No copy existed anywhere on disk. Adam: "no stakes … if there is a safety catch for that, then that was a good catch in beta." Built the same day: `serve.py` keeps the scene on disk with timed backups (§5 *Running it*). Then the joining-edge dots Adam had been reaching for ("i went looking for the side edge dots again"), with smooth walls and a flat-wall snap (§5 *Drawn parts*). He set aside lines between any two dots for now.

### 2026-11-07 — Snapping in true 3D

After shaping Part 1 by hand into a near-symmetric tapered part, Adam asked for alignment help, then sharpened it: "when im looking at a corner in 3d from across the plane and some random orbited angle, its hard to know ive created a 90 degree angle … i wont be able to know im at the same length when dragging a dot across a invisible grid at random viewing angles." He parked "Claude, make it perfectly symmetrical and fit it to the blank space" (§7 row F) in favour of this. Built the same day (§5, *Snapping*). His reaction:

> "this is the translator i have needed with you for so long.... no more "claude it needs 'more swooping'" just here is a 3d model that it should look like, now go see if you can make it fit there and tell me what breaks."

### 2026-11-10 — Hemistitch at prototype scale: the real project starts

Adam closed the beta ("its ok to abandone this one, it was just for beta") and started the project the tool exists for: the Hemistitch movement at desktop scale. One barrel and one escapement, a going train, and motion works turning an hour disc (left) and a minute disc (right). Claude's job: "produce the mechanical parts in a functional arrangement" in the sim, so Adam can move them and Claude can correct the engineering. Plates, bridges and supports come after, for the Makera Z1. He asked for a brief before anything is built. Decided that day (numbers in §10.8):

- **AGREED** 2.8 mm cast acrylic, 3×6×2.5 flanged bearings, 3 mm steel rod. Press fits everywhere: "id rather sand the hole a bit than fight epoxy."
- **AGREED** Machine rules come from Makera's own figures for the Z1 and its end mills. Adam will buy the cutter Claude specifies.
- **AGREED** Proportional growth: "the ratios of the discs, movement size, envelope, case is what we use to grow proportionally … equal proportions on the parts." The watch-sized package isn't the constraint.
- **AGREED** Hour disc: numbers 1–12, one fixed indicator at 3 o'clock, one number passes it each hour (one turn in 12 h).
- **AGREED** Discs are compound wheels: the 2.8 mm printed disc is fixed on top of a smaller gear that meshes with the motion works.
- **AGREED** Faux barrel and faux escapement (escape wheel, fork, balance) that take up their real space. Power enters at the barrel; later the barrel becomes a battery + ESP32-C + motor module that "acts outside like a barrel wheel." Adam asked Claude to suggest how to get the barrel's slow speed (stepper, other motor, or an internal transmission).
- **PROPOSED** Claude's train, scale, cutter and barrel drive (§10.8).
- **AGREED** (same day, after the brief) The barrel stays a faux barrel at its proportional size, with its own internal gearing standing in for the spring. The motor and electronics are a separate pod that clicks into the back of the movement and drives that gearing: "im not dead set on it all fitting inside a tiny faux barrel. a small motorozied aassembly that clicks into the back of the movemeent and engages the barrels transmission to power it is equally cool." New motor (geared stepper) to be bought and specced first.
- **AGREED** 1 mm cutter (module 1.0, 2.5× scale). Adam balked at a $93 premium bit for a machine that holds ±0.15 mm; any 1.0 mm flat end mill with enough cutting length will do.

### 2026-11-11 — The case bow deepens (design lock changed by Adam)

In the stacked-plate plan for the Slava version, the 48-tooth minute wheel's pocket (radius 25.2 around its arbor at −1.1, +12.3) reached y = 37.5, leaving 1.2 mm of acrylic under the case's top edge. The arbor can't move (it's set by its meshes with the center and hour arbors) and mirroring it below hits the bottom edge. Adam: "yeah top and bottom bow for y to compensate." **AGREED:** the top and bottom bow grows from 2.5 to **4.25 mm** at 2.5× (1.0 → 1.7 mm at watch scale), corners and flat height unchanged, for a 3 mm wall (2.98 measured on the sim's outline). The case at 2.5× is now about 125 × 72.5 mm at the flats and **81.0 at the middle**. Applied to the Hemistitch + Slava project's case outline; the older Hemistitch prototype project still has the 2.5 mm bow.

### 2026-11-12/13 — The round trip: Adam modifies, Claude engineers

After the plate checks and the seven fixes (barrel estimate moved in, pocket margins, P5 sliver, set B screws, alarm key, P2 through-pilots, a true case outline; §7 H6), Adam reshaped the plates by hand and asked to see how Claude "perceives" them. His mods: P5 redrawn as a crescent, a new left bridge and a new right plate in the same layer, all wrapped around the minute wheel; the right plate to be one piece with P6; the discs sunk into P6 and each fused to the gear on its own axis, so the disc units drop in from the top last; a peek window onto the minute wheel at the case's top edge.

Claude read the geometry as intent and engineered it in place (research first: Unitas 6497, ETA 2824-2, Seiko NH35, Lange Zeitwerk, a Hermle clock): edges aligned to the true case outline and to the minute wheel's space (tips + 0.75), 0.3 mm gaps between separate pieces, split ends turned square so no piece ends in a sliver; P6 recessed for the discs (0.7 round the rim, 0.5 under) with openings the units drop through; the hour rod moved to bearings in P2 and P4 (the minute wheel is too close for one in the left bridge), the minute wheel's top pivot a plain 3.05 hole between the recesses; a steady pin and screw C7 for the crescent; holes that no longer land on a part deleted; the hour stage lowered to 29.7 so the minute pinion clears both discs by 0.5. Where his words and his drawing disagreed (which gear goes with which disc) the drawing won. Re-check: 0 clashes, speeds correct, no walls under 2 mm.

- **AGREED** (Adam's answers, 2026-11-13) the right plate is one piece with P6 (solvent-weld it under P6, dowels register it); the crescent is a filler; the top-edge window stays; the discs are 5.1 thick on purpose, seated 3.2 mm deep and 2.4 proud; disc retention and the minute disc unit's single-bearing support wait for a later step ("a front plate that acts like a dial plate could retension the discs").
- **PROPOSED** retention concepts for later, each a different logic: a cap on the already-captive minute wheel arbor that overlaps both discs; a bayonet that releases the discs only at 12:00; axial magnets (check the Slava's balance first).
- Adam's verdict: "this is NOT generative work… I MODIFIED, AND THEN YOU MODIFIED… this is epic… it looks good!!!" The round trip is the point of the tool.

### 2026-11-15 — Next: a haute movement of Claude's own design

Adam: the sim is "a palette we can both paint on and sketch on and identify parts, make adjustments, communicate on." Next exercise: Claude researches traditional movement making (the BSPK repo plus online sources), then designs and engineers its own movement as a new project, as PM with free agency. Requirements: barrel and mainspring, going train, oscillator, motion works driving an unusual display (a jump hour, retrograde or similar, not a plain cannon pinion); every part in the parts list, grouped; and above all design: "HAUTE", "NOT CHEAP": crescent plates with organized asymmetry, thin bridges revealing moving parts, layers that create depth; looks first, then function. Makera and material limits don't constrain the design.

- **AGREED** the sim learns contact-driven motion (cams, levers, springs, jumpers, a full-cycle sweep with moving-part clash checks) so the mechanisms are animated and checked from the drawn shapes, not asserted. Forces, spring stiffness and heat are out of scope: logical function is the bar.
- **AGREED** parts go in the existing parts list, grouped; the parts library (§7 row 8) comes later.
- **AGREED** build basis for a hand-cranked motion study on the Z1 (timekeeping optional, faux escapement allowed): module 1 with the 1 mm end mill (a 0.8 mm bit cut Delrin gears but "was tough"; the 1 mm "had 80% less trouble"), so roughly 110 mm across; a right-angle side crown in several parts is fine; springs can be made by hand or cut; materials can be bought.

### 2026-11-15 — Crescent, Calibre 01: Claude's movement, built and checked in the sim

Adam picked concept A (Crescent) with B's kick. Claude engineered it to the end in `sim/projects/crescent.json`, generated by `tools/crescent/make_crescent.py` (layout search, mesh-height solver and the kinematic prototypes beside it).

- **Display:** a crescent bridge on the left carries a 123.9° retrograde minute track; a long blued hand pivots off-centre and crosses the movement over the balance. On the hour the snail drops, the lever flies back, and a flexible pawl on the lever kicks a 12-tooth ratchet so the numbered hour star jumps one step; a jumper seats it. One event moves both. Small seconds on the bottom bridge's lobe.
- **Changed from the concept, and why:** the hour window in the crescent became B's numbered star on the right (a hidden hour ring would have needed a full frame ring that kills the crescent's horns); Ø120 grew to Ø132 so a true 60:1 seconds train fits at module 1; the keyless works moved under the plate (no free height on top); the main plate became 13 mm with a recess for every wheel, so bridges screw onto it (rim feet would have cut into the wheels).
- **Engineering:** module 1 involute throughout (pinions 12, x +0.3; wheels x −0.3); barrel 42 → centre 12/48 → third 12/45 → intermediate 12/48 → seconds 12/36 → escape 12 (60:1 centre to seconds, the seconds clockwise because the centre turns anticlockwise); mesh heights from a solver so no overlapping wheels share a level; snail r 8 → 20 with a 6° undercut cliff (a beak) so the lever drops clear in one step; rack 36 / hand pinion 12 (3:1); pawl gap 9° gives a 26.1° push past the jumper's 15° peak; faux escapement (escape wheel turns, balance and fork swing via links); crown at 3 o'clock, 8 turns per hour. Bearings 3×6×2.5 for barrel and centre, 1×3×1 elsewhere; M2 screws; colours gold train, silver bridges, dark plate, steel mechanism, blued hands, ivory star.
- **Checked in the sim:** speeds; no gear clashes; module ≥ 1; 12 fly-backs in 12 h on the hour; 12 kicks, none short; pawl flex 1.28 mm; no drawn part in a wheel's space; no moving part colliding through 12 h. Live: at 2:59:58 the hand flies back and the star steps 2 → 3 together.
- **Not modelled:** forces, spring rates, the real escapement's lock; the stem and winding pinion are still parts (the sim can't turn parts about a horizontal axis).

### 2026-11-16 — Crescent: soundness and producibility pass

Adam asked for the interference checks, the logic of the whole movement, a moving barrel and escapement, and proof it can be made before he starts his design contributions. New checks found real faults the first build hid; all are fixed and the Checks panel is green (15 items, five of them proofs run in `tools/crescent/`).

- **Faults found and fixed:** the barrel bridge's outline had lost the barrel's bearing boss, and the return-spring stud stood in air (the generator now refuses a boss or cut that isn't on its part); crescent columns stood on bridges (now found on solid plate); the minute-hand and barrel arbors ran through solid cocks; the keyless pinion cut into the plate, its bridge and the pin wheel; the Archimedean snail read up to 1.1 min off; the barrel ratchet's teeth faced the wrong way, so the click never locked and the snail's cliff could be driven backwards; the rack meshed 0.35 mm too tight; the lever and rack shared the snail's and hour ratchet's level and overlapped them (a too-wide "meant to touch" exemption hid it); the click's blade grazed the tooth tips; the plate had knife-edge cusps and islands between crossing recesses; 0.5 mm acrylic lips under the big bearings.
- **What changed:** keyless works rebuilt (stem in a plate channel under a strap, 8-leaf winding pinion generated against 24 steel pins on the pin wheel, keyless bridge on two spacers; one crown turn = 5 min; stem, pinion and crown turn in the sim); linear snail generated from the lever motion it must give, cut for a Ø1 feeler pin; the lever (one piece with an involute rack, shifted −0.40) moved to its own level with Ø1 steel pins reaching down to the snail and the hour ratchet; star, jumper, barrel ratchet and click up 1.4 mm; a real two-nose escapement (15 ramp teeth rock the fork ±4.3°, the fork's slot swings the balance ±42°, 1.5 beats a second, no lock so it never stalls); a barrel cover with the mainspring cut through it; a hooked click; cusp and island trims in the plate; bearing flanges under the bridges.
- **Engine (`sim/mechanism.js`):** parts that turn about a horizontal axis; table links (the escapement, solved offline, played against the escape wheel's angle); round noses and pawl tips; a "reads the time" check; an escapement check over one tooth in fine steps; proofs listed in Checks; and "meant to touch" now lets off only 1.2 mm round the touching point.
- **Proven offline:** `keyless.py` (pinion as the end mill cuts it, no interference, drives both ways), `escapement.py` (no jam over a full turn, margin 2.0°), rack and click logic in `make_crescent.py`, `produce.py` (every part rasterised for a Ø1 end mill: unreachable corners, walls under 0.8 mm, floors under 0.6 mm, and the root rounding the tool leaves never meets a mating tip).
- **Still open (production, or Adam's call):** pointed tooth tips 0.39–0.56 mm on the ratchets, star and escape wheel; the hand cock's index spur tip 0.67 mm; escapement ramp push angle 53° and snail 40° (forces); the crown turns one way only (the click protects the snail); hand-cranked, the balance buzzes (15 escape turns per crown turn); in the last 20 s before the hour the feeler pin rolls over the snail's edge and the hand eases back 1.1° before it flies back.

---

### 2026-11-17 — Crescent: plates instead of risers, one face per part

Adam's review: "stray tower pieces" of main plate standing between wheels; the fork's open slot could lose the balance's pin, especially when a hand-cranked train buzzes it ("needs an enclosed axis around the fork and the contact to the balance wheel"; wider fork and balance for the material); and the risers went against his original criteria: build vertically with plates ("you defaulted to cheap standoffs"), each a standard 3-axis cut on the Z1 from one face. **AGREED** (his answers): his stock is acrylic 2.8 mm, 1/4", 3/8" and 1/2"; lower plates may get extra thickness or steps; a plate may be milled from its bottom, with countersinks on its true top drilled by hand, or plain-head screws on top where nothing passes over; 1 mm bits longer than standard only if cheap (about $10).

- **Towers:** the generator now finds plate left standing between recesses (level by level from the top: a piece nowhere 5 mm wide that carries no screw) and cuts it down to the highest floor beside it. Four found (the tallest a 1.5 mm sliver standing the full height beside the barrel); `produce.py` checks for towers with a different rule (a small piece cut off from the rest at some depth) and finds none (on the old plate it finds all four).
- **Escapement:** the fork's tail closes into a ring round the balance staff (the window clears it by 0.3 mm over the swing); a Ø1 steel pin on the ring's far side runs in a closed radial slot in a Ø8.5 roller on the staff, so the pin can never leave. Escape wheel, fork, roller and balance 2.0 mm (from 1.2). Cost: the balance swings ±32.7° instead of ±42° (keeping 42° needed taller escape teeth, harder to crank). Re-proven in `escapement.py` (no jam, pin captive, 1.0 mm of Delrin round the pin hole, 1.2 between slot and staff).
- **No risers:** the four crescent feet, the hand cock's foot and the two M2 spacers are gone. A crescent rim plate (3/8") on the left and a smaller counter-crescent rim plate (3/8") on the right stand on the main plate and carry the crescent and the hand cock; both are milled from below, with pockets that sit over the bridges' feet. Under the main plate, a setting plate (1/4", milled from below) and a keyless plate (3/8", milled from the top) hold the stem in a channel half in each, the winding pinion, the pin wheel and the keyless arbor's lower bearing; two M2 × 20 screws come up from below. The main plate's underside is now flat; the keyless arbor's upper bearing sits at the third wheel's recess floor.
- **Stock and heights:** main plate 1/2" (12.7, from 13), bridges, crescent and hand cock 2.8 (from 3.0, 2.5, 2.0); the top level rises to 22.2 on the rim plates and the motion works spread into the extra height.
- **One face:** every flat part is milled from one face (4 from the top, 6 from the bottom, the rest cut right through). The right bridge and the crescent are milled from the top (two lower bearings; the engraved track), the other bridges and the hand cock from below; a big bearing milled from the top sits in a seat over a bore right through (no thin lip).
- **Side window:** a slot cut into the main plate from its edge to the balance well, closed above by the crescent rim plate, shows the balance from the side.
- **Engine:** moving parts are checked as their material (outline minus through holes and slots), so a pin in a closed slot counts as clear; a negative control (the roller's slot deleted) flags the pin at 0.77 mm². A new "One face each" check (the old design fails it: the main plate and right bridge had cuts from both faces). The rod check no longer treats a pin set off an arbor as part of that arbor. Parts keep a `mill` face.
- **Bits:** cheap 1 mm end mills have 3–4 mm of flute and none longer turned up near $10 (long-reach 1 mm are $48–94), so the design keeps 1 mm work within 3 mm of the milled face; `produce.py` now reports how much flute each bit needs below where its 1/8" shank can follow, and writes a "Made on the Z1" proof into the project's Checks. Its first run caught the winding pinion's square-cornered window and pocket (their corners needed a 1 mm bit 6.35 and 5.2 mm deep); they are now round-ended slots a 1/8" bit cuts. Worst now: 1 mm 2.0 mm, 2 mm 1.6, 1/8" 12.7 (the main plate's outline).

### 2026-11-17 (evening) — Free editing: checks on request, far fewer dots

Adam's first real edits locked the sim: selecting a part usually lands on a dot (a tiny drag), and every change reran every check, including the 12-hour motion sweep and the moving-parts clash test; with the rim and under-plates one run took 39 s. Adam: "a second is the goal... isn't the goal for me to have free reign over editing and then hand it back over to you? remove it for user edits?" and "there are 100s too many polysplines for these parts". **AGREED** (his "yes", same evening).

- **Checks run when asked:** edits never run the drawn-part checks. The motion is swept once when the project opens (the animation needs it); the clash tests, the reading check and the escapement check run only from **Run checks** in the Checks panel, which says when they last ran and marks the results "from before your last edits" as soon as a part changes. An edit now takes about 25 ms (a solve 2–3 ms); measured in Adam's tab.
- **Checks 39 s → about 5 s:** the moving-parts test had rebuilt every fixed plate's material for every moment and every moving part. Now each shape is built once per run, each moving part is placed once per moment, and pairs whose boxes don't meet skip the polygon work. Same results (17 OK on Adam's scene).
- **Dots thinned:** `tools/crescent/refit.py` refits drawn outlines with as few dots as hold their shape on the sim's own curve (a closed Catmull-Rom spline through the dots), every new dot on the old outline; bends tighter than r 1 mm become sharp dots; the fit holds to 0.1 mm (0.25 within 1 mm of a sharp tip) both ways, sampled every 0.01 mm. It tries evenly spaced dots and dot-by-dot insertion, keeps the smaller, then drops dots, sliding a dropped dot's neighbours along the outline when that lets it go. On Adam's scene (his right bridge and hand cock edits kept): the ten plates and bridges went from 1,355 dots to 369 (main plate 104 → 13, rim plates 177/116 → 27/21, keyless plate 122 → 14; the right bridge, with the most arms, 161 → 79). The parts with teeth or cam profiles keep their dots (they are the proven profiles). The base project file got the same treatment.

### 2026-11-17 (night) — Adam's reinforcing pass, engineered: one motion-works plate, one top bridge

Adam reshaped the plates himself (bigger, stronger anchors to the perimeter, fewer narrow necks), overlapped the parts he wanted joined (the sim has no boolean tool yet), pulled the barrel and right bridges up to the top as "the secondary plate hosting all those snail cams, ratchets, hour mech", joined the hand cock to the crescent across the movement, and pulled the main plate's edge in at the barrel to ask for a side window there. **AGREED**: the plate's top under the crescent ("arbitrary z height... clearance to the bottom of the crescent is fine"); every part it consumes bored from the top with a seat, wheels included, so all of it shows from above; no through holes yet; the hour star's two extra dots and the crescent rim plate's edit were accidents.

- **Motion-works plate** (3/8", z 12.7–22.2, milled from the top) = Adam's barrel bridge + right bridge + right rim plate as one outline: inside corners rounded to r 1.6 (a 1/8" end mill), slivers under 2 mm trimmed, kept 1.2 mm clear of the crescent rim plate and the bottom bridge, 50 dots. 20 seats bored from the top, each from the part's own swept shape over its motion (+0.75 round, 0.5 under): snail, lever with its rack and pins (the pawl's flex allowed for), hour ratchet, hour star, jumper, hand pinion, hour hub, barrel ratchet, click, return spring; and the wheels under it (barrel, centre, third, intermediate, escape pinion) bored down to a 2.8 mm floor at the old bridges' level (12.7–15.5), which will carry their bearings: the windows in that floor round a boss and arm per bearing come with the through-hole step. Plate left standing on its own between seats, or as a stub under 60 mm² on the edge, is cut down (two found).
- **Top bridge**: the crescent and the hand cock as one piece (71 dots), milled from the top; the hand cock's bearings now from the top.
- **Side windows**: balance window 8 → 24 mm wide; a 24 mm window at the barrel down to its recess floor (the main plate's edge back to a full circle); one crescent rim plate screw moved out of the wider window.
- **Engine bug found and fixed**: the sim combined cut outlines under the non-zero rule without turning them the same way round, so a clockwise cut overlapping an anticlockwise one (the barrel window over the barrel recess) cancelled and left material in the overlap, in the 3D model and the checks. Now every cut outline is turned the same way first (`sameWay` in index.html, used by mechanism.js). Checked: the same scene with the clockwise window shows no clash.
- **Checks on Adam's scene after the rework**: 16 OK; the rods check flags the barrel and centre arbors through the plate's floor and the hour star arbor through the top bridge, the holes deliberately left for the through-hole step.
- Tools: `tools/crescent/rework.py` (scene in, scene out; reruns on Adam's later edits), `refit.py` now searches evenly spaced dots first (this spline loops where dot spacing jumps) and never returns a fit out of tolerance.

### 2026-11-17 (late) — One secondary plate with staircase seats

Adam moved the motion-works plate over the bottom bridge ("it can just become one big secondary main plate") and corrected the seats: "multiple layers milled into it to stagger and staircase support each mech as it needs a plate to rest on... so you can see the parts from the top, but they all have material up to their bases." The wheels under it stay covered: the cams, ratchets and star are the show. "you do the geometry, i make it sexy."

- `tools/crescent/staircase.py` (helpers in `platekit.py`): the bottom bridge folds into the motion-works plate (75 dots; it will carry the bottom bridge's bearings and the jumper's stud); every part in the plate's levels sits in a seat milled to its outline over its whole motion (+0.75 mm), floored at its own base (0.5 under it): floor 15.5 snail, hour ratchet, the seconds hand's window (2 mm round its sweep); 15.6 the lever's pins; 17.1 hour hub; 17.3 hand pinion; 17.5 lever; 17.85 return spring; 19.1 hour star, jumper, barrel ratchet, click. Full plate everywhere else; the bottom layer (12.7–15.5) runs under it all. The plate's back face matches its front again (an accidental drag, 6 mm). Two towers cut down.
- Checks in Adam's tab: 16 OK; the rods check lists the barrel, centre, seconds and hour star arbors through solid plate, the holes kept for the through-hole step.

### 2026-11-17 (night, later) — Tidy pass with exact geometry; the seconds bridge

pyclipper installed (Adam's OK): `tools/crescent/pk2.py` does the plate geometry exactly (Clipper, the same engine as the sim) instead of 0.05 mm pixels; a pass now takes about 1.5 min (was 3–4) and outlines come back without pixel noise. Also fixed: the staircase step had left 22 loose outlines (the old seats) that the sim drew in yellow over the gears; removed, and the tools now delete the outlines of cuts they replace.

Adam: "clean up all the uneven edges around the whole movement... everything should be lined up to edges and clean and smoothe transitions between parts... make sure everything has clean steps or ledges". He also added a classic seconds bridge (two screws, a bearing in the middle) and dropped the seconds hand: "just cut that hole out of the plate to see down to the wheel... you'll just see the whir of the second wheel".

- `tools/crescent/tidy.py`: perimeters stepped like a real movement, main plate r 66, second level (crescent rim plate, motion-works plate) r 65, top (crescent and hand bridge) r 64; any edge within 3 mm of its circle runs out to it. Parts meeting at one level get one even 0.5 mm joint (the motion-works plate follows the crescent rim plate). Every outline: inside corners r 1.6 (a 1/8" end mill), outside corners r 1. The plate's edge runs out to the rim over the barrel window again (Adam's old marker dip), so the window is a clean opening under a straight wall; both side windows get r 2 inside corners. The crescent rim plate's old pockets for bridge feet are gone (no bridges under it now).
- The plate's seats settle on three ledges: 15.5 (snail, hour ratchet, the lever's pins), 17.1 (lever, hand pinion, hour hub, return spring), 19.1 (hour star, jumper, barrel ratchet, click).
- Seconds bridge: on the plate (z 22.225, 2.8 sheet), screw bosses moved out to solid plate 3 mm clear of the window, a bearing boss over the seconds arbor (1×3×1 from below), two M2 screws with pilots in the plate; a window through the plate shows the seconds wheel; the seconds hand is gone.
- Checks in Adam's tab: 16 OK; the rods check lists only the barrel, centre and hour star arbors (the through-hole step).

### 2026-11-17 (near midnight) — No bridge across the movement: crescent, hand cock, balance bridge; the seconds bridge sunk as a pill

Adam: "disconnect the top plate bridge thing the cresent and hand bridge... ive instead made a new bridge that sits east to west that anchors the axis of the balance wheel... make a bridge plate from where that cresenct hand plate attaches at the south end and simply reaches up to the minute hand axis... so there will no longer be a full bridge from north to south." And the seconds bridge: "recess that plate down into the secondary plate about half the difference from the surface of the secondary plate down to the top of the second wheel. also make that shape a clean pill shape." (His compass: south = the right side, +x.)

- `tools/crescent/engineer.py` (grown from `tidy.py`; it reruns the whole tidy pass too). The one top piece is split along the minute track's circle (r 63.6 about the hand arbor): the **crescent** keeps the band outside it (the track, its 4 screws into the crescent rim plate, nothing else). The **hand cock** keeps what's inside it from the right-side anchor to the hand arbor: the hand arbor and hour star bearings, now both opening downward (1×3×1 from below; the hour star's bearing had been on the top face with plate under it, which the rods check had flagged). A second screw was added (one screw alone lets the cock swing). The bar over the fork, escape and balance is gone.
- **Balance bridge** (Adam's new part): put on the plate (z 22.225, 2.8 sheet), its upper end stopped 0.5 mm short of the crescent band (it overlapped it). It carries the balance's upper bearing (moved off the crescent, opens downward). Two M2 screws, one at each end, in round bosses (r 3.2) over full-height plate, with pilots in the motion-works plate.
- **Seconds bridge**: a clean pill 51.3 × 6.4, centred on the seconds arbor along Adam's line, screws 3 mm clear of the window. It sits on the plate's 2.8 floor (bottom at 15.5), in a pill-shaped seat (+0.3) sunk 6.73 mm into the plate. That is 43 % of the way down to the wheel's top rather than exactly half (half would put it at 14.4, cutting into the floor the screws bite). Pilots go through the floor and into the main plate. Where the seat came within 1.6 mm of the plate's edge (by the escapement's opening), it opens out to the edge instead of leaving a sliver wall.
- Checks in Adam's tab: no clashes (fixed, moving, parts against parts, side-on), every part milled from one face (4 from the top, 5 from the bottom, 15 right through), the time reads right. The rods check lists only the barrel and centre arbors through the plate's floor (the through-hole and bearing step, still open).

### 2026-11-18 — Refinement pass: one family of sizes, symmetry, walls lined up through the stack

Adam: "im just sketching on the model with crude polysplines and cant achieve symetry on side that are opposite... my round ends for anchors need to be truly circular, radius on parts should match... no radius under, but straight edge above. towers should line up from below to their part above... i design these cuz they look good this way, you refine them to make functional, machinable, anchorable, material requirement, and geometric alignments... part of your engineering is refienment." Also: merge the crescent and the balance bridge, give the balance a round hub, give the hand cock's new rim arms screw anchors at their ends.

- `tools/crescent/refine.py` (built on `engineer.py`; a whole pass, scene in, scene out, ~2 min). The top level is redrawn from circles and straight bars, not fitted to the sketch:
  - **One family of sizes:** anchors and bars r 3.2 (6.4 wide, the pill's size), bearing hubs r 5, inside corners r 2, outside r 1, perimeters 66 / 65 / 64. Every top-level rim screw sits on one circle, r 60.8 (the bands' centre line).
  - **Crescent and balance bridge, one part:** a true lune (r 64 about the centre, the track's circle less 0.6 about the hand arbor), cut square 3° past the end ticks, symmetric about the middle of the minute track (148.04° about the hand arbor). Round hub r 5 on the balance staff, two 6.4 bars symmetric about the line from the centre through the balance (Adam's spread kept). The space they enclose is a window cut through. Four screws in symmetric pairs (±21°, ±52°), clear of the ticks, numerals and lettering.
  - **Hand cock:** a band concentric with the rim (57.6–64), symmetric about the line through the centre and the hand arbor (±61°, Adam's span). Round ends centred on their screws, a third screw by the bar's landing (moved 5.5° off it to full plate). A straight 6.4 bar through the hour star to a hub r 5 on the hand arbor.
  - **Seconds pill:** unchanged in shape (r 3.2 already).
- The crescent rim plate's inner edge sits 3 mm in under the band, so the joint is hidden; its lower end is flush under the crescent's end.
- **Motion-works plate snapping.** Any edge running within 2 mm of a reference for at least 3 mm moves onto it. The references are the main plate's recesses and side windows below, and the parts above, staying clear of the perimeter steps. So the balance well's top is the balance recess's arc, its bottom the side window's line, and walls run straight down.
- **Full-height top:** where it ran just short of or past a part sitting on it, it now ends flush under that part's edge (16 mm² taken down to the ledge beside it).
- **Moving parts that reach below the plate:** the plate steps round them on smoothed outlines (no wiggles).
- **Arbor bearings in the plate:** the barrel's (3×6×2.5) sits in a bore from its 19.1 seat with a 3.9 mm lip; the centre's is pressed into a bore through the 2.8 floor (no room for a lip).
- Back faces match front faces everywhere.
- **Dot counts:** the crescent 67, the hand cock 78 (true arcs need more dots than a sketch; within 0.03 mm), the plate 131.
- **Pocket outlines** are now simplified properly (Douglas–Peucker, 0.025 mm). The old one-pass simplifier drifted on dense arcs, and the heavy outlines had pushed Run checks to 78 s; it is now 10 s.
- Checks in Adam's tab: all clear. No clashes of any kind, nothing through solid material (the rods check is empty for the first time), every part milled from one face, the time reads right.

### 2026-11-18 — Markup: notes on parts for Claude

Adam: "a way i can click a part and an area on the part and drop a pin and add a note about it... click on a markup tab, click the part or area, drop a pin, and that give me a text box to leave you a note". The old Drop pins tool became **Markup**:
- **Turning it on:** a Markup button at the top left of the view, or press M. The panel's Markup section lists every note.
- **Marking:** click a part to pin a spot; press and drag on a part to circle an area on that surface (its size shows as you drag). A note box opens right beside the mark: Enter saves, Shift+Enter makes a new line, and Esc or Close on a new empty mark throws it away. Click a mark's label or its list entry to open it again.
- **Three states,** each a word and a symbol, not colour alone: ? waiting on Claude (yellow), ↩ Claude answered (blue, the reply shown under the note), ✓ resolved (hidden unless Show resolved is ticked). Writing more on an answered or resolved note sends it back to Claude.
- **What a mark stores:** its position in the part's own frame (so it moves with the part), its world position at the time, its circle (radius and surface facing), its note, its state, the reply and when it was made. It saves with the scene and goes into Report for Claude.
- **For Claude:** `python3 tools/notes.py` lists the open and answered notes from the running sim (`--all` adds resolved ones). `Markup.reply('P3', 'text')` in Adam's tab answers one (`Markup.list()` reads them). Read the notes at the start of every pass. When a pass merges or removes parts, move their marks onto the part that replaces them, so none silently drop.
- Built and tested in the scratch sim (pin, area, save, reply, resolve, show resolved, orbit on empty space, M), then put in Adam's sim. His scene came back intact.
- Later the same day (Adam: "markups should disappear from the screen when markup is unchecked. its cluttering the normal view"): marks show only while Markup is on. Opening a note from the panel list shows just that mark until its box closes. The Markup button carries a count of the notes not yet resolved, so hidden notes aren't forgotten.

### 2026-11-18 (later) — Adam's first 15 markup notes, worked through

Adam left 15 notes: rough and misaligned edges round the balance well, the escape and fork needing proper round supports, an outcrop that should echo the gear under it, an orphan screw hole, the perimeter steps reading as misalignment, a numeral off the band, thin strips with sharp corners, a validation question, and the escapement's geometry. Every note was answered in his tab first; he said "Go, all flush 66". `tools/crescent/refine.py` (still run on his sketch, `adam_v8`, now carrying the notes over from the latest scene) gained:
- **Flush perimeter:** every perimeter at r 66 (main plate, both second-level plates, crescent, hand cock); the rim screws on r 62.8.
- **The balance and escapement opening** is now the main plate's recess walls under it united: balance well r 19.5, fork sweep r 11.35, escape wheel r 9.75, plus the balance side window's slot (so its edges y −6 and y 18 carry straight on). It keeps clear of the seconds pill's screw ends.
- **Escape support:** a straight 6.4 mm arm with a round boss (r 3.2) on the escape arbor. It crosses the hand pinion's seat as that seat's floor, as Adam's peninsula did.
- **Fork support:** a straight 6.4 mm arm with a round boss (r 3.2) on the fork arbor. Its top edge continues the side window's lower line from the rim plate to the fork.
- **Upper bearings:** both arbors now have upper bearings (1×3×1), pressed into the bosses. They had only their main-plate bearings before.
- **Outcrop over the intermediate wheel:** its edge is an arc r 22 about the wheel (teeth 22.45–24.7, recess wall 25.45).
- **Screwed down:** the motion-works plate now has 6 M2 screws into the main plate on r 62.8; it had none since the plates were merged. The 8 orphan pilots left from the merged plates' feet are removed. The gap left where the rim plate got shorter is filled.
- **Ledges:** the step that took the full-height top down in strips along parts' edges is gone. Ledge pockets have r 1 corners inside and out (a 2 mm end mill).
- **Snapping reference:** the plate's other edges snap to the main plate's visible edges as one region (recesses, trims, windows), so they no longer scallop between separate circles.
- **Numerals:** the crescent's numerals are checked against the band as real text boxes, and brought in 0.4 mm (to r 69.8 about the hand arbor) so every one has 0.6 mm to spare.
- **Checks in Adam's tab:** all clear, 7.5 s. The P15 note (the fork wraps round the balance staff; the pin should be on the near side; plus the slip clutch) stays open for the next step.

### 2026-11-18 (afternoon) — Escapement 2: the fork stops short of the staff, everything beefed up; notes P16–P18

Adam (P15): "this arm cant reach through or past the axis rod... the engagment with the little pin should be on the opposite side". Then: "increase the width of the shaft and the engagement points need to be beefed up, not just thicker in z, in xy also... thats where alot of stress will be in this demo mech we will assemble".
- `tools/crescent/escapement2.py` (from `escapement.py`, which stays as the record of version 1) designs and proves the new escapement; `esc2_apply.py` puts it into the scene, and `refine.py` calls it first:
  - **Near side:** the pin now sits on the near side of the balance staff, 2.85 mm from it, and the fork's shaft stops short (it clears the staff by 0.35 mm over the swing). The roller's closed slot faces the fork. Nothing reaches round or through the staff.
  - **Wider in xy:** shaft 4.0 wide (was 1.8) with a round end on the pin; nose arms 2.0 (were 1.1 / 0.84); noses r 0.8 (were 0.6); hub r 2.6; escape teeth with a 0.23 mm flat land (were knife points); impulse pin Ø1.5 steel (was Ø1).
  - **Thicker in z:** fork and escape wheel 2.4 (were 2.0); roller 3.0 (was 2.0, at z 12.4). The wheel can't go lower (the intermediate wheel runs 0.6 mm under it) or higher (the plate's support bosses sit 0.5 mm above).
  - **Margin traded for swing:** about 15 nose, tooth and arm combinations were tried. With these settings there are no jams over a full turn, 1.3° of play at the tightest moment (version 1 had 0.34°, about 0.1 mm at the noses), and no cut into the wheel. The fork swings ±3.2° (was ±4.3) and the balance ±15° (was ±33), so every part sees much smaller accelerations.
  - **Slip clutch:** the roller is a light friction fit on the staff. Crank the train fast and the balance slips on the staff instead of whipping. Agreed location: Adam's, at the balance.
  - The sim's escapement proof text is rewritten from the new numbers.
- **P16:** the cut-out over the intermediate wheel is now a through window (an even crescent from r 21 to r 25.45 about the wheel, flush with the main plate's recess wall), its ends radial at matching angles and rounded r 2. Plate outlines can't hold holes, so enclosed windows are cut as through pockets.
- **P17:** the thin sliver under the fork arm (between the arm and the balance well, outside the fork's sweep) is now plate, so the edge follows the fork sweep's arc in one curve.
- **P18:** Adam's opening edge is snapped onto the recess walls before they are united, and the corner is forced to be exactly the side window's top line meeting the balance arc.
- Checks in Adam's tab: all clear (escapement overlap 3×10⁻⁷ mm², no clashes, rods clear), 8.8 s.

### 2026-11-18 (later still) — The slip clutch moves to the escape wheel; notes P19–P22

Adam: "was i wrong about the slip clutch? i asked if it went on the balance axis not instructed it to? is it supposed to be on the escapement wheel or somewhere else?" He wasn't wrong. I had taken his question as a decision instead of comparing the places.
- **Why the escape wheel:** the crown drives the whole train in this demo. One crown turn = 5 minutes on the minute hand = 15 escape wheel turns = 450 beats, so cranking at a turn a second runs the escapement at 300× its normal 1.5 beats/s, and forces rise with the square of that rate.
  - A friction fit at the roller only lets the balance wheel slip; the escape wheel still drives the fork's noses through its teeth at the full rate.
  - A friction drive at the escape wheel caps the force on everything after it: teeth, noses, fork, pin, roller and balance.
  - A watch's own setting friction (the cannon pinion on the centre arbor) stops the train during hand-setting; here the crank is the drive, so the slip goes as close to the escapement as it can.
  - **Built:** the escape wheel's bore is Ø3, on a brass bush pressed on its arbor, as a reamed friction fit (no room for a spring washer and collar: the plate's support boss is 0.5 mm above the wheel). The roller is a plain press fit again. `esc2_apply.py` sets the names, the escape and balance roles and the proof text.
- **P19:** the plate under the fork arm runs down to the seconds window's arc (`FILL_F`, replacing the lens fill that left a lobe where the balance well, fork sweep and seconds window circles nearly meet). The arm is one peninsula: straight top edge, round end on the fork arbor, the seconds arc underneath.
- **P20:** the escape window's bite round the pill's end is exactly the pill's seat (it was 1.2 mm bigger, leaving a strip).
- **P21:** a local blend (opening and closing at r 3 within 5.5 mm) where the escape arm's top edge, the escape window and the centre wheel's recess wall meet. The escape arm keeps its 16° line while it is clear.
- **P22 (question):** the lever and the snail engage through the Ø1 feeler pin, which hangs from the lever (z 18–19.2) down through the snail's layer (16–17.6). Offered: Ø1.5 like the impulse pin, which needs the snail re-cut and the motion re-proved.
- Checks in Adam's tab: all clear, 8.4 s.

### 2026-11-18 (evening) — Notes P23–P30: edges concentric with the gears under them, a beefier feeler pin, an egg roller

- **P23, P24:** an edge of the plate that hangs over a gear runs concentric with that gear at its own mean radius: r 14.45 about the centre arbor, r 16.07 about the barrel (`concentric()` in `refine.py`; the same idea as P4's outcrop).
- **P28:** the plate no longer snaps to the main plate's little cusp trims, only to its recess walls and windows.
- **P29:** the main plate's 34 cusp trims (round notches cut into sharp cusps between recesses) became r 1 rounded noses on the cusps instead.
- **P25 (question):** that indent is the end of the feeler pin's groove, where the pin stops just before each flyback. Kept.
- **P26, P27:** `tools/crescent/retro2.py` rebuilds the conjugate snail from the scene (lever pivot, pose, swing). Checked: with the old pin it reproduces the current snail within 0.05 mm.
  - **The change:** the feeler pin is Ø1.5 (was Ø1), on a straight 4 mm arm with a round end on the pin, and the snail is re-cut for it.
  - **Re-proved over 12 hours:** the hand sweeps 122.9° on a 123.9° track, it flies back 12 times, and the reading error is under 0.001 min.
  - **Moving the pin closer to the pivot:** possible, but it costs crispness. A round pin rolls over the snail's cliff before it drops. At 2 mm closer the hand drifts back 4.6° over the last 30 s of the hour; at the old radius it's 2.9° (the Ø1 pin: 1.1°). Kept at the old radius; Adam can choose (`RETRO_LF` in `refine.py`).
- **P30:** the roller is egg-shaped: the convex hull of its circle and a circle round the slot's working end, so there are 2 mm of wall where the pin pushes.
- Checks in Adam's tab: all clear, 8.5 s.
- **The crown (discussion, not built):**
  - **Free space:** inside the plate stack (main plate solid and full-height plate above, clear of screws) the free space is a ring near the rim. The biggest pockets are Ø18 at (−35, 43) and (−37, −19), and Ø15 at (−50, 26); there are Ø10–12 spots on the right at (52, 24) and (38, 44).
  - **The pin wheel won't fit:** today's pin wheel (Ø25) fits nowhere inside. A 12-pin contrate (about Ø14) driven by the same 8-leaf stem pinion would.
  - **Speed per crown turn,** by the train wheel it drives: barrel about 40 min, centre 10 min, third 2.7 min, intermediate 40 s, seconds 13 s. Today it's 5 min.
- **Notes P31–P41 (later):**
  - The plate's shelves and walls thinner than 2 mm drop to the level beside them (16 slivers; P34, P37, P38).
  - Where the main plate shows through the openings, islands standing above everything round them are cut down (4 towers; P31–P33) and pointed corners are rounded r 2 (43; P39, P40), keeping 2 mm clear of bearings and pilots.
  - Each wheel gets one concentric arc fitted through all its notes: the centre wheel r 14.87 (P23, P35), the barrel r 15.62 (P24, P36).
  - The notch's top end over the barrel is one radius, half its width (P41).
  - Checks in Adam's tab: all clear, 9.2 s.
- **The crown, laid out (plan check):** a 12-pin contrate and an 8-leaf stem pinion need about 10–12 mm of height, and have to clear the train's layers and the rim.
  - **Third wheel (right side):** the pin wheel lands over the centre wheel, with 0.3 mm of height between them. Rejected.
  - **Intermediate wheel:** it lands over the third wheel. Rejected.
  - **Seconds wheel, lower-left:** fits with no overlaps. The arbor is at about (−32.6, −18.7) and the crown at about 8 o'clock (−150°), under the crescent's lower end, with main plate plus motion-works plate (22 mm) to stack in. That's 13 s of time per crown turn: 20 beats a turn, 270 turns an hour.
  - Picture: `research/crown_options.png`.

### 2026-11-18 (night) — The crown works move inside: a worm on the stem turns the centre wheel (notes P42, P43)
- **Adam's idea (P42, P43):** drive the centre wheel itself from the side with a worm on the crown stem, inside the main plate, so the lower drive gear and the whole wart under the plate go.
- **Gone:** setting plate, keyless plate, pin wheel and its 24 pins, keyless pinion, setting wheel, the keyless arbor and its stage, and 5 main plate cuts (the centre arbor's hole through to the setting wheel, the keyless bearing and hole, two pilots). The movement is about 16 mm thinner, and the main plate's underside is now closed.
- **Worm:** one start, left-hand, module 1, Ø6 pitch, 8 long, steel, pressed and pinned on the Ø2 stem. It meshes the centre wheel (48, shift −0.3, z 4.6–6.6) at the wheel's own 3 o'clock point; the axis is at x 47.84, z 5.6, along y. In the wheel's mid-plane the thread is a module-1 rack at r 23.7, the rack the wheel's teeth are drawn from; tip clearance 0.25 mm both ways. The thread slants 9.5° to the straight teeth (±0.17 mm over the 2 mm wheel), inside 0.4 mm of axial play. The wheel stays 2 mm: a thicker straight-toothed wheel wouldn't add contact.
- **Speed:** one crown turn = one tooth = 1.25 min = about 112 beats; 48 turns an hour (today was 12). Left-hand so driving forward presses the worm down; the crown turns counterclockwise seen end-on. Turned backwards it meets the barrel click.
- **No pull-out:** nothing winds the mainspring (its spiral is only cut through the barrel cover), and the crown is the only drive, so the worm stays in mesh. A pull-out would have needed about 11 mm of crown travel: the 48-tooth wheel's teeth reach the worm over about 18 mm of stem.
- **Stem and crown:** the sim draws side parts only along x or y, so the stem runs straight up (+y) from the worm to the rim, and the crown (Ø9, 18 flutes) sits at about half past one. The stem isn't radial, so the crown meets the case edge at about 46°.
- **Main plate (all from the top face):** a groove in two steps, 3.4 wide down to the stem's top (a 1/8" bit), then 2.1 wide to the floor the stem rests on (z 4.55, a 2 mm bit with 2.2 of flute). A pocket for the worm (floor z 1.3, 1/8" corners), whose inner end wall takes the thrust when the crown drives. Beside the worm, the groove's wheel-side wall would be under 1 mm (the stem sits 26.7 from the centre arbor, and the recess wall is at 25.45), so it comes down to the groove floor between y 8 and 25.5; the mesh pushes the stem onto the outer wall anyway. Where the groove leaves the rim at 46°, the knife edge is rounded off r 1. Two seats with 1/8" corners.
- **Caps:** a worm cap (z 9.9–12.7, 0.3 over the worm) and a stem cap near the rim (z 6.7–12.7, on the stem's top). Both sit flush in their seats, and the motion-works plate above clamps them, so no screws.
- **Sim engine:** side parts can now turn about a line along y (`axisY: [x, z]` in a mount, beside the old `axisX`); a drawn worm can mesh a gear in the side-on check (`meshes`), as a drawn rack already could in the moving check. Removing that exemption flags the worm against the centre wheel and nothing else, so the check sees the new parts.
- **Next (Adam, 2026-11-18):** teach the sim slanted and rotated parts, so a stem can run at any angle (a crown at 3, or radial).

### 2026-11-19 — Clean plates, not patches (notes P44–P57, P59), and the sim learns twisted and slanted parts

- **Why the towers kept coming back:** every tidy pass had added small patch pockets ("tower cut down", "island removed", "point rounded", "cusp rounded") on top of the wheel recesses. Their edges nearly coincided with the recesses', so each patch left a new hairline or a lower tower; one had a 0.5 mm spur running 20 mm across the plate. The main plate had 45 of them.
- **Main plate (`plate_clean.py`):** all patches gone. The plate is worked out again from the cuts that do a job (recesses, windows, stem and worm pockets): for each floor, any wall or point under 2.4 mm, and any island under 40 mm², comes down to that floor, rounded r 1.2. Only plate is removed, so every clearance holds. Each new pocket reaches 0.3 mm into air already cut, so no hairline is left along its edge.
- **Motion-works plate:** its edge rounded (necks and notches under 2.4 mm) and faired, never adding plate inside a moving part's swept circle; the slot over the barrel redrawn (6 wide, Adam's r 3 end, straight walls, r 1.5 blends); its ledges, which had raster stair-steps, rebuilt the same way; small sharp inside corners filled up to the ledge beside them (P52's walls now merge).
- **The main plate's outline is back where it was** (an accidental drag had moved it +2.38, +9.02 and left its cuts behind). The crescent rim plate's screw 2 moved 0.5 mm off the balance side window.
- **New gate, `clean_check.py`:** thin walls and points under 2 mm, inside corners under r 1, towers, using the sim's own spline. Main plate: 0 findings (was 405). Motion-works plate: two 1.7 mm bearing rings (the P1/P2 bosses) and a few seat corners and one 1.9 mm neck where moving parts need the room. Lesson: the sim's loader drops any cut without an id `h<n>`, so the check is also run on the sim's own saved copy.
- **Engine (scratch only until the crown is built):** `d.twist` / `d.twistAt` make a helical sweep (the worm's real thread, one turn per lead); `d.place` turns a whole part about any axis through a pivot (slanted stems); the side-on clash check slices slanted and twisted parts from their real 3D mesh. Tested: the threaded worm builds, the checks see it (6.4 mm² into the wheel's tip circle with its mesh exemption off).
- **Crown (P58, P60), options:** with the worm on the centre wheel, every clear straight stem meets the rim at 48–55° (1:15 or 3:00); a square stem would put the worm in the balance well. Tilting the stem by the worm's 9.5° lead angle lays the thread along the wheel's straight teeth and lifts a Ø22 crown to mid-stack (z ≈ 12). On a 50° rim a Ø22 crown needs a flat about 9 mm deep at one end, or about 13 mm of bare tube. Waiting on Adam's pick.

## 5. What exists today

### 2026-11-19 (later) — The crown, built for real (notes P58, P60)

- **Where:** today's spot (about 1:30); Adam: "the location in the viewer is fine". The worm meshes the centre wheel 6° round from its 3 o'clock point (2 mm from before): tilted at 0°, its lower end would clip the third wheel's recess by 1 mm.
- **The worm** is drawn with its real thread (the sim's new helical sweep): one start, **right-hand**, module 1, Ø6 pitch, 8 long. **The stem is tilted 9.46° (the worm's lead angle) up toward the crown**, so at the mesh the thread lies along the centre wheel's straight teeth (line contact instead of a skewed point), and the same tilt lifts the crown to mid-stack. A right-hand worm is the hand that needs its outer end raised for that.
- **Supports:** the stem rides on a wedge strip in a 2.1 mm groove milled from the main plate's top (the strip's top follows the slope; 2 mm at its thinnest) and an upper strip holds it down, flush with the plate, clamped by the motion-works plate; it stops where it would get thinner than 2 mm, about 4 mm before the flat. Both strips are cut on edge from 2 mm acrylic sheet. The worm sits in a pocket with three stepped floors under its tilted underside, under a flush cap; the pocket's end walls take its thrust. The stem ends at the worm's back face (a bore in the pocket's wall can't be milled from the top), so the worm is carried by the strips; the pocket's side wall limits it to 0.3 mm of deflection.
- **The crown:** Ø21 × 11, 24 flutes, centred at z 11.5 (bottom 0.2 above the case back), standing 1 mm off flats milled square to the stem in the main plate and the motion-works plate (r 1.65 corners, a 1/8" cutter with a 1/2" length of cut). Turning it clockwise, as you face its end, moves the hands forward; 48 turns an hour.
- **Checked:** no clashes of any kind (the side-on check now slices the tilted, threaded parts from their real shape); negative tests: without the worm's mesh exemption it flags the worm against the centre wheel, and a worm cap dropped 1 mm flags the worm against the cap. The strips against the stem are clear by construction (0.02 mm), not checked by the sim (it doesn't check side parts against each other). Main plate, cap and strips clean on `clean_check.py`.
- **Z1 check fixed:** `produce.py` now rasterises the sim's own spline, not the raw dots (which made the plate's edge a 13-gon, 1.9 mm inside the real one, and invented thin walls along the rim).
- **Engine now live** (tested in scratch first): `d.twist`/`d.twistAt`, `d.place`, and slicing of slanted and twisted parts for the side-on check.

### 2026-11-19 (evening) — Rounded escape teeth (note P46)

- **Adam:** make the wheel's engagement the same rounded shape as the fork's noses, to guide the parts smoothly.
- **What fits:** the teeth are under 1.6 mm thick near the top, so one r 0.8 rounding all round shaves them down (tip from r 9.0 to about r 7, the fork barely moves; first two sweeps). Instead each tip corner gets its own fillet: the crest (ramp into the top, where the nose rolls over) r 0.8, the drop-off edge r 0.5, with the top a little wider (0.30 mm, was 0.23).
- **Re-proved** (escapement2.py, 0.02° steps, a full turn): no jams; tightest play 2.68° (was 1.29°); fork ±3.19° (was ±3.22°); balance ±15.3° (was ±15.5°); nothing cuts into the wheel; pin captive; shaft clears the staff by 0.35 mm. Chosen from a 48-run sweep of top width, drop-off radius and back-face lean.
- **Not done:** a truly round-tipped wheel (a full dome like the nose) needs fewer, fatter teeth or a bigger wheel, which changes the beat rate. The wheel's tips are still 0.52 mm thin on the Z1 check (a production call, as before).

### 2026-11-19 (night) — Short escape teeth from Adam's sketch (P46, second pass)

- **Adam's point** (a sketch on the workspace, Part 33): the teeth were deeper than they need to be, so longer and more fragile than a real part should be; only enough depth for the noses to clear in and out of the valleys, with a smoother profile.
- **Measured:** over the fork's whole swing, no nose surface comes closer than r 8.1 to the wheel's centre; the valleys were at r 6.9, so 1.2 mm of every tooth did nothing.
- **Now:** valleys at r 7.8 (0.3 under the noses at their deepest), rounded r 1.2; teeth 1.2 mm tall (were 2.1) with a full round top (crest and drop-off r 0.8, the noses' radius), which the shorter, wider tooth finally has room for. Rise-then-drop kept, so the fork still ticks, pauses and tocks (Adam: "keep the pause").
- **Proved** (0.02°, a full turn): no jams; tightest play 2.13° (original 1.29°); fork ±3.15°; balance ±15.2°; rests 46 % of the time; nothing cuts into the wheel; pin captive; shaft clears the staff by 0.35. All 24 variants of a sweep worked; the valley radius doesn't change the motion (the noses never reach the valleys). The Z1 check no longer flags the wheel's tips as thin (they were 0.52 mm).

### 2026-11-21 — Scan and fix (notes P61-P76), and the crown stem horizontal

- **Why fragments kept appearing:** the sim draws every round cut as a 72-sided polygon; the cleanup worked with true circles, so wherever its pockets met a recess a hairline (up to 0.019 mm) stood between them (P70-P72). Where a pocket region had an island, the split into two halves left a seam after simplifying. Fitted (smooth-dot) outlines overshot into hooks and spikes at corners (P67-P69, the crescent bridge, the rim plate). Generated pocket outlines carried micro-spikes where rounded shapes met (P63-P66).
- **New check, `hairline_check.py`:** rebuilds every plate the way the sim does (72-sided rings, the polyspline, one section per slab) and flags any sliver under 0.2 mm that is at least 2 µm thick (thinner ones are zero-width overlaps the sim can't draw). Before: 25 spots on the main plate, 2 on the motion-works plate, 5 on the crescent bridge and rim plate. After: none anywhere. (A "sweeper" that cut each sliver away made new ones along its own edges; dropped.)
- **Fixes:** the cleanup uses the sim's circles; split halves overlap; every level region gets a 0.1 mm round-off; the motion-works plate's, crescent bridge's, rim plate's, hand cock's and seconds bridge's outlines are rounded (r 1.0-1.2), faired and written as exact geometry (sharp dots); small sharp notches and necks on the motion-works ledges are filled up to the ledge beside them (P63-P66, P74's bridge, 2.3 mm at its narrowest, P75); through-plate inside corners r 1.6 and ledge slots at least 2.1 wide (cutter reach). The old template's plain "Fork hub" disc, which stood 0.4 mm into the drawn pallet fork, now sits inside the fork's hub (P73).
- **Escape teeth:** the dome's fillets met in a 0.05 mm peak that did part of the lifting; a 0.3 mm round-off removed it and the tooth starts at r 9.12 so the smooth dome lifts as far: re-proved, no jams, play 1.29°, fork ±2.94°, balance ±14.2°.
- **Crown (Adam: horizontal, a bigger crown to grip, a stem close to the screw size):** the stem is horizontal at z 5.6, Ø4 (the M2 screws' heads are Ø4.2; 16x stiffer than Ø2), with the worm cut on its inner end (one steel part; the worm's root stays Ø3.5 because the centre wheel's tips come within r 2.0 of its axis). Untilted, the thread crosses the straight teeth at 9.46° (±0.17 mm over the 2 mm face, inside the mesh's play). Crown Ø24 × 12, 30 flutes, 1 mm off one vertical flat through the main plate and the motion-works plate; it hangs 6.4 mm below the case back. The stem rests in a 4.1 groove under a flat stem cap; the worm in a pocket under a flush cap. A motion-works screw moved 3° along its ring to clear the wider flat.
- **Z1 check:** holes up to Ø3.2 count as drilled (was 2.3). The proof passes for the first time (every plate clean, every cutter within common bits); it still lists the pointed ratchet, star and barrel-cover tips (a production call) and Adam's Part 33 sketch.
- **Left:** the escape and fork bearing bosses on the motion-works plate are 1.7 mm of wall round 3 mm bearings (r 3.2 bosses on 6.4 mm arms); 2 mm would need fatter arms.

### 2026-11-21 (later) — Walls drawn as one surface (Adam's screenshots, notes P77-P86)

- **What the screenshots showed:** straight plate walls drawn with two to four parallel edge lines up their face, around the escape and fork bosses, the slot by the hour star, the opening's walls and the main plate's recess walls. The geometry there is straight (a sim-exact check of steps under 1 mm along walls finds only small corner wedges, about 0.05 mm²); the sim drew a whole ring round a wall's outline at every ledge level wherever that level's loop had even one different vertex (a ledge pocket ending nearby inserts vertices into the boss's loop).
- **Engine (index.html buildPlate):** edges are now drawn segment by segment, only where the outline really differs from the slab beside it. Lines partway up a wall that continues above and below: main plate 2,929 -> 0, motion-works plate 2,619 -> 0. Curved walls also get crease-angle shading (facets meeting at under 35° share normals), so they shade as one surface; floors, tops and real corners stay crisp. A faint vertical banding still shows on some curved walls.
- **Engine (mechanism.js engrave):** the crescent bridge's printing sheet (a transparent plane over its whole bounding box, z 25.05) no longer catches clicks; notes P77-P85 had landed on it, above the real spots.
- **Adam was working in the scratch copy** (port 8770) for a round because the browser pane showed it; his 10 notes were carried into his own sim, and the scratch tab is closed when not in use.
- **Tried and not loaded:** dropping floor strips under 1 mm and cutting away thin strips where the motion-works plate's edge runs within 1.5 mm of the main plate's edge (`stack_align.py`). It left new small corners at strip ends, and its first version dropped thin floor regions anywhere (not only along the level below), which would have holed the case back in about 30 places. Fixed to merge only strips that run along the level below; still not clean enough to load.

### 2026-11-21 (night) — Wall flow: a standing step of the round trip (notes P53-P90)

- **Adam:** "this is a sketch sim, i cant nor will i be able to accurately make anything... radii should be smooth and consistent"; then (P87-P90) "top down changes in radius... bumps, or uneven continuity or flow to the vertical wall following a horizontal path"; then "this is really a key part of this sims purpose. i sketch and you modify to be correct". His dragged walls are pointers, not dimensions: a wall pulled toward the plate below means one tiered wall; a flattened wall means there was a bump.
- **The motion-works plate had stopped drawing its pockets:** an edit had given it a back outline (a copy of its outline with 9 dots moved at the barrel slot) and two joining-edge dots, and the sim only cuts pockets in a flat part. Both removed.
- **Ledges redrawn (`ledges2.py`, `fair.py`, `tiers2.py`, `pass_walls.py`):** the motion-works plate's three ledges are drawn from the parts that sit in them at one clearance (the sim's 0.5 mm gap plus 0.6 for the cutter) and joined with one radius; its bottom edge sits exactly on the main plate's walls (the double walls at P67, P68, P79, P80); the rim plates are eased onto the main plate's rim; the upper plates' edges onto the walls below.
- **Flow scan (`flow.py`):** follows every wall from above and flags a curve built from flats and tight corners, a quick reversal (an S, bump or notch) and a sudden radius change mid-turn. A lone milled corner, or a lobe round a boss rejoining a wall with a gentle fillet, is a shape, not a break. On the scene as Adam had it: 113 breaks.
- **Smoother (`smooth.py`):** each wall is low-passed along its length in repeated passes, each pulled back toward the original and then held to the limits: no point moves over 0.5 mm; no wall comes within 0.55 mm of a part's keep-out (in its own height band; a wall that runs on past the next floor also keeps clear of the parts above); bosses round holes stay; the movement's rim, edges sitting on the plate below and the gaps between plates stay put; walls shared between levels move together. Where a wall meets a limit it bends round it in one smooth curve. Outlines are only redrawn near a flagged spot or a note. Slivers left by moved walls are folded into the pocket beside them.
- **Loaded:** breaks 113 -> 27; P87-P90, P61's wiggles and P64's notch smooth. No slivers, no plate overlaps, cleanliness unchanged (the 12 existing thin bearing arms), the sim finds no clashes (minute hand within 0.0008, hour star never wrong, escapement clean), Z1 proof clean on every plate.
- **Left:** the main plate is untouched: its 9 levels (some 0.1 mm apart) have never been rebuilt through the level model, and smoothing its pockets as they are made about 100 slivers. Its rebuild comes first (P59, P85, and P67/P80's flat spot where the motion-works edge sits on its wall). Two motion-works level walls still run 0.22 mm apart for about 5 mm (P74, P77). Tight corners remain where walls wrap a part's clearance (P61, P62, P64's neighbour).
- **Tried and dropped:** keeping every lower wall 0.15 mm inside the wall above. It snapped points across nearby walls, the walls crossed themselves into hundreds of specks, and the write-back stalled for 38 minutes.
- **Sim panel:** the Markup, Sketch and Parts lists fold (remembered per browser); a folded list still shows notes waiting on Claude, the open note, the sketch being edited and the selected part. Folded, the panel goes from about 26,300 px to about 2,600 px.

### 2026-11-22 — What the ledge redraw removed, put back (notes P91-P101)

- **Adam (P92):** "there was once a wall here that enclose the guitar wire tensioner here for the jump hour. your smoothing passes dissolved the whole retention wall"; he sketched it back as a part (D35, P101) and sketched the bridge between two lands the same way (D34, P93-P94).
- **Cause:** the ledge redraw (`ledges2.py`), not the smoothing. It drew every ledge from the parts' keep-outs alone, so material that no part needed the room of, but the design did, went: the full-height finger the return spring's wire bears on (its keep-out modelled the wire as a straight fan, but the wire bends round the finger like a string on a nut), the bridge joining two lands round the hand pinion, a raised band along the edge by the barrel, and lobes and corners near the jumper, P56 and the click.
- **Rule from now on: a pass removes material only where a part needs the room.** `restore.py` compares the plate with its last version from Adam and puts back every lost piece of 4 mm² or more, except where a part at that height or below needs the room (keep-outs as the sim checks them; the return spring's wire left out), thin strips (double walls closed on purpose) and pieces near notes that asked for a removal. 13 pieces went back; D34 and D35 were folded into the motion-works plate (their notes moved onto it). The restored edges were smoothed against the sim's own 0.5 mm gap (the old walls kept that, not the 0.55 extra), the raised band's end rounded r 1.
- **Checked in Adam's tab:** no slivers, no plate overlaps, the sim finds no clashes (minute hand within 0.0008, hour star never wrong, escapement clean), Z1 proof clean (a 2 mm cutter now reaches 5.1 mm into the wire slot's narrow end). The bridge is under 2 mm at its narrowest, as in Adam's original.
- **Tooling fixes:** a level is rebuilt from its cleaned plate instead of adding thousands of sliver wedges back (that union broke and erased whole levels); specks under 0.01 mm² are dropped after every combine; the smoother takes windows (`only=`).
- **Next (the main plate's rebuild), after the walls work below:** the rim as a true r 66 circle (the 13-dot rim sags up to 0.08 mm and the rim plate and crescent bridge dip 0.15-0.25 mm at 162° and -174°, P97-P100), the hand cock's bumps where its edge follows the walls below (P95, P96), the worm and stem caps as one part (P91), then the main plate through the level model and the smoother.

### 2026-11-22 (later) — Walls as one surface: what the sim draws, and a check that shows it (Adam's screenshot)

- **Adam:** "we keep missing the details... time and time again im going after the same problems... how do i get you aware that these are parts that are to be machined, they need smooth transitioning surfaces"; and "do you have our secondary plate built from layers of plates? ... my goal is the secondary plate would be a single piece of material carved on the z1". It is one piece of 3/8" sheet cut from the top; its cuts are written as pockets grouped by floor depth, so a wall that rises past several floors is the edge of different pockets at different heights.
- **Three separate causes behind the lines and bands on his wall:**
  - *The renderer.* A plate is drawn as stacked slabs, one per cut depth (countersink steps included: the motion-works plate had 10). Each slab's caps sat inside the plate at the joints and fought the wall for the same pixels, so every joint showed as a thin bright line across the wall, whatever the geometry. Proved by elimination (lines stayed with edges off and with new shading; went when the caps were drawn a hair farther back). Fixed: caps get their own material with a larger polygon offset.
  - *The shading.* Each slab shaded its walls from its own triangles, and a point got a different number of triangles from each side, so the same wall shaded differently slab to slab and unevenly along its length. Fixed: `wallNormals` takes a wall point's normal from the outline segments meeting there, each counted once, within the crease angle.
  - *The geometry.* Passes that edit each depth on its own left copies of one wall a few µm to 0.3 mm apart; the sim draws a line wherever they miss by more than 0.003 mm. Measured with the sim's own rule on the motion-works plate: 15 mm before 2026-11-21, 80 mm after that night's passes. (An earlier figure of 808 mm came from a script that compared sample points to sample points; wrong, corrected.)
- **Walls check in the sim (Checks panel):** reports, per plate, how many mm of wall are drawn as two copies within 0.3 mm of each other at a pocket floor, and draws them magenta in the view (countersink steps and seats are not counted). It is the measure for "one surface": done means it reads zero in Adam's tab.
- **Weld (`onewall.py`):** wall points within 0.06 mm of the wall below are moved exactly onto it, from the bottom level up; floor strips never 0.5 mm wide anywhere become part of the wall (cut down to the floor below, or, over a through cut, the upper wall brought back onto the through wall where no part needs the room). Motion-works plate: 80 mm -> 16.5 mm; flow breaks 34 -> 27; no slivers, no plate overlaps, cleanliness unchanged, the sim finds no clashes.
- **Mistakes this round, caught and fixed:** the first welded version went into Adam's tab with 26 slivers (the weld's write-back skipped the sliver fold; now a shared `smooth.fold_slivers` every tool runs, and a sliver against the outline is trimmed off the outline itself). The two-material plate mesh crashed the sim's part clean-up on rebuild (an array's `map` method read as a texture); found in the scratch copy before it reached Adam's tab.
- **Z1 proof false alarm:** the proof now asks a 2 mm cutter to reach the full 9.53 mm at the narrow end of the window over the intermediate wheel (18, -56.2). Rewriting the restored plate with no change at all raises the same flag, and a direct check shows a 1/8" shank reaches that whole opening; it is the proof's raster method, not the plate. To fix in `produce.py`.
- **Left:** 16.5 mm of split wall on the motion-works plate (the tapering ends of real ledges), 34.5 mm on the main plate (not yet rebuilt).

### 2026-11-22 (morning) — Ledge starts, the hand cock band, and a 5 µm step in the write-back (notes P102-P106)

- **Adam:** "there is a new weired radius appearing at a handful of the ledges, where a plate has two depths"; notes P102-P106.
- **Cause at the ledges (P102, P103, his screenshot):** the weld itself. It moved points within 0.06 mm onto the wall below and left the rest, so wherever a ledge starts the wall jumped back to its own path in one step: a small sudden kink, seen as a double crease. A weld that fades out along the wall was tried and dropped (it pulled walls into new thin spots and more split wall). Fixed instead by windowed smoothing at the notes: P102 is one steady r2.5 arc, P103 leaves the wall below in a smooth curve.
- **Hand cock (P104, P105, also P95, P96):** its band's inner edge had been snapped partway onto the motion-works plate's walls below; redrawn as a true r59.593 circle (largest move 0.66 mm), ends blended. Its outline is now written with a 0.0002 tolerance (0.001 left 2.4 mm chords on the circle). **P106:** the arm-to-band corner (r3.7 fillet, a flat, an r6 curve) is one r5.8 arc tangent to both.
- **Checked in Adam's tab:** no slivers, no plate overlaps, cleanliness unchanged, the hand cock has no flow breaks; the sim finds no clashes (minute hand within 0.0008, hour star never wrong, escapement clean); Walls check: motion-works plate 17.5 mm, main plate 34.5 mm. Z1 proof clean: every cut within common cheap bits (the 2 mm flag at (18, -56.2) is gone on this version).
- **Found after loading, not fixed:** a thin vertical line still crosses the wall at Adam's screenshot spot and 0.6 mm from P103. It is a notch 5-7 µm deep at the top heights, about 25 such on the motion-works plate. Cause: `fair.write_back` draws every pocket piece 5 µm oversize (so no speck of plate is left where two pieces meet), but the plate outline is written exact, so wherever an upper pocket runs along a wall it leaves a 5 µm step and a notch where it starts. A test that clips the oversize back to the level's wall and re-welds removed both lines (Walls check 17.5 -> 12.9 mm, all gates clean), but the re-weld put a 41° crease where the wall leaves the one below at the screenshot spot. Not loaded. Next: pockets exact at walls in the write-back, and a graded weld (full under about 6 µm, fading out by about 20 µm) in place of the hard 0.06 mm one, then every ledge start scanned for kinks, not only the noted ones.

### 2026-11-22 (late morning) — The µm steps traced to the simplifier; ledge starts faired (Adam: "Yes, fix it")

- **Root cause of the steps between heights:** `pk2.simplify`, which writes every outline, checked each dropped point only against the line to its next neighbour, so on a gently curved wall the error added up: one wall came out as a 0.63 mm chord 3.6 µm off the true wall, and two heights' copies of a wall, simplified apart, stepped up to 6 µm (the same bug left 2.4 mm chords on the hand cock's r59.6 circle). Replaced with Douglas-Peucker: every dropped point within tolerance of its chord.
- **Write-back (`fair.write_back`):** a pocket piece is still drawn 5 µm oversize toward the pieces beside it (no speck of plate between them), but clipped 0.5 µm past its own level's wall. Tried and dropped once the simplifier was fixed (each made it worse): a level's pockets stopping 10 µm short of walls the level below already makes, and keeping the thin tips of tapering ledges.
- **Graded weld (`onewall.regrade`):** a wall point within 6 µm of the wall below goes onto it, one 20 µm away stays, between it moves part way.
- **Ledge starts (`onewall.fair_departures`):** the hard weld had left r 0.2-0.25 mm S-bends where a wall leaves the wall below (11 found on the motion-works plate, 2 of them Adam's). The standoff from the wall below is smoothed along the wall (gaussian, sigma 0.15 mm; in full within 0.1 mm of it, fading out by 0.25 mm), so a shared stretch stays exactly shared and the ledge comes off in a tangent curve. Deepest cut 38 µm, deepest fill 28 µm, never into a keep-out. The windowed smoother and rounding the edge with a true radius were tried first; the smoother added kinks where held and free points meet, and the rounding found no single edge to cut.
- **New scan (`tools/crescent/creases.py`):** the sim shades a wall smooth across a vertex only under 35° (`wallNormals`), so a sharper turn beside a segment under 50 µm shows as a thin line down the wall; a turn over 12° within 0.1 mm where a wall runs 3-300 µm off the next height is a ledge-start kink. Motion-works plate, loaded version -> fixed: notches 30 (many 6-7 µm) -> 7 (all under 0.6 µm, an eighth of a pixel at Adam's closest camera); ledge-start kinks 9 -> 1 (a ±2 µm wiggle in the wall below, under the crease angle).
- **Z1 proof (`produce.py`):** the raster's "only a smaller bit reaches here" pieces are now confirmed against the exact outlines; the false '2 mm 9.53' flags at (18, -56.2) and (16.2, -51.5) were strips where a 1/8" shank misses 0.0001 mm². Every other line of the report unchanged.
- **Checked in the scratch copy:** no slivers, no plate overlaps, cleanliness and flow unchanged, material removed at most 0.026 mm² per level, the sim finds no clashes (minute hand within 0.0008, hour star never wrong, escapement clean), Walls check on the motion-works plate 17.5 -> 14.5 mm, Z1 proof clean. Renders at Adam's screenshot spot, P103 and an unnoted ledge start: lines gone, ledge starts tangent.
- **Loaded into Adam's tab** (his autosave backed up as `scenes/bspk-scene-2026-11-22_0852-before-ledge-fairing.json`; no edits since the last load; his 106 pins carried): the same results there, Walls check motion-works plate 14.5 mm, main plate 34.5 mm, Z1 proof clean. P103's reply updated.

### 2026-11-22 (midday) — Main plate rebuild, first attempt (scratch only, not loaded)

- **Adam:** "Start it" (the main plate's rebuild: rim, caps, one-wall walls).
- **Works in scratch (`tools/crescent/mainplate.py`):** `merge_caps` folds the worm cap (D30) into the stem cap (D31): one part on 5.05 mm stock, the 0.40 mm gap between them bridged inside the stem groove (air down to 3.6, so no plate removed), r 0.5 inside corners where the bar meets the square, the worm end milled 2.25 mm thinner from underneath; the main plate's worm seat opened by the two corner fillets (0.107 mm²); P91 re-homed. `true_rim` makes the main plate's rim a true r 66 circle (its 13 smooth dots sagged 83 µm between them) and snaps every plate edge that runs along the rim onto it, but not the plates' corners at the rim: the dents at 162° and -174° (rim plate and crescent bridge, down to r 65.70) are gone and every plate reads r 66.000 along the rim.
- **Not yet clean, so not loaded:** every plate's pockets and cuts were drawn to the sagging rim, so the true rim leaves slivers: main plate 83 (even with its 11 rim pockets carried out past the new rim), motion-works plate 12, crescent bridge 8, rim plate 2; the merged cap 1 sliver and 2.6 mm of split wall where its underside pocket meets its outline.
- **The level-model rebuild of the main plate did not converge:** its 35 "plate under 2 mm taken down" pockets were drawn to 72-sided circles; snapped onto true circles and welded, they break into comb-like strips in the thin webs between recesses (best try: 149 notches, 26-118 slivers). Next approach: recompute those pockets from the recesses as true circles instead of snapping the old ones, then weld.
- **Finer circles (written, held back):** the sim draws every round cut as 72 sides, which leaves 2.2 mm flats on the main plate's recesses (the vertical bands). Written: 72 sides up to r 3.4 (every screw, pilot and bearing seat, unchanged), sides about 0.3 mm long on bigger circles (only the main plate's 13 recesses have any); measured on Adam's current main plate it gives no slivers and fewer notches (56 -> 30). It was put into the live `sim/index.html` before testing in scratch, which breaks the working rule; reverted the same hour, and the tools' shared circle (`plate_clean.ring_sim`) is back to 72 sides with the finer rule noted beside it, until it is tested in scratch with the rebuild.
- **Tool changes kept:** `onewall` split into level cores (`regrade_levels`, `fair_levels`), checked to reproduce the loaded motion-works plate exactly; `fair.write_back` takes `fixed` (air other cuts already make) and names pieces at depths with no pocket; `hairline_check.ring` (and so `walls.slabs`, the crease scan and the split measure) now uses the shared `ring_sim` instead of its own 72-gon, so the checks always see the circles the sim draws.

### 2026-11-22 (afternoon) — Test A: a plate stored as one region per tier (scratch only)

- **Adam's question:** build a thick plate as stacked plates (e.g. four 1/8") and boolean them into one 1/2" part to mill, if that aligns shelves, ledges, recesses, overlaps, wall continuity, bumps and indents better. Answer given: yes as tiers, but at the floors the parts need (not fixed 1/8"), and each tier derived from the one below (never drawn as an independent plate), so an untouched wall is the same edge in every tier; then the merge is exact. Test A checks whether storing a plate that way, instead of as pocket pieces by depth, ends the split walls.
- **How:** `fair.write_tiers` (beside `write_back`) writes the motion-works plate's level model (the one the loaded version came from) as one pocket per tier holding all of that level's air (nested, so at any height the sim's union is exactly that level), each tier reaching 0.3 mm past the plate's edge, outlines kept to 0.1 µm (the sim's grid), nothing drawn oversize, no sliver folding.
- **Result against the loaded version:** split wall 28.9 mm both (the sim's Walls line 14.4 against 14.5); notches 7 -> 3 (all under 0.6 µm either way); two µm wiggles (13-16° over 20-35 µm) the old 1 µm simplification had hidden now show; no slivers, no overlaps, cleanliness, flow and Z1 identical; the sim finds no clashes; renders at Adam's screenshot spot identical. Cost: 15,479 pocket dots against 2,684, the plate rebuilds in about 190 ms against 95, Run checks 11.2 s against 9.0.
- **What it says:** on this plate the storage is no longer what limits the walls; this morning's write-back fixes (Douglas-Peucker simplifier, pockets stopped at their own wall) already brought the pocket version to the level model's limit. The 14.5 mm left is real geometry in the model: ledges that taper out to nothing, which Adam then confirmed are intended (next entry). Tiers would still earn their place where the pocket write-back fails (the main plate, test B) and for editing a wall across tiers (C); test A doesn't prove either.

### 2026-11-22 (afternoon, later) — Tapers are transitions, not split walls; the Walls check tells them apart

- **Adam,** shown the 15.5 floor at P103 thinning from 0.3 mm to nothing over about 3 mm with two ways to end it in a step: "oh. no... taper to nothing is intentional.... thats two walls merging to a seamless transition. something ive been fighting for. smooth transitions." What he fought was abrupt geometry: kinks where a wall leaves the one below, steps, notches, bumps, and one wall drawn twice a few µm apart. A wall splitting off another in a smooth tangent curve, so a shelf grows out of the wall, is the goal. Rule kept in memory: never step a taper; make tapers better (tangent start, steady widening).
- **The mistake:** the Walls check (and every "split wall" figure since this morning) counted any wall 3 µm to 0.3 mm from the one below, so every taper's start was reported as a defect and drawn magenta in his view.
- **`tools/crescent/tapers.py`:** each run of drawn split segments (chained along its loop, plus one segment past each end, since the sim judges a segment by its middle) is classified by its gap sampled every 0.05 mm: *taper* (meets the other wall at one end, under 6 µm, and opens past 0.25 mm at the other, the gap rising along at least 85 % of it), *shoulder* (parts by 0.1 mm or more and rejoins), *dip* (comes within 0.3 mm and leaves without meeting), *cross* (two walls crossing at a shallow angle), *copy* (everything else: the gap stays small, parts and rejoins under 0.1 mm, or ends in a jump). Negative control: the version before the weld (2026-11-22, r7) has 48.8 mm of copies on the motion-works plate; after the weld 0.6, before this morning's fixes 1.2, now 0.
- **Sim (`index.html` buildPlate and the Checks panel, tested in the scratch copy, then live):** the same classification; copies and crossings are drawn magenta and listed as "Walls drawn twice"; tapers and shoulders are drawn as ordinary edges and listed as "ledges that taper out into a wall, kept as transitions". In the scratch copy on Adam's scene the sim matches the script: motion-works plate 0 mm of copies (14.5 mm of tapers), main plate 1.9 mm of copies (32.6 mm of tapers), and the old r7 version 48.8 mm of copies. The magenta at P103 is gone.
- **Left:** the main plate's 1.9 mm of copies (two runs by the worm and stem cap's seat at the 9.9 floor); the weld's rule that removes a ledge never 0.5 mm wide anywhere (it may remove a subtle shoulder Adam drew; to be relaxed to the copy test above when the weld next runs).
- **Committed** as `f69b01e` (local, not pushed), with `tools/crescent/gates.py` (one command for every offline gate) and `scenes/` ignored.

### 2026-11-22 (evening) — Main plate, second attempt (scratch only, not loaded)

- **Adam:** "lets get through the main plate then push".
- **True r 66 rim with the clean pockets regenerated** (`plate_clean.py` run on the true rim and finer circles, instead of snapping the old pockets): notches of 1 µm or more on the main plate 29 -> 3, but the rim breaks where real cuts cross it (the balance side window at -174° and 163°, the barrel side window at 95°, the stem groove and crown flat at about 45°): taking the knife edge of plate between each cut and the rim down meets the true circle in a long near-miss, leaving shallow notches (0.05 mm deep, which the floor-strip rule carries down to the 1.3 floor) or hairlines of rim. Tried and dropped: cutting or restoring thin bits along the rim (new slivers at their own edges, 57), welding each level's edge onto the rim (29 slivers), not carrying the rim-crossing pockets out (42).
- **Found:** regenerating the clean pockets on Adam's current scene gives 14 slivers at the same rim spots even with the tool exactly as it ran on 2026-11-19 (old simplifier, 72-sided circles): the main plate in his tab is no longer reproducible from `plate_clean` alone, so a rebuild has to deal with the rim crossings itself.
- **A safer route, built:** the caps merged, and the other plates' rims snapped onto the main plate's rim as drawn (`mainplate.onto_main_rim`, its outline untouched): the dents at 162° and -174° go (moves up to 0.28 mm), but the plates that moved need their cuts re-cut (slivers: motion-works plate 12, crescent bridge 2, rim plate 1, merged cap 1). It keeps the main plate's 83 µm scallop between its 13 dots on every plate's rim.
- `plate_clean.py` and `produce.py` were put back as committed (finer circles held back there); the scratch sim alone draws finer circles.

### 2026-11-22 (night) — The resolver path agreed; the main plate's intent inventory; the first resolver prototype (scratch only)

- **Adam:** "i really want this sim to be able to produce parts eventually ... i need a clear path." The path is in §7 ("The resolver path", R1-R7). His answers to the inventory's questions ("Use your answers"): the balance well stays Ø39; the escape wheel and fork recesses are re-derived from today's parts; a knife edge where a cut meets the rim becomes one r 1.2 arc into the rim (its thin shelf a taper, kept); rule R4 keeps 2.4 mm and r 1.2.
- **R1, `intent/main-plate.md`:** 11 of 14 recesses are the gear's tips + 0.75 with the floor 0.5 under it; all 8 bearings sit under the lowest recess on their arbor, as deep as they are wide; all 10 pilots sit under a screw of a part standing on the plate; the windows and crown works are sized from their parts; the 35 "Clean" pockets are the output of rule R4, not intent.
- **What the prototype taught (`tools/crescent/resolve_main.py`):**
  - writing a plate's derived regions as pocket pieces (subtract, drop strips under 6 µm, reach 0.3 past every wall) is where its slivers come from; without the 6 µm filter: 980 slivers;
  - writing the level regions as tiers beside the original cuts draws every circle twice (758 notches); as the only source of the air, the levels' own defects show (760);
  - every closing re-draws the curved walls it touches (recess circles, the rim) within its 2 µm tolerance, leaving a zigzag along them: the real cuts have to stay exact, the rounding only adding air away from them and overlapping into them;
  - the floors have to be welded and faired like the motion-works plate's (4.1 and 4.2 are only 0.1 mm apart).
  Result on Adam's scene: slivers 83 -> 4, cleanliness 0, walls drawn twice 73.5 -> 15 mm, notches 506 -> 49, kinks 41, nearly all at the crown works (stem groove, worm pocket and seat, crown flat) and where the side windows meet the rim. His current plate: 0 slivers, 1.9 mm, 29 notches, 0 kinks. Not loaded.
- **Still to do in R2:** the crown-works spots and the rim crossings; the recesses resized by the decisions; and the semantic cuts: in the prototype the tiers carry every cut, so a recess no longer follows its arbor until the resolver reruns (fine once it reruns on every change, R6). `plate_clean.ring_sim` draws the finer circles again (uncommitted; the live sim still draws 72 sides).
- **Later the same night ("Keep going"):** the taper test's wobble allowance raised from 0.02 to 0.5 µm (`tapers.WOBBLE`; the sim's grid is 0.1 µm, and a 21.6 mm groove wall had flipped from taper to copy on grid noise; the old r7 control still shows 46 mm of copies; the sim's own check still uses the old allowance, to port with the resolver). Measured by size, the resolver's remaining defects are small: notches median 0.9 µm, 6 of 5 µm or more (largest 13.6; Adam's current plate has one of 49 µm); 4 slivers 2.4-2.9 µm thick; 19 kinks moving the wall 2 µm or more (largest 23 µm); 4.1 mm of walls drawn twice. Nearly all at one corner: where the stem groove, the worm pocket and the worm seat meet, rounding rule R4 rounds the outside corner of plate r 1.2 at each floor on its own, and at 9.9 the seat changes the corner, so two roundings 0.06 mm apart with jogs. Rounding the plate's own inside corners where the groove meets the seat (r 0.5, the seat reaching 0.3 into the groove) is the right seat geometry but did not move these numbers; welding derived walls within 0.1 mm across floors made 17 slivers and was taken out.
- **Next in R2:** decide each rounding once, at the floor where its corner first appears, and carry it up unchanged unless a cut at a higher floor needs more room; then the side windows' rim crossings, the escape and fork recesses, and renders against Adam's plate.

### 2026-11-22 (late night) — The main plate resolved: a candidate that beats today's plate (scratch, not loaded)

- **Adam:** "Yes, build it."
- **One rounding per corner (`resolve_main.levels`):** what rule R4's rounding adds at a floor is kept as whole pieces, tips and all, except a piece thin everywhere (under 0.15 mm) that lies against a rounding a lower floor already made (the same corner rounded again a hair differently, so the one below carries up); a thin piece with air along at least 75 % of its edge cuts a hairline of plate away and stays; a corner's first rounding always stays (dropping thin first roundings had left the side window's corners at the balance well sharp).
- **The recesses from today's parts (`resolve_main.recesses_from_parts`, decision 2):** escape wheel Ø19.5 -> Ø19.42, pallet fork sweep Ø22.7 -> Ø20.34 (the fork's farthest point outside the balance well over a ±3.2° swing is r 9.42).
- **The plates on top (`mainplate.snap_rims`):** rim stretches (within 0.6 of r 66, running along it, at least 1 mm long, touching it) go onto r 66, blended over 2 mm at their ends; a point-by-point weight had flickered at the plates' corners and left spikes and slivers, and a 0.6 mm blend put an S into the corners. Largest moves: rim plate 0.30 mm and crescent bridge 0.30 mm (the dents), hand cock 0.08, motion-works plate 0.09. The caps merge now rounds the main plate's own inside corners where the stem groove meets the seat (r 0.5).
- **Checks on the candidate (Adam's scene of the evening as the base):** no plate overlaps; no slivers on any part; cleanliness unchanged except none new; walls drawn twice: none on the main plate, the motion-works plate or the cap (tapers kept: main plate 17.7 mm, motion-works plate 14.5, cap 1.3); main plate notches of 1 µm or more: 1 (today 29, one of them 49 µm); flow breaks level with today (3 new, mild flat spots at plates' ends on the rim, 3 gone); Z1 proof clean (every cutter within common bits, nothing standing alone); in the scratch sim: no clashes of any kind (the fork in its smaller recess, the merged cap in its seat), the minute hand within 0.0008, the hour star never wrong, the escapement clean; Walls line "no wall is drawn twice". Renders: the dents at 162° gone, the caps one part, the recesses and the side window's corner as before; a faint vertical line where the side window's rounded corner joins the rim (the r 1.2 arc meeting r 66).
- **Costs:** Run checks takes about 25 s on it (about 9 before: the main plate's tiers carry about 52,000 dots); and the main plate's recesses now live in its tiers, so dragging a wheel no longer moves its recess until the resolver reruns (R6).
- **Tool fixes on the way:** the taper test also counts a stretch whose gap climbs steadily from touching to open as a taper or corner (an underside step meeting an outline at an angle had been called a copy); the old r7 control still shows 46 mm of copies. Both rules tested in the scratch sim, then put in the live sim with the load.
- **Loaded into Adam's tab** ("Load it"; his autosave backed up as `scenes/bspk-scene-2026-11-22_1421-before-main-plate-resolve.json`; no edits since the base; his 106 pins carried, P91 moved onto the merged cap): the same results there (no clashes, the minute hand within 0.0008, the hour star never wrong, the escapement clean, "no wall is drawn twice", Z1 proof clean; Run checks 20.5 s). P91 and P97-P100 answered (the -174° dents were 0.22 mm deep, not the 0.15-0.17 the earlier replies said). The project file refreshed from his scene (his notes left out, as before); committed and pushed.

### 2026-11-22 (late night, later) — Motion-works plate: inventory and a first-stage resolver (scratch only, not loaded)

- **Adam:** "Yes, next plate", then "Use your answers" to the four questions in `intent/motion-works-plate.md`: ledges the parts' space + 0.6 with his features at the sim's 0.5 gap; the seconds bridge's seat a clean +0.3; the escape and fork bearing bosses r 3.5 (2 mm of wall); the bridge round the hand pinion kept as he drew it.
- **What the inventory found:** a bottom layer (12.7-15.5) over the wheels below, with two openings through (the window over the intermediate wheel; the balance and escapement opening, 17.7 mm of it on the main plate's balance-well circle); three ledges, each floor 0.5 under the lowest part on it (15.5 snail, hour ratchet, pins, the seconds bridge on it; 17.1 hour hub, hand pinion, lever, the spring's wire; 19.1 star, jumper, barrel ratchet, click); ledge walls measured 0.55-0.65 mm outside the parts' space (which includes the sim's 0.5 gap); Adam's features closer than that (the spring's finger, the bridge round the hand pinion, the band and slot over the barrel, the walls by the snail, the feeler groove's end). The main plate's smaller fork recess moves nothing here (the arms replaced that part of the opening).
- **`tools/crescent/resolve_mw.py`, first stage:** today's floors written as tiers through the one-wall pipeline: no slivers, cleanliness unchanged, no walls drawn twice, notches at most 0.4 µm, no kinks of 2 µm. Decisions 2 and 3 as edits on the finished floors did not hold up: the seat left 25-30 slivers where its gap meets the windows the bridge spans; the bigger bosses left 24 sharp steps where they meet their arms, and blending them a 143 µm notch and 6 slivers. Both are switched off: done properly they come from generating the plate's cuts from intent (the seat simply the bridge + 0.3, the arms and bosses drawn as shapes with the bosses blended tangent into the arms, the ledges from the parts' sweeps + 0.6 with Adam's features as protected shapes), which is also what the round trip (R6) needs when parts move.

### 2026-11-22 (evening, late) — The sim resolves parts itself: intent and resolved kept apart, Resolve and Export buttons (loaded)

- **Adam:** "i want it built so it can be a sim for parts... not make this clock mech flawless. i want the sim right, not the clock thats for beta", and to stop asking for a go at every step. The motion-works seat and boss edits (above) are dropped: Crescent's geometry is taken as it is, and the work went into the sim.
- **Intent and resolved, kept apart.** Every flat part now keeps its *intent* (outline and cuts as drawn: what Adam edits) and, once resolved, `resolved`: the part as the machine will cut it (an outline and one region per floor). The view and every check (Walls, Run checks' clash and motion tests) use the resolved part while it was made from the intent as it is now (a key of everything the resolver reads); change the intent and the part shows as drawn again, marked "changed since resolved" in its card and in Checks, until it is resolved again. Resolving never starts from an earlier result, so dragging a polyspline and resolving can't pile a fix on a fix. Undo and redo carry it.
- **`tools/plates/` (generic, no project in it):** `geo.py` (the exact-polygon kernel), `onewall.py` (graded weld, faired ledge starts), `resolve.py` (the resolver: per floor the air, hairlines and with `minWall` thin walls and towers taken down with one rounding per corner, the smallest end mill's reach (inside corners it can't cut stay plate), walls made one, tiers out), `export_step.py`, `api.py`. Shop rules: the project's `shop` {cutter, minWall}, overridden per part (`d.cutter`, `d.minWall`, both in the part's Machining card).
- **In the sim:** a Machining card on every flat part (status, smallest end mill, thin-wall takedown, Resolve, Export STEP) and a Machining line in Checks with "Resolve these". `serve.py` runs the tools for the sim (`POST /resolve`, `POST /export`, each in its own process); the public site has no server, so there they say so.
- **Checked:** the main plate's intent rebuilt from the scene saved before its resolve plus the three design edits approved that night (caps merged, true r 66 rim, escape and fork recesses from the parts); the generic resolver gives Adam's approved main plate back (outline identical, every floor within 0.01 mm² of 9,000). All 18 parts with cuts resolved in the sim (main plate 49 s, motion-works plate 17-28 s, the rest under a second): walls clean, tapers kept, all 23 checks pass. The smallest end mill (Ø1) can't cut some small parts as drawn: barrel ratchet roots 3.3 mm², retrograde lever 1.5, hour star 0.7, hour ratchet 0.6, pallet fork 0.35; the resolved parts show the radius the cutter leaves, and the motion checks still pass with them. A smaller cutter per part is one setting.
- **Export:** a DXF for every part (2.5D CAM, Makera Studio: the outline, each floor's rings on layer `DEPTH_<mm>`, drilled holes as true circles on `DRILL_<Ø>_...`, seats and countersinks), exactly the resolved dots; STEP and STL for every part, one solid each. The walls go to the solid as true arcs and straight lines (`tools/plates/fit.py`): every resolved dot within 2 µm, each piece starting and ending on one of the part's own dots. The main plate's 112,000 dots become 818 pieces, the motion-works plate's 58,000 become 3,300; both build in under 5 s (all 18 parts: valid read back from the file, volumes within 0.05% of the tiers; the whole export 3 s for a small part, 13-18 s for the big plates). What it took, all generic:
  - **Shared walls fitted alike.** Each floor band is its own slab, and a wall that runs through several bands is fitted once and reused, so the bands meet exactly and glue into one solid. The tiers first get the same dots along a shared wall (each was thinned to 0.1 µm on its own, keeping different dots), and a dot within 6 µm of another floor's wall goes onto it, the resolver's own GRADE rule (left apart, the walls of two floors run a few µm side by side where a taper ends, and the floor between is a sliver whose edges cross once the file is read back).
  - **Floor specks** under 0.001 mm² where two floors' walls part and meet again go to the band above.
  - **Arcs held to the dots' own segments** (no more than 5 µm off between neighbouring dots: three dots across a straight side once made an arc bowing 0.2 mm), and **held tighter where the wall comes back near itself**: a third of the gap, so the pieces either side of a µm spike can't cross. Each face is checked (shapely); one that still crosses keeps those stretches as exact segments; one whose resolved wall itself crosses (by less than the 0.1 µm grid, D20) is uncrossed.
  - **The solid is read back and checked**, since a solid can be valid in memory and not once written. If one glued body fails, stacked bodies are tried.
  - **All drilled holes in one cut** (one at a time rebuilt the whole plate each time: 66 s for 15 holes; together, 8 s).
  - What didn't work: cutting tiers from a block (over 10 minutes: coincident faces), slabs with the raw dots as walls (over an hour), spline fitting (an invalid solid on a pill outline).
- **The resolver leaves µm hooks:** a few 3-dot bumps and spikes 1-20 µm across in the resolved walls (outline and every tier alike, so from the resolver, not the export). Below what the machine holds, and the export carries them faithfully; worth a look in the resolver's corner rounding when it is next opened.
- **Not done:** speed (the main plate's 49 s: a local-tile speedup changed sub-µm decisions and was reverted); motion-works decisions 2 and 3 (seat +0.3, bosses r 3.5) wait for the plate's cuts to be generated from intent; one part milled on the Z1.

### 2026-11-23 — Beta 2 starts: gears and a turned part to STEP, New project, a fit table, the Air

- **Adam's brief:** Beta 2 is a hand-set Hemistitch, between Crescent and a toy in complexity: a crown whose worm drives a small train to an hour disc and a minute disc that always keep true time against each other; standard movement layering (at least two plates and a bridge); smallest envelope with 3 mm brass rod, 3 x 6 x 2.5 flanged bearings, 1/8" and 3/8" acrylic, delrin (now 1/16" and 1/8" sheet, 1/4" and 3/8" rod), any M screw. Discs can be tiny (V-carved and inked; sub-1 mm letters read). **All testing on the Makera Carvera Air** (bought that week, with its 4th axis); the Z1 is retired as the weaker machine. Claude starts the project (brief in, first parts out, organised); Adam edits from there. Gears must become STEP ("that matters alot"); the crown, stem and worm one delrin part as a 4th-axis trial. Hudson is cutting a press-fit test for hole sizes.
- **Decided in chat:** bearings in the plates with rods turning with the wheels (steadier meshes, coaxial compounds, pinions a third smaller; no extra height); the corner by a worm, not bevels; turns per hour = minute pinion teeth / worm starts when the worm drives the intermediate wheel. The Air's facts (memory `project-makera-air`): 300 x 200 x 130, 13,000 rpm, 1/8" collet, 4th axis Ø92 x 200 harmonic drive; MakeraCAM's 4th axis is Rotation Relief only (a radial raster over a mesh), so a worm is cut as a relief; Fusion is the upgrade route.
- **Gears to the machine** (`tools/plates/gears.py`, generic): a gear part is what comes off the machine as one piece: one gear, or gears on one arbor sharing a `part` id (a compound: a pinion standing on its wheel, cut from one sheet and milled from the pinion's side, one floor per gear). The sim sends its own numbers for it (module, teeth, shift, thickness, height, bore, the crossing arms' windows, the partner each gear meshes with); the resolver runs the same floors loop as a plate (`resolve.floors_from`), so what the end mill can't reach at the tooth roots and in the windows' corners stays plate; export writes DXF, STEP and STL like any plate, turned and placed on its arbor. Resolved in the piece's own frame, so moving an arbor doesn't make it stale. The log says, per gear, how wide the tooth spaces are at the root, how close the cutter gets to the root circle, and whether its **root fillet climbs into the part of the flank the partner's tips work on** (from the start of the active profile, where the line of action meets the partner's tip circle): INTERFERENCE if it does. Tooth tips are cut as drawn (the plate resolver's 0.1 mm corner rounding is for plates: a gear passes `speck` 5 µm). In the sim: a Machining card per piece in the arbor's panel (status, the log, its own end mill, Resolve, Export STEP) and one tooth space close up per gear: the plate as cut, magenta where the cutter can't reach, the drawn tooth as a line. Gear defs gain `bore` (mm or a fit's name: the view shows it), `arms` (number of crossings; the hub clears the bore by `rules.arms.hubWall` and a pinion standing on the wheel) and `part`; arbors gain `partNames`.
- **Checked:** module 1 / 1 mm cutter (Hemistitch-1, which ran) clears by 170-400 µm; 0.6 and 0.5 with the 0.5 mm end mill clear by 100-300 µm; **module 0.4 with the 0.5 mm end mill does not**: the 15-tooth pinion's spaces are 0.39 mm at the root, the cutter stops 118 µm short and its fillet climbs 47 µm into the wheel's path. With the 0.4 mm end mill it clears. Beta 2's intermediate wheel and pinion (one 1/8" delrin piece) export as one valid solid in 10 s.
- **Turned parts** (`tools/plates/turned.py`, generic): a drawn part with `turn: {v}` is half a profile turned about the sketch line v = turn.v, so its diameters and lengths are dragged like any outline. `worm: {from, to, module, starts, hand, pa}` cuts a helical groove into the blank over that span (pitch Ø = the blank's Ø there less 2 modules; the groove's axial section swept along a helix, Frenet, one per start); `flutes: {from, to, count, width, depth}` cuts ball-end grooves along the axis; `stock` is checked. Export is the true solid (STEP for Fusion, STL for MakeraCAM), no resolve and no DXF (the 4th axis cuts it whole). The sim draws the same surfaces sampled, with a card for the worm's and flutes' numbers. Beta 2's crown, stem and worm: 14.5 long, Ø9 crown with 12 flutes (Ø1 ball, 0.45 deep) from 3/8" rod, module 0.5 one-start worm (pitch Ø6, lead angle 4.76°), journals Ø3; valid read back, 5 s. Checked as a true helix (the thread's section turns 90° per quarter lead) and against the exported intermediate wheel: no overlap over a range of worm angles, so it meshes with play.
- **One start, not two:** a spur wheel meets a worm's thread at the lead angle; a flat plate can't tilt the stem to match (that tilt is about the line joining the two centres, so the crown would rise), so the lead angle has to stay small: one start, 4.76°, which also self-locks. With the worm on the intermediate wheel that is 12 crown turns an hour (two starts would give 6 but need a 9.5° tilt). Crescent's stem was tilted 6° about the vertical axis, which doesn't line its thread up with the wheel: logged in §9.
- **Fits:** one table per project (`S.fits`: name -> Ø, optional seat, note; it starts from `project.defaults.fits`). A cut names its fit (`c.fit`) and takes its size and seat from the table; a gear's `bore` can name one too. Edited under Shop and fits in the side panel; every hole that names the fit follows, logged and undoable, and the plates show as changed since resolved. The sizes are placeholders until Hudson's press-fit test.
- **New project:** a New button beside Project → Open: a name and a line or two, and an empty project opens (no gear train yet: the sim now runs with no arbors), set up for the Air with the placeholder fits. Projects started here are kept in the browser and listed under Open.
- **The resolver:** a fill the cutter leaves in an inside corner is now pushed 1 µm into the wall it fills against before it goes back to plate; at module 1 it had come away from its wall in one tooth space and been dropped as a separate piece. Crescent's main plate, motion-works plate and hour star re-resolved and exported after the change: all valid read back, volumes within 0.004% of their tiers.
- **Projects** (written by `tools/beta2/make_projects.py`; rerun to regenerate): **Air size study**: three 3:1 pairs at module 0.6 (11/33), 0.5 (12/36) and 0.4 (15/45, cut with the 0.4 mm end mill), each pinion the fewest teeth that leave 1 mm of wall round its rod, in 1/16" delrin between three 1/8" acrylic plates (base with bearings flange-up and M2 threads, a frame, a top plate milled from underneath), 41.6 x 76.9 mm; every hole names a fit. The first Air cut from the sim. **Beta 2**: hour disc left, minute disc right (Ø19, 20 apart), the intermediate arbor below between them; minute pinion 12 -> intermediate wheel 36 (one piece with its 12-tooth pinion) -> hour wheel 48; module 0.5; the crown, stem and worm meshing the intermediate wheel from below. Rates check (minute 1 h, hour 12 h, both clockwise), no clashes (tightest 0.19 mm: the hour wheel over the intermediate wheel). Plates come once Adam has seen the layout.
- **Not done:** Beta 2's plates and bridge; the discs as machinable parts (their engraving as a V-carve layer); a mesh check for the worm in the sim; clash checks for drawn parts; nothing cut yet.

### 2026-11-23 (later) — Beta 2, the watch version: crown at 3 o'clock, five arbors, black delrin

- **Adam:** this is the watch version of Hemistitch: build the movement to a reliable machining tolerance, then scale the watch case (Fusion `Dual_Dial_Concept` v19, project Watch: two Ø19 dials at x ±10.4, an 11 mm case, swivel lugs) to fit it. The crown at true 3 o'clock: the lugs pivot on the case sides 7.5 mm off the dial line, leaving a 9.8 mm slot, so 4 o'clock is out; and no extra 4 mm of thickness. Show the guts like a standard calibre: bearings and rod ends as jewels, visible screws, a window onto the worm, bridges that leave gears exposed, a little skeleton. All black delrin (1/16" and 1/8" sheet, 3/8" rod for the stem); he has the M2 taps.
- **The train** (`tools/beta2/make_projects.py`, `sim/projects/beta2.json`): module 0.6 (the 0.5 mm end mill has room in every tooth space); minute pinion 12 ← first intermediate 26 (one piece with its 12 pinion, from 1/8") → second intermediate 32 (one piece with its 13 pinion; four arms) → hour wheel 27, exactly 12:1. A fifth, the **crown arbor E**: a 16-tooth worm wheel in a pocket in the lower plate, level with the worm, and a 12-tooth pinion on the first intermediate wheel, running in plain delrin holes. 16 crown turns an hour; the worm (module 0.6, one start, pitch Ø5.3, 6.46° lead, its groove 0.3 mm wider for backlash) self-locks. Three reductions turn the hour disc the other way to the minute disc.
- **Why these tooth counts:** both bearings of every arbor are below (one in each plate), so every rod runs up through every gear layer to its own top part. A wheel must clear the next arbor's rod: at module 0.6, next wheel ≥ this wheel − its pinion + 7.4 teeth. With the hour wheel under a Ø19 disc, only two tooth sets pass; this is one.
- **Why the crown arbor:** the minute disc's rod sits on the 3 o'clock line only 10 mm from the wall, so a centred stem can't reach the train. The stem stays short, its worm lies inside the two plates (a window through the lower plate shows it from the back) and turns E. Searches over every rod, bearing flange, layer, the worm and the stem put the movement at **47.1 × 33.3 mm, 13.4 mm** from the back of the plates to the top of the discs (the worm 0.9 mm proud of the back, in its window). The case grows: about 5 mm wider than `Dual_Dial_Concept` (51.5 if it stays centred on the dials) and 3-4 mm thicker.
- **Heights** (z 0 = top of the upper plate): plates −6.35 to 0; layer 1 at 0.5 (the first intermediate wheel; the minute and E pinions centred on it); the second intermediate wheel 0.3 over the first; the hour wheel **riding 0.49 mm high** on the second intermediate pinion, so the hour disc sits right on it and clears the pinion; both discs 5.475 to 7.06.
- **Parts:** lower plate (bottom bearings flange-up, the worm window, E's wheel pocket, the stem channel, M2 threads), upper plate (top bearings, their flanges showing like jewels; the worm window and stem slot; counterbored plate screws), stem bridge (milled from underneath: its feet hold the stem's journals down, a window onto the worm, pan heads on top), the crown, stem and worm (one 4th-axis part), six gear pieces. In the scratch sim: rates right, no clashes with rods counted (tightest 0.3 mm), all three plates and all six gear pieces resolved (root fillets clear of the partners' working flanks by 149-340 µm), the stem and E's wheel exported valid. The worm checked against E's exported wheel by turning it: with 0.15 mm backlash it cleared at one angle only (about 0.07 mm of play); with 0.3 it clears over 45° of worm turn (about 0.24 mm).
- **Sim, generic:** a gear can mesh more than one gear (an idler, a wheel two pinions drive: partners in the clash checks, its height from its first mesh); a mesh's **pinion offset** `dz` (a wheel riding high or low on a longer pinion; edited in the pinion's card; Checks warns under 70% face); **rods** (`rules.rod: {d, from}`: drawn in brass, clash-checked like any part); worm `backlash`; a gear piece's root fillet checked against every gear it meshes.
- **Not done:** the discs as parts to export (with their V-carve layer); a worm mesh check inside the sim; clash checks for drawn parts (plates, the bridge and the stem against the gears); the case; nothing cut yet.

### 2026-11-23 (evening) — Beta 2 centred: discs centred on the movement, crown on its centre line

- **Adam, two flaws in the first watch layout:** the crown was at 3 o'clock on the dials' line but not on the movement's (the train sat above the discs, so the movement's middle was 5.6 mm higher, and the crown would have met a hinged lug's pivot); and on AXIS and Hemistitch the discs are centred on the movement. A more complex transmission is fine.
- **Now:** the movement (46.1 x 34.6 mm, 13.6 mm tall) is centred on the two discs, and the crown is on that centre line. The train runs on above and below the centre: the first intermediate sits above, between the discs, the second below (both show in the gaps between the discs). The crown arbor E now drives the **minute pinion** with an 18-tooth wheel of its own, from the side opposite the first intermediate wheel (the minute pinion meshes two wheels). Its worm wheel has 15 teeth: **10 crown turns an hour** (one turn = 6 minutes).
- **Slimmer crown works:** the stem's journals are Ø1.8 and run in a channel in the lower plate, closed by the upper plate, so no stem bridge and no slot; and the minute arbor runs in plain delrin holes (its bearings would sit under the disc, unseen), so inside the plates the worm only has to clear the minute rod. That brought the crown arbor 3 mm closer in and made the centred box possible. The second intermediate wheel rides 0.3 mm over everything on layer 1 (it passes over the minute pinion and E's wheel).
- **Checked in the scratch sim:** rates right, no clashes with rods counted (tightest 0.3 mm), both plates and all six gear pieces resolved (root fillets clear by 162-415 µm), the stem and E's worm wheel exported valid, the worm turned against E's exported worm wheel: clear over 45° of worm turn (about 0.24 mm of play). Loaded into Adam's tab (his previous scene backed up in scenes/).
- **Lost on the way:** the stem bridge (the "at least one bridge"). A centre bridge between the discs holding the two intermediates' top pivots, with their jewels in the gaps, is the obvious one; its feet need room at the top and bottom edges, where the intermediate wheels reach.

### 2026-11-23 (evening, later) — Beta 2 · aligned: both intermediates on the centre line (a second project, to compare)

- **Adam:** can the first intermediate move so both intermediates share one vertical line, for symmetry on the top plate (their brass rods showing through the plate or a bridge); then: couldn't a new gear do it, instead of making the first intermediate so big?
- **Three reductions only:** the nearest-centre set (13 → 33 | 14 → 28 | 11 → 26) put both on x = 0.19, but at 44.5 x 42.2 mm: on one line, one intermediate sits far out and its 33-tooth wheel reaches high. **An idler alone doesn't help:** on the centre line an intermediate wheel sits within 10.4 mm of a disc arbor, so in the same layer it either meshes that arbor's pinion directly (forcing the big wheel) or hits it.
- **A fourth reduction does it:** a **transfer arbor B** under the minute disc's lower edge: minute pinion 12 → B 18 | B pinion 11 → first intermediate 22 | its pinion 11 → second intermediate 22 | its pinion 13 → hour wheel 26 (12:1 exactly). Both intermediates exactly on x = 0 (4.5 below and 5.4 above the middle). **45.5 x 32.4 mm, 13.8 mm tall**: smaller in plan than Beta 2 (46.1 x 34.6) for 0.2 mm more height. The four stages share three layers (bottom: B's pinion and the first intermediate wheel; middle: the first intermediate pinion and the second intermediate wheel; top: the minute pinion with B's and E's wheels, the second intermediate pinion with the hour wheel), so both discs sit on top: the minute disc right on its pinion, the hour disc 0.3 over its wheel. Four reductions turn both discs the same way. 10 crown turns an hour (E 15/18).
- Found by searching layouts with the layer of every stage free (`tools` scratch searches; positions are exact in the generator: A2 one centre distance from the hour arbor on x = 0, A1 one below it, B where its two circles cross). Written as its own project (`sim/projects/beta2-aligned.json`, Project → Open "Beta 2 · intermediates on the centre line") by `beta2_aligned()` in `tools/beta2/make_projects.py`; Beta 2 itself unchanged. In the scratch sim: rates right (both clockwise), no clashes with rods counted (the hour wheel raised 0.09 to clear the first intermediate pinion it overhangs), both plates and all eight gear pieces resolved, the stem and E's worm wheel exported valid, the worm clear of its wheel over 45° of turn.

- **The crown up (Adam: "that crown can move way back up in z now"):** in the aligned layout the minute pinion and E's wheel are on the top layer, so at 3 o'clock the two lower layers are empty. The worm rises out of the plates to the highest axis that clears the top layer by 0.3 (z +0.43, was −4.2): the crown (Ø8.5) now spans −3.8 to +4.7, about the movement's mid-height (−6.35 to +7.45), instead of hanging 2.1 mm under the back with the worm 1.1 mm proud of it. E's worm wheel rides on the first layer in a 0.67 mm pocket in the upper plate; the journals run in a channel in the upper plate's top; a **stem bridge** returns (1/8", milled from underneath: two feet whose underside channel holds the journals, a rail joining them, open where the worm rises through it, pan-head screws). The lower plate keeps a window under the worm, so you see through the movement there. Checked in the scratch sim: no clashes, all three plates and eight gear pieces resolved, stem and worm wheel exported, worm clear of its wheel over 45° of turn.

### 2026-11-23 (night) — Beta 2 · haute: the aligned train in plates and bridges

- **Adam:** "eloquent, not cheap is the key to haute design ... no part should be cheap. everything is intentional": a thicker main plate that comes up as high as it needs to, two or three top plate and bridge hybrids, seats cut in different plates so assembly is logical, curves that match a gear's radius, windows where a wheel turns below, "bridges with arms just because". Then: "i will buy the 3/8 delrin. lets see your interpretation of all this in plates and bridges."
- **Written as a third project** (`sim/projects/beta2-haute.json`, from `tools/beta2/haute.py` via `make_projects.py`; the aligned project is untouched). Same train, positions, discs and crown height; only the plates change, plus B's pinion 0.11 lower on A1's wheel (still its full face) to make room for a bridge under B's wheel.
- **Main plate, 3/8" black delrin, milled from the top** (back face z −3.66, top face 5.86 = the discs' underside): every wheel turns in its own recess 0.3 under it, so the floor steps down wheel by wheel; the discs sit over a 0.3 clearance; a well for each bridge at that bridge's own height; the worm window right through; the stem's channel. Bearings are seated on the recess floors (flange in a Ø7.3 seat, so it shows like a jewel). The hour arbor and the second intermediate, cantilevered under the discs where no bridge can reach, get a second unflanged bearing pressed into the same bore from the back. The minute arbor runs in a 9.5 mm plain delrin bushing (the worm is too close for a bearing); the crown arbor in a plain bushing plus its bridge.
- **Three bridges, 1/16" black delrin, each sunk in its own well:**
  - The **centre bridge** holds the first intermediate's top pivot on twin arms running straight down the centre line to two feet at the bottom edge; A1's rod runs up into it (`rules.rod.top`, new in the sim).
  - The **transfer bridge** sits between B's pinion and its wheel, with two arms out to the bottom-right corner.
  - The **crown bridge** is a frame round the worm, which rises through it. It holds both journals down 0.1 over them and carries the crown arbor's middle pivot. It runs right out to the plate's edge, closing the stem's channel. The stem's inner journal is 0.6 long here (it was 0.9), so the channel stops short of the minute arbor's bushing.
- **Two top plates, 1/16", flush with the discs:** the frame round the discs, split by a channel down the centre line whose edges are arcs concentric with both intermediate wheels (0.3 outside their tips). The channel opens round the centre bridge, so its arms, its screw heads and both intermediates' brass rods show. There are crescent windows over the crown arbor's wheel and the transfer wheel where they turn outside the minute disc. The hour side has no window: nothing turns there outside the disc.
- **Checked before writing:**
  - `haute.check()` checks every bridge and top plate against every gear, disc, rod, the worm and the stem at its height: 0.3 apart, 0.15 from its own arbor's wheels.
  - It also checks bridges against each other (1.6 apart at overlapping heights, room for the wall between their wells), every screw thread on solid at its seat, every pan head clear of everything, and every arbor held at two places.
  - All six flat parts were resolved by the real resolver, and every thread was confirmed on solid in the resolved main plate. The stem was exported (16.1 mm, valid).
  - The sim: no collisions, both discs true.
  - **Not yet:** a crystal height over the top plates' pan heads (they stand 1.3 proud), the press-fit sizes, anything cut.
- **Assembly order** (why each seat is where it is): main plate and bearings → stem, crown arbor with its worm wheel → crown bridge → crown arbor wheel pressed on → first intermediate, second intermediate → centre bridge → transfer arbor (pinion and rod) → transfer bridge → transfer wheel pressed on → hour and minute arbors → discs → top plates.


### 2026-11-24 — Beta 2 · layered: plates that host the train (Adam's first modification list)

- **Adam:** the main plate high on the hour side but much lower on the minute side, to seat a larger secondary main plate that takes the crown bridge's job, runs under the crown arbor into the NE corner and over the SE corner under the transfer arbor; the centre and transfer bridges become one plate on the top layer, from the south and east walls; another plate fills the NE corner's layers to level the top. "A major focus here is that all these sub plates have the reliefs cut into them to host and support the gears at their different layers": not rubbing, but close enough to steady a wobbling wheel. "Its low stakes, but should be an expensive approach."
- **A third Beta 2 project** (`sim/projects/beta2-layered.json` from `tools/beta2/layered.py`). Haute is untouched for comparison.
- **The constraint that moved the train:** B's wheel has to stay on the top layer (it meshes the minute pinion, which can't go down into the worm's height), and A1's top pivot has to sit above A1's pinion. So no plate cut from one face can hold both pivots at haute's heights. Instead, A1 drops 1.19 into the main plate, so its pinion tops out 0.2 under the transfer plate. The second intermediate (1.29) and the hour wheel (2.79, now 0.3 over A1's pinion) follow it down, and B's pinion rides 0.2 high on A1's wheel. Positions, teeth, discs and the movement's height (11.11) are unchanged; the sim agrees (no collisions, discs true).
- **The stack, all milled from the top except the NE plate:**
  - **Main plate**, 3/8": hour side up at 5.86 (as before); the minute side stepped down to 1.43 under the secondary plate; a recess 0.2 under every wheel; bearings seated on the recess floors (the deepest now ends 0.23 inside the back face).
  - **Secondary plate**, 1/8", 1.43..4.60: its underside holds the stem's journals down 0.1 over them (the crown bridge's job). It pivots the minute arbor (2.65 long, over the main plate's bushing), the transfer arbor and the crown arbor, has reliefs 0.2 under the transfer wheel, the crown arbor wheel and the minute pinion, wells for the plates above, the worm window, and its west edge on arcs round both intermediates.
  - **Transfer plate**, 3/16", 2.69..7.45, top flush with the discs: along the south and east walls, twin arms up the centre line to the first intermediate's pad (under the discs' edges, the rod's top showing), a round foot on the centre line. It pivots the transfer arbor in a 1.09 web under its wheel (a relief 0.2 under it), and stops short of the crown so the secondary plate shows in a bay round the stem.
  - **NE plate**, 3/16", milled from underneath so its top stays the factory face: fills the NE corner up to the discs' tops, with a ceiling 0.2 over the crown arbor wheel (with the secondary plate's floor 0.2 under it, the wheel is caught both ways) and a crescent window onto it.
  - **Top plate**, hour side: as before.
- **Generated, not drawn:** every plate's reliefs come from the train. A wheel inside a plate's height gets a pocket 0.3 round its tips and 0.2 under (or, milled from underneath, over) its face; where that leaves under 0.8 of plate it is cut through. Rods are cut through unless the plate pivots them. A plate resting on another sits in a well. Strips under 1 mm between a relief and a plate's edge come off the plate, so the edge follows the relief: one wall, not two a hair apart. That cleared the sim's first "walls drawn twice" (13.5 mm, the transfer wheel's relief 0.08 from the secondary plate's edge).
- **Checked:**
  - `layered.check()`: every wheel against every other (as the sim does). Every plate's solid at every height it changes inside each wheel's, disc's, rod's, the worm's and the stem's room. Plates resting in and beside each other. Every screw's path into the main plate. Every arbor held at two places or more, and the bearings inside the back face.
  - All five plates resolved by the real resolver (the secondary plate's top lost 21 mm² of walls under 0.6 stranded between reliefs under the minute disc, lowered to the next floor).
  - Every screw checked against the resolved plates: counterbored cheese heads on the transfer and secondary plates, pan heads on the NE and hour-side plates' factory faces. The transfer and NE plates' screws pass through the secondary plate into the main plate, clamping both.
  - The sim: no collisions, no wall drawn twice. The stem exported.
- **Honest limits:** the NE plate has two screws, both at its NW end. East of the crown arbor wheel there is no room for a head clear of that wheel and the minute disc, so its east end rests in its well. 3/16" delrin is new stock (or 1/4" faced down 1.59).

### 2026-11-24 (later) — Beta 2 · layered, second pass: 19 markup notes and 2 sketches, built

- **How we worked:** Adam left 15 notes; Claude answered each on its pin (one, P4, had to be a question). He answered by sketching and noting again (K55, K56, P16–P18), and Claude drew his crude lines back exact into the sim, beside his (K57, K58). Then P19: "these sketches don't take that merge into consideration... you'll need to perform some geometry surgery". Claude drew the anchor merge as one outline and one step (K59, K60). He said "Build it". The loop was notes, then sketches, then exact sketches back, then one merge, then the build.
- **The cradle (P1–P3):** the secondary plate (1/8", 1.43..4.60) is no longer cut down for the plates above. It stays whole up to one floor 0.2 under each top-layer wheel (the transfer wheel and the crown arbor wheel at 3.78, the minute pinion at 4.08). It pivots the transfer arbor (2.35 long, under its wheel), the crown arbor and the minute arbor. The transfer and NE plates sit on it in 0.325 wells, so both are now **1/8"** (4.28..7.45, tops flush with the discs); no 3/16" stock is needed.
- **New rule, checked (P3):** under every wheel's whole sweep, one floor from one plate at one height. Allowed under it: its own arbor's bore and seat, the wheels it meshes, and any wheel or the worm turning below it. Result: no breaks.
- **The anchor (P4, P14–P19):**
  - The twin arms stay as the first intermediate's only top support (Adam's P16–P18 answered P4). They are lowered flat to the pad's surface (5.56) from the foot's arch, and run straight from A1's pad, rounded into it r 1.5.
  - The outline is one wall, top to bottom. On the left, the arm's edge rounds r 1.5 into the round foot (r 2.8 about the anchor screw) and back out. On the right is Adam's K56: r 1.5, then straight, then tangent into the transfer wheel's opening at -144°.
  - The step is the foot's top arc plus a shoulder (r 1.046) each side, tangent to the arm's outer edge exactly where the outline starts its round. Full height thins to nothing there (a taper, kept), with no shelf.
- **The top plate (P5, P10–P13):** the hour side's top plate is the main plate's top face, rounded, meeting the transfer and NE plates on a 0.05 joint. It now runs along the north edge to the NE plate.
- **The ledge rule (P6–P13):** every well is now 0.05 bigger than its plate (it was 0.3), so the step under a plate matches its edge. Slivers are no longer cut out of a plate's outline (that made P8 and P9's notches). Instead, a strip under 1 mm wide that shows from above is lowered once to the highest surface actually beside it, if it lies beside an upper plate's edge or is a near copy of a wall. Never lowered: a wheel's floor, a taper where two walls cross at an angle, or the transfer plate's shoulders.
- **Checked:**
  - `layered.check()` covers every plate at every height against every wheel, disc, rod, the worm and the stem; plates resting in and beside each other; screws; supports; and the no-breaks rule.
  - All five plates were resolved, and every screw was checked against the resolved plates.
  - The sim: no collisions, discs true, no wall drawn twice.
- **The sim's doubled-wall check** had a blind spot: a long straight edge that a shorter edge above or below shares exactly read as "two walls crossing" (12 mm on the secondary plate's east edge, round the crown bay). Walls that coincide exactly (within 2 µm) for 1 mm or more now count as one wall carrying on. Copies and crossings 0.006–0.3 apart are still flagged. The same fix moved about 40 mm of the main plate's "tapers" to what they were: walls carrying straight on.
- **Honest limits:**
  - The NE plate is still screwed only at its NW end.
  - The transfer plate's strip along the south wall under the transfer wheel's opening is 1.2 wide at its narrowest.

### 2026-11-24 (evening) — Beta 2 · layered: notes P20–P26, sketch K266, holes reviewed

- **P20, P21 ("bump"):** the step's shoulders reversed its curve. Adam's K266 redrew the step as one arch. Made exact (K267, 0.04 mm from his dots): the foot's own r 2.8 circle from where the outline's left round joins it, over the top to 78°, then a sweep r 6.6 tangent to the foot's circle and to the transfer wheel's opening. Above it, the arms and the corner by the opening sit at the pad's surface; the corner thins to nothing at the opening.
- **P22, P23, P10 (ledge, dented wall):** the hour-side top plate had its corners rounded r 0.6, which left the main plate's corner showing; the ledge rule then lowered it in pieces. Those corners are 98°, so the top plate is now exactly the main plate's top face (no rounding). Its edges are the main plate's walls, and the walls run straight down. It meets the transfer and NE plates on 0.05 joints, right to the step (2.65).
- **P24 (shelf by the transfer plate):** the ledge rule now looks only at floors you can see from above when it lowers a strip, so a strip beside an upper plate comes down to the visible floor beside it, not to the hidden well floor. It also never touches the floor ring under a disc's edge (as it never touches a wheel's floor). In the main plate it now lowers nothing at all.
- **P25, P26:** the transfer plate has two screws: the anchor foot (0, -13.4) and the SE corner (20, -10.5).
- **Holes, reviewed:** every hole was checked as through, blind, or threaded into the plate below. The exporter does blind holes (DRILL_<Ø>_DEPTH_<mm> layers, cut in the solid). The transfer and NE plates could thread into the secondary plate (2.85 mm of it under each screw), but then the secondary plate needs screws of its own: there's room to hide one counterbored head under the plates above, none under the NE plate, and the thread would drop from 5 mm in the main plate to about 2 mm in 1/8" delrin. Adam hand-taps with a taper tap (about 3 mm of lead on M2), so stopping a blind hole short is impractical. **Every tapped hole stays through**, and the transfer and NE plates' screws keep passing through the secondary plate into the main plate, clamping both.
- **Checked:** layered.check (no problems, no breaks); all five plates resolved; every screw on the resolved plates; no resolved plate inside any wheel's sweep; the sim: no collisions, no wall drawn twice.

### 2026-11-24 (night) — Beta 2 · layered: production review, P27, the A2 arm, the fit coupon

Adam called Beta 2 · layered good and asked for a fine-tooth review before cutting it on the Air. What the review found, and what was built on his "go":
- **A2's bearing ran into A1's wheel (missed by the check).** A2 sits 9.9 from A1 and A1's teeth reach 7.02, leaving 2.88 to A2's axis; a 6 mm bearing needs 3.0. The flange sat 0.075 below A1's top face, the body 0.12 inside its teeth, and A2's two bearings overlapped each other by 0.3. `layered.check()` never treated bearings as solid; it does now (flange, body, back bearing against every wheel, with GAP and AX).
- **P27 (Adam): A2's bearing drops to A1's floor** (seat to -1.54, 0.23 above the back face), the way A1 and B sit; A1's wheel passes 0.25 over the flange. One bearing only, so A2 needed a top pivot.
- **The arm, and Adam's drop.** A top-plate arm at disc height didn't fit: A2 has only 1.9 of room to either disc opening. Adam saw the gap between A2's wheel and A1's wheel: **A2 dropped 0.475** (wheel 0.81..2.01, 0.3 over A1's wheel; pinion to 3.99, on 1.2 of the hour wheel's 1.59 face). The hour side's **top plate is now 1/8"** like the transfer and NE plates, seated at 4.28 in a well in the main plate. Its twin arms come down from the north edge to A2's pad, lowered to 5.56 under the discs: the mirror of the transfer plate's arms to A1, a full Ø3.08 pivot 0.29 over the pinion. The top plate also carries the hour disc's floor ring (lowered), so its well cuts no groove beside the disc and its inner edge is one wall with the main plate's under it. Its screws are cheese heads in counterbores (M2x6). The main plate's top 1/16" is now machined away everywhere (5/16" stock would do).
- **The minute arbor could lift out** (plain bushings, nothing over its disc): its rod runs 1.69 through the back face into a 1/16" delrin collar (D7, Ø5) pressed on 0.1 under it. The sim takes `rules.rod.bottom` per arbor.
- **Cutter reach** (depth-aware, with the 1/8" shank): everything clears with Adam's Ø0.5 / Ø1 / Ø2 flats except the worm window's square corners 9.5 deep. The main plate's window is now one wall with r 1.05 corners, its sides 0.45 out from the worm's room (ends unchanged; the secondary plate's window over it stays the worm's room). The tapped holes are 5.1–9.5 deep, past the 0.5 mm cutter's 5 mm flute: mill them as pilots, drill through Ø1.6 by hand, then tap.
- **A 0.38 fin** between the hour bearing's seat and A1's pocket comes down to the seat (fins under 0.6 beside a seat). The no-breaks rule now reads a gap under 0.6 between two openings it allows as one opening.
- **Fits:** wells are 0.10 a side (were 0.05: tighter than the Air holds; the arbors through the pivots locate the plates). **Backlash 0.05 per mesh** (`rules.backlash`): every centre distance was exact with no thinning; the sim and `gears.py` now take `thin` off each tooth at the pitch circle (half the backlash per gear).
- **The fit coupon** (`sim/projects/beta2-fits.json`, `tools/beta2/fits.py`): one 1/8" plate to cut before the main plate. Bearing bores 5.94–6.02, rod pressed 2.90–2.99 and turning 3.04–3.12, M2 taps 1.5–1.7 and clearances 2.2–2.4, three wells with 1/16" plugs at 0.05/0.10/0.15 a side, and the minute pinion and transfer wheel with three holes for the wheel (exact, then about 0.05 and 0.10 of backlash). Read from the notch, smallest first.
- **The resolver dropped small whole parts:** islands under TOWER_A (40 mm²) come down, and the collar (20 mm²) was all island. A part under twice TOWER_A now isn't an island of itself.
- **Checked:** layered.check (no problems, no breaks, bearings clear); cutter reach and walls per plate; all six plates resolved; every screw on the resolved plates; the sim: no collisions or interference. The tiny split-wall marks left (window ends, outline joints) appear on a fresh resolve of the approved version too.

### 2026-11-24 (late) — Beta 2 · layered: disc bridges, discs as hands (K268, K269, P28, P29)

Adam didn't like the minute collar. He sketched two bridges (K268 from the transfer plate, K269 from the top plate) to the minute and hour arbors, with the discs mounted on the arbors above the movement, "more traditional: the discs are the hands, the arbor posts the pinions". Then he asked how to save the height: "2 mm is a mountain in a watch". Built:
- **Two mirrored 1/16" bridges set flush into the transfer plate and the top plate** (5.86..7.45), so they add no height. Each has a round boss (r 2.6, as A1's and A2's pads) about its arbor's top pivot (plain delrin, no bearing), a round anchor (r 2.8) about its screw 12 out on the line Adam drew (45° below the centre line, outward), and concave flanks tangent to both, 3.0 at the waist. A bearing would have needed a 1/8" bridge standing 1.6 above the plates: plain pivots are what keep them flush.
- **The minute pinion drops 0.3** (3.98..5.56), level with the transfer and crown wheels, and turns 0.3 under its bridge. So the bridge keeps the minute arbor from lifting, and **the collar is gone**. It still clears the worm by 0.3.
- **The discs ride 0.3 above the plates and bridges** on their arbors' posts (7.75..9.34, still 1/16": Adam found 1 mm too flimsy). The movement itself is unchanged (11.1 from the back face to the top of the plates); the hands add 1.89, for 13.0 to the top of the discs.
- **Screws:** the bridges take M2 wafer heads (Ø4, under 0.8 tall) in Ø4.4 x 0.9 counterbores. The minute bridge's anchor screw also clamps the transfer plate and the secondary plate (M2x10), so the transfer plate's SE screw went; the hour bridge's goes through the top plate (M2x6).
- The worm's window now counts as the worm's own opening in the no-breaks rule (its sides are 0.45 out from the worm's room, under the crown arbor's worm wheel).
- **Later (Adam):** turn a shoulder on the arbors on the 4th axis and epoxy the press fit, so each disc has a shelf to sit on.
- **Checked:** layered.check (no problems, no breaks); cutter reach and walls per plate; all seven plates resolved; every screw on the resolved plates, including the bridges'; the sim: no collisions or interference.
### 2026-11-25 — H-88 "Spectrum": a case for Beta 2, first trace

Adam's next journey: the 1988 AMC Hemistitch H-88 "Spectrum" (his Meshy model and product render) as a case for Beta 2 · layered, machinable on the Air. His stack (sketch): faceplate/body, calibre, lug plate, back plate. "No machine I have can do the 5-axis procedure to produce lugs like this", so the lugs live on a flat lug plate under the movement, a two-view part for the 4th axis. A slit at 3 lets the movement, stem and crown drop in from the back. The crystal is one piece of 1 mm acrylic in the movement's shape, stepped so its edge sits under the faceplate's lip (saves a smidge of z), and a dial (retention) plate gives the raised discs room under it. Front and back screws suit the 1988 look.
- **The Meshy file:** five pieces (case middle, a dial block with twin subdials, a caseback with four screws, two crowns), 554k triangles, no units. At 64 mm per unit its dials match Beta 2's discs; the case is then 57 x 54, 70 lug to lug, and Beta 2 nearly drops in (its cavity 2 mm short, its mid-height opening hiding the discs' edges). Used as the look, not the part.
- **First trace (`tools/h88/case.py`, project `h88-case`):** a 54 x 48 octagon (wider than tall, as the render; chamfers 9, so 3.6 of wall at the movement's corners, 4.05 at the sides, 7.6 at the vented shoulders). Stack from the wrist: lug plate (1/16" frame under the walls, the four lugs, a rabbet) 5.25..3.66 below; back plate (1/32" acrylic, a display back) in the rabbet; Beta 2; dial plate (3/32", the discs turning in Ø19.6 apertures, 0.49 under the crystal, reliefs over the NE plate's pan heads); crystal (1 mm, its edge 0.4 under a 1.1 lip); the faceplate's front flush with the crystal. **16.08 mm** from the lug plate's back to the crystal.
- **Why the only shoulder is the lip:** everything inserted from the back has to pass the cavity, so crystal, dial plate and back plate share the movement's outline (0.1 inside the cavity), and the stack is lip, crystal, dial plate, movement, back plate, lug plate, clamped by four back screws threading up into the body. Four front screws thread down into the same through-tapped holes (AXIS's two-direction screws) and will hold the badges.
- **Crown:** Beta 2's crown (Ø8.5) starts 1.8 outside the movement, so it sits in a well in the 3 o'clock wall, open to the back (1.5 of wall between it and the cavity); the stem's neck passes a 2.2 slit open to the back. The crown drops 0.16 below the movement's back face, so the lug plate has a relief there.
- **Lugs up (Adam's Freeform sketch, same day):** "i pictured the lugs going up, not drooping... an etched space in the side of the main case the lugs could slide into". Each lug rises 6.5 from the lug plate into a slot cut up into the body from its back, open to the 12 or 6 face and keyed there, so the strap's pull goes into the body ("they're what really support the watch"). Outside, it drops 45° onto a Ø5 eye whose bottom is flush with the lug plate's back (spring bar Ø1.2, 0.9 above the movement's back face). Lug to lug 58.4. The four screws moved to the octagon's chamfer corners (±19, ±19), clear of the slots. The lug plate is still one two-view part (plan outline x side profile, 4th axis); the sim shows its frame (D12) and the four lugs as side-profile parts (D14-D17).
- **The viewing area (Adam: "you really oversimplified it... that's a design feature that really makes this 1980s"):** measured off the render with its discs 20.8 apart, as Beta 2's: an octagon 43.4 x 24.2 with 45° chamfers (5.8 on the leg), the AMC and HEMISTITCH plaques biting 1.1 into its top and bottom edges across their 25 mm faces with 45° ends, and a red line (0.7 wide, 0.4 inside the window, engraved 0.3 into the dial plate and filled) running round under the plaques, plus the two dial feet between the discs. The crystal's raised centre follows the same outline. Then deeper (Adam: the tabs "are a design element... may even touch the top-down edges of the discs, that's part of the look"): each plaque's face comes down to 9.5 from the centre line, tangent to both discs' tops, and its 45° ends meet the window's top edge 1.5 short of the octagon's chamfer. Checked as an overlay on the render (exports/h88-window-v1.png). Found and fixed in the same pass: ring-shaped pockets (the crystal's step, the red line) had been cut solid, since a pocket's sketch is one outline; they're now cut as two halves. The vents were twice their width.
- **The outline and screws (Adam: "compare the exterior profile including its chamfers as well as the screw location"):** measured off the render the same way: an octagon 54.5 x 49.2 with 45° chamfers 12.8 on the leg (mine had 9). At those chamfers Beta 2's rounded corners left 1.5 mm of wall, so **Beta 2's own corners are now chamfered 4.5 (rounded r 1.5)**, echoing the case and window; the corner walls are 3.05. Beta 2 rechecked: no problems, every plate resolved, every screw on the resolved plates, no collisions; only one top-plate screw moved (1.4 inward). The render's eight front screws: four on the side rails exactly where it has them (M1.6, low heads, through-tapped, with four back screws coming up into the same holes to clamp the lug plate), and four at the plaques' ends over the lugs (M2), 1.8 further out than the render to keep 1.55 of wall to Beta 2's taller cavity, threading down into the lug risers so they clamp the lugs into the body. The lugs moved out to the octagon's corners as in the render (14..17.5, a 28 mm strap); lug to lug 59.6. Overlay: exports/h88-outline-v2.png.
- **STEP package for Hudson (2026-11-25):** `exports/H-88_Beta2_STEP_package_2026-11-25.zip` (git-ignored): the fit coupon (cut first), Beta 2's seven plates and bridges, eight gear parts, crown/stem/worm and disc blanks (through the sim's exporter: STEP, STL, DXF), the five case parts (`tools/h88/export_case.py`: the body cut from both faces and the two-view lug plate built straight from the case geometry, STEP and STL), drawings and a README (fits to find, stock, cutters, hardware, assembly). All 29 STEP files read back valid; no case part overlaps a movement part (solid intersections). Fixed on the way: under each lug's riser the frame stopped at the octagon's chamfer, so the lug now runs down to the lug plate's back all along.
- **Front relief at half the model's depth, window-shaped crystal (2026-11-25):** Adam: "plaques are flush. chamfers descend from there... keep the chamfers close to the model", then a crystal "cut to just inside the front plate's outline of the viewing area... a little ledge on the interior perimeter... 1mm", and he picked half depth (+2 mm). Measured from the Meshy model's height map in sections across every feature, then halved:
  - **Levels.** The flush top is the shoulders with their vents (1.0 deep), the plaques, the plaque screws' bosses, the side screws' pads, the side ribs and a band round the window. Its inner edges (the ring's outer wall, the plaques' faces and ends) have a 0.5 × 45° chamfer, as the model's softened edges.
  - **Ring and rails.** The ring round the window (1.6 wide; none at the plaques, whose faces drop straight to the crystal) and the side rails sit 2.0 lower, flush with the crystal. Each rail has a 0.4 groove along its rib's outer foot.
  - **Corner facets.** The octagon's corners are facets falling from the band to the outer edge, 0 to 1.25 in two slopes (the model's 27° then 10°, scaled to the render's tighter corners). Each has a 1.1 slot along its inner side, down at the ring's level, and wraps round the side screw's flush pad. These are 3D surfaces: a ball-end finishing pass in CAM.
  - **Bevels.** The window's edge at the ring has a 0.3 × 45° bevel, and the outer rim a 0.5 break.
  - **Stack.**
    - The crystal is the window + 1.0, 1 mm acrylic, stepped, glued from the back up against a 0.6 ledge in its own pocket (the window + 1.1). Its centre is flush with the ring, 0.3 over the discs.
    - The dial plate drops to 1/16", clamped between the plates and the cavity's ceiling, with openings for the NE plate's pan heads (relieved into the faceplate).
    - The plaque screws become M2×14 (5.5 tapped into the risers).
    - The body is now 16.30 (3/4" stock); 17.89 from the lug plate's back to the flush top (was 16.08).
  - **Not matched, on purpose.** The model's crystal sits 1.8 under its ring behind a steep bevel; here the crystal is at the ring (that's the "half depth"). The plaques reach the discs (Adam's earlier call). The outline and screws follow the render, so the corners are tighter than the model's and each facet starts clear of the plaque screw's boss.
  - **Export.** The STEP gets the true slopes and chamfers: ruled lofts, vertex for vertex, because drafted extrudes of many-sided outlines meshed with cracks. A batch boolean that splits a solid now falls back to one cut at a time. All case STEPs read back valid, one solid each, and their STLs are closed. The sim draws the facets flat at their mean depth and every wall straight. Images: `exports/h88-half-depth-v1.png`.
- **Chamfers: the sim learns them; the H-88 front rebuilt with them (2026-11-25).** Adam, on the first half-depth pass: "chamfers? whats on the screen is ledges... so we need to teach the sim chamfers? lets do that... evaluate where we can chamfer as again this model requires it. we can build geometry to the most reasonable chamferable areas."
  - **The sim.** A cut can have a 45° chamfer on its rim (`cut.chamfer`, its width = its depth; the cut card's Chamfer field), and a part on its outer edge (`d.chamfer = {face, size}`; Edge chamfer in the part's panel). This is what a 90° chamfer mill or V-bit cuts following the edge.
    - The opening grows by the chamfer at the top, and the wall slopes in to the drawn outline that far down. It starts where the cut meets material: the face, or the floor of a cut it sits in.
    - Corners are mitred, as V-carving leaves them.
    - It's drawn as true sloped faces, not steps. The chamfer's band comes out of the slabs it spans, and a skin of flat faces (one per edge) covers it.
    - The skin is clipped to the part and to other cuts. Where two chamfers overlap the deeper one wins, so ridges and valleys come out right. Where a chamfer runs out through the outline or into a deeper cut, a wall strip closes it, split wherever the edge crosses another chamfer's band.
    - Countersinks are now drawn the same way, as true cones (they were four steps).
    - The Checks list a cut shallower than a chamfer whose band it lies in.
    - Exports: `tools/plates/chamfer.py` (the same mitred loop) cuts chamfers into the STEP as ruled lofts. `export_step.py` writes them to the DXF on `CHAMFER45_<width>_<face>[_ON_<floor>]` layers. A test coupon with chamfered wells, bearing seats and edge exported valid.
  - **Where the H-88 front can take chamfers** (a 90° chamfer mill on the Air):
    - **Window:** the full 2.0 drop from the flush top to the crystal, 45° all round, plaques included. It needs a ¼" or 6 mm 90° chamfer mill (the Air's optional collets); a ⅛" one reaches about 1.4. The flat ring goes: the chamfer is the bezel. The window is drawn sharp, so the chamfer's corners are crisp mitres; the end mill's radius in its 135° corners is 0.02 off.
    - **Side rails:** 1.0 on their rib side and ends, straight below that. Their ends come in to ±5.8 so the end chamfers stop 0.6 short of the side screws' heads. The rib stays flush, 1.0 wide, at 23.7–24.7. The groove at the rib's foot is dropped: it can't sit in a chamfer's foot.
    - **Corner facets:** now 2.5D. A floor 1.0 down along each octagon chamfer edge is chamfered 1.0 all round, so no wall is vertical. The slot sits in the floor at the crystal's level, its rim chamfered 0.3. The flush band to the window's chamfer is 1.81, and the facet's top edge clears the screw heads by 0.59 and 0.64. These replace the 3D sloped facets, which needed a ball-end pass.
    - **Small chamfers:** vents 0.2 (webs 0.5 at the top), counterbores 0.2, outer rim 0.5.
  - **Export.** `tools/h88/export_case.py` now builds the faceplate, crystal, dial and back plate from the sim's own cut lists, so the STEP is what the sim draws. The lug plate is still built from the case geometry. All parts read back valid, one solid each, and their STLs are closed.
  - **Images.** `exports/h88-chamfers-v1.png` (the render beside the model's corner) and `exports/h88-chamfers-sections-v1.png`. In the y = 0 section, the model's slope from the ring up to the rib now matches the window chamfer.
- **H-88 exterior: heavy chamfers (2026-11-25).** Adam showed it in the sim by pulling the faceplate's top outline in and bending its joining edges on the 6 o'clock face and the 4:30 corner (his edit is kept in `exports/h88-adam-chamfer-demo-2026-11-25.json`): "exterior chamfers that stop this from being a brick and start making it architecturally interesting and more watch like... i know these are heavy chamfer but this is what the design calls for... i tell you what looks good, you decide how to make it fit and makeable... lets go big." His edit measured about 48°: 6.3 in at 6 o'clock from about mid-height, 4.9 at the corner, the 3 o'clock face left straight.
  - **The exterior.** The walls stand straight from the back, then fall in on one 45° chamfer per face to a smaller top deck. Widths: 6.0 at 12 and 6 (from z 6.64), 4.8 at the corners (from z 7.84), a 0.5 break at 3 and 9. The body's octagon is sharp now, so the faces meet in crisp ridges.
    - **Cutting it.** Each face is a straight pass of a ½" 90° chamfer mill (¼" collet), run past its ends, so its neighbours meet in true ridges. No 3D surfacing.
    - **The limits.** The corner width keeps a 1.0 flat between the exterior chamfer and the window's bezel. The walls at the top of the cavity stay 5.8 at 12/6, 1.85 at the corners and 4.3 at 3/9. At 3 and 9 the window's bezel, the rib, the rail and the crown leave no room for more.
  - **What moved.**
    - The eight front screw seats fell on the chamfers, so all eight screws come from the back. The four plaque screws (M2×12, now at x ±16, y ±19.6) come up through the lug risers, drilled Ø2.3 and counterbored, into the body above the slots; the lugs grew to 4.0 thick so the risers keep 0.85 walls. The four side screws (M1.6) go into blind tapped holes.
    - The vents went onto the deck behind the plaques: three rows, 0.8 wide, ±9.
    - The rails shortened to ±4.0, inside the sides' flat.
    - The corner facets went: the big corner chamfers replace them.
    - The front now carries no screw heads.
  - **The sim.** A part's edge chamfer takes an angle and widths by side (`d.chamfer = {face, size, angle, widths: [[facing°, width]...]}`). Each face's skin is a strip along its edge, run past its ends and trimmed where a neighbour lies deeper, so faces of different widths meet in true ridges. Wall strips run down to the deepest band. Two side fixes:
    - A long wall edge is now drawn only where it changes; it used to draw the crown well's height across the whole 3 o'clock wall.
    - The plate exporter takes the angle, and widths by side as wedges on straight-sided outlines. On curved outlines it says it left the per-side chamfer out of the STEP; hundreds of near-coplanar wedges took minutes.
  - **Checks.** All case STEPs read back valid, one solid each, with closed STLs, and no two case parts overlap. Images: `exports/h88-exterior-v1.png`, with renders, the deck against Adam's outline in plan, and the profiles.
- **H-88 in three parts, the lugs on the case middle (2026-11-25).** Adam reshaped the 9 o'clock bottom and the lug plate's edge into a back bevel and pinned three notes (his edit is kept in `exports/h88-adam-back-bevel-demo-2026-11-25.json`): "i wanna move the lugs up to be more central... the lug holes will sit at the lower 1/3 line", their tops "where this edge meets the ledge... or maybe a few mm below it", and "im actually curious if we should break the main case into two parts... the work holding will be easier... could the lug and back plate now be married?". He asked for it to be confirmed on the Air's 4th axis first: the module swings Ø92 × 200, and Makera's Fusion profiles and post index the A axis between setups, so the lugs are an indexed step. Then "Build it".
  - **Faceplate** (D9), from the split at z 5.0 to the deck: 7.64 thick from 5/16". The front, the top chamfers, the window and crystal, and the top of the cavity, with the screws' tapped holes and two dowel holes underneath. It's flipped once, gripped by its straight 3/9 walls.
  - **Case middle** (D12), z −3.66 to 5.0: 8.66 thick from 3/8".
    - It's a ring round Beta 2 with the crown's well through its 3 o'clock wall and the stem's slit open to the back.
    - The back bevel is 67.5° from the face (a 45° V-bit along each face): 2.8 in at the case's back at 12/6 and 3/9, 1.2 at the corners. The ring walls keep 6.06 / 2.51 / 2.16 at its bottom.
    - Everything is cut flat from its back in one setup.
    - **The four lugs** (D14–D17, one piece with the ring) sit flat on top at the split, 1.64 under the top chamfer's foot. They drop 45° onto the eye, with the spring bars at z 0.71, exactly a third of the height; lug to lug stays 59.6. The strap is 22 mm (Adam: "that needs to be a normal number like 20-22mm. they currently look wide af"): the render's lugs sat out at the octagon's corners, 28 apart, so they moved in to x ±11–15, under the 12 and 6 faces. Their side profiles and the spring bar holes (Ø1.2, drilled through from the outer faces) are cut on the 4th axis: indexed to ±90°, the 12–6 line along the rotary axis, the ring screwed to a fixture through its own screw holes.
  - **Back plate** (D13): one 1/16" plate, delrin or clear acrylic as a display back. Its edge carries the bevel on, and it has a 0.4 relief under the crown, which dips 0.16 below the movement's back face.
  - **Fastening.** Six M2×14 wafer-head screws come up through the back plate (counterbored, 0.6 inside its edge) and the ring (1.45 clear of the cavity) into the faceplate, tapped 5 deep and 2.24 under the deck. Two Ø1.5 dowels line the faceplate up on the ring, clear of the crown's well.
  - **Gone.** The lug plate, the lug slots and the old side and plaque screws.
  - **Checks.** All case STEPs read back valid, one solid each, with closed STLs. No two case parts overlap, and the crown clears them all. The sim draws it with no chamfer warnings or split walls. The exporter fuses the lugs onto the ring after its bevel (so the bevel can't cut them), then drills their spring bar holes. Images: `exports/h88-three-part-v1.png` (whole, low, exploded, from below).
- **Trace: marking areas on any surface (2026-11-25).** Adam: "im trying to sketch on the model but something about our sketch tool doesnt let me sketch on surfaces.... so i mouse clicked in the corners i was trying to define". The sim kept none of those clicks (a plain click only selects), so it now has a Trace tool (T, or the Trace button under Markup).
  - **Tracing.** Each click on a part adds a corner where it lands and records which way that surface faces, so sloped chamfer faces work. A drag still orbits. The outline closes on its first corner, a double-click or Enter; Backspace takes the last corner back and Esc drops it.
  - **The mark.** A closed trace becomes a mark like a pin: a note (kept even when left empty, since the corners are the point), its state, and its place in the first part's frame, so it moves with the part. It's drawn as a band with dots at the corners whenever Markup or Trace is on, and listed as "trace, N corners".
  - **For Claude.** The Report for Claude and the part records list every corner in mm, in the movement's frame, with the surface's facing at each.
  - **Next.** A recess cut into a sloped face (walls and floor square to it), to turn traced areas into the vent grooves Adam wants on the chamfers. His one surviving outline sat where the render's vents were, on the 6 o'clock chamfer. (Built as straight-down pockets instead: see Chamfer panels.)
- **Side chamfers; Claude's lines on a mark (2026-11-26).** Adam traced it on the 3 o'clock wall (P5–P7): "lowering the pocket above the crown down several mm and then running a chamfer along the sidewall down to the new pockets height... feel free to take some freedom to make it look good", and asked to see my reading in the sim first.
  - **Claude's lines on a mark.** A mark can carry Claude's reading as 3D lines (`Markup.draw(id, lines)`, in mm in the movement's frame, kept in the mark's part frame). They're drawn as a dashed cyan wireframe, seen through the part, whenever Markup or Trace is on, and the note says they're there. The dashes set them apart from the marks' solid bands, not colour alone. My reading of P5 went on as 24 lines (both sides) before anything was cut.
  - **Edge chamfers with an angle per side** (`d.chamfer.angles`, [facing, degrees] pairs read between like the widths), in the sim and the exporter's wedges.
  - **Cut chamfers with a width per wall** (`cut.chamferWidths`, [the way the wall looks into the opening, width] pairs; the full chamfer or none), in the sim and the exporter's lofts. A wall with none stays straight.
  - **The H-88's 3 and 9 o'clock faces** fall in at 62.0° from the deck at x ±24.7 (the rib's outer edge) to z 7.84, the corner chamfers' foot height. Their ridges with the corners meet the deck at y ±7.56 and land on the octagon's corners, and one foot line runs round the corners and sides. At 45° that depth would take the window's bezel.
  - **The notch over the crown** (floor z 7.0, a straight back wall, 45° ends from the foot line) was built, then dropped. Adam: "the angled ledge cut out thing doesnt seem to go with the other rounded cut outs"; my view was the same: sharp mitred ends and a square back wall in a case whose cut-ins are straight down with rounded corners, three angles crowded into the one 62° face. Then: "drop and clean". The side faces run clean from corner to corner, and the side rails are gone. The cut-chamfer-by-wall tool stays in the sim.
  - **The corner panels** trimmed back a little at their 3/9 ends (to x ±25.03) along the new ridges.
  - All case STEPs valid, one solid each. Images: `exports/h88-side-chamfer-v1.png` (with the notch), `exports/h88-side-chamfer-v2.png` (clean).
- **Crown proud, a flat crystal held by the dial plate, back screws flush (2026-11-26).** Adam: "1-4 is good".
  - **The crown** stands 0.4 proud of the 3 o'clock wall. The stem is 2.9 longer in the H-88's copy of it; Beta 2's own projects keep theirs, since how far the crown sits out belongs to the case wall. Its neck is Ø2.4 from just outside the plates (which still hold the Ø1.8 journal) out to the crown, so the longer reach is stiffer and easier to turn. The crown's well through the case middle and its dip in the back plate are gone; the stem passes the wall in a slit open to the back (0.2 clear) and the movement drops in with it as before. The crown's bottom sits 1.4 above the case back. The stem is now 19.0 long, cut from 3/8" rod on the 4th axis.
  - **The crystal is flat 1 mm acrylic** (the stepped one's 0.4 edge was fragile). It drops in from the back against a 0.6 lip at the window. The window's chamfer is 1.4 now, then the lip straight down to the glass, so the drop from the deck to the glass stays 2.0 and the case height is unchanged.
  - **No glue, no dial screws.** The dial plate (3/32" faced to 2.19) carries a perimeter ridge 0.8 wide and 0.6 tall, from the window + 0.15 to + 0.95, hidden under the lip. It presses the crystal up from behind, the movement backs the dial plate, and the case screws clamp the stack. The faceplate's dial pocket ceiling stands 0.1 clear of the dial plate, so the ridge does the pressing. The red line stops either side of the ridge, under the plaques.
  - **The case screws' heads** are ultra-thin wafer heads (Ø3.5 × 0.6 or less), sunk flush in Ø3.8 × 0.7 seats in the back plate.
  - **Checks:** all case STEPs valid, one solid each; no two case parts overlap; the ridge meets the crystal's underside exactly; the stem clears the case middle by 0.2. Image: `exports/h88-crown-crystal-v1.png`.
- **Word discs (2026-11-26).** From the AXIS renders (`~/BSPK/axis-v1/reference/1776741992021.png`, `1776739692705.png`; the AXIS docs only say "word discs" and leave the layout open). Adam: "no frame or tick marks for this one. but yes radial words, not stacked. accept the v bits 1.1mm result. mod the sim as needed."
  - **The H-88's discs:** the hours written out on the left disc (TWELVE, ONE … ELEVEN) and the minutes in fives on the right (O'CLOCK, FIVE … FIFTY-FIVE). Each word runs along its radius, set against the rim, reading left to right, so none is upside down. They're read where the discs face each other, across the middle of the window, as one phrase: "TWELVE O'CLOCK", "TWELVE FORTY-FIVE". Letters are 1.1 tall, V-carved and filled; the longest minute words are narrowed to fit the 6.3 between the hub and the rim. No ticks, no index, no frame.
  - **The sim:** a disc's `h.words = { r0, r1, cap }` draws its labels as radial words in a condensed bold face, narrowing any word longer than the span (never shrinking it); `h.pointer: false` keeps the reading point without drawing the pointer.
  - **Type (2026-11-26):** Adam asked for more room between letters. The span is the limit: at 1.1 the widest word (TWENTY-FIVE) barely fit in DIN Condensed. Four settings were drawn on the real discs (`exports/h88-disc-type-options-v1.jpg`) and Adam picked C: Avenir Next Condensed demi, spaced 0.06 em, the words running from 2.0 off the centre to 0.4 off the rim. Only the long minute words narrow to fit (TWENTY-FIVE 83%, THIRTY-FIVE 91%, FORTY-FIVE 96%). The sim measures each face's cap height, so any font comes out 1.1 tall; `h.words` takes `font`, `weight` and `spacing`.
  - **Orbitron (2026-11-26):** Adam wanted an 80s face; from a sampler of twelve free ones set on the discs (claude.ai artifact "H-88 Disc Type") he liked Michroma and Orbitron, and left the call to me. Orbitron is the narrower of the two: Michroma squeezes even TWELVE (79%) and O'CLOCK (78%). The discs, BSPK and HEMISTICH '88 are all in Orbitron (500 on the discs, 700 for BSPK). Its words are long enough that most reach the hub, so they start 2.6 off the centre, where neighbours' inner ends keep 0.25 apart. Words longer than the span narrow to fit (TWENTY-FIVE about 51%, THIRTY-FIVE 58%, FORTY-FIVE 59%, FIFTY-FIVE 66%, TWELVE 85%). The sim loads Orbitron and Michroma from Google Fonts and redraws the discs and engravings once they arrive; engraving text takes `maxw` to narrow to a width.
  - **One reading direction per disc (fix, 2026-11-26).** I'd turned each word to read upright where it sits at rest, but every word comes round to the reading point as the disc turns, so the far half arrived upside down (Adam: "they swap positions on both discs"). Now every hour word reads outward from the hub and every minute word reads inward from the rim, so each reads left to right when it reaches the middle (checked at 12:00 and 6:30). At rest the far half of each disc reads upside down, as it should.
  - **Dial plate text smaller** (Adam: "50% smaller... if not whatever the air can do"): BSPK 0.75 tall (half), HEMISTICH '88 0.7 (half would be 0.55; 0.7 is my floor for a fine engraving V-bit, about 20° with a 0.1 tip, in delrin). At 0.7 the name fits on one line without narrowing. An engraving size row (1.1 / 0.9 / 0.7 / 0.5) belongs on the fit coupon to confirm the floor.
  - **The caesura** (Adam, P10: "a little hyphen or dash here.... its where the point of 'hemistich' combines the time"): an en dash engraved on the dial plate at the reading point, between the hour's half-line and the minute's, so the time reads "TWELVE – O'FIVE". The plate shows only 1.2 wide there (the disc openings come within 0.6 of the centre), so the dash is 0.9 long, in Orbitron, filled white.
  - **O'FIVE** at :05 (Adam: "reads more logical to me... different for sure, but so is this word read concept"): "TWELVE O'FIVE" says twelve oh-five and rhymes with O'CLOCK.
  - **The crystal is see-through in the sim** (`d.glass: true`: drawn faintly blue at 16%), so the discs show through the window in the case view; before, it drew solid grey like every part and hid them.
  - **Gliding, not jumping:** both discs turn continuously, so the phrase reads to about the nearest five minutes, and by :45 the hour word has moved most of the way to the next.
- **Engravings (2026-11-26).** Adam's notes P8 ("BSPK") and P9 ("Hemistich '88... thoughts?"), his logo and its type ("this is the font style i use... its ok if you dont have fonts in the sim"), "the literary word proper, its the correct word", "BSPK can be larger and the name can be smaller", and the logo on the back plate "like 60% coverage".
  - **Dial plate, on its face between the discs** (an hourglass of visible plate, narrowest at the reading line): BSPK centred 8.2 above the middle, 1.5 tall, in Avenir Next Heavy (standing in for the logo's face, which isn't on this Mac). HEMISTICH '88 on one line, 8.55 below the middle, 1.1 tall in the discs' Avenir Next Condensed, narrowed to 92% to keep 0.7 clear of the disc openings. V-carved, filled white.
  - **Back plate, on its wrist side:** the shield logo (BSPK / WATCHES / stripes) at 60% of the plate's height (27.0 tall, 27.6 wide), centred, clear of the screw seats, reading right from the back. Traced to a vector from his 150 px image (2026-11-26, Adam: "you cant trace my logo? its pretty simple"): the shield and stripes mirrored true about the shield's axis, the letters traced as they are. `sim/projects/assets/bspk-logo.svg` (100 wide) is the vector for cutting; the sim draws the PNG made from it. At 27 tall a source pixel was about 0.2 mm, so the letters may still differ from the original artwork by a hair.
  - **The sim:** engravings now print for every project, not only ones with moving parts (`PROJECT.decor.engrave[part]`), on either face (`face: 'bottom'` prints on the underside, reading from below) at any height (`z`). Text takes `cap`, `font`, `weight`, `spacing` and `narrow`; `image` items draw a transparent PNG at a size in mm.
- **Grid toggle (2026-11-25).** A Grid button under Markup and Trace, and the G key, show or hide the grid under the parts (Adam: "is there a button to turn the grid off?"). It's remembered in the browser, and the top label reads "grid off" while it's hidden.
- **Chamfer panels (2026-11-25).** Adam traced three of them on the faceplate's chamfers (P1 on the 6 o'clock face, P2 and P3 on the 4:30 and 7:30 corners): "this area would be a shallow relief like the reference image". Then: "stright down is fine. and a radius for the cutter is fine... just deeper towards the epicenter and shallower on the perimeter of the case". His corners lay on the faces as the sim draws them (within 0.006 mm).
  - **The cut.** Six pockets, his three mirrored to the 12 o'clock side. Each is cut straight down from the front to a flat floor, so it is shallow at the case's edge and deeper toward the middle. The inside corners are r 1.0 (a Ø2 cutter). Each outline is its face's own region, inset as he traced it: 1.43–1.5 in from the octagon's edge, 1.1–1.44 short of the deck, kept 1.6–2.1 off the ridges, and 1.75 off the 3/9 faces (`PANEL_12`, `PANEL_CORNER` in `tools/h88/case.py`).
  - **Depths.** 12 and 6: floor at z 7.07, 1.0 deep at the outer edge and 4.13 at the inner. Corners: floor at z 8.59, 0.75 at the outer edge and 2.95 at the inner (shallower because Beta 2's corners are under them).
  - **What moved to make room.** The six case screws moved in to y ±18.2 and dropped to M1.6 (tapped Ø1.25, 5 deep; clearance Ø1.8; a Ø3.2 × 0.8 counterbore in the back plate), new fits `m16_tap`, `m16_clear` and `m16_cb`. They keep 1.22 to the panels and 0.9 to the cavity. The dial plate's hidden corners are cut back 5.0 in from the case's corner lines, and it gets its own pocket in the faceplate (the dial plate + 0.1), so the cavity now stops at the plates' tops. That leaves 1.14 of floor over the movement under each corner panel, and 1.2 beside the dial pocket.
  - **Sim.** A pocket inside a part's edge chamfer band no longer warns (it is drawn true there); cut chamfers still warn.
  - **Checks.** All case STEPs read back valid, one solid each. Image: `exports/h88-panels-v1.png` (3/4, close, and sections through the 6 o'clock and corner panels).
- **Sunk screws, face screws, 6 mm lugs (2026-11-25).**
  - **The dial plate has no holes now.** It was never screwed: the movement and the faceplate clamp it. The two 0.3 "dial foot" marks copied from the render are gone. So are the openings for the NE plate's two pan heads (Adam: "whay are the movement screws proud? can they sink? id want them sunk").
  - **The NE plate's screws are sunk.** They're now M1.6 cheese heads in Ø3.3 × 1.1 counterbores cut from its top (its one cut on the factory face, so one more quick setup). An M2 counterbore with its wall fits only once on the plate's small arms. They moved 0.4 at most; the main plate taps M1.6 for them and the secondary plate clears them. The faceplate's reliefs over the old heads are gone. Every movement screw is now flush under the dial plate.
  - **Face screws** at Adam's four marks (P1–P4): built as M2 hex button heads on the deck in blind holes, then removed. My call on the look was too much: proud, round and shiny in a case made of cut-in facets, crowding the window, competing with the discs, and holding nothing. Adam: "ditch the fake screws". The hex screws went to the lugs as screw bars.
  - **Lugs 6 mm wide** (x 11–17; the strap stays 22). Their side profile is unchanged (Adam: "no chamfer changes"). The outer halves come out under the octagon's corners.
  - **Faceted lugs with screw bars** (Adam: "lets facet off the round. and then chamfer the outer edges of the lug on the top few angled surface... start the chamfer at 2mm to the edge").
    - **Faceted end.** The eye's round end is now the octagon round it: faces square to 45° (the existing top slope), 0° (the end), −45° and −90° (the underside), each tangent to the old r 2.5. Lug to lug stays 59.6.
    - **Screw bars instead of spring bars.** A Ø2.0 tube runs across the strap through both lugs (holes Ø2.05), with a hex-head screw into each end from the outer faces, heads sunk flush in Ø2.8 × 0.9 seats. These are placeholder sizes: set them from the bars once they're in hand. Candidate (Adam, 2026-11-26): eBay item 147295604740, stainless screw pins (2 per pack) in the **34 mm** size: 34 overall with both heads, 33 between them, a 1.1 tube, heads Ø2.2 × 0.5 (the seller's figures). They fit the lugs' 34.0 outer faces with the heads flush in Ø2.4 × 0.5 seats and the holes at Ø1.2. On hold until they're bought and measured with calipers; then resize the holes and seats, and add Ø1.15 / 1.20 / 1.25 rows to the fit coupon. The tube hole leaves 1.48 to the facets.
    - **The chamfer** runs along the outer edge of the top flat, the 45° face and the end: 2.0 in across those faces, as Adam set it, and 0.6 down the outer face. It's steeper than 45° because a 2 × 2 chamfer would run into the screw head's seat; this keeps the seat 0.5 clear. It stops at the lower facets, running out over the corner. In the sim it's the lugs' own edge chamfer, with widths by side; the exporter cuts the same wedges in each lug's frame before fusing it to the ring.
    - All case STEPs valid, one solid each. Image: `exports/h88-lugs-faceted-v1.png`.
  - **Open:** the case screws' heads stand 0.2 proud of the back plate (M1.6 cheese heads are 1.0 tall, and the 1/16" back plate leaves room for a 0.8 counterbore). Wafer heads about 0.6 tall would sink flush.
- **The dash stays (2026-11-26).** Adam: "the dash stays... this one came first and the name was birthed here." Academic friends say the names are backwards (the dash at the meeting point is the caesura, so CAESURA, the AXIS model with a frame at the reading point, would have the better claim to it). Adam keeps HEMISTICH for the H-88: "the words are coming together... that says hemistich to me."
- **Where the H-88 stands (end of 2026-11-26).** Adam: "i feel good about this spot we got today."
  - **Waiting on Adam:** the screw pins (34 mm eBay pins; holes and seats resize once they're bought and measured); the original artwork, if he has it, to replace the traced logo (optional: the trace will cut); any more graphics.
  - **Next:** the production check against the Air (each part's stock, setups, cutters, reach, inside radii, the special tools for the 45°, 62° and 67.5° faces and the lugs' chamfer, the 4th-axis work, fixturing); then the fit coupon (M1.6 tap/clear, the screw pin holes Ø1.15 / 1.20 / 1.25, an engraving size row 1.1 / 0.9 / 0.7 / 0.5); then Hudson's write-up with the STEP package, inventory and instructions (Adam: both wait until the design is done).
  - **Open in the sim:** "Walls drawn twice" on Beta 2's main and secondary plates (D1/D2).
  - **Not doing:** the side slots with red inserts and the AMC/HEMISTITCH badges as applied parts (Adam: "red slots and badges arent concerning. the engravings will suffice").
- **Not yet:** the body's stock (14.5 tall: 5/8" faced, or plates). The sim's checks don't cover the case parts yet; the stack was checked by numbers.

### 2026-11-27 — v3: a cushion case for Beta 2, from one image

Adam: "v3 is mostly about what can you do with just an image and conversation... only reference the images im going to provide you... take pm on this." One reference (`exports/v3-refs/ref-wrist-1.webp`): a soft cushion case with lug pieces round its corners, on the wrist. His brief: room for Beta 2; a main case and a back plate (screws from the back); the crystal presses in from the front; the lugs are "two solid pieces with spring bar holes", mounted to the case's sides on shoulder screws, articulating against the sidewall as hinges ("4 axis on the wrist"), contouring along the soft case edges; 24 mm spring bars; no retention plate, the movement's top on show, with a thin ring hidden in the wall and a same-thickness dial plate (brand and model) to swap for it; a through-cut for the crown is fine, otherwise sealed and wearable; all delrin, makeable on the Air, compact; hardware and thicknesses my call.

- **What I read from the image, and built (first pass, 2026-11-27).** `tools/v3/params.py` (every number), `tools/v3/model.py` (CadQuery: the solids, STL for the sim, STEP to `exports/v3/`, and the checks), `tools/v3/project.py` (the sim project, `sim/projects/v3.json`).
  - **Case** (one delrin part, 53.7 × 41.2, 16.70 thick with the back): a soft pillow rim round the crystal (its top edge a 4.5 round) on a lower body that holds Beta 2. A groove line runs round at z 4.35 where the two meet. The 3/9 flanks between the lug arms come out flush with the rim, their ends concave round the arms' knuckles.
  - **Lug yokes** (two delrin parts, the 12's and the 6's mirror): each is a U. Its arms run back along the 3 and 9 flanks under the rim, flush with it, and end in half-round knuckles on M1.6 shoulder screws (axis along x, y ±14.0, z −0.53). Its corners are the horns that carry the 24 mm spring bar, with a crossbar under the rim's end linking them over the strap. Past the rim the horns' tops roll off in a quarter round. They swing 20° down toward the wrist; the rim's underside stops them at 2.4° up. The case's clearance for the swing is cut as the exact sweep of the case's end about the hinge. Lug to lug 46.6.
  - **Crystal:** 1/16" acrylic pressed in from the front onto a 0.9 ledge (0.03 interference a side), 0.3 under the rim's top and 0.3 over the discs.
  - **Ring and dial plate** (1.29 delrin, they swap): between Beta 2's top plates and the ledge, holding the movement down. The ring shows the whole top through a 42 × 29 window. The dial plate is solid with Ø19.6 disc apertures, BSPK (1.5 caps), HEMISTICH (0.9) and the dash, all in Orbitron.
  - **Back plate:** 1.6 delrin under the lower body, between the flanks, with four M1.6 × 4 countersunk screws (DIN 965) into the lower body's corners.
  - **Crown:** Beta 2's stem 2.5 longer in v3's copy, so the crown stands 0.4 proud; its Ø2.4 neck passes a slit open to the back.
  - **Hardware** (sourced 2026-11-27 by a research agent; dimensions from the listings): shoulder screws McMaster 90270A214 (M1.6, Ø2.0 × 2.0 shoulder, slotted head Ø3 × 1.0; A215 is the 2.5 long one). Head sunk 1.05 in the arm, 1.35 of arm under it, the 0.25 gap, then the shoulder's end seats 0.35 down a Ø2.2 spot face. Fallback: a 2.0/1.6 stainless tube sleeve and an M1.6 screw. Spring bars: Strapcode DIA150 24 mm (tube 1.5, tips Ø0.8; tip length to caliper), blind holes Ø0.85 × 1.2. Back screws: DIN 965 M1.6 countersunk (head Ø3.0 × 0.96). Crystal: McMaster 4615T63 (1/16" extruded, −0.23/+0.10) or 8560K171 (cast).
  - **Checks** (`model.py`, also in the sim's checks panel as "Solids from CAD"): no yoke-to-case overlap from 0 to 20° down; the up-stop is at 2.4°. The strap's loop (Ø3.8 round the bar) clears the case through the swing. Beta 2's outline, the discs, the ring, the dial plate and the back plate are all clear of the case. The shoulder screw's tap is 0.62 from the cavity and 0.65 from the back screw's tap.
  - **The stack has no clearance:** the cavity from the back plate to the ledge is exactly Beta 2 plus the ring (12.40). Set the squeeze or gap at the fit coupon.
  - **Making it on the Air:** the case top is 3D-finished with a ball mill from above, and the window, ledge, crystal pocket and cavity are 2.5D. The underside and the overhang under the rim's ends are cut from below. The flanks (the knuckle seats, and the arms' room under the rim) need the 4th axis with the case's 12–6 line along the rotary, indexed to face 3 and 9. The yokes are 4th-axis parts too. Not yet planned in detail.
- **Sim: mesh parts (2026-11-27).** A drawn part can be a solid from CAD: `d.mesh = { src }` points at an STL beside the project. The sim parses it (binary or ASCII), smooths normals within 30°, and draws, picks, hides and turns it (`d.place`) like any part. It has no sketch or dots, so it's changed by conversation and its script rebuilds it. A hinged one (`d.hinge = { pivot, axis, min, max, with }`) gets a Swing control that turns it and what it carries (a lug and its spring bar). `PROJECT.startHidden` starts an alternate part hidden (v3's dial plate). `PROJECT.meshChecks` puts the generator's checks in the checks panel. STLs under `sim/projects/assets/` are no longer git-ignored, so they deploy.
- **Open for Adam:** the questions in the v3 report (the lug reading, proportions, the model's name, the ring/dial default).
- **Second pass (2026-11-27).** Adam on the first: "you favored 'compactness' over 'likeness'... the render shows them standing proud of the walls. they should attach to the outside of a pillbox case, not be blended into it... your current model is suitcase and not cushion... your spring bar sits up under the face, while the render shows them extending away from the case"; then "screws closer to the crown. like the render... if the wall thickness needs to adjust for threading, those things are your call... i design, you engineer around the design."
  - **Case:** a true cushion. One section is swept round a plan of eight tangent arcs: the 3/9 sides bowed R60, the 12/6 ends R100, corners R10. It is 54.4 × 42.8 at its widest (z 6, high on the side). The section rolls over the bezel (crest z 11.65, 0.35 over the crystal's edge) into a bowed TV window (the bezel 6.6 wide all round), and tucks 1.2 toward the back. There's no groove and no vertical band. The back plate is the cushion's bottom slice, its edge carrying the roll. The corners are too round to take a screw head inside the underside, so its four M1.6 countersunk screws go up into the 12 and 6 walls (taps 0.58 off the cavity, heads 0.43 inside the edge). With the back plate closing under it, the crown's slit becomes a closed hole round the neck.
  - **Lugs:** two U-shaped yokes stand proud on the case's sides, 58.94 across. Each knuckle turns on a shoulder screw beside the crown (y ±8.5, the crown 0.85 clear of each knuckle) on a shallow round landing cut flat in the cushion's flank (0.37 deep at most). The tap has 0.9 to the cavity. Each yoke is a rolled section swept round a stretched cushion (the case's outline grown 2.25 and stretched 3.85 along 12–6), so its arms follow the sides' bow and its horns' ends follow the ends' bow. The horns carry the 24 mm spring bar 4.6 clear of the case (53.61 lug to lug). A crossbar under the strap's root joins them, out of sight from above. Between the arms each yoke keeps 1.2 off the case below the hinge's height and closes to 0.25 at its top, so swinging up that edge meets the case at 4.25° (the up-stop); swinging down it moves away. Checked: no contact from 0 to 20° down; the crown, the strap's loop, the movement, the discs, the ring and the back plate are all clear. 16.91 thick.
  - **Fixes on the way:** the fixed-binormal sweep gave an empty solid, so it uses the default frame. End tangents on the section's spline overshot the crest by 0.2, so they're gone. The yoke's section had to stay narrower than its outline's corner radius (10, not 14), or the sweep folded over itself.
  - **Loaded into Adam's tab:** it held v3 with no pins (his H-88 scene with its 10 pins is in `scenes/autosave-backups/autosave-20261127-102118.json`).
- **Third pass (2026-11-27).** Adam: "so freaking close man. the case shape looks great. and the lug profile is much better/closer". Then three points: Trace wouldn't let him sketch the lug profile; "the part that connects the lugs, closest to the case is interfering with the case. that should now follow the profile of the cushion case"; and the lugs should be "extensions coming off [the] swivel part... home for the spring bar holes... extending away from the case north on the north lug swivel, and south on the south".
  - **Trace past an edge:** Trace worked on the lugs but every corner had to land on a surface, so an outline couldn't run into the air where a lug should be. Now, after the first corner, a click that lands on nothing, on the bench or on another part drops its corner on the first face's plane, squared to the nearest axis (a side, an end or the top). Tested on the lug: corners off its end landed on its side's plane.
  - **Swivels:** each is a band with rolled edges round the cushion (the outline grown 2.66; arms 2.6 at the hinge). Its inner face follows the case's own section, tuck included: 0.3 off at its top, 0.55 at its bottom. The arms stay flat at the knuckles. The band itself joins the two sides across the end, so the crossbar is gone.
  - **Lugs:** two extensions off each swivel at the strap's edges (4.4 wide), reaching north on the 12 swivel and south on the 6. Their tips are rolled and rounded. The spring bar sits between them, its loop 0.3 off the band, 4.86 past the case. Lug to lug 55.72, 59.33 across the arms.
  - **Checked:** no contact from 0 to 20° down; the up-stop at 3.99°. The crown, the strap's loop, the movement, the discs, the ring and the back plate are all clear.

- **Fourth pass: the lugs from the render (2026-11-27).** Adam traced the lug on the 6 o'clock swivel (P1, then P2 as the better fall), marked the spring bar's hole (P3, P4: "spring hole?") and drew the plan flank (P5: "this is a compound curve. where i thought you might struggle"). Then: "go review the profile on the render again. use it as your truth." Zoomed, the render shows the swivel as a rounded rail round the cushion's lower edge, running across each end between the case and the strap. Each lug is a block rising off it at the strap's edge: inner face flat against the strap, outer flank sweeping diagonally back into the rail at the corner, top falling toward a rounded tip.
  - **Built:** each lug is its plan outline meeting its side profile, with the edges where they meet rolled (R0.9), which makes the compound curve.
    - **Plan:** the inside face is flat at the strap; the tip is rounded (R0.7 inside, R1.4 outside); the flank is P5, smoothed, sweeping back into the swivel's corner.
    - **Side:** P2's straight fall from the swivel's top onto a round tip (R2.0) centred on the spring bar. The bar sits between P3 and P4 (4.3 past the case, z −0.9). The underside stays flat, then rolls up into the tip.
    - **Edge rounding:** each edge is tried alone first, since a tangent seam can't take a fillet, then the good ones together.
  - **Swivel:** across the strap, between the lugs, it's thinner (the cushion's outline grown 2.0 instead of 2.66), so the strap's loop clears it by 0.4.
  - **Checked:** no contact from 0 to 20° down; the up-stop at 4.01°. The strap's loop, the crown, the movement, the discs, the ring and the back plate are all clear. Lug to lug 55.43.
  - **Loaded into Adam's tab** with his marks P1–P5 carried over (backup: `scenes/autosave-before-v3-pass4-*.json`).
  - **Still rough:** where the lug's root meets the swivel's rolled top edge near the corner there's a small S-shaped step: the lug's top starts at the swivel's full height while the band's edge has already rolled off.

- **Blends and the swing (2026-11-27).** Adam's notes P6–P9 on smoothing ("smooth geometry through all the transitions"; "there is a 90 dgree transition here and this inner wall of the lug should follow the same profile as the case"; "two dents in what should be a smooth radius from the top down view"), and a question: "the hinges dont bind till 20 degrees? can they be modified a little to go further, how?"
  - **The swing:** 20° was only the range I checked and set the slider to; nothing bound there. The model now finds the free swing: 57.1° down before an arm's lower edge meets the case. That's down from ~86° before the arms followed the case, still far past what a wrist asks. The Swing slider runs to 3° short of it. Up-stop 4.01°.
  - **P7, fixed:** the arm's inner wall follows the case's section everywhere except the round landing (R3.7), where it turns flat on the shoulder screw. The straight step at the end of the old flat zone is gone.
  - **P9, fixed:** each lug's flank runs into the swivel's outline at a tangent, so from above the corner is one smooth radius.
  - **P6, better:** the lug's top edge is rolled R1.6 (the swivel's is 2.0; OCC wouldn't take 2.0 there), so the two rolls nearly match where they meet. A thin seam remains where the lug's falling top crosses the swivel's rolled edge.
  - **P8, open:** the lug's foot still meets the swivel's bottom roll abruptly.
  - **OCC limits:** fillets on the seams between the swept swivel and the lug never took (0 of 34 edges). Some single-edge fillets crashed the kernel outright, so every fillet is now tried first in a forked child process (`fillet_ok` / `fillet_most` in model.py). The clean fix for P6/P8 is to build each corner (swivel and lug) as one surface.

- **The corners as one surface (2026-11-27).** Adam: "Rebuild the corners." From each arm (y ±12.5) round the corner to the strap's edge, the swivel is now a loft through 31 cross-sections (`corner_loft` in model.py). The sections stand square to the swivel's outline, turning to x = const near the strap so the lug's inside face is flat and square to the bar. Each is the swivel's rolled section (`corner_section`), grown outward by however far the lug's plan (P5, `lug_footprint`) reaches past the swivel along that section. As it grows, its top falls (P2's slope) and its nose blends from the swivel's rolls (2.0 / 1.2) to the lug's tip (the R2.0 round about the bar, its lower roll 2.7 × 3.03). A smoothstep on the growth keeps the blend gentle. Each section is one periodic spline with fixed point counts per stretch, so the loft lines them up.
  - **The joins:** the arm (the swept band) and the loft meet on the same plane with the same section. Between the lugs the thinner band butts against the lugs' flat inside faces.
  - **Result:** P6 and P8 are gone; top, flank, roll and foot are one skin. Checks unchanged: free to 57° down, up-stop 4.0°, the strap, crown, movement and discs clear.
  - **Costs:** the model now takes ~2 minutes (the loft's booleans), and each swivel's STL is ~2.5 MB.

- **Taut corners and ramped landings (2026-11-27).** Adam, on the lofted corners: "the adhesion is better, but now there is a weird deflated look to it" (P10, with two screenshots), and P11: "90 degree angle here that doesnt transition smoothly" (the landing's edge on the arm, seen from below).
  - **Deflated:** every grown section now takes the lug's full fall. Before, the fall scaled with growth, so the top dipped between the lug and the flank. Each section is built from stretches that meet at tangents: a soft knee into the fall, a cubic upper roll matching the top's slope, softened inside corners. It's then resampled evenly from the same corner.
    - **The loft:** BRepOffsetAPI_ThruSections, max degree 5, centripetal. SetSmoothing crashes OCC; degree 3 overshoots by 3 mm.
    - **The mesh:** the case, back plate and swivels are meshed finer (angular 0.05), so their highlights don't band. The swivels' STLs are ~4 MB each.
  - **One loft per side:** each side is now one loft from the strap's edge round the corner and down the arm past the knuckle (the side profile trims the half-round). A swept arm fused to the loft gave invalid solids, and so did lofting mirrored sections. The 9 o'clock side is the 3's loft mirrored (the loft alone mirrors cleanly).
  - **P11:** the landing's edges ramp instead of stepping. The case's widens 1.5 over 0.6 (a cone); the arm's inner wall eases 2.0 over 0.8 off the flat. The swivels now swing freely to 90.0° (the check's limit; 57° before). Up-stop 4.01°.

- **Faired lugs, a whole flank (2026-11-27).** Adam: "my screenshot shows the surface anatomy of the complex curves of the lug and as you can see its lumpy... is that something we will be able to repair or is this the extent of this collaboration?" Then P12: "the lug should follow this profile, not indent the side of the case", and P13: "no indentation here... change the lug".
  - **The lumps:** the lug's growth along the path has a kink wherever the plan outline changes from line to arc to spline, and the loft turned each kink into a lump. The growth is now faired (a gaussian over 1.2 mm of path, mirrored at the strap's edge), the nose and the fall blend in by smoothstep, and there are fewer sections (28 round the corner, 6 down the arm). Checked with zebra stripes (a striped matcap): they flow without wobbling.
  - **P12/P13:** the case's flank is whole; the landing and its ramp are gone. Under each knuckle a Ø2.2 flat seats the shoulder screw's end (SPOT_X 26.25, set so the head stands 0.05 off its seat). The arm's inner face follows the case's own section, carved by the case's sweep about the hinge from 4.5° up to 45° down. Free swing 63.4° down, up-stop 4.04°.
  - **The booleans:** several OCC booleans fail silently on these lofts and sweeps (return nothing, or the input unchanged). Plain intersection with the side profile returned empty. Unioning the keep-outs dropped the sweep. Anything after a fuzzy trim cut nothing. Mirrored unions came out invalid. The order that works: cut each loft by the keep-outs first, trim the knuckle by cutting (box minus cylinder) rather than intersecting, build each side's sweep where it is (not mirrored), and fuse the pieces last with a fuzzy fuse (`fz`). The model checks symmetry by volume (679.7 / 679.7).

- **One arm face, a flush cross bar (2026-11-27).** Adam: "so much better!!! ... 90% easily. i see a spot on the bottom of the hinge by the case still, otherwise machine checks are the next move." His marks P14: "there is a ledge here where th lug sides meet this cross bar to the other lug"; P15: "there is still this outcropping, and not congruent with th ecase wall". Sheet: `exports/v3/v3-p14-p15-sheet.png`.
  - **P15, the cause:** the arm's inner face was the case's keep-out cut further by 19 rotated copies of the case (the swing). Where that carve met the plain, case-following face it left kinks (z −0.5 to −2.3 in slices at y 12.5 and 14.5) and a jog in the inside edge under the knuckle (y ≈ 11.7, where the swung points start falling off the case's underside).
  - **P15, the fix:** the inner face is now one surface, x = F(y, z) (`arm_field` and `arm_cutter` in model.py). F is the case's section grown by the resting gap (0.3 at the top to 0.55 at the bottom), or, where the swing needs more, by what keeps 0.15 clear at every angle from 4.5° up to 62° down. The need (at most 0.46, at the knuckle's foot) is grown 0.8 and blurred 0.5, so the gap widens smoothly instead of stepping. Toward the corner it fades to 0.08 inside the plain face, which takes over without a seam. The face is lofted through y = const sections every 0.4 mm. Slices now show one smooth curve at every station, the gap even along the arm.
  - **P14:** the strap's stretch between the lugs is now a loft through x = const sections (`bar_section`, `cross_bar`). Mid-span it's the same rolled band as before (grown 2.0, rolls 2.0 and 1.2). Over its last 3 mm before each lug, its top turns into the lug's falling top (smoothstep) and its rolls tighten to 0.5, so its section at the lug is the lug's own section cut at the bar's face. The lug's inside face no longer stands above it. The bar's end caps share a plane with the lugs' inside faces: at fuzzy 1e-4 the fuse left three solids, at 1e-3 one valid solid.
  - **Checks:** no overlap from 0° to 75° down; free to 76.0° (63.4° before, since the face clears only what the swing needs). Up-stop 4.04°. Strap, crown, movement, discs, ring, back plate and screws all clear. Symmetric (685.06 / 685.05 before the holes). The Swing slider runs to 73°.
  - **Loaded into Adam's tab** with P1–P15 kept (backup: `scenes/autosave-before-v3-p1415-20261127-145542.json`).
  - **Next (Adam):** the machine checks.

- **The production check against the Air (2026-11-27).** Adam: "Start it." `tools/v3/machine.py` reads the STEP files and, per part, works out what the Air has to do and whether it can. Results go to `exports/v3/v3-machine.json`, the sheet `exports/v3/v3-machine-sheet.png`, and the sim's checks ("On the machine", a new generic item: `PROJECT.machineChecks`).
  - **How it checks:**
    - **Reach:** a height map of the part from each direction (top, back, ±x, +y). A surface counts as reachable from a side when it faces that side and nothing stands over it. Long triangles are split first, so each is judged near where it lies.
    - **Radii:** OCC curvature sampled over every curved face, giving the tightest concave radius and so the largest ball end that finishes it. Sharp inside edges are found by testing a point just past the edge for material.
    - **Walls:** rays shot straight in from 8000 surface points. A ray counts only where it leaves through a face turned the other way, so corners don't read as walls.
    - **Holes and stock:** every small bore with its size, depth and direction; the smallest blank against Adam's stock.
    - Tested first on a block with a filleted pocket.
  - **Case** (3/4" delrin, a 62 x 51 blank, 3.7 faced off; too big for the 2x1x1" blocks), three setups:
    - **1, back up in the vise:** the cavity (12.4 deep; a 1/8" end mill with 13+ of flute; its 135° corners at R1.59 leave the movement 0.07), the crown's slit (2.5 end mill), the back screws' tap holes. Then the back plate is screwed on, and the side is finished with it from the underside to 0.5 past the widest point, so the seam is flush.
    - **2, face up on a fixture plate:** a boss fits the cavity and the back screws hold it. The bezel's roll and crest, the crystal's pocket (R4.3 corners) and the window (R3.4).
    - **3, the sides on the 4th axis:** the hinge seats and taps.
    - **Surfaces:** no concave curvature on its skin, so the Ø1/8" ball finishes it. The widest point is the parting line, where the side is vertical; expect a faint witness line to sand.
  - **Swivels** (3/8" delrin, 67 x 30 each, in one framed piece):
    - **1, top:** the tops, the inner face (it leans so the top setup sees it) and the strap slot. Its two inside corners are finished with a 1.5 end mill: R0.75 keeps the strap's loop clear (R1.59 would clear it by only 0.09).
    - **2, flipped on dowels:** the underside's rolls.
    - **3, the hinge bores on the 4th axis.**
    - **Surfaces:** the tightest concave skin is R5.6, so the Ø1/8" ball finishes everything. The thinnest wall is 0.66, where the head's seat (Ø3.2) clips the rolled top edge by 0.2 at the outer face; it has been that way since the first pass.
  - **Back plate:** 1/16" delrin as it comes (1.59 for 1.60). Holes and countersinks on tape, outline 1.0 oversize, then the edge is finished on the case. **Crystal:** 1/16" acrylic. **Ring and dial:** 1/16" delrin faced to 1.29. The dial's lettering takes a 20° V-bit.
  - **Fixed by the check** (both hidden):
    - **Back screw taps:** they were 0.58 off the cavity, too thin round an M1.6 thread. They're now at (±4.0, ±18.0): 0.98 to the cavity, 1.9 to the side, the countersink 0.17 inside the underside's edge.
    - **Hinge seats:** the Ø2.2 spot faces were 0.02 deep at the centre and met only 56% of the shoulder's Ø2 end (the flank bows and leans away under it). SPOT_X is now derived from the flank (26.10), so the end meets 98% of it. The head sinks to a 1.20 seat. The tap keeps 2.4 of thread, flat-bottomed (drill, then square with a Ø1.0 end mill), 0.75 to the cavity.
  - **Flat parts resolved:** `project.py` now runs the plate resolver on every flat part with cuts (Beta 2's seven plates and bridges, the ring and the dial), so the sim shows each as the cutter leaves it. It takes 31 s; the secondary plate loses 22.5 mm² of walls under 0.6.
  - **New tools:** a Ø1/8" two-flute ball end mill with 10+ of reach, and an M1.6 bottoming tap.
  - **Checks after the fixes:** unchanged. No overlap from 0° to 75° down, free to 76°, up-stop 4.04°, everything clear. **Loaded into Adam's tab** with P1–P15 kept (backup: `scenes/autosave-before-v3-machine-20261127-152837.json`).
  - **The spring bars' holes, decided:** each Ø0.85 x 1.2 blind hole faces the other lug across the 24.2 slot, so no cutter reaches it. The options were: drill by hand (a guide block milled on the Air could help); drill through each lug from outside on the 4th axis (a hole would show on every flank); or a long micro drill. Adam: "ill do it by hand." They stay blind (`BAR['holes'] = 'by hand'`), and the production check now reads clean.
  - **The check's tests, tightened** (while building v3.2): a triangle nothing reaches, or a thin-wall candidate, is checked again with the solid's own normal at that point; mesh triangles along an edge carry skewed normals, and they read as unreachable slivers and 0.04 walls. Convex edges sharper than 70° are reported as feather edges (v3 has none). v3's swivels now read 0.96 at their thinnest. The lip over the head's seat, where the seat cuts 0.2 into the rolled top edge, is about 0.66 thick near the outer face, measured straight through; its two faces meet at about 114°, so the shell test doesn't count it.

- **v3.2: the lugs raised (2026-11-27).** Adam: "currently the lugs sit really low on the sides. down beside the crown. id like to increase the z height of the lugs, have them wrap around the side of the case and swivel more on the center line of the z height of the case... i suspect the distance from the lug to the case will have to increase to allow for the lug to swing... primary goal is the lugs keep the same profile, compound curve, etc." Then: "Build it."
  - **A variant, not a copy:** `V3_VARIANT=3.2` switches tools/v3's numbers and writes to `exports/v3-2/`, `sim/projects/assets/v3-2/` and the sim project `v3-2` ("v3.2 · lugs raised to the case's centre line" in Project → Open). Without it, v3 builds exactly as before.
    - .venv/bin/python tools/v3/model.py, then python3 tools/v3/project.py (each with V3_VARIANT=3.2)
  - **The hinge:**
    - **Height:** on the case's centre line, z 3.19 (halfway from the underside to the crest; v3: −0.53). The side there is nearly vertical and 0.27 further out than at v3's hinge.
    - **Knuckles:** they move to y ±9.0 (v3: 8.5) so the bigger knuckles keep the crown 0.87 clear; the axes are 9.42 apart.
    - **Seat:** the arm is thinner at the new height, so the seat goes deeper (SPOT_X 26.06) to keep the head 0.2 under the arm's outside; the tap keeps 0.71 to the cavity.
  - **The swivels:** 8.6 tall (v3: 6.8), from z −1.11 to 7.49: from just under the crown's axis up past the widest point onto the bezel's roll. The knuckle's round is half the height (R4.3), centred on the pivot, so it never sweeps.
  - **The lugs keep their shape:**
    - **Plan:** v3's outline (P5 flank, tips, faired corners), checked by overlaying the two.
    - **Side profile:** v3's scaled 1.26x in height about the pivot: the falling top's slope, the nose's heights and the rolls' heights scale; widths stay.
    - **The bar:** rises with them to z 2.72, 4.3 past the case's ends.
  - **Clearing the swing:**
    - **Why the v3 method failed:** with the hinge this high, the swivel's lower half stays beside the case for more of its swing. At the corners and the 12/6 ends its lower inside edge swings on an arc through the back plate's edge, so v3's method collided from 10° (90 mm³ at 20°).
    - **The fix:** the inner face is now one surface all round the U (`u_field`, `u_cutter`): the case's section grown by the resting gap, pushed out until the case stays 0.15 off it at every angle.
    - **What it costs, measured round the whole swivel:** the top never needs more than the resting gap (the upper half swings away). The ends' lower edge needs 1.2 (15°), 1.6 (20°), 2.0 (25°+). Mid-height needs 0.55 (20°) but 1.2 at 30°, which is a visible gap, and the corners' bottom would thin to 1.0.
    - **The pick:** v3.2 is cleared for 20° down (`U_SWING`, one number).
  - **Edges fixed along the way:**
    - **Top inside edge:** above the widest point the inner face rises straight instead of following the bezel in, so the top inside edge is square (the gap there is 0.5).
    - **The crease:** the bend is eased; a crease there broke OCC's clean ("Courbes non jointives").
    - **Cross bar:** it keeps its own smaller rolls (1.0 / 0.6) and starts at z 2.0, so it isn't a knife edge where the gap opens low on its inside. It still sits behind the strap's loop.
  - **Checks:** no overlap from 0° to 20° down, free to 23.2°; it stops at 9.2° up. The crown is 0.87 clear; the strap, movement, discs, ring, back plate, screws and bar are all clear. Both sides alike (604.3 / 604.2).
  - **Production check:** the swivels still come from 3/8" (67 x 31 each). Tightest concave skin R5.0, so the Ø1/8" ball finishes it; thinnest wall 0.89 (round the hinge seat). No feather edges. The case is v3's with its hinge taps moved, 0.71 to the cavity.
  - **Sheets:** `exports/v3-2/v3-2-vs-v3.png` (side profile, arm section and plan, v3 against v3.2) and `exports/v3-2/v3-2-machine-sheet.png`.
  - **Opened in Adam's tab** as its own project, without v3's pins. His v3 scene and its marks P1–P15 are kept: Project → Open, and `scenes/autosave-before-v3-2-20261127-181324.json`.

- **v3.3: the true pill round a cushion movement (2026-11-27).**
  - **The ask:** Adam: "hemistich's desired case shape is a true symmetrical pill shape from the side... if the movement was rounded off to its smallest reasonable corner profile, how much of the case could go, and could we achieve that equal radius top and bottom pill case shape from the side and front profile?" Then: "what if the movement were to be more cushion shaped like the case... does that buy more room to shrink?" Then: "true pill for sure" and "Keep 16.9, pill only."
  - **The sizing:** `scratchpad/pill/size*.py` sized the smallest cushion (A, B; Rs 60, Re 100, Rc 10) for each movement shape and section. The limits: 1.0 of wall at the movement's back face, a 1.0 lip over the crystal, the window showing the discs, and v3.2's hinge taps.
    - **Rounded corners:** the movement can take R8 with nothing moved, R10 with two top-plate screws moved. That saves only 1–3% of its area: the case's width comes from the window over the discs and the hinge taps, its length from the end walls.
    - **The true full-round pill:** with the octagon it needs +12% area, with R10 corners +5%. With a cushion movement (bowed like the case, concentric, corners R8) it fits in v3's area, at 55.4 x 41.9 x 16.91 (v3: 54.4 x 42.8). The cushion lets the 12/6 ends come in; the width barely moves.
    - **The thickness:** it stays 16.91. Beta 2 is 11.1 of it. The case's own layers could give about 1.3 more (back 1.2, gaps 0.2, crystal 1.0, bezel 0.3); Adam kept 16.9.
  - **Built as `V3_VARIANT=3.3`** (exports/v3-3, project `v3-3` "v3.3 · the pill"): v3.2's raised lugs on the new case.
    - **The section:** one full round, R 8.456 about z 3.194, from the underside to the crest (the hinge line is its centre). The bezel is 7.46 wide so the crystal keeps its 1.0 lip.
    - **The movement:** Beta 2 is a cushion (`MOV_CUSH`: Rs 55.55, Re 94.8, Rc 8), so the cavity, ring and dial follow it. Built from its nine arcs: a 546-facet polygon made every boolean crawl.
    - **Beta 2's plates:** D1–D5 are cut to the cushion (`cushion_movement` in project.py). Three screws move in, in every plate that carries them: NE plate (10.45, 13.83) by 0.32, top plate (−15.8, −13.25) by 1.02 and (−18.55, 12) by 1.19. The resolver now takes down a few thin walls between wheel recesses and the new edge (transfer plate 7.8 mm², NE plate 3.9), and the recesses open to the edge there with their floors kept. "Walls drawn twice" on D1/D2 is gone.
    - **The lugs:** their plan rides with the case's corner (the tip 0.45 in, the flank's root 0.5 out), so they sit on it as before. 54.1 lug to lug.
    - **The crown:** it clears the pill's widest point within its own height (the round is widest at the hinge line, 2.8 above the stem's axis), 0.47 further out than the rule at the axis put it. That rule had it touching (0.31 mm³).
  - **The back, a departure from the brief** ("a back plate screwed from the back"):
    - **Why no screws:** the round curls in so hard that the wall at the movement's back face is 1.0 (no room for a screw). A screw's head anywhere on the lower curve stands out of it, and a screw square to the curve runs into the cavity.
    - **What it is instead:** a shallow tray up to z −1.6 (the wall 3.1–3.3 there, the seam just under the swivels), pressed in by a 0.8 x 1.2 lip inside the case's cavity with 0.05 interference a side, as the crystal is held. A thumbnail notch sits at 6 o'clock.
    - **Alternatives for Adam:** screws square to the lower curve (visible heads); tabs on the tray held by the hinges' shoulder screws (no visible screws, but the swivels come off to open it).
  - **The swing:** the round pulls the back's edge in, so the ends and corners keep their resting gap through the swing. Only under the knuckle does it open (1.1 at 40°). Cleared for 40°: free to 55.7° down (v3.2: 23°), and nothing touches within 20° up (the slider stops at 10° up). Above the widest point the swivels' inner face rises straight, so their top edge stands about 1.2 off the round (a square edge; following the round in would leave a 59° edge).
  - **OCC:** the knuckle's trim left v3.3's corners invalid after OCC's face-merging, so it falls back to an unmerged cut when that happens (v3 and v3.2 are unchanged).
  - **Checks:** no overlap from 0° to 40° down; crown 0.87 clear of the knuckles and clear of the case; strap, movement, discs, ring, screws and bar clear; hinge taps 1.21 to the cavity; back press 8.35 mm³, crystal press 5.72 mm³.
  - **Production check:**
    - **Case:** 3/4" (63 x 50 blank); the cavity's cushion corners R8.2 take the 1/8" end mill everywhere; thinnest wall 0.9 (the ledge).
    - **Swivels:** 3/8" (68 x 30); tightest concave skin R3.8, so the Ø1/8" ball still finishes everything; thinnest wall 0.8.
    - **Back:** a 3D tray from 1/4" delrin (new stock).
    - **Feather edges:** two on the swivels (69°, the corners' bottom inside edge), nine on the back (the round meeting the flat joint at about 55°, inherent to a flat seam on a curve).
    - **The check's own fix:** each triangle's normal is now the solid's own, taken at its middle from the face's parameters (OCC's mesh carries them), so edge slivers can't skew it. Projecting points onto v3.3's one-piece inner face took 0.5 s a point.
  - **Sheets:** `exports/v3-3/v3-3-vs-v3-2.png` (the sections through 12 and 3 o'clock, case and back, and the plans with each movement outline) and `exports/v3-3/v3-3-machine-sheet.png`.
  - **Opened in Adam's tab** (backup of his v3.2 scene: `scenes/autosave-before-v3-3-20261127-213919.json`).

- **v3.3's closure: Adam's Hemistich sleeve (2026-11-28).**
  - **The ask.** Adam on the press fit: "this 100% mirrors the original hemistich design... my last iteration of hemistich that i made in fusion was this exactly, but the inner tab/seat/collar/shelf that rides up beside the movement from the back panel goes further up and becomes more meat the threads from the 1.6m shoulder screws holding the lugs to the case can engage with... trade some wall thickness from the main case to give to the inner sleeve... put through holes in the front case so the actual thread engagement occurs in that back case sleeve to shoulder the main case in place and anchor the lugs."
  - **His refinements.** On the screws: "its ok for the screw to have more thread than shoulder as engagement matters more here... if we find a screw too long and i just have to grind off the threads... also easy to do." On the crown: "a little male part to the bottom that fills in the lower part of the front cases cutout... now its dust proof." On the Air: "push boundaries as far as you can so you know where you can do your cartwheels safely."
  - **Built** (params `SLEEVE`, model `build_case_and_back`):
    - **The cup:** the back is a cup. Its sleeve, 1.4 thick, rises inside the case from the joint to z 6.0, past the hinge line. At the four hinges, bosses 2.2 thick and 7 long take the shoulder screws' threads: tapped M1.6, 1.8 deep, 0.4 short of the cavity.
    - **The case:** it gives up the sleeve's room plus a 0.05 slip fit, and gets channels for the bosses that run open to the joint, so it slides on from below. It has Ø1.8 clearance holes at the hinges instead of taps.
    - **The clamp:** tightening a hinge clamps the case's shell, 2.08 thick at the hinge, between the shoulder's end on its seat and the boss. Nothing else holds case and back together, and the press lip and thumbnail notch are gone.
  - **The joint rises to z −1.1, the swivels' bottom edge.** The boss channels have to run open to the joint, and at −1.6 the case's wall under a hinge would have been 0.8; at −1.1 it is 1.37. The seam's rim is 2.13 at 3 o'clock, and it runs along the swivels' lower edge.
  - **The screw:** M1.6 with a Ø2 shoulder, 3.88+ of thread past the shoulder (through the shell and 1.8 into the boss). Longer is fine (Adam: grind the excess). The shoulder seat is v3.3's (SPOT_X 26.56).
  - **The crown:**
    - **The stem:** it drops into a slot in the cup, open at its rim, cradled at the neck.
    - **The tongue:** a tongue on the back fills the case's slit under the neck, so the neck runs through a closed round hole (dust-proof, not water-tight).
    - **The tongue's cap:** it's capped flat where the cradle reaches 45°. Run up to the slit's corners, its sides were 16° knife edges; now a gap of about 0.15 is left beside the neck.
  - **The order:** the movement into the cup, the case (crystal pressed in) lowered over it, the swivels on, the four hinge screws in.
  - **Checks:** unchanged swing (free to 55.7° down); the back slides in with no overlap; the screws clear the case and bite the bosses; the crown, movement, discs, ring and strap are clear.
  - **Production:** the back is now a cup from 1/2" delrin (11.3 tall). Its bosses are tapped through the case's clearance holes in the case's side setup. The sleeve (1.4) is its thinnest wall: rough the inside, then the outside, then finish both. The seam edge on the back is about 60° all round, the round meeting the flat joint, inherent.
  - **Sheet:** `exports/v3-3/v3-3-closure-sections.png` (through a hinge, through the crown's neck, through the 12 o'clock end).
  - **Adam's marks on v3.3:**
    - **P1** ("is there a dent here or a warped surface?", near 3 o'clock above the crown): no dent. The CAD surface follows the true pill to within 0.005 there. The sim's mesh drew it with long thin triangles (up to 2.1), which shaded like a warp. The case and back now export finer (tolerance 0.008, angular 0.03; triangles under 0.9 there; case 4.6 MB, back 2.4 MB). VER 17.
    - **P2** ("could we mirror a window to the hour hand the way we have a window to the crown's worm screw on the other side? ... a small sacrifice to symmetry for some bigger symmetry with the windows"): the worm's window is a through cut in the main plate (h11, 5.6 x 8.0 at x 12.95 to 18.55). Mirrored straight it cuts 1.1 into the hour bearing's seat. Keeping 0.6 round the seat, it's either narrowed to 3.9 (x -18.55 to -14.65) or shifted 1.7 out at full width (x -20.25 to -14.65). It sits over the hour wheel's pocket, so from the dial side it shows the hour wheel turning; the hour bridge crosses its lower corner as the minute bridge crosses the worm's. Adam picked narrowed (below).
  - **Loaded into Adam's tab** with P1 and P2 kept and answered (backup: `scenes/autosave-before-v3-3-sleeve-20261128-104742.json`).

- **v3.3 made plausible: through taps, the hour window, swivels that drop straight (2026-11-28).**
  - **The ask.** Adam: "keep it 'plausible' and not run over the lines for the sake of design. id rather fight a few flips or broken bits and see this through, vs design it already impossible." The one real impossibility was the swivels' inside face: below the pill's widest line it curled back in under the case, a C-groove facing into the U. 18% of each swivel's skin was out of reach of every setup.
  - **The swivels' inside face drops straight below the widest line** (`u_field`, V33 only: below Z_MID, z 3.19, the face takes the largest offset beneath it, so it never tucks in).
    - **Above that line** it still wraps the case as before, then rises straight near the top.
    - **The flipped setup reaches all of it.** Unreached now: only the spring bars' holes (7.5 mm², 0.45%; Adam drills them by hand). Thinnest wall 0.83; no feather edges.
    - **What shows:** a gap of about 1.6 under the swivels' lower inside edge, seen from below.
    - **The swing improves:** free to 80.2° down (was 55.7°), clear through 40°.
    - **Why not the 4th axis as it was.** Adam asked whether the swivels could be made as they were on the 4th axis. MakeraCAM's rotary carving always points the cutter at the axis, and the groove faces away from it. Indexed 3+1 in Fusion could reach it: about 60° and 110° tilts for the arms, a second mounting for the 12 o'clock band, a third at 45° for the corners. That is three fixtures for a delicate U and six indexed cuts, all for a face hidden against the case. Adam: "agreed then, straight-drop. i was mostly curious."
  - **The bosses are tapped through.** Adam: "couldnt we just cut through holes in the cup walls for the lug screws to engage? its easier for me to run a tap through those walls vs having a dead stop. thats just some finish work on the screws to match the depth of the interior cup wall so not to interfere with the movement."
    - **The bosses:** each 2.2 boss is drilled Ø1.25 right through (through the case's clearance hole, the back slid on, in the case's side setup), then tapped by hand with an M1.6 plug tap. No bottoming tap is needed.
    - **The screws:** they engage 2.1 and need 4.18 of thread past the shoulder (shell 2.08 + 2.1). Each is ground to end 0.1 short of the cup's inside face, which leaves 0.3 to Beta 2.
  - **The hour wheel window, narrowed** (Adam: "narrow it is"): a through window in the main plate (D1, cut `h38`, sketch K590), 3.9 x 8.0 at x −18.55 to −14.65. It's the worm's window mirrored, with its inner edge held 0.6 off the hour bearing's seat.
    - **What it shows:** from the dial side, the hour wheel's teeth turning, about as much as the full-width version would have (6.8 vs 6.9 mm²).
    - **What it leaves:** 4.1 of plate to the outline, and it barely touches the top plate's well (the shifted version left 2.4 and cut 13.6 mm² of the well).
    - **Resolve:** it resolves through every floor, as the worm's window does.
  - **Checks:** everything 0 (lugs, strap, crown 0.87 to the knuckles, back, screws against the case and the movement); up stop 19.6°.
  - **Production check:**
    - **Case:** 3 setups, thinnest wall 0.9 (the crystal's ledge, by design).
    - **Swivels:** 3 setups; the inside face moved to the flipped setup.
    - **Back:** a cup from 1/2". Its 13 sharp edges are the pill's own rim at the joint (59.5°, the matching case edge 120.5°, finished together) and the crown tongue's sides (64°). The 0.05 "thin wall" the check reports is that rim measured near its tip.
    - **New tools:** the Ø1/8" ball and an M1.6 plug tap.
  - **Sim:** VER 18. Loaded into Adam's tab with P1 and P2 kept, P2 answered "made", locks carried (backup: `scenes/autosave-before-v3-3-drop-20261128-123906.json`). Sheet re-rendered: `exports/v3-3/v3-3-closure-sections.png`.

- **v3.3's hinge screws piloted into the case (2026-11-28).**
  - **The question.** Adam: "could/should we increase the diameter to the shoulder screws? ... if they are currently weak, or if their size actually improves the swivel." The answer (rough estimates):
    - **The steel isn't weak:** a Ø2 shoulder takes about 800 N in shear.
    - **The delrin bore** in the arm (Ø2 x 1.4) dents at about 85 N a screw and yields near 280 N.
    - **What the small size buys** is the look (watch screw-bar scale), not the feel: the swing's smoothness is the bore fit and the 0.05 end float.
  - **The real weak spot was play at the shoulder's end.** It sat in a Ø2.2 spot face 0.46 deep, 0.1 of play all round, and the thread crossed a Ø1.8 clearance hole. Under a strap's pull the screw tipped in the boss's delrin threads before the case caught it, which loosens and wears the thread.
  - **A sourcing miss.** The stocked Ø2 / M1.6 screws carry 3.2 of thread, and the design needed 4.18.
  - **Adam: keep the Ø2.** The fix is a pilot, not a bigger screw:
    - **The screw:** McMaster 90270A216, the 3 mm sibling of the 90270A214 the design named. Ø2 x 3.0 shoulder (−0.025/0), M1.6 x 0.35 x 3.2 thread, slotted head Ø3 x 1.0, 18-8 stainless. The listing was checked 2026-11-28.
    - **The socket:** the head stays where it was. The extra 1.0 of shoulder runs into a snug Ø2.03 socket, 1.46 deep at the centre (0.015 of play a side), so the pull goes arm → shoulder → case and the thread only clamps.
    - **The thread:** the stock 3.2 crosses the 1.08 of shell left under the shoulder and takes 2.07 of the boss. It ends 0.13 short of the cup's inside face (0.33 from Beta 2), so no grinding.
    - **The cost:** the shell under the shoulder's end is 1.08 (was 2.08). It's only squeezed between the shoulder and the boss.
  - **Production:** the socket is cut in the case's side setup with the 1.5 flat end mill in a helix. Size it on the fit coupon first.
  - **Checks (rebuilt):** every fit 0 (screws vs case, movement and swivels); down-free 80.2°, up stop 19.62°, crown 0.87 to the knuckles, all unchanged. The production plan is unchanged apart from the socket and the screw line.
  - **Sim:** VER 19. Loaded into Adam's tab with both pins (and their replies) and the locks carried; backup `scenes/autosave-before-v3-3-pilot-20261128-142959.json`.
  - **Metal later** (Adam: v3.3 is "the final boss" in delrin; then start over in metal, aluminum or brass). In metal the same hinge is a daily-wear hinge:
    - **Strength:** the M1.6 thread strips at about 1,300 N in aluminum or brass (delrin about 400), so it can be tightened fully and stays tight. Use Loctite 222.
    - **The swivel bearing:** brass on the steel shoulder is the classic clock-pivot pair. Bare aluminum wears and galls, so hard-anodize it.
    - **Weight** of case, back and swivels: delrin 19 g, aluminum 36 g, brass 114 g.
    - **Skin:** C360 brass tarnishes and carries about 3% lead, so plate it, use lead-free brass or bronze, or make the back from another metal.
    - **Fits:** every fit is tuned for delrin (crystal press, 0.05 sleeve fit, 2.05 bore), so re-cut the fit coupon in the metal first.
    - **Water:** no gasket, so it's dust-proof, not water-tight. The sleeve's slip fit is where an O-ring groove would go.
    - **In delrin**, the first thing to give is probably the spring bars' Ø0.8 tips in their Ø0.85 holes (roughly 50–150 N a bar), not the hinge.
- **v3.3's case on the 4th axis: one chucking, no flip (2026-11-28).**
  - **Adam's idea** (workholding, "no experience, just an engineer's brain"):
    - Square the blocks and drill the four hinge holes first on the 4th axis, as the datum for everything.
    - Then a jig on the flat bed centres each part with pins in those holes from the sides.
    - Insides first, then seat each part into nests made like it for the flip.
  - **Kept:** datum first, and the hinge holes are the right datum. They're where case, swivel and back meet, and the hinge line sits exactly on the pill's equator (z 3.19), the seam a flip has to blend. Inside-first with nests cut in place is real practice.
  - **Refined for delrin:**
    - Put the locating pins in Ø3 dowel bores in the waste, coaxial with the hinge holes. The real holes are the snug Ø2.03 socket and Ø1.25 tap holes.
    - Pins locate; clamps on the waste corners hold. Side pins would bend the 0.9–1.08 walls once the cavity is cut, and tape barely sticks to delrin.
  - **Then the bigger option, which Adam took** ("this takes so much hassle off this project"): the case never comes off the rotary. `tools/v3/rotary.py` draws it and checks it:
    - The hinge line is the rotary's axis, so the pill's round is centred on it.
    - A 60 x 82 blank of 3/4" delrin keeps a 1/2" square handle at the 6 (13 in the K02-50's jaws) and the 12 (on the tailstock's centre). That leaves 15 between the case and the jaws and 12 to the handle's end, so the spindle has room at the case's ends.
    - The blank swings Ø63 (the case Ø55.4) in the Ø92 envelope and uses 69 of its 200.
    - **The order:**
      - Prep on the flat bed: the handles.
      - Locked at 90°/270°: the hinge sockets, into the blank's flat sides (2.98 of the 4.44 is waste).
      - Locked at 180°, then 0°: rough the insides.
      - Rotation relief: rough, then finish the whole outside with the 1/8" ball in one continuous pass, so there's no seam.
      - Finish the insides last.
      - Neck the handles to Ø3 behind the swivels, snip, sand.
    - **Reach:** the relief covers 56.0% of the case (the whole outside). Locked 0°/180° covers 42.7% (the insides) and 90°/270° 1.3% (the sockets). Nothing is unreached.
    - **Steep for the relief:** 17.4% of the case is steep to it and gets cut by the ball's flank, 71% of that at the 12 and 6 ends round the handles. Raster the finish along the axis there, so those walls are cut down the pass rather than terraced.
  - **Open before a cut:**
    - Whether MakeraCAM runs plain pocket jobs at a locked angle in a 4th-axis setup. Its 4-axis mode is rotation relief only; Fusion's Makera post indexes A.
    - The relief needs a CAM model with the openings filled, or it dives into them.
    - Whether the Air's kit includes the tailstock (a review says it does).
    - The K02-50's grip range (unpublished; a 1/2" square is well inside it).
    - First, a scrap test: drill at 90°/270°, pocket from 0°/180°, and measure how well they line up.
  - **The back** (Adam: "Yes, the back") uses the same blank, the same handles and the same axis as the case.
    - Both parts are modelled in the watch's own frame, so the back's tap holes sit on the line of the case's sockets, and one hole program drills both.
    - It's 11.26 tall: 1.07 above the blank's bottom, with 6.7 of waste over its sleeve. That's the price of one prep for both blanks.
    - **No turning pass:** every face of the back looks up or down. Locked 0° reaches 66.5% (the sleeve, the bosses, the joint face, the cup's inside, the tongue). Locked 180° reaches 33.0% (the cup's outside; its steepest is the 59.5° at the rim). Locked 90°/270° reaches 0.56% (the four Ø1.25 tap holes). Nothing is unreached.
    - **The order:**
      - Locked 0°: face, rough, finish.
      - Then the tap holes, after the sleeve's outside, so the drill meets the boss's face rather than 5.6 of waste.
      - Then locked 180°.
      - Neck to Ø4 at the sleeve's ends (y ±17.79, hidden inside the case; sand flush, since proud would bind in the 0.05 slip fit), snip.
      - Tap M1.6 by hand, then try it on the case.
    - Cutting its outside screwed onto the case would make the seam flush by construction, but the screw heads sit in the cutter's path. With both outsides cut on the same hinge line, the seam should meet within the rotary's accuracy anyway.
    - Sim: "v3.3 · the back on the 4th axis". Sheet: `exports/v3-3/v3-3-rotary-back-sheet.png`. Backup `scenes/autosave-before-v3-3-rotary-back-20261128-165203.json`.
  - **H-88** fits the rotary too: its parts are 54.5 wide and under 9 thick, swinging about Ø56. But it's faceted and flat-faced, so its parts sit well in simple 2.5D nests on the flat bed, as Adam guessed. The pill has no flat face anywhere outside, which is why the rotary suits it.
  - **Sim:** a new project, "v3.3 · the case on the 4th axis": the chuck, handles, glass blank, case, tailstock, a 1/8" ball for scale, and the envelope (hidden at start).
    - Rotary (A) on the chuck turns everything held. The sim's hinges can now carry a label.
    - Adam's v3.3 scene is kept under Project → Open (backup `scenes/autosave-before-v3-3-rotary-20261128-163206.json`).
    - Sheet: `exports/v3-3/v3-3-rotary-sheet.png`.
- **v3.3's calibre signed (2026-11-28).**
  - **Context:** Adam may favour this cushion calibre for production, and may re-host H-88 around it. Without its dial plate, Hemistich is a skeleton display, so the front's marks are the labels you see. The back is for a clear caseback, and for people who hold the bare movement.
  - **How he got there:** "i can design a whole fucking watch and get hung up on the words on the movement." He traced the boxes himself (pins P3–P9) and picked the front words. The back was left to me ("let you get creative... its for fun").
  - **Front (D5, the top plate):**
    - **BSPK** follows the hour disc's round at 12, its near edge 1.0 off the disc's rim, 1.0 tall (Adam's third pass: "at the 12 oclock on the hour disc.. like 1mm distance from the disc").
    - **MAKER MADE** follows it at 6, the same 1.0 off, 0.6 tall, read from inside so it stands upright.
    - Both sit on the top plate's flat, clear of the hour bridge, the pockets and the screws' counterbores.
  - **Back (D1's untouched wrist face):**
    - **His words ring the four bearings,** one phrase each, in place of plain chaton rings. They sit 0.35 off each bore, in letters 0.65 tall, clockwise from 12:
      - IDEAS DESERVE PROTOTYPES (the second intermediate, top centre).
      - ZERO HZ · NO PAT. PENDING (the first intermediate).
      - 5 BEARINGS · UNADJUSTED (the hour arbor; 0.21 from the hour wheel window).
      - HAND SET · MAKER MADE · USA (the transfer arbor).
    - **In his zone P5:** BSPK / No. 001. In his third pass CALIBRE 01 became No. 001 and POM went, so P7 is clear.
    - **Checks:** every mark is checked clear of each hole through that face and of the others.
  - **The first pass was too much.** The rim motto, the logo, MMXXVI, DRAWN IN BSPK STUDIO, double rings and USA on the front. Adam: "a bit like a taylor swift fan's $13 tattoo collection... the perimeter is the appealing words, but they would be hidden when in a case... perimeter around the worm window, or the bearings is what i meant." **Lesson:** a movement's marks want restraint and need to sit where the case leaves them visible.
  - **Honest numbers:** Adam wrote "8 Bearings". The model has 5 (four flanged, one plain on the hour arbor), so it says 5 until his build says otherwise. "No Htz" became ZERO HZ.
  - **Built:** `calibre_marks()` in `tools/v3/project.py`.
  - **Sim:**
    - The engraving gained text along a path (`pathtext`: fitted round a loop, or centred on a point; `ccw` reads it from inside) and rings (`circle`).
    - The back view now turns the watch over side to side, as a caseback is read (12 up, the crown left), so back engravings, H-88's logo included, read the right way.
    - `mechanism.js` loads with a cache-buster (now `?v=3`).
    - Adam's nine pins are answered in place. Backups: `scenes/autosave-before-calibre-marks-20261128-183308.json`, `scenes/autosave-before-calibre-marks-v2-20261128-185812.json`, `scenes/autosave-before-calibre-marks-v3-20261128-190448.json`.
  - **Open:** "HEMISTICH" small at the centre of the case's back, to name the watch. H-88's back plate already carries the shield logo at its centre (60% of its height). On a clear back that logo would hide the engraved calibre, and the calibre's back now carries the logo anyway.
- **v3.3's NE arm bridged (2026-11-28).**
  - **The problem.** Adam: "a floating arm over the crown arbor... feels like a fragile part now that we disconnected the NE plates NE arm". The NE plate's window over the crown arbor wheel left a 0.46–0.76 wall at the plate's east edge, under the 0.6 the resolver keeps, so the wall was taken down. That left the arm (1.2 wide, 1.69 thick over the wheel) hanging about 15 mm from its west end.
  - **His notes.** Written in Claude's scratch tab by mistake, then moved into his scene as P10–P15. Two routes: close the window's thin wall (P11/P12), or grow the plate over the stem onto the secondary plate with a screw (P13–P15).
  - **The drawn-back proposal: both routes** (sketches K601–K604): the window 1.2 in; the NE plate grown over the stem to the minute bridge (+54 mm²); the transfer plate's corner given to it; one M1.6 screw into the secondary plate at (20.4, −2.9).
  - **His P16, and the decision.** P16, "what about just this?", was the bridge alone. Built that way ("simpler is usually better unless its for design... a clean bridge between the two parts... your call on thickness and profile"). The deciding fact: the ring covers everything east of x 20.24, so in the case it already clamps the arm's end and hides the window's east tip. The extension and screw would hold down what's already held. **K601 stays in these notes** in case the delrin part feels flexy in the hand.
  - **Built** (in `tools/v3/project.py`, the v3.3 plate edits):
    - **The window:** kept an even 1.2 from the NE plate's edge all round, the width the arm already had. Corners are rounded to the 0.5 cutter. Area 37.1 → 33.0 mm², the east wall 0.46 → 1.20. The arm is a closed frame round the window again: 1.2 wide and 1.69 thick, the bridge the same. The top face is untouched.
    - **The transfer plate's corner** north and east of the minute bridge's well: cut off from the plate's top by the well, it stood as a 7.4 mm² island, and the resolver lowers islands under 40 mm² (`tools/plates/resolve.py`, TOWER_A). That was the ledge at P15, and it's deleted ("delete this ledge from this part").
    - **The secondary plate's recess** for the transfer plate, re-cut to follow, so that spot is the same flat (4.6) as the space over the stem (P14). P10's step is covered by the whole arm.
  - **Checked in the sim by ray:** the bridge, P10, P11 and P12 are solid NE plate at 7.45; P14 and P15 are both the secondary plate's flat at 4.6. The transfer plate now resolves with 0 islands (0.53 mm² of hairline, was 7.76).
  - **Also in the notes:** the NE plate's one remaining "island" is underneath. The strip beyond the wheel's pocket is under 0.6 in plan, so it's milled to the pocket's depth. Nothing shows from the top.
  - **Sim:** pins P10–P16 answered; the proposal sketches removed. Backup `scenes/autosave-before-ne-bridge-20261128-195000.json`.
- **v3.3's calibre: house cleaning (2026-11-28).** Adam: "i went diffing in the calibre and found some mods... little well deserved house cleaning... this thing is getting better and better!" He pinned ten spots (P17–P26), written in Claude's scratch tab and moved into his scene. "yes, do them all." All are built in the v3.3 plate edits in `tools/v3/project.py`:
  - **P25/P26, an uneven floor under the transfer arbor.** Two main-plate pockets met with floors 6 µm apart (the transfer pinion's 6.7437, the first intermediate wheel's 6.75). Now one floor at 6.75; the main plate resolves with 14 floors, not 15.
  - **P23/P24, dents.** Twelve "strips lowered into the floor", left in the secondary plate by an older pass, are deleted. P23's spot is now under the NE plate's root. P24's wedge (where the transfer wheel's pocket meets the minute bridge's edge) was too thin to stand and the resolver would lower it into a shelf, so it's sunk into the pocket. Five more visible slivers of the secondary plate under 0.6 got the same treatment: no shelves of the secondary plate are left.
  - **P19, the bridge repair "joined at an angle".** The window's edge is now kept at least 1.2 from the NE plate's edge by a smooth maximum (C1, eased over 0.8 of wall, a few mm of edge), so it bends into the frame. Window 37.1 → 31.7 mm².
  - **P18, a step at the NE arm's tip.** The NE plate now runs to the movement's edge there.
  - **P18, the recesses.** The secondary plate's recesses for the NE and transfer plates are re-cut to each plate plus 0.05 (the fit).
  - **P21/P22.** P22 wasn't the NE plate's recess. It was a 14.3 mm² island of the secondary plate's top, boxed in by pockets, which the resolver lowers into a shelf. Adam's fix: the NE plate grows over it (+24 mm²), 0.3 clear of the minute pinion, its wheel pocket extended over the crown arbor's wheel. The thin finger it first left between two clearances is trimmed.
  - **P17, the minute bridge "should be supported".** 46 mm² spanned 1.26 above the secondary plate, which can't rise (1/8"). The transfer plate grows under it as its seat (5.86, +17.3 mm²) wherever nothing turns beneath; the transfer wheel, minute pinion and crown arbor wheel keep 0.3. Seated: 24 → 40 mm²; the rest spans the wheels.
  - **P20, the hour bridge.** The top plate's lowered arms pocket (5.56) ran 4.9 mm² under it, 0.3 below its seat. Raised to the seat under the bridge (+5.2 mm²).
  - **Checked, by a visible-surface height map of every plate's resolved shape and by ray in the sim:**
    - The visible recess floor is down from 16.3 to 2.5 mm². All of it is under the ring except 0.18 mm² between the minute bridge and the worm's window. That includes two seams where the top plate meets its neighbours, the natural gap between plates.
    - No shelves of the secondary plate are left.
    - Both bridges sit on their seats at 5.8625.
    - P18–P23 are solid NE plate at 7.45.
  - **The process fix: a marked scratch tab.** Adam wrote two batches of notes in Claude's scratch tab, which looks identical to his. Claude's scratch copy is now synced by `scratchpad/sync_scratch.py`, which adds a striped "CLAUDE'S SCRATCH COPY" banner and a "SCRATCH ·" tab title (in the copy only), and the scratch tab is closed after each check.
  - **Sim:** all 26 pins answered, locks kept. Backup `scenes/autosave-before-cleanup-20261128-203203.json`.
  - **Second round, P27–P47** (Adam: "a bunch more notes", in his own tab this time). Some of the first round was undone:
    - **The crown opening, restored (P34–P39).** Adam: "this wall originally followed a symetrical cut out... I liked that symetrical opening here over the crown and all these edits has lost that... look through the history".
      - It's Beta 2's own design: the NE plate's edge dips to a point at (19.4, +3.9) and rises to the edge at +5.0, and the transfer plate's corner mirrors it at −3.9 / −5.0.
      - The resolver had always lowered the transfer plate's half as a 7 mm² island (under its 40 mm²): the ledge pinned earlier, which the first round deleted (P15), and the first round also put a bump on the NE plate's tip (P18).
      - Now both are kept as drawn, mirrored to within 0.01–0.16, at full height. The fix is in the resolver: `tools/plates/resolve.py` takes a per-part island size (`towerA`, default 40). The transfer plate's is 5, since a raised rim on its own floor isn't a tower.
      - The secondary plate's is also 5, so its top inside the opening (boxed in by the plates' recesses, the worm's window and the edge) stays at 4.6: P34, P35's surroundings, P36 and P14 are one flat. P35 itself is under the NE plate's restored tip.
      - The crown arbor wheel's pocket stays where the wheel turns, even though Adam's P34 trace runs over it.
    - **The NE plate's root, to his trace (P28–P30):** "this peninsula would cover this profile of the peninsula below it... not including P29's overhanging nothing part". It covers just the secondary plate's island below (+14.4 mm²), with its joins filleted (R 0.6, no dent).
    - **The window's lip (P27):** its edge ran 0.1 inside the wheel's pocket below, leaving a sliver of ceiling in its wall. It now runs out to the pocket's edge there.
    - **Corners and wells (P31–P33, P43–P45):**
      - The top plate's 88° corner at the second intermediate's pad is rounded (R 0.8). The main plate's recess follows, and its thin wedge there sinks into the wheel's pocket.
      - Every recess under a plate is that plate plus its 0.05 fit, and each bridge's well is the bridge plus its 0.1 fit, all even offsets, so their edges follow.
    - **Floating traces (P40–P42):** the 12 deleted strips' sketches had been left behind and drew as floating outlines. They're deleted.
    - **Ridged walls (P46/P47).** The rebuilt outlines were dense, uneven straight steps that shaded as flat facets. Now they're even 0.2 steps, lightly smoothed between true corners; the sim blends wall normals within 35°, so the walls shade as one curve.
      - Smooth (spline) dots were tried first and made it worse: their 24 steps per dot snap to the resolver's 0.1 µm grid as zigzags.
      - The NE plate's resolved outline went to 8 zigzags (was 116 with splines, 6 before this round with long uneven segments). The rest sit in the window's cutter-rounded tips.
    - **Checked:**
      - The visible recess floor is 1.38 mm²: two seams and two specks, all under the ring, plus 0.18 mm² between the minute bridge and the worm's window.
      - Both bridges sit on their seats, there are no islands lowered in the secondary or transfer plates, and walls were checked by eye.
    - **Lesson** (saved to memory): when a tool's artifact mars a design feature, fix the tool's rule (here the per-part island size), not the feature.
    - **Sim:** all 47 pins answered. Backup `scenes/autosave-before-cleanup2-20261128-211435.json`.
  - **Third round, P48–P59: fixing the rules, not the corners.** Adam: "it looks like your rules keep crashing edges... maybe look into that rather than us chasing it every time we fix something and it breaks 6 more corners???" Twelve pins: "bad wall radius" ×7, "dent", "dented wall", "bad radius" ×2, and P58, the fourth pin on one ledge ("why for the love of god wont you raise the surface of this ledge to match p59").
    - **An edge check first** (`tools/plates/edgecheck.py`, now printed by every v3.3 build). It finds by rule what Adam pins on a resolved plate:
      - hooks: air the Ø0.5 can't reach;
      - thin: plate under 0.6 still standing;
      - ledges: one wall drawn twice a hair apart;
      - tapers (a ledge easing into the wall below) are counted but aren't flaws.
      - It flagged every spot pinned in this round and the last, plus about 130 nobody had found. Pushed v3.3 had 114 flaws (the resolver's own), and the first two rounds' hand patches took that to 155.
    - **The resolver's rule** (`tools/plates/resolve.py`, step 5, `legalize`). Steps 2–4 decided floor by floor, and the welds that make one wall across floors moved walls after the cutter check. So a corner was rounded on one floor and not the next, and flaps and spikes finer than the cutter were left where two floors' walls met.
      - Now the shop rules run once more on the finished floors, every floor alike: plate under minWall comes down (deepest floor first), then air the cutter can't reach goes back to plate (shallowest first), then any pinhole of air left behind is dropped.
      - Corners only change: on v3.3 no change is wider than 0.06 mm, and walls away from corners stay exact.
      - Flaws went from 54 hooks, 28 thin and 4 ledges to 0, 0 and 1. The one left is a 10 µm double wall on one corner of the main plate, at (−14.8, 3.9).
    - **The hand patches out** (`tools/v3/project.py`): the sinking of thin slivers from the first two rounds (P24, P31) is removed. Their mitred patches were what dented P48/P49. The resolver does that job now, on every floor.
    - **P58, the ledge: turned around.** It was a strip of the NE plate's recess (0.325 down), squeezed between the crown arbor wheel's pocket and the plate's edge from P58 up the NE edge. The NE plate really sits over it, which is why earlier passes kept it.
      - Now any part of a recess that would show as a strip under 1.0 wide stays at the secondary plate's top (4.6).
      - The plate above is relieved instead: the NE plate, milled from underneath anyway, takes a 0.325 relief over the strip plus its fit. That's two pieces, 5.8 mm².
      - P58, P10, P18 and P35 are now on the same 4.6 as P59 and P36.
    - **Checked:**
      - Every pinned spot was plotted floor by floor, before and after.
      - The plates were checked in 3D in pairs at every layer: no overlaps. The only overlap is the ring and the dial plate, which are alternates.
      - The plates were viewed alone in the scratch tab.
    - **Sim:** P48–P59 answered. Backup `scenes/autosave-before-edgefix-20261128-220254.json`.
  - **Fourth round, P60–P79.** Adam: "your fix, really fixed those corners! something caused those two ledges. check it all out and tell me what you see", then "Fix all five". Most of it traced back to rounds 2 and 3:
    - **Surface streaks (P67–P79).** Round 3's resolver step combined each floor whole with the next. Where two floors share a wall, their copies differ by a µm or two, so this re-cut every shared wall into µm zigzags. It also re-applied 2 µm arc-drawing noise as if it were a repair.
      - Now the step applies only the pieces it changes, each to the floors it reaches. Noise is anything under 6 µm wide or 1e-4 mm², and the cutter fill repeats up to three times.
      - Zigzag vertices on the five plates: 1,517 pushed, 5,002 after round 3, 1,329 now.
      - The jogs left (P72, P73, P77–P79) are sub-micron to few-micron, in short corners that were like that before round 3.
    - **The NE plate's relief (P60, P66).** Round 3 relieved the NE plate over every recess strip it raised on the secondary plate. Where a strip is under 0.6 wide the resolver lowers it again, so the relief there sat over nothing (P60 also sat over a bit nobody asked to raise).
      - Now only what stands is raised: the secondary plate's top there, opened by 0.32.
      - Two reliefs are left, 1.85 and 1.40 mm², at P58 and near the top of the NE edge (P66), each with a clean curved edge.
    - **One wall across plates (P61, P62)**, `tools/plates/stackwall.py`, run by the v3.3 build on the resolved stack. Where a plate's floor shows beside the plate sitting on it as a strip under 0.6 wide, thin all along, the lower plate's wall moves out to meet the edge above: the strip is cut down to the floor beside it. That applies only along the stretch where the far side drops away into a pocket or hole.
      - **Left alone:**
        - fit gaps, where the far side rises into a well's wall;
        - the floor in a joint between two plates side by side;
        - anything within 0.5 of the stack's outer edge, which is the case's fit.
      - **First tries went wrong.** It trenched the joint between the top and transfer plates, split one strip across six floors that the cutter couldn't reach (3 hooks, 4 ledges, and it never settled), and would have notched the main plate's outer edge.
      - **Fixed by:** requiring contact along the strip (at least 0.5 mm and three times its width), ignoring floors that touch it less than 15%, and the outer-edge margin.
      - **Now it settles in one pass with five cuts:** P62's two (the main plate's pockets out to the top plate's rounded corner), P61 (the secondary plate's inner edge cut back 0.08 to the NE plate's), the top of P58's NE strip, and a 6 o'clock strip.
      - Strips still showing are fit gaps, the joint, and the transfer plate set in from the SE outer edge under the ring.
    - **P76.** The window ease from P19 bent the window's edge from r 6 to r 2 and back within a millimetre, and the bend started and stopped abruptly. The ease is now a smoothstep-rate blend over 2.0. The tightest radius went from 0.62 to 1.91, and the sharpest change of bend from 36.6 to 1.8 /mm².
    - **P64/P65 (design).** Within Adam's trace, the transfer plate's edge strayed up to 0.57 off the transfer wheel's clearance circle (r 6.12, the secondary plate's pocket wall). It now follows the circle to within 0.01, at the bridge seat's height (5.86).
    - **P63:** not thin. It's the hour bridge's well wall, with 3.4 mm behind it and a 1.56 floor.
    - **Checked:**
      - edge check: 0 hooks, thin spots or ledges on every plate (60 tapers);
      - no overlaps between plates, except the ring and dial plate, which are alternates;
      - the pins, before and after, as plots;
      - the plates in the scratch tab;
      - build time 1:42.
    - **Sim:** P60–P79 answered. Backup `scenes/autosave-before-round4-20261128-231842.json`.
  - **P80/P81, the two ledges he meant** (Adam: "way way way better!!!!! these were the two ledges i described", with two photos from the side). Both are seats between stacked plates:
    - **P81: a relief over nothing.** The band along the top of the NE edge, raised for P58, was cut off from the rest of the secondary plate's top. The resolver lowers islands under 5 mm², so it came back down while the NE plate kept its relief: a 0.325 slot in the outer wall.
      - Now a strip is only raised if what stands is part of a piece of at least 5 mm². The one relief left is at P58 (1.3 mm²).
    - **P80: an overhang.** The NE plate's root (filleted for P30) reached 0.03–0.1 past what the secondary plate can hold up, since its thin finger comes down to the pocket floor. So the NE plate's edge hung over a slot.
      - `stackwall.find_overhangs` does the other half of one wall across plates: where a plate's edge sticks out past the plate under it by a strip under 0.6, along its own edge, it's trimmed back to the wall below.
      - It doesn't trim within 0.5 of the case edge, and it leaves bridges across pockets alone.
      - It trimmed the NE plate's root, plus four spots on the top plate, including a symmetric pair over the main plate's hour wheel window.
    - **Checked:**
      - a seat check: no relief over nothing;
      - the only overhangs left are two bridges across pockets, a 10 µm hairline under the NE window, and a speck at the case edge;
      - edge check: 0 hooks, thin spots or ledges;
      - no overlaps;
      - 1,364 zigzags;
      - sections cut through both pins.
    - **Sim:** P80 answered. P81 had already been removed in Adam's tab before the load; its text is kept in the scratchpad. Backup `scenes/autosave-before-p80-20261128-235002.json`.
  - **P81 again (2026-11-29), with a photo from inside the crown wheel's pocket.** The NE plate's arm tip hung about 0.1 past the end of the secondary plate's band, a lip over the pocket.
    - **What the trim rule missed.** It only looked along a plate's outer outline, and only trimmed with through cuts. Now it looks along every wall of a plate's underside and trims at the depth of the cut beside it (here the NE plate's wheel pocket, 1.4875 from underneath).
      - Trims are capped at slivers under 0.3 wide (`LIP`). The first try trimmed the secondary plate's 0.45 lip over the main plate's worm window: a 5 mm band through the plate by the crown opening.
      - Trims run right up to the case edge, since a trim only makes the upper plate smaller.
      - One wall and the trims run three rounds together, both found on the same plates, with 0.01 laps and 20 µm noise.
    - **What's left: the plates meet within 46 µm at that tip** (from about 0.1). Both plates are thin there (the band between the wheel's circle and the edge narrows below 0.6), and each plate's resolver rounds its own thin end.
      - Three ways to force one shared end were tried and dropped, each leaving new hooks and ledges elsewhere:
        - a final snap of the upper plate to the lower;
        - a shared end, rounded 0.33, cut into both plates (it also grabbed the wrong pairs and cut through three plates);
        - the band's thin end drawn into both crown pockets.
      - Exact shared ends need a resolver that rounds stacked plates together. That's the follow-up.
    - **Lesson:** when a fix keeps moving the flaw around, stop after a few tries, ship the clean state, and say what's left. Don't stack more machinery.
    - **Checked:**
      - edge check: 0 hooks, thin spots or ledges;
      - no overlaps;
      - zigzags 1,356;
      - the one relief-over-nothing left is the 46 µm at P81's tip.
    - **Sim:** P81 answered. Backup `scenes/autosave-before-p81b-20261129-002359.json`.
  - **Why P81 took two hours (2026-11-29).** Adam: "we build a whole movement minutes at a time... and end up spending two hours on a sub mm alignment of two walls that were previously aligned???" Measuring the saved versions found it in 15 minutes. In the pushed build the walls met within 2 µm. Two things in round 4 moved them:
    - the resolver's step 5 (legalize) rounds every thin tip again, each plate on its own;
    - round 4's new band end on the secondary plate didn't follow the NE arm's end.
    - A stack-aware attempt (the lower plate taking its edge from the plate above) got the tips to 11 µm, but brought back five flaws, one at P50. It was reverted.
  - **The NE plate redrawn (2026-11-29).** Adam: "in some cases i may need to 'accept' that your rules and resolvers are the answer... lets find a new design for the ne plate that has unique and quality design elements but doesnt compromise your rules and resolver... symmetry, even smooth transitions, continuous radius". He asked Claude to lead the design; "Build it", then "Load it".
    - **The finding.** P58 (pinned four times) and P81 are the two ends of one thin crescent. The crown arbor wheel's clearance circle (r 6.12) comes within 0.35–0.55 of the case from −14° to 58°. Both plates had a sliver there, and each plate's resolver rounded its own. The ring covers that whole crescent in the finished watch.
    - **The design: every edge is one radius from a wheel it serves.**
      - The arm keeps Beta 2's own line, a band round the minute arbor. Its lower edge measures r 9.78–9.81 and was left as drawn; the window's side is r 11.0, so the arm is 1.2 wide.
      - The window's outer edge is r 5.25 round the crown arbor wheel, framing it just inside its tips (5.82). Before, it wandered 5.26–6.11 ("the window doesnt match the radius of the gear it is framing").
      - The window is a crescent between the two arcs, symmetric about the line from the minute arbor to the crown arbor, both tips rounded 0.6 (half the arm). It went from 37.1 to 26.1 mm².
      - The rim is at least 1.2 everywhere, the arm's width.
      - Where the plate between the wheel's pocket and the case would be under 0.8, it opens to the case in the secondary plate and the NE plate's underside alike. It's one shape, its ends full rounds of 0.4, rounder than the resolver's own 0.3, so the resolver has nothing to round.
    - **Lesson:** a corner that keeps fighting the rules is usually a design that fights them. Draw it from shapes the resolver leaves as they are (constant widths, rounds of at least minWall/2, one curve per shared wall), and the rules have nothing to settle.
    - **Checked:**
      - edge check: 0 hooks, thin spots or ledges (56 tapers, was 58);
      - no overlaps, apart from the ring and dial-plate alternates;
      - zigzags 1,370 (was 1,356; pushed 1,517);
      - P81's tip within 3 µm;
      - the NE plate's slot and the gap under its relief are both gone.
      - The stack rules settle in two rounds, with no cuts at P81.
    - **Sim:** P81, P58 and P76 answered. Backup `scenes/autosave-before-ne-redesign-20261129-083839.json`.

### v4 · the wedge (started 2026-11-29)

A case for Adam's GFL-2826 "faux centre tourbillon", a bought movement with its own hands and no dial. He gave four AI renders of his concept and asked Claude to lead the geometry and parts while he pins: "v4 is a good example of all the things we have worked towards in the sim and a great test of our partnership".

- **His brief:**
  - "this case is wedge shaped... a bit deep at its epicenter to host the... movement. it has a arched case back for comfort... the wedge... positions the viewing angle of the dial face to be more aligned with the viewers line of site. the ulna side of the wrist is smaller than the radius."
  - "wedge is thin at 6 and thicker at 12 and then angles back down off the back of the case."
  - Swivel lugs with no crossbar: each pair is joined only by a solid screw bar through the strap.
  - Strap 24 mm; crown at 3. The knob in the renders sits on the 9 side and is ignored.
  - "this is about case design, and making a seat for a pre existing movement."
- **First pass** (`tools/v4/`: `params.py`, `model.py` in CadQuery, `project.py`; sim project `v4`). Built wheels-first from the start.
  - **Frame:** one piece, the wedge, 33 x 44 at 6°. Its ends are solid, where the lugs' shoulder screws thread in and the back's four screws come up.
  - **Bezel:** the crystal's frame plus two knurled end caps. The slopes fall at 50° off both ends, all the way to the back at 12. Its four screws, square to the slopes, are the render's red (9) and blue (3) jewels, so the jewels hold the crystal.
  - **Crystal:** 1.5 acrylic.
  - **Dial collar:** a flange on the movement's rim and a wall up to the crystal. The movement loads from the front, and the crystal holds it down through the collar.
  - **Back pod:** arched R 55 around the 3-9 axis, so the 4th axis turns it. The arch's low point is 5.8 toward 6, so the movement's flat back clears it evenly: measured at least 1.42 along the centre, 1.2 at the rim. The crown runs through its wall at 3.
  - **Lugs:** four arms on McMaster 90270A216 shoulder screws (v3.3's hinge screw). Each bows out and down, and steps in past the case's end to the strap's edge. Each pair is joined by the eBay screw pin (item 147295604740) in the 30 mm size.
  - **Side panels:** trapezoids in the flanks, delrin now, carbon fibre later.
- **Checked:**
  - nothing overlaps;
  - the movement, crown and screws are clear;
  - the lugs swing 55° (12) and 40° (6) toward the wrist, stopping on the pod's ends;
  - 56.2 lug to lug, 39.3 over the arms, 17.2 thick at the centre (19.0 at the 12 edge, 15.4 at the 6).
- **Fixed on the way:**
  - the collar and pod overlapped, because the well wasn't cut in the pod;
  - the back screws at 6 clipped the collar, since the wedge shifts the well toward 6;
  - the arms' inward step caught the frame's end at 17° of swing;
  - reusing the frame's cavity cut a hole through the back.
- **Waiting on Adam:**
  - the movement's real numbers: base height, stem height, cage, bridge and hand heights, and how it is held. All are placeholders now.
  - his pins.
- **v4.1: the profile redrawn from Adam's traces** (same day). Adam: "thats parts on the table... but the profile is pretty far off". Then, after Claude traced the render: "your scratches still dont seem to trace the profile. i traced some stuff on the sim".
  - **His four traces** (saved as `scenes/v4-adam-traces-P1-P4.json`): P1 "side", P2/P3 "lug", P4 "maybe a larger profile if necessary". He drew them from a low side camera much like the render's. Projected back to his camera, they read directly.
  - **What Claude had misread:** the back arches UP over the wrist ("arched case back for comfort around the wrist"). v4.0 had copied the render's convex pod. The head's lower edge arches with it, the lugs are quarter rings that carry the arch on down around the wrist, and the head is taller.
  - **P4 is the size the movement needs.** Its flat back must sit above the top of the arch, which puts the top over the movement at 19.7.
  - **Built:**
    - the underside arch R 87.7 (apex 3.66) and the head's lower edge R 78.1 (apex 7.63), both fitted to his points;
    - the dial at 12°, a peak of 23.15, a 28° slope off 12, upright ends at 6 (15.5) and 12; the head 52.5 long and 33 wide;
    - the back as a curved band between the two arches;
    - the crown out through the head's flank and the 3 side's panel;
    - flat quarter-ring arms from pivots at the head's lower corners, so the strap meets them 33 wide. The pins are about 39 long: a longer screw pin, or a tube cut to length with the same screws.
  - **Checked:**
    - nothing overlaps;
    - the back is 1.2 under the movement (measured);
    - 65.2 lug to lug, 16.3 thick over the movement;
    - the lugs swing past 90° without touching the case, so the wrist and strap set the angle.
  - **Compared in his own camera view:** the head follows P4, the arches follow P1's and P4's bottoms, and the arms sit on P2/P3.
  - **Sim:** P1–P4 answered. Backup `scenes/autosave-before-v41-20261129-122004.json`.
- **v4.2: Adam's proportions** (traces P5–P10, `scenes/v4-adam-traces-P5-P10.json`). Adam: "damn this is much better. certainly the right starting point... these adjustments are about proportions... ignore the movement for now and we will see where the design creates conflict."
  - **P10, the case profile:**
    - the top falls 17° (was 12°) from the peak (13.2, 22.65) to a lower 6 end at 11.87, so the crystal turns more toward the wearer;
    - the slope off 12 stays at 29°, to 13.45 at the 12 end;
    - the underside is two arcs meeting level at (7.5, 5.15): R 86 toward 6 and R 45 toward 12. The wrist falls away faster on the ulna side. The fit is within 0.43 mm rms of his points;
    - the head's lower edge uses the same arcs, 3.0 in (concentric).
  - **P6, P7:** the bottom corners are R 2.5, tangent to the end and the underside. They are cut as one circle from the back and the head, since at 12 the back is shallower than the radius.
  - **P5:** the 6 pivot moved out to 2.0 from the end face, which leaves 2 mm of case around the shoulder screw.
  - **P8, P9: crescent lugs.**
    - Each top edge is one arc, R 14 (his fits were 14.8 and 13.5), meeting the case's end face 2.8 under the top at both ends. That is "material above the front and back lugs... similar".
    - Each bottom edge is the underside's arc carried on, then a tighter wrist arc past the end, tangent to it: R 6.2 at 6, R 13.8 at 12.
    - The inner end is a circle around the pivot (R 6), the tip a circle around the strap pin (R 2.2).
    - 69.8 lug to lug.
  - **The movement clash, as Adam expected and set aside:** under the lower, steeper crystal, the movement's back would sit 2.69 below the underside (it needs 1.2 above): 478 mm³ inside the back. The collar dips 45 mm³ into the back with it, and the stem sits on the seam. The back keeps a 1.2 skin, so the clash shows as an overlap, not a hole.
  - **Fixed on the way:** a corner radius larger than the 12 end of the back turned the back's solid inside out, and the overlap check then reported nonsense. Solids are now checked for valid, positive volume.
  - **Compared with his traces from his camera:** the profile lands on P10, the corners on P6/P7 and the lugs on P8/P9; the 12 tip is about 1 mm short.
  - **Sim:** P5–P10 answered. Backup `scenes/autosave-before-v42-20261129-125914.json`.
- **The movement removed** (same day). Adam: "lets delete this movement from the project. its just too tall. i will pick another. we can continue wth the case and let the available measuremnts deciede the movments available envelope."
  - Removed: the GFL-2826 and the parts that were its own, the dial collar (it sat on its rim) and the crown (it sat at its stem). Both come back sized to the next movement.
  - The dial frame now starts at the crystal's underside, so the case no longer depends on a movement.
  - **The envelope** (`params.envelope`, the glass block D7 in the sim): a movement's dial sits square to the crystal, 0.35 under it, with the back's 1.2 skin under it, inside the well. Tallest movement, dial to back with its hands:

    | Diameter | Ø20 | Ø22 | Ø24 | Ø25.6 | Ø26 | Ø26.4 (the well's width) |
    |---|---|---|---|---|---|---|
    | Height | 8.87 | 8.58 | 8.34 | 8.17 | 8.14 | 8.10 |

    The deepest room sits about 2 toward 12 of the crystal's centre, because the back's arch peaks on that side.
  - Thinning the walls behind the side panels from 2.2 to 1.6 takes Ø27.4 at about 8.0, the NH35 family's diameter. At 1.0 the well takes Ø28.8 at 7.9.
  - Backup `scenes/autosave-before-v42-nomovement-20261129-130558.json`.
- **The wrist itself** (same day; data in `tools/v4/anatomy/`). Adam: "a standard mans wrist has a circumference of 7.5 inches... the radius bone side is larger than the ulna side creating a kind of egg shaped wrist profile... this watch concept really corrects what the anatomy doesnt offer."
  - **Sources:**
    - Kamolz et al. 2004, healthy wrists: 5.6 wide x 3.8 deep at the crease, a ratio of 0.68;
    - ANSUR II: the mean man's wrist girth is 17.6 cm;
    - CDC: men's wrist breadth is 5.9 cm;
    - Gray's Anatomy Fig. 421, a section across the ends of the radius and ulna, traced from its pixels.
  - **At 7.5 in** (0.68 deep):
    - the back of the wrist peaks 4–5 mm toward the ulna;
    - over the case's span it falls as R 69 toward the radius (6) and R 45 toward the ulna (12): Adam's eye-drawn P10 was R 86 and R 45;
    - it turns down around the edges as R 19 (radial) and R 17 (ulnar);
    - 26 mm out from the peak the ulnar side is 9.2 down and the radial side 3.8: the drop-off the wedge corrects.
  - Gray's drawing is rounder than real wrists. Measured widths and girths imply a squarer section, about 63.9 x 43.3 with R 14 corners at 7.5 in.
  - **v4.2 on that wrist:** its ulnar half follows the skin, and its radial half floats up to about 2.5 off it.
  - **Proposed (v4.3), first draft:**
    - the underside on the wrist's arcs (R 69 / R 45);
    - bean lugs: a big circle at the case pivot (R 4), a slightly smaller one at the strap pin (R 3), the inner edge concentric with the wrist's edge (+1.2), and the outer edge tangent to both.
  - **Six sections** (Adam's five carpal sections plus Gray 421; "several of the images are upside down of each other").
    - All are oriented alike and scaled to 7.5 in. The carpal-tunnel graphic is drawn in perspective and used for asymmetry only. The histology section was first read mirrored and then corrected by its thenar block.
    - **All agree:** the peak sits toward the ulna (carpal median 4.6, watch level 5.7), the ulnar side falls faster, and the radial side is flatter and reaches further.
    - **Measured:**
      - back of the wrist: R 49–53 radial and R 36–39 ulnar (carpal), R 76 / R 44 (watch level);
      - shoulders, where the lugs wrap: R 26 / R 25 (carpal), R 19 / R 18 (watch level). They are alike on both sides, so the lugs can be one shape, mirrored.
    - **Design wrist:** the back R 75 / R 44, shoulders R 20.
    - **Proposed beans:**
      - identical, mirrored; R 3.5 at the case and R 2.8 at the strap;
      - the inner edge concentric with the shoulder (R 21.2, 1.2 off the skin), the outer edge R 37.2, a 48° span;
      - the pivots move 1.6 (6) and 0.3 (12) from v4.2's.
    - Data and scripts are in `tools/v4/anatomy/`.
- **v4.3: the case on the wrist** (same day). Adam: "what we really need is a general curve for the arch back case shape and getting continuity to the lugs from the case and onto the wrist. also using the 7.5\" wrist to give us a m-l measurement to make sure the case is sized appropriately"; on the go, "yeah, lets start there".
  - **The underside is the design wrist:** shoulder R 20, back R 75 (6), back R 44 (12), shoulder R 20, all tangent, one curve. The case touches it all along; the back's top is the same curve 3.0 up (truly concentric now; v4.2's seam arcs were tighter, not concentric).
  - **The head's ends** sit where the wrist has fallen 6.4 below its peak, level with each other (`D_END`). v4.2's traced ends were already at 6.5 and 6.3 on it: Adam's 51.85 head turned out to be sized to the wrist. Its ends now wrap the start of the shoulders, so the end faces are taller: 13.17 at 6 (was 11.96) and 14.62 at 12 (was 14.21).
  - **Beans** (`R1`, `R2`, `PIV_IN`, `TIP_IN`, `BAND` in `params.py`): a lobe R 5 round the pivot (concentric, so it never moves against the case as the lug swings) and R 4 round the strap pin, both resting on the curve, so the bean's underside is the curve carried on round the shoulder; its back one arc round both lobes, `BAND` (2.2) under the case's top at each end face (Adam's "material above the front and back lugs... similar"). The backs come out R 19.6 (6, about the shoulder's own) and R 11.2 (12, fuller to meet the taller 12 end).
  - **Sizing against the wrist (M-L 69.0 on the design wrist):** the pins sit where each tip comes to 1.0 inside the wrist's widest point, so seen from above nothing hangs past it. Lug to lug 67.0 (v4.2 was 69.8, its 12 tip 1.6 past the wrist). The head nearly fills the back of the wrist, which leaves the lugs about 9 mm of shoulder a side.
  - **Moved for room:** the pivots to 5.0 in from the ends (their screws' threads reach x 12.2); the bezel's jewel screws from x 14.6 to 10.5, clear of them (new check: walls under 0.6 round the shoulder screws: none).
  - **Movement room grew:** Ø26 8.41 (was 8.14); Ø27.4 at about 8.35 if the well widens to 27.8.
  - **The finding to pin:** on three of the five sections the case rests on its middle; on Netter's and Gray's (fuller on the radial side) it rocks on its 6 end with 3.6 and 2.1 under the peak. The radial side varies most between wrists. Edge relief toward 6 (a flatter 6 side than the design wrist) would make it rest on its middle on all of them; that is Adam's call.
  - **Sim:** v4.3 loaded with P1–P10 kept. Backup `scenes/autosave-before-v43-20261129-141513.json`. Drawing: v4.3 dimensioned, v4.2 dashed behind it.
- **v4.4 to v4.16: the wedge shaped in scratch, then brought over** (same day, 2026-11-29; built on Claude's scratch copy, localhost:8770, until Adam had the profile right).
  Adam: "lets stay in scratch until i have the profile right", then "the proprtions of the rest is looking good. lets rebuild it in the sim".
  - **Profile:** these came from Adam's pins P11–P18, each made exact and drawn back beside his trace before it was built.
    - v4.4 / P11: the 6 side flatter.
    - v4.6 / P13: the 6 end 3.7 longer.
    - v4.7 / P14: a new underside (R 121 / R 30, Gray's watch-level shape), with R 2.0 top corners.
    - v4.15 / P16–P17: a nose between the 6 lugs, angled back at its corners, its front leaning in 11.8°.
    - v4.15 / P18: the glass 2 mm toward 6.
  - **Lugs:** the moves came from Adam dragging the lugs in the sim and from his words.
    - Pivots midway up the case, 4.0 in from each end.
    - The 6 and 12 lugs are twins: 20.5 long, lobes R 4.0 / 3.5, underside R 20, back R 23.1.
    - The arms are 7.0 thick (the extra 4.0 toward the middle), so the band between them is 25.3, which suits a 24 mm strap.
  - **Wheel wells:** the arms swing in wheel wells cut into the case, which make the stops:
    - none upward at rest;
    - downward, "that line cant pass vertical": the line through each lug's two holes stops vertical (6: 42.2°, 12: 37.6°);
    - rims rounded R 1.5 / 1.25 low and R 0.5 high.
  - **Case:** 35 wide with the back flush ("all walls congruent"); 58.4 long with the nose; 22.65 at the peak.
    - The head and back are one body, split at the seam, so every round runs across it.
    - The side panels follow the frame's side face. Their old top had poked up to 3.3 above the 12 slope; that's fixed, and checked now.
  - **Sim:**
    - CAD parts now move with the arrows, each part alone (they had silently failed before).
    - A Notes on/off switch (N) clears the marks for drawing.
    - Lug-profile work is still open: "i dont know where to go on the lugs final shape".
  - **Backup:** `scenes/autosave-before-v416-20261129-220120.json` (v4.3, P1–P10).
- **v4.17: the mess swept** (same day, 2026-11-29). Adam: "there are lots of rough edges, remnants, and other mess that needs resolving", then "Sweep the mess".
  - **How it was found:** every STEP was scanned for tiny faces, thin faces (under 0.1 wide on average) and edges under 0.05, and each end was looked at in the sim.
  - **Wheel wells:** the rim rounds had been traced from a raster mask, which left stair-stepped walls and thousands of tiny faces. They are exact tangent fillets now. The 6 well's top rim is gone: that corner lies on the nose's chamfer, and its old round left a spike there.
  - **Side panels:** the outline had come from the same raster. It is exact now: arcs about the pivots, the seam's curve, and the bezel's line, with R 1.0 corners.
  - **Bezel:** its 6 cap was still a box keyed to the old 6 end. It stepped across both 6 wells and left a 0.7 sliver each side of the nose.
    - Toward 6 the seam is now the crystal's plane, turned down 1.0° so that it crosses the nose's front 0.2 under the top round.
    - On the plane itself it was 0.06 under the round (a sliver). On the round's tangent it left slivers at the nose's corners, and 0.5 down it grazed the wells' top corners.
    - The 12 cap stays 3.0 under the slope. At 2.0 it grazed the 12 wells' corners.
    - No seam can clear the 6 wells: the lugs come within 1.8 of the top there, and the crystal's plane is 2.06 down. So the seam crosses the wells' tops at both ends, cleanly.
  - **Lug arms:** the outline is rounded before the seats are cut, so the 0.5 strap-pin seat keeps its wall. The round had left 0.1 of it.
  - **The 6 jewel screws:** halfway between the glass and the nose's top round.
  - **The 6 back screws:** v4.15 moved them to y -24.5, where their seats sat mostly on the nose's bottom round.
    - They are now at -19.6, on the flat and 2.65 clear of that round.
    - That leaves 0.76 of wall to the movement's room and 0.76 to the 6 lugs' shoulder-screw taps.
    - A new check keeps every back-screw seat on the flat.
  - **After:** no tiny faces, thin faces or short edges on any part, and every check is clean.
  - **Still open:**
    - The 12 lug has 0.5° of upward play, from its R 0.5 top rim.
    - The design wrist still places the lug pins.
    - The lugs' final shape.
  - **Backup:** `scenes/autosave-before-v417-20261129-223637.json` (v4.16, P1–P10).
- **Lesson:** when a render and Adam's own lines disagree, his lines win. A trace he draws in the sim, read back through his camera, beats Claude's reading of an AI render. The render's physics may not even be possible: at the movement's height, it would be about 1.4× too tall.

### Production package · HEMISTICH calibre No. 001 (started 2026-11-30)

Adam: "we are gonna start with the calibre, including all the flips, and the jig parts for the flip... everything hudson will need to hand this back to you... think like a 40 year veteran machinist handing this off to a kid making lego models", delrin first, then brass. The calibre is v3.3's cushion Beta 2 (the H-88 STEP zip of 2026-11-25 carries the old octagonal Beta 2). The case is a second package.

- **The machine, checked first** (Makera wiki, read with the browser because it renders with JavaScript; MakeraCAM's GitHub releases; the community firmware docs):
  - MakeraCAM's 4-axis work is relief only through v0.2.1.9 (April 2026). There is no locked-angle pocketing.
  - The Air's 4th-axis module includes a tailstock.
  - The K02-50 chuck's grip range is unpublished. Adam is measuring it on a page that saves his numbers for Claude (claude.ai artifact "Air Chuck Measurements").
  - The controller runs `.nc` G-code and takes A words. G20 halts the machine. There are no canned drilling cycles, and M600 pauses.
- **Claude makes the G-code** (Adam: "ive had the best results with you running the scripts... build it for you"). The library is `tools/cam/`:
  - `tooling`: Makera's speeds and feeds.
  - `paths`: climb milling, ramped entries, tabs, helical holes, V-carving.
  - `post`: the Air's dialect.
  - `sim`: a height-map simulator. It catches rapids through material, the 1/8" shank rubbing where a short flute can't reach, cuts too deep into the fixture, and pins or screw heads in the path. It also compares the cut with the part's floors.
  - `parts`: plates via the exporter's plan; gears via the gear resolver with the sim's own `gearSpec()` numbers.
  - `clearing`: insides first with every bit, largest first, each smaller one cutting only what's left; holes from their local floor; outsides last, down to the tabs.
  - `engrave`: the sim's exact text layout, V-carved along each letter's medial axis.
  - `job`, `sheets`, `calibre`.
- **Workholding:**
  - J01 makes an MDF fixture plate at Anchor 1. It is faced flat, and every job's 1/8" dowel-pin holes and screw pilots are cut in place.
  - Blanks are screwed through their waste. The first op drills those holes under top clamps, then pauses.
  - D1 flips on two pins symmetric about its centre line, turned over left to right (J05: engrave the wrist face; J06: everything else).
- **What the checks found and fixed:**
  - A 1 mm bit with a 3 mm flute can't cut through 1/8".
  - Holes now start at the pocket floor they open from.
  - Pocket wedges thinner than any bit are cut from the outside scrap trench.
  - The trench is sized to its biggest bit; this took J06 from 166 to 41 minutes.
  - A plate's outline now comes from the same bands as its pockets; this removed a micron hairline round every edge.
- **Open:**
  - The Orbitron font file (a stand-in is in use until Adam OKs the download).
  - The hour window's bottom corners come out R1.0 instead of R0.25 (Adam to decide).
  - Still to build: J00 (the coupon), J02–J04 (sheets and discs), J07 (the stem on the 4th axis), J08 (the assembly jigs), the manual, and the zip.

### Files

- `sim/index.html` — the editable watch train (the clock beta), plus pins, part records, autosave, scene files, the report, label padlocks and the quick-edit box. ~2,400 lines.
- `scenes/` — saved scene files (currently one recovered from the 2026-11-06 session; not committed).
- `sim/sketch.js` — the 2D sketcher (loaded by `index.html`).
- `sim/gear.html` — single involute gear page with a CadQuery export script.
- `sim/involute.js` — shared involute outline math; `gear.html`'s Python template mirrors it.
- `tools/plates/` — the machine side (generic): `resolve.py`, `onewall.py`, `geo.py`, `fit.py`, `export_step.py`, `gears.py` (gear parts), `turned.py` (4th-axis parts), `api.py` (serve.py's bridge). `gears.py` repeats `involute.js`'s construction; keep the two in step.
- `tools/v3/` — v3's cushion case: `params.py` (every number), `model.py` (CadQuery solids, STL/STEP, checks), `machine.py` (the production check against the Air: reach, radii, walls, holes, stock, the plan), `project.py` (the sim project; resolves its flat parts). `V3_VARIANT=3.2` builds v3.2 (the lugs raised) to `exports/v3-2/` and the sim project `v3-2`. `V3_VARIANT=3.3` builds v3.3 (the true pill round a cushion Beta 2) to `exports/v3-3/` and `v3-3`.
- `tools/beta2/make_projects.py` — writes `sim/projects/beta2.json` and `sim/projects/air-size-study.json`, and (with `haute.py`, `layered.py`, `fits.py`) the Beta 2 · haute, layered and fit coupon projects.
- `.github/workflows/deploy-sim.yml` — deploys `/sim` to Pages on push to `main`.
- `.venv/` — CadQuery 2.8.0 + cadquery-ocp 7.9.3.1.1 on Python 3.14.4 (ignored by git).
- Stale from the abandoned plan: `SIMULATOR_SPEC.md`, `lib/*/.gitkeep`, `projects/hemistitch/` (watch-specific placeholders). Keep or delete is Adam's call (OPEN).

### Running it

- Locally: `python3 serve.py` (from the repo root), then http://localhost:8765/. It serves `sim/` and keeps a copy of the scene on disk: `scenes/autosave.json` after every change, plus a backup every 10 minutes in `scenes/autosave-backups/` (newest 30 kept; both git-ignored, the repo is public). If the browser's storage is empty or older, the sim reloads from that file. It also tells the browser not to cache, so a reload always gets new code. (The Claude Code browser pane uses `.claude/launch.json` in the AXIS worktree, config name `bspk-studio-sim`, now pointing at `serve.py`.) The old `python3 -m http.server` still works but keeps no disk copy, and the sim says so under Changes.
- Public: https://adamontherocks.github.io/bspk-studio/ shows whatever is on `main` (the watch train since commit `cc6b5bd`, 2026-11-06).

### Projects (added 2026-11-10)

- Everything specific to one machine is a **project**: its axes and gears (teeth, thickness), which gears mesh, its hands, the axis it's driven from and how fast, the speeds the checks hold it to, the beat (if any), its starting layout and locks, and the page's title, blurb, focus list and source note. It's data in `sim/index.html` (`CLOCK_PROJECT`) or in a scene file, never in the code (§3.10).
- Scene files and the autosave carry their project beside the state (file version 3). A file without one (version 2, everything before 2026-11-10) is the clock.
- Opening a scene of a different project (Load scene, the disk copy, or `studio.openScene(data)` from a script) hands it to browser storage and reloads the page, because every part on screen is built for one project. The log says so, and undo starts fresh there. A guard stops it reloading twice for the same project.
- Checked on 2026-11-10 against the code before the change: the default clock and Adam's autosave (v2 file, one drawn part) load with identical state, speeds, checks, clearances, parts list and report; a two-gear test project opens, and back again.
- **Project → Open** (2026-11-10) lists the projects that come with the sim (`sim/projects/*.json` plus the clock in the code). Opening one keeps the scene you leave: a copy per project in browser storage (opening that project again brings it back where you left it) and, under serve.py, an immediate backup (`PUT /autosave?backup=1`).
- Added for Hemistitch, available to any project: **discs** (a hand with `shape: 'disc'`: its length is the radius; numbers and ticks printed on top, placed so they reach the fixed index in order whichever way the disc turns, each upright at the index; a fixed index pointer beside the rim), **plain wheels** (`plain: true`: no teeth, just their outline; for faux parts), **profile shift** per gear (`x`, in modules), a **plate** name and role, view height, and **rules**: `minModule` (Checks warns about smaller teeth) and `fixedModule` (auto-adjust never resizes teeth; moving a part drags the parts it meshes with down the train instead).
- Starting a blank project from the page: BUILT 2026-11-23 (Project → New). Not yet: an internal (ring) gear for the barrel pod.
- **Holes and pockets in drawn parts** (2026-11-11): a flat drawn part (no back outline, dot depths or joining-edge dots) takes cuts and becomes a plate you can machine. A cut is a circle or a closed sketch on the same plane (a pocket), straight through or to a depth from either face, with an optional seat (counterbore) or 90° countersink. Presets: hole, 3 mm rod hole, bearing pocket for the 3×6×2.5 flanged bearing (Ø6 × 2.5 with a 7.2 × 0.6 flange seat, to check against the real bearings), clearance hole, M3 countersunk screw hole, M3 self-tapping pilot, 3 mm dowel hole, window, pocket from a sketch. A circle cut can follow an axis, so plate holes move with the arbors. The plate is built as flat slabs between cut depths (Clipper does the 2D unions and differences), which is exactly the 2.5D shape a 3-axis mill cuts; countersinks show as 4 steps and are meant to export as true cones. Edited from the part's panel (Holes and pockets) or by script: `studio.addSketch`, `studio.setPart`, `studio.addCut`, `studio.removeCut`, `studio.cuts`. Every change is logged and undoable, and cuts are saved with the scene.
- Still to come for plates: clash checks between plates and wheels (drawn parts aren't checked yet), the Z1 rules check (smallest inside corner, narrowest slot, stock per plate), dragging a cut in the view, and export.

### What the watch train does (as of 2026-11-05/06)

- **Train:** barrel (motor) → center (1 rev/h) → third → fourth (seconds, 1 rev/min) → faux escape wheel (18,000 vph, steps per beat). Minutes on their own **minute wheel** driven from the center arbor through a **minute intermediate** (40→20, then 40→80 = 1:1, clockwise). Hours from the center arbor through the hour intermediate (12→48, 14→42 = 12:1). No cannon pinion.
- **Locks:** a lock button on every gear and hand. Default locked: barrel teeth, minute wheel, fourth wheel, escape wheel, hour wheel, all three hands. Every reduction gear starts unlocked. Clickable padlocks on the labels in the view (§ Quick edit below); lock icons in the parts list.
- **Drawn parts (2026-11-07, slice 1 of sketch → part):** a closed sketch gets a **Make part** button (in the sketch list, and "Make it a part" while sketching). It becomes Part 1, 2…: the outline pushed out to a thickness (default 1 mm), growing toward + or − along the plane's normal, or both ways. The sketch stays its outline (the list shows "→ Part 1"), so the dots are the source of truth. Select the part in the normal view and its yellow dots appear on it: drag a dot, double-click for sharp ↔ smooth, click the outline to add a dot, Delete removes one (an outline keeps at least 3); the solid rebuilds as you drag. Editing its sketch in the sketch tool reshapes it too. The arrows move the whole part (along the plane the dots shift, across it the plane moves). Panel: thickness, grow side, plane position, name and notes, Remove (the sketch stays; removing the sketch removes the part). **Back outline (same day):** a drawn part is a loft from its front outline (the sketch) to its back outline. Selected, it shows both outlines and faint edges joining their dots; the bright one carries the dots. Click the faint one (or Front / Back in the panel) to edit that face instead. The back starts as a copy of the front; its first change gives it its own dots, so a drag makes a taper, flare or twist. Both outlines always have the same number of dots: adding a dot on one adds the matching dot on the other at the same spot along its edge, and deleting removes both. "Make the back match the front" undoes the loft. The arrows move both outlines together. While a part is being edited its name label lets clicks through, so it never covers a dot. **Dot movement lock (same day, after a drag flung two back dots metres away):** a dragged dot follows the cursor on its face when the face is turned toward you (within ~72° of face-on); seen nearly edge-on, it moves in a plane facing you and is dropped onto its face, so it can only slide along what you see and never flies off. A selected dot gets its own small arrows (orange X, cyan Y, white Z, with letters; only the two directions along its face) to move it along one axis; while a dot is selected the part's arrows step aside, and clicking the part away from its dots lets go of the dot. The panel shows the selected dot (which outline, sharp or smooth) with its two coordinates to type, plus sharp/smooth and delete. Clicking an outline adds the dot exactly on the line. Edge lines on drawn parts are the real edges only (both outlines, and a line at each sharp dot), not one on every facet of a twisted wall. The same arrows and safe dragging work in the sketch tool. **Dot depth (same day; Adam: "dont overlap faces and careful with geometry"):** on a part, a selected dot's arrows also include the third direction, in and out of its face, and the panel shows that third number too; a free drag still slides the dot along its face. Moving a front dot in or out moves only that dot (a back that still copied the front gets its own dots first). A front dot can't come closer than 0.05 mm to its back partner, and the thickness can't go below what that allows; the log says when it stopped ("as thin as it goes"). Faces with a dot in or out are no longer flat. On a part, the outline line is no longer a handle: a click on it adds a dot there, a drag from it orbits the view (the old "drag the line to move the whole outline", kept from the sketcher, sheared one face off the other by accident; the sketch tool still has it). Cmd+Z / Cmd+Shift+Z undo and redo when not typing in a box; quick edits to one outline within 3 s merge into one undo step. **Snapping (same day):** measured in true 3D, never on screen, so it holds from any orbit. A selected dot shows the true length of every edge touching it (including the edge through the part to its partner) and its corner angle. While dragging (by hand or by its arrows) it snaps when close: a corner at 90°, 45° or 135° (at the dot, or at a neighbour it pulls on), an edge exactly along X, Y or Z ("∥ Y"), an edge the length of any other edge ("= 1.92 mm", and the matched edge lights up too, even across the part), and the same X, Y or Z as another dot (dashed guide line, "same Z as dot 3"). Two snaps can hold at once. Snapped edges turn solid white and their tags go white (brightness and words, not colour). Tolerance: 2.5°, or 0.1 mm / 8 px at the current zoom, whichever is bigger. Hold Option to drag without snapping. A press on a dot always drags the dot; the arrows only take presses away from it. The part's hover tip stays hidden while a dot is dragged. Works in the sketch tool too. **Joining-edge dots (2026-11-09):** click one of the faint edges joining a front dot to its back dot and it becomes the live one (the panel says "Editing joining edge N"); click it to add a dot exactly on it, drag dots anywhere in 3D (a free drag moves on a plane facing you; the arrows offer all three directions), double-click for sharp ↔ smooth, Delete removes one (the edge can go back to straight). A joining-edge dot is stored relative to the straight line between its ends, so it travels with them when the outlines, thickness or part move. Each wall is now a surface stretched between its four edges (a Coons patch): a bent or curved joining edge curves the walls on both sides, and a wall whose four corners aren't in one plane is cut finely so it reads as a smooth saddle, not a crease. Adding or deleting an outline dot keeps every joining edge with its own dot. Snapping covers joining-edge dots (lengths and bends along the edge, lining up with any dot) and adds a **flat wall** snap (its four corners in one plane, for walls whose joining edges are straight). Dots on the joining edge of a front or back dot you drag ride along with it, so they aren't used as snap references for it. **Fixed the same day after Adam's first session with it ("the surfaces acted real real crazy … sides folded or warped"):** walls had been stitched by dot count, every link between dots getting an equal share of the wall, so a stray dot near one end took half a wall and steps at different depths were joined crosswise (up to 20 of 60 triangles flipped per wall). Walls are now stitched by depth: a point 70% along one joining edge meets the point 70% along the other, using each dot's real depth along its edge (so dragging a dot along the edge keeps it true), and straight links are walked at even speed. On his part that took every wall to 0 flipped. And a joining-edge dot dragged by hand now slides along the wall it borders that's turned most toward you (it had moved on a plane facing the camera and drifted off its walls), falling back to a plane facing you when both walls are edge-on. For a clean step, put its dots on the two edges at the same depth: the "same Y as …" guide does it. **Square jogs stay square (same day):** two dots on a joining edge at exactly the same depth (a jog straight out from the edge) each keep their own row in the walls, so the jog's face stays square instead of becoming a ramp. **No accidental dots (same day; Adam: "i attempted click the corner dot and it auto created a dot there … i cant see if there are two dots"):** a click within 14 px of a dot takes that dot, even if it misses its drawn disc; a click on a line never adds a dot within 14 px of an existing one (on a joining edge that includes its two corner ends, and a click there selects that corner on its face instead). To place a dot very close to another, add it further along the line and drag it over. His log showed four such accidents (outline dot 8, joining edges 2 and 7 twice) and one still hidden on a corner of joining edge 3. Front dots now sit on the front face even when the part grows both ways. White / blue / red like every part, in the parts list, saved, autosaved, undoable, in the report and part record. **Not checked for clashes yet:** its label says "not checked", and the checks list and report say so. Limits: an outline that crosses itself, or a back dragged so far the walls cross, makes a broken solid (no check yet); clicking within ~8 px of a selected part's bright outline adds a dot. In the sketch tool, a part grown both ways still draws its sketch on the sketch plane, mid-thickness.
- **The plate edge isn't a boundary (2026-11-07):** parts can hang past the mainplate without a flag, and auto-adjust no longer pulls them in. Checks shows the furthest reach and, if it's past the plate, by how much ("not flagged: the plate isn't a boundary"). Only parts within the minimum gap of each other, or overlapping, are clashes.
- **Colour code (2026-11-07, for red-green colour blindness):** every part is white, the mainplate grey. Hover tints a part pale blue; the selected part is solid blue; a part that collides is solid red (red wins over selected), and its label dot and parts-list swatch turn into a red warning triangle with "!". Nothing else in the view is red. The checks list marks each line ✓ ok, *i* note, ! warning, ✕ error. Group colours are gone (the group still shows as a chip on the selected part).
- **Axes, not shafts (2026-11-07):** each wheel and its pinions (and its hand) turn on an **axis**: a faint dashed centre line (white, or blue / red with its part), running from the lowest part on it to just past the highest. It has no size, isn't clickable and never collides. No shafts, rods or jewels are drawn or checked, and the mainplate is a plain plate. Collisions are only between parts that exist: gears, the barrel drum and hand sweeps. Shafts, studs, pinions on a shaft, jewels, bearings, plates and bridges come back as parts you add when you decide (§7). Cost: the sim no longer catches "a shaft would pass through that wheel" until you add that shaft. On Adam's lifted-wheel layout this cleared both remaining clashes (Fourth wheel × Minute wheel arbor, Minute wheel arbor × Seconds hand sweep).
- **Controls per part:** X, Y (axis), Z (height), scale (pitch Ø; length for hands), thickness. The Z arrow moves the gear you clicked; click a gear card to switch.
- **Move arrows:** orange X, light-cyan Y, white Z on the selected part, each with its letter at the tip (the library's red/green/blue replaced 2026-11-07; the small plane squares between arrows are plain white); dragging moves along that axis only. (A library bug that made parts jump when an arrow was pressed without hovering first is fixed.) A click on an arrow isn't a move: the part holds still until the pointer travels 4 px, and a drag that ends where it started (under 0.005 mm) isn't logged.
- **Keeping it meshed:** a mesh's size is fixed if either gear is locked or you're resizing it; then its two shafts sit exactly one centre distance apart. Unlocked meshes take their size from the spacing. Tooth counts never change, so every speed stays exact.
- **Auto-adjust (toggle):** on release, searches unlocked parts (swing around a locked partner, slide, raise/lower a mesh) in rounds for the smallest change that clears clashes, touching as few parts as possible. It only keeps a result that fully clears at least one clash and starts none.
- **Conflict reports:** when it can't clear something, the log says what's blocking and gives concrete options, e.g. "raise Minute hand to 10.65 mm, shorten it to 8.75 mm or unlock it."
- **Log and undo:** every change and automatic fix logged; clashes that already existed aren't repeated; quick repeats of the same edit merge into one undo step; tiny side effects counted, not listed.
- **Also:** motion with speed and beat stepping, labels, hover, explode, focus by transmission, dial-side/back/side views, print scale, minimum gap in real mm, movement Ø.

### The record (added 2026-11-06)

- **Pins:** "Drop pins", then click any part to drop a numbered pin (P1, P2…) on that spot, each with a note. Pins live in their part's own frame, so they move with it; labels in the view, a list in the panel.
- **Names and notes per part:** a Name field and a "Notes · why it is the way it is" field in the Selected panel (design intent). Names show on labels, the parts list and the panel.
- **Save this part / Show part record:** one part as a JSON record (teeth, module, sizes, heights, locks, what it meshes with, its pins and notes).
- **Autosave:** every change saves in the browser; a reload picks up where you left off. **Save scene / Load scene** write and read a file (state, every part's record, the change log). Loading accepts only what it recognises, so an older or partial file can't half-build the sim.
- **Report for Claude:** a text summary (rates, locks, clashes, pins, names and notes, sketches, recent changes) to paste into a chat. Claude can also read it from the sim directly.
- **Reset train** resets the mechanism but keeps pins, notes and sketches.
- Clicking the 3D view ends typing in the panel, so a half-typed note or value is saved first.

### The 2D sketcher (added 2026-11-06, first feel version)

- **Start sketching** (Sketch section). Parts go x-ray (adjustable), a see-through drawing plane appears: Top (XY), Front (XZ) or Side (YZ), or "Match my view", at any position. "Look straight at the plane" squares the camera to it and orbits around it.
- **What the plane cuts is shown on it:** parts shaded white with solid outlines, hand sweeps pale grey with dashed outlines, axis centres as blue crosses on any top plane (dots snap to them), plate and movement edge dark grey. Your sketch lines and dots are yellow (were pink until 2026-11-07). Optional cut-away hides everything between you and the plane.
- **Dots:** click the plane to add; filled = sharp corner, double-click = hollow/smooth (curve through it). Drag a dot to move it; click a line to insert a dot; drag a line to move the whole drawing; click the first dot (or Enter) to close; Delete removes the selected dot; type exact coordinates for the selected dot. Snap to a 0.05/0.1/0.5/1 mm grid or off. A dashed rubber band shows the next segment while drawing.
- Sketches are part of the scene: they autosave, save to files, undo, and go in the report. Quick edits to one sketch merge into one log line listing every action.
- Not yet: extruding to a part, more than one plane per sketch, moving the plane by dragging (use the position slider).

### Quick edit (added 2026-11-07)

- **Padlock on every label** in the view (not the mainplate): amber closed = locked, open = unlocked. One click locks or unlocks the whole part; clicking the rest of the label still selects it.
- **What a padlock covers:** a wheel's own gears (a hand on its arbor has its own padlock). Unlocking remembers which gears were locked, so locking again restores exactly that set (e.g. only the Center pinion). A part that was never locked locks all its gears. If a locked hand still holds the arbor, the label, the box and the log say so.
- **Quick-edit box** beside the selected part, while it's unlocked: X and Y of the axis, then pitch Ø, height and thickness of the active gear (a switch picks the gear on multi-gear arbors; it's the same gear the Z arrow moves), or length, height and thickness for a hand. A short note says when locked neighbours limit where it can go.
- **Opens** when you unlock a part (label padlock or panel lock button) or click a part that's already unlocked. **Closes** when you lock it (the box's own Lock button or the label), on its ×, which leaves the part unlocked (clicking the part again reopens it), on Esc or clicking empty space, and while sketching or dropping pins.
- **Placement:** just right of the part's outline on screen, else just left, kept inside the view. It follows the part as you orbit and holds still while you drag the part's arrows or work a control in it, then moves beside the new outline when you let go. The right panel is unchanged and still holds names, notes and the part record.
- Known: the box can cover other parts' labels, so close it or orbit to reach a padlock underneath.

### Known bugs and limits

- **Thickness revert (unreproduced):** in Adam's 2026-11-06 session some thickness changes were logged but reverted (center pinion, intermediate wheel, third pinion). Not reproduced on a clean layout; Adam's layout was lost when the page was reloaded to test.
- **Pinion below the plate:** a thick pinion on a thin mating wheel is centred on the wheel and sinks below z=0 with no warning (2 mm center pinion → z −0.5).
- **False conflicts by design (the §6.3 problem):** the full-height shafts are gone (axes, 2026-11-07). Still simplified: one plate, and a pinion's height tied to its mate.
- **Auto-adjust runs without being asked:** on every edit it moves, resizes and re-heights unlocked parts (it shrank Adam's 21.46 mm center wheel back to 12.05 mm). That breaks the freedom-first rule (§6.0); making it something you ask for is the next step (§7 E).
- **Hands don't ride with their wheel:** raising a wheel leaves its hand at the old height (Adam's hands ended up ~5 mm below their own wheels). Whether they should follow is OPEN (§8).
- **Edge case behaviour:** some layouts are genuinely infeasible with a given lock set (e.g. an 18 mm center wheel with the hour wheel locked). The sim says so; unlocking the right part fixes it.
- No add/remove parts, no rate targets, no train export, no extruding sketches into parts yet.
- **Found 2026-11-13 in Adam's plate session (not fixed yet):** Start sketching resumes the last closed sketch instead of starting a new one ("it just wants to reopen the last part"); a name and note typed for a new part landed on the Work surface; a gear thicker than its stage grows both ways from the stage's middle, so it can't reach up to a disc without sinking into the plate below (no hub part either); fixed-module auto-adjust logs "the X you just resized" when nothing was resized; drawn parts still aren't clash-checked in the sim (their labels say "not checked")
- **Motion engine (2026-11-15, `sim/mechanism.js`):** a project's `mechanisms` block mounts drawn parts on an arbor or a pivot and solves their angles from the drawn shapes each frame: followers (a lever's nose on a cam, a jumper on a star, a click on a ratchet), a pawl-and-ratchet with a jumper's detent, links that drive arbors (a rack turning a pinion, oscillating faux balances), springs drawn as wire. It sweeps 12 hours (every 5 s) for the Checks panel, clash-checks drawn parts against wheels and moving parts against everything, engraves ticks, numbers and text on parts (`decor.engrave`) and colours parts by material (`decor.colors`). Kinematics only.
- **Labels (2026-11-15):** only the selected part's label shows; an "All labels" switch at the foot of the part panel (same as View → All labels) brings every label back; remembered per browser; the selected label stays in view at the edge.

---

## 6. The product model going forward

### 6.0 Freedom first (AGREED 2026-11-07, the rule over everything below)

1. **Only parts that exist collide.** Nothing is assumed: no implied shafts, jewels, bearings or supports. An axis is a centre line, not a part.
2. **The sim reports, it never forces.** The designer moves, adds, removes and builds anything; clashes show, nothing is blocked.
3. **Engineering guidance only when asked.** Supports, cantilevers, bridges, shaft choices and clash fixes come from Evaluate or from Claude on request, not as up-front warnings or automatic corrections.
4. **Supports are parts you add when you decide:** shaft, pinion on a shaft, fixed stud with the wheel on a bearing, jewel, bushing, bearing, plate, bridge. Plates and bridges are best drawn (sketch → part) rather than picked.
5. **Boundaries are opt-in (2026-11-07).** No part is a boundary until the designer marks it ("i would need to assign something as a boundary for it to need to normally flag"), or asks Claude to add one. A boundary flags anything poking past its outline. The minimum gap between parts is the designer's own setting and stays a live clash.
6. **Every part is editable (2026-11-07).** "any part we import or co-design at project start needs to be editable. so something like the mainplate needs that ability for sure. hands, etc." Shape, size and position of every part, generated or drawn, stay in the designer's hands; hands are manual like any other part.

Where §6.1–6.4 below assume the engineer acts or checks unasked (auto-adjust on every edit, "every shaft held at both ends" as a live check), §6.0 wins: those become things the designer asks for.

### 6.1 Roles: who decides what

- **Locks are the whole permission system (AGREED).** Locked = the designer's; auto-adjust never moves, resizes or re-heights it. Unlocked = the engineer may adjust it. The designer can always edit anything, locked or not.
- Adam's flow: "the wheel is the part, i unlock it, i work on it, i lock it where and how i want it, then have something like 'evaluate and discuss conflicts' or 'auto correct everything else'."
- "i determine whats locked and anything not locked is essentially on auto."
- Physical consequences of the designer's own edit still apply and are reported. Meshing gears must share a tooth size, so resizing a gear resizes its mate even if locked. Moving a locked part brings a locked part meshed directly with it. An unlocked part being dragged can only swing around a locked part it meshes with. (Built.)

### 6.2 Interaction workflow (PROPOSED, Adam: "i like the idea of multiple options")

- **Design freely.** Nothing moves except what you touch. Clashes show live in red, quietly.
- **"Unlocked parts follow live" toggle.**
  - On: unlocked parts adapt *while* you drag, so you can throw a part around and watch the rest respond. Technical note: the full search takes 50–200 ms, so during the drag unlocked parts make small continuous adjustments from where they are (no jumping between solutions), and the full search runs on release.
  - Off: self-diagnose mode. "select the part move it, see the active interference, leave that part, select the interfering part, move it, select the next interference, move it… so im moving parts around as i self diagnose interferences."
- **Clickable clash list.** Click a clash to select the other part and frame it; a "next interference" button walks through them.
- **Report / Evaluate.** On demand, after locking things in: each conflict, why it happens, and options with what each costs. Engineering questions surface here, not as up-front forms ("hey adam, is this going to fabrication? were you gonna use fixed axis' or bearings…").
- **Auto-correct with preview.** Hand the engineer the pencil: proposed changes shown ghosted over the design; accept or reject.
- **"Claude, intervene" button** for when you can't get away from conflicts ("a claude suggest an alternative here sort of interference report, or … just text with you about a solution").
  - Now: it means talking to Claude in chat. In the Claude Code desktop app Claude can open, screenshot and read the sim's live state through the browser pane, so the visual loop closes without Adam taking screenshots.
  - Later (OPEN): the sim calls the Claude API directly from an "Evaluate with Claude" button. Needs API keys and has a cost.
- Honesty about the two engineers: the sim's solver is rules (fast, exact geometry); judgment, trade-offs and design conversation need Claude.

### 6.3 Parts model: build it the way it would be made (PROPOSED)

Until 2026-11-07 every shaft ran from the mainplate up past its top gear; that is gone (axes, §5). Still simplified: a single mainplate, and a pinion pinned to its mating wheel's height instead of fused to its own wheel. Replace them with real parts, each added only when the designer chooses (§6.0):

| Part | What it has |
|---|---|
| Gear (wheel or pinion) | teeth, module/size, thickness, bore, crossing/spoke design (sketchable) |
| Compound | wheel + pinion fused as one printed/machined part ("reductions attached to their relative gear") |
| Shaft / arbor / pin | diameter, bottom height, top height, turning or fixed; a gear is fixed to it or spins on it |
| Plate | outline at a height (the mainplate is just one plate) |
| Bridge | outline at a height, standing on pillars; can cantilever |
| Pillar / standoff | joins plates and bridges |
| Anchor / bearing seat | where a shaft end is held: jewel, bushing, bearing, press fit |
| Hand | length, height, thickness, shape |
| Motor / input | real motor footprint (e.g. the N20 with its mounting plate) |
| Sketched part | anything drawn in the sketcher (§6.5): bridges, levers, adaptors, connectors, supports, "any intermediary space-filling part" |

**Attachments:** gear fixed to / free on a shaft; gear meshes with gear; shaft end held by plate or bridge; bridge held by pillars or fasteners.

**The clock becomes one preset assembly** built from these parts.

### 6.4 Conflict and validation model

- Test only real bodies: a shaft only between its ends, a bridge only at its height and inside its outline, turning parts as the circle they sweep.
- New checks, run on request (Evaluate), not live (§6.0): every shaft held at both ends or flagged as cantilevered; every gear actually on a shaft; meshing (module and centre distance); speeds and directions; minimum gap (real mm, set for the process); printability (wall thickness, bore clearance); later, machinability ("can this be milled 3-axis from the top, or does it have undercuts?").
- **Boundary to be honest about:** the automatic checks are geometry. Structural questions (will a swoopy cantilevered bridge flex, will a printed tooth strip) get rough estimates and flags at most, plus Claude reasoning through them; real numbers come from Fusion simulation or a test print.
- **Geometry model:** 2.5D (everything a disc or outline around Z, with a height band) is exact and fast while every shaft is parallel. Angled parts (bevel and crown wheels) and fully 3D sketched parts need mesh-to-mesh collision (e.g. a BVH library in the browser); turning parts with odd shapes are the hard case.

### 6.5 The x-ray sketcher and cage modeller (PROPOSED)

**Adam's picture of it (2026-11-06):**

> "a simple orbit of the current project model with zoom in and out. lets say i find myself in the x plane looking into the void between two parts. i can click points that become polysplines... im essentially tracing the empty space between parts and have sketched the 2d map. now i can orbit to the y plane. im in a 'xray' mode and now i can extrude my sketch into the void to the next stop point. that is now a 6 sided object … if i click on one of the 6 edges i can add an edit 'ball'. one click creates a darkened ball that lets me move the ball around in the 3d space based on the plane im viewing it in. the darkened ball creates a straight line break in the polyspline line. double click on the ball and it goes hollow and becomes a curved line as a part of the polyspline. this concept is common in things like 'xtool studio' … im able to orbit the viewer and move the lines of the new object around inside the space between, around, on, under other parts.... this is how i could build a bridge that isnt stuck in a 2d, 90 degree angle shape... once the part is decided, a 'make it a part' button lets it become a 'solid'. and now we can assign it the same features the other parts get."

Earlier he described the same direction: an x-ray sketch pad as "an adjustable semi transparent screen over the model so i could sketch on the model, and move the polyspline drawing around to match shapes, and contours", with multi-side views, "orbit a sketch pad into the 3d model and move all (6) sides of a part by polyspline control… live control of every surface inside a 3d model."

**How it works (Claude's read, which Adam confirmed by building on it):**

1. **Sketch in the void.** Pick a view plane while orbiting the live mechanism. Other parts go see-through (x-ray). Shaft centres become snap points; turning parts show as hatched keep-out circles so you see where material can't go. Click points to trace an outline. Points snap to neighbouring parts offset by the minimum gap.
2. **Extrude** to a depth, or **to next contact**: the sim stops the push at the first part it would hit, less the gap.
3. **Edit with balls.** Click any edge to add a ball. Filled = sharp corner with straight segments; double-click to hollow = smooth curve point. Drag a ball and it moves in the plane you're viewing from; orbit plus drag gives full 3D control.
4. **Faces follow edges.** The block is a cage of edges; each side face is bounded by four edges and fills in as a smooth surface between them (Coons patches; OpenCASCADE has this built in for export).
5. **"Make it a part"** turns it into a solid with locks, X/Y/Z, conflict checks and export.
6. **It stays editable (AGREED).** "letting it revert back to an editable thing is delicious. the whole point of this ui is design." The balls are the source of truth; the solid is rebuilt from them whenever one moves, even while the part sits in the mechanism.

**Known hard parts:** validity (dragging a ball too far can fold the shape over itself, so a check must say where); topology is fixed (balls can't punch holes or branch, so holes, bearing seats and screw points are features added after "make it a part", snapped to shafts, and a Y-shaped bridge is two shapes joined); moving end faces off-plane is harder than bending long edges; the browser mesh preview and the CAD-kernel export must agree (same volume-match check used for gears).

**Capability tiers, near to far:**
1. One sketch plus a thickness: bridges, plates, levers, wheel spoke designs. Easy.
2. Two or three sketches that intersect (top, front, side outlines carving a block). Covers most real parts; matches how a 3-axis CNC part is planned. Moderate.
3. Lofts: a different outline at each end, blended. Tapers, organic transitions. Moderate–hard.
4. Free push/pull of any surface anywhere: true freeform (Rhino/Plasticity territory). Hard; no promise.

Adam's cage idea sits between tiers 2 and 4 and is reachable in stages (§7).

**Prior art, honestly:** sketching on faces exists (Plasticity, Shapr3D); xTool Studio uses the sharp/smooth node idea in 2D. What's novel is doing it *inside a running mechanism*, x-raying the live layout with an engineer checking fit, function and machinability as you draw.

**UI placement (PROPOSED):** a mode in the same scene, not a separate app, so the mechanism is always the context. Same camera, different tools.

### 6.6 Design intent

Like `[INTENT]` tags in the AXIS repo's `PARAMETERS.md`: a part can carry its "why" ("this wall dips because the dial reads through it"). Evaluate treats intent as the thing to protect; compromises change something else (thickness, a support underneath, the attachment point). Rebuttals come back as specifics ("the dip leaves 0.4 mm of wall; 3-axis needs 1.2; options: …"), not a vague no. (PROPOSED)

### 6.7 Export and the handoff

- **STEP as true curved B-rep** (not a triangle mesh) via CadQuery/OpenCASCADE, so Fusion and Plasticity can fillet, shell, cut and prep it. **STL** for printing. Proven for gears.
- **One-way handoff (AGREED in discussion):** once in Fusion, Fusion edits it; those edits don't flow back into the balls. The habit: iterate here until the shape is right, then export. Studio = concept, fit, editable, fast. Fusion/Plasticity = detail, tolerances, toolpaths, material.
- Adam: "if we can export these parts as files i can upload to fusion or plasticity and then further modify them or prep for manufacturing process and material, then we just gave me one of the most useful tools ive ever had."
- Print clearances (bore, gap) applied at export per process.

### 6.8 Manufacturing context

- 90% 3D printed first (desktop scale, print scale multiplier in the sim).
- Then 3-axis CNC (Makera Z1, xHorse WM-100) for functional parts; "for now id expect to be working on the 3 axis cnc for a lot of the functional parts."
- Later 5-axis milling and metal printing for "bridges, connectors, levers, adaptors, anchors, supports, any intermediary space filling part."
- The minimum gap and future per-method rules (min wall, min internal radius = cutter, overhangs) are real-mm settings independent of print scale.

### 6.9 Gear and kinematics engine

Built: involute gears, rates and directions from tooth counts, tooth phasing so meshes interleave, involute interference warnings.

Planned, from Adam's step-1 request:
- **Add gears** (now part of the parts library step).
- **Rate targets:** "i want this wheel to turn at 1rpm, or 1rph"; the engineer chooses teeth and adds reduction stages.
- **Tooth form:** watch pinions of 8–14 leaves are below the ~17-tooth involute minimum, so every mesh in the clock shows 0.016–0.077 mm interference. Options: cycloidal teeth (what watch trains use), profile-shifted pinions, or more leaves. (OPEN)

### 6.10 Marking and pointing

Adam asked for a way to mark areas on the model with the mouse, "so you can 'see' where i am talking about", and to indicate areas he wants or doesn't want. Proposed shape: click a face, edge or point and name it; marks persist in the scene so both sides can say "move P1 up 2 mm". (BUILT 2026-11-06 as numbered pins with notes, §5. Marking faces or edges, and "want / don't want" areas, are not built.)

### 6.11 Reference images

Pin an image to a plane as a backdrop to trace and check proportions against (in the sketcher this pairs naturally with x-ray). Reference-first rule applies (§3.8). (PROPOSED)

**Reference bank** (Adam, 2026-11-07: "a photo or reference bank could be useful for bringing in screenshots of the products, or pictures of the actual parts, or pdf of the parts dimensions"): per project, holding product screenshots, photos of real parts, datasheet PDFs and sketches. Each file can be linked to a part or a pin (a bearing's datasheet on the bearing), so a part shows where its numbers came from. Today Claude reads a PDF or screenshot given in chat and enters the sizes; the sim reading them itself needs the Claude API (Q3). Files probably stay local, since the repo is public (Q12). (PROPOSED)

### 6.12 State and history

- Scene state in plain JSON, file-based, versioned in the repo; save/load; named snapshots; full undo/redo (AGREED 2026-11-03; undo/redo, autosave and save/load scene files built 2026-11-06; named snapshots not yet).
- Change log of every user and automatic change (built).

### 6.13 Backlog from the 2026-11-03 capability list (still wanted)

Section views, measurement, dimension overlays, groups, colour by function, materials and manufacturing methods per part with constraint callouts, mass and cost (later), articulation (e.g. lug swing with collision at every angle, an articulation sweep), screenshot export, notes on parts, SVG import.

---

## 7. Build order

Small steps, each usable on its own, each discussed before it's built. The clock stays the test bed.

On 2026-11-06 Adam chose to do the record and the 2D sketcher first, to get the sim usable and to feel the sketcher before the rest: "start with just the 2d sketcher so i can get the feel for it on the orbit, how the dots work, moving lines around, the xray parts... then we add all the fancy 3d parts." He also declined a print-calibration step for now: parts will go through Plasticity or Fusion before any production testing.

| # | Step | Status |
|---|---|---|
| A | **The record:** pins with notes, part names and intent notes, save a part, autosave, scene files, report for Claude | BUILT 2026-11-06 |
| B | **2D sketcher, feel version:** x-ray plane on any axis, cut outlines, sharp/smooth dots, move/insert/close, orbit around it | BUILT 2026-11-06 |
| C | **Quick edit:** padlocks on the view labels, quick-edit box beside an unlocked part, arrow clicks and no-op moves no longer logged | BUILT 2026-11-07 |
| D | **Axes, not shafts:** arbors become dashed centre lines with no size or collisions; no rods or jewels; sketcher snaps to axis centres | BUILT 2026-11-07 |
| E | **Auto-adjust on request:** stop moving unlocked parts on every edit; a "resolve" action the designer triggers instead (folds into step 1) | PROPOSED, next |
| 0 | Fix the thickness bugs (revert, pinion below plate) | PROPOSED |
| 1 | **Lock-driven workflow:** "unlocked parts follow live" toggle, clickable clash list + next-interference, Report/Evaluate, auto-correct with ghosted preview, "Claude, intervene" (= chat for now) | PROPOSED |
| 2 | **Supports you add to an axis:** shaft (turning or fixed), pinion on a shaft, stud with the wheel on a bearing, jewel/bushing/bearing; diameter and real ends; wheel + pinion as one compound part; added from the quick-edit box when the designer decides. **Bought parts** (2026-11-07): the project lists the hardware you'll use (Adam's example: "3mm bearings and 1mm steel rods for the axis" on a Z1 / ¼" acrylic build), each a stock part with its datasheet sizes (bearing: bore × outside × width; rod: diameter, length set when placed). Placing one on an axis sizes what it touches: a rod sets the bore of each wheel on that axis, a bearing cuts its pocket in a plate, both adjusted by the chosen fit. Once placed they collide like any part. The parts list counts how many are used (a shopping list). Later: import supplier STEP models (McMaster, Misumi) for true shape and export. Watch sizes: a 1 mm rod needs a 1 mm-bore bearing (681 is 1 × 3 × 1 mm); a 3 mm bore would need a sleeve | PROPOSED |
| 3 | **Plates and bridges as parts:** any height, editable outline (drawn, via step 6), pillars; remove or replace the mainplate; unsupported/cantilevered shafts flagged on request. Model proposed 2026-11-07: every non-gear part = outline (sharp/smooth dots) + thickness + height + cuts (holes through first; pockets later, need a boolean library) + edge rounds/chamfers (a drawn edge profile later); select a part and its dots appear on it; "boundary" is a per-part checkbox, off by default. Gears share the model: teeth generated, everything inside them the designer's. Suggested order: mainplate as an editable part → holes → sketch to new part + blanks → edge rounds → save to library | PROPOSED |
| 4 | **Engineer proposes supports, when asked:** shaft lengths, which plate/bridge holds each end, bridge outlines that avoid moving parts; designer edits or locks them | PROPOSED |
| 5 | **X-ray sketch plane** | done as part of B |
| 6 | **Sketch → part:** extrude a sketch by depth or to next contact, "make it a part", stays editable; holes snap to axis centres | Slice 1 BUILT 2026-11-07 (make part, thickness, grow side, dots editable in the orbit view, arrows; not clash-checked). Still to come: extrude to next contact, holes, clash checks for drawn parts |
| 7 | **Shape editing:** front and back outlines independently (tapers/lofts); then balls on the long edges (curved faces); validity check | Back outline BUILT 2026-11-07; joining-edge dots and smooth (Coons) walls BUILT 2026-11-09. Next: a "this shape is broken" check. Lines between any two dots (a free cage) parked: Adam, 2026-11-09, "the edge clicking will let me do probably all that i need to do" |
| 8 | **Parts library:** add/remove/duplicate parts; save your own parts to the library; the clock becomes a preset (absorbs "add gears"); blanks (disc, bar, ring, bridge) and the project's bought parts (step 2) live here too | PROPOSED (Adam, 2026-11-07: "likely a good call") |
| F | **Claude cleans up and fits a part, on request** (first run 2026-11-09: Adam asked Claude to square Part 1 "using just the averages … pick one of the corners and use that to square off of". Done from the session as one logged change: every outline, back and joining-edge link classed by its main direction, the other two coordinates made equal along it (one union-find per axis), plus front-to-back links (walls straight back) and links between matching dots across a wall; each line's value is the reference corner's if it holds it, otherwise the average of its corner dots. Result on his 8-dot part with six stepped edges: all 48 edges within 0.001° of an axis (were up to 12°), both faces flat, back matching front, 0.27 mm average move. A "Square up" button is the obvious next form.) Original ask: "make it perfectly symmetrical based on me getting it this close, and fit it to the blank space and tolerance". Symmetry is cheap (read the dots, find the mirror line, pair and average, write back as one logged change). Fitting needs clash checks for drawn parts first | PARKED 2026-11-07 (Adam: snapping is "the real goal") |
| 9 | **Rate targets:** "this turns at 1 rph" → teeth and stages chosen by the engineer | PROPOSED (from 2026-11-04) |
| 10 | **Export:** each part to STEP/STL with print clearances; preview/export volume check | PROPOSED |
| later | Intent notes in Evaluate; "Evaluate with Claude" API button; mesh collision for 3D parts; machinability checks; reference images; materials/methods; articulation; sections; measurement; tooth form | backlog |

### The resolver path: from dragged polysplines to parts you can mill (AGREED 2026-11-22)

Adam: "i really want this sim to be able to produce parts eventually. i want to be able to drag polysplines around and have you resolve them to be machineable. so whatever path gets us there is the path. i do not need cheap. and i do not need expedianet. i need a clear path."

Why: every Crescent plate is what a chain of passes left (tidy, refine, clean, ledges, smooth, restore, weld, fair), each editing the last one's output, so no plate can be rebuilt from scratch (on 2026-11-22 not even `plate_clean.py` could reproduce the main plate in Adam's tab) and every change ripples into slivers and nicks elsewhere. A tool that turns sketches into machinable parts can't work that way.

| # | Step | Status |
|---|---|---|
| R1 | **Intent inventory per plate:** every cut and edge and what it is for, as rules from the parts it serves (recess = tip Ø + 1.5, floor 0.5 under the gear; bearing under the lowest recess; pilot under every screw; Adam's shapes for windows and edges), with the questions where the plate disagrees with its own rules | main plate done (`intent/main-plate.md`, decisions taken); motion-works plate written (`intent/motion-works-plate.md`), waiting on Adam's four answers |
| R2 | **One resolver per plate, rerun from scratch every time:** inputs are Adam's intent (outline and pocket polysplines, the rim, which parts sit where), the parts' needs (swept spaces, bearings, screws) and the shop rules (stock, cutters and reach, minimum wall, one face, tapers smooth, one wall across heights); output the exact plate; same inputs, same plate | main plate built and loaded (`tools/crescent/resolve_main.py`, 2026-11-22); then made generic: `tools/plates/resolve.py` resolves any flat part from its intent, run from the sim (2026-11-22 late, all 18 Crescent parts with cuts) |
| R3 | **Plates stored as one region per tier**, so a wall shared by two tiers is one edge by construction (test A, 2026-11-22: no loss in quality) | stored on each part as `resolved` beside its intent; the sim draws and checks it (2026-11-22 late) |
| R4 | **The checks are the resolver's acceptance test:** Z1 reach, thin walls, towers, slivers, walls drawn twice, kinks and notches, flow, clearances (`tools/crescent/gates.py` plus the sim's Run checks) | gates built |
| R5 | **Convert Crescent's plates one at a time** (main plate first: the true r 66 rim becomes an input and the cut-meets-rim cases rules, not patches), each compared with today's plate and reviewed with Adam before it replaces anything | |
| R6 | **The round trip in the sim:** Adam drags a polyspline, the plate is marked changed, the resolver reruns, the checks run, before/after is shown, it loads; Claude runs the resolver first, later the sim does while he drags | BUILT 2026-11-22 late: drag marks the part "changed since resolved", Resolve (card or Checks) reruns it through serve.py, undoable; before/after view not built |
| R7 | **Export and cut:** each plate's tiers to one solid (CadQuery, STEP/STL), one part milled on the Air to prove the whole chain | DXF and STEP/STL for every part BUILT 2026-11-22 (Export in the part's card, files in `exports/`; walls as true arcs and lines, one valid solid per part, the big plates in under 20 s); gears (one piece or a compound) and turned parts (4th axis) BUILT 2026-11-23; not cut yet (the Air size study is the first candidate) |

### Hemistitch plan (PROPOSED 2026-11-10)

The first real project (§10.8). It pulls forward the build-order rows it needs; each step is discussed before it's built. Adam: "the pod is the last part of the project."

| # | Step | Uses rows |
|---|---|---|
| H0 | Save the beta: commit the uncommitted sim work (drawn parts, snapping, disk autosave). Needs Adam's "commit"; a push redeploys the public site | DONE 2026-11-10, commit `8e146cf` (not pushed) |
| H1 | **The train moves into the project.** Today the clock's arbors, gears and tooth counts are written into the code ("Tooth counts are fixed for now"). Move them into the scene so each project brings its own train; the clock becomes one project file and must load unchanged | BUILT 2026-11-10 (§5 *Projects*); uses rows 8, 9 |
| H2 | **Hemistitch scene** at real size from §10.8: module 1.0, 2.8 mm layers, compound gears (wheel + pinion as one part), discs as compound parts, faux barrel / escape wheel / fork / balance, the pod as a placeholder block. Locks on disc size, spacing and speeds; the checks list shows disc speeds, meshes and layer clashes; profile shift so 12-leaf pinions don't flag | BUILT 2026-11-10 (`sim/projects/hemistitch-prototype.json`, opened from Project → Open; §10.8 *As built*). The pod placeholder is left for H8 |
| H3 | **Adam arranges it.** He moves parts; Claude checks meshes, clashes and speeds; loop until he locks the arrangement | 1, E |
| H4 | **Test piece** (as soon as the bit arrives, alongside H2–H3): 3 mm bores and 6 mm pockets in 0.05 mm steps, one 12-leaf pinion and a wheel segment, made in CadQuery for Makera Studio. The fits Adam finds become the project's press-fit sizes, and it proves the 1 mm bit can cut the teeth | 10 |
| H5 | **Rods and bearings** on the axes: real sizes, H4's fits, arbor lengths, a shopping list | 2 |
| H6 | **Plates, bridges, pillars:** drawn by Adam in the sketcher, or proposed by Claude on request; bearings cut their pockets; clash checks for drawn parts (not built yet) and Z1 checks (inside radius ≥ 0.5 mm, slots ≥ 1.1 mm) | 3, 4, 6. Holes and pockets BUILT 2026-11-11 (§5 *Projects*); the stacked-plate layer plan for the Slava version is agreed in chat (6 plates, about 39 mm). The six plates were generated 2026-11-11 as drawn parts in `sim/projects/hemistitch-slava.json` (P1 4.0, P2/P3 9.525, P4 3.0, P5 3.3, P6 6.35 mm; 80 cuts: Slava recess, balance window, key access, bearing pockets with seats on the arbors' axes, gear pockets, clearances, three staggered M3 screw sets and two dowels), with the gears and discs moved to the plan's heights. **Checked 2026-11-12** with one-off scripts (not yet in the sim's Checks panel), then seven fixes, all approved by Adam: the Slava barrel estimate moved in to 13.5 mm from the center arbor at module 0.33 (its teeth had poked 3.3 mm outside the movement); gear pockets now tooth tips + 0.75 (was + 0.5, exactly the gap rule; P5 top wall 2.73); P5's hour rod hole joined to the minute wheel pocket by a slot (sketch K10; it had left a 0.8 mm sliver); set B screws 5 and 6 to (40, ±31.5) (1.9 → 3.4 mm wall); the alarm key hole slid 2 mm clear of the balance window (both estimates); P2's pilots through, so P2 is one setup; the case outline redrawn as true geometry (straight sides, r 10 corners, bows tangent to them) with 80 evenly spaced dots, within 0.03 mm (the old 14 dots strayed up to 1.2 mm and rippled at the corners). Re-check: no clashes, pockets clear by at least 0.2 mm over the gap, no walls under 2 mm (only the sharp tips where meshing pockets meet, and two square corners where the P5 slot meets its pocket). Setups: P1 bottom up, P2 and P5 all through, P3 and P4 top up, P6 needs a flip (dowels register it). 81 cuts. **2026-11-13:** Adam reshaped the motion layer and sank the discs; Claude engineered his parts in place (§4, 2026-11-12/13); the project file now holds that version |
| H7 | **Export and cut:** each part to a file Makera Studio takes, cut on the Z1, assemble, turn the train by hand at the barrel | 10 |
| H8 | **Motor pod (last):** buy and measure the stepper, design the pod and its locating pins; firmware is Adam's lane | — |

---

## 8. Open questions

1. **Shafts:** for the printed beta, bought steel rod (fixed or turning) with printed gears, or printed shafts? Bearings, bushings, jewels or plain holes? Adam's direction: these belong in the engineer's evaluation conversation, asked when relevant. Since 2026-11-07 (§6.0) none of it is assumed: each axis gets a shaft, stud, jewel or bearing only when Adam adds one.
2. **Evaluate format:** a written report inside the sim, a conversation starter for chat, or both. Adam leaned toward both: a report, plus "claude intervene" / text with Claude.
3. **Claude API in the sim:** whether and when to add an "Evaluate with Claude" button (keys, cost).
4. **Sketcher sides:** confirmed multi-side and orbit-based; how far toward free push/pull (tier 4) to go is open.
5. **Tooth form:** cycloidal teeth, profile shift, or more pinion leaves. For Hemistitch, Claude proposes involute 20° with 12-leaf pinions (§10.8): it keeps the ratio exact when arbor spacing is off by machine error.
6. **Old scaffolding:** delete or restructure `lib/` folders, `projects/hemistitch/`, `SIMULATOR_SPEC.md`.
7. **Commits:** resume the three-tier cadence now? Pushing redeploys the public Pages site.
8. **Reference images:** the Hemistitch photos/renders shared in chat live only in a session scratchpad. Copy into the repo (it's public) or keep elsewhere?
9. **Hemistitch demonstrator anchors** (on hold while the tool is built): case envelope at desktop scale, disc diameter, lug articulation mechanism (single pin, paired shoulder screws, pin + bushing + detent, or Adam's sketch), battery form factor (18650, LiPo pouch, coin cell), motor coupling (D-bore press fit vs round bore + setscrew), crown function. Partly answered 2026-11-10: envelope and discs grow in proportion, set by the cutter (§10.8).
10. **Default minute wheel position** in the clock preset (currently right of centre with a 9 mm hand; Adam will place it).
11. **Hands and their wheels:** RESOLVED 2026-11-07. Adam: "the hands are like any other part, manual control." Hands stay put when their wheel moves; you place them.
12. **Scene files in the repo:** commit `scenes/` (the repo is public) or keep scene files local only?
13. **Project setup box** (Adam, 2026-11-07): a quick start when beginning a project, e.g. "im making this on my makera z1 out of .25" acrylic". Adam: it "will be open to new necessary parts as we proceed creating this ui." Claude proposes defaults from it (stock thickness → part thickness, cutter radius → smallest inside corner); everything can be changed later and is saved with the scene. Nothing in it forces anything (§6.0).
    - **Day one (proposed):** description and goal; starting point (blank, preset, or import: image / sketch / SVG now, STEP later); units (mm or inches, display only, mm underneath); default process with machine, material and stock; smallest cutter; minimum clearance; envelope / boundary parts.
    - **What you're making:** project description and goal, plus a short brief from a kickoff talk with Claude (today: the brief is saved into the scene file and "Report for Claude", so any Claude session starts from it; a talk inside the sim needs the Claude API, Q3); reference bank (§6.11); envelope; print / build scale; design intent that must not change.
    - **How it's made:** a default process that each part can override (the plan mixes printed parts, CNC parts and bought hardware); machine, material and stock per process; tooling (cutter list with smallest diameter and flute length, or nozzle and layer height); minimum clearance and fit types (press, sliding, bearing bore); **bought parts** (§7 step 2); workholding for CNC (top only or flipped, which decides what's an undercut).
    - **How we work:** how much Claude steps in (clashes only by default); which checks run live and which on request.
    - **Where it goes:** export targets (STEP for Fusion / Plasticity, STL, drawings); whether project files stay local or are committed (the repo is public, Q12).
    - Open: confirm the day-one list.

---

## 9. Lessons paid for

- **Bulldozing a question** (Gear Composer, 2026-11-03): a "can you" became a shipped artifact. → §3.2.
- **Never looked at the reference** (cushion case, 2026-11-04): built from a word, called a tonneau a cushion, "validated" by reading own code. → §3.7–3.9.
- **Repo-and-pipeline motion instead of listening** (2026-11-04): repo, Pages, commit cadence and watch-named folders, while the real question ("is this what you were hoping for?") went unasked. → §3.1, §3.10.
- **Prose descriptions as validation:** rejected outright. Visual compare loops only.
- **Solver protected only the last touch** (step 1): it moved parts Adam had placed earlier, and swung/lifted before resizing. → locks.
- **A worm tilted the wrong way** (Crescent, found 2026-11-23): its stem was turned 6° about the vertical axis to match the lead angle; the tilt that lines a worm's thread up with a spur wheel's teeth is about the line joining the two centres. Drawn, never cut. → Beta 2 keeps the lead angle small (one start) instead of tilting.
- **A rod the layout search excused** (Beta 2, 2026-11-23): the searches excused a gear from another arbor's rod whenever the two arbors meshed anywhere; the sim's new rod check caught the 33-tooth second intermediate wheel passing through the hour rod (they mesh, but a layer up). → excuse only a gear that meshes a gear on that arbor in its own layer.
- **Project text with < or >** (2026-11-23): the sim refuses a project whose text holds them (it won't show markup), so Beta 2 wouldn't open. → arrows as → and ←.
- **A fill that came away from its wall** (resolver, 2026-11-23): a cutter-corner fill rebuilt with a 3 µm rounding no longer touched the wall it filled against and was dropped as a separate piece. → fills overlap their wall by 1 µm.
- **Wrong engineering call caught in testing:** driving the minute wheel off the third arbor tied it to the going train; switched to a minute intermediate off the center arbor.
- **Half-fixes:** auto-adjust once kept rearrangements that created new clashes. → only keep results that fully clear something and start nothing.
- **Real-mouse testing finds real bugs:** the move-arrow jump only showed up with a real mouse press.
- **Save the user's state before reloading:** reloading the sim to reproduce a bug wiped Adam's layout (2026-11-06).
- **Log flooding:** 1,153 of 1,328 log lines once were the same repeated warnings. → report standing clashes once.
- **Dragging on a plane seen edge-on** (2026-11-07): a dot dragged on a vertical face while viewed from above follows a line of sight that runs almost along the face, so a pixel became metres; two of Part 1's back dots landed 25 mm and ~6 m away. → never map the cursor onto a plane at a grazing angle; fall back to a plane facing the camera, and offer axis-locked arrows.
- **A line's click band reached into the dots** (2026-11-09): clicking just beside a corner dot added a new dot on top of it, invisible under the first. → clicks near a dot select it; no new dot within 14 px of an existing one.
- **Stitching surfaces by count, not position** (2026-11-09): joining-edge dots shared each wall equally by link, so walls folded as soon as edges had different dots. → stitch by real depth along the edge.
- **The browser pane forgets** (2026-11-09): the Claude app's browser pane keeps the sim's storage only until the app restarts, and it can't download files, so "Save scene" did nothing there. A demo scene was lost over a weekend. → `serve.py` writes every change to `scenes/autosave.json` with timed backups, and the sim reloads from it when the browser has nothing.
- **Auto-adjust resized teeth a cutter fixes** (2026-11-10): moving a Hemistitch wheel, auto-adjust kept the meshes by changing module to 0.90 and 1.19, below what the 1 mm end mill can cut. → a project can fix tooth sizes (`rules.fixedModule`); then moving a part drags its meshed neighbours along instead, and Checks warns about any tooth smaller than `rules.minModule`.
- **A silent drop on load** (2026-11-13): a generator reused a variable name, three parts got a coordinate pair as their thickness, and the sim's loader dropped them without a word. → the loader should say what it dropped.
- **Words vs drawing** (2026-11-13): Adam's message paired the discs with the wrong gears; his drawing paired them right. → read the geometry first; follow the drawing and say so.
- **An exemption hid the clashes it was meant to forgive** (2026-11-16): "a follower and its cam are meant to touch" exempted the whole lever from the snail, so a lever arm and rack lying across the snail on the same level passed every check. → let off only a small disc round the touching point, and keep separate parts for separate levels.
- **A check that sounds right can be unsound** (2026-11-16): "click lift per degree of ratchet" couldn't tell a back slope from a steep face once the click's path ran oblique, and a gear check called every m1 gear uncuttable because its box clipped the neighbouring spaces. → give every new check a negative control that must fail before trusting it.
- **Cut outlines must all turn the same way** (2026-11-17): under the non-zero fill rule a clockwise window cut over an anticlockwise recess cancelled itself in the overlap, so the sim drew and checked material that wasn't there. → normalise every cut path's direction before combining them.
- **A check that runs on every change makes the tool unusable** (2026-11-17): the clash checks had quietly grown to 39 s and ran on every dot nudge, so the designer's first real edits locked the sim. → checks run when asked (or when the design is handed back), and time every check against the "about a second" an edit should take.
- **Snapping every edge to every nearby circle makes it worse** (2026-11-18): lining the plate's edges up with all the main plate's overlapping recess circles scalloped them into wiggles, and slivers at the rim shaved off the 1 mm perimeter steps. → snap only where an edge follows a reference for a few mm, never across a deliberate step, and look at the result before calling it refined.
- **A test tab restores its own saved copy** (2026-11-17): reopening a project in the scratch tab brought back its saved scene, so the new checks first ran on the old design (usefully: they failed it). → when loading a regenerated project for a test, clear that tab's saved copy first and confirm the part list is the new one.
- **A minimum wall breaks a well out through the plate's edge** (2026-11-23): the haute main plate takes down walls under 0.6 mm, and two bridge wells had come within 0.5 of the outline, so the resolver opened them through the edge and a top plate screw lost its thread. The design checker had passed: it read the drawn pockets, not the resolved plate. Keep every well 1.0 inside the edge, and check screws against the resolved tiers.
- **A ledge rule that cascades cuts islands loose** (2026-11-24): lowering every thin visible strip level by level took the 0.05 joint between two plates all the way down into a deep recess. That isolated the block under the transfer plate's foot, the resolver took it down as a free-standing island, and the anchor screw lost its thread. Count a well's clearance ring as part of the plate in it, lower a strip once to the highest surface really beside it, never touch a wheel's floor, and check screws against the resolved plate.
- **A check that doesn't model a part can't find its clash** (2026-11-24): A2's bearing sat 0.12 inside A1's teeth through two passes and every check, because bearings were holes, never solids. Adam asked for a fine-tooth review before cutting, and the stack-up found it in minutes. → every bought part (bearings, screws, collars) is a solid in the clash check, and every production hand-off gets a stack-up per arbor.
- **Patching corners one pin at a time** (2026-11-28): two rounds of v3.3 house cleaning fixed each pinned corner by hand (sinking slivers with square patches, offsetting recesses), and each round dented walls nearby. Adam: "your rules keep crashing edges... rather than us chasing it every time we fix something and it breaks 6 more corners". The plate resolver itself left 114 such flaws in the pushed version. → a flaw a pin points at gets a check that counts every one like it (`tools/plates/edgecheck.py`, run on every build), and the fix goes in the rule that makes them (here the resolver's step 5). Hand patches on resolved geometry are a last resort, and get the same check afterwards.
- **Battery died mid-session** (2026-11-06): autosave kept the layout, but the log and undo history live only in the page and were lost on reload. A Save scene file is the durable copy. Test new code on a separate port (its own browser storage) so the designer's autosave is never touched.

---

## 10. Reference data

### 10.1 Gear math used in the sim

- Pitch radius rp = m·z/2; base rb = rp·cos α; tip ra = rp + m; root rf = rp − 1.25m; α = 20°.
- Involute flank at parameter t: radius rb·√(1+t²), angle −half + t − atan t, with half = π/(2z) + inv α. If rf < rb, a radial foot from rf; valley arc at rf.
- Centre distance = m·(z1 + z2)/2. Driven speed ω₂ = −ω₁·z₁/z₂.
- Tooth phase for meshing: ψ₂ = θ + π − π/z₂ + (θ − ψ₁)·z₁/z₂.
- Involute interference if ra > √(rb² + (a·sin α)²) for the partner's centre distance a. Undercut threshold z_min = 2/sin²α ≈ 17 at 20°.
- Collision model (2.5D): every element a disc/cylinder about Z; separation = max(side gap, vertical gap); clash if under the minimum gap (real mm ÷ print scale); envelope check against movement Ø.

### 10.2 The clock preset (as built 2026-11-05)

Going train from the 43 mm (19‴) example in [Chapter VI: The Train](https://abbeyclock.com/gbk/gbk6.html): barrel 90 → center pinion 12; center wheel 80 → third pinion 10; third wheel 75 → fourth pinion 10; fourth wheel 75 → escape pinion 8; escape wheel 16. → 18,000 vph (5 beats/s), barrel 1 rev / 7.5 h.

| Mesh | Gears | Module | Height (mm) |
|---|---|---|---|
| s_barrel | barrel teeth 90 / center pinion 12 | 0.20 | 0.30 |
| s_center | center wheel 80 / third pinion 10 | 0.15 | 3.00 |
| s_third | third wheel 75 / fourth pinion 10 | 0.15 | 3.70 |
| s_fourth | fourth wheel 75 / escape pinion 8 | 0.15 | 4.40 |
| s_mdrive | minute-drive wheel 40 / minute intermediate pinion 20 | 0.22 | 4.85 |
| s_minute | minute intermediate wheel 40 / minute wheel 80 | 0.15 | 5.35 |
| s_hour1 | hour-drive pinion 12 / intermediate wheel 48 | 0.25 | 5.90 |
| s_hour2 | intermediate pinion 14 / hour wheel 42 | 0.25 | 6.60 |
| solo | escape wheel 16 | 0.35 | 5.10 |

Rates: center 1 h CW; barrel 7.5 h CCW; third 7.5 min CCW; fourth 60 s CW; escape 6 s CCW; minute intermediate 30 min CCW; minute wheel 1 h CW; hour intermediate 4 h CCW; hour wheel 12 h CW.
Hands: hour 5 mm @ 7.6; seconds 4.5 mm @ 7.6; minute 9 mm @ 8.0. Movement Ø 43 mm; minimum gap 0.05 mm.

### 10.3 Proven export numbers

- Gear m0.5, z24, 3 mm bore, 2 mm thick: CadQuery bbox 12.9995 × 12.9995 × 2.0000 mm; Fusion 12.999 × 12.999 × 2.000; Fusion re-import of the CadQuery STEP: 1 body, 627 faces.
- Browser vs CadQuery volume: 207.7252 mm³ (m0.5 z24), 288.7127 mm³ (m0.3 z60), exact match.
- True bounding box needs `BRepBndLib.AddOptimal_s(shape, box, False, False)`; the default box is tolerance-enlarged.

### 10.4 Hemistitch (ChatGPT artifacts, wrist scale)

- **Compact Candidate C1:** 43 × 30 mm envelope, Ø20 hour and minute discs. Hours R12 → A36 (3:1) → A12/B24 (1:2) → B20/HL40 (1:2) = 1:12. Minutes R40 → M20 → MR40 = 1:1. Rides on an NH35 base.
- **Motion Works Study 029:** 37 × 37 mm, three transmissions (seconds 100:173:100 idler-coupled, minutes 15→90→15→150 = 1:60, hours 12→48→12→36 = 1:12), modules 0.072–0.1875, Z 6.1–11.2 mm, bridges 5 mm wide × 2 mm thick.
- **Case read from Adam's reference (top-down):** near-square body, big corner radii (~¼ side), barely-there sagitta on all four sides, four lug tabs projecting straight up and down from the top and bottom edges, separate bezel step, crown at 3, four caseback screws, exhibition back with 4-spoke balance.

### 10.5 Motor and electronics "bible" (Hemistitch demonstrator, ordered 2026-11-03)

- HiLetgo GA12-N20 metal gearbox, **3 V, 15 RPM output** (≈1000:1), 3 mm D-shaft × 9 mm, body 24 × 12 × 10 mm, comes plate-mounted (2-pack).
- DRV8833 dual H-bridge; ESP32-C from Adam's bin; RTC modules on hand; NTP/RTC timing; PWM speed trim; continuous DC drive, not a stepper (keep "see the gear train do the reduction").
- Notes: PWM burst for cold start; a single Li cell (3.0–4.2 V) sits inside the motor range; output drifts with cell voltage and firmware trims it. Proof-of-concept accuracy, not GMT precision.
- 2026-11-10: the N20 can't creep slowly enough to drive the barrel (it would need ~3,600:1 more). Claude proposes a geared micro stepper in its place (§10.8). The intent above still holds: the visible acrylic train does every reduction, and the stepper only stands in for the spring.

### 10.6 AXIS v1 (case reference)

Repo `Next-Step-Inc/bspk-axis-v1`: 50 × 29 mm tonneau case, 16.72 mm tall, two NH05/NH35 movements each driving a 16 mm × 0.20 mm carbon-fibre disc, 24 mm strap width. Scale ~4× for an ~8" desktop piece. Its `PARAMETERS.md` `[INTENT]` tags inspired §6.6.

### 10.7 Toolchain and links

- Three.js r128 (cdnjs) + OrbitControls and TransformControls from `three@0.128.0/examples/js`.
- CadQuery 2.8.0, cadquery-ocp 7.9.3.1.1, Python 3.14.4, venv at `.venv`.
- Repo: https://github.com/adamontherocks/bspk-studio · Pages: https://adamontherocks.github.io/bspk-studio/
- Artifacts: Gear Composer v0.1 https://claude.ai/artifact/L3UrsmLntHYJRhg7twhLCb · BSPK Studio v0.1 (cushion, superseded) https://claude.ai/artifact/MghKPXzLwiGdi7rEAjep1b
- Hardware: 3D printer (FDM), Makera Z1, xHorse WM-100 (incoming), XSnow metal printer (watching).

### 10.8 Hemistitch prototype (desktop, started 2026-11-10)

Claude's numbers, **PROPOSED** until Adam approves; the givens are in the 2026-11-10 entry of §4. Once built, the scene carries the locks and this is the paper copy.

**Size chain.** The cutter sets the tooth size; the tooth size sets the smallest pinion and the wheel a 4:1 stage needs; the motion works' reach between the two disc arbors caps the scale.
- 1 mm cutter → module 1.0 → 12-leaf pinion Ø14 → 48-tooth wheel Ø50 → motion works reach 54 mm → **2.5× the AXIS layout**: case ≈ 125 × 73 mm (77.5 at the centre), discs Ø47.5, 52.5 mm apart (±26.25).
- Everything scales with the cutter: 0.8 mm → 2.0× (case ≈ 100 mm). 1 mm is proposed first for tooth strength where the barrel drives the whole train, and because ±0.15 mm machine error is a smaller share of a bigger tooth.

**As built (H2, 2026-11-10).** Opened from Project → Open. Changes from the proposal below, all found while laying it out:
- **Barrel 42 teeth, not 48** (3.5:1, the barrel turns once in 3.5 h). With 48 its drum hung ~10 mm past the case corner; with 42 it's 4.5 mm (the only part outside the 2.5× case). Center wheel 48 still clears the barrel's arbor.
- **Motion works 12 → 48 then 14 → 42, not 12 → 48 then 12 → 36.** The 48-tooth minute wheel reaches 24.7 mm; 24 mm from the hour arbor it would hit the hour wheel's stud. With a 14-leaf minute pinion the minute wheel sits 28 mm from the hour arbor (1.8 mm clear), and the hour wheel (42 teeth, Ø43.4) is still smaller than its disc (Ø47.5). Reach 30 + 28 = 58 mm.
- **Profile shift**: every pinion +0.3, every wheel −0.3, so 12-leaf pinions aren't undercut and no mesh shows tooth interference; centre distances unchanged. The 1 mm tool still fits the shifted 12-leaf pinion's root (about 0.04 mm to spare each side: the test piece will tell).
- **Layers** (2.8 mm acrylic, 0.5 mm apart, from z = 1.0): L0 barrel teeth and center pinion, fourth wheel and escape pinion; L0–L1 the barrel drum; L1 third wheel and fourth pinion; L2 center wheel and third pinion, escape wheel, faux fork and balance; L3 kept free for the front plate; L4 cannon pinion and minute wheel; L5 minute pinion and hour wheel; L6 the two discs (top at 23.6 mm). The minute disc sits over a one-layer spacer above the cannon pinion; the hour disc sits directly on the hour wheel.
- **Arbor rule used for the starting layout** (the sim doesn't check it yet; rods arrive in H5): a going-train wheel must stay 2 mm clear of every other going-train arbor, because the rods run plate to plate through all three train layers; arbors at least 8 mm apart for the bearing pockets. The minute wheel and hour wheel ride on studs above the front plate, so they're free of that rule. The layout was found by a search over swing angles and layers; tightest clearances 0.5 mm.
- Locked: both discs (so the disc size, the 52.5 mm spacing and the two disc arbors stay put). Speeds are checked: minute disc 1 turn / h, hour disc 1 turn / 12 h, faux escape wheel 1 turn / min. The minute disc reads 0–55 and the hour disc 12, 1–11, at an index at each disc's 3 o'clock (OPEN: one index or two).
- Export note for H7: gear.html's CadQuery template doesn't know profile shift yet; it has to before these gears are cut.
- The barrel numbers for the pod change with 42 teeth: with the 40-tooth ring, 19,867 steps per barrel turn, ~1.6 steps a second; barrel to escape is 210×, so ~3.8° of escape wheel per step.

**Train as proposed** (module 1.0, involute 20°, all pinions 12 leaves):

| Stage | Teeth | Ratio | Speed | Wheel Ø | Centres |
|---|---|---|---|---|---|
| Barrel → centre | 48 → 12 | 4:1 | barrel 1 turn / 4 h | 50 | 30.0 |
| Centre → third | 48 → 12 | 4:1 | centre 1 turn / h (minute disc) | 50 | 30.0 |
| Third → fourth | 45 → 12 | 3.75:1 | third 1 turn / 15 min | 47 | 28.5 |
| Fourth → escape | 48 → 12 | 4:1 | fourth 1 turn / 4 min; escape 1 turn / min | 50 | 30.0 |
| Cannon pinion (under the minute disc) → minute wheel | 12 → 48 | 4:1 | | 50 | 30.0 |
| Minute pinion → hour wheel (under the hour disc) | 12 → 36 | 3:1 | hour disc 1 turn / 12 h | 38 | 24.0 |

- Barrel to escape wheel: 240× faster. Same five arbors as a watch train, with ~4:1 stages instead of ~8:1, so the escape wheel turns once a minute instead of ~10×.
- The minute disc and the cannon pinion are one compound part on the centre arbor (no idler, so no slack in the minute reading). The hour disc sits on a 36-tooth wheel, smaller than the disc. The minute wheel's arbor lands at the hour disc's rim, so it must stop below the disc layer.
- Disc direction comes from which way the motor turns; no extra gears.

**Barrel drive.**
- Geared micro stepper: a 15 mm "15BY" stepper on an N20-size 12 × 10 mm gearbox (sold as GM12-15BY / GM15BY), 18° step, ~1:298 → 5,960 steps per output turn, 3 mm D-shaft. Seller specs disagree (coil 9 or 30 Ω, shaft length, ratio), so confirm the drawing before buying; a lower coil resistance gives more torque from one Li cell.
- A 12-leaf pinion on its shaft drives a 36-tooth internal ring in the drum (3:1): 17,880 steps per barrel turn, ~1.24 steps a second for 1 turn / 4 h. The ESP32-C keeps time and steps to match, so the speed is exact by program.
- Each step moves the escape wheel ~4.8°, so it ticks about once a second.
- Driver: the DRV8833 already on the list drives a 2-phase stepper in full steps. Pololu's DRV8834 carrier (2.5–10.8 V, microstepping) is the upgrade if the ticks should be smoother.
- **AGREED: a motor pod.** The motor (~25 mm long with its gearbox, to confirm), driver, ESP32 and LiPo live in a separate pod that clicks onto the back plate behind the barrel. Its pinion reaches through a hole in the back plate into the drum's internal ring. Two locating pins in the back plate set the mesh distance every time it clicks in; a clip or magnets hold it. Keep it to the barrel's footprint so the movement stays visible from the back. With the pod off, the train turns freely by hand. Until the motor is in hand, the sim carries the pod as a placeholder block.
- Pod detail for later: with a 36-tooth ring the pinion hole leaves only ~1 mm of plate beside the barrel's bearing pocket; a 40-tooth ring (14 mm off the barrel axis) leaves ~3 mm. 40 teeth → 19,867 steps per barrel turn, ~1.4 steps a second.
- Rejected: running the N20 slowly from the ESP32 (a DC motor can't creep 3,600× below its speed, and jumps get multiplied 240× at the escape wheel); a slower DC gearmotor (~1,000,000:1 overall); an acrylic reduction inside the drum (module-1 gears are too big for the ~3,600:1 needed).
- Risk: drag at the fast end is multiplied 240× at the barrel. Fast-end bearings run without shields or grease (a drop of light oil), and the train must turn freely by hand at the barrel before the motor goes on.

**Makera Z1 rules (Makera's figures).** Work area 200 × 200 × 100 mm; resolution 0.02 mm; spindle runout 0.01 mm; 150 W, up to 13,000 rpm; 1/8" collet. Derived: through-cuts with a 1 mm tool → inside corners ≥ 0.5 mm radius, slots ≥ 1.1 mm, module ≥ 1.0. Arbor spacing opened 0.1 mm for backlash (a review measured ±0.15 mm in aluminium). First cut: a test piece with 3 mm bores, 6 mm pockets and one pinion, to set the press-fit sizes.

**Cutter (1 mm AGREED).** What matters: 1.0 mm cutting diameter, flat (square) end, cutting length at least 3.2 mm (4 mm is better: 2.8 mm through plus a little into the spoilboard), 1/8" shank, carbide, 1 or 2 flutes. Budget packs with a 1.0 mm size (Genmitsu FN10A, FoxAlien flat-nose set) are fine if the listing confirms that length. Genmitsu FN10A ($27.99, sainsmart.com, 2026-11-10): ten 2-flute flat end mills, 1/8" shank, sizes 0.8 / 1.0 / 1.5 / 2.0 ×4 / 2.5 / 3.175 ×2, cutting lengths 4–22 mm, rated for acrylic; one 1.0 mm per pack. Rejected: a 1 mm × 20 mm-reach 4-flute coated steel bit on a 4 mm shank (Harfington 1309988): wrong collet, too many flutes for acrylic chips, needlessly long and whippy. Premium option, not needed at ±0.15 mm: Harvey Tool #989040 (1.02 mm, 3.05 mm cut, 8.3 mm reach, plastics grind, $93.50 on 2026-11-10).

**Bought parts.** About 14 bearings (two per train arbor, two for the hour arbor, two in the minute wheel); 3 mm rod for about 8 arbors.

**OPEN.** Does the hour number glide (what gears do) or jump once an hour (needs a jump mechanism)? Where is the minute disc's indicator? Time setting (a slip clutch on the centre arbor plus a knob) comes with the bridges.

---

## 11. Glossary

- **Axis** — the centre line a group of parts turns on. Not a part: no size, never collides. Shafts, studs, jewels and bearings are parts you add to an axis.
- **Arbor / shaft** — the axle a gear turns on or with. **Pinion** — a small gear (few teeth, "leaves"). **Wheel** — a large gear.
- **Module (m)** — tooth size; meshing gears must share it. **Mesh / stage** — one pair of meshing gears. **Compound** — wheel and pinion fused on one arbor.
- **Plate / bridge / pillar** — the structure holding shaft ends; bridges can cantilever.
- **Lock** — designer-owned; auto-adjust never touches it. **Unlocked** — engineer may adjust.
- **Live-follow** — unlocked parts adapt while you drag. **Report / Evaluate** — conflict report with options. **Auto-correct** — engineer applies fixes, previewed. **Intervene** — ask Claude.
- **X-ray** — see-through mode over the live mechanism while sketching. **Keep-out zone** — area swept by a moving part. **Snap** — points lock to axis centres and part edges.
- **Ball** — an edit point on a sketched edge: filled = sharp, hollow = smooth. **Cage** — the edges that define a sketched part; surfaces fill between them.
- **Extrude to next contact** — push a sketch until it would hit a part, less the minimum gap.
- **Minimum gap** — clearance in real mm between non-meshing parts, sideways and vertical; independent of print scale.
- **Print scale** — multiplier from design size to printed size for the desktop beta.
