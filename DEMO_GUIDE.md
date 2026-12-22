# Drawing Robot Demo Guide

The robot draws the digits 0–9 on the whiteboard (about 2.5 min at the default 4 mm setting) and returns to its starting point.

## What you need
- The robot hanging on the whiteboard inside the blue tape frame, with both strings on the pulleys
- A laptop with **MATLAB R2025b**, the **MATLAB Support Package for Arduino Hardware**, and the **Arduino Engineering Kit Rev2** support package (it contains the Drawing Robot project files)
- The `matlab` folder from this repository
- A USB cable and a charged 18650 battery in the robot

## Safety (read first)
- **The battery switch is the emergency stop.** If anything moves unexpectedly, switch the battery off.
- Keep **fingers, hair and sleeves away from the spools and pulleys** while the battery is on. Move the robot by hand only with the battery off.
- The robot uses an **18650 lithium battery**: keep it in its holder, switch it off after the demo, and do not leave it charging unattended. If it is hot, swollen or damaged, do not use it.
- Check that **both strings sit on their pulleys** before each run and keep the area below the board clear, in case the robot falls.
- After touching any motor wires, run `wiringCheck` before drawing (reversed wires make a motor run away).

## Setup (once per laptop)
1. **Install the add-ons** (MATLAB → Home → Add-Ons → Get Add-Ons):
   - **MATLAB Support Package for Arduino Hardware**
   - **Arduino Engineering Kit Rev2** support package (contains the Drawing Robot project files)
2. **Program the board:** plug in USB, switch the battery on, and type `arduinosetup` in MATLAB.
   - Connection type: **USB**
   - Board: **Nano33IoT**, Port: the COM port that appears (ours was COM4)
   - In *Select libraries to be included in the server*, make sure **MotorCarrier** is checked (the motors, encoders and servo all go through it). Leave the default libraries checked too.
   - Click **Program** and wait for it to finish, then test the connection.
   You only need to do this again if you change the connection type or the libraries. If MATLAB later says "Cannot detect Arduino hardware", run `arduinosetup` again.
3. **Zip package: skip this step.** The few curriculum functions the code needs are already in its `matlab` folder (listed in `CURRICULUM_FILES.txt`). **GitHub version only:** add the Drawing Robot curriculum folder to the MATLAB path, for example:
   ```matlab
   p = 'C:\ProgramData\MATLAB\SupportPackages\R2025b\3P.instrset\';
   addpath(genpath([p 'aekrev2projectfiles.instrset\DrawingRobot']))
   ```
4. Set MATLAB's current folder to the `matlab` folder.

## Before the first run: check the geometry (important)
The code computes every move from three measured lengths. If they do not match the real setup, the digits come out distorted, or the robot pulls the strings too far.

| Length | Saved value | How to measure | Where it is stored |
|---|---|---|---|
| **Base** | **1.02 m** | Straight-line distance between the two pulleys (center to center) | `RobotGeometry.mat` |
| **L1** | **0.63 m** | Left string length, from the left pulley to the robot's spool, with the robot at HOME | `HomeLengths.mat` |
| **L2** | **0.65 m** | Right string length, from the right pulley to the robot's spool, with the robot at HOME | `HomeLengths.mat` |

1. Measure all three with a tape measure (in **meters**).
2. If L1 or L2 differ by more than about 1 cm: run `runDemo`, answer **n** at the HOME question, and type the new values. They are saved for next time.
3. If Base differs: in the MATLAB Command Window type
   ```matlab
   Base = 1.02;             % your measured value in meters
   save RobotGeometry.mat Base
   xLim = Base/2 + [-0.15 0.15]; yLim = [0.45 0.62];
   save WhiteboardLimits.mat xLim yLim
   ```
   (the second part keeps the drawing area centered between the pulleys).
4. Run `drawSquareTest` once. It should draw a square about 8 cm × 8 cm. If it does, the geometry is right.

## Every time you run the demo
1. **Battery ON.** The motors and servo run only on the battery. USB powers the board but nothing will move without the battery. The board charges the battery slowly while USB is plugged in.
2. **Robot at HOME.** The robot should hang at its HOME mark (where it stops after every run), so the strings match the saved L1 and L2 (see above). If someone moved the robot by hand, measure L1 and L2 again.
3. **Erase the board** inside the tape frame and take the marker cap off.
4. In MATLAB, run:
   ```matlab
   runDemo
   ```
   - `Robot at HOME? ... Enter = use them` → press **Enter**
   - `Radius in mm [Enter = 4, q = quit]` → type **2, 4, 8 or 16** (or just Enter for 4)
   - `Press Enter to start` → press **Enter**
5. The robot draws 0–9 and returns HOME. Erase the board, then pick another radius to compare, or type **q** to finish. No need to reconnect between drawings.

| Radius | Time | Result |
|---|---|---|
| 2 mm | ~3.7 min | Most detail |
| **4 mm (default)** | **~2.6 min** | **Same readability as 2 mm, 30% faster** |
| 8 mm | ~1.9 min | Digits start to look boxy |
| 16 mm | ~1.4 min | Digits fall apart (good to show the trade-off) |

A good classroom sequence: draw 16 mm first (fast but unreadable), then 4 mm (fast and readable).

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

## Other scripts in the `matlab` folder
| Script | What it does | When to use it |
|---|---|---|
| `runDemo.m` | Draws 0–9 at the radius you choose, repeatable | **The demo** |
| `drawSquareTest.m` | Draws an 8 cm square and returns HOME (about 1 min) | Quick check that size and shape are right |
| `markerTest.m` | Moves only the servo; type values to find where the marker touches, Enter saves | If the marker misses the board or presses too hard |
| `servoRamp.m` | Lowers the marker in 15 small steps (0.6 s) instead of one jump | Used automatically when drawing, so the robot is not pushed off the board |
| `wiringCheck.m` | Spins each motor briefly and checks the encoder sign | After touching any motor wires |
| `pidCheck.m` | Moves each motor to a target and back | If the motion looks unstable |
| `stopRobot.m` | Holds both motors where they are | After Ctrl+C |
| `previewDigits.m` | Plots the simplified paths for each radius (no robot needed) | To show what the radius does |
| `runExperiment.m` | The recorded 12-board experiment with logging | **Not needed for the demo.** It writes to `trial_log.csv`, which holds our results |

## Scoring a board with the AI (optional)
The Python code reads a photo of the board and scores each digit (`python` folder, Python 3.10+). Run the commands below from inside the `python` folder.

1. `pip install -r requirements.txt` (once)
2. Take a photo of the board from the front with all four tape corners visible, and save it in `python/data/photos/` with a name like `R04_T4.jpg` (R + radius + _T + any number).
3. Find the tape corners: `python auto_corners.py data/photos --width_mm 273 --height_mm 193.5` (inner tape frame size in mm). If a photo fails, click its corners with `python calibrate_camera.py data/photos --width_mm 273 --height_mm 193.5`.
4. Score: `python score_photos.py`. Each board gets an image in `results/debug/` with a green (correct) or red (wrong) box around every digit and the AI's confidence, plus the 28×28 images the AI actually saw. The numbers are in `results/results_digits.csv`.
