"""Rules from the YAML config turn tracks into events. A new use case is a new config, not new code."""

from datetime import time


def side(p, a, b):
    """Sign tells which side of line a->b the point p is on."""
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def crossing(p1, p2, a, b):
    """+1 / -1 for the direction p1->p2 crossed segment a-b, 0 if it did not."""
    before, after = side(p1, a, b) > 0, side(p2, a, b) > 0  # on the line counts as negative, so 0.48 -> 0.50 -> 0.52 counts once
    if before == after or side(a, p1, p2) * side(b, p1, p2) > 0:  # second test: crossed the extension, not the segment
        return 0
    return 1 if after else -1


def inside(p, poly):
    x, y, hit = p[0], p[1], False
    for (x1, y1), (x2, y2) in zip(poly, poly[-1:] + poly[:-1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def in_window(t, start, end):
    """True if t is inside start-end; handles windows over midnight like 22:00-06:00."""
    return start <= t <= end if start <= end else t >= start or t <= end


class Line:
    """Counts crossings: value +1 for one direction, -1 for the other (which is "in" gets checked on the real camera)."""

    def __init__(self, name, start, end, labels=("person",)):
        self.name, self.a, self.b, self.labels = name, tuple(start), tuple(end), set(labels)

    def process(self, tracks, now):
        events = []
        for t in tracks:
            if t.label in self.labels and t.prev_center:
                direction = crossing(t.prev_center, t.center, self.a, self.b)
                if direction:
                    events.append({"kind": "line_cross", "rule": self.name, "label": t.label, "value": direction})
        return events


class Zone:
    """Reports occupancy changes; alerts once per incident when someone is there outside
    allowed hours or the count goes over max_count."""

    def __init__(self, name, polygon, labels=("person",), max_count=None, allowed_hours=None):
        self.name = name
        self.poly = [tuple(p) for p in polygon]
        self.labels = set(labels)
        self.max_count = max_count
        self.hours = tuple(time.fromisoformat(h) for h in allowed_hours.split("-")) if allowed_hours else None
        self.count, self.alerting = 0, False

    def process(self, tracks, now):
        n = sum(t.label in self.labels and inside(t.center, self.poly) for t in tracks)
        label = ",".join(sorted(self.labels))
        events = [{"kind": "zone_count", "rule": self.name, "label": label, "value": n}] if n != self.count else []
        late = self.hours is not None and not in_window(now.time(), *self.hours)
        over = self.max_count is not None and n > self.max_count
        alert = n > 0 and (late or over)
        if alert and not self.alerting:
            events.append({"kind": "zone_alert", "rule": self.name, "label": label, "value": n})
        self.count, self.alerting = n, alert
        return events


def build(config):
    types = {"line": Line, "zone": Zone}
    built = []
    for r in config.get("rules", []):
        options = {k: v for k, v in r.items() if k != "type"}
        try:
            built.append(types[r["type"]](**options))
        except (KeyError, TypeError) as exc:  # bad YAML must give a readable error, not a traceback
            raise ValueError(f"Bad rule {r.get('name', '?')!r}: {exc!r}. Types: {list(types)}") from None
    return built
