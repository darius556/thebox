"""IoU tracker: gives each detection a stable ID from frame to frame."""

from dataclasses import dataclass
from itertools import count


@dataclass
class Detection:
    label: str
    score: float
    box: tuple  # x1, y1, x2, y2, normalised 0..1


@dataclass
class Track:
    id: int
    label: str
    box: tuple
    prev_center: tuple | None = None  # None = no movement known this frame
    missed: int = 0

    @property
    def center(self):
        x1, y1, x2, y2 = self.box
        return (x1 + x2) / 2, (y1 + y2) / 2


def iou(a, b):
    w = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    h = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = w * h
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


class Tracker:
    # shortcut: greedy IoU matching, loses IDs on fast motion or crowds; swap for ByteTrack if counts drift on real video.
    def __init__(self, min_iou=0.3, max_missed=10):
        self.min_iou, self.max_missed = min_iou, max_missed
        self.tracks = []
        self._ids = count(1)

    def update(self, detections):
        free = list(detections)
        for t in self.tracks:
            score, best = max(((iou(t.box, d.box), i) for i, d in enumerate(free) if d.label == t.label), default=(0, None))
            if best is not None and score >= self.min_iou:
                t.prev_center, t.box, t.missed = t.center, free.pop(best).box, 0
            else:
                t.prev_center, t.missed = None, t.missed + 1
        self.tracks = [t for t in self.tracks if t.missed <= self.max_missed]
        self.tracks += [Track(next(self._ids), d.label, d.box) for d in free]
        return [t for t in self.tracks if t.missed == 0]
