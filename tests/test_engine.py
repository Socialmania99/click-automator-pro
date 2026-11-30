import sys
import tempfile
import threading
import unittest
from dataclasses import asdict, replace
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import (
    Target,
    document,
    events_from,
    read_json,
    target_document,
    targets_from,
    write_json,
)
from playback import Plan, Runner


class Device:
    def __init__(self):
        self.trace = []
        self.xy = (12, 34)
        self.pressed = threading.Event()

    def position(self):
        return self.xy

    def move(self, x, y):
        self.xy = x, y
        self.trace.append(("move", x, y))
        return self.xy

    def offset(self, x, y, dx, dy):
        return x + dx, y + dy

    def switch(self, kind, token, down):
        self.trace.append((kind, token, down))
        if down:
            self.pressed.set()

    def wheel(self, axis, delta):
        self.trace.append(("wheel", axis, delta))

    def text(self, value):
        self.trace.append(("text", value))


class Clock:
    def __init__(self):
        self.now = 0
        self.cancel = False

    def time(self):
        return self.now

    def wait(self, dt):
        self.now += dt

    def is_set(self):
        return self.cancel


class FileTests(unittest.TestCase):
    def test_legacy_middle_and_special(self):
        rows = events_from(
            [
                dict(type="mouse_click", time=0.2, x=-5, y=3, button="Button.middle"),
                dict(type="key_press", time=0.7, key="Key.enter"),
                dict(type="key_press", time=0.6, key="é"),
            ]
        )
        self.assertEqual(rows[0]["button"], "middle")
        self.assertAlmostEqual(rows[1]["ms"], 500)
        self.assertEqual(rows[1]["vk"], 13)
        self.assertEqual((rows[2]["ms"], rows[2]["text"]), (0, "é"))

    def test_legacy_bad_key_index(self):
        with self.assertRaisesRegex(ValueError, "Step 1"):
            events_from([dict(type="key_press", time=0, key=None)])

    def test_empty_rejected(self):
        for obj in ([], document("recording", [])):
            with self.assertRaises(ValueError):
                events_from(obj)

    def test_target_round_trip(self):
        t = Target(x=-100, y=23, button="middle", action="hold", jitter=50, hold=2100)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "target.json"
            write_json(p, target_document([t]))
            self.assertEqual(targets_from(read_json(p)), [t])

    def test_failed_save_preserves_previous(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "script.json"
            write_json(p, ["before"])
            with self.assertRaises(ValueError):
                write_json(p, [float("nan")])
            self.assertEqual(read_json(p), ["before"])
            self.assertEqual(list(Path(d).iterdir()), [p])

    def test_invalid_event_inputs(self):
        for ev in (
            {"ms": float("nan"), "type": "move", "x": 0, "y": 0},
            {"ms": 0, "type": "unknown"},
            {"ms": 0, "type": "key_down", "vk": 999},
            {"ms": 0, "type": "tap_text", "text": "long"},
        ):
            with self.subTest(ev=ev), self.assertRaises(ValueError):
                events_from(document("recording", [ev]))

    def test_schema_versions_and_kinds(self):
        for data in (
            {},
            document("targets", [1]),
            dict(document("recording", [1]), version=3),
        ):
            with self.assertRaises(ValueError):
                events_from(data)

    def test_target_validation(self):
        for field, value in (
            ("interval", 0),
            ("action", "bad"),
            ("x", True),
            ("radius", -1),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                Target.parse(dict(asdict(Target()), **{field: value}))

    def test_malformed_json(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.json"
            p.write_bytes(b"wrong")
            with self.assertRaises(ValueError):
                read_json(p)


class PlaybackTests(unittest.TestCase):
    def run_plan(self, p):
        self.clock = Clock()
        self.device = Device()
        return Runner(p, self.device, self.clock, self.clock.time).run()

    def test_order_count_buttons(self):
        a = Target(x=-7, y=10, button="right", interval=3)
        b = replace(a, x=8, button="middle", action="double")
        self.assertEqual(self.run_plan(Plan("clicks", (a, b), 2)), 2)
        self.assertEqual(
            [e[1] for e in self.device.trace if e[0] == "move"], [-7, 8, -7, 8]
        )
        self.assertEqual(
            [e[1] for e in self.device.trace if e[0] == "mouse" and e[2]],
            ["right", "middle", "middle"] * 2,
        )

    def test_timed_cutoff_releases_hold(self):
        self.run_plan(
            Plan("clicks", (Target(action="hold", hold=5000),), 0, seconds=0.05)
        )
        self.assertEqual(
            self.device.trace[-2:], [("mouse", "left", True), ("mouse", "left", False)]
        )
        self.assertAlmostEqual(self.clock.now, 0.05)

    def test_no_input_after_deadline(self):
        rows = ({"type": "tap_text", "text": "x", "ms": 1000},)
        self.assertEqual(self.run_plan(Plan("recording", rows, 0, seconds=0.03)), 0)
        self.assertEqual(self.device.trace, [])

    def test_no_trailing_sleep(self):
        self.run_plan(Plan("clicks", (Target(interval=86400000),), 1))
        self.assertEqual(self.clock.now, 0)

    def test_intervals_and_speed(self):
        rows = ({"type": "tap_text", "text": "x", "ms": 200},)
        self.assertEqual(
            self.run_plan(Plan("recording", rows, 2, speed=2, delay=0.5)), 2
        )
        self.assertAlmostEqual(self.clock.now, 0.7)

    def test_key_and_button_cleanup_reverse_order(self):
        rows = (
            {"type": "key_down", "vk": 17, "ms": 0},
            {"type": "down", "button": "left", "x": 3, "y": 5, "ms": 0},
        )
        self.run_plan(Plan("recording", rows))
        self.assertEqual(
            self.device.trace[-2:],
            [("mouse", "left", False), ("key", (17, 0, 0), False)],
        )

    def test_release_unowned_key_ignored(self):
        self.run_plan(Plan("recording", ({"type": "key_up", "vk": 18, "ms": 0},)))
        self.assertEqual(self.device.trace, [])

    def test_dynamic_jitter_does_not_drift(self):
        with patch("playback.random.randint", side_effect=lambda low, high: high):
            self.run_plan(
                Plan("clicks", (Target(radius=4, interval=1),), 3, follow=True)
            )
        self.assertEqual(
            [e for e in self.device.trace if e[0] == "move"], [("move", 16, 38)] * 3
        )

    def test_wheel_and_text(self):
        self.run_plan(
            Plan(
                "recording",
                (
                    {
                        "type": "wheel",
                        "x": 4,
                        "y": 5,
                        "axis": "h",
                        "delta": 120,
                        "ms": 0,
                    },
                    {"type": "tap_text", "text": "Ω", "ms": 0},
                ),
            )
        )
        self.assertEqual(
            self.device.trace, [("move", 4, 5), ("wheel", "h", 120), ("text", "Ω")]
        )

    def test_cancel_during_long_wait(self):
        stop = threading.Event()
        dev = Device()
        rows = (
            {"type": "down", "button": "middle", "x": 1, "y": 1, "ms": 0},
            {"type": "tap_text", "text": "x", "ms": 60000},
        )
        worker = threading.Thread(target=Runner(Plan("recording", rows), dev, stop).run)
        worker.start()
        self.assertTrue(dev.pressed.wait(1))
        stop.set()
        worker.join(0.5)
        self.assertFalse(worker.is_alive())
        self.assertEqual(dev.trace[-1], ("mouse", "middle", False))
        self.assertNotIn(("text", "x"), dev.trace)

    def test_stop_during_arm(self):
        stop = threading.Event()
        stop.set()
        dev = Device()
        Runner(Plan("clicks", (Target(),), 0, delay=60), dev, stop).run()
        self.assertFalse(dev.trace)

    def test_empty_plan(self):
        with self.assertRaises(ValueError):
            Runner(Plan("recording", (), 0), Device(), Clock())


if __name__ == "__main__":
    unittest.main()
