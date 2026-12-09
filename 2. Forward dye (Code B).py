metadata = {"apiLevel": "2.19"}

# Pipetting heights
LOW = 5           
HIGH = 6          
CONTACT = 3.0       
RESERVOIR_MM = 1  
PREP_Z = -3        

# Labware
SOURCE_PLATE = "costar3370flatbottomtransparent_96_wellplate_200ul"     # slot 2, fluorescein
CELL_PLATE = "costar3370flatbottomtransparent_96_wellplate_200ul"       # slot 1, buffer 
RESERVOIR = "4ti0131_12_reservoir_21000ul"           # slot 5, A1 fluorescein, A7 clear buffer

# Preparing volumes (uL)
CELL_BUFFER_UL = 100
BLANK_BUFFER_UL = 120
SOURCE_DYE_UL = 204     # 4 x 20 uL used, 124 uL left
TRANSFER_UL = 20

# Design: 3 heights x 2 reuse/fresh x 3 replicate runs = 18 runs.
# Every run = 4 20 uL transfers of fluorescein from source well
# into 4 buffer plate wells
# (run_id, source_well_plate, cell_well_plate, height_mm, tip_policy)
# Fresh: new P20 tip for every transfer. Reuse: one P20 tip for all four transfers, then discard.

# Main runs ( 5 mm and 6 mm): 12 runs, 48 cell-plate wells (A1-F8)
RUNS = [
    ( 1, "A1", ["A1", "A2", "A3", "A4"], LOW , "Fresh"),    # row A: LOW
    ( 2, "A2", ["A5", "A6", "A7", "A8"], LOW , "Reuse"),
    ( 3, "B1", ["B1", "B2", "B3", "B4"], HIGH, "Fresh"),    # row B: HIGH
    ( 4, "B2", ["B5", "B6", "B7", "B8"], HIGH, "Reuse"),
    ( 5, "C1", ["C1", "C2", "C3", "C4"], LOW , "Fresh"),    # row C: LOW
    ( 6, "C2", ["C5", "C6", "C7", "C8"], LOW , "Reuse"),
    ( 7, "D1", ["D1", "D2", "D3", "D4"], HIGH, "Fresh"),    # row D: HIGH
    ( 8, "D2", ["D5", "D6", "D7", "D8"], HIGH, "Reuse"),
    ( 9, "E1", ["E1", "E2", "E3", "E4"], LOW , "Fresh"),    # row E: LOW
    (10, "E2", ["E5", "E6", "E7", "E8"], LOW , "Reuse"),
    (11, "F1", ["F1", "F2", "F3", "F4"], HIGH, "Fresh"),    # row F: HIGH
    (12, "F2", ["F5", "F6", "F7", "F8"], HIGH, "Reuse"),
]

# Dispensing inside the buffer
# Runs 13-18: 3 mm tip contact, 24 cell-plate wells (A9-D12 + G1-G8)
CONTROL_RUNS = [
    (13, "A3", ["A9", "A10", "A11", "A12"], CONTACT, "Fresh"),
    (14, "B3", ["B9", "B10", "B11", "B12"], CONTACT, "Reuse"),
    (15, "C3", ["C9", "C10", "C11", "C12"], CONTACT, "Fresh"),
    (16, "D3", ["D9", "D10", "D11", "D12"], CONTACT, "Reuse"),
    (17, "E3", ["G1", "G2", "G3", "G4"],    CONTACT, "Fresh"),
    (18, "F3", ["G5", "G6", "G7", "G8"],    CONTACT, "Reuse"),
]

BLANKS = ["E9", "E10", "E11", "E12"]   # negative control, buffer only (120 uL)

# Expected design checks
EXPECTED_RUNS = 18
EXPECTED_EXPERIMENTAL_WELLS = 72       # 18 runs x 4 transfers
EXPECTED_BLANKS = 4
EXPECTED_RUNS_PER_COMBO = 3           # replicates runs per condition

# Fluorescin transfer settings
DELIVER_SOURCE_Z = 1       
DELIVER_ASPIRATE_RATE = 0.4
DELIVER_DISPENSE_RATE = 0.5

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
                         f"at {height} mm, tips: {tips}")
        if tips == "Reuse":
            pip.pick_up_tip()                 # Reuse: one tip for all four transfers
        for well in wells:
            if tips == "Fresh":
                pip.pick_up_tip()             # Fresh: new tip for every transfer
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

# Safety checks: stop before the robot moves to a well that is assigned more than once 
    main_wells = [w for _, _, wells, _, _ in RUNS for w in wells]
    control_wells = [w for _, _, wells, _, _ in CONTROL_RUNS for w in wells]
    robot_wells_list = main_wells + control_wells + BLANKS
    robot_wells = set(robot_wells_list)
    duplicates = sorted({w for w in robot_wells_list if robot_wells_list.count(w) > 1})
    if duplicates:
        raise RuntimeError(f"Cell-plate wells assigned more than once: {duplicates}")
    source_wells_list = [src for _, src, _, _, _ in RUNS + CONTROL_RUNS]
    src_duplicates = sorted({s for s in source_wells_list if source_wells_list.count(s) > 1})
    if src_duplicates:
        raise RuntimeError(f"Source wells assigned more than once: {src_duplicates}")

# Design checks: 18 runs numbered 1-18, 4 wells per run, 72 experimental wells,
# 4 blanks, 3 runs for every height x reuse/fresh combination.
    all_runs = RUNS + CONTROL_RUNS
    run_ids = [r[0] for r in all_runs]
    if run_ids != list(range(1, EXPECTED_RUNS + 1)):
        raise RuntimeError(f"Runs must be numbered 1-{EXPECTED_RUNS} in order, got {run_ids}")
    bad_runs = [r[0] for r in all_runs if len(r[2]) != 4]
    if bad_runs:
        raise RuntimeError(f"Runs without exactly 4 receiving wells: {bad_runs}")
    experimental_wells = main_wells + control_wells
    if len(experimental_wells) != EXPECTED_EXPERIMENTAL_WELLS:
        raise RuntimeError(f"Expected {EXPECTED_EXPERIMENTAL_WELLS} experimental wells, "
                           f"got {len(experimental_wells)}")
    if len(set(BLANKS)) != EXPECTED_BLANKS:
        raise RuntimeError(f"Expected {EXPECTED_BLANKS} blanks, got {len(set(BLANKS))}")
    for height in (LOW, HIGH, CONTACT):
        for policy in ("Fresh", "Reuse"):
            n = sum(1 for r in all_runs if r[3] == height and r[4] == policy)
            if n != EXPECTED_RUNS_PER_COMBO:
                raise RuntimeError(f"{height} mm / {policy}: expected "
                                   f"{EXPECTED_RUNS_PER_COMBO} runs, got {n}")

# 1) Clear buffer into the CELL plate (slot 1), 1 P300 tip
    buffer_fill = [(w, CELL_BUFFER_UL) for w in main_wells]                
    buffer_fill += [(w, CELL_BUFFER_UL) for w in control_wells]            
    buffer_fill += [(w, BLANK_BUFFER_UL) for w in BLANKS]                 
    p300.pick_up_tip()
    for well, vol in buffer_fill:
        p300.aspirate(vol, reservoir["A7"].bottom(RESERVOIR_MM),rate=0.5)           
        p300.dispense(vol, cell[well].top(PREP_Z))                         
        p300.blow_out(cell[well].top(PREP_Z))
    p300.drop_tip()

# 2) Fluorescein into the SOURCE plate (slot 2), new P300 tip
    dye_fill = [(src, SOURCE_DYE_UL) for src in source_wells_list]         
    p300.pick_up_tip()                                                    
    for well, vol in dye_fill:
        p300.aspirate(vol, reservoir["A1"].bottom(RESERVOIR_MM))           
        p300.dispense(vol, source[well].top(PREP_Z))                       
        p300.blow_out(source[well].top(PREP_Z))
    p300.drop_tip()

# 3) The experiment: runs 1-12 at 5 / 6 mm
    do_runs(protocol, p20, source, cell, RUNS)

# 4) Dispensing inside the media: runs 13-18 at CONTACT height (3.0 mm)
    do_runs(protocol, p20, source, cell, CONTROL_RUNS)
