## Optical parameter test - Dispense height and tip reuse

```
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
## Experiment 3
```
Define the pipetting heights, labware, and volumes. Enable pre-wetting.
Define six runs, each with a run ID, one fluorescein source well,
four receiving wells, a 5 mm dispense height, and a Fresh or Reuse tip policy.
Reserve E9–E12 on the receiving plate as buffer-only blanks.

Set the expected design counts:
    Six runs, 24 test wells, four blanks, and three runs per tip policy.

Set the P20 transfer settings:
    Aspirate 1 mm above the source well floor at 0.4× the default rate.
    Dispense into the receiving well at 0.5× the default rate.

Define how to pre-wet a tip:
    Aspirate 20 µL of fluorescein and return it to the same source well,
    at the same height and rate used for aspiration.

Define the P20 transfer:
    Aspirate 20 µL, touch the tip to the source well wall, and dispense
    5 mm above the receiving well floor. Blow out at the same position.

Define the run loop:
    Log each run and transfer fluorescein to its four receiving wells.
    Fresh — pick up and pre-wet a new tip before each transfer.
    Reuse — pick up and pre-wet one tip before the first transfer.
    Discard fresh tips after each transfer and reused tips after the fourth.

Load the deck and check the plate map before pipetting.
Stop if any well is assigned twice on the same plate, the design counts
do not match, or a run is out of order, has fewer or more than four
receiving wells, or uses a dispense height other than 5 mm.

Prepare both plates with the P300:
    Use one tip to add buffer from A7, 100 µL per test well and 120 µL per blank.
    With a new tip, add 204 µL of fluorescein from A1 to each source well.

Execute runs 1–6 at 5 mm.
```
