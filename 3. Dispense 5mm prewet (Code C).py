metadata = {"apiLevel": "2.19"}

# Pipetting heights
LOW = 5           
RESERVOIR_MM = 1  
PREP_Z = -3       

# Labware
SOURCE_PLATE = "costar3370flatbottomtransparent_96_wellplate_200ul"     
CELL_PLATE = "costar3370flatbottomtransparent_96_wellplate_200ul"       
RESERVOIR = "4ti0131_12_reservoir_21000ul"                              

# Preparing volumes (uL)
CELL_BUFFER_UL = 100
BLANK_BUFFER_UL = 120
SOURCE_DYE_UL = 204     # 4 x 20 uL used, 124 uL left
TRANSFER_UL = 20

#   Fresh: prewet before every transfer 
#   Reuse: prewet once, before the first of the four transfers.
PREWET = True
PREWET_UL = 20     # prewet volume = dispensing volume

# Design: 5 mm x 2 tip policies x 3 replicates = 6 runs, 4 wells each.
# (run_id, source_well, cell_wells, height_mm, tip_policy)
RUNS = [
    (1, "A1", ["A1", "A2", "A3", "A4"], LOW, "Fresh"),
    (2, "A2", ["A5", "A6", "A7", "A8"], LOW, "Reuse"),
    (3, "C1", ["C1", "C2", "C3", "C4"], LOW, "Fresh"),
    (4, "C2", ["C5", "C6", "C7", "C8"], LOW, "Reuse"),
    (5, "E1", ["E1", "E2", "E3", "E4"], LOW, "Fresh"),
    (6, "E2", ["E5", "E6", "E7", "E8"], LOW, "Reuse"),
]

BLANKS = ["E9", "E10", "E11", "E12"]  

                                                   
# Design checks: run stops if layout doesn't match
EXPECTED_RUNS = 6
EXPECTED_EXPERIMENTAL_WELLS = 24      
EXPECTED_BLANKS = 4
EXPECTED_RUNS_PER_COMBO = 3           

# Transfer settings, constant across runs
DELIVER_SOURCE_Z = 1      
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
            pip.pick_up_tip()                
            if PREWET:
                prewet(pip, source[src], PREWET_UL)   
        for well in wells:
            if tips == "Fresh":
                pip.pick_up_tip()             
                if PREWET:
                    prewet(pip, source[src], PREWET_UL)
            deliver_drop(protocol, pip, source[src],
                         cell[well].bottom(height), TRANSFER_UL)
            if tips == "Fresh":
                pip.drop_tip()                
        if tips == "Reuse":
            pip.drop_tip()                 


def run(protocol):
    cell = protocol.load_labware(CELL_PLATE, 1)
    source = protocol.load_labware(SOURCE_PLATE, 2)
    tips20 = protocol.load_labware("opentrons_96_tiprack_20ul", 3)
    reservoir = protocol.load_labware(RESERVOIR, 5)
    tips300 = protocol.load_labware("opentrons_96_tiprack_300ul", 6)
    p300 = protocol.load_instrument("p300_single_gen2", "left", tip_racks=[tips300])
    p20 = protocol.load_instrument("p20_single_gen2", "right", tip_racks=[tips20])

# Safety checks: no well used twice
    main_wells = [w for _, _, wells, _, _ in RUNS for w in wells]
    robot_wells_list = main_wells + BLANKS
    robot_wells = set(robot_wells_list)

    duplicates = sorted({w for w in robot_wells_list if robot_wells_list.count(w) > 1})
    if duplicates:
        raise RuntimeError(f"Cell-plate wells assigned more than once: {duplicates}")

    source_wells_list = [src for _, src, _, _, _ in RUNS]
    src_duplicates = sorted({s for s in source_wells_list if source_wells_list.count(s) > 1})
    if src_duplicates:
        raise RuntimeError(f"Source wells assigned more than once: {src_duplicates}")

# Design checks: 6 runs numbered 1-6, 4 wells per run, 24 experimental wells,
# 4 blanks, 3 runs per tip policy, all at 5 mm.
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
    for policy in ("Fresh", "Reuse"):
        n = sum(1 for r in RUNS if r[4] == policy)
        if n != EXPECTED_RUNS_PER_COMBO:
            raise RuntimeError(f"{LOW} mm / {policy}: expected "
                               f"{EXPECTED_RUNS_PER_COMBO} runs, got {n}")

# 1) Buffer into the CELL plate (slot 1), one P300 tip
    buffer_fill = [(w, CELL_BUFFER_UL) for w in main_wells]                
    buffer_fill += [(w, BLANK_BUFFER_UL) for w in BLANKS]                  
    p300.pick_up_tip()
    for well, vol in buffer_fill:
        p300.aspirate(vol, reservoir["A7"].bottom(RESERVOIR_MM), rate=0.5)  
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

# 3) The experiment: runs 1-6 at 5 mm, prewet tip, fluorescein source -> buffer wells
    do_runs(protocol, p20, source, cell, RUNS)
