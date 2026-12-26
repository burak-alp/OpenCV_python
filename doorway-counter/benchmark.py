"""Generate labeled video fixtures locally and evaluate both counters."""
import csv
from pathlib import Path
import tempfile

import cv2
import numpy as np
from video import analyze


# Track centers on a 320 px canvas. Each fixture begins with an empty frame.
APPROACH = list(range(45, 151, 5))
LEAVE = list(range(175, 276, 5))
PAUSE = [155, 164, 156, 165, 154, 161, 158, 165, 159, 168]
CASES = {
    "entry": (APPROACH + LEAVE, (1, 0)),
    "exit": ((APPROACH + LEAVE)[::-1], (0, 1)),
    "pause": (APPROACH + PAUSE + LEAVE, (1, 0)),
    "reversal": (APPROACH + [155, 171, 174, 165] + APPROACH[::-1], (0, 0)),
    "round_trip": (APPROACH + LEAVE + LEAVE[::-1] + APPROACH[::-1], (1, 1)),
    "empty": ([None] * 48, (0, 0)),
}
LEVELS = {"bright": (180, 54, 3), "dim": (18, 57, 5), "inverted": (36, 210, 4)}


def make_clip(path, positions, levels):
    bg, target, noise = levels
    rng = np.random.default_rng(149)
    out = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 15, (320, 180))
    if not out.isOpened():
        raise RuntimeError("OpenCV requires an MJPEG writer")
    try:
        for x in [None] + positions:
            fixture = np.full((180, 320), bg, dtype=np.float32)
            if x is not None:
                fixture[45:145, x - 15:x + 15] = target
            fixture += rng.normal(0, noise, fixture.shape)
            out.write(cv2.cvtColor(fixture.clip(0, 255).astype("uint8"), cv2.COLOR_GRAY2BGR))
    finally:
        out.release()


def run():
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for condition, levels in LEVELS.items():
            for name, (positions, expected) in CASES.items():
                clip = Path(tmp) / f"{condition}-{name}.avi"
                make_clip(clip, positions, levels)
                frames, base, result, _ = analyze(clip)
                if frames != len(positions) + 1:
                    raise RuntimeError(f"Incomplete decode of {clip.name}")
                rows.append([condition, name, frames, *expected, base["in"], base["out"],
                             result["in"], result["out"]])
    with open("benchmark.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["condition", "case", "frames", "expected_in", "expected_out",
                         "line_in", "line_out", "gate_in", "gate_out"])
        writer.writerows(rows)
    for label, column in [("Centre line", 5), ("Confirmed crossing", 7)]:
        exact = sum(r[3:5] == r[column:column + 2] for r in rows)
        error = sum(abs(r[3 + j] - r[column + j]) for r in rows for j in (0, 1))
        print(f"{label}: {exact}/{len(rows)} clips match both directions, total absolute error {error}")
    if any(r[3:5] != r[7:9] for r in rows):
        raise SystemExit("Regression in the synthetic gate tests")


if __name__ == "__main__":
    run()
