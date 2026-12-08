# ReadMe — Team 5 — siRNA TRANSFECTION (96-WELL, OT-2)

## AUTHORS

Sonam Tobgay
Natasha Connor
Hyejeong Kang

MRes Systems & Synthetic Biology, LIFE70039 Opentrons Hackathon 2026.
**Client:** Maria Weinert, Skene lab — *Genetic manipulation of cells in high-throughput*.

---

## Overview

This protocol automates **lipid-based siRNA transfection of adherent cells in a 96-well plate** on an Opentrons OT-2. It is the client's 12-well protocol scaled down by a factor of ten.

That scaling is what creates the problem the protocol is built around: at 96-well scale the recipe calls for **0.2 µL of siRNA and 0.2 µL of Lipofectamine per well**, and neither can be pipetted at that volume by any pipette on the robot. Two design decisions follow from it, and they shape everything else:

1. **Reagents are batched, not metered per well.** Each condition's siRNA arm is made up for a batch of ten wells at once, so the robot draws 2.0 µL of siRNA instead of 0.2 µL. The complex is then dosed out at 20 µL per well. The run deliberately makes more complex than it uses — that surplus is the price of a pipettable volume.
2. **Lipofectamine is diluted once for the whole plate.** A single master mix (split across as many tubes as it needs) means the neat reagent is drawn once per run as a ~50 µL volume, never as 0.2 µL per well.

The user tells the Opentrons App how many siRNAs they are screening, how many replicates and which controls to include. The protocol then works out every volume, builds its own plate map, prints a bench sheet of what to load where, refuses to start if the run cannot physically work, and executes the transfection.

Transfection is a good automation target because it is repetitive, sub-microlitre and time-sensitive: a 96-well screen is hundreds of small pipetting steps that must be identical, and every well should see its complex after the same incubation. Done by hand it is the slowest and most error-prone step of a screen.

### A fresh tip for every transfer

There is **no pre-wetting step anywhere in this protocol**, and that is deliberate. A tip that has dispensed once is wetted and delivers slightly more than a dry one. Every tip in this run performs exactly one draw and one dispense, so the dry-tip shortfall is an offset shared identically by every condition rather than a spread between them. The fresh tip is what holds the wells to each other — it is not an economy to trim.

### Why the dose goes *into* the medium

The final 20 µL is delivered with the tip 3 mm above the well floor, inside the medium, not released from above it. A 20 µL drop leaving a tip in air does not always leave cleanly; transferring by contact with the liquid surface is more reliable. The limits on that height are therefore the **cell monolayer below** (the tip never gets closer to the cells than the medium change already does) and the **rim above** — not the liquid surface. Because a fresh tip is used for every single well, touching the medium carries nothing between conditions.

---

## Files in this folder

| File | What it is |
|---|---|
| `Team5_siRNA_transfection_96well.py` | **The protocol.** Robot-ready; upload this to the Opentrons App. |
| `ReadMe.md` | This file. |
| `Team5_pseudocode.docx` | High-level pseudo-code description (also submitted to Blackboard). |
| `labware/*.json` | Custom labware definitions — see below. |

### Custom labware (required)

Three labware definitions are **not** in the Opentrons standard library and must be imported into the Opentrons App (**Labware → Import**) before the protocol will upload or simulate:

| Definition | Used for | Deck slot |
|---|---|---|
| `costar3370flatbottomtransparent_96_wellplate_200ul` | cell plate, prep plate | 1, 2 |
| `4ti0131_12_reservoir_21000ul` | growth medium / Opti-MEM, and waste | 5, 4 |
| `e14151500starlab_24_tuberack_1500ul` | room-temperature tube rack | 8 |

To simulate from the command line, pass the folder holding them:

```bash
opentrons_simulate -L ./labware Team5_siRNA_transfection_96well.py
```

---

## Quick start

1. Import the three custom labware definitions into the Opentrons App.
2. Upload `Team5_siRNA_transfection_96well.py`.
3. Fill in the parameter form (see **Run parameters** below). Defaults are a 12-siRNA screen in triplicate with all three controls and a medium change.
4. **Read the bench sheet** the protocol prints in the run preview. It lists every tube and reservoir channel with its slot, well and volume, the plate map, the mixing settings and the tip count for that exact run. Load the deck from it — not from this ReadMe, because the numbers change with the parameters.
5. Run Labware Position Check on all nine labware, then start.

Load the chilled block only once the Temperature Module has reached 10 °C.

---

## Deck layout

```
 10  (empty)        11  (empty)          12  fixed trash
  7  siRNA tubes*    8  RT tube rack      9  P20 tip rack 2
  4  waste           5  reservoir         6  P300 tip rack
  1  cell plate      2  prep plate        3  P20 tip rack 1
```
\* chilled aluminium block on the Temperature Module, 10 °C.

- **Pipettes:** P300 single-channel (left mount), P20 single-channel (right mount, drawing from both P20 racks).
- **Slot 7 (10 °C):** targeting siRNAs `A1 → D2` in load order, scrambled control in `D6`. 10 °C rather than 4 °C: a compromise between the siRNA's preferred temperature and how long the module takes to get there.
- **Slot 8 (ambient):** `A1` neat Lipofectamine; `A2`, `A4`, `A5`, `A6` reserved for master-mix tubes and **left empty** — the robot fills however many it needs.
- **Slot 5:** growth medium in `A1`/`A2`, Opti-MEM in `A12`/`A11` — opposite ends of the reservoir, so a tip crossing between them can never drip one into the other.
- **Slot 4:** waste over channels `A1–A6`, each capped, so the tip never dispenses into a channel that has filled to its own height.

**Why two tube racks.** Lipofectamine must not be chilled — cold reagent is viscous and pipettes badly — so the lipid and the master-mix tubes sit at room temperature in slot 8, leaving the Temperature Module for the siRNAs alone.

**Why two P20 racks.** At the maximum configuration (20 siRNAs × 4 replicates) the fresh-tip-per-transfer rule needs 110 P20 tips. One rack holds 96.

---

## Run parameters

Set in the Opentrons App before each run; no code editing needed.

| Parameter | Default | Range | What it does |
|---|---|---|---|
| Number of siRNAs | 12 | 1–20 | Targeting siRNAs, loaded `A1` onward in the chilled block |
| Replicate wells per condition | 3 | 1–4 | Cell wells per condition. The batch is fixed, so this does **not** change any draw volume |
| Lipid stand time (min) | 5 | 0–30 | Diluted Lipofectamine stands before the arms are combined |
| Complex incubation (min) | 20 | 1–60 | Complex formation before delivery |
| Change the medium first | on | yes/no | Fresh medium before dosing, always at the start of the run |
| Scrambled control | on | yes/no | Scrambled siRNA — tests sequence specificity |
| Reagent-only control | on | yes/no | Lipofectamine with no siRNA — tests reagent toxicity |
| Untransfected control | on | yes/no | Medium change only — the untouched baseline |

Everything else is a fixed constant in Part 1, because it is a property of the recipe or the hardware rather than of the run: 0.2 µL siRNA and 0.2 µL Lipofectamine per well, 10 µL Opti-MEM per well, a 20 µL dose, cells arriving in 100 µL, a 60 µL exchange, a batch of 10 wells, all tip heights, flow rates and dead volumes.

---

## What the robot does

| Step | Pipette | Action |
|---|---|---|
| 0 | P300 | Medium change, one column at a time: 60 µL to waste, 60 µL fresh back (if switched on) |
| 1a | P300 | Opti-MEM into every prep well — **one tip for all of them** |
| 1b | P20 | siRNA / scrambled dispensed *under* the standing Opti-MEM, fresh tip each |
| 1c | P300 | Each arm mixed, **fresh tip per well** |
| 2 | P300 | Opti-MEM into the master-mix tube(s), one tip |
| 3 | P20 → P300 | Neat Lipofectamine into the master mix, then mixed; stand |
| — | — | Complex incubation |
| 4 | P300 | Master mix into every prep well and mixed gently — these are the complexes |
| 6 | P20 | 20 µL into each cell well, tip in the medium, **fresh tip every well** |

Finally the Temperature Module is switched off and a summary printed.

**Not automated:** cell plating, the post-transfection medium change at ~16 h, and the 24–96 h incubation.

**Order matters in step 1.** Opti-MEM goes in *first*, and the siRNA is dispensed underneath its surface. Two microlitres shaken off a dry tip onto dry plastic is unreliable — tip and well are both hydrophobic, so part of the drop rides back up with the tip. Delivered under 100 µL of standing Opti-MEM it wicks off cleanly, and distributing it is then the mixing step's job, which does it better than the incoming stream would.

---

## Plate map

The protocol builds the map itself and prints it in the bench sheet.

- **≤ 12 conditions:** one condition per column, replicates down the rows.
- **> 12 conditions:** conditions down the rows in blocks of 8, replicates side by side — so 15 conditions × 3 replicates occupies columns 1–6 instead of overflowing the plate.

At defaults (12 siRNAs + 3 controls = 15 conditions) the run fills columns 1–6, rows A–H in the first block and A–G in the second; H4–H6 stay empty. Turn the controls off and 12 conditions fits the simpler mode: columns 1–12, rows A–C.

---

## Volumes

Everything follows from the per-well recipe and the batch size.

- **One arm** = (0.2 µL siRNA + 10 µL Opti-MEM) × 10 wells = **102 µL**.
- **One complex** = two arms = **204 µL** per prep well, of which `20 µL × replicates` is used. At three replicates 144 µL is left over.
- **The master mix** is one shared lipid arm for every dosed condition, plus 15 % and 15 µL tube dead volume. The protocol works out how many conditions fit one 1.5 mL tube and splits the mix across as many tubes as it needs, assigning each condition to one.
- **The medium change** is a fixed 60 µL out and 60 µL back. The surface falls to 40 µL, while aspirating at 1 mm above the floor holds ~37 µL below the tip — so the tip stays in liquid throughout rather than drawing air at the end of the stroke.
- **The mixing stroke** is sized from the well's geometry: enough to turn the arm over without the tip breaking the surface.

**Worked example — defaults (12 siRNAs, 3 replicates, all three controls, medium change on):**

| | |
|---|---|
| Conditions / wells | 15 conditions, 45 wells (42 dosed, 3 untransfected), columns 1–6 |
| Arm | 102 µL = 2.00 µL siRNA + 100 µL Opti-MEM |
| Complex per prep well | 204 µL; 144 µL left after three doses, standing 3.90 mm |
| Load per siRNA tube | 20 µL |
| Neat Lipofectamine | 50 µL in S8:A1 |
| Master mix | 2 tubes (S8:A2, S8:A4), 836 µL each, serving 7 conditions each |
| Reservoir | 5000 µL growth medium (A1), 5000 µL Opti-MEM (A12) |
| Waste | 2.7 mL across channels A1–A2 |
| Medium change | 60 µL off, 60 µL back; dosed wells end at 120 µL |
| Mixing | 2 × 52 µL at 120 µL/s, then 1 × 52 µL at 60 µL/s |
| Tips | 56 × P20, 43 × P300 |

---

## Preflight checks

Before the first move, the protocol tests the whole plan and raises a single error listing everything wrong, each with its fix. Among other things it checks that:

- every metered volume sits inside the P20's 1–19.5 µL and the P300's 20–299.5 µL working range;
- the complex fits the prep well — not to the brim, but to 80 % of its depth, computed from the plate's own geometry;
- the prep well is still deep enough after the last dose for the tip to reach liquid, and says what to raise `BATCH_WELLS` to if it is not;
- the mixing stroke is above the P300's minimum, so an arm cannot silently go unmixed;
- enough master-mix tube positions are listed for the number of tubes needed;
- the P300's tube height is not lower than the P20's — it is the wider tip and fouls the cone first;
- removing 60 µL does not drop the surface below the tip, which would draw air and under-remove;
- the delivery height clears the monolayer and stays under the rim;
- the reservoir holds enough top-ups, the waste channels can take everything removed, and both tip counts fit the racks on the deck.

This is what makes the protocol safe to hand to someone else: a wrong setting produces an error message, not a ruined plate.

---

## Pipetting optimisation and tip usage

| Technique | Where | Why |
|---|---|---|
| Fresh tip per transfer | every draw/dispense pair | Wetted tips deliver more than dry ones; one tip per transfer makes the shortfall a shared offset instead of well-to-well variation |
| Batching ×10 | siRNA arms | Turns an unpipettable 0.2 µL into a 2.0 µL draw |
| Shared master mix | Lipofectamine | Turns 0.2 µL per well into one ~50 µL draw per run |
| Slow aspiration (40 %) | all accurate transfers | Small volumes draw short at speed |
| `touch_tip` after tube draws (20 mm/s) | all tracked aspirations | Sheds the droplet clinging to the outside of the tip |
| 1 s delay before withdrawing | all tracked draws | Lets the volume equalise before the tip leaves the liquid |
| Dispense under the surface | prep wells, tubes | Liquid is laid in rather than dropped through air — no foam, and 2 µL cannot ride back up on a hydrophobic tip |
| Two-speed mixing (2 fast, 1 slow) | arms, master mix, complexes | Fast strokes turn the well over; the final slow stroke settles it. Complexes are mixed at a lower top speed because they shear |
| Mixing low-to-high | arms | Draws from 1 mm and returns near the surface, turning the well over rather than stirring one spot |
| Separate tube heights per pipette | all tube work | The P300 is the wider tip and must stay higher in the cone (2.0 mm) than the P20 (1.0 mm) |
| Dispense from inside the rim + `blow_out` | medium top-ups, Opti-MEM | Tip never touches the liquid, so one tip can serve many wells |
| `prepare_to_aspirate()` after a blow-out | medium change | Otherwise the plunger resets over the *cell* well on the next aspiration, which looks like a double aspiration |
| Surface-tracking tip height | every well and channel | The tip follows the calculated liquid level instead of plunging to the floor or hanging in air |
| `SAFE_Z` travel between labware | every labware-to-labware move | The Temperature Module block stands 129 mm and the OT-2 does not path-plan around it. Moves within one labware stay low and fast |
| Explicit tip selection | every `pick_up_tip` | Letting the API choose could plan a low hop past the Temperature Module |
| Volume tracking | everywhere | The OT-2 cannot sense liquid, so the protocol keeps a running total for every vessel and aims from it |

**Tip usage.** One tip pours all the Opti-MEM and one tip per column refills the medium, because neither ever touches a well's contents. Everything that enters a liquid gets its own tip. At defaults that is 56 P20 + 43 P300; at the maximum configuration, 110 P20 — which is why there are two P20 racks on the deck.

---

## Testing

- **Simulation:** run in `opentrons_simulate` across the parameter range, checking the plate map, bench sheet, volumes and tip counts, and that impossible settings are caught by the preflight rather than by the robot.

| Configuration | Result |
|---|---|
| 12 siRNAs × 3, all controls (defaults) | Runs. 15 conditions, 45 wells, 56 P20 + 43 P300 tips, 2 master-mix tubes |
| 20 siRNAs × 4, all controls | Runs. 23 conditions, 92 wells, 110 P20 + 71 P300 tips, 2 × 1305 µL master mix — the maximum configuration |
| 9 siRNAs × 3, all controls | Runs. 12 conditions, 36 wells, column-per-condition layout, 44 P20 + 49 P300 tips |

- **Wet run on the OT-2:** run in the Student Biofoundry with **water and dye** in place of cells and reagents, to check deck layout, labware positions, tip heights over the tube block, travel height over the Temperature Module, and the behaviour of the in-medium dispense.
- **Not yet done:** a run with cells and real reagents. Transfection efficiency has not been measured.

---

## Problems encountered and solved

- **Small-volume pipetting accuracy.** The scaled-down recipe needs 0.2 µL of siRNA and 0.2 µL of Lipofectamine per well — below any pipette on the robot. Solved structurally rather than by technique: siRNA arms are batched for ten wells (2.0 µL draws) and the Lipofectamine is diluted once for the whole plate (~50 µL draw). The preflight blocks any configuration that would still fall below 1 µL and states how much weaker the stock would need to be.
- **Calibration values that change between sessions.** Tip heights that worked one day fouled the next. All heights are now named constants in one block at the top of Part 1 with the reasoning written beside them, so they can be re-jogged in one place, and Labware Position Check on all nine labware is part of the start-up routine.
- **Tube geometry versus the labware definition.** The 1.5 mL tubes are conical, but their definition treats them as cylinders. Working to the nominal dimensions left the tip without clearance near the floor and it could not aspirate properly, so the protocol works a deliberate extra gap above the floor — and uses a *different* gap for each pipette, because the P300's wider body fouls the cone before the P20's does.
- **2 µL that would not leave the tip.** Dispensing siRNA onto dry plastic failed: both tip and well are hydrophobic and part of the drop rode back up. Reversed the order — Opti-MEM first, siRNA dispensed under its surface — and let the mixing step distribute it.
- **Arms that were stirred rather than mixed.** The mix now draws low and returns near the surface, turning the whole well over, in a fast-then-slow pattern; a preflight check refuses any configuration where the stroke would fall under the P300's minimum and leave an arm unmixed.
- **Crash risk over the Temperature Module.** The OT-2 plans a straight move and does not check what lies between; the module's block stands 129 mm while everything else is under 32 mm. Every labware-to-labware move rises to 140 mm first, and tips are picked by name so the API cannot plan a low hop of its own.
- **A master mix too big for one tube.** At higher condition counts the shared mix exceeds 1.5 mL. The protocol now works out how many tubes it needs, assigns conditions between them evenly, and prints the fill volume for each.
- **Double aspiration during the medium change.** After a blow-out the plunger sits past bottom, and the next aspiration would reset it over the cell well. The plunger is now explicitly re-prepared at the waste channel instead.
- **Waste filling to the height the tip dispenses at.** Waste is spread over six channels with a per-channel cap, and the protocol moves to the next channel that still has room.
- **Cells drying during a whole-plate medium change.** Draining every well before refilling any would leave the first wells near dry for roughly a quarter of an hour. The change runs column by column — drain, refill, move on — with two tips per column so a tip that has touched spent medium never nears the clean reservoir.

---

## Known limitations and future work

- **The batch wastes reagent.** Each prep well holds 204 µL of complex and only 60 µL is used at three replicates, so roughly 70 % is discarded. That surplus is what makes the siRNA draw pipettable, and it is a deliberate trade — accuracy bought with reagent — but a variable batch size tied to the replicate count would recover most of it for larger runs.
- **Single-channel only.** The medium change is the slowest part of the run; an 8-channel P300 would cut it dramatically, at the cost of the per-well control the column-by-column logic currently has.
- **No liquid sensing.** The OT-2 cannot see liquid, so all tip heights come from tracked volumes. A short-loaded tube is not detected — the protocol only reports what it expected.
- **One source rack, one destination plate.** 20 siRNAs plus controls is the ceiling; a second plate would need a destination-plate loop.
- **Loading order is fixed** (`A1` onward). A CSV plate map, as in the cherry-picking protocols, would let a user load tubes in whatever order they already have them.
- **Biological validation outstanding:** a run with a fluorescent siRNA or a known knockdown target, to confirm that automated complexes transfect as well as hand-made ones.

---

## Changing the protocol

| If you want to change… | Edit… |
|---|---|
| Number of siRNAs, replicates, timings, controls, medium change | Nothing — use the parameter form |
| Per-well recipe, dose, batch size, medium volumes | Part 1, *Volumes* (`SIRNA_PER_WELL`, `OPTIMEM_PER_WELL`, `DOSE_UL`, `BATCH_WELLS`, `ARRIVAL_UL`, `EXCHANGE_UL`) |
| Labware, deck slots, tube positions | Part 1, *Names* |
| Tip heights, travel height, submerge depth | Part 1, *Heights* — re-jog on the robot before changing |
| Flow rates, mixing speeds and stroke counts | Part 1, *Speeds* |
| The order of operations | Part 8 only — Parts 1–7 define *how*, Part 8 defines *when* |
