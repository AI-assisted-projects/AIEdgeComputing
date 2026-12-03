"""Export the data behind the beginner course's interactive page (beginner/lab/).

The page runs the course's baseline network in the browser (plain JavaScript), so
it needs the network's weights and a set of test gestures. Things that need
training (pruning *with* retraining, distillation) cannot run live in a browser,
so this script runs those experiments once and stores only their results.

Usage:  uv run python tools/export_beginner_lab.py
Writes: beginner/lab/lab_data.js   (about 0.5 MB, loaded by beginner/lab/index.html)
Takes a few minutes on a laptop CPU (it trains about 40 small networks).
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from aiedge.config import GESTURES  # noqa: E402
from aiedge.data import limit_training_data, load_gesture_data  # noqa: E402
from aiedge.models import MLP, ConvNet, count_params  # noqa: E402
from aiedge.pruning import magnitude_masks  # noqa: E402
from aiedge.training import accuracy, apply_masks, predict_logits, set_seed, train  # noqa: E402

OUT = ROOT / "beginner" / "lab" / "lab_data.js"
PER_CLASS_IN_PAGE = 40          # test gestures shipped to the page: 40 x 5 = 200
SEEDS = (0, 1, 2)


def rounded(a, decimals):
    return np.round(np.asarray(a, dtype=np.float64), decimals).tolist()


def main() -> None:
    t0 = time.time()
    for name, nb in (("baseline.pt", "01"), ("teacher.pt", "04")):
        if not (ROOT / "models" / name).exists():
            sys.exit(f"models/{name} is missing: run notebooks/{nb}_*.ipynb first (it saves the model).")
    data = load_gesture_data()                       # same synthetic data as the notebooks
    baseline = MLP((64, 32))
    baseline.load_state_dict(torch.load(ROOT / "models" / "baseline.pt"))
    baseline.eval()
    teacher = ConvNet()
    teacher.load_state_dict(torch.load(ROOT / "models" / "teacher.pt"))
    teacher.eval()
    base_acc = accuracy(baseline, data.X_test, data.y_test)
    teacher_acc = accuracy(teacher, data.X_test, data.y_test)
    print(f"baseline {base_acc:.1%}, teacher {teacher_acc:.1%}")

    # --- A balanced subset of the test set for the page ----------------------
    y = data.y_test.numpy()
    idx = np.concatenate([np.flatnonzero(y == c)[:PER_CLASS_IN_PAGE] for c in range(len(GESTURES))])
    rng = np.random.default_rng(0)
    idx = rng.permutation(idx)
    X_page = data.X_test[idx]
    # Inputs are rounded to 2 decimals to keep the file small; check that this
    # does not change a single prediction of the baseline.
    X_round = torch.tensor(np.round(X_page.numpy(), 2), dtype=torch.float32)
    same = (predict_logits(baseline, X_round).argmax(1) == predict_logits(baseline, X_page).argmax(1)).all()
    assert bool(same), "rounding the inputs changed a prediction"
    page_acc = accuracy(baseline, X_round, data.y_test[idx])
    print(f"page subset: {len(idx)} gestures, baseline {page_acc:.1%}")

    # --- Pruning with retraining (the page itself shows pruning without it) ---
    # Measured on the page's 200 gestures, so the page can show both side by side.
    y_page = data.y_test[idx]
    sparsities = [0.5, 0.7, 0.8, 0.9, 0.95, 0.98]
    pruning = {"sparsity": sparsities, "no_retrain": [], "retrained": []}
    for s in sparsities:
        m = MLP((64, 32))
        m.load_state_dict(baseline.state_dict())
        masks = magnitude_masks(m, s)
        apply_masks(m, masks)
        pruning["no_retrain"].append(accuracy(m, X_round, y_page))
        train(m, data, epochs=40, lr=1e-3, masks=masks, augment=True, verbose=False)
        pruning["retrained"].append(accuracy(m, X_round, y_page))
        print(f"pruning {s:.0%}: {pruning['no_retrain'][-1]:.1%} -> retrained {pruning['retrained'][-1]:.1%}")

    # --- Distillation: a small student, with and without the teacher ----------
    student_hidden = (16, 8)
    amounts = [20, 40, 80, 560]                       # training examples per gesture
    distill = {"student_hidden": list(student_hidden),
               "student_params": count_params(MLP(student_hidden)),
               "teacher_params": count_params(teacher),
               "per_class": amounts, "no_teacher": [], "with_teacher": []}
    for n in amounts:
        part = data if n == 560 else limit_training_data(data, n)
        accs = {"no_teacher": [], "with_teacher": []}
        for s in SEEDS:
            set_seed(s)
            m = MLP(student_hidden)
            train(m, part, augment=True, seed=s, verbose=False)
            accs["no_teacher"].append(accuracy(m, data.X_test, data.y_test))
            set_seed(s)
            m = MLP(student_hidden)
            train(m, part, teacher=teacher, temperature=4.0, alpha=0.5, augment=True, seed=s, verbose=False)
            accs["with_teacher"].append(accuracy(m, data.X_test, data.y_test))
        for k in accs:
            distill[k].append(float(np.mean(accs[k])))
        print(f"distillation {n}/gesture: {distill['no_teacher'][-1]:.1%} -> {distill['with_teacher'][-1]:.1%}")

    # --- Write the JavaScript data file --------------------------------------
    with torch.no_grad():
        teacher_logits = teacher(X_page)
    layers = [{"W": rounded(l.weight.detach(), 5), "b": rounded(l.bias.detach(), 5)} for l in baseline.layers]
    payload = {
        "gestures": list(GESTURES),
        "channels": ["ax", "ay", "az", "gx", "gy", "gz"],
        # raw sensor value = normalized value * std + mean (per channel), for plots
        "channel_mean": rounded(data.channel_mean, 4), "channel_std": rounded(data.channel_std, 4),
        "baseline": {"sizes": baseline.sizes, "params": count_params(baseline),
                     "test_acc": base_acc, "page_acc": page_acc, "layers": layers},
        "teacher": {"params": count_params(teacher), "test_acc": teacher_acc},
        "test": {"X": rounded(X_round, 2), "y": data.y_test[idx].tolist(),
                 "teacher_logits": rounded(teacher_logits, 3)},
        "pruning": pruning,
        "distillation": distill,
        # Result of the full course pipeline (notebook 05, README): distill -> prune -> int8.
        "course_pipeline": {"bytes": 7_700, "acc": 0.96},
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("// Generated by tools/export_beginner_lab.py -- do not edit by hand.\n"
                   "window.LAB_DATA = " + json.dumps(payload, separators=(",", ":")) + ";\n",
                   encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size / 1e6:.2f} MB) in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
