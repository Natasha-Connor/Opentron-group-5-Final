#  Genetic manipulation of cells in high-throughput  
Introduction of genetic material by transfection for in-vitro cell manipulation
# Authors
- **Hyejeong Kang** 
- **Sonam** 
- **Natasha Connor**
# Table of contents
# Overview
This project adapts a siRNA transfection workflow for automated use in a 96-well plate on the Opentrons OT-2. The volumes are scaled down tenfold while keeping the concentration. Each well contains 100 µL of culture medium and receives 20 µL of siRNA-Lipofectamine complex mixture.

The 10 µM siRNA solution and Lipofectamine were diluted separately in Opti-MEM at a volume ratio of 1:50. The two solutions were combined in equal volumes and incubated for 20 min at room temperature. 20 µL of the siRNA-Lipofectamine solution was added to each well containing 100 µL of culture medium for transfection.

# Introducing user-controlled variables
Dr Weinert described the conditions that may vary between experiments and we adapted the protocol code to cover these possibilities. Through the Opentron user interface, the user can choose the number of siRNA conditions, types of controls, number of replicates, and whether or not to replace the cell growth medium. 

# Optimisation Workflow
### 1. Dispense Height and Tip Reuse (Code B)

Dr Maria Weinert observed that when the same tip is used to dispense repeatedly from a shared source, the siRNA-Lipofectamine mixture can coat the outside of the tip. By around the 4th dispense, liquid can spread up the tip and change how the drop forms, making delivery inconsistent. During manual pipetting, she can see when a drop does not release cleanly, so she touches the tip to the culture medium and then discards it. 

We compared 2 dispense heights, 4.5 mm and 5.5 mm. Dispensing from above the medium can lead to inconsistent delivery, especially when the same tip is reused. At both selected heights, the hanging drop could merge directly with the receiving liquid before detaching, while the pipette tip stayed above the surface. This also reduced the risk of medium carryback. This tested if delivery remained consistent across 4 consecutive dispenses at each height with fresh and reused tips.

All heights are measured from the well floor.
- **5.5 mm** - The 20 µL dispense formed approximately two larger drops.
- **4.5 mm** - The first small drop detached before reaching the liquid. Later drops merged with the surface as the liquid level rose. Lowering the tip further risked submerging it.
- **3.0 mm (tip-contact control)** - The tip contacted the receiving liquid.

At each height, the OT-2 dispensed fluorescein into 4 consecutive wells containing buffer to model transfection into wells containing cell culture medium. A fresh tip for each dispense was compared with one tip reused across all 4 wells. Fluorescence was measured in each receiving well to determine if the 4th dispense delivered less dye or was more variable when the tip was reused, and which height gave more consistent delivery. The aim was to identify when tip reuse gave consistent delivery or if fresh tips were better.

### 2. Dispensing at 5mm after pre-wetting 20ul (Code B)
This tested if liquid from the receiving wells was carried back into the source well when the same tip was reused to dispense the same siRNA–Lipofectamine mixture into multiple wells. At 4.5 and 5.5 mm, the hanging drop could merge with the receiving liquid while the tip stayed above the surface. This allowed us to test if contact between the drop and the liquid could lead to carryback to the source wells. The 3.0 mm positive control modelled direct contact between the tip and the culture medium before the tip returned to aspirate more siRNA-Lipofectamine mixture. Even small volumes of culture medium carried back over repeated transfers could accumulate in the source well, potentially diluting the siRNA-Lipofectamine mixture and reducing the amount of siRNA delivered to later wells.

The OT-2 dispensed 20 µL of clear buffer from one source well into 4 separate wells containing 100 µL of fluorescein each. Fluorescence was measured in the initially clear source wells after the 4 transfers. A4 and B4 had only buffers, which served as blanks.

### 3. Improving small pipetting precision
To improve pipetting precision, we tested how four variables affected 1µL accuracy. We pipetted 1µL fluorescein dye using all combinations of variables four times, using 64 wells that were pre-filled with 49µL of PBS.

We created eight large, unmeasured comparison comprising 4µL fluorescein and 196µL PBS . We created two 50µL subsets of each, resulting in 16 50µL wells - 'comparison wells'. We expected these comparison wells, with minimum pipetted volume being four times that of the test wells, to have a more reliable 1:49 fluorescein/PBS ratio. The two subsets of each large well are technical replicates, but they also help account for the possibility of unevenly-distributed fluorescein within the large wells.

Variables:
  - **Aspiration speed:** 0.1, 0.5 (ratio of p20 pipette standard speed)
  - **Dispensing speed:** 0.1, 0.5 (ratio of p20 pipette standard speed)
  - **Dispensing height:** 1mm, 2mm (distance from well bottom)
  - **Pre-wetting pipette:** Yes, No (aspirating and dispensing 5µL fluorescein / siRNA once before aspirating 1µL)

Unlike the comparison wells, the test well dispensing did not include blow-out. This was to both avoid splashes and measure the accuracy of the the variables more closely, as blow-outs may blunt the effect of liquid remaining inside the pipette enough to make it not visible within the small data sample.

The two subsets of one large mixing well were anomalous, showing the same fluorescence as PBS, and these were excluded from the data analysis. The comparison wells had higher mean fluorescence than the test wells.

Three variables had a P Value below 0.05: pre-wetting the tip (0.000), dispense height (0.008), and aspiration speed (0.022). Contrary to our expectations, wells filled with a pre-wetted tip were less fluorescent. Faster aspiration and higher dispensing height were both associated with slightly higher fluorescence.

There were several limitations of this experiment. The mixing speed was slow, and the pipette tip aspirated fluorescein from deep inside the reservoir. We expect the effects of these to be evenly distributed across the test wells, and thereby unlikely to influence the variable patterns. 
    
## Adapting and Customising the Framework

