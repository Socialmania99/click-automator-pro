"""Short-lived Windows hooks run on the dashboard's message thread."""

import ctypes as C
import time
from ctypes import wintypes as W

import windows as win
from model import MAX_EVENTS


class MouseEvent(C.Structure):
    _fields_ = [
        ("pt", W.POINT),
        ("data", W.DWORD),
        ("flags", W.DWORD),
        ("time", W.DWORD),
        ("extra", win.WPARAM),
    ]


class KeyEvent(C.Structure):
    _fields_ = [
        ("vk", W.DWORD),
        ("scan", W.DWORD),
        ("flags", W.DWORD),
        ("time", W.DWORD),
        ("extra", win.WPARAM),
    ]


MOUSE = {
    0x201: ("down", "left"),
    0x202: ("up", "left"),
    0x204: ("down", "right"),
    0x205: ("up", "right"),
    0x207: ("down", "middle"),
    0x208: ("up", "middle"),
}


class Recorder:
    def __init__(self, shortcuts, keyboard=True, moves=True):
        self.shortcuts = set(shortcuts)
        self.keyboard = keyboard
        self.moves = moves
        self.events = []
        self.handles = []
        self.callbacks = []
        self.error = ""
        self.mods = set()
        self.blocked = set()
        self.last_move = 0

    def start(self):
        self.last = time.monotonic()
        try:
            for kind, method, struct in [
                (14, self.mouse, MouseEvent),
                (13, self.key, KeyEvent),
            ]:
                if kind == 13 and not self.keyboard:
                    continue
                cb = self.callback(method, struct)
                self.callbacks.append(cb)
                self.handles.append(
                    win.checked(
                        win.set_hook(kind, cb, win.module(None), 0),
                        "Cannot start input recording",
                    )
                )
        except Exception:
            self.stop()
            raise

    def callback(self, method, struct):
        @win.HOOK
        def receive(code, msg, addr):
            if code == 0 and not self.error:
                try:
                    method(msg, C.cast(addr, C.POINTER(struct)).contents)
                except Exception as exc:
                    self.error = str(exc)
            return win.next_hook(None, code, msg, addr)

        return receive

    def add(self, kind, **values):
        if len(self.events) >= MAX_EVENTS:
            self.error = "Recording reached the event limit. The captured steps are available to save."
            return
        now = time.monotonic()
        self.events.append(
            dict(type=kind, ms=round((now - self.last) * 1000, 3), **values)
        )
        self.last = now

    def mouse(self, msg, data):
        if data.flags & 1 or win.owned_window(win.window_at(data.pt)):
            return
        pos = dict(x=data.pt.x, y=data.pt.y)
        if msg == 0x200:
            now = time.monotonic()
            if self.moves and now - self.last_move >= 0.008:
                self.add("move", **pos)
                self.last_move = now
        elif msg in MOUSE:
            kind, button = MOUSE[msg]
            self.add(kind, button=button, **pos)
        elif msg in (0x20B, 0x20C):
            self.add(
                "down" if msg == 0x20B else "up",
                button="x1" if data.data >> 16 == 1 else "x2",
                **pos,
            )
        elif msg in (0x20A, 0x20E):
            self.add(
                "wheel",
                axis="v" if msg == 0x20A else "h",
                delta=C.c_int16(data.data >> 16).value,
                **pos,
            )

    def key(self, msg, data):
        if data.flags & 0x10:
            return
        vk = data.vk
        down = msg in (0x100, 0x104)
        if vk in win.MODIFIER_KEYS:
            (self.mods.add if down else self.mods.discard)(vk)
        mask = 0
        for mod in self.mods:
            mask |= win.MODIFIER_KEYS[mod]
        if down and (mask, vk) in self.shortcuts:
            self.blocked.add(vk)
            while (
                self.events
                and self.events[-1]["type"] == "key_down"
                and self.events[-1]["vk"] in self.mods
            ):
                self.events.pop()
            return
        if vk in self.blocked:
            if not down:
                self.blocked.discard(vk)
            return
        if not win.owned_window(win.foreground()) and vk < 255:
            self.add(
                "key_down" if down else "key_up",
                vk=vk,
                scan=data.scan,
                ext=int(bool(data.flags & 1)),
            )

    def stop(self):
        for handle in self.handles:
            win.unhook(handle)
        self.handles.clear()
        self.callbacks.clear()
        return self.events
