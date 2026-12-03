# Plan: AIEdgeComputing

## Goal
Keep the existing hands-on edge-AI course (gesture recognition on an Arduino Nano 33 BLE
Sense: quantization, pruning, distillation, deployment) working as it is, and make its
notebooks self-contained and readable for students with little or no AI/ML background
(💡 accepted suggestion S7). Nothing else is in scope.

"Done" means:
- Each notebook's important code is inline, short and plain PyTorch/NumPy, with text cells that
  explain loops, quirks and jargon.
- Code is never duplicated across notebooks.
- The few remaining `aiedge` imports are last-resort helpers, each with a clear inline comment.
- Results match the pre-refactor notebooks, and the tests pass.

## Constraints
- Python >=3.10, `uv`, PyTorch (CPU), NumPy, Matplotlib, Jupyter. No new dependencies.
- Owner rule (S7): inline first, no duplication, external packages only as a last resort and
  documented very clearly with inline comments.
- Keep the course goal and numbers valid: <=10 KB model, within about 1 point of the float32
  baseline. Results on synthetic data vary by about ±1 point between seeds.
- Each notebook must still run on its own, top to bottom in a fresh kernel, on a laptop CPU.
- The Arduino sketches and `edge_nn.h` keep their behaviour. The C++ output must still match
  the Python integer reference bit for bit.
- Do not hand-edit notebook JSON. Edit with nbformat or a script and keep the notebooks valid.

## Out of scope
- New notebooks, exercises, techniques, boards or datasets. (Exception: M3, requested by the
  owner, adds the quantization and pruning subtopics of the original slide decks; see D4.
  Exception: M4, requested by the owner, adds a separate 4-hour beginner course in `beginner/`; see D7.)
- Changes to the Arduino sketches' behaviour.
- CI setup and other new tooling.
- Rewriting the course content beyond what S7 needs.

## Ask the owner about
- Removing or renaming a notebook, or changing the course goal or its numbers.
- Anything that needs hardware, paid services or network access.
Everything else: use judgment and log it in DECISIONS.md.

## Allowed external access
None, except installing the dependencies already in `pyproject.toml` with `uv sync`.
The board is not available to autonomous sessions. Board-only cells are verified by reading
them and by the host-side check.

## Milestones

### M1 — Baseline and safety net
- Deliverable: a reproducible record of today's behaviour so the refactor can be compared against it:
  - `tools/run_notebook.py` executes any notebook headless in a fresh kernel (nbclient or
    `jupyter nbconvert`) and fails on any error.
  - `tools/baseline.md` lists, per notebook, the key printed numbers (accuracies, sizes, sparsity)
    and the runtime.
  - The notebooks and solutions are not changed.
- Acceptance criteria:
  - Every notebook runs without errors. Board-only cells are skipped or guarded, and the runner documents how.
  - The existing tests pass.
  - The baseline file records numbers from a fixed seed.
- Verification: `uv run python tools/run_notebook.py notebooks/<each notebook>`, then `uv run --group dev pytest`.

### M2 — Self-contained beginner notebooks (💡 accepted suggestion S7)
- Deliverable: the S7 refactor (see the tasks in PROGRESS.md).
- Acceptance criteria:
  - Every `aiedge` function a notebook used is inline or documented as a last-resort external.
  - Shared code lives in exactly one place. No code is duplicated across notebooks.
  - Every text cell is beginner-readable and jargon is defined on first use.
  - Board serial code and the C header export stay external, each with an inline comment block
    (purpose, inputs, outputs, why not inline).
  - Results match the M1 baseline within seed noise (about ±1 point).
  - `aiedge` is trimmed to the documented helpers plus what the tests need.
  - `README.md` and `pyproject.toml` match the new layout.
- Verification:
  - Each notebook runs top to bottom through the M1 runner in a fresh kernel.
  - `grep` for `aiedge` imports in the notebooks shows only the documented helpers.
  - A duplicate-code check by eye and by grep over the notebook code cells.
  - `uv run --group dev pytest` passes.

### M3 — Slide-deck coverage of the optimization topics (owner request, D4)
- Deliverable: every quantization and pruning subtopic of the original slide decks (`slides/3.`,
  `slides/4.`) is covered in notebooks 02 and 03, as text or as a short inline experiment.
  Knowledge distillation needed nothing (the slides only name it).
  - 02, new section 7: overview table of variants, dynamic-range quantization, float16, 16x8,
    partial / mixed-precision quantization (+ partial QAT), integer inputs/outputs and strict conversion.
  - 03: gradual pruning with a polynomial-decay schedule, layer sensitivity and selective pruning,
    zip compression, measured dense vs sparse speed, edge pruning + int8 PTQ.
- Acceptance criteria:
  - Existing cells and their numbers are unchanged; new cells come after the code they build on.
  - No new dependencies; no code duplicated across notebooks (03 imports `QuantMLP` via the shared helper).
  - Every claim in the new text matches the printed results.
- Verification: `uv run python tools/run_notebook.py` on 02 and 03, then `uv run --group dev pytest`.

### M4 — 4-hour beginner course (owner request, D7)
- Deliverable: `beginner/`, an interactive 4-hour course on quantization, pruning and distillation
  for people with no AI background, reusing the gesture network and the board.
  - `beginner/lab/`: an interactive page (plain HTML/JS, works offline) that runs the baseline
    network in the browser, with precomputed results from `tools/export_beginner_lab.py`.
  - `beginner/hands_on.ipynb`: an optional, run-only notebook for participants who can read some code.
  - `beginner/slides/`: a matching deck on the VIVES template, with a timetable and speaker notes.
  - `beginner/README.md`: the instructor guide (timetable, preparation, the Arduino demo).
- Acceptance criteria:
  - The existing course, the Arduino sketches and `aiedge` are unchanged; no new project dependencies
    (python-pptx is used only to build the deck, via `uv run --with`).
  - Every number on the page and in the slides comes from the course's models or the export script.
  - The lab page works at 400 px and on a laptop, without errors; the notebook runs top to bottom.
- Verification: `uv run python tools/run_notebook.py beginner/hands_on.ipynb`, the page in a
  headless browser, the deck through the pptx validator and a render, then `uv run --group dev pytest`.

## Delegation notes
- Qwen may draft the explanatory text cells and the baseline summary table. Always review the output.
- Qwen must not decide what is inlined or shared, and must not edit the notebooks directly.
  The audit and the numerical comparisons are done by Claude.
