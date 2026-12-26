"""Count complete doorway crossings from anonymous, per-clip tracks."""
from dataclasses import dataclass
from math import isfinite


@dataclass
class Track:
    last_frame: int
    side: int = 0
    candidate: int = 0
    streak: int = 0


class Counter:
    """x is normalized from 0 (outside) to 1 (inside). No images are kept."""

    def __init__(self, low=0.40, high=0.60, confirm=3, max_missing=4):
        if not 0 < low < high < 1:
            raise ValueError("Set 0 < low < high < 1")
        if type(confirm) is not int or confirm < 1:
            raise ValueError("confirm must be a positive frame count")
        if type(max_missing) is not int or max_missing < 0:
            raise ValueError("max_missing must be a non-negative frame count")
        self.low, self.high = low, high
        self.confirm, self.max_missing = confirm, max_missing
        self.tracks = {}
        self.frame = -1

    def step(self, frame, positions):
        """Process one frame, including empty frames. Return (track, event) pairs."""
        if type(frame) is not int or frame <= self.frame:
            raise ValueError("Use increasing, non-negative frame numbers")
        if any(not isfinite(x) or not 0 <= x <= 1 for x in positions.values()):
            raise ValueError("Expected finite, normalized coordinates")
        self.frame = frame
        self.tracks = {k: t for k, t in self.tracks.items()
                       if frame - t.last_frame <= self.max_missing + 1}
        events = []
        for key, x in positions.items():
            t = self.tracks.setdefault(key, Track(frame))
            side = -1 if x <= self.low else 1 if x >= self.high else 0
            if side != t.candidate or frame != t.last_frame + 1:
                t.streak = 0
            t.last_frame = frame
            t.candidate = side
            t.streak = t.streak + 1 if side else 0
            if t.streak >= self.confirm and side != t.side:
                if t.side:
                    events.append((key, "in" if side > 0 else "out"))
                t.side = side
        return events
