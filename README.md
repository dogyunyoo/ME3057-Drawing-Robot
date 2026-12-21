# How Fast Can a Robot Write? — AI-Scored Drawing Robot

**Test Engineering Project · ME 3057 Experimental Methods · Georgia Tech · Fall 2026**  
Team: Youssef Seif, Dogyun Yoo, Palmer Epps

An open-ended final project: we chose our own test question, then designed, ran and analyzed the experiment, and presented it as an educational video for prospective engineering students.

📺 **Video:** https://youtu.be/hiAPoKNiN9Q  
🕹️ **Interactive simulator:** https://dogyunyoo.github.io/ME3057-Drawing-Robot/simulator/  
🛠️ **Run the robot:** see [DEMO_GUIDE.md](DEMO_GUIDE.md)

![Thumbnail](docs/thumbnail.png)

## Question
A cable-driven drawing robot (Arduino Engineering Kit Rev2) can write numbers on a whiteboard, for example in a classroom with no projector. The robot draws each digit by connecting points along its outline. A **path-simplification radius** removes points closer together than the radius: fewer points means a faster drawing, but less detail.

**How much detail can the robot skip to draw faster before the digits stop being readable?**

## Method
| Variable | Details |
|---|---|
| **Changed** | Radius: 2, 4, 8, 16 mm |
| **Measured** | Drawing time (MATLAB timer), digits read correctly, AI score for the intended digit (0 to 1) |
| **Kept the same** | Digit height (about 3 cm), motor PID gains, marker, starting position, the same 10 digits (0–9) |
| **Repeats** | 3 boards per radius, 12 boards, order shuffled within each round (randomized blocks), plus 2 pilot boards |

1. MATLAB drew 0–9 on the whiteboard and logged the time (`matlab/runExperiment.m`).
2. Each board was photographed by hand; the four inner corners of the blue tape frame were used to straighten every photo (`python/auto_corners.py`).
3. A small CNN trained on MNIST (98.3% test accuracy) read each of the 120 digits (`python/score_photos.py`).

![Paths by radius](docs/preview_radius_1p05.png)

## Results
| Radius | Digits read correctly | 95% CI (Wilson) | Mean AI score | Mean time per board |
|---|---|---|---|---|
| 2 mm | 21/30 (70%) | 52–83% | 0.72 | 222 s |
| **4 mm** | **22/30 (73%)** | **56–86%** | **0.69** | **156 s (30% faster)** |
| 8 mm | 18/30 (60%) | 42–75% | 0.57 | 114 s |
| 16 mm | 4/30 (13%) | 5–30% | 0.16 | 87 s |

- **4 mm read as well as 2 mm and finished about 66 s (30%) sooner.** Times were very consistent (SD about 2 s).
- **Uncertainty:** with 30 digits per setting, the accuracy differences between 2, 4 and 8 mm are **not statistically significant** (Fisher's exact test: 2 vs 4 mm p = 1.0, 4 vs 8 mm p = 0.41). Only 16 mm is clearly worse (8 vs 16 mm p < 0.001). Time is the precise measurement: board-to-board SD is about 2 s, so the 66 s gap between 2 and 4 mm is far larger than the noise. So 4 mm is **the best trade-off among the settings we tested**, not a proven optimum: it is as readable as 2 mm within our uncertainty and clearly faster. Finding the true optimum would need more boards and settings between 4 and 8 mm.
- No board passed our strict rule (all 10 digits correct and mean AI score ≥ 0.9).
- At 2 and 4 mm, **every mistake was a 1, 6 or 9**. Cause: when the servo lowers the pen, the marker drags sideways and leaves a short dash at the start of each stroke. Inside a 6 or 9 the dash looks like a second loop, so the AI reads an 8. Every board has the same 20 strokes, so this affected all settings equally and the comparison is still fair.

![Score vs time](docs/Score_vs_time.png)

## Why large radii break the digits
The radius is applied by the curriculum's `reduceSegment`: walking along each stroke, a point is kept only if it is at least one radius away from the last kept point. The first and last point of every stroke are always kept, and the robot moves in a straight command between kept points. At 3 cm digit height this has two effects as the radius grows:

- **Curves become polygons.** A loop about 2 cm across keeps only about 4–5 points at 16 mm, so a 0, 6 or 9 becomes a rough polygon, and a curve that should touch another stroke in the middle (the stem of a 9, the crossing of a 4) cuts the corner and misses it. This is where the visible gaps come from.
- **Long moves are less straight.** Each move is two independent motor position loops (one per string). When the two motors do not finish at the same time, the pen path between points bends. Short moves hide this; long moves at large radii show it.

There is no smoothing step in the current code. Better options would be a shape-error simplification (Ramer–Douglas–Peucker: drop a point only if the path stays within a set distance of the original line) and a spline through the kept points with continuous motion. Because the robot currently stops at every kept point, this could also make it faster.

## Engineering fixes along the way
| Problem | What we found | Fix |
|---|---|---|
| A motor ran away and unwound its string | The red/black wires of a motor were reversed, so a positive command made its encoder count down and the position control pushed the wrong way | `wiringCheck.m`: both motors must count **positive** for a positive command; swapped the wires, then confirmed with `pidCheck.m` |
| MATLAB said "Done" but nothing moved; the servo only twitched | The motors and servo run only on the 18650 battery; USB powers the board alone | Battery check added to the demo guide (USB also charges the battery slowly) |
| The robot bounced off the board each time the pen went down | The servo snapped to full depth: the marker hit the board fast (large impulse) and then kept pushing the hanging robot away | `servoRamp.m` lowers the pen in 15 small steps over 0.6 s (pen-up stays fast), and `markerTest.m` set the shallowest depth that still draws a dark line |
| Drawings came out about 14% too wide | An 8 cm square drew about 9 cm wide but 8 cm tall over 3 runs (mean width gain 1.145). Likely the body tilting as it moves sideways (the curriculum model treats the robot as a point) | Fixed width correction `xScale = 0.873` in `drawCorrection.m`, measured once from the mean and not re-tuned after each run |
| Hand-held photos were all at different angles | No tripod in the lab | Every photo is straightened using the four tape corners (`auto_corners.py`) |
| Grey ghosting from erasing was read as ink | The adaptive threshold picked up erased marker residue | Ink must also be truly dark (below 60% of the board's median brightness) in `common.py` |

## Safety
| Hazard | How we controlled it |
|---|---|
| 18650 lithium battery (short circuit, overheating) | Battery stays in the kit's holder; switched off whenever the robot is not drawing; never left charging unattended |
| Motor runaway (a motor spins and unwinds its string) | Happened once from reversed wires. `wiringCheck.m` is run after any wiring change; the battery switch is the emergency stop |
| Robot falling from the whiteboard | Strings checked on the pulleys before each run; area below the board kept clear |
| Fingers, hair or sleeves caught in the spools | Hands kept away from the spools and pulleys while the battery is on; the robot is moved by hand only with the battery off |

## Limitations
- 3 boards per setting and one digit size (3 cm). The useful quantity is likely the radius relative to digit size (4 mm ≈ 13% of the digit height).
- The AI score is a proxy for human readability; it was not compared with human readers.
- Photos were taken by hand and straightened in software.
- The robot draws the 20 strokes in the order the curriculum's image-tracing function finds them (left to right by column), not digit by digit. Several digits are split into 2–4 pieces, and the middle bar of the 8 is drawn last. Each extra piece adds a pen-down (and a servo dash) plus pen-up travel. The simulator shows an idealized version: digits in order, with straight moves.

## Next steps
Fix the servo pen-down drag, replace the distance-based simplification with shape-error simplification plus spline smoothing, reorder the strokes digit by digit (nearest-first) and join small pieces to cut travel time and pen-downs, test 6 mm, and compare the AI with human readers.

## Repository
```
matlab/     Robot control, calibration and experiment scripts (MATLAB)
  runDemo.m          Demo: asks for a radius, draws 0–9  ← start here
  drawSquareTest.m   Draws an 8 cm square (size check)
  runExperiment.m    The 12-board experiment with logging
  drawDigitsTrial.m  Draws the digits at a given radius and times them
  trial_log.csv      Raw times for every board
python/     AI scoring (PyTorch, OpenCV)
  model/             Trained MNIST CNN used for all scores (kept fixed)
  data/photos/       The 12 board photos + tape-corner files
  results/           Per-digit scores and annotated images
simulator/  Interactive web simulator (live link above, or open index.html)
docs/       Figures
DEMO_GUIDE.md   Step-by-step guide to run the robot
```

## Running it
**Robot (MATLAB R2025b):** needs the MATLAB Support Package for Arduino Hardware and the Arduino Engineering Kit Rev2 **Drawing Robot** project files on the MATLAB path. The curriculum functions (`xyToRadians`, `moveToRadians`, `transformPixelsToMeters`, `reduceSegment`, `imageToPixelSegments`) come from that kit and are not included here. See [DEMO_GUIDE.md](DEMO_GUIDE.md).

**Scoring (Python 3.10+):**
```bash
cd python
pip install -r requirements.txt
python score_photos.py          # uses data/photos and data/photos/corners
python analyze.py               # tables and plots in results/
```
To retrain the model: `python train_mnist.py` (results will differ slightly from the fixed model).

## Credits
- **Dogyun Yoo:** robot assembly and hardware setup, robot control code and calibration, AI scoring pipeline, experiment runs, video editing
- **Youssef Seif:** data analysis and result plots, slides, script, interactive simulator
- **Palmer Epps:** early robot testing, reference test code, help with final hardware setup
- **All three:** recorded the video narration
- **AI assistance:** We used Claude to help write the MATLAB robot code and the Python scoring code, and ChatGPT to organize the data and prepare the slides, narration and simulator.

**References and tools:** Arduino Engineering Kit Rev2 Drawing Robot project (MathWorks/Arduino); MATLAB; MNIST (LeCun, Cortes and Burges); PyTorch; OpenCV.
