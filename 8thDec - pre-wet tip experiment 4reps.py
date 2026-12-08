from opentrons import protocol_api

metadata = {
    "apiLevel": "2.19",
    "protocolName": "Team5 Experiment 3 pipetting precision",
    "author": "Team 5"}

# Settings
RESERVOIR = "4ti0131_12_reservoir_21000ul"
PLATE = "costar3370flatbottomtransparent_96_wellplate_200ul"
TIPS_20 = "opentrons_96_tiprack_20ul"
TIPS_300 = "opentrons_96_tiprack_300ul"
MOUNT_R = "right"
MOUNT_L = "left"
MIX_VOL_TEST = 20
MIX_REPS_RATIO = 5


high_val = -10

def run(protocol: protocol_api.ProtocolContext):

    # Load labware
    plate_test = protocol.load_labware(PLATE, 2)
    reservoir = protocol.load_labware(RESERVOIR, 3)
    tiprack_20 = protocol.load_labware(TIPS_20, 4)

    tiprack_300 = protocol.load_labware(TIPS_300, 6)
    #Conditions are in the following order: aspiration, dispension, height, pre-wetting


    # Load pipette AFTER loading tip rack
    p20 = protocol.load_instrument("p20_single_gen2",MOUNT_R,
        tip_racks=[tiprack_20])
    p300 = protocol.load_instrument("p300_single_gen2", MOUNT_L,
        tip_racks=[tiprack_300])
  
    dye = reservoir["A1"]
    pbs = reservoir["A7"]
    test_wells = plate_test.columns()
    def pre_wet_5_H():     
        p20.aspirate(5, dye.top(high_val), rate=0.5) 
        p20.dispense(5, dye.top(high_val), rate=0.5) 
    def pre_wet_1_H():     
        p20.aspirate(1, dye.top(high_val), rate=0.5) 
        p20.dispense(1, dye.top(high_val), rate=0.5) 

    def pre_wet_5_L():     
        p20.aspirate(5, dye.bottom(1.5), rate=0.5) 
        p20.dispense(5, dye.bottom(1.5), rate=0.5) 
    def pre_wet_1_L():     
        p20.aspirate(1, dye.bottom(1.5), rate=0.5) 
        p20.dispense(1, dye.bottom(1.5), rate=0.5) 

    # Aspiration function
    def take_300(vol, well, height):
        p300.aspirate(vol, well.bottom(height), rate=0.5)
    # Mixing function
    def mix_small(well):
        for i in range(4):
            p20.aspirate(MIX_VOL_TEST, well.bottom(1), rate=1)
            p20.dispense(MIX_VOL_TEST, well.bottom(1), rate=2, push_out=0)
        p20.aspirate(MIX_VOL_TEST, well.bottom(1), rate=1)
        p20.dispense(MIX_VOL_TEST, well.bottom(1), rate=0.5, push_out=0)
    
    
    # STEP 1: Add pbs to wells
    p300.pick_up_tip()
    for column in test_wells[:7]:
        for well in column[:4]:
            take_300(100, pbs, 1.5)
            p300.dispense(100, well.bottom(0.8),rate=0.5)
            p300.blow_out(well.top(-2))
    p300.drop_tip()

    # STEP 2: Add dye to experiment wells
#1 - prewet, 5, high
    for well in test_wells[0][:4]:
        p20.pick_up_tip()
        pre_wet_5_H()    
        p20.aspirate(1, dye.top(high_val), rate=0.5) 
        p20.dispense(1, well.bottom(0.8), rate=0.5)
        p20.blow_out(well.top(-2))
        p20.drop_tip() #Because the dispension height looks at whether all the dye is released,
            # mixing with the same pipette may recover any unreleased dye
        p20.pick_up_tip()
        mix_small(well) 
        p20.blow_out(well.top(-2))
        p20.drop_tip()
#2      prewet, 1, high
    for well in test_wells[1][:4]:
        p20.pick_up_tip()
        pre_wet_1_H()    
        p20.aspirate(1, dye.top(high_val), rate=0.5) 
        p20.dispense(1, well.bottom(0.8), rate=0.5)
        p20.blow_out(well.top(-2))
        p20.drop_tip() #Because the dispension height looks at whether all the dye is released,
            # mixing with the same pipette may recover any unreleased dye
        p20.pick_up_tip()
        mix_small(well) 
        p20.blow_out(well.top(-2))
        p20.drop_tip()
#3 no prewet, high
    for well in test_wells[2][:4]:
        p20.pick_up_tip()
        p20.aspirate(1, dye.top(high_val), rate=0.5) 
        p20.dispense(1, well.bottom(0.8), rate=0.5)
        p20.blow_out(well.top(-2))
        p20.drop_tip() #Because the dispension height looks at whether all the dye is released,
            # mixing with the same pipette may recover any unreleased dye
        p20.pick_up_tip()
        mix_small(well) 
        p20.blow_out(well.top(-2))
        p20.drop_tip()
#4 - prewet, 5, low
    for well in test_wells[3][:4]:
        p20.pick_up_tip()
        pre_wet_5_L()    
        p20.aspirate(1, dye.bottom(1.5), rate=0.5) 
        p20.dispense(1, well.bottom(0.8), rate=0.5)
        p20.blow_out(well.top(-2))
        p20.drop_tip() #Because the dispension height looks at whether all the dye is released,
            # mixing with the same pipette may recover any unreleased dye
        p20.pick_up_tip()
        mix_small(well) 
        p20.blow_out(well.top(-2))
        p20.drop_tip()
#5      prewet, 1, low
    for well in test_wells[4][:4]:
        p20.pick_up_tip()
        pre_wet_1_L()    
        p20.aspirate(1, dye.bottom(1.5), rate=0.5) 
        p20.dispense(1, well.bottom(0.8), rate=0.5)
        p20.blow_out(well.top(-2))
        p20.drop_tip() #Because the dispension height looks at whether all the dye is released,
            # mixing with the same pipette may recover any unreleased dye
        p20.pick_up_tip()
        mix_small(well) 
        p20.blow_out(well.top(-2))
        p20.drop_tip()
#3 no prewet, low
    for well in test_wells[5][:4]:
        p20.pick_up_tip()
        p20.aspirate(1, dye.bottom(1.5), rate=0.5) 
        p20.dispense(1, well.bottom(0.8), rate=0.5)
        p20.blow_out(well.top(-2))
        p20.drop_tip() #Because the dispension height looks at whether all the dye is released,
            # mixing with the same pipette may recover any unreleased dye
        p20.pick_up_tip()
        mix_small(well) 
        p20.blow_out(well.top(-2))
        p20.drop_tip()
