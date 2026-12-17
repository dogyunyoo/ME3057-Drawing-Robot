# Drawing Robot Demo Guide

The robot draws the digits 0–9 on the whiteboard (about 2.5 min at the default 4 mm setting) and returns to its starting point.

## What you need
- The robot hanging on the whiteboard inside the blue tape frame, with both strings on the pulleys
- A laptop with **MATLAB R2025b**, the **MATLAB Support Package for Arduino Hardware**, and the **Arduino Engineering Kit Rev2** support package (it contains the Drawing Robot project files)
- The `matlab` folder from this repository
- A USB cable and a charged 18650 battery in the robot

## Setup (once per laptop)
1. In MATLAB, run `arduinosetup` and connect the board over **USB** (it uploads the libraries the kit needs). You only need to do this again if you change the connection type or libraries.
2. Add the Drawing Robot curriculum folder to the MATLAB path, for example:
   ```matlab
   addpath(genpath('C:\ProgramData\MATLAB\SupportPackages\R2025b\3P.instrset\aekrev2projectfiles.instrset\DrawingRobot'))
   ```
3. Set MATLAB's current folder to this repository's `matlab` folder.

## Every time you run the demo
1. **Battery ON.** The motors and servo run only on the battery. USB powers the board but nothing will move without the battery. The board charges the battery slowly while USB is plugged in.
2. **Robot at HOME.** The robot should hang at its HOME mark (where it stops after every run). The saved string lengths are L1 = 0.63 m and L2 = 0.65 m (pulley to spool).
3. **Erase the board** inside the tape frame and take the marker cap off.
4. In MATLAB, run:
   ```matlab
   runDemo
   ```
   - `Robot at HOME? ... Enter = use them` → press **Enter**
   - `Press Enter to start` → press **Enter**
5. The robot draws 0–9 and returns HOME. To change the speed/detail, edit `radius_mm` at the top of `runDemo.m`:

| `radius_mm` | Time | Result |
|---|---|---|
| 2 | ~3.7 min | Most detail |
| **4 (default)** | **~2.6 min** | **Same readability as 2 mm, 30% faster** |
| 8 | ~1.9 min | Digits start to look boxy |
| 16 | ~1.4 min | Digits fall apart (good to show the trade-off) |

## Stopping
- Press **Ctrl+C**, then type `stopRobot` in the Command Window to hold the motors.
- If a motor keeps spinning, **switch the battery off and unplug USB**.
- After a stop, the robot is no longer at HOME: move it back by hand (or measure L1 and L2 again and answer `n` when `runDemo` asks).

## Troubleshooting
| Problem | Cause and fix |
|---|---|
| MATLAB says "Done" but nothing moved | Battery off or empty. Switch it on / charge it. |
| A motor spins without stopping (strings unwind) | Motor wires reversed. Stop immediately (battery off). Run `wiringCheck`: both motors must report a **positive** count. Swap the red/black wires of the motor that fails. The left motor is on **M2**, the right motor on **M1**. |
| The marker does not touch, or pushes the robot off the board | Run `markerTest` and pick the shallowest servo value where the line is still dark. Press Enter to save. The servo is on **SERVO3**. |
| Drawing is stretched sideways | Horizontal correction is in `drawCorrection.m` (`xScale = 0.873`, measured with `drawSquareTest`). Leave it unless the robot is rebuilt. |
| "Cannot detect Arduino hardware" | Run `arduinosetup` again over USB. |
| Small dashes at the start of strokes | Known limitation: the servo drags the marker sideways when it lowers the pen. |

## Geometry used (if the robot is re-hung)
- Distance between the two pulleys (Base): **1.02 m** (`RobotGeometry.mat`)
- Drawing area: x 0.36–0.66 m, y 0.45–0.62 m from the left pulley (`WhiteboardLimits.mat`)
- If the pulleys or HOME position change, measure L1 and L2 again (answer `n` at the HOME prompt) and run `drawSquareTest` to check the size.

