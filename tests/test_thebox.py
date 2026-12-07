from datetime import datetime

import pytest

from visionbox import camera, rules
from visionbox.tracker import Detection, Tracker

NOON, NIGHT = datetime(2026, 12, 7, 12), datetime(2026, 12, 7, 23)
FULL = [[0, 0], [1, 0], [1, 1], [0, 1]]


def walk(xs, label="person", y=0.5):
    """Tracks frame by frame (they update in place, so process each before the next)."""
    t = Tracker(min_iou=0.1)
    for x in xs:
        yield t.update([Detection(label, 0.9, (x - 0.05, y - 0.05, x + 0.05, y + 0.05))])


def run(rule, frames, now=NOON):
    return [e for tracks in frames for e in rule.process(tracks, now)]


def test_tracker_keeps_id():
    assert {f[0].id for f in walk([0.30, 0.32, 0.34, 0.36])} == {1}


def test_line_counts_both_ways_and_point_on_line():
    line = rules.Line("door", [0.5, 0], [0.5, 1])
    events = run(line, walk([0.46, 0.48, 0.50, 0.52, 0.54, 0.52, 0.50, 0.48]))
    assert sorted(e["value"] for e in events) == [-1, 1]


def test_line_ignores_other_labels():
    assert run(rules.Line("door", [0.5, 0], [0.5, 1], ["car"]), walk([0.4, 0.45, 0.5, 0.55, 0.6])) == []


def test_zone_alerts_once_after_hours_not_by_day():
    alerts = lambda now: [e for e in run(rules.Zone("shop", FULL, allowed_hours="08:00-20:00"), walk([0.5] * 3), now)
                          if e["kind"] == "zone_alert"]
    assert len(alerts(NIGHT)) == 1 and alerts(NOON) == []


def test_zone_max_count():
    cars = [Detection("car", 0.9, (0.1, 0.4, 0.3, 0.6)), Detection("car", 0.9, (0.7, 0.4, 0.9, 0.6))]
    events = rules.Zone("lot", FULL, ["car"], max_count=1).process(Tracker().update(cars), NOON)
    assert {"kind": "zone_alert", "rule": "lot", "label": "car", "value": 2} in events


def test_config_and_mock_end_to_end():
    (line,) = rules.build({"rules": [{"type": "line", "name": "mid", "start": [0.5, 0], "end": [0.5, 1]}]})
    t = Tracker()
    assert len(run(line, (t.update(d) for d in camera.mock(fps=0, people=1, frames=200)))) >= 2


def test_build_zone_from_yaml_options_and_bad_rule():
    (zone,) = rules.build({"rules": [{"type": "zone", "name": "z", "polygon": FULL, "max_count": 0}]})
    assert zone.max_count == 0
    with pytest.raises(ValueError, match="typo"):
        rules.build({"rules": [{"type": "zones", "name": "typo"}]})


def test_hours_window_over_midnight():
    t = lambda h: datetime(2026, 12, 7, h).time()
    start, end = t(22), t(6)
    assert rules.in_window(t(23), start, end) and rules.in_window(t(3), start, end)
    assert not rules.in_window(t(12), start, end)
