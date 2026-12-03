# AI on the Edge: a 4-hour interactive course

A short, interactive version of the course in `notebooks/` that explains every idea
from scratch. It covers the same three techniques (quantization, pruning
and knowledge distillation) using the same gesture network and the same Arduino
board, but with analogies, sliders and a live demo instead of six notebooks.

| Material | What it is | Who uses it |
|---|---|---|
| `slides/AI_on_the_Edge_beginner.pptx` | 54 slides on the VIVES template, in 7 chapters. The speaker notes contain the timing, the talking points and the answers to the questions | instructor |
| `lab/index.html` | **Edge AI Lab**: an interactive page with six stations. It runs the real gesture network in the browser. Open it by double-clicking the file; it works offline except for the font | everyone |
| `hands_on.ipynb` | Optional notebook: the same experiments in about 40 lines of Python. Participants only run cells and change numbers | participants who can read some code |

## Timetable (4 hours)

| Time | Part | Slides | Hands-on |
|---|---|---|---|
| 0:00 | Welcome, edge AI, **live demo** | 1–8 | try the board |
| 0:25 | How a machine learns: neurons, loss, gradient descent, backpropagation | 9–21 | lab station 1 (5 min) |
| 1:10 | Why shrink? The challenge | 22–24 | |
| 1:20 | *Break* | | |
| 1:30 | Quantization | 25–32 | lab station 3, notebook part 2 (10 min) |
| 2:05 | Pruning | 33–39 | lab station 4, notebook part 3 (10 min) |
| 2:40 | *Break* | | |
| 2:50 | Knowledge distillation | 40–46 | lab station 5, notebook part 4 (10 min) |
| 3:25 | Putting it together, challenge, **demo** | 47–51 | lab station 6, notebook part 5 (15 min) |
| 3:50 | Cheat sheet, quiz, next steps | 52–54 | |

Lab station 2 (the network) goes with slide 14 and needs no separate time.

## Preparing the session

1. **Lab page:** hand out the `lab/` folder (both files: `index.html` and `lab_data.js`),
   or share it as a link. Check that it opens in the browsers participants use.
2. **Notebook (optional):** participants need the repository and `uv sync` (see the main
   README). The notebook runs in under 30 seconds. If `models/baseline.pt` or
   `models/teacher.pt` is missing, it trains them first (about 20 seconds and 1 minute).
3. **Demo board:** one Arduino Nano 33 BLE Sense, flashed with
   `arduino/gesture_classifier` (Arduino IDE 2, *Arduino Mbed OS Nano Boards*, and the
   IMU library for your board revision; see `notebooks/00_start_here.ipynb`). Open the
   Serial Monitor. The model in the repository is the compressed one (about 7.7 KB):
   it is used both in the opening demo and in the final demo. If you record your own
   gestures, deploy that model with notebook 05 before the session.
4. **Projector:** the slides use Poppins (the VIVES font). Install it on the presenting
   computer, or PowerPoint will substitute a different font.

## Where the numbers come from

* Lab page and slides: the baseline network from notebook 01 (`models/baseline.pt`,
  96.2% on the 600 test gestures) and the teacher from notebook 04 (`models/teacher.pt`).
* Pruning with retraining and distillation can't run in a browser. They are computed
  once by `tools/export_beginner_lab.py` and stored in `lab/lab_data.js`.
* The quantization results on the slides come from a run of `hands_on.ipynb`.
* The final result (7.7 KB, about 96%) is the reference pipeline of the full course
  (notebook 05).

The synthetic data and seeded training make the numbers repeatable. Retrained models
can differ by about a point from run to run.

## Rebuilding

```bash
uv run python tools/export_beginner_lab.py                    # lab/lab_data.js (about 1.5 minutes)
uv run --with python-pptx python beginner/slides/build_deck.py # the .pptx
uv run python tools/run_notebook.py beginner/hands_on.ipynb    # check the notebook
```

`slides/lib.py` and `slides/vives-red-smile-template.pptx` come from the VIVES deck
skill. The pictures in `slides/img/` are screenshots of the lab page. Retake them after
changing the page.
