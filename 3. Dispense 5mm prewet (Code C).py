metadata = {"apiLevel": "2.19"}

# Pipetting heights
LOW = 5           # dispense height, mm above the cell-well floor
RESERVOIR_MM = 1  # aspirate from 1.0 mm above the reservoir floor
PREP_Z = -3       # dispense/blow-out: top(-3) = 3 mm below the well rim

# Labware
SOURCE_PLATE = "costar3370flatbottomtransparent_96_wellplate_200ul"     # slot 2, fluorescein
CELL_PLATE = "costar3370flatbottomtransparent_96_wellplate_200ul"       # slot 1, clear buffer that receives fluorescein (measured)
RESERVOIR = "4ti0131_12_reservoir_21000ul"                              # slot 5, A1 fluorescein, A7 clear buffer

# Preparing volumes (uL)
CELL_BUFFER_UL = 100
BLANK_BUFFER_UL = 120
SOURCE_DYE_UL = 204     # 4 x 20 uL used, 124 uL left
TRANSFER_UL = 20

# Prewetting, taken from the siRNA protocol's prewet(): every time a NEW tip is
# picked up, draw the transfer volume from the source well and push it straight
# back, at the same height and rate, before the real draw. A dry tip holds liquid
# back on its inner wall, so its first dispense comes up short.
#   Fresh: prewet before every transfer (every transfer has a new tip).
#   Reuse: prewet once, before the first of the four transfers.
# Set to False to run without prewetting.
PREWET = True
PREWET_UL = 20     # volume drawn and returned in the prewet

# Design: 1 height (5 mm) x 2 tip policies x 3 replicate runs = 6 runs.
# Every run = 4 separate 20 uL transfers of fluorescein from its own source well
# into 4 buffer cell-plate wells. Same wells as the 5 mm runs of the original
# layout (rows A, C, E), so plate-reader maps stay comparable.
# (run_id, source_well_plate, cell_well_plate, height_mm, tip_policy)
RUNS = [
    (1, "A1", ["A1", "A2", "A3", "A4"], LOW, "Fresh"),
    (2, "A2", ["A5", "A6", "A7", "A8"], LOW, "Reuse"),
    (3, "C1", ["C1", "C2", "C3", "C4"], LOW, "Fresh"),
    (4, "C2", ["C5", "C6", "C7", "C8"], LOW, "Reuse"),
    (5, "E1", ["E1", "E2", "E3", "E4"], LOW, "Fresh"),
    (6, "E2", ["E5", "E6", "E7", "E8"], LOW, "Reuse"),
]

BLANKS = ["E9", "E10", "E11", "E12"]   # negative control, buffer only (120 uL)
RESERVED_REFERENCES = ["F9", "F10", "F11", "F12",
                       "G9", "G10", "G11", "G12"]  # cell plate, robot never touches;
                                                   # prepared by hand: 100 uL buffer + 20 uL fluorescein

# Expected design counts (checked at the start of run())
EXPECTED_RUNS = 6
EXPECTED_EXPERIMENTAL_WELLS = 24       # 6 runs x 4 transfers
EXPECTED_BLANKS = 4
EXPECTED_REFERENCES = 8
EXPECTED_RUNS_PER_COMBO = 3            # per tip policy at 5 mm

DELIVER_SOURCE_Z = 1       # mm above the source (fluorescein) well floor; stays submerged down to 124 uL
DELIVER_ASPIRATE_RATE = 0.4
DELIVER_DISPENSE_RATE = 0.5


def prewet(pip, source, volume):
    """Draw and return once before the real draw, at the draw's own height
    and rate. Nothing leaves the source well."""
    aim = source.bottom(DELIVER_SOURCE_Z)
    pip.aspirate(volume, aim, rate=DELIVER_ASPIRATE_RATE)
    pip.dispense(volume, aim, rate=DELIVER_ASPIRATE_RATE)


def deliver_drop(protocol, pip, source, dest, volume):
    pip.aspirate(
        volume,
        source.bottom(DELIVER_SOURCE_Z),
        rate=DELIVER_ASPIRATE_RATE,
    )
    pip.touch_tip(source, v_offset=-2, radius=0.8, speed=20)
    pip.dispense(volume, dest, rate=DELIVER_DISPENSE_RATE)
    pip.blow_out(dest)


def do_runs(protocol, pip, source, cell, runs):
    for run_id, src, wells, height, tips in runs:
        protocol.comment(f"Run {run_id}: {src} -> {', '.join(wells)} "
                         f"at {height} mm, tips: {tips}, prewet: {PREWET}")
        if tips == "Reuse":
            pip.pick_up_tip()                 # Reuse: one tip for all four transfers
            if PREWET:
                prewet(pip, source[src], PREWET_UL)   # once, on the new tip
        for well in wells:
            if tips == "Fresh":
                pip.pick_up_tip()             # Fresh: new tip for every transfer
                if PREWET:
                    prewet(pip, source[src], PREWET_UL)
            deliver_drop(protocol, pip, source[src],
                         cell[well].bottom(height), TRANSFER_UL)
            if tips == "Fresh":
                pip.drop_tip()                # Fresh: bin the tip after each transfer
        if tips == "Reuse":
            pip.drop_tip()                    # Reuse: bin the tip after the fourth transfer


def run(protocol):
    cell = protocol.load_labware(CELL_PLATE, 1)
    source = protocol.load_labware(SOURCE_PLATE, 2)
    tips20 = protocol.load_labware("opentrons_96_tiprack_20ul", 3)
    reservoir = protocol.load_labware(RESERVOIR, 5)
    tips300 = protocol.load_labware("opentrons_96_tiprack_300ul", 6)
    p300 = protocol.load_instrument("p300_single_gen2", "left", tip_racks=[tips300])
    p20 = protocol.load_instrument("p20_single_gen2", "right", tip_racks=[tips20])

    # Safety checks: runs and blanks must not touch the reserved reference
    # wells, and no cell-plate or source well may be used twice.
    main_wells = [w for _, _, wells, _, _ in RUNS for w in wells]
    robot_wells_list = main_wells + BLANKS
    robot_wells = set(robot_wells_list)

    overlap = robot_wells & set(RESERVED_REFERENCES)
    if overlap:
        raise RuntimeError(f"Reserved reference wells used by the robot: {sorted(overlap)}")

    duplicates = sorted({w for w in robot_wells_list if robot_wells_list.count(w) > 1})
    if duplicates:
        raise RuntimeError(f"Cell-plate wells assigned more than once: {duplicates}")

    source_wells_list = [src for _, src, _, _, _ in RUNS]
    src_duplicates = sorted({s for s in source_wells_list if source_wells_list.count(s) > 1})
    if src_duplicates:
        raise RuntimeError(f"Source wells assigned more than once: {src_duplicates}")

    # Design checks: 6 runs numbered 1-6, 4 wells per run, 24 experimental wells,
    # 4 blanks, 8 references, 3 runs per tip policy, all at 5 mm.
    run_ids = [r[0] for r in RUNS]
    if run_ids != list(range(1, EXPECTED_RUNS + 1)):
        raise RuntimeError(f"Runs must be numbered 1-{EXPECTED_RUNS} in order, got {run_ids}")
    bad_runs = [r[0] for r in RUNS if len(r[2]) != 4]
    if bad_runs:
        raise RuntimeError(f"Runs without exactly 4 receiving wells: {bad_runs}")
    off_height = [r[0] for r in RUNS if r[3] != LOW]
    if off_height:
        raise RuntimeError(f"Runs not at {LOW} mm: {off_height}")
    if len(main_wells) != EXPECTED_EXPERIMENTAL_WELLS:
        raise RuntimeError(f"Expected {EXPECTED_EXPERIMENTAL_WELLS} experimental wells, "
                           f"got {len(main_wells)}")
    if len(set(BLANKS)) != EXPECTED_BLANKS:
        raise RuntimeError(f"Expected {EXPECTED_BLANKS} blanks, got {len(set(BLANKS))}")
    if len(set(RESERVED_REFERENCES)) != EXPECTED_REFERENCES:
        raise RuntimeError(f"Expected {EXPECTED_REFERENCES} reference wells, "
                           f"got {len(set(RESERVED_REFERENCES))}")
    for policy in ("Fresh", "Reuse"):
        n = sum(1 for r in RUNS if r[4] == policy)
        if n != EXPECTED_RUNS_PER_COMBO:
            raise RuntimeError(f"{LOW} mm / {policy}: expected "
                               f"{EXPECTED_RUNS_PER_COMBO} runs, got {n}")

    # 1) Clear buffer into the CELL plate (slot 1), one P300 tip
    buffer_fill = [(w, CELL_BUFFER_UL) for w in main_wells]                # 24 wells, rows A/C/E 1-8
    buffer_fill += [(w, BLANK_BUFFER_UL) for w in BLANKS]                  # 4 wells, E9-E12 blanks
    p300.pick_up_tip()
    for well, vol in buffer_fill:
        p300.aspirate(vol, reservoir["A7"].bottom(RESERVOIR_MM), rate=0.5)  # from reservoir A7
        p300.dispense(vol, cell[well].top(PREP_Z))                         # 3 mm below the rim
        p300.blow_out(cell[well].top(PREP_Z))
    p300.drop_tip()

    # 2) Fluorescein into the SOURCE plate (slot 2), new P300 tip
    dye_fill = [(src, SOURCE_DYE_UL) for src in source_wells_list]         # 6 wells: A1, A2, C1, C2, E1, E2
    p300.pick_up_tip()                                                     # new tip
    for well, vol in dye_fill:
        p300.aspirate(vol, reservoir["A1"].bottom(RESERVOIR_MM))           # from reservoir A1
        p300.dispense(vol, source[well].top(PREP_Z))                       # 3 mm below the rim
        p300.blow_out(source[well].top(PREP_Z))
    p300.drop_tip()

    # 3) The experiment: runs 1-6 at 5 mm, prewet tip, fluorescein source -> buffer wells
    do_runs(protocol, p20, source, cell, RUNS)
