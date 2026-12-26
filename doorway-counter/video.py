"""Offline OpenCV adapter for a controlled, single-lane test scene."""
import argparse
import csv
from pathlib import Path
import cv2
from counter import Counter


def analyze(path):
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise ValueError(f"Cannot open {path}")
    gate = Counter()
    baseline = {"in": 0, "out": 0}
    observed = {"in": 0, "out": 0}
    events, last, background = [], None, None
    frame = 0
    try:
        while True:
            ok, image = cap.read()
            if not ok:
                break
            grey = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            if background is None:
                background = grey.copy()  # the first frame must show an empty lane
            diff = cv2.absdiff(grey, background)
            mask = cv2.threshold(diff, 18, 255, cv2.THRESH_BINARY)[1]
            mask = cv2.medianBlur(mask, 5)
            regions = cv2.connectedComponentsWithStats(mask, connectivity=8)[2][1:]
            boxes = [(x, w) for x, _, w, h, area in regions
                     if area > grey.size * 0.012 and h >= grey.shape[0] * 0.25]
            points = {}
            if len(boxes) == 1:
                x, width = boxes[0]
                pos = float(x + width / 2) / grey.shape[1]
                points["lane"] = pos
                if last is not None and (last < 0.5) != (pos < 0.5):
                    baseline["in" if pos >= 0.5 else "out"] += 1
                last = pos
            else:
                last = None
            for _, direction in gate.step(frame, points):
                observed[direction] += 1
                events.append((frame, direction))
            frame += 1
    finally:
        cap.release()
    if frame < 2:
        raise ValueError("Need an empty reference frame and at least one more frame")
    return frame, baseline, observed, events


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clip", type=Path)
    parser.add_argument("--events", type=Path, default=Path("events.csv"))
    args = parser.parse_args()
    frames, before, after, log = analyze(args.clip)
    if args.events.resolve() == args.clip.resolve():
        parser.error("Output must differ from input")
    with args.events.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["frame", "direction"])
        writer.writerows(log)
    print(f"{frames} frames | centre line {before} | confirmed {after}")
