"""Run on an isolated Windows desktop: tests create temporary settings and windows."""

import ctypes
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tkinter as tk

from main import MODES, App
from windows import dpi_aware


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = tk.Tk()
        self.app = App(self.root, self.tmp.name)
        self.app.settings["minimize"] = False
        self.root.update()

    def tearDown(self):
        self.app.dirty = False
        self.app.close()
        self.tmp.cleanup()

    def test_navigation_and_restart_settings(self):
        for m in MODES:
            self.app.switch(m)
            self.root.update()
            self.assertTrue(self.app.content.winfo_ismapped())
        self.app.pref_vars["language"].set("Français")
        self.app.apply_settings()
        self.assertEqual(self.app.t("Save"), "Enregistrer")
        self.assertTrue(self.app.file.exists())

    def test_interval_fields_roundtrip_and_invalid_units(self):
        for var, value in zip(self.app.time_parts, ("1", "2", "3", "4")):
            var.set(value)
        self.assertEqual(self.app.get_target().interval, 3723004)
        self.app.time_parts[1].set("60")
        with self.assertRaises(ValueError):
            self.app.get_target()
        self.app.fields["interval"].set("10")
        self.assertEqual([v.get() for v in self.app.time_parts], ["0", "0", "0", "10"])

    def test_offset_toggle_and_hold_control(self):
        self.app.use_jitter.set(True)
        self.app.jitter_amount.set("7")
        self.assertEqual(self.app.get_target().jitter, 7)
        self.app.use_jitter.set(False)
        self.app.jitter_state()
        self.assertEqual(self.app.get_target().jitter, 0)
        self.app.fields["action"].set("hold")
        self.app.hold_state()
        self.assertEqual(self.app.holdrow.winfo_manager(), "pack")

    def test_history_filters_and_preserves_other_modes(self):
        self.app.start_log("Single")
        self.app.end_log("Finished", "1 cycle")
        self.app.switch("Multi-target")
        self.app.start_log("2 points")
        self.app.end_log("Stopped", "1 cycle")
        self.app.set_tab("Recent runs")
        with patch("main.messagebox.askyesno", return_value=True):
            self.app.clear_runs()
        self.assertEqual([r["mode"] for r in self.app.history], ["Single click"])
        from model import read_json

        self.assertEqual(read_json(self.app.history_path), self.app.history)

    def test_recent_runs_includes_failed_start(self):
        self.app.switch("Multi-target")
        with patch("main.messagebox.showerror"):
            self.app.guard(self.app.start)
        self.assertEqual(self.app.history[0]["result"], "Failed")
        self.assertEqual(self.app.state, "idle")

    def test_responsive_cards_and_point_map(self):
        from tkinter import Canvas

        def descendants(w):
            for child in w.winfo_children():
                yield child
                yield from descendants(child)

        self.root.geometry("375x590")
        self.root.update()
        self.assertGreater(
            self.app.content.winfo_reqheight(), self.app.canvas.winfo_height()
        )
        self.app.switch("Multi-target")
        self.root.update()
        canvas = next(
            w
            for w in descendants(self.app.content)
            if isinstance(w, Canvas) and w.cget("cursor") == "crosshair"
        )
        canvas.event_generate(
            "<Button-1>", x=canvas.winfo_width() // 2, y=canvas.winfo_height() // 2
        )
        self.root.update()
        self.assertEqual(len(self.app.targets), 1)
        self.assertEqual(len(self.app.tree.get_children()), 1)

    def test_size_matrix_all_pages_preserve_navigation_and_actions(self):
        geometry = (
            (240, 160),
            (320, 568),
            (390, 740),
            (540, 540),
            (740, 390),
            (1200, 270),
            (1070, 716),
        )
        for mode in (*MODES, "Help"):
            self.app.switch(mode)
            for width, height in geometry:
                with self.subTest(mode=mode, w=width, h=height):
                    self.root.geometry(f"{width}x{height}")
                    self.root.update()
                    self.assertEqual(
                        (self.root.winfo_width(), self.root.winfo_height()),
                        (width, height),
                    )
                    self.assertTrue(self.app.view_button.winfo_ismapped())
                    self.assertGreater(self.app.canvas.winfo_height(), 18)
                    if self.app.stop_button is not None:
                        stop = self.app.stop_button
                        self.assertTrue(stop.winfo_ismapped())
                        self.assertLessEqual(
                            stop.winfo_rooty() + stop.winfo_height(),
                            self.root.winfo_rooty() + height,
                        )
                    if width <= 390:
                        self.assertFalse(self.app.sidebar.winfo_ismapped())
                        self.assertGreater(self.app.view_menu.index("end"), 4)
                    if width == 1070:
                        self.assertTrue(self.app.sidebar.winfo_ismapped())

    def test_presets_rotation_preserve_unapplied_settings(self):
        self.app.switch("Settings")
        self.app.pref_vars["delay"].set("7.25")
        self.app.change_view("Portrait")
        self.root.update()
        portrait = self.root.winfo_width(), self.root.winfo_height()
        self.assertLess(*portrait)
        self.app.change_view("Rotate window")
        self.root.update()
        self.assertEqual(
            (self.root.winfo_width(), self.root.winfo_height()), portrait[::-1]
        )
        self.assertEqual(self.app.pref_vars["delay"].get(), "7.25")
        self.app.change_view("Desktop")
        self.root.update()
        self.assertTrue(self.app.sidebar.winfo_ismapped())

    def test_active_job_survives_orientation_change(self):
        self.app.settings["delay"] = "10"
        self.app.start()
        worker = self.app.worker
        for preset in ("Portrait", "Landscape", "Desktop"):
            self.app.change_view(preset)
            self.root.update()
            self.assertIs(self.app.worker, worker)
            self.assertFalse(self.app.stop_flag.is_set())
            self.assertTrue(self.app.stop_button.winfo_ismapped())
            self.assertFalse(self.app.stop_button.instate(["disabled"]))
        self.app.stop_button.invoke()
        until = time.monotonic() + 2
        while self.app.state != "idle" and time.monotonic() < until:
            self.root.update()
        self.assertEqual(self.app.state, "idle")

    def test_recorder_arm_cancel(self):
        self.app.switch("Recorder")
        self.app.begin_record()
        self.assertEqual(self.app.state, "arming_record")
        self.app.stop()
        self.assertEqual(self.app.state, "idle")

    def test_hotkey_while_tcl_dispatches_windows_messages(self):
        self.app.settings["delay"] = "10"
        hwnd = ctypes.c_void_p(self.app.hotkeys.hwnd)
        for name, expect in (("toggle", "playing"), ("stop", "idle")):
            key_id, _ = self.app.hotkeys.ids[name]
            self.assertTrue(ctypes.windll.user32.PostMessageW(hwnd, 0x312, key_id, 0))
            deadline = time.monotonic() + 2
            while self.app.state != expect and time.monotonic() < deadline:
                self.root.update()
            self.assertEqual(self.app.state, expect)

    def test_play_cancel_restart(self):
        self.app.start()
        self.app.stop()
        until = time.monotonic() + 2
        while self.app.state != "idle" and time.monotonic() < until:
            self.root.update()
        self.assertEqual(self.app.state, "idle")
        self.app.start()
        self.app.stop()
        while self.app.state != "idle":
            self.root.update()


if __name__ == "__main__":
    dpi_aware()
    unittest.main(verbosity=2)
