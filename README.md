#  Genetic manipulation of cells in high-throughput  
Introduction of genetic material by transfection for in-vitro cell manipulation
# Authors
- **Sonam Tobgay** 
- **Natasha Connor**
- **Hyejeong Kang** 

# Overview
This project adapts a siRNA transfection workflow for 12 wells for automated use in a 96-well plate on the Opentrons OT-2. 

The reference protocol (Figure 1) shared by the client is:
1) Use a 100 uM siRNA working solution. The siRNA is diluted at a ratio of 2  uLsiRNA to 100 uL Opti-MEM.
2) Prepare the Lipofectamine 2000 dilution separately in Opti-MEM with the same siRNA ratio and incubate for 5min at room temperature.
3) Combine equal volumes of the siRNA and Lipofectamine dilutions and incubate for 20min at room temperature.
4) Transfect 200uL into different areas of one well in a 12 well plate

The volumes are scaled down for a 96-well plate which gives dilution 0.2 uL siRNA/Lipofectamine in 10 uL Opti-MEM. Therefore, the siRNA dilution is prepared in batches for 10 wells using 2 uL of 10 uM siRNA working solution per 100 uL of Opti-MEM. This preserves the dilution ratio and avoids pipetting 0.2 uL of siRNA for each well. The original protocol distributes the siRNA-lipofectamine dropwise across several positions in each 12-well. For the smaller wells of a 96-well plate, Dr Weinert advised delivering the full 20 uL in one dispense at one position per well.

<img width="923" height="420" alt="image" src="https://github.com/user-attachments/assets/517f5cff-84f1-4f0f-96d2-dba73f9159e2" />

*Figure 1. Reference protocol of siRNA transfection into a 12-well plate.*

## User interface
After uploading the python protocol to the Opentrons App, users can adjust the experiment before each run. Depending on these settings the plate layout and reagent volumes change.
This interface allows the users to change:
- the number of siRNAs (1-20)
- the number of replicates (1-4)
- Medium change or no change
- Any combination of 3 controls: Scrambled siRNA, Lipofectamine only, untransfected

![Opentrons App run-parameter form](./parameters.png)

_Figure 2. Parameter form for the siRNA transfection protocol in the Opentron. This example shows input for 5 siRNAs with 3 replicates_.

Before pipetting, the code checks that the selected conditions and replicates fit on the destination plate, that the required transfers meet the pipette volumes, and that the prep wells, master-mix tube, waste reservoir and tip racks can accommodate the run.  The code prints the setup instructions as protocol comments. The `LOAD` entries show reagent positions and loading volumes. The `PLATE MAP` entry lists each condition, its prep well and its destination wells. The `Tips` entry gives the number of P20 and P300 tips required.

## Initial labware setup
P300 Gen2 on the left and the P20 Gen2 on the right. 
1. Destination plate - Costar 3370 96-well plate with cells with 100 uL of culture medium
2. Prep plate - empty Costar 3370 96-well plate for preparing the siRNA-Lipofectamine complex for transfection 
3. First 20 uL tip rack
4. Waste reservoir - leave empty.
5. Reagent reservoir - media in A1/A2 and Opti-MEM in A12/A11
6. 300 uL tip rack.
7. Temperature Module at 10C with the siRNA tube block - siRNAs from A1-D2 and scrambled siRNA in D6 
8. Tube rack at room temperature - Lipofectamine 2000 in A1 and empty master mix tubes in A2, A4, A5 and A6 as required
9. Second 20 uL tip rack (required for 18 or more siRNA conditions with 4 replicates and controls)
10. Empty
11. Empty

![OT-2 labware setup](./labware.png)

*Figure 3. OT-2 labware setup. The deck slot numbers correspond to the numbered list above.*

### Prep plate and destination plate layout

- Prep plate (slot 2) - Each condition that receives transfection Lipofectamine-siRNA is assigned one prep well. For up to 12 conditions, the code fills wells across row A (A1 - A12). For more than 12 conditions, it fills wells down each column (A1-H1 then A2-H2).
- Destination plate (slot 1) - Each condition is assigned the number of replicate wells selected in the Opentrons App. For up to 12 conditions, each condition gets its own column, with replicates down the rows. For more than 12 conditions, conditions are grouped into eight rows.

![Plate layout for nine siRNAs](9_siRNAs.JPG)

*Figure 4. 96 well destination plate layout for 9 siRNAs and 3 controls in triplicate. Columns 1-9 contain siRNAs 1-9. Columns 10-12 contain the scrambled siRNA (SC), Lipofectamine only (RO) and untransfected (UT) controls, respectively. Rows A-C contain the three replicates*

![Plate layout for 20 siRNAs](20_siRNAs.JPG)

*Figure 5. 96 well destination plate layout for 20 siRNAs and 3 controls in triplicate. Replicates are arranged side by side in 3 columns (1-3, 4-6 and 7-9), taking 69 wells. Control abbreviations are defined in Figure 3.*

## Workflow
1. Exchange the culture medium. If switched on in the Opentrons App, the P300 removes 60 uL of medium from each well and replaces it with 60 uL of fresh medium. The robot completes one column before moving to the next.
2. Prepare the siRNA dilutions in the slot 2 prep plate. The P300 adds 100 uL of Opti-MEM to each targeting or scrambled siRNA prep well. The P20 adds 2 uL of 10 uM siRNA below the liquid surface, aiming 2mm below the estimated liquid surface after dispensing and the P300 mixes the dilution. Then the Lipofectamine-only control is added.
3. Prepare the Lipofectamine master mix in the slot 8 tube rack. The robot dilutes Lipofectamine 2000 in Opti-MEM and mixes in the tube rack, separated from the siRNA due to different temperature requirements. The code adds one or more tubes based on the number of siRNA conditions used. The diluted Lipofectamine incubates for 5 minutes by default.
4. Combine and incubate the mixtures. The P300 adds 100 uL of diluted Lipofectamine to each prepared dilution in slot 2 and mixes. This incubates for 20 minutes by default. 
5. Transfecting cells in slot 1. The P20 transfers 20 uL from each prep well to each assigned replicate well. It delivers the 2uL at one position, 3 mm above the well floor, using a fresh tip for every replicate. The untransfected control receives no transfection mixture.

## Problems encountered and solved
- Small-volume pipetting: Reducing the 12 well protocol down tenfold gave 0.2 uL of 100 uM siRNA per well. To avoid pipetting 0.2 uL directly, the robot prepares a batch using 2 uL of 10 µM siRNA in 100 uL of Opti-MEM, preserving the original dilution ratio.
- Tip clearance in the reagent tubes: P300 tips were reaching too far into the 1.5 mL tubes and bending. We first attributed this to the tubes' conical shape against their cylindrical labware definition, but the real cause was a mis-calibrated rack, corrected with a position offset. The code still sets separate aspiration heights for the two pipettes, 1 mm above the floor for the P20, and 2 mm for the wider P300 tip. 
- Temperature Module clearance: The module's block stands 129 mm while everything else on the deck is under 32 mm, and the OT-2 does not check its own path. Pipette is now lifted to 140 mm above the deck when moving between labware to not hit the temperature module. 
- Master-mix capacity: Larger runs need more master mix so there needs to be more than one 1,5 mL tubes. The code calculates how many tubes are needed and prints the volume for each.
- Waste reservoir capacity: The code calculates the liquid waste dispensed into the reservoir wells during the run, moving to the next one to avoid overflow.
- Medium exchange: The robot removes and replaces media one column at a time. Same tips are used for the same column, which helps in reducing the tips used. There is no issue expected with reusing tips as cells are in same condition before the siRNA transfection.


## Future work
- The medium change: With 100 µL media in the wells of cell plate, we try to change as much as possible. For now, it’s capped at 60 µL removal, aspirating 1 mm above the floor of wells. However, the medium change is not 100% accurate and still gives issue. The user can opt to do this step manually and turn it off in the user interface, but room for further optimisation in future. 
- No knockdown data: The dye runs tested liquid handling only. The protocol still has to be run with cells and compared against manual transfection for both knockdown efficiency and well-to-well variability.
- Single-channel throughout:  We use single-channel pipette throughout the protocol since we require both p20 and p300 for both Opentron arms. We should check if there is a possibility of using multichannel pipette in steps such as medium exchange, mixing of the siRNA-OptiMEM, mixing of lipofectamine-OptiMEM or just general transfer of reagents.
- Further explore ways to optimise small volume pipetting accuracy.
  
# Optimisation Workflow
### 1. Testing dispense height and tip reuse (Code: Experiment 1 - dispense height and tip reuse)

When adapting the client’s protocol from 12 wells to 96 wells, we needed the OT-2 to deliver a consistent 20 uL to each of up to 4 replicate wells. The client observed that, by the 3rd or 4th dispense with a reused tip, the siRNA-Lipofectamine could coat the outside of the tip and make the drop harder to release. She released this by touching the tip to the culture medium before discarding it. We tested if a hanging drop could merge with the receiving liquid while the tip stayed above the surface. Reusing a tip across wells receiving the same mixture would save time on tip changes and reduce plastic waste. Keeping the tip above the liquid would also reduce the risk of carrying medium back to the source through direct tip contact.

All heights are measured from the well floor.
- **5.0 mm** - The dispense formed larger drops.
- **6.0 mm** - The first small drop detached before reaching the liquid. Later drops merged with the surface as the liquid level rose. Lowering the tip further risked submerging it.
- **3.0 mm** - The tip entered the receiving liquid while staying above the well floor to avoid touching cells attached to the bottom of the well.

Buffer and fluorescein were drawn from channels A7 and A1 respectively of the reservoir (slot 5). The source plate (slot 2) contained 204 uL of fluorescein per well in A1-F3. Columns 1-2 supplied the 5 and 6 mm runs, and column 3 supplied the 3 mm runs. At each dispense height, the OT‑2 transferred 20 uL of fluorescein into 4  wells containing 100 uL buffer (Slot 1), using a fresh tip per well or one tip for all transfers. The 4 blanks (E9-E12) each contained 120 uL of buffer. We used fluorescence to compare dye delivery and calculated the coefficient of variation (CV) to compare dispensing consistency across heights and between fresh and reused tips. 

![Receiving plate layout for Code B](./CodeB_plate%20design.JPG)

*Figure 6. Receiving plate layout. Each group of 4 wells represents 4 dispenses at the indicated height, using either a fresh tip per well (f) or one tip across all four wells (r). B indicates blanks.*

The final protocol dispenses the 20 uL at 3.0 mm above the well floor using a fresh tip for each receiving well.

### 2. Testing tip pre-wetting at 5 mm (Code: Experiment 2 - tip pre-wetting 20uL)
In Experiment 1, at a dispense height of 5 mm with a reused tip, fluorescence was lower on the first dispense than on the next three, which became relatively consistent. The tip was dry at the start of the run, so we tested if pre-wetting it would improve delivery on the first dispense.

The OT-2 pre-wetted each tip by aspirating 20 uL of fluorescein and dispensing it to the same source well. During fresh tip, a new tip was pre-wetted before each transfer. In the reused tip condition, one tip was pre-wetted before the first of four transfers.

The source wells (slot 2) each contained 204 uL of fluorescein. In each run, the OT-2 dispensed 20 uL of fluorescein into 4 receiving wells containing 100 uL of buffer. The dispense height was 5 mm above the well floor, with 3 runs per tip reuse/fresh condition. On the receiving plate rows A, C and E ran fresh tip in columns 1-4 and one reused tip ran in columns 5-8. Wells E9-E12 served as blanks and each contained 120 uL of buffer.

Pre-wetting did not improve first dispense fluorescence compared with the earlier 5 mm runs with a reused tip. The final protocol uses a fresh tip for each well and dispenses 20 uL dose at 3 mm above the well floor.

### 3. Improving small pipetting precision (Code: Experiment 3 - four factor pipette precision)
This tested how four variables affected 1 uL accuracy. The OT-2 pipetted 1 uL fluorescein dye using 16 combinations of variables four times, over 64 wells in total. These wells were pre-filled with 49 uL of PBS.

The test wells were compared to wells of theoretically equal fluorescein:PBS ratio and 50 uL volume. These were created from eight 200 uL mixes. The OT-2 transferred 50 uL of each into two separate wells, resulting in 16 x 50 uL wells - 'comparison wells'. The comparison wells, with minimum pipetted volume being four times that of the test wells, were expected to have a more reliable 1:49 fluorescein/PBS ratio. The two subsets of each large well are technical replicates, but they also help account for the possibility of unevenly-distributed fluorescein within the large wells.

Variables:
  - **Aspiration speed:** 0.1, 0.5 (ratio of p20 pipette standard speed)
  - **Dispensing speed:** 0.1, 0.5 (ratio of p20 pipette standard speed)
  - **Dispensing height:** 1mm, 2mm (distance from well bottom)
  - **Pre-wetting pipette:** Yes, No (aspirating and dispensing 5 uL fluorescein / siRNA once before aspirating 1 uL)

Unlike the comparison wells, the test well dispensing did not include blow-out. This was to both avoid splashes and measure the accuracy of the the variables more closely, as blow-outs may blunt the effect of liquid remaining inside the pipette enough to make it not visible within the small data sample. The two subsets of one large mixing well were anomalous, showing the same fluorescence as PBS, and these were excluded from the data analysis. The comparison wells had higher mean fluorescence than the test wells, and so higher fluorescence was used as an indicator of accuracy.

Three variables had a P Value below 0.05: pre-wetting the tip (0.000), dispense height (0.008), and aspiration speed (0.022). Contrary to expectations, wells filled with a pre-wetted tip were less fluorescent. Faster aspiration and higher dispensing height were both associated with slightly higher fluorescence.

<img width="493" height="238" alt="image" src="https://github.com/user-attachments/assets/df023415-a62a-41ca-a5e1-c33237c4d5fc" />

*Figure 7. JMP full factorial prediction profiler showing how aspiration speed, dispense speed, dispense height, and pre-wetting the tip affects fluorescein dispension.*


There were several limitations of this experiment, which were learning points for us. The mixing speed was slower than that used in the final main code, the pipette tip aspirated fluorescein from deep inside the reservoir, and the tips pre-wetted with a larger volume than they transferred. As the pre-wetted tips spent longer within the deep reservoir, a follow-up experiment was devised to investigate this. As our main code evolved, our experiment variables adapted to match it. This means that the experiments do not map directly on to each other.

### 4. Pre-wetting tip (Code: Experiment 4 - pre-wet tip depth)
This explored how reservoir aspiration / pre-wetting depth and pre-wetting volume affected the fluorescence. The OT-2 pipetted 1uL into 4 replicates of six conditions, each containing 100uL of water, plus 4 wells of water-only control.
a.	Pre-wet with 5 ul, taking from near top of reservoir
b.	Pre-wet 1 ul, taking from near top of reservoir
c.	No pre-wet, taking from near top of reservoir
d.	Pre-wet 5 ul, taking from near bottom of reservoir
e.	Pre-wet 1 ul, taking from near bottom of reservoir
f.	No pre-wet, taking from near bottom of reservoir

No variables had a P Value below 0.05. Unlike in the previous experiment, pre-wetting the tip did not show an effect on fluorescence. As pre-wetting tips did not appear to improve pipetting accuracy, it was removed from the main code to increase speed.


