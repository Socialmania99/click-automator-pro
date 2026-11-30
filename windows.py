"""Win32 desktop input, hotkey registration and coordinate helpers."""

import ctypes as C
import os
from ctypes import wintypes as W

u = C.WinDLL("user32", use_last_error=True)
k = C.WinDLL("kernel32", use_last_error=True)
PTR = C.c_void_p
WORD, DWORD, LONG = W.WORD, W.DWORD, W.LONG
RESULT = C.c_ssize_t
WPARAM = C.c_size_t
CALLBACK = C.WINFUNCTYPE(RESULT, PTR, W.UINT, WPARAM, RESULT)
HOOK = C.WINFUNCTYPE(RESULT, C.c_int, WPARAM, RESULT)


def proto(dll, name, result, *args):
    fn = getattr(dll, name)
    fn.argtypes, fn.restype = args, result
    return fn


def checked(value, message):
    if not value:
        raise OSError(f"{message} (Windows error {C.get_last_error()}).")
    return value


def dpi_aware():
    try:
        if u.SetProcessDpiAwarenessContext(PTR(-4)):
            return
    except AttributeError:
        pass
    u.SetProcessDPIAware()


class MouseInput(C.Structure):
    _fields_ = [
        ("x", LONG),
        ("y", LONG),
        ("data", DWORD),
        ("flags", DWORD),
        ("time", DWORD),
        ("extra", WPARAM),
    ]


class KeyInput(C.Structure):
    _fields_ = [
        ("vk", WORD),
        ("scan", WORD),
        ("flags", DWORD),
        ("time", DWORD),
        ("extra", WPARAM),
    ]


class Payload(C.Union):
    _fields_ = [("mouse", MouseInput), ("key", KeyInput)]


class Input(C.Structure):
    _fields_ = [("kind", DWORD), ("data", Payload)]


send = proto(u, "SendInput", W.UINT, W.UINT, C.POINTER(Input), C.c_int)
cursor = proto(u, "GetCursorPos", W.BOOL, C.POINTER(W.POINT))
set_cursor = proto(u, "SetCursorPos", W.BOOL, C.c_int, C.c_int)
window_at = proto(u, "WindowFromPoint", PTR, W.POINT)
foreground = proto(u, "GetForegroundWindow", PTR)
window_pid = proto(u, "GetWindowThreadProcessId", DWORD, PTR, C.POINTER(DWORD))
module = proto(k, "GetModuleHandleW", PTR, W.LPCWSTR)
set_hook = proto(u, "SetWindowsHookExW", PTR, C.c_int, HOOK, PTR, DWORD)
unhook = proto(u, "UnhookWindowsHookEx", W.BOOL, PTR)
next_hook = proto(u, "CallNextHookEx", RESULT, PTR, C.c_int, WPARAM, RESULT)


def owned_window(hwnd):
    pid = DWORD()
    window_pid(hwnd, C.byref(pid))
    return pid.value == os.getpid()


def desktop():
    return tuple(u.GetSystemMetrics(n) for n in (76, 77, 78, 79))


class Device:
    def offset(self, x, y, dx, dy):
        return monitor_offset(x, y, dx, dy)

    def position(self):
        point = W.POINT()
        checked(cursor(C.byref(point)), "Cannot read the pointer")
        return point.x, point.y

    def move(self, x, y):
        left, top, width, height = desktop()
        if not (left <= x < left + width and top <= y < top + height) or not monitor_at(
            W.POINT(x, y), 0
        ):
            raise ValueError(
                f"Point ({x}, {y}) is outside the current desktop. Pick it again or reduce its offset."
            )
        checked(set_cursor(x, y), "Cannot move the pointer")
        return x, y

    @staticmethod
    def emit(*records):
        batch = (Input * len(records))(*records)
        if send(len(records), batch, C.sizeof(Input)) != len(records):
            raise OSError(
                "Windows blocked input. Check the target window's permission level."
            )

    def switch(self, kind, token, down):
        if kind == "mouse":
            if down and owned_window(window_at(W.POINT(*self.position()))):
                raise ValueError(
                    "The target is over the dashboard. Minimize it or pick another point."
                )
            flags, data = {
                "left": (2, 0),
                "right": (8, 0),
                "middle": (32, 0),
                "x1": (128, 1),
                "x2": (128, 2),
            }[token]
            self.emit(
                Input(
                    0,
                    Payload(mouse=MouseInput(0, 0, data, flags if down else flags * 2)),
                )
            )
        else:
            vk, scan, ext = token
            flags = (0 if down else 2) | ext | (8 if scan else 0)
            self.emit(Input(1, Payload(key=KeyInput(0 if scan else vk, scan, flags))))

    def text(self, char):
        raw = char.encode("utf-16le")
        inputs = []
        for i in range(0, len(raw), 2):
            unit = int.from_bytes(raw[i : i + 2], "little")
            for flags in (4, 6):
                inputs.append(Input(1, Payload(key=KeyInput(0, unit, flags))))
        self.emit(*inputs)

    def wheel(self, axis, delta):
        self.emit(
            Input(
                0,
                Payload(
                    mouse=MouseInput(
                        0, 0, delta & 0xFFFFFFFF, 0x800 if axis == "v" else 0x1000
                    )
                ),
            )
        )


MODS = {"alt": 1, "ctrl": 2, "shift": 4, "win": 8}
KEYS = {
    **{f"f{i}": 111 + i for i in range(1, 25)},
    **{x: ord(x.upper()) for x in "abcdefghijklmnopqrstuvwxyz0123456789"},
    "pause": 19,
    "scrolllock": 145,
    "insert": 45,
    "home": 36,
    "end": 35,
}


def shortcut(value):
    parts = str(value).lower().replace(" ", "").split("+")
    if (
        parts[-1] not in KEYS
        or any(p not in MODS for p in parts[:-1])
        or len(set(parts)) != len(parts)
    ):
        raise ValueError("Use a shortcut such as F8, Ctrl+X or Ctrl+Shift+F7.")
    if len(parts) == 1 and len(parts[-1]) == 1:
        raise ValueError("Add a modifier to a letter or number shortcut.")
    return sum(MODS[p] for p in parts[:-1]), KEYS[parts[-1]]


create_window = proto(
    u,
    "CreateWindowExW",
    PTR,
    DWORD,
    W.LPCWSTR,
    W.LPCWSTR,
    DWORD,
    C.c_int,
    C.c_int,
    C.c_int,
    C.c_int,
    PTR,
    PTR,
    PTR,
    PTR,
)
set_proc = proto(u, "SetWindowLongPtrW" if C.sizeof(PTR) == 8 else "SetWindowLongW", RESULT, PTR, C.c_int, PTR)
call_proc = proto(u, "CallWindowProcW", RESULT, PTR, PTR, W.UINT, WPARAM, RESULT)
register = proto(u, "RegisterHotKey", W.BOOL, PTR, C.c_int, W.UINT, W.UINT)
unregister = proto(u, "UnregisterHotKey", W.BOOL, PTR, C.c_int)
destroy_window = proto(u, "DestroyWindow", W.BOOL, PTR)


class Hotkeys:
    def __init__(self, notify):
        self.hwnd = checked(
            create_window(0, "STATIC", "", 0, 0, 0, 0, 0, PTR(-3), None, None, None),
            "Cannot create shortcut receiver",
        )
        self.ids = {}
        self.serial = 0
        self.notify = notify
        self.callback = CALLBACK(self._message)
        self.previous = checked(
            set_proc(self.hwnd, -4, C.cast(self.callback, PTR)),
            "Cannot initialize shortcuts",
        )

    def _message(self, hwnd, msg, wparam, lparam):
        if msg == 0x312:
            for name, (key_id, _) in self.ids.items():
                if wparam == key_id:
                    self.notify(name)
                    break
            return 0
        return call_proc(self.previous, hwnd, msg, wparam, lparam)

    def apply(self, start, stop):
        wanted = {"toggle": shortcut(start), "stop": shortcut(stop)}
        if wanted["toggle"] == wanted["stop"]:
            raise ValueError("Choose different start and stop shortcuts.")
        existing = {pair: i for i, pair in self.ids.values()}
        pending = {}
        try:
            for pair in wanted.values():
                if pair not in existing:
                    self.serial = self.serial % 0xBFFF + 1
                    if not register(self.hwnd, self.serial, pair[0] | 0x4000, pair[1]):
                        raise ValueError(
                            "A shortcut is reserved or in use by another application."
                        )
                    pending[pair] = self.serial
        except Exception:
            for i in pending.values():
                unregister(self.hwnd, i)
            raise
        for pair, i in existing.items():
            if pair not in wanted.values():
                unregister(self.hwnd, i)
        existing.update(pending)
        self.ids = {name: (existing[pair], pair) for name, pair in wanted.items()}

    def close(self):
        for i, _ in self.ids.values():
            unregister(self.hwnd, i)
        self.ids.clear()
        set_proc(self.hwnd, -4, self.previous)
        destroy_window(self.hwnd)


MODIFIER_KEYS = {
    16: 4,
    160: 4,
    161: 4,
    17: 2,
    162: 2,
    163: 2,
    18: 1,
    164: 1,
    165: 1,
    91: 8,
    92: 8,
}


def check_script_shortcuts(events, reserved):
    held = set()
    for i, ev in enumerate(events, 1):
        if "vk" not in ev:
            continue
        vk = ev["vk"]
        if ev["type"] == "key_up":
            held.discard(vk)
            continue
        if ev["type"] == "key_down" and vk in MODIFIER_KEYS:
            held.add(vk)
        mask = 0
        for modifier in held:
            mask |= MODIFIER_KEYS[modifier]
        if (mask, vk) in reserved:
            raise ValueError(
                f"Step {i} uses a dashboard shortcut. Change the shortcut in Settings before playback."
            )


class MonitorInfo(C.Structure):
    _fields_ = [("size", DWORD), ("rect", W.RECT), ("work", W.RECT), ("flags", DWORD)]


monitor_at = proto(u, "MonitorFromPoint", PTR, W.POINT, DWORD)
get_monitor = proto(u, "GetMonitorInfoW", W.BOOL, PTR, C.POINTER(MonitorInfo))


def monitor_offset(x, y, dx, dy):
    handle = monitor_at(W.POINT(x, y), 0)
    if not handle:
        raise ValueError(
            f"Point ({x}, {y}) is outside the active monitors. Pick it again."
        )
    info = MonitorInfo(size=C.sizeof(MonitorInfo))
    checked(get_monitor(handle, C.byref(info)), "Cannot read monitor bounds")
    rect = info.rect
    return max(rect.left, min(rect.right - 1, x + dx)), max(
        rect.top, min(rect.bottom - 1, y + dy)
    )


def window_work_area(root):
    x = root.winfo_rootx() + root.winfo_width() // 2
    y = root.winfo_rooty() + root.winfo_height() // 2
    handle = monitor_at(W.POINT(x, y), 2)
    info = MonitorInfo(size=C.sizeof(MonitorInfo))
    if handle and get_monitor(handle, C.byref(info)):
        r = info.work
        return r.left, r.top, r.right, r.bottom
    return 0, 0, root.winfo_screenwidth(), root.winfo_screenheight()
