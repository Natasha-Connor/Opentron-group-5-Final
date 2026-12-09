# Pseudocode - Genetic manipulation of cells in high-throughput
Code -
## Code A - Maincode
High-level summary

This code carries out siRNA transfection of cells on a 96 well plate. The user interacts with the code through the Opentron app interface to control experimental parameters, such as the number of siRNA conditions they want to transfect cells with, the number of replicates, types of controls, and incubation time. The code adapts to the user's choices, such as the cell plate destination wells and the numbers of mixing tubes and waste reservoirs, enabling flexible, high-throughput transfection. The code can also be quickly adapted to match different types of labware. Liquid volumes are calculated throughout the run to determine pipetting location.


The code follows the following protocol: 

Set-up:
1. Opens a user-controlled interface allowing them to choose set various experimental parameters.
2. Displays error messages if the entered values are beyond the protocol's range.
3. Calculates aspiration volumes based on user values and rounds to integers.
   
Run:
1. Chills siRNAs to 10 degrees C.
2. If chosen by user, it removes and replaces growth medium in the 96 well plate.
3. Mixes user-controlled numbers of siRNA conditions with Opti-MEM in a 96 well plate.
4. Mixes Lipofectamine with Opti-MEM in a 1.5ml tube (volume dependent on user's choice of siRNA conditions and replicates).
5. Pauses for a user-defined duration.
6. Transfers the 

## Main Code – Automated 96-Well siRNA Transfection

### Purpose

Adapt the client's 12-well siRNA transfection workflow to a 96-well plate. The OT-2 generates a plate map from the selected conditions and replicate count, optionally exchanges the growth medium, prepares the transfection mixtures, and delivers 20 µL to each assigned well.

### Inputs

- **Run settings:** 1–20 targeting siRNAs, 1–4 replicate wells per condition, optional medium exchange, Lipofectamine stand time, and complex incubation time.
- **Optional controls:** Scrambled siRNA, Lipofectamine-only, and untransfected.
- **Reagents:** siRNA stocks, Lipofectamine, Opti-MEM, and growth medium if medium exchange is enabled.
- **Labware:** A 96-well cell plate starting at 100 µL per well, an empty 96-well preparation plate, and P20 and P300 single-channel pipettes.

### Outputs

- A run log containing the plate map, reagent loading volumes, tube positions, and tip counts.
- A cell plate with 120 µL in each dosed well and 100 µL in each untransfected control well.

### Batch calculations

The protocol prepares a fixed 10-well batch per dosed condition. This increases the siRNA transfer from 0.2 µL per dose equivalent to 2 µL per preparation well. The selected replicate count determines how many 20 µL doses are taken from each batch.

| Component | Volume per preparation well |
| --- | ---: |
| siRNA dilution | 2 µL siRNA + 100 µL Opti-MEM |
| Lipofectamine-only control base | 102 µL Opti-MEM |
| Diluted Lipofectamine added to each dosed condition | 102 µL |
| Total after combining | 204 µL |

### Pseudocode

```text
BEGIN run(protocol)

  READ the run settings from the Opentrons App

  LOAD the cell and preparation plates in slots 1 and 2
  LOAD P20 tip racks in slots 3 and 9 and the P300 tip rack in slot 6
  LOAD the waste and reagent reservoirs in slots 4 and 5
  SET the siRNA rack in slot 7 to 10 °C
  LOAD the room-temperature Lipofectamine and master-mix rack in slot 8
  LOAD the P300 on the left mount and the P20 on the right mount

  BUILD the condition list from the targeting siRNAs and selected controls

  IF there are 12 or fewer conditions
      ASSIGN each condition to a separate column
      PLACE replicates down that column
  ELSE
      GROUP conditions into blocks of up to eight
      ASSIGN each condition to a row within its block
      PLACE replicates across adjacent columns

  ASSIGN one preparation well per dosed condition
  CALCULATE master-mix volumes from the number of dosed conditions
  INCLUDE 15% excess and 15 µL dead volume per master-mix tube
  CHECK plate capacity, transfer volumes, liquid levels, and tip counts
  STOP if any check fails
  REPORT reagent loading instructions and the plate map

  IF medium exchange is enabled
      FOR each occupied column
          REMOVE 60 µL of spent medium from each assigned well
          SWITCH tips and ADD 60 µL of fresh growth medium to each well

  ADD 100 µL Opti-MEM to each targeting or scrambled siRNA preparation well
  ADD 102 µL Opti-MEM to the Lipofectamine-only preparation well if selected

  FOR each targeting or scrambled siRNA condition
      ADD 2 µL siRNA below the Opti-MEM surface using a fresh P20 tip
  MIX each preparation well using a fresh P300 tip

  ADD Opti-MEM and Lipofectamine to the assigned master-mix tubes
  MIX and WAIT for the selected stand time (default 5 min)

  FOR each dosed condition
      ADD 102 µL diluted Lipofectamine to its preparation well
      MIX using the same P300 tip and discard it

  WAIT for the selected complex incubation time (default 20 min)

  FOR each assigned well in a dosed condition
      PICK UP a fresh P20 tip
      ASPIRATE 20 µL from the corresponding preparation well
      DISPENSE and BLOW OUT at 3 mm above the destination well floor
      DISCARD the tip

  TURN OFF the temperature module
  REPORT the number of dosed and untransfected wells

END run
```

## Code B - Forward-Dye Delivery Test
**Purpose**

Compare fluorescein delivery across three 20 µL transfers using fresh or reused tips at 5 and 6 mm above the receiving well floor and inside the well at 3 mm.

**Inputs**

- `RUNS` and `CONTROL_RUNS`, which define each run’s source well, three receiving wells in dispense order, dispense height, and tip policy.
- A reservoir with fluorescein in A1 and clear buffer in A7.
- Two 96-well plates, a P300 for plate preparation, and a P20 for fluorescein transfers.

**Outputs**

- A receiving plate with 54 used wells, each receiving 100 µL buffer and a 20 µL fluorescein transfer.
- Four buffer only blanks in E9-E12, each containing 120 µL buffer.
- Eight reserved reference wells in F9-F12 and G9-G12 for manual preparation with 100 µL buffer and 20 µL fluorescein.

**Pseudocode**

```text
BEGIN run(protocol):

  LOAD receiving plate in slot 1 and source plate in slot 2
  LOAD P20 tip rack in slot 3, reservoir in slot 5, and P300 tip rack in slot 6
  LOAD P300 on the left mount and P20 on the right mount

  VALIDATE the plate layout:
      CHECK that runs are numbered 1-18 in order
      CHECK that each run has a unique source well and three receiving wells
      CHECK for 54 assay wells, 4 blanks, and 8 reserved reference wells
      CHECK for duplicate receiving-well assignments or overlaps with reference wells
      CHECK for three runs per height and tip-policy combination
      STOP if any check fails

  PICK UP one P300 tip for buffer
  FOR each assay well and blank:
      SET volume to 100 µL for assay wells or 120 µL for blanks
      ASPIRATE buffer from reservoir A7 at 2 mm above the floor
          at 0.5 × the default aspiration rate
      DISPENSE 4 mm below the receiving-well rim
      BLOW OUT at the same position
  DISCARD tip

  PICK UP a new P300 tip for fluorescein
  FOR each of the 18 source wells:
      ASPIRATE 122.4 µL fluorescein from reservoir A1 at 2 mm above the floor
      DISPENSE 4 mm below the source-well rim
      BLOW OUT at the same position
  DISCARD tip

  EXECUTE main runs 1–12 at their assigned heights of 5 or 6 mm
  EXECUTE tip-contact control runs 13-18 at 3 mm

END


PROCEDURE execute_runs(run_list):

  FOR each run in run_list:
      LOG run ID, source well, receiving wells, dispense height, and tip policy

      IF tip policy is Reuse:
          PICK UP one P20 tip for the run

      FOR each of the three receiving wells in order:
          IF tip policy is Fresh:
              PICK UP a new P20 tip

          ASPIRATE 20 µL from the run’s fluorescein source well
              at 1 mm above the floor and 0.4 × the default aspiration rate
          TOUCH TIP in the source well using offset -2 mm, radius 0.8, and speed 20 mm/s
          DISPENSE at the assigned height above the receiving-well floor
              at 0.5 × the default dispense rate
          BLOW OUT at the same position

          IF tip policy is Fresh:
              DISCARD tip after this transfer

      IF tip policy is Reuse:
          DISCARD tip after the third transfer

END PROCEDURE
```

