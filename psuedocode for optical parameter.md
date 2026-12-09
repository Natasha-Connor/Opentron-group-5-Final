## Optical parameter test - Dispense height and tip reuse

```text
Define the pipetting heights, labware, and volumes.
Define 18 runs, each with a run ID, one fluorescein source well, four receiving wells, a dispense height, and Fresh or Reuse tips.
Reserve E9–E12 on the receiving plate as buffer-only blanks.

Set the expected design counts for later checks:
    18 runs, 72 test wells, four blanks, and three runs per height × tip policy.

Set the P20 transfer settings:
    Aspirate 1 mm above the source well floor at 0.4× the default rate.
    Dispense at 0.5× the default rate.

Define the P20 transfer:
    Aspirate 20 µL, touch tip, then dispense
    and blow out at the same position.

Define the run loop:
    Log each run and transfer fluorescein to its four receiving wells.
    Fresh - pick up and discard a tip for each transfer.
    Reuse - pick up one tip before the run and discard it after the fourth transfer.

Load the deck and check the plate map before pipetting.
Stop if any well is assigned twice on the same plate, runs are out of order, any run has other than four receiving wells, or the design counts do not match.

Prepare both plates with the P300:
    Use one tip to add buffer from A7, 100 uL for test well and 120 uL for blank.
    With a new tip, add 204 uL of fluorescein from A1 to each source well.

Run the 5 and 6 mm conditions (runs 1–12), then the 3 mm condition
controls (runs 13–18).
```
