import math
from opentrons import protocol_api

metadata = {
    "apiLevel": "2.19",
    "protocolName": "siRNA transfection, 96-well high throughput",
    "author": "Team 5, MRes SSB 2026",
}

# ===========================================================================
# PART 1 - SETTINGS
# ===========================================================================

# ---- Names: labware and pipettes ------------------------------------------
CELL_PLATE = "costar3370flatbottomtransparent_96_wellplate_200ul"
PREP_PLATE = "costar3370flatbottomtransparent_96_wellplate_200ul"
RESERVOIR = "4ti0131_12_reservoir_21000ul"       # used for waste and for medium
TIPS_20, TIPS_300 = "opentrons_96_tiprack_20ul", "opentrons_96_tiprack_300ul"
# A fresh tip for every single transfer needs more than one P20 rack: 20 siRNAs
# at 4 replicates is 110 tips. The second rack goes in the one free slot.
TIPS_20_SLOT_2 = 9

TEMP_MODULE = "temperature module gen2"
TUBE_RACK = "opentrons_24_aluminumblock_nest_1.5ml_screwcap"
TUBE_SLOT = 7
RT_RACK = "e14151500starlab_24_tuberack_1500ul"    # Rack at room temperature
RT_SLOT = 8

P300, P300_MOUNT = "p300_single_gen2", "left"
P20, P20_MOUNT = "p20_single_gen2", "right"

# ---- Names: where each liquid sits -------------------------------------------

SIRNA_POSITIONS = ["A1", "A2", "A3", "A4", "A5", "A6",
                   "B1", "B2", "B3", "B4", "B5", "B6",
                   "C1", "C2", "C3", "C4", "C5", "C6",
                   "D1", "D2"]
TUBE_SCRAMBLED = "D6"

# Room-temperature rack, slot 8 - lipid and medium:
TUBE_LIPO = "A1"
# The lipid master mix. One tube per ~12 conditions at a x10 batch, so several
# positions are reserved; the run fills only as many as it needs.
TUBE_MIX_POSITIONS = ["A2", "A4", "A5", "A6"]

# Reservoir (slot 5): the two media at opposite ends, so they never meet.
GROWTH_CHANNELS, OPTIMEM_CHANNELS = ["A1", "A2"], ["A12", "A11"]

# Waste (slot 4): spread over six channels. One channel taking it all would
# fill up to where the tip dispenses, and the tip would dip into spent medium.
WASTE_CHANNELS = ["A%d" % i for i in range(1, 7)]

FIRST_COLUMN, PREP_FIRST_COLUMN, ROWS_PER_BLOCK = 1, 1, 8

# ---- Heights (mm) -----------------------------------------------------------
# "bottom" heights are up from a well's floor; "top" heights are from its rim
# (+ above, - below). The first four sit close to a hard surface or to cells:
# re-measure before changing them.
REMOVE_Z = 1.0           # above the cell-well floor when removing medium. Also
                         # sets what stays behind: REMOVE_Z x floor area.
PREP_FLOOR_Z = 2.0       # above the prep-well floor when drawing complexes. No
                         # cells there, so it can go lower. Jog it once.
DRY_FLOOR_Z = 0.8        # above the prep-well floor when the siRNA goes into an
                         # EMPTY well, in step 1. 2 uL is not a layer: on
                         # polystyrene it beads up about 2 mm across and 1 mm
                         # tall, so there is no surface to aim under. The tip
                         # goes almost to the floor instead, where the drop
                         # touches down and the floor pulls it off rather than
                         # leaving it hanging on the tip. A dispense only, never
                         # an aspiration, so it can sit lower than PREP_FLOOR_Z.
                         # Jog it once.
MIX_PREP_Z = 1.0         # above the prep-well floor for the step-1 mix: the
                         # siRNA landed on the floor, so the stroke has to draw
                         # from there to lift it. Below PREP_FLOOR_Z for the same
                         # reason it can be: no cells in the prep plate.
TUBE_FLOOR_Z = 1.0       # above a tube's floor. Higher than the plates on
                         # purpose: a tube mouth is only 8.69 mm across, and at
                         # 1 mm the P300's nozzle sits ~3.7 mm down inside the
                         # tube, where the wider body above the nozzle fouls the
                         # block. Raising it lifts the nozzle by the same amount.
                         # The shallowest tube in the run (Lipofectamine, 17.6 uL
                         # after its draw) stands about 6.5 mm, so the tip still
                         # reaches liquid here with room to spare.
MIN_Z = 2.0              # lowest aim anywhere else
SUBMERGE = 2.0           # how far under the liquid surface the tip aims
DISPENSE_FROM_TOP = -2.0     # just inside the rim, for medium added from above
DELIVER_Z = 5.0          # above the cell-well floor, where the dose is let go.
                         # Inside the well, not over the rim: from the rim a
                         # 20 uL drop falls ~10 mm and can break up or catch the
                         # wall. At 5 mm it falls under 2 mm onto the surface and
                         # still clears 120 uL of liquid by 1.3 mm, so the tip
                         # never touches the well. Measured on the robot.
RESERVOIR_MIN_DEPTH = 3.0    # least depth left in a reservoir channel

# SAFE_Z is measured from the deck, not from a well. The OT-2 plans a move from
# where the tip is to where it is going and does not check what is in between.
# With the Temperature Module in slot 7 the tube block reaches 129.4 mm while
# everything else is under 32 mm, so a low move between two short labware
# could fly into it. Every move from one labware to another rises to SAFE_Z
# first. 140 clears the block by 10.6 mm and stays under the 147 mm ceiling
# (above that the API refuses the move). Re-check if you add taller labware.
SAFE_Z = 140.0

# ---- Volumes (uL) ---------------------------------------------------------------
# Scaling the client's 12-well protocol down by ten puts the siRNA at 0.2 uL per
# well, which no pipette can meter. So each prep well is made BATCH_WELLS wells'
# worth at a time and the robot draws the batch, not the single well. At x10 the
# prep volumes are exactly the client's own 12-well numbers: 2 uL of siRNA into
# 100 uL of Opti-MEM, 2 uL of lipid into 100 uL, 204 uL of complex.
# The draw is then fixed by the batch and does not shrink with fewer replicates.
BATCH_WELLS = 10         # wells' worth of complex made in each prep well
OPTIMEM_PER_WELL = 10.0  # Opti-MEM in each arm, per well dosed (client's 100/10)
# The recipe itself, every figure the client's 12-well protocol divided by ten.
# Fixed rather than asked for: this is the experiment, not a run-day choice, and
# each one has a pipette limit or a well depth standing behind it.
SIRNA_PER_WELL = 0.2     # of the 10 uM working stock: 2 pmol, 16.3 nM on cells
REAGENT_PER_WELL = 0.2   # neat Lipofectamine
DOSE_UL = 20.0           # complex onto the cells, one P20 aspiration
ARRIVAL_UL = 100.0       # medium the cells arrive in (her 1 mL, scaled by ten)
# The medium change takes this much off each well and puts the same amount of
# fresh medium back, so the well returns to the volume it started at and there
# is no second setting to keep in step.
# The ceiling here is set by REMOVE_Z, not by the pipette. A cell well's floor
# is about 37 mm2, so at REMOVE_Z = 1 mm roughly 37 of the 100 uL sits below
# the tip and cannot be reached: 63 uL is the absolute most that can come off,
# and splitting the draw into passes does not help, because the FINAL surface
# is what has to stay above the tip. 55 leaves about 0.2 mm of liquid over the
# tip as margin for plate and calibration tolerance. The preflight refuses the
# run if REMOVE_Z and EXCHANGE_UL are ever set so the tip would draw air, and
# its message prints the exact ceiling for the plate definition in use.
# If a bigger exchange matters more than the 1 mm clearance, lower REMOVE_Z:
# at 0.7 mm the ceiling is ~74 uL, at 0.5 mm ~81 uL.
EXCHANGE_UL = 55.0       # removed, then replaced, per well

EXCESS = 1.15            # make 15 % more than needed: the last drop never comes out
TUBE_DEAD = 15.0         # left at the bottom of a tube, out of the tip's reach
# A flat-bottom plate's stated volume is a working-volume convention, not the
# well's capacity: the Costar 3370 is declared 200 uL but stands 10.67 mm deep,
# about 340 uL to the brim. The run is allowed this fraction of the real depth,
# worked out from the labware definition rather than trusting the stated number.
PREP_FILL_FRACTION = 0.8
RESERVOIR_DEAD = 500.0   # least left in a reservoir channel
RESERVOIR_FILL_MAX = 14000.0
WASTE_FILL_MAX = 2500.0  # per waste channel. Six channels = 15 mL.
TUBE_LOAD_STEP = 5.0     # tube volumes on the bench sheet round up to this

# What each pipette measures reliably. Many preflight checks enforce these.
P20_MIN, P20_CAP = 1.0, 19.5
P300_MIN, P300_CAP = 20.0, 299.5

# ---- Speeds -------------------------------------------------------------------
# A `rate` is a MULTIPLIER on the pipette's own default flow rate, not uL/s, and
# the two pipettes do not share a default:
#     P20 single gen2    7.56 uL/s  x rate
#     P300 single gen2  92.86 uL/s  x rate      (12.3x the P20)
# So one multiplier is two different speeds depending on which pipette runs it:
# GENTLE_RATE of 0.3 is 2.3 uL/s on the P20 but 27.9 uL/s on the P300. Where a
# step needs a real speed rather than a fraction, set it in uL/s below and let
# rate_for() work out the multiplier for whichever pipette holds the tip.
ASPIRATE_RATE = 0.4      # a careful draw
BULK_RATE = 1.0          # medium: full speed
GENTLE_RATE = 0.3        # mixing lipid and complexes: speed shears them
DISPENSE_RATE = 0.5      # the dose drop: at full speed a P20 jets and splashes
PREP_RATE = 0.8          # laying the siRNA drop into the empty prep well, step 1
                         # only. Faster than ASPIRATE_RATE because nothing there
                         # is fragile yet: no cells in the prep plate, no lipid
                         # until step 3, no complexes until step 4. Still under
                         # the pipette's default, so the drop is placed, not
                         # fired. Aspirating stays slow, for accuracy.
TOUCH_SPEED = 20         # mm/s, a real speed: touching the tip off the wall

# Mixing, as (passes over the volume, most strokes). Complexes get fewer,
# because every pass through the tip shears them.
MIX_LIPID, MIX_COMPLEX, MIX_MIN = (2.0, 25), (1.5, 12), 3

# The step-1 mix, which folds the siRNA on the floor up into its Opti-MEM. Set
# in uL/s, not as a multiplier, because it is a real mixing speed and has to
# mean the same thing whichever pipette ends up doing it; rate_for() converts.
# The P300 does this mix, and its default is 92.86 uL/s, so these are set
# either side of that: two strokes ABOVE it to do the folding, then one BELOW
# it to let the well settle without throwing liquid up the wall.
# Nothing here is shear-sensitive - no lipid in the well until step 3 and no
# complex until step 4 - so the only ceiling on the fast strokes is the well
# itself. A full arm stands only 2.8 mm deep in a 10.7 mm well and the stroke
# is released half a millimetre under that surface, so too fast throws liquid
# up the wall, out of reach of the next stroke, and foams the arm. The API will
# NOT stop you: it accepts 600 uL/s without a word. 120 is brisk and stays in
# the well; treat it as the top of the sensible range, not a limit.
MIX_PREP_FAST_N, MIX_PREP_FAST_ULS = 2, 120.0    # 1.29x the P300's default
MIX_PREP_SLOW_N, MIX_PREP_SLOW_ULS = 1, 60.0     # 0.65x the P300's default
SIRNA_PUSH_OUT = 1.0     # uL of plunger travel past the 2 uL, in step 1, so no
                         # part of the drop stays on the tip. Small: the drop is
                         # already touching the floor, this only makes sure.

# How many conditions are carried through step 1 together. The siRNA goes into
# a dry well and waits there for its Opti-MEM, so the whole plate done in two
# sweeps would leave the first 2 uL drop standing for several minutes while the
# rest were laid down - long enough to lose a few per cent to evaporation, and
# worst in the wells done first. Working in small groups keeps that wait to
# about a minute and costs nothing in tips: every condition needs its own P20
# tip and its own P300 tip whichever order they are done in. 1 is tightest,
# and higher values trade the wait for fewer trips across the deck.
INTERLEAVE_N = 2

# ---- Run options ----------------------------------------------------------------
TEMP_C = 10              # Temperature Module setting. It chills
                         # the whole block, Lipofectamine included. Not 4 C:
                         # condensation over a 40 min run, and cold
                         # Lipofectamine is thicker and harder to pipette.


# =============================================================================
# PART 2 - QUESTIONS (the form in the Opentrons App before each run)
# =============================================================================
def add_parameters(parameters):
    parameters.add_int(variable_name="n_sirna", display_name="Number of siRNAs",
                       description="Targeting siRNAs, loaded A1 onward",
                       default=12, minimum=1, maximum=len(SIRNA_POSITIONS))
    parameters.add_int(variable_name="replicates",
                       display_name="Replicate wells per condition",
                       description="Cell wells per condition. The batch is "
                                   "fixed, so this does not change the draws",
                       default=3, minimum=1, maximum=4)
    parameters.add_int(variable_name="stand_min",
                       display_name="Lipid stand time (min)",
                       default=5, minimum=0, maximum=30, unit="min")
    parameters.add_int(variable_name="incubation_min",
                       display_name="Complex incubation (min)",
                       default=20, minimum=1, maximum=60, unit="min")
    parameters.add_bool(variable_name="do_medium_change",
                        display_name="Change the medium first",
                        description="Fresh medium before dosing, always at the "
                                    "start of the run",
                        default=True)
    # The three controls, all yes/no, all on by default.
    for var, name, desc in [
            ("use_scrambled", "Scrambled control", None),
            ("use_reagent_only", "Reagent-only control", None),
            ("use_untreated", "Untransfected control",
             "Medium change only. No lipid, no siRNA.")]:
        parameters.add_bool(variable_name=var, display_name=name,
                            description=desc, default=True)


def run(protocol: protocol_api.ProtocolContext):
    p = protocol.params
    reps = p.replicates
    say = protocol.comment

    # =========================================================================
    # PART 3 - DECK
    # =========================================================================
    # Slot layout:  10 -         11 -           12 trash
    #                7 siRNA*     8 tubes RT     9 P20 tips 2nd
    #                4 waste      5 reservoir    6 P300 tips
    #                1 cells      2 prep         3 P20 tips
    # Waste sits directly above the cells: spent medium travels one slot, with
    # nothing underneath its path.
    cells = protocol.load_labware(CELL_PLATE, 1)
    prep = protocol.load_labware(PREP_PLATE, 2)
    rack20 = protocol.load_labware(TIPS_20, 3)
    rack20b = protocol.load_labware(TIPS_20, TIPS_20_SLOT_2)
    waste = protocol.load_labware(RESERVOIR, 4)
    reservoir = protocol.load_labware(RESERVOIR, 5)
    rack300 = protocol.load_labware(TIPS_300, 6)
    module = protocol.load_module(TEMP_MODULE, TUBE_SLOT)
    chilled = module.load_labware(TUBE_RACK)      # siRNAs, at TEMP_C
    module.set_temperature(TEMP_C)
    rt = protocol.load_labware(RT_RACK, RT_SLOT)  # lipid and medium, ambient
    p300 = protocol.load_instrument(P300, P300_MOUNT, tip_racks=[rack300])
    p20 = protocol.load_instrument(P20, P20_MOUNT,
                                   tip_racks=[rack20, rack20b])

    # Each pipette's own default flow rate in uL/s, read from the pipette rather
    # than written down here, so a speed set in uL/s turns into the right
    # multiplier for whichever one is holding the tip. Nothing in this protocol
    # ever writes pip.flow_rate, so these stay the factory defaults.
    default_uls = {p20.mount: p20.flow_rate.aspirate,
                   p300.mount: p300.flow_rate.aspirate}

    def rate_for(pip, uL_per_s):
        """The `rate` multiplier that makes `pip` move at uL_per_s."""
        return uL_per_s / default_uls[pip.mount]

    waste_wells = [waste[ch] for ch in WASTE_CHANNELS]
    try:
        trash_well = protocol.fixed_trash.wells()[0]
    except (AttributeError, IndexError):
        trash_well = None

    def area(w):
        """Floor area of a well, read from the labware definition."""
        if getattr(w, "diameter", None):
            return math.pi * (w.diameter / 2.0) ** 2
        return w.length * w.width

    cells_area = area(cells["A1"])
    prep_area = area(prep["A1"])
    res_area = area(reservoir[GROWTH_CHANNELS[0]])
    tube_max = min(chilled["A1"].max_volume, rt["A1"].max_volume)

    # =========================================================================
    # PART 4 - PLAN
    # =========================================================================

    # ---- 4a. Conditions ------------------------------------------------------
    # `cold` says which rack a condition's tube sits on: True = the chilled
    # block in slot 7, False = the room-temperature rack in slot 8.
    conditions = [{"name": "siRNA-%02d" % (i + 1), "kind": "sirna",
                   "source": SIRNA_POSITIONS[i], "cold": True}
                  for i in range(p.n_sirna)]
    for use, name, kind, src, cold in [
            (p.use_scrambled, "scrambled", "sirna", TUBE_SCRAMBLED, True),
            (p.use_reagent_only, "reagent-only", "reagent_only", None, False),
            (p.use_untreated, "untransfected", "untreated", None, False)]:
        if use:
            conditions.append({"name": name, "kind": kind, "source": src,
                               "cold": cold})

    n_cond = len(conditions)
    dosed = [c for c in conditions if c["kind"] != "untreated"]    # get complex
    sourced = [c for c in conditions if c["source"] is not None]   # have a tube
    n_wells, n_dosed_wells = n_cond * reps, len(dosed) * reps
    n_cols, n_rows = len(cells.columns()), len(cells.rows())

    # ---- 4b. Plate map -------------------------------------------------------
    # Each condition gets: a number, its cell wells ("dests") and a prep well.
    one_per_column = n_cond <= n_cols and reps <= n_rows
    if one_per_column:
        # Start at FIRST_COLUMN if everything still fits there, else column 1.
        start = FIRST_COLUMN - 1 if FIRST_COLUMN - 1 + n_cond <= n_cols else 0
        for c_i, c in enumerate(conditions):
            c["number"] = c_i + 1
            c["dests"] = [cells.rows()[r][start + c_i] for r in range(reps)]
            c["prep"] = (None if c["kind"] == "untreated"
                         else prep.rows()[0][c_i])
    else:
        n_blocks = int(math.ceil(n_cond / float(ROWS_PER_BLOCK)))
        last_column = FIRST_COLUMN - 1 + n_blocks * reps
        if last_column > n_cols:
            raise RuntimeError(
                "%d conditions x %d replicates need columns %d-%d; the plate "
                "has %d. Lower replicates or n_sirna, or drop a control."
                % (n_cond, reps, FIRST_COLUMN, last_column, n_cols))
        if PREP_FIRST_COLUMN - 1 + n_blocks > len(prep.columns()):
            raise RuntimeError("Too many conditions for the prep plate.")
        for c_i, c in enumerate(conditions):
            block, row = divmod(c_i, ROWS_PER_BLOCK)
            first = FIRST_COLUMN - 1 + block * reps
            c["number"] = c_i + 1
            c["dests"] = [cells.rows()[row][first + k] for k in range(reps)]
            c["prep"] = (None if c["kind"] == "untreated"
                         else prep.rows()[row][PREP_FIRST_COLUMN - 1 + block])

    # Column number -> the wells in it that this run uses. The medium change
    # works through this one column at a time, whichever layout was chosen.
    cols_in_use = {}
    for c in conditions:
        for w in c["dests"]:
            cols_in_use.setdefault(int(w.well_name[1:]) - 1, []).append(w)

    # ---- 4c. Volumes ---------------------------------------------------------
    # One arm, one well's worth: the reagent plus its Opti-MEM. Multiplying by
    # BATCH_WELLS gives the arm actually made, and the draw actually pipetted.
    arm_per_well = SIRNA_PER_WELL + OPTIMEM_PER_WELL
    arm_ul = round(arm_per_well * BATCH_WELLS, 1)      # one arm, whole batch
    complex_ul = round(arm_ul * 2.0, 1)                # siRNA arm + lipid arm

    sirna_draw = round(SIRNA_PER_WELL * BATCH_WELLS, 2)    # one draw per siRNA tube
    optimem_in_arm = round(arm_ul - sirna_draw, 2)     # Opti-MEM in the siRNA arm
    reagent_arm = round(REAGENT_PER_WELL * BATCH_WELLS, 2) # neat lipid per condition

    # The step-1 mix stroke. The tip has to still be under the surface at the
    # END of a stroke, or it gulps air and foams the arm, so a stroke can only
    # take what stands above MIX_PREP_Z; 80 % of that leaves a margin. Worked
    # out here rather than inside the mixing helper so the preflight can check
    # the real number.
    mix_stroke = round(min(P300_CAP,
                           max(0.0, arm_ul - MIX_PREP_Z * prep_area) * 0.8), 1)

    # A prep well must keep enough behind that the liquid stands deeper than
    # the tip draws from (PREP_FLOOR_Z), or the last replicate comes up short.
    min_prep_depth = PREP_FLOOR_Z + 0.5
    final_prep_ul = round(complex_ul - DOSE_UL * reps, 1)   # after the last dose

    # How much a prep well may really hold, from its own geometry.
    prep_max = round(prep_area * prep["A1"].depth * PREP_FILL_FRACTION, 1)

    # The lipid arm is shared: one master mix serving every dosed condition. At
    # a x10 batch that outgrows a 1.5 mL tube, so it is split over as many tubes
    # as it needs and each condition draws from the one assigned to it.
    per_mix_tube = max(1, int((tube_max - TUBE_DEAD) // (arm_ul * EXCESS)))
    n_mix_tubes = int(math.ceil(len(dosed) / float(per_mix_tube)))
    mix_tubes = [rt[n] for n in
                 TUBE_MIX_POSITIONS[:max(1, min(n_mix_tubes,
                                                len(TUBE_MIX_POSITIONS)))]]
    for i, c in enumerate(dosed):
        c["mix"] = mix_tubes[min(i // per_mix_tube, len(mix_tubes) - 1)]
    mix_served = [sum(1 for c in dosed if c["mix"] is t) for t in mix_tubes]
    mix_fill = [round(arm_ul * k * EXCESS + TUBE_DEAD, 1) for k in mix_served]
    mix_reagent = [round(v * (reagent_arm / arm_ul), 2) for v in mix_fill]
    mix_optimem = [round(v - r, 2) for v, r in zip(mix_fill, mix_reagent)]
    mix_total = round(sum(mix_fill), 1)
    reagent_neat = round(sum(mix_reagent), 2)
    optimem_in_mix = round(sum(mix_optimem), 2)

    # Medium change: take EXCHANGE_UL off and put EXCHANGE_UL back. residual_ul
    # is what REMOVE_Z puts out of the tip's reach, and the preflight checks the
    # surface never falls that low, so the full EXCHANGE_UL really comes off.
    residual_ul = round(REMOVE_Z * cells_area, 1)
    remove_ul = EXCHANGE_UL
    topup_ul = EXCHANGE_UL

    # Totals per liquid. Reagent-only gets Opti-MEM in place of siRNA.
    n_reagent_only = sum(1 for c in conditions if c["kind"] == "reagent_only")
    optimem_total = round(optimem_in_arm * len(sourced)
                          + arm_ul * n_reagent_only + optimem_in_mix, 1)
    # No medium change means no growth medium poured and nothing to waste.
    growth_total = (round(max(0.0, topup_ul) * n_wells * EXCESS, 1)
                    if p.do_medium_change else 0.0)
    waste_total = round(remove_ul * n_wells, 1) if p.do_medium_change else 0.0

    # What a well holds when the dose lands. The exchange puts back exactly
    # what it took, so this is the same whether the medium change runs or not.
    final_well_ul = ARRIVAL_UL + DOSE_UL

    # ---- 4d. How much to load ------------------------------------------------
    def roundup(v, step):
        return math.ceil(v / step) * step

    sirna_load = roundup(sirna_draw + TUBE_DEAD, TUBE_LOAD_STEP)
    lipo_load = roundup(reagent_neat + TUBE_DEAD, TUBE_LOAD_STEP)

    res_dead = max(RESERVOIR_DEAD, RESERVOIR_MIN_DEPTH * res_area)
    per_channel = max(1.0, RESERVOIR_FILL_MAX - res_dead)

    def channel_plan(total, available):
        """How many reservoir channels a liquid needs, and how much to pour
        into each."""
        n = min(max(1, int(math.ceil(total / per_channel))), max(1, len(available)))
        return n, min(RESERVOIR_FILL_MAX, roundup(total / n + res_dead, 500))

    n_growth_ch, growth_load = channel_plan(growth_total, GROWTH_CHANNELS)
    n_optimem_ch, optimem_load = channel_plan(optimem_total, OPTIMEM_CHANNELS)
    growth_wells = [reservoir[ch] for ch in GROWTH_CHANNELS[:n_growth_ch]]
    optimem_wells = [reservoir[ch] for ch in OPTIMEM_CHANNELS[:n_optimem_ch]]
    # Top-ups are drawn whole, so count how many fit in what was poured.
    topups_available = (n_growth_ch * int((growth_load - res_dead + 0.05) // topup_ul)
                        if topup_ul > 0 else n_wells)
    n_waste_ch = min(len(waste_wells),
                     max(1, int(math.ceil(waste_total / WASTE_FILL_MAX))))

    # ---- 4e. Liquid in every vessel, tips, time ------------------------------
    # The robot cannot see liquid. It keeps a running total of what it put in
    # each vessel and aims the tip from that. Keyed by the well itself, not its
    # name, because several labware have a well called "A1".
    lipo_tube = rt[TUBE_LIPO]
    for c in sourced:
        c["rack"] = chilled if c["cold"] else rt
        c["slot"] = TUBE_SLOT if c["cold"] else RT_SLOT
        c["src"] = c["rack"][c["source"]]

    level = {lipo_tube: lipo_load}
    level.update({t: 0.0 for t in mix_tubes})
    level.update({c["src"]: sirna_load for c in sourced if c["kind"] == "sirna"})
    level.update({w: growth_load for w in growth_wells})
    level.update({w: optimem_load for w in optimem_wells})
    level.update({c["prep"]: 0.0 for c in dosed})
    level.update({w: 0.0 for w in waste_wells})

    # P300: two per column for the medium change (drain, refill) if it runs,
    #       ONE PER DOSED CONDITION for the Opti-MEM and the step-1 mix - that
    #       tip goes down into the arm to mix it, so it cannot be shared or it
    #       would carry one siRNA into the next well; one for the Opti-MEM that
    #       goes into the master-mix tubes, which hold no siRNA; one to mix the
    #       master mix; and one per dosed condition to combine.
    # P20:  one per source tube, one for Lipofectamine, and one per DOSED WELL
    #       - a fresh tip for every transfer, replicates included. A tip that
    #       has dispensed once is wetted and delivers slightly more than a dry
    #       one, so sharing a tip across replicates makes the first replicate
    #       differ from the rest. Fresh tips make them all alike. With no
    #       pre-wetting step this is the ONLY thing holding the wells to each
    #       other, so do not economise here: every tip must be dry and used
    #       once, or some wells get a dry-tip volume and others a wetted one.
    n_tips300 = ((2 * len(cols_in_use) if p.do_medium_change else 0)
                 + 2 * len(dosed) + 2)
    n_tips20 = len(sourced) + 1 + n_dosed_wells

    # =========================================================================
    # PART 5 - PREFLIGHT: refuse a run that cannot work, before touching cells
    # =========================================================================
    fold_weaker = 5.0 / max(sirna_draw, 0.01)    # what would bring the draw to 5 uL
    checks = [
        # -- Pipette limits --
        (sirna_draw >= P20_MIN,
         "siRNA draw is %.2f uL, under the P20's %.1f uL minimum. Raise "
         "BATCH_WELLS, or use a stock ~%.0fx weaker (%.2f uL per well)."
         % (sirna_draw, P20_MIN, fold_weaker, SIRNA_PER_WELL * fold_weaker)),
        (reagent_neat >= P20_MIN,
         "Lipofectamine draw is %.2f uL, under the P20's minimum. Run more "
         "conditions or replicates." % reagent_neat),
        (min(optimem_in_arm, arm_ul) >= P300_MIN,
         "The P300 would meter %.1f uL, under its %.0f uL minimum. Raise "
         "replicates or the dose." % (min(optimem_in_arm, arm_ul), P300_MIN)),
        (not p.do_medium_change or EXCHANGE_UL >= P300_MIN,
         "The exchange is %.1f uL, under the P300's %.0f uL minimum."
         % (EXCHANGE_UL, P300_MIN)),
        # -- Volumes fit their vessels --
        (SIRNA_PER_WELL < arm_per_well and REAGENT_PER_WELL < arm_per_well,
         "siRNA or Lipofectamine per well does not fit a %.2f uL arm."
         % arm_per_well),
        (sirna_draw <= P20_CAP,
         "siRNA draw is %.2f uL, over the P20's %.1f uL. Lower siRNA per well "
         "or BATCH_WELLS." % (sirna_draw, P20_CAP)),
        (complex_ul <= prep_max,
         "A complex is %.1f uL. A prep well is %.2f mm deep, so %.0f uL is the "
         "most this run will put in it (%.0f%% of the brim). Lower BATCH_WELLS."
         % (complex_ul, prep["A1"].depth, prep_max, PREP_FILL_FRACTION * 100)),
        (final_prep_ul / prep_area >= min_prep_depth,
         "After %d dose(s) a prep well holds %.1f uL, standing %.2f mm deep, "
         "but the tip draws at %.2f mm and needs %.2f mm. Raise BATCH_WELLS "
         "above %d, or use a V-bottom prep plate."
         % (reps, final_prep_ul, final_prep_ul / prep_area, PREP_FLOOR_Z,
            min_prep_depth,
            int(math.ceil((min_prep_depth * prep_area + DOSE_UL * reps)
                          / (2.0 * arm_per_well))))),
        # -- The two prep-plate heights that are below PREP_FLOOR_Z --
        (0.0 < DRY_FLOOR_Z < PREP_FLOOR_Z,
         "DRY_FLOOR_Z is %.2f mm. It must be above the floor and below "
         "PREP_FLOOR_Z (%.2f mm): it is where a 2 uL drop is laid into an empty "
         "well, so it has to be lower than any draw, but not zero."
         % (DRY_FLOOR_Z, PREP_FLOOR_Z)),
        (mix_stroke >= P300_MIN,
         "The step-1 mix stroke works out at %.1f uL, under the P300's %.0f uL "
         "minimum, so the arm would never be mixed. Lower MIX_PREP_Z below "
         "%.2f mm, or raise BATCH_WELLS."
         % (mix_stroke, P300_MIN,
            (arm_ul - P300_MIN / 0.8) / max(prep_area, 0.01))),
        (MIX_PREP_Z + 0.5 <= arm_ul / prep_area,
         "A full arm is %.1f uL, standing %.2f mm, but the step-1 mix draws at "
         "%.2f mm. Lower MIX_PREP_Z."
         % (arm_ul, arm_ul / prep_area, MIX_PREP_Z)),
        (n_mix_tubes <= len(TUBE_MIX_POSITIONS),
         "The master mix needs %d tubes of %.0f uL; TUBE_MIX_POSITIONS lists "
         "%d. Add positions, or lower BATCH_WELLS."
         % (n_mix_tubes, tube_max, len(TUBE_MIX_POSITIONS))),
        (not mix_fill or max(mix_fill) <= tube_max,
         "A master-mix tube would hold %.0f uL, over the %.0f uL tube."
         % (max(mix_fill or [0]), tube_max)),
        (max(sirna_load, lipo_load) <= tube_max,
         "A source tube would need more than %.0f uL." % tube_max),
        (not p.do_medium_change or ARRIVAL_UL - EXCHANGE_UL >= residual_ul,
         "Removing %.0f uL drops the surface to %.0f uL, but REMOVE_Z of %.2f mm "
         "holds %.1f uL out of the tip's reach, so the tip would draw air and "
         "less than %.0f uL would come off. Lower REMOVE_Z below %.2f mm, or "
         "lower EXCHANGE_UL to %.0f uL."
         % (EXCHANGE_UL, ARRIVAL_UL - EXCHANGE_UL, REMOVE_Z, residual_ul,
            EXCHANGE_UL, (ARRIVAL_UL - EXCHANGE_UL) / cells_area,
            ARRIVAL_UL - residual_ul)),
        (DELIVER_Z > final_well_ul / cells_area,
         "The dose is released at %.1f mm but a dosed well stands %.2f mm deep, "
         "so the tip would sit in the liquid. Raise DELIVER_Z above %.2f mm."
         % (DELIVER_Z, final_well_ul / cells_area, final_well_ul / cells_area)),
        (DELIVER_Z < cells["A1"].depth,
         "DELIVER_Z of %.1f mm is above the %.2f mm rim of a cell well."
         % (DELIVER_Z, cells["A1"].depth)),
        (final_well_ul <= cells["A1"].max_volume,
         "%.0f uL on the cells plus a %.0f uL dose is over the %.0f uL well."
         % (final_well_ul - DOSE_UL, DOSE_UL, cells["A1"].max_volume)),
        # -- Enough supplies --
        (not p.do_medium_change or topups_available >= n_wells,
         "Growth medium runs out: the reservoir holds %d top-ups, the run "
         "needs %d. Use fewer wells or less medium on the cells."
         % (topups_available, n_wells)),
        (waste_total <= len(waste_wells) * min(WASTE_FILL_MAX,
                                               waste_wells[0].max_volume),
         "The run sends %.1f mL to waste across %d channel(s) capped at "
         "%.1f mL each. Add channels to WASTE_CHANNELS."
         % (waste_total / 1000.0, len(waste_wells),
            min(WASTE_FILL_MAX, waste_wells[0].max_volume) / 1000.0)),
        (n_tips300 <= 96 * len(p300.tip_racks),
         "Need %d P300 tips; %d rack(s) on the deck hold %d."
         % (n_tips300, len(p300.tip_racks), 96 * len(p300.tip_racks))),
        (n_tips20 <= 96 * len(p20.tip_racks),
         "Need %d P20 tips; %d rack(s) on the deck hold %d."
         % (n_tips20, len(p20.tip_racks), 96 * len(p20.tip_racks))),
    ]
    problems = [msg for ok, msg in checks if not ok]
    if problems:
        raise RuntimeError("Configuration problems:\n  - " + "\n  - ".join(problems))

    # =========================================================================
    # PART 6 - BENCH SHEET: what to load where, printed at the start
    # =========================================================================
    # Every position carries its slot ("S7:A1"). Four labware here have a well
    # called A1, and a bare "A1" is how a reagent ends up in the wrong vessel.
    say("=" * 70)
    say("%d conditions x %d replicate(s) = %d wells, %.1f uL dose%s"
        % (n_cond, reps, n_wells, DOSE_UL,
           "  [siRNA block at %d C]" % TEMP_C))
    say("LOAD, CHILLED block slot %d  (on the Temperature Module, %d C)"
        % (TUBE_SLOT, TEMP_C))
    for c in sourced:
        if c["cold"]:
            say("  S%d:%-3s %s, %.0f uL" % (c["slot"], c["source"], c["name"],
                                            sirna_load))
    say("LOAD, ROOM-TEMPERATURE rack slot %d  (Lipofectamine is never chilled)"
        % RT_SLOT)
    say("  S%d:%-3s neat Lipofectamine, %.0f uL" % (RT_SLOT, TUBE_LIPO, lipo_load))
    for c in sourced:
        if not c["cold"]:
            say("  S%d:%-3s %s, %.0f uL" % (c["slot"], c["source"], c["name"],
                                            sirna_load))
    for i, t in enumerate(mix_tubes):
        say("  S%d:%-3s LEAVE EMPTY, robot fills it: master mix %d of %d, "
            "%.0f uL for %d condition(s)"
            % (RT_SLOT, t.well_name, i + 1, len(mix_tubes), mix_fill[i],
               mix_served[i]))
    say("LOAD, reservoir slot 5")
    if p.do_medium_change:
        for w in growth_wells:
            say("  S5:%-4s growth medium, %.0f uL" % (w.well_name, growth_load))
    for w in optimem_wells:
        say("  S5:%-4s Opti-MEM, %.0f uL" % (w.well_name, optimem_load))
    if p.do_medium_change:
        say("EMPTY: waste S4 channels %s (%.1f mL total), prep plate S2."
            % ("/".join(WASTE_CHANNELS[:n_waste_ch]), waste_total / 1000.0))
    else:
        say("EMPTY: prep plate S2. No medium change, so nothing to waste.")
    say("       Cells S1 arrive in %.0f uL." % ARRIVAL_UL)
    say("PLATE MAP, slot 1  (number = condition, . = unused)")
    grid = {w.well_name: c["number"] for c in conditions for w in c["dests"]}
    say("     " + " ".join("%3d" % i for i in range(1, n_cols + 1)))
    for r_i, row in enumerate(cells.rows()):
        say(("  %s  " % "ABCDEFGH"[r_i]
             + " ".join("%3s" % grid.get(w.well_name, ".") for w in row)).rstrip())
    for c in conditions:
        say("  %2d %-15s prep %-4s -> %s"
            % (c["number"], c["name"],
               c["prep"].well_name if c["prep"] else "-",
               ", ".join(w.well_name for w in c["dests"])))
    if p.do_medium_change:
        say("Medium change: %.0f uL off and %.0f uL fresh back, per well, column "
            "by column. Surface falls to %.0f uL; REMOVE_Z holds ~%.0f uL below "
            "the tip, so it stays in liquid throughout."
            % (remove_ul, topup_ul, ARRIVAL_UL - EXCHANGE_UL, residual_ul))
    else:
        say("Medium change: OFF. Cells keep the %.0f uL they arrive in."
            % ARRIVAL_UL)
    say("Each dosed well ends at %.0f uL." % final_well_ul)
    say("Batch x%d: %.1f uL per arm (%.2f uL siRNA + %.1f uL Opti-MEM), "
        "%.1f uL complex per prep well, cap %.0f uL."
        % (BATCH_WELLS, arm_ul, sirna_draw, optimem_in_arm, complex_ul, prep_max))
    say("          %.1f uL left after %d dose(s), standing %.2f mm."
        % (final_prep_ul, reps, final_prep_ul / prep_area))
    say("PREP PLATE ORDER: siRNA FIRST, into the dry well at %.2f mm, then "
        "%.1f uL Opti-MEM on top of it." % (DRY_FLOOR_Z, optimem_in_arm))
    say("          %d condition(s) at a time (%d group(s)), so no siRNA drop "
        "waits long in a dry well."
        % (INTERLEAVE_N,
           int(math.ceil(len(dosed) / float(INTERLEAVE_N))) if dosed else 0))
    say("          Mixed %d x %.1f uL at %.0f uL/s, then %d x %.1f uL at "
        "%.0f uL/s, drawing at %.2f mm, by the SAME P300 tip that poured that "
        "well's Opti-MEM. Fresh tip for every well."
        % (MIX_PREP_FAST_N, mix_stroke, MIX_PREP_FAST_ULS,
           MIX_PREP_SLOW_N, mix_stroke, MIX_PREP_SLOW_ULS, MIX_PREP_Z))
    say("          (P300 default %.2f uL/s, so rate %.3f then %.3f: %s the "
        "default, then %s it.)"
        % (default_uls[p300.mount], rate_for(p300, MIX_PREP_FAST_ULS),
           rate_for(p300, MIX_PREP_SLOW_ULS),
           "above" if MIX_PREP_FAST_ULS > default_uls[p300.mount] else "below",
           "below" if MIX_PREP_SLOW_ULS < default_uls[p300.mount] else "above"))
    say("siRNA draw %.2f uL per tube. Dose %.1f uL as ONE drop at rate %.2f."
        % (sirna_draw, DOSE_UL, DISPENSE_RATE))
    say("Tips: %d P20, %d P300." % (n_tips20, n_tips300))
    say("=" * 70)

    # =========================================================================
    # PART 7 - HELPERS: how each kind of action is done
    # =========================================================================

    # ---- Travel ---------------------------------------------------------------
    # `at` remembers which labware each pipette is over. Moving to a different
    # labware is the only move that can hit something on the way, so only that
    # move rises to SAFE_Z. Well to well on one plate stays low and fast.
    at = {}

    def hop(pip, w):
        if at.get(pip.mount) is not w.parent:
            pip.move_to(w.top(), minimum_z_height=SAFE_Z)
            at[pip.mount] = w.parent

    def pick(pip):
        """Rise to SAFE_Z and travel to the rack holding the next tip, then take
        that tip by name. With two racks the next tip is not always in the first
        one, and letting the API find it after a move to the wrong rack would
        plan a low hop across the deck, past the Temperature Module."""
        nxt = None
        for rack in pip.tip_racks:
            nxt = rack.next_tip()
            if nxt is not None:
                break
        if nxt is None:
            raise RuntimeError("Out of tips on the %s mount." % pip.mount)
        pip.move_to(nxt.top(), minimum_z_height=SAFE_Z)
        at[pip.mount] = nxt.parent
        pip.pick_up_tip(nxt)

    def done(pip):
        if trash_well is not None:
            pip.move_to(trash_well.top(), minimum_z_height=SAFE_Z)
        at[pip.mount] = None
        pip.drop_tip()

    def wait(minutes):
        if minutes > 0:
            protocol.delay(minutes=minutes)

    # ---- Aiming: how high above the floor to put the tip ----------------------
    # Each takes the volume the vessel will hold once the action is done.
    def flat_z(ul, floor_area):
        """Flat wells and channels: SUBMERGE under the surface, never below MIN_Z."""
        return MIN_Z if ul <= 0 else max(MIN_Z, ul / floor_area - SUBMERGE)

    def prep_z(ul):
        return flat_z(ul, prep_area)

    def res_z(ul):
        return flat_z(ul, res_area)

    def tube_z(ul):
        """Tubes: always TUBE_FLOOR_Z off the floor, whatever the tube holds.
        One fixed height works for any tube shape."""
        return TUBE_FLOOR_Z

    def dry_z(ul):
        """An EMPTY prep well. 2 uL beads up instead of spreading, so there is
        no surface to aim under and the usual arithmetic gives a height in mid
        air. Go to the floor instead and let the drop touch down."""
        return DRY_FLOOR_Z

    def floor_z(ul):
        """Complexes: always drawn from the floor of the prep well."""
        return PREP_FLOOR_Z

    # ---- Moving liquid ----------------------------------------------------------
    def take(pip, w, volume, z, rate=ASPIRATE_RATE, touch=True):
        """Aspirate from a tracked well, then touch the tip off on the wall to
        shed the drop clinging to its outside."""
        after = level[w] - volume
        if after < -0.05:
            raise RuntimeError("%s: asked for %.2f uL, %.2f left."
                               % (w.well_name, volume, level[w]))
        hop(pip, w)
        pip.aspirate(volume, w.bottom(z(after)), rate=rate)
        if touch:
            protocol.delay(seconds=1)
            pip.touch_tip(w, v_offset=-2, radius=0.8, speed=TOUCH_SPEED)
        level[w] = after

    def give(pip, w, volume, z, rate=ASPIRATE_RATE, push_out=0):
        """Dispense under the surface the well will have afterwards, so the
        liquid is laid in, not dropped through air (no foam). push_out adds
        plunger travel past the volume, for a drop too small to let go of the
        tip on its own; it is 0 everywhere the tip ends up under liquid."""
        after = level[w] + volume
        hop(pip, w)
        pip.dispense(volume, w.bottom(z(after)), rate=rate, push_out=push_out)
        level[w] = after

    # No pre-wetting anywhere in this protocol. A dry tip does hold a little
    # liquid back on its inner wall, so a first dispense runs slightly short,
    # but every tip here is used the same way: one fresh tip, one draw, one
    # dispense, per siRNA tube and per prep well. The shortfall is therefore
    # the same for every condition - an offset, not a spread - and a uniform
    # offset does not change what this plate compares. The two places a single
    # tip makes several pours are the master mix and the medium top-up, and
    # both carry EXCESS or are medium, where it does not matter.

    def first_with(pool, volume):
        """The first reservoir channel that still has `volume` above its dead volume."""
        return next((w for w in pool if level[w] - res_dead >= volume - 0.05), None)

    def split_equal(volume, cap):
        """Split a volume into equal parts no bigger than `cap`."""
        if volume <= 0:
            return []
        n = max(1, int(math.ceil(volume / cap)))
        return [volume / n] * n

    def bulk(pip, dest, volume, pool):
        """Reservoir to well, released just inside the rim without touching
        the liquid, so one tip can serve many wells."""
        for this in split_equal(volume, P300_CAP):
            src = first_with(pool, this)
            if src is None:
                raise RuntimeError("Reservoir ran out; pour more.")
            take(pip, src, this, res_z, rate=BULK_RATE, touch=False)
            hop(pip, dest)
            pip.dispense(this, dest.top(DISPENSE_FROM_TOP), rate=BULK_RATE)
            pip.blow_out(dest.top(DISPENSE_FROM_TOP))
            if dest in level:
                level[dest] += this

    # ---- Mixing -------------------------------------------------------------------
    def mix_well(pip, w, z, pre_complex):
        """Draw from the vessel's own floor height, return under the surface,
        slowly. z(0) is that floor: MIN_Z in a plate, TUBE_FLOOR_Z in a tube."""
        vol = level[w]
        stroke = min(vol * 0.5, (pip.max_volume - 0.5) * 0.8)
        if stroke < 1.0:
            return
        passes, most = MIX_LIPID if pre_complex else MIX_COMPLEX
        strokes = min(most, max(MIX_MIN, int(math.ceil(passes * vol / stroke))))
        hop(pip, w)
        for _ in range(strokes):
            pip.aspirate(stroke, w.bottom(z(0)), rate=GENTLE_RATE)
            pip.dispense(stroke, w.bottom(z(level[w])), rate=GENTLE_RATE, push_out=0)

    def mix_prep(pip, w):
        """The step-1 mix: fold the siRNA sitting on the floor up into the
        Opti-MEM that was just poured on top of it. Draws low, where the siRNA
        is, and returns just under the surface, so each stroke turns the well
        over instead of shuttling the same liquid up and down in one place.
        Speeds are in uL/s and converted per pipette, so the stroke means the
        same thing whichever pipette is holding the tip."""
        if mix_stroke < P300_MIN:
            return
        vol = level[w]
        low = w.bottom(MIX_PREP_Z)
        high = w.bottom(max(MIX_PREP_Z + 0.5, vol / prep_area - 0.5))
        hop(pip, w)
        for n, speed in ((MIX_PREP_FAST_N, MIX_PREP_FAST_ULS),
                         (MIX_PREP_SLOW_N, MIX_PREP_SLOW_ULS)):
            r = rate_for(pip, speed)
            for _ in range(n):
                pip.aspirate(mix_stroke, low, rate=r)
                pip.dispense(mix_stroke, high, rate=r, push_out=0)

    # ---- Medium change ------------------------------------------------------------
    def change_medium():
        """Column by column: drain a column to waste, refill it, move on.
        Draining the whole plate first would leave the first wells at ~1 mm of
        medium for the whole drain (about 14 min at 72 wells). Two tips per
        column: a tip that has touched spent medium never goes near the clean
        reservoir."""
        for col in sorted(cols_in_use):
            col_wells = cols_in_use[col]
            # Drain
            pick(p300)
            for w in col_wells:
                for this in split_equal(remove_ul, P300_CAP):
                    hop(p300, w)
                    p300.aspirate(this, w.bottom(REMOVE_Z), rate=ASPIRATE_RATE)
                    bin_ = next((x for x in waste_wells
                                 if level[x] + this <= WASTE_FILL_MAX), None)
                    if bin_ is None:
                        raise RuntimeError("Waste full; add WASTE_CHANNELS.")
                    hop(p300, bin_)
                    p300.dispense(this, bin_.top(-5.0), rate=BULK_RATE)
                    p300.blow_out(bin_.top(-5.0))
                    # A blow-out leaves the plunger past its bottom, and the
                    # next aspirate would otherwise reset it over the CELL well:
                    # the arm stops above the well, moves the plunger, then goes
                    # down and draws, which looks like two aspirations. Reset it
                    # here, over the waste, instead.
                    p300.prepare_to_aspirate()
                    level[bin_] += this
            done(p300)
            # Refill
            pick(p300)
            for w in col_wells:
                bulk(p300, w, topup_ul, growth_wells)
            done(p300)

    # =========================================================================
    # PART 8 - RUN: the only part that moves the robot
    # =========================================================================

    # ---- 0. Medium change first (optional) -------------------------------------
    if p.do_medium_change:
        say(">> 0. Medium change, column by column")
        change_medium()

    # ---- 1. The siRNA arms: siRNA, Opti-MEM on top, mix ------------------------
    # Done INTERLEAVE_N conditions at a time: siRNA into that group's dry wells,
    # then straight back over the same group to pour the Opti-MEM and mix each
    # one. The siRNA goes in FIRST, onto a dry floor, so that 100 uL landing on
    # a 2 uL drop does most of the mixing by itself; 2 uL added to 100 uL of
    # standing Opti-MEM tends to stay where the tip left it. Small groups keep
    # the wait between the two short - see INTERLEAVE_N.
    #
    # TIPS: the P300 tip that pours a well's Opti-MEM is the same tip that mixes
    # that well, and then it is thrown away. It is NOT carried on to the next
    # well, not even inside a group: once it has mixed, it has been a millimetre
    # deep in that condition's siRNA, and the next well would get a dose of the
    # one before it. So one P300 tip per prep well, one P20 tip per siRNA tube.
    say(">> 1. %d siRNA arm(s), %d at a time: %.2f uL siRNA into the dry well, "
        "%.1f uL Opti-MEM on top, then %d mix stroke(s) of %.1f uL"
        % (len(dosed), INTERLEAVE_N, sirna_draw, optimem_in_arm,
           MIX_PREP_FAST_N + MIX_PREP_SLOW_N, mix_stroke))
    say("       (%d stroke(s) at %.0f uL/s, then %d at %.0f uL/s; the P300's own "
        "default is %.2f uL/s)"
        % (MIX_PREP_FAST_N, MIX_PREP_FAST_ULS, MIX_PREP_SLOW_N,
           MIX_PREP_SLOW_ULS, default_uls[p300.mount]))
    for g_start in range(0, len(dosed), INTERLEAVE_N):
        group = dosed[g_start:g_start + INTERLEAVE_N]
        say("   group %d of %d: %s"
            % (g_start // INTERLEAVE_N + 1,
               int(math.ceil(len(dosed) / float(INTERLEAVE_N))),
               ", ".join("%s into prep %s" % (c["name"], c["prep"].well_name)
                         for c in group)))
        # 1a. siRNA into this group's empty wells, a fresh P20 tip each.
        for c in group:
            if c["source"] is None:
                continue      # reagent-only: no siRNA, its arm is all Opti-MEM
            w = c["prep"]
            pick(p20)
            take(p20, c["src"], sirna_draw, tube_z)
            # Nothing to dispense under and nothing to mix with yet: lay the drop
            # on the floor and push the plunger a little past it so none of the
            # 2 uL stays hanging on the tip.
            give(p20, w, sirna_draw, dry_z, rate=PREP_RATE,
                 push_out=SIRNA_PUSH_OUT)
            done(p20)
        # 1b. Opti-MEM on top, and that same tip mixes the well before it goes.
        for c in group:
            w = c["prep"]
            # Reagent-only has no siRNA tube, so its Opti-MEM is the whole arm.
            volume = arm_ul if c["kind"] == "reagent_only" else optimem_in_arm
            pick(p300)
            for this in split_equal(volume, P300_CAP):
                src = first_with(optimem_wells, this)
                if src is None:
                    raise RuntimeError("Opti-MEM ran out; pour more.")
                take(p300, src, this, res_z, rate=BULK_RATE, touch=False)
                # Low, not over the rim: 100 uL dropped 8 mm at full speed would
                # splash siRNA up the wall, above where a mix stroke can reach.
                give(p300, w, this, prep_z, rate=BULK_RATE)
            mix_prep(p300, w)
            done(p300)

    # ---- 2. Opti-MEM into the master-mix tubes, one tip -------------------------
    # These hold no siRNA, so one tip serves them all.
    say(">> 2. Opti-MEM into %d master-mix tube(s), %.0f uL total"
        % (len(mix_tubes), optimem_in_mix))
    pick(p300)
    for t, v in zip(mix_tubes, mix_optimem):
        bulk(p300, t, v, optimem_wells)
    done(p300)

    # ---- 3. Lipid master mix, then stand ----------------------------------------
    say(">> 3. Master mix: %.2f uL neat Lipofectamine across %d tube(s)"
        % (reagent_neat, len(mix_tubes)))
    pick(p20)
    for t, r in zip(mix_tubes, mix_reagent):
        for this in split_equal(r, P20_CAP):
            take(p20, lipo_tube, this, tube_z)
            give(p20, t, this, tube_z)
    done(p20)
    pick(p300)
    for t in mix_tubes:
        mix_well(p300, t, tube_z, pre_complex=True)
    done(p300)
    wait(p.stand_min)

    # ---- 4. Master mix into every prep well, one tip per condition --------------
    say(">> 4. Combining, %.1f uL into each of %d condition(s)" % (arm_ul, len(dosed)))
    for c in dosed:
        pick(p300)
        for this in split_equal(arm_ul, P300_CAP):
            take(p300, c["mix"], this, tube_z)
            give(p300, c["prep"], this, prep_z)
        mix_well(p300, c["prep"], prep_z, pre_complex=False)
        done(p300)

    # ---- 5. Incubation ---------------------------------------------------------
    wait(p.incubation_min)

    # ---- 6. Delivery: one draw from the prep floor, one drop inside the well -----
    say(">> 6. Delivering %.1f uL to %d well(s), one drop each at %.1f mm, "
        "fresh tip every time" % (DOSE_UL, n_dosed_wells, DELIVER_Z))
    for c in dosed:
        for w in c["dests"]:
            pick(p20)
            take(p20, c["prep"], DOSE_UL, floor_z)
            p20.dispense(DOSE_UL, w.bottom(DELIVER_Z), rate=DISPENSE_RATE)
            p20.blow_out(w.bottom(DELIVER_Z))
            done(p20)
    # The leftover working solution is discarded, so stop cooling an empty
    # rack rather than leave the block running after the run ends.
    module.deactivate()
    say("DONE: %d dosed well(s), %d untransfected, medium change %s."
        % (n_dosed_wells, n_wells - n_dosed_wells,
           "done" if p.do_medium_change else "skipped"))
