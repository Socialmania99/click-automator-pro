import os
import threading
import time
import tkinter as tk
from dataclasses import asdict
from pathlib import Path
from queue import SimpleQueue
from tkinter import filedialog, messagebox, ttk

import dashboard as ui
from datetime import datetime
from locales import LANGUAGES, translate
from model import (
    ACTIONS,
    BUTTONS,
    Target,
    document,
    events_from,
    integer,
    number,
    read_json,
    target_document,
    targets_from,
    write_json,
)
from picker import pick_points
from playback import Plan, Runner
from recorder import Recorder
from windows import Device, Hotkeys, check_script_shortcuts, dpi_aware

NAVY, PAPER, INK = ui.NAV, ui.BG, ui.TEXT
MUTED, LINE = ui.MUTED, ui.LINE
FONT = ui.FONT
AUTOMATIONS = ("Single click", "Multi-target", "Recorder")
MODES = (*AUTOMATIONS, "Settings")
ICONS = dict(zip((*MODES, "Help"), ("cursor", "targets", "record", "settings", "help")))
DESCRIPTIONS = {
    "Single click": "Set the timing, action and position of each click.",
    "Multi-target": "Click a sequence of desktop positions in order.",
    "Recorder": "Capture mouse and keyboard actions for playback.",
    "Settings": "Manage shortcuts, window behavior and language.",
    "Help": "Controls and shortcuts for desktop automation.",
}
DEFAULTS = dict(
    appearance="dark",
    start="F8",
    stop="F6",
    delay="1",
    pin=False,
    minimize=True,
    keyboard=True,
    movement=True,
    language="English",
)


def section(parent, text):
    box = ttk.Frame(parent, padding=(16, 11, 16, 14), style="Card.TFrame")
    box.pack(fill="x", pady=(0, 9))
    ttk.Label(box, text=text, style="Section.TLabel").pack(anchor="w", pady=(0, 8))
    row = ttk.Frame(box, style="Card.TFrame")
    row.pack(fill="x")
    return row


def field(parent, name, var, col, choices=None, width=13):
    box = ttk.Frame(parent, style="Card.TFrame")
    box.grid(row=0, column=col, sticky="ew", padx=(0, 10))
    parent.columnconfigure(col, weight=1)
    ttk.Label(box, text=name, style="Field.TLabel").pack(anchor="w", pady=(0, 3))
    if choices:
        inp = ttk.Combobox(
            box, textvariable=var, values=choices, width=width, state="readonly"
        )
    else:
        inp = ttk.Entry(box, textvariable=var, width=width)
    inp.pack(fill="x")
    return inp


def button(parent, title, fn, style="TButton", **pack):
    b = ttk.Button(parent, text=title, command=fn, style=style)
    b.pack(side="left", padx=(0, 5), **pack)
    return b


def table(parent, columns, height=6):
    frame = ttk.Frame(parent)
    frame.pack(fill="x")
    tree = ttk.Treeview(
        frame,
        columns=[c[0] for c in columns],
        show="headings",
        selectmode="browse",
        height=height,
    )
    scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)
    xbar = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)

    def xscroll(first, last):
        xbar.set(first, last)
        if float(first) <= 0 and float(last) >= 1:
            xbar.pack_forget()
        elif not xbar.winfo_manager():
            xbar.pack(side="bottom", fill="x", before=scroll)

    tree.configure(xscrollcommand=xscroll)
    scroll.pack(side="right", fill="y")
    tree.pack(fill="x", expand=True)
    for name, heading, width in columns:
        tree.heading(name, text=heading, anchor="w")
        tree.column(name, width=width, anchor="w", stretch=True, minwidth=width)
    return tree


class App:
    def __init__(self, root, directory=None):
        self.root = root
        self.directory = Path(
            directory
            or Path(os.getenv("LOCALAPPDATA") or Path.home()) / "Click Automator Pro"
        )
        self.file = self.directory / "settings.json"
        self.settings = DEFAULTS.copy()
        saved = {}
        notice = ""
        if self.file.exists():
            try:
                saved = read_json(self.file)
                if not isinstance(saved, dict):
                    raise ValueError("Invalid settings file.")
                self.settings.update(
                    {
                        k: v
                        for k, v in saved.get("settings", {}).items()
                        if k in DEFAULTS and type(v) is type(DEFAULTS[k])
                    }
                )
                number(self.settings["delay"], "Start delay", 0, 60)
                if self.settings["language"] not in LANGUAGES:
                    self.settings["language"] = "English"
            except (ValueError, TypeError, KeyError, OSError, AttributeError):
                self.settings, saved = DEFAULTS.copy(), {}
                notice = "Settings could not be read. Defaults are active."
        self.closed = False
        self.mode = MODES[0]
        self.targets, self.events, self.recent = [], [], []
        self.name, self.dirty = "", False
        self.follow = tk.BooleanVar(value=True)
        self.repeat_kind = tk.StringVar(value="Count")
        self.count, self.seconds, self.speed = (
            tk.StringVar(value="1"),
            tk.StringVar(value="60"),
            tk.StringVar(value="1"),
        )
        basic = Target(interval=100)
        try:
            basic = Target.parse(saved.get("single", asdict(basic)))
            if saved.get("targets"):
                self.targets = targets_from(document("targets", saved["targets"]))
            self.recent = [p for p in saved.get("recent", []) if isinstance(p, str)][
                :30
            ]
            self.follow.set(saved.get("follow", True) is not False)
            rule = saved.get("repeat", "Count")
            self.repeat_kind.set(
                rule if rule in ("Count", "Duration", "Continuous") else "Count"
            )
            self.count.set(integer(saved.get("count", "1"), "Repeat count", 1, 10**9))
            self.seconds.set(number(saved.get("seconds", 60), "Duration", 0.001, 86400))
            self.speed.set(number(saved.get("speed", 1), "Speed", 0.5, 10))
        except (KeyError, TypeError, ValueError):
            notice = "Some saved controls were reset."
        self.saved_single = asdict(basic)
        self.fields = {k: tk.StringVar(value=v) for k, v in asdict(basic).items()}
        self.tab = "Configure"
        self.time_parts = [tk.StringVar() for _ in range(4)]
        self.syncing = False
        self.split_interval()
        self.fields["interval"].trace_add("write", self.split_interval)
        for v in self.time_parts:
            v.trace_add("write", self.sync_parts)
        self.jitter_amount = tk.StringVar(value=basic.jitter or 10)
        self.use_jitter = tk.BooleanVar(value=basic.jitter > 0)
        self.jitter_amount.trace_add("write", self.jitter_state)
        self.history_path = self.directory / "runs.json"
        self.history_warning = ""
        self.history = []
        try:
            if self.history_path.exists():
                rows = read_json(self.history_path)
                if isinstance(rows, list):
                    self.history = [
                        r
                        for r in rows
                        if isinstance(r, dict)
                        and all(
                            isinstance(r.get(k), str)
                            for k in (
                                "mode",
                                "started",
                                "duration",
                                "result",
                                "details",
                            )
                        )
                    ][:100]
        except (OSError, ValueError):
            notice = "Run history could not be read."
        self.run_stamp = None
        self.state = "idle"
        self.rec = self.runner = self.worker = self.stop_flag = None
        self.messages = SimpleQueue()
        self.modal = 0
        self.quitting = False
        self.page = 0
        self.last_status = notice or "Ready"
        self.hotkeys = Hotkeys(self.hot_event)
        self.hotkey_error = ""
        try:
            self.hotkeys.apply(self.settings["start"], self.settings["stop"])
        except ValueError as exc:
            self.hotkey_error = str(exc)
        root.title("Click Automator Pro")
        last_size = saved.get("window_size")
        if not (
            isinstance(last_size, list)
            and len(last_size) == 2
            and all(type(n) is int and n > 0 for n in last_size)
        ):
            last_size = [1070, 716]
        root.geometry(
            f"{min(last_size[0], root.winfo_screenwidth() - 20)}x{min(last_size[1], root.winfo_screenheight() - 66)}"
        )
        self.normal_size = last_size
        root.minsize(
            min(240, root.winfo_screenwidth() - 36),
            min(160, root.winfo_screenheight() - 90),
        )
        root.configure(bg=PAPER)
        root.attributes("-topmost", self.settings["pin"])
        try:
            root.iconbitmap(str(Path(__file__).with_name("app_icon.ico")))
        except tk.TclError:
            pass
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.style()
        self.draw()
        root.bind("<Configure>", self.fit_shell, add="+")
        self.timer = root.after(25, self.poll)

    def t(self, s):
        return translate(self.settings["language"], s)

    def style(self):
        global FONT, NAVY, PAPER, INK, MUTED, LINE
        FONT = ui.theme(self.root, self.settings["appearance"] == "light")
        NAVY, PAPER, INK, MUTED, LINE = ui.NAV, ui.BG, ui.TEXT, ui.MUTED, ui.LINE
        self.root.configure(bg=PAPER)

    def toggle_appearance(self):
        pending = {k:v.get() for k,v in self.pref_vars.items()} if self.mode == "Settings" else {}
        self.settings["appearance"] = "light" if self.settings["appearance"] == "dark" else "dark"
        self.persist()
        self.style()
        self.draw()
        for k,value in pending.items():
            if k != "appearance":
                self.pref_vars[k].set(value)

    def hot_event(self, command):
        # WndProc can run while Tcl has released its thread state. Never call Tk here.
        if self.state != "idle" or not self.modal:
            self.messages.put(("hot", command))

    def guard(self, fn, *args):
        if self.state != "idle":
            return
        self.modal += 1
        try:
            return fn(*args)
        except (ValueError, TypeError, KeyError, OSError, tk.TclError) as exc:
            if fn in (self.start, self.begin_record) and self.state == "idle":
                self.start_log(self.mode_name(self.mode))
                self.end_log("Failed", str(exc))
                if self.tab == "Recent runs":
                    self.draw()
            messagebox.showerror("Click Automator Pro", str(exc), parent=self.root)
        finally:
            self.modal -= 1

    def persist(self):
        try:
            single = asdict(self.get_target())
        except (KeyError, ValueError):
            single = getattr(self, "saved_single", asdict(Target()))
        write_json(
            self.file,
            dict(
                settings=self.settings,
                window_size=self.normal_size,
                single=single,
                follow=self.follow.get(),
                targets=[asdict(t) for t in self.targets],
                recent=self.recent,
                repeat=self.repeat_kind.get(),
                count=self.count.get(),
                seconds=self.seconds.get(),
                speed=self.speed.get(),
            ),
        )
        self.saved_single = single

    def draw(self):
        for child in self.root.winfo_children():
            if not isinstance(child, tk.Toplevel):
                child.destroy()
        self.record_clock = None
        self.record_total = None
        self.nav_buttons = []
        nav = tk.Frame(self.root, bg=NAVY, width=208)
        self.sidebar = nav
        nav.pack(side="left", fill="y")
        nav.pack_propagate(False)
        self.nav_line = tk.Frame(self.root, bg=LINE, width=1)
        self.nav_line.pack(side="left", fill="y")
        brand = tk.Frame(nav, bg=NAVY)
        brand.pack(fill="x", padx=17, pady=(25, 28))
        mark = ui.label(brand, "", bg=NAVY)
        ui.brand_image(mark, self.settings["appearance"] == "light")
        mark.pack(side="left", padx=(0, 10))
        ui.label(brand, "Click Automator", size=11, bold=True, bg=NAVY).pack(anchor="w")
        ui.label(brand, "PRO", size=8, bold=True, fg=ui.BLUE, bg=NAVY).pack(anchor="w")
        for mode in (*MODES, "Help"):
            if mode == "Settings":
                tk.Frame(nav, bg=LINE, height=1).pack(fill="x", padx=16, pady=(17, 13))
            current = self.mode == mode
            bg = ui.ACTIVE if current else NAVY
            slot = tk.Frame(nav, bg=bg)
            slot.pack(fill="x", padx=10, pady=2)
            tk.Frame(slot, bg=ui.BLUE if current else bg, width=3).pack(
                side="left", fill="y"
            )
            b = tk.Button(
                slot,
                text=self.mode_name(mode),
                compound="left",
                anchor="w",
                width=0,
                font=(FONT, 10, "bold" if current else "normal"),
                bg=bg,
                fg=ui.ACCENT if current else MUTED,
                activebackground=ui.ACTIVE,
                activeforeground=INK,
                bd=0,
                relief="flat",
                cursor="hand2",
                highlightthickness=0,
                padx=11,
                pady=10,
                command=lambda m=mode: self.switch(m),
            )
            ui.pict(b, ICONS[mode], size=17, color=ui.BLUE if current else MUTED)
            b.configure(text="   " + self.mode_name(mode))
            b.pack(fill="x", expand=True)
            self.nav_buttons.append(b)
        keys = tk.Frame(nav, bg=NAVY)
        keys.pack(side="bottom", fill="x", padx=17, pady=19)
        tk.Frame(keys, bg=LINE, height=1).pack(fill="x", pady=(0, 12))
        for key, title in (("start", "Start / stop"), ("stop", "Stop")):
            row = tk.Frame(keys, bg=NAVY)
            row.pack(fill="x", pady=3)
            ui.label(row, self.t(title), bg=NAVY, fg=MUTED, size=9).pack(side="left")
            ui.label(
                row, self.settings[key], bg=ui.INPUT, fg=INK, size=9, padx=6, pady=2
            ).pack(side="right")

        body = ttk.Frame(self.root)
        self.body = body
        body.pack(side="left", fill="both", expand=True)
        ui.gradient(body)
        heading = tk.Frame(body, bg=PAPER)
        self.heading = heading
        heading.pack(fill="x", padx=24, pady=(22, 16))
        mark = ui.label(heading, "", bg=PAPER)
        ui.pict(mark, ICONS[self.mode], size=26, color=ui.ACCENT, tile=ui.ACTIVE)
        mark.pack(side="left", padx=(0, 13))
        self.heading_mark = mark
        self.view_button = tk.Menubutton(
            heading,
            text=self.t("View"),
            indicatoron=True,
            relief="flat",
            bg=ui.INPUT,
            fg=INK,
            activebackground=ui.ACTIVE,
            activeforeground=ui.ACCENT,
            padx=6,
            pady=4,
            takefocus=True,
        )
        self.view_menu = tk.Menu(self.view_button, tearoff=False)
        self.view_button.configure(menu=self.view_menu)
        self.view_button.pack(side="right", padx=(5, 0))
        self.appearance_button = ttk.Button(heading, text="☾" if self.settings["appearance"] == "light" else "☀",
                                            width=3, command=self.toggle_appearance, takefocus=True)
        ui.pict(self.appearance_button, "moon" if self.settings["appearance"] == "light" else "sun",
                size=17, color=INK)
        self.appearance_button.pack(side="right", padx=3)
        self.status = ui.label(
            heading, "", bg=ui.ACTIVE, fg=ui.ACCENT, padx=10, pady=4, size=9, bold=True
        )
        self.status.pack(side="right")
        self.heading_name = ui.label(
            heading, self.mode_name(self.mode), bg=PAPER, size=21, bold=True
        )
        ui.wrap_text(self.heading_name).pack(anchor="w", fill="x")
        self.heading_detail = ui.label(
            heading, self.t(DESCRIPTIONS[self.mode]), bg=PAPER, fg=MUTED, size=9
        )
        self.heading_detail.pack(anchor="w")
        self.tabs = None
        if self.mode in AUTOMATIONS:
            tabs = self.tabs = tk.Frame(body, bg=PAPER)
            tabs.pack(fill="x", padx=24)
            for text, symbol in (("Configure", "sliders"), ("Recent runs", "time")):
                active = text == self.tab
                f = tk.Frame(tabs, bg=PAPER)
                f.pack(side="left", padx=(0, 18))
                b = tk.Button(
                    f,
                    text="  " + self.t(text),
                    compound="left",
                    bg=PAPER,
                    fg=ui.ACCENT if active else MUTED,
                    bd=0,
                    relief="flat",
                    activebackground=PAPER,
                    activeforeground=ui.ACCENT,
                    cursor="hand2",
                    font=(FONT, 10, "bold" if active else "normal"),
                    padx=3,
                    pady=6,
                    command=lambda t=text: self.set_tab(t),
                )
                ui.pict(b, symbol, size=15, color=ui.ACCENT if active else MUTED)
                b.pack()
                tk.Frame(f, bg=ui.BLUE if active else PAPER, height=2).pack(fill="x")
                self.nav_buttons.append(b)
        self.body_line = tk.Frame(body, bg=LINE, height=1)
        self.body_line.pack(fill="x")
        self.footer = ttk.Frame(body, padding=(22, 12, 22, 14))
        self.footer.pack(side="bottom", fill="x")
        tk.Frame(body, bg=LINE, height=1).pack(side="bottom", fill="x")
        self.canvas, self.content = ui.scroll_area(body, padding=(22, 16, 22, 6))
        self.root.bind("<MouseWheel>", self.scroll)
        self.start_button = self.stop_button = None
        if self.mode in AUTOMATIONS and self.tab == "Recent runs":
            self.history_view()
        elif self.mode == "Single click":
            self.single()
        elif self.mode == "Multi-target":
            self.multi()
            self.repeat_controls()
        elif self.mode == "Recorder":
            self.recording()
            self.repeat_controls()
        elif self.mode == "Settings":
            self.preferences()
        else:
            self.help_view()
        if self.mode in AUTOMATIONS:
            self.start_button = button(
                self.footer,
                self.t("Play recording" if self.mode == "Recorder" else "Start"),
                lambda: self.guard(self.start),
                "Primary.TButton",
            )
            ui.pict(self.start_button, "play", size=12, color=NAVY)
            self.start_button.configure(
                compound="left", text="  " + self.start_button.cget("text")
            )
            self.stop_button = button(self.footer, self.t("Stop"), self.stop)
        if self.stop_button is not None:
            self.stop_button.pack_configure(side="right", before=self.start_button)
        self.note = ttk.Label(
            self.footer, foreground=MUTED, wraplength=310, justify="left"
        )
        self.note.pack(side="right", padx=4)
        self.shell_layout = None
        self.fit_shell()
        self.update_status()

    def change_view(self, preset):
        from windows import window_work_area

        r = self.root
        if r.state() == "zoomed":
            r.state("normal")
            r.update_idletasks()
        left, top, right, bottom = window_work_area(r)
        factor = ui.scale(r)
        border = max(4, r.winfo_rootx() - r.winfo_x())
        caption = max(round(28 * factor), r.winfo_rooty() - r.winfo_y())
        sizes = {
            "Portrait": (390, 740),
            "Landscape": (740, 390),
            "Desktop": (1070, 716),
        }
        if preset == "Rotate window":
            width, height = r.winfo_height(), r.winfo_width()
        else:
            w, h = sizes[preset]
            width, height = round(w * factor), round(h * factor)
        width = max(1, min(width, right - left - 2 * border))
        height = max(1, min(height, bottom - top - caption - border))
        x = max(left, min(r.winfo_x(), right - width - 2 * border))
        y = max(top, min(r.winfo_y(), bottom - height - caption - border))
        r.geometry(f"{width}x{height}+{x}+{y}")

    def fit_shell(self, event=None):
        if event is not None and event.widget != self.root:
            return
        w, h = self.root.winfo_width(), self.root.winfo_height()
        if w > 1 and h > 1 and self.root.state() == "normal":
            self.normal_size = [w, h]
        factor = ui.scale(self.root)
        compact = w < 840 * factor or h < 480 * factor
        tiny = w < 480 * factor or h < 320 * factor
        hide_tabs = w < 340 * factor or h < 300 * factor
        key = (compact, tiny, hide_tabs)
        if key == self.shell_layout:
            return
        self.shell_layout = key
        if compact:
            self.sidebar.pack_forget()
            self.nav_line.pack_forget()
            self.heading_mark.pack_forget()
            self.heading_detail.pack_forget()
        else:
            self.sidebar.pack(side="left", fill="y", before=self.body)
            self.nav_line.pack(side="left", fill="y", before=self.body)
            self.heading_mark.pack(side="left", padx=(0, 13), before=self.status)
            self.heading_detail.pack(anchor="w")
        self.heading.pack_configure(
            padx=8 if compact else 24, pady=(5, 4) if compact else (22, 16)
        )
        self.heading_name.configure(
            font=(FONT, 11 if tiny else (15 if compact else 21), "bold")
        )
        self.content.configure(padding=(8, 7, 8, 2) if compact else (22, 16, 22, 6))
        self.footer.configure(padding=(6, 4) if compact else (22, 12, 22, 14))
        if self.tabs is not None:
            if hide_tabs:
                self.tabs.pack_forget()
            else:
                self.tabs.pack(
                    fill="x", padx=8 if compact else 24, before=self.body_line
                )
        if tiny:
            self.status.pack_forget()
            self.note.pack_forget()
        else:
            self.status.pack(side="right", before=self.heading_name)
            self.note.pack(side="right", padx=4)
        self.view_menu.delete(0, "end")
        if compact:
            for mode in (*MODES, "Help"):
                self.view_menu.add_command(
                    label=self.mode_name(mode), command=lambda m=mode: self.switch(m)
                )
            if hide_tabs and self.mode in AUTOMATIONS:
                for tab in ("Configure", "Recent runs"):
                    self.view_menu.add_command(
                        label=self.t(tab), command=lambda t=tab: self.set_tab(t)
                    )
            self.view_menu.add_separator()
        for preset in ("Rotate window", "Portrait", "Landscape", "Desktop"):
            self.view_menu.add_command(
                label=self.t(preset), command=lambda p=preset: self.change_view(p)
            )

    def mode_name(self, mode):
        return self.t("Record & playback" if mode == "Recorder" else mode)

    def set_tab(self, tab):
        if self.state == "idle":
            self.tab = tab
            self.draw()

    def scroll(self, e):
        if (
            isinstance(e.widget, (ttk.Combobox, ttk.Treeview))
            or e.widget.winfo_toplevel() != self.root
            or not self.canvas.winfo_exists()
        ):
            return
        if e.state & 1:
            self.canvas.xview_scroll(-int(e.delta / 120), "units")
        elif self.content.winfo_reqheight() > self.canvas.winfo_height():
            self.canvas.yview_scroll(-int(e.delta / 120), "units")

    def switch(self, mode):
        if self.state == "idle":
            self.mode = mode
            self.tab = "Configure"
            self.draw()

    def get_target(self):
        return Target.parse({k: v.get() for k, v in self.fields.items()})

    def click_fields(self, parent, fields):
        row = section(parent, self.t("Click settings"))
        self.option_field(row, "Button", fields["button"], 0, BUTTONS)
        self.option_field(row, "Action", fields["action"], 1, ACTIONS)
        field(row, self.t("Interval (ms)"), fields["interval"], 2, width=8)
        hold = field(row, self.t("Hold (ms)"), fields["hold"], 3, width=8)
        hold.configure(
            state="normal" if fields["action"].get() == "hold" else "disabled"
        )
        action_box = row.grid_slaves(row=0, column=1)[0].winfo_children()[-1]
        action_box.bind(
            "<<ComboboxSelected>>",
            lambda _: hold.configure(
                state="normal" if fields["action"].get() == "hold" else "disabled"
            ),
            add="+",
        )
        ui.flow_fields(row, minimum=115)
        row = section(parent, self.t("Random offsets"))
        field(row, self.t("Position ± px"), fields["radius"], 0)
        field(row, self.t("Interval ± ms"), fields["jitter"], 1)

    def option_field(self, row, label, var, col, options):
        display = tk.StringVar(value=self.t(var.get()))
        cb = field(
            row, self.t(label), display, col, [self.t(x) for x in options], width=10
        )
        cb.bind("<<ComboboxSelected>>", lambda _: var.set(options[cb.current()]))
        cb.display_var = display
        return cb

    def single(self):
        panels = ttk.Frame(self.content)
        panels.pack(fill="x")
        interval, a = ui.card(
            panels, self.t("Click interval"), "time", self.t("Time between clicks")
        )
        fields = tk.Frame(a, bg=ui.CARD)
        fields.pack(fill="x")
        for i, (unit, var) in enumerate(zip(("h", "min", "s", "ms"), self.time_parts)):
            field(fields, unit, var, i, width=3)
        line = tk.Frame(a, bg=ui.CARD)
        line.pack(fill="x", pady=(13, 0))
        ui.flow_fields(fields, minimum=52)
        check = ttk.Checkbutton(
            line,
            text=self.t("Random offset"),
            variable=self.use_jitter,
            command=self.jitter_state,
        )
        check.pack(side="left")
        ui.label(line, "± ms", fg=MUTED, size=9).pack(side="right")
        self.jitter_input = ttk.Entry(line, textvariable=self.jitter_amount, width=5)
        self.jitter_input.pack(side="right", padx=5)
        self.jitter_state()

        repeat, b = ui.card(
            panels, self.t("Repeat"), "repeat", self.t("When to end the run")
        )
        self.repeat_radios(b)

        clicks, c = ui.card(panels, self.t("Click options"), "mouse")
        ui.label(c, self.t("Button"), fg=MUTED, size=9).pack(anchor="w")
        ui.segment(
            c,
            self.fields["button"],
            ("left", "middle", "right", "x1", "x2"),
            self.option_name,
        )
        ui.label(c, self.t("Action"), fg=MUTED, size=9).pack(anchor="w")
        ui.segment(c, self.fields["action"], ACTIONS, self.option_name, self.hold_state)
        self.holdrow = tk.Frame(c, bg=ui.CARD)
        ui.label(self.holdrow, self.t("Hold (ms)"), fg=MUTED, size=9).pack(
            side="left", padx=(0, 8)
        )
        ttk.Entry(self.holdrow, textvariable=self.fields["hold"], width=8).pack(
            side="left"
        )
        self.hold_state()

        cursor, d = ui.card(panels, self.t("Cursor position"), "point")
        ttk.Radiobutton(
            d,
            text=self.t("Follow cursor"),
            variable=self.follow,
            value=True,
            command=self.coord_state,
        ).pack(anchor="w")
        fixed = tk.Frame(d, bg=ui.CARD)
        fixed.pack(fill="x", pady=(5, 6))
        ttk.Radiobutton(
            fixed,
            text=self.t("Fixed point"),
            variable=self.follow,
            value=False,
            command=self.coord_state,
        ).pack(side="left")
        self.coords = []
        for axis in ("x", "y"):
            ui.label(fixed, axis.upper(), fg=MUTED, size=9).pack(
                side="left", padx=(5, 2)
            )
            entry = ttk.Entry(fixed, textvariable=self.fields[axis], width=5)
            entry.pack(side="left")
            self.coords.append(entry)
        ttk.Button(
            d,
            text=self.t("Pick on screen"),
            command=lambda: self.guard(self.pick_single),
        ).pack(fill="x")
        rad = tk.Frame(d, bg=ui.CARD)
        rad.pack(fill="x", pady=(8, 0))
        ui.label(rad, self.t("Position ± px"), fg=MUTED, size=9).pack(side="left")
        ttk.Entry(rad, textvariable=self.fields["radius"], width=6).pack(side="right")
        ui.wrap_controls(fixed)
        self.coord_state()
        ui.cards(panels, [interval, repeat, clicks, cursor])

    def hold_state(self):
        if self.fields["action"].get() == "hold":
            self.holdrow.pack(fill="x", pady=(2, 0))
        else:
            self.holdrow.pack_forget()

    def option_name(self, v):
        val = self.t(v)
        return val[:1].upper() + val[1:]

    def sync_parts(self, *_):
        if self.syncing:
            return
        self.syncing = True
        try:
            try:
                amounts = [
                    integer(v.get() or "0", "Interval", 0, cap)
                    for v, cap in zip(self.time_parts, (24, 59, 59, 999))
                ]
                self.fields["interval"].set(
                    sum(n * w for n, w in zip(amounts, (3600000, 60000, 1000, 1)))
                )
            except ValueError:
                self.fields["interval"].set("invalid")
        finally:
            self.syncing = False

    def split_interval(self, *_):
        if self.syncing:
            return
        self.syncing = True
        try:
            remaining = int(self.fields["interval"].get())
            for v, w in zip(self.time_parts, (3600000, 60000, 1000, 1)):
                part, remaining = divmod(remaining, w)
                v.set(str(part))
        except ValueError:
            pass
        finally:
            self.syncing = False

    def jitter_state(self, *_):
        self.fields["jitter"].set(
            self.jitter_amount.get() if self.use_jitter.get() else 0
        )
        if (
            getattr(self, "jitter_input", None) is not None
            and self.jitter_input.winfo_exists()
        ):
            self.jitter_input.configure(
                state="normal" if self.use_jitter.get() else "disabled"
            )

    def repeat_radios(self, parent):
        inputs = {}

        def state():
            for key, w in inputs.items():
                w.configure(
                    state="normal" if self.repeat_kind.get() == key else "disabled"
                )

        for value, title, var, unit in (
            ("Continuous", "Until stopped", None, ""),
            ("Count", "Repeat", self.count, "cycles"),
            ("Duration", "Stop after", self.seconds, "s"),
        ):
            row = tk.Frame(parent, bg=ui.CARD)
            row.pack(fill="x", pady=2)
            ttk.Radiobutton(
                row,
                text=self.t(title),
                variable=self.repeat_kind,
                value=value,
                command=state,
            ).pack(side="left")
            if var is not None:
                w = ttk.Entry(row, textvariable=var, width=6)
                w.pack(side="left", padx=7)
                ui.label(row, self.t(unit), fg=MUTED, size=9).pack(side="left")
                inputs[value] = w
        state()

    def coord_state(self):
        for w in self.coords:
            w.configure(state="disabled" if self.follow.get() else "normal")

    def pick_single(self):
        coords = pick_points(self.root, [], False, self.t)
        if coords:
            self.fields["x"].set(coords[0][0])
            self.fields["y"].set(coords[0][1])
            self.follow.set(False)
            self.coord_state()

    def repeat_controls(self):
        row = section(self.content, self.t("Run limits"))
        cb = self.option_field(
            row, "Repeat", self.repeat_kind, 0, ("Count", "Duration", "Continuous")
        )
        count = field(row, self.t("Cycles"), self.count, 1, width=7)
        dur = field(row, self.t("Duration (s)"), self.seconds, 2, width=8)

        def state(_=None):
            count.configure(
                state="normal" if self.repeat_kind.get() == "Count" else "disabled"
            )
            dur.configure(
                state="normal" if self.repeat_kind.get() == "Duration" else "disabled"
            )

        ui.flow_fields(row, minimum=105)
        cb.bind("<<ComboboxSelected>>", state, add="+")
        state()

    def multi(self):
        self.sequence_map()
        tools = ttk.Frame(self.content)
        tools.pack(fill="x", pady=(0, 8))
        for text, fn in (
            ("Pick on screen", self.pick_multi),
            ("Add", lambda: self.target_dialog(None)),
            ("Import", self.import_targets),
            ("Export", self.export_targets),
        ):
            button(tools, self.t(text), lambda f=fn: self.guard(f))
        ui.wrap_controls(tools)
        self.tree = table(
            self.content,
            [
                ("i", "#", 30),
                ("p", self.t("Point"), 100),
                ("a", self.t("Action"), 100),
                ("d", self.t("Interval (ms)"), 85),
                ("o", self.t("Offsets"), 110),
            ],
            7,
        )
        for i, r in enumerate(self.targets):
            self.tree.insert(
                "",
                "end",
                iid=str(i),
                values=(
                    i + 1,
                    f"{r.x}, {r.y}",
                    f"{self.t(r.button)} / {self.t(r.action)}",
                    r.interval,
                    f"±{r.radius} px / ±{r.jitter} ms",
                ),
            )
        self.tree.bind("<Double-1>", lambda _: self.guard(self.edit_target))
        tools = ttk.Frame(self.content)
        tools.pack(fill="x", pady=(6, 11))
        for text, fn in (
            ("Edit", self.edit_target),
            ("Up", lambda: self.change(-1)),
            ("Down", lambda: self.change(1)),
            ("Remove", lambda: self.change(0)),
        ):
            button(tools, self.t(text), lambda f=fn: self.guard(f))

        ui.wrap_controls(tools)

    def selected(self):
        selection = self.tree.selection()
        if not selection:
            raise ValueError(self.t("Select a row first."))
        return int(selection[0])

    def change(self, direction):
        i = self.selected()
        rows = self.targets if self.mode == "Multi-target" else self.events
        j = i + direction
        if direction and not 0 <= j < len(rows):
            return
        if direction:
            rows[i], rows[j] = rows[j], rows[i]
        else:
            del rows[i]
            j = min(i, len(rows) - 1)
        if self.mode == "Recorder":
            self.dirty = bool(self.events)
            self.page = max(0, j // 100)
        self.draw()
        if j >= 0:
            self.tree.selection_set(str(j))
            self.tree.see(str(j))

    def edit_target(self):
        self.target_dialog(self.selected())

    def pick_multi(self):
        points = pick_points(
            self.root, [(r.x, r.y) for r in self.targets], True, self.t
        )
        self.targets.extend(Target(x=x, y=y) for x, y in points)
        self.draw()

    def target_dialog(self, index):
        target = self.targets[index] if index is not None else Target()
        dlg = tk.Toplevel(self.root)
        dlg.transient(self.root)
        dlg.title(self.t("Edit target" if index is not None else "Add target"))
        dlg.geometry(
            f"{min(540, self.root.winfo_width())}x{min(450, self.root.winfo_height())}"
        )
        dlg.minsize(230, 150)
        actions = ttk.Frame(dlg, padding=5)
        actions.pack(side="bottom", fill="x")
        canvas, box = ui.scroll_area(dlg)
        dlg.bind(
            "<MouseWheel>",
            lambda e: (
                canvas.yview_scroll(-int(e.delta / 120), "units")
                if not isinstance(e.widget, ttk.Combobox)
                else None
            ),
        )
        vals = {k: tk.StringVar(value=v) for k, v in asdict(target).items()}
        row = section(box, self.t("Point"))
        field(row, "X", vals["x"], 0)
        field(row, "Y", vals["y"], 1)
        self.click_fields(box, vals)

        def save():
            try:
                value = Target.parse({k: v.get() for k, v in vals.items()})
            except (KeyError, ValueError) as exc:
                messagebox.showerror(self.t("Edit target"), str(exc), parent=dlg)
                return
            if index is None:
                self.targets.append(value)
            else:
                self.targets[index] = value
            dlg.destroy()

        button(actions, self.t("Save"), save, "Primary.TButton")
        button(actions, self.t("Cancel"), dlg.destroy)
        dlg.bind("<Escape>", lambda _: dlg.destroy())
        dlg.grab_set()
        self.root.wait_window(dlg)
        self.draw()

    def choose_file(self, saving=False, name=""):
        kwargs = dict(
            parent=self.root, filetypes=[("JSON", "*.json")], defaultextension=".json"
        )
        if saving:
            return filedialog.asksaveasfilename(initialfile=name, **kwargs)
        return filedialog.askopenfilename(**kwargs)

    def import_targets(self):
        p = self.choose_file()
        if p:
            rows = targets_from(read_json(p))
            if self.targets and not messagebox.askyesno(
                self.t("Import"),
                self.t("Replace the current targets?"),
                parent=self.root,
            ):
                return
            self.targets = rows
            self.draw()

    def export_targets(self):
        if not self.targets:
            raise ValueError(self.t("Add a target first."))
        path = self.choose_file(True, "targets.json")
        if path:
            write_json(path, target_document(self.targets))

    def recording(self):
        panel, inner = ui.card(self.content, self.t("Recording"), "record")
        panel.pack(fill="x", pady=(0, 10))
        pad = tk.Frame(inner, bg=ui.INPUT, padx=12, pady=8)
        pad.pack(fill="x")
        cap = ttk.Button(
            pad,
            text="  " + self.t("Record"),
            command=lambda: self.guard(self.begin_record),
        )
        ui.pict(cap, "record", size=17, color=ui.ACCENT)
        cap.configure(compound="left")
        cap.pack(side="left")
        self.record_clock = ui.label(
            pad, "00:00.0", bg=ui.INPUT, fg=INK, size=14, bold=True
        )
        self.record_clock.pack(side="left", padx=10)
        self.record_total = ui.label(
            pad,
            f"{len(self.events):,} {self.t('steps')}",
            bg=ui.INPUT,
            fg=MUTED,
            size=9,
        )
        self.record_total.pack(side="right")
        tools = ttk.Frame(self.content)
        tools.pack(fill="x", pady=(0, 8))
        for text, fn in (
            ("Open", self.open_record),
            ("Save as", self.save_record),
        ):
            button(tools, self.t(text), lambda f=fn: self.guard(f))
        library = ttk.Combobox(
            tools,
            width=19,
            values=[Path(p).name for p in self.recent],
            state="readonly",
        )
        library.set(self.t("Recent recordings"))
        library.pack(side="right")
        library.bind(
            "<<ComboboxSelected>>",
            lambda _: self.guard(self.load_record, self.recent[library.current()]),
        )
        ui.wrap_controls(tools)
        title = self.name or self.t("Untitled recording")
        ttk.Label(
            self.content,
            text=f"{title}{' *' if self.dirty else ''}  ·  {len(self.events):,} {self.t('steps')}",
            font=(FONT, 10, "bold"),
        ).pack(anchor="w", pady=(2, 5))
        self.tree = table(
            self.content,
            [
                ("i", "#", 35),
                ("t", self.t("Event"), 110),
                ("value", self.t("Input"), 190),
                ("ms", self.t("Delay (ms)"), 90),
            ],
            5,
        )
        start = self.page * 100
        for i, ev in enumerate(self.events[start : start + 100], start):
            detail = f"{ev['x']}, {ev['y']}" if "x" in ev else ""
            if "button" in ev:
                detail += f"   {self.t(ev['button'])}"
            if "delta" in ev:
                detail += f"   {ev['axis']} {ev['delta']:+}"
            if "vk" in ev:
                detail = f"VK 0x{ev['vk']:02X}"
            if "text" in ev:
                detail = repr(ev["text"])
            self.tree.insert(
                "",
                "end",
                iid=str(i),
                values=(i + 1, self.t(ev["type"]), detail, f"{ev['ms']:.1f}"),
            )
        bar = ttk.Frame(self.content)
        bar.pack(fill="x", pady=(5, 9))
        for text, fn in (
            ("Up", lambda: self.change(-1)),
            ("Down", lambda: self.change(1)),
            ("Remove", lambda: self.change(0)),
        ):
            button(bar, self.t(text), lambda f=fn: self.guard(f))
        if len(self.events) > 100:
            for label, delta in (("‹", -1), ("›", 1)):
                button(bar, label, lambda d=delta: self.turn_page(d))
            ttk.Label(
                bar, text=f"{self.page + 1}/{(len(self.events) + 99) // 100}"
            ).pack(side="left")
        ui.wrap_controls(bar)
        row = section(self.content, self.t("Playback"))
        field(row, self.t("Speed (×)"), self.speed, 0, width=8)
        row.columnconfigure(1, weight=3)
        ttk.Label(row, text="0.5× – 10×", style="Field.TLabel").grid(
            row=0, column=1, sticky="sw", pady=5
        )

    def turn_page(self, delta):
        if self.state == "idle":
            self.page = max(0, min((len(self.events) - 1) // 100, self.page + delta))
            self.draw()

    def may_discard(self):
        if not self.dirty:
            return True
        decision = messagebox.askyesnocancel(
            self.t("Recording"),
            self.t("Save the edited recording first?"),
            parent=self.root,
        )
        if decision is None:
            return False
        return self.save_record() if decision else True

    def recent_path(self, path):
        p = str(Path(path).resolve())
        self.recent = (
            [p] + [q for q in self.recent if os.path.normcase(q) != os.path.normcase(p)]
        )[:30]
        self.name = Path(p).name
        self.dirty = False

    def open_record(self):
        p = self.choose_file()
        if p:
            self.load_record(p)

    def load_record(self, path):
        new = events_from(read_json(path))
        if self.may_discard():
            self.events = new
            self.page = 0
            self.recent_path(path)
            self.draw()

    def save_record(self):
        if not self.events:
            raise ValueError(self.t("Record some steps first."))
        p = self.choose_file(True, self.name or "recording.json")
        if not p:
            return False
        write_json(p, document("recording", self.events))
        self.recent_path(p)
        self.draw()
        return True

    def start_log(self, detail):
        self.run_stamp = (datetime.now().astimezone(), time.monotonic(), detail)

    def end_log(self, result, detail):
        if self.run_stamp is None:
            return
        when, start, setup = self.run_stamp
        self.run_stamp = None
        seconds = int(time.monotonic() - start)
        row = dict(
            mode=self.mode,
            started=when.strftime("%Y-%m-%d %H:%M:%S"),
            duration=f"{seconds // 3600:02}:{seconds // 60 % 60:02}:{seconds % 60:02}",
            result=result,
            details=f"{setup} · {detail}",
        )
        self.history.insert(0, row)
        del self.history[100:]
        try:
            write_json(self.history_path, self.history)
        except OSError:
            self.history_warning = self.t(
                "Run history is available for this session only."
            )

    def history_view(self):
        panel, inner = ui.card(self.content, self.t("Recent runs"), "time")
        panel.pack(fill="x")
        rows = [r for r in self.history if r["mode"] == self.mode]
        if not rows:
            ui.label(
                inner, self.t("Completed and stopped runs will appear here."), fg=MUTED
            ).pack(anchor="w", pady=(8, 13))
            return
        t = table(
            inner,
            [
                ("started", self.t("Started"), 140),
                ("duration", self.t("Duration"), 83),
                ("result", self.t("Result"), 80),
                ("details", self.t("Details"), 175),
            ],
            min(12, len(rows)),
        )
        for i, r in enumerate(rows):
            t.insert(
                "",
                "end",
                iid=str(i),
                values=(r["started"], r["duration"], self.t(r["result"]), r["details"]),
            )
        detail = ui.label(inner, "", fg=MUTED, size=9, wraplength=500)
        ui.wrap_text(detail).pack(fill="x", pady=5)

        def select(_):
            if t.selection():
                detail.configure(text=rows[int(t.selection()[0])]["details"])

        t.bind("<<TreeviewSelect>>", select)
        ttk.Button(
            inner,
            text=self.t("Clear history"),
            command=lambda: self.guard(self.clear_runs),
        ).pack(anchor="e")

    def clear_runs(self):
        if messagebox.askyesno(
            self.t("Recent runs"),
            self.t("Clear the history for this mode?"),
            parent=self.root,
        ):
            kept = [r for r in self.history if r["mode"] != self.mode]
            write_json(self.history_path, kept)
            self.history = kept
            self.draw()

    def help_view(self):
        for mode, title, text in (
            (
                "Single click",
                "Single click",
                "Set an interval, choose a mouse button, and start over your target window.",
            ),
            (
                "Multi-target",
                "Multi-target",
                "Pick points in order. Select a row to edit its timing or move it in the sequence.",
            ),
            (
                "Recorder",
                "Record & playback",
                "Record in another window, stop with the global shortcut, then play or save the recording.",
            ),
            (
                "Settings",
                "Global shortcuts",
                f"{self.settings['start']}  ·  {self.t('Start / stop')}     {self.settings['stop']}  ·  {self.t('Stop')}",
            ),
        ):
            panel, inner = ui.card(self.content, self.t(title), ICONS[mode])
            panel.pack(fill="x", pady=(0, 9))
            ui.wrap_text(ui.label(inner, self.t(text), fg=MUTED, size=9)).pack(fill="x")
            ttk.Button(
                inner, text=self.t("Open"), command=lambda m=mode: self.switch(m)
            ).pack(anchor="e", pady=(4, 0))

    def sequence_map(self):
        from windows import desktop

        left, top, width, height = desktop()
        panel, inner = ui.card(
            self.content,
            self.t("Point sequence"),
            "targets",
            self.t("Click the map to add a desktop point."),
        )
        panel.pack(fill="x", pady=(0, 9))
        canvas = tk.Canvas(
            inner,
            height=116,
            bg=ui.BG,
            highlightbackground=LINE,
            highlightthickness=1,
            cursor="crosshair",
        )
        canvas.pack(fill="x")

        def metrics():
            w, h = canvas.winfo_width(), canvas.winfo_height()
            scale = max(
                0.0001, min((w - 18) / max(1, width), (h - 12) / max(1, height))
            )
            return scale, (w - width * scale) / 2, (h - height * scale) / 2

        def paint(_=None):
            canvas.delete("all")
            w, h = canvas.winfo_width(), canvas.winfo_height()
            for x in range(0, w, 22):
                canvas.create_line(x, 0, x, h, fill=ui.LINE)
            for y in range(0, h, 22):
                canvas.create_line(0, y, w, y, fill=ui.LINE)
            s, x0, y0 = metrics()
            canvas.create_rectangle(
                x0,
                y0,
                x0 + width * s,
                y0 + height * s,
                fill=ui.INPUT,
                outline=ui.MUTED,
            )
            previous = None
            for i, r in enumerate(self.targets, 1):
                x, y = x0 + (r.x - left) * s, y0 + (r.y - top) * s
                if previous:
                    canvas.create_line(
                        *previous, x, y, fill=ui.BLUE, dash=(3, 3), tags="connector"
                    )
                canvas.create_oval(
                    x - 8,
                    y - 8,
                    x + 8,
                    y + 8,
                    fill=ui.BLUE,
                    outline=ui.ACCENT,
                    tags="marker",
                )
                canvas.create_text(
                    x, y, text=str(i), fill=NAVY, font=(FONT, 8, "bold"), tags="marker"
                )
                previous = (x, y)
            canvas.tag_raise("marker")

        def append(e):
            if self.state != "idle":
                return
            s, x0, y0 = metrics()
            x, y = int((e.x - x0) // s), int((e.y - y0) // s)
            if 0 <= x < width and 0 <= y < height:
                self.targets.append(Target(x=x + left, y=y + top))
                self.draw()

        canvas.bind("<Configure>", paint)
        canvas.bind("<Button-1>", append)

    def preferences(self):
        self.pref_vars = {
            k: (tk.BooleanVar(value=v) if type(v) is bool else tk.StringVar(value=v))
            for k, v in self.settings.items()
        }
        v = self.pref_vars
        grid = ttk.Frame(self.content)
        grid.pack(fill="x")
        hot, a = ui.card(grid, self.t("Global shortcuts"), "keys")
        inputs = tk.Frame(a, bg=ui.CARD)
        inputs.pack(fill="x")
        field(inputs, self.t("Start / stop"), v["start"], 0, width=8)
        field(inputs, self.t("Stop"), v["stop"], 1, width=8)
        ui.label(
            a,
            self.t("Examples: F8, Ctrl+X, Ctrl+Shift+F7"),
            fg=MUTED,
            size=9,
            wraplength=250,
        ).pack(anchor="w", pady=(9, 0))
        window, b = ui.card(grid, self.t("Dashboard"), "window")
        for key, title in (
            ("minimize", "Minimize when starting"),
            ("pin", "Keep dashboard on top"),
        ):
            ttk.Checkbutton(b, text=self.t(title), variable=v[key]).pack(
                anchor="w", pady=2
            )
        row = tk.Frame(b, bg=ui.CARD)
        row.pack(fill="x", pady=(5, 0))
        ui.label(row, self.t("Start delay (s)"), fg=MUTED, size=9).pack(side="left")
        ttk.Entry(row, textvariable=v["delay"], width=6).pack(side="right")
        capture, c = ui.card(grid, self.t("Recording"), "record")
        for key, title in (
            ("keyboard", "Include keyboard input"),
            ("movement", "Include mouse movement"),
        ):
            ttk.Checkbutton(c, text=self.t(title), variable=v[key]).pack(
                anchor="w", pady=3
            )
        language, d = ui.card(grid, self.t("Language"), "sliders")
        ttk.Combobox(
            d, state="readonly", values=LANGUAGES, textvariable=v["language"]
        ).pack(fill="x", pady=(3, 8))
        ui.cards(grid, [hot, window, capture, language])

        def defaults():
            for key, var in v.items():
                var.set(DEFAULTS[key])

        button(
            self.footer,
            self.t("Save settings"),
            lambda: self.guard(self.apply_settings),
            "Primary.TButton",
        )
        button(self.footer, self.t("Restore defaults"), defaults)

    def apply_settings(self):
        proposed = {k: v.get() for k, v in self.pref_vars.items()}
        number(proposed["delay"], "Start delay", 0, 60)
        self.hotkeys.apply(proposed["start"], proposed["stop"])
        old = self.settings
        self.settings = proposed
        try:
            self.persist()
        except OSError:
            self.settings = old
            self.hotkeys.apply(old["start"], old["stop"])
            raise
        self.hotkey_error = ""
        self.root.attributes("-topmost", proposed["pin"])
        self.last_status = "Settings saved"
        self.draw()

    def ready(self):
        if self.hotkey_error:
            raise ValueError(
                self.t("Choose available shortcuts in Settings.")
                + " "
                + self.hotkey_error
            )

    def active_ui(self):
        # Disable configuration until hooks are removed or the worker has exited.
        for b in self.nav_buttons:
            b.configure(state="disabled")

        def lock(widget):
            for w in widget.winfo_children():
                if isinstance(
                    w,
                    (
                        ttk.Button,
                        ttk.Entry,
                        ttk.Combobox,
                        ttk.Checkbutton,
                        ttk.Radiobutton,
                    ),
                ):
                    w.state(["disabled"])
                lock(w)

        lock(self.content)
        if self.start_button:
            self.start_button.state(["disabled"])
        self.stop_button.state(["!disabled"])
        if self.settings["minimize"]:
            self.root.iconify()
        self.update_status()

    def begin_record(self):
        self.ready()
        if not self.may_discard():
            return
        self.rec = Recorder(
            [pair for _, pair in self.hotkeys.ids.values()],
            self.settings["keyboard"],
            self.settings["movement"],
        )
        self.start_log(self.t("Recording"))
        self.state = "arming_record"
        self.arm_at = time.monotonic() + float(self.settings["delay"])
        self.active_ui()

    def start(self):
        if self.mode not in AUTOMATIONS or self.state != "idle":
            return
        self.ready()
        kind = self.repeat_kind.get()
        count = integer(self.count.get(), "Cycles", 1, 10**9) if kind == "Count" else 0
        secs = (
            number(self.seconds.get(), "Duration", 0.001, 86400)
            if kind == "Duration"
            else 0
        )
        speed = (
            number(self.speed.get(), "Speed", 0.5, 10) if self.mode == "Recorder" else 1
        )
        if self.mode == "Single click":
            rows = (self.get_target(),)
        elif self.mode == "Multi-target":
            rows = tuple(self.targets)
        else:
            rows = tuple(self.events)
            check_script_shortcuts(
                rows, [pair for _, pair in self.hotkeys.ids.values()]
            )
        mode = "recording" if self.mode == "Recorder" else "clicks"
        plan = Plan(
            mode,
            rows,
            count,
            secs,
            speed,
            self.mode == "Single click" and self.follow.get(),
            float(self.settings["delay"]),
        )
        self.stop_flag = threading.Event()
        self.runner = Runner(plan, Device(), self.stop_flag)
        self.start_log(
            f"{len(rows)} {self.t('steps')}"
            if self.mode == "Recorder"
            else (
                f"{len(rows)} {self.t('points')}"
                if self.mode == "Multi-target"
                else self.option_name(rows[0].action)
            )
        )
        self.state = "playing"
        self.arm_at = time.monotonic() + plan.delay
        self.active_ui()

        def run():
            error = ""
            try:
                self.runner.run()
            except Exception as exc:
                error = str(exc)
            finally:
                self.messages.put(("done", error))

        self.worker = threading.Thread(target=run, name="Playback")
        self.worker.start()

    def stop(self):
        if self.state in ("playing", "stopping"):
            self.stop_flag.set()
            self.state = "stopping"
            self.update_status()
        elif self.state in ("recording", "arming_record"):
            recorded = self.rec.stop()
            error = self.rec.error
            if recorded:
                self.events = recorded
                self.page = 0
                self.name = ""
                self.dirty = True
            self.end_log(
                "Failed" if error else ("Recorded" if recorded else "Stopped"),
                error or f"{len(recorded)} {self.t('steps')}",
            )
            self.finish("Recorded" if recorded else "Recording stopped", error)
            self.rec = None

    def finish(self, status, error=""):
        self.state = "idle"
        self.last_status = status
        self.root.title("Click Automator Pro")
        if self.settings["minimize"] and not self.quitting:
            self.root.deiconify()
        self.draw()
        if error:
            self.modal += 1
            try:
                messagebox.showerror("Click Automator Pro", error, parent=self.root)
            finally:
                self.modal -= 1

    def update_status(self):
        labels = {
            "idle": "Idle",
            "arming_record": "Starting",
            "recording": "Recording",
            "playing": "Running",
            "stopping": "Stopping",
        }
        label = labels[self.state]
        note = "" if self.last_status == "Ready" else self.t(self.last_status)
        if self.state == "idle" and self.hotkey_error:
            note = self.t("Choose available shortcuts in Settings.")
        if (
            self.state in ("arming_record", "playing")
            and time.monotonic() < self.arm_at
        ):
            label = "Starting"
            note = f"{max(0, self.arm_at - time.monotonic()):.1f} s"
        elif self.state == "recording":
            note = f"{len(self.rec.events):,} {self.t('steps')}   ·   {self.settings['stop']} {self.t('Stop')}"
        elif self.state in ("playing", "stopping"):
            note = f"{self.runner.cycles:,} {self.t('cycles')}"
            if self.runner.deadline is not None:
                note += (
                    f"   ·   {max(0, self.runner.deadline - time.monotonic()):.1f} s"
                )
        color = (
            ("#40292e", "#ff969b")
            if self.state == "recording"
            else (ui.ACTIVE, ui.ACCENT)
        )
        self.status.configure(text="●  " + self.t(label), bg=color[0], fg=color[1])
        if (
            self.record_clock is not None
            and self.state in ("arming_record", "recording")
            and self.rec is not None
        ):
            elapsed = max(0, time.monotonic() - self.arm_at)
            self.record_clock.configure(
                text=f"{int(elapsed // 60):02}:{elapsed % 60:04.1f}"
            )
            self.record_total.configure(
                text=f"{len(self.rec.events):,} {self.t('steps')}"
            )
        self.note.configure(text=self.history_warning or note)
        if self.stop_button and self.state == "idle":
            self.stop_button.state(["disabled"])
        if self.start_button and self.mode == "Recorder" and not self.events:
            self.start_button.state(["disabled"])
        if self.state != "idle":
            self.root.title(
                f"{self.t(label)} · {self.settings['stop']} {self.t('Stop')} — Click Automator Pro"
            )

    def poll(self):
        while not self.messages.empty():
            msg, value = self.messages.get()
            if msg == "hot":
                if self.state != "idle":
                    self.stop()
                elif (
                    value == "toggle"
                    and not self.modal
                    and not self.quitting
                    and self.root.grab_current() is None
                ):
                    self.guard(self.start)
            elif msg == "done":
                self.worker.join()
                cycles = self.runner.cycles
                stopped = self.stop_flag.is_set()
                self.end_log(
                    "Failed" if value else ("Stopped" if stopped else "Finished"),
                    value or f"{cycles} {self.t('cycles')}",
                )
                self.worker = self.runner = None
                self.finish(
                    self.t(
                        "Stopped" if stopped else ("Failed" if value else "Finished")
                    )
                    + f" · {cycles:,} {self.t('cycles')}",
                    value,
                )
        if self.state == "arming_record" and time.monotonic() >= self.arm_at:
            try:
                self.rec.start()
                self.state = "recording"
            except OSError as exc:
                self.end_log("Failed", str(exc))
                self.rec = None
                self.finish("Recording stopped", str(exc))
        if self.state == "recording" and self.rec.error:
            self.stop()
        if self.quitting and self.state == "idle":
            self.quitting = False
            self.close()
            if self.closed:
                return
        if self.state != "idle":
            self.update_status()
        self.timer = self.root.after(25, self.poll)

    def close(self):
        if self.state != "idle":
            self.quitting = True
            self.stop()
            return
        if self.modal:
            return
        self.modal += 1
        try:
            try:
                if not self.may_discard():
                    return
            except (ValueError, OSError) as exc:
                messagebox.showerror("Click Automator Pro", str(exc), parent=self.root)
                return
            try:
                self.persist()
            except OSError as exc:
                if not messagebox.askyesno(
                    "Click Automator Pro",
                    str(exc) + "\n" + self.t("Exit without saving settings?"),
                    parent=self.root,
                ):
                    return
            self.closed = True
            self.root.after_cancel(self.timer)
            self.hotkeys.close()
            self.root.destroy()
        finally:
            self.modal -= 1


if __name__ == "__main__":
    dpi_aware()
    root = tk.Tk()
    app = App(root)
    root.mainloop()
