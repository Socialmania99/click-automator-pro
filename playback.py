"""Interruptible execution. The UI owns one immutable job at a time."""

import random
import time
from dataclasses import dataclass


@dataclass(frozen=True)
class Plan:
    mode: str
    rows: tuple
    repeats: int = 1  # zero means continuous
    seconds: float = 0
    speed: float = 1
    follow: bool = False
    delay: float = 0


class Finished(Exception):
    pass


class Runner:
    def __init__(self, plan, device, stop, clock=time.monotonic):
        if not plan.rows:
            raise ValueError("Add a target or a recording first.")
        self.plan, self.device, self.stop, self.clock = plan, device, stop, clock
        self.deadline = None
        self.cycles = 0
        self.phase = "Starting"
        self.held = {}
        self.last_pointer = self.origin = None

    def check(self):
        if self.stop.is_set() or (
            self.deadline is not None and self.clock() >= self.deadline
        ):
            raise Finished

    def wait(self, seconds):
        self.check()
        if self.deadline is not None:
            seconds = min(seconds, self.deadline - self.clock())
        if seconds > 0:
            self.stop.wait(seconds)
        self.check()

    def press(self, kind, token):
        self.check()
        self.device.switch(kind, token, True)
        self.held[kind, token] = None

    def release(self, kind, token):
        ident = kind, token
        if ident in self.held:
            self.device.switch(kind, token, False)
            del self.held[ident]

    def release_all(self):
        failure = None
        for kind, token in reversed(tuple(self.held)):
            try:
                self.release(kind, token)
            except OSError as exc:
                failure = exc
        if failure:
            raise failure

    def click(self, target):
        if self.plan.follow:
            position = self.device.position()
            if position != self.last_pointer or self.origin is None:
                self.origin = position
            x, y = self.origin
        else:
            x, y = target.x, target.y
        if target.radius:
            x, y = self.device.offset(
                x,
                y,
                random.randint(-target.radius, target.radius),
                random.randint(-target.radius, target.radius),
            )
        if not self.plan.follow or target.radius:
            self.last_pointer = self.device.move(x, y)
        clicks = 2 if target.action == "double" else 1
        for i in range(clicks):
            if i:
                self.wait(0.045)
            self.press("mouse", target.button)
            if target.action == "hold":
                self.wait(target.hold / 1000)
            self.release("mouse", target.button)

    def event(self, ev):
        kind = ev["type"]
        if "x" in ev:
            self.device.move(ev["x"], ev["y"])
        if kind in ("down", "click"):
            self.press("mouse", ev["button"])
        if kind in ("up", "click"):
            self.release("mouse", ev["button"])
        if kind == "wheel":
            self.device.wheel(ev["axis"], ev["delta"])
        if kind in ("key_down", "key_up", "tap_key"):
            key = (ev["vk"], ev.get("scan", 0), ev.get("ext", 0))
            if kind != "key_up":
                self.press("key", key)
            if kind != "key_down":
                self.release("key", key)
        if kind == "tap_text":
            self.device.text(ev["text"])

    def run(self):
        p = self.plan
        try:
            self.wait(p.delay)
            self.phase = "Running"
            if p.seconds:
                self.deadline = self.clock() + p.seconds
            while not p.repeats or self.cycles < p.repeats:
                cycle_start = self.clock()
                scheduled = cycle_start
                for i, row in enumerate(p.rows):
                    self.check()
                    if p.mode == "recording":
                        scheduled += row["ms"] / (1000 * p.speed)
                        self.wait(scheduled - self.clock())
                        self.event(row)
                    else:
                        self.click(row)
                        final = self.cycles + 1 == p.repeats and i == len(p.rows) - 1
                        if not final:
                            interval = row.interval + random.randint(
                                -row.jitter, row.jitter
                            )
                            self.wait(max(1, interval) / 1000)
                self.release_all()
                self.cycles += 1
                if not p.repeats or self.cycles < p.repeats:
                    self.wait(0.001 - (self.clock() - cycle_start))
        except Finished:
            pass
        finally:
            self.release_all()
        return self.cycles
