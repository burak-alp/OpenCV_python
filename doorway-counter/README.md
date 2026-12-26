# Counting complete doorway crossings

A target walks into a doorway, hesitates and moves on. A centre-line counter sees **five entries and four exits**. The same track contains just **one entry**.

![Position trace and results of a synthetic doorway test](results.svg)

[Counting logic](counter.py) · [OpenCV adapter](video.py) · [Per-clip results](benchmark.csv) · [Unit tests](test_counter.py)

## Reproduce the experiment

Run these commands inside this directory with Python 3.11 or later. Use a fresh virtual environment for the video dependencies. The counter and its unit tests use only the standard library.

```bash
python -m unittest -v
python -m pip install -r requirements.txt
python benchmark.py
```

The benchmark writes and decodes 18 temporary MJPEG clips, compares the two rules on the same observations, writes `benchmark.csv` and removes the clips. An incorrect count in the two-threshold version returns a failure exit code.

| Six patterns, three synthetic contrast settings | Centre line | Two thresholds |
| --- | ---: | ---: |
| Clips with both counts correct | 12 / 18 | 18 / 18 |
| Sum of absolute entry and exit errors | 30 | 0 |
| Pause example, entries / exits | 5 / 4 | 1 / 0 |
| Reversal example, entries / exits | 1 / 1 | 0 / 0 |

## How the state changes

A track must first spend three consecutive frames on one side of the gate. Its original side stays latched while it moves through the middle band. After three frames beyond the opposite threshold, the counter emits one event and flips the stored side. A long gap discards the old track. IDs need only be consistent within a clip.

```python
from counter import Counter

gate = Counter(low=0.40, high=0.60, confirm=3)
for frame, x in enumerate([.2, .2, .2, .49, .51, .48, .7, .7, .7]):
    for track, direction in gate.step(frame, {"temporary-id": x}):
        print(frame, direction)  # 8 in
```

## Evaluate a local clip

```bash
python video.py lane.avi --events events.csv
```

The example adapter expects a static view with an empty first frame and one distinct moving foreground region at a time. Motion from left to right is an entry. The adapter writes only the frame number and direction. Two people who swap places or overlap can defeat foreground segmentation. A production input should supply short-lived track IDs from a detector and tracker to `Counter.step`.

The benchmark uses moving rectangular targets, including an empty scene, a pause, a reversal and a return trip. Bright, dim and inverted contrast fixtures isolate logic errors. Measuring real daylight, night and infrared performance requires separate labeled clips and an agreed error budget.
