"""File formats and settings shared by the dashboard and playback worker."""

import json
import math
import os
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

DAY = 86_400_000
BUTTONS = ("left", "right", "middle", "x1", "x2")
ACTIONS = ("single", "double", "hold")
MAX_EVENTS = 500_000
MAX_BYTES = 64 * 1024 * 1024
SPECIAL = {
    "alt": 18,
    "alt_l": 164,
    "alt_r": 165,
    "alt_gr": 165,
    "backspace": 8,
    "caps_lock": 20,
    "cmd": 91,
    "cmd_l": 91,
    "cmd_r": 92,
    "ctrl": 17,
    "ctrl_l": 162,
    "ctrl_r": 163,
    "delete": 46,
    "down": 40,
    "end": 35,
    "enter": 13,
    "esc": 27,
    "home": 36,
    "insert": 45,
    "left": 37,
    "menu": 93,
    "num_lock": 144,
    "page_down": 34,
    "page_up": 33,
    "pause": 19,
    "print_screen": 44,
    "right": 39,
    "scroll_lock": 145,
    "shift": 16,
    "shift_l": 160,
    "shift_r": 161,
    "space": 32,
    "tab": 9,
    "up": 38,
    "media_volume_up": 175,
    "media_volume_down": 174,
    "media_volume_mute": 173,
    "media_play_pause": 179,
    "media_previous": 177,
    "media_next": 176,
    **{f"f{i}": 111 + i for i in range(1, 25)},
}


def integer(value, name, low, high):
    if not isinstance(value, (str, int)) or isinstance(value, bool):
        raise ValueError(f"{name} requires a whole number.")
    try:
        value = int(value)
    except ValueError:
        raise ValueError(f"{name} requires a whole number.") from None
    if not low <= value <= high:
        raise ValueError(f"{name} must be between {low:,} and {high:,}.")
    return value


def number(value, name, low, high):
    try:
        if isinstance(value, bool):
            raise ValueError
        value = float(value)
    except (ValueError, TypeError, OverflowError):
        raise ValueError(f"Enter a number for {name}.") from None
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"{name} must be between {low:g} and {high:g}.")
    return value


def choice(value, name, choices):
    if value not in choices:
        raise ValueError(f"Unknown {name}: {str(value)[:50]}.")
    return value


def coord(v):
    return integer(v, "Coordinate", -1_000_000, 1_000_000)


@dataclass(frozen=True)
class Target:
    x: int = 0
    y: int = 0
    button: str = "left"
    action: str = "single"
    interval: int = 1000
    hold: int = 500
    radius: int = 0
    jitter: int = 0

    @classmethod
    def parse(cls, obj):
        if not isinstance(obj, dict):
            raise ValueError("Expected a click target.")
        return cls(
            coord(obj["x"]),
            coord(obj["y"]),
            choice(obj["button"], "mouse button", BUTTONS),
            choice(obj["action"], "click action", ACTIONS),
            integer(obj["interval"], "Interval (ms)", 1, DAY),
            integer(obj["hold"], "Hold (ms)", 1, DAY),
            integer(obj["radius"], "Position offset (px)", 0, 10000),
            integer(obj["jitter"], "Time offset (ms)", 0, DAY),
        )


def read_json(path):
    with Path(path).open("rb") as f:
        data = f.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("File exceeds the 64 MiB import limit.")
    try:
        return json.loads(data)
    except (UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise ValueError("This file does not contain readable JSON.") from exc


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    name = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", dir=path.parent, delete=False
        ) as f:
            name = f.name
            json.dump(
                data, f, ensure_ascii=True, allow_nan=False, separators=(",", ":")
            )
            f.flush()
            os.fsync(f.fileno())
        os.replace(name, path)
    finally:
        if name:
            Path(name).unlink(missing_ok=True)


def document(kind, rows):
    return {"format": "click-automator-pro", "version": 2, "kind": kind, "items": rows}


def items(obj, kind):
    if (
        not isinstance(obj, dict)
        or obj.get("format") != "click-automator-pro"
        or obj.get("version") != 2
        or obj.get("kind") != kind
    ):
        raise ValueError(f"Choose a version 2 {kind} file.")
    rows = obj.get("items")
    if not isinstance(rows, list) or not rows:
        raise ValueError("The file contains no steps.")
    return rows


def targets_from(obj):
    try:
        return [Target.parse(r) for r in items(obj, "targets")]
    except KeyError as exc:
        raise ValueError(f"Target is missing {exc.args[0]}.") from exc


def validate_event(row):
    if not isinstance(row, dict):
        raise ValueError("Expected an event object.")
    kind = choice(
        row["type"],
        "event type",
        (
            "move",
            "down",
            "up",
            "wheel",
            "key_down",
            "key_up",
            "tap_key",
            "tap_text",
            "click",
        ),
    )
    ev = {"type": kind, "ms": number(row["ms"], "Step delay (ms)", 0, DAY)}
    if kind in ("move", "down", "up", "wheel", "click"):
        ev.update(x=coord(row["x"]), y=coord(row["y"]))
    if kind in ("click", "down", "up"):
        ev["button"] = choice(row["button"], "mouse button", BUTTONS)
    if kind == "wheel":
        ev["delta"] = integer(row["delta"], "Wheel delta", -32768, 32767)
        ev["axis"] = choice(row["axis"], "wheel axis", ("v", "h"))
    if kind in ("key_down", "key_up", "tap_key"):
        ev.update(
            vk=integer(row["vk"], "Virtual key", 1, 254),
            scan=integer(row.get("scan", 0), "Scan code", 0, 65535),
            ext=integer(row.get("ext", 0), "Extended flag", 0, 1),
        )
    if kind == "tap_text":
        text = row["text"]
        if not isinstance(text, str) or len(text) != 1 or 0xD800 <= ord(text) <= 0xDFFF:
            raise ValueError("Expected one Unicode character.")
        ev["text"] = text
    return ev


def old_event(row, last):
    if not isinstance(row, dict):
        raise ValueError("Expected a recorded event.")
    at = number(row["time"], "Timestamp", 0, 1e10)
    if row["type"] == "mouse_click":
        if not isinstance(row["button"], str):
            raise ValueError("Invalid mouse button.")
        ev = dict(
            type="click",
            x=row["x"],
            y=row["y"],
            button=row["button"].removeprefix("Button."),
        )
    elif row["type"] == "key_press":
        key = row["key"]
        if isinstance(key, str) and key.startswith("Key.") and key[4:] in SPECIAL:
            ev = dict(type="tap_key", vk=SPECIAL[key[4:]])
        elif isinstance(key, str) and len(key) == 1:
            ev = dict(type="tap_text", text=key)
        else:
            raise ValueError("The original recording contains an unidentified key.")
    else:
        raise ValueError("Unknown legacy event.")
    ev["ms"] = max(0, (at - last) * 1000)
    return validate_event(ev), max(at, last)


def events_from(obj):
    legacy = isinstance(obj, list)
    rows = obj if legacy else items(obj, "recording")
    if not 0 < len(rows) <= MAX_EVENTS:
        raise ValueError(f"A recording needs 1 to {MAX_EVENTS:,} events.")
    result, last = [], 0
    for i, row in enumerate(rows, 1):
        try:
            if legacy:
                event, last = old_event(row, last)
            else:
                event = validate_event(row)
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError(f"Step {i}: {exc}") from exc
        result.append(event)
    return result


def target_document(rows):
    return document("targets", [asdict(r) for r in rows])
