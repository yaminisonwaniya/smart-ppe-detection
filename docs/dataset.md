# Dataset

Source: Construction Site Safety (version 30, raw images), Roboflow Universe Projects, CC BY 4.0.
https://universe.roboflow.com/roboflow-universe-projects/construction-site-safety

Changes: kept Person, Hardhat (as helmet) and Safety Vest (as safety_vest); removed repeats across splits.

| Split | Images | person | helmet | safety_vest |
| --- | --- | --- | --- | --- |
| train | 495 | 784 | 370 | 313 |
| valid | 113 | 165 | 79 | 41 |
| test | 82 | 174 | 110 | 61 |

Known limits (from a sample of 18 validation images): some vests are unlabelled, a bicycle helmet
counts as helmet, many images are not worksites, and some have mirrored borders.
