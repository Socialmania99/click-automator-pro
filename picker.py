"""A zoomable snapshot keeps click targets selectable on every monitor."""

import tkinter as tk
from tkinter import ttk

from PIL import Image, ImageGrab, ImageTk
from windows import desktop


def pick_points(root, existing, many, tr=lambda s: s):
    root.withdraw()
    root.update()
    try:
        root.after(160)  # let the compositor remove the dashboard from the snapshot
        shot = ImageGrab.grab(all_screens=True).convert("RGB")
    finally:
        root.deiconify()
    left, top, width, height = desktop()
    if shot.size != (width, height):
        raise ValueError("Desktop geometry changed. Open the picker again.")
    dlg = tk.Toplevel(root)
    dlg.transient(root)
    dlg.title(tr("Pick on screen"))
    dlg.geometry(
        f"{min(root.winfo_screenwidth() - 40, root.winfo_width(), 980)}x{min(root.winfo_screenheight() - 100, root.winfo_height(), 680)}"
    )
    bar = ttk.Frame(dlg, padding=10)
    bar.pack(side="bottom", fill="x")
    label = tk.StringVar(value=tr("Click to place • Wheel to zoom • Right-drag to pan"))
    hint = ttk.Label(bar, textvariable=label)
    hint.pack(fill="x", pady=(0, 4))
    hint.bind(
        "<Configure>",
        lambda e: (
            hint.configure(wraplength=max(20, e.width - 4))
            if int(hint.cget("wraplength") or 0) != max(20, e.width - 4)
            else None
        ),
    )
    dlg.minsize(230, 150)
    canvas = tk.Canvas(dlg, bg="#101b27", highlightthickness=0, cursor="crosshair")
    canvas.pack(fill="both", expand=True)
    points, output = [], []
    scale = 1
    ox = oy = 0
    drag = None

    def draw():
        w, h = max(1, canvas.winfo_width()), max(1, canvas.winfo_height())
        frame = shot.transform(
            (w, h),
            Image.Transform.AFFINE,
            (1 / scale, 0, -ox / scale, 0, 1 / scale, -oy / scale),
            resample=Image.Resampling.NEAREST,
            fillcolor="#101b27",
        )
        canvas.photo = ImageTk.PhotoImage(frame)
        canvas.delete("all")
        canvas.create_image(0, 0, anchor="nw", image=canvas.photo)
        for i, (x, y) in enumerate([*existing, *points], 1):
            px, py = (x - left) * scale + ox, (y - top) * scale + oy
            if -12 <= px <= w + 12 and -12 <= py <= h + 12:
                canvas.create_oval(
                    px - 10,
                    py - 10,
                    px + 10,
                    py + 10,
                    fill="#267eca",
                    outline="white",
                    width=2,
                )
                canvas.create_text(
                    px, py, text=str(i), fill="white", font=("Segoe UI", 8, "bold")
                )

    def fit(_=None):
        nonlocal scale, ox, oy
        w, h = canvas.winfo_width(), canvas.winfo_height()
        scale = max(0.005, min(w / width, h / height))
        ox, oy = (w - width * scale) / 2, (h - height * scale) / 2
        draw()

    def zoom(e):
        nonlocal scale, ox, oy
        new = max(0.005, min(16, scale * (1.3 if e.delta > 0 else 1 / 1.3)))
        ratio = new / scale
        ox, oy = e.x - (e.x - ox) * ratio, e.y - (e.y - oy) * ratio
        scale = new
        draw()

    def pan(e):
        nonlocal ox, oy, drag
        if drag:
            ox += e.x - drag[0]
            oy += e.y - drag[1]
            draw()
        drag = (e.x, e.y)

    def begin(e):
        nonlocal drag
        drag = (e.x, e.y)

    def place(e):
        x, y = int((e.x - ox) // scale), int((e.y - oy) // scale)
        if 0 <= x < width and 0 <= y < height:
            if not many:
                points.clear()
            points.append((left + x, top + y))
            label.set(f"{tr('Selected')}  {left + x}, {top + y}   ·   {len(points)}")
            draw()

    def finish():
        output.extend(points)
        dlg.destroy()

    def undo():
        if points:
            points.pop()
            label.set(tr("Click to place • Wheel to zoom • Right-drag to pan"))
            draw()

    ttk.Button(bar, text=tr("Use points"), command=finish).pack(side="right")
    ttk.Button(bar, text=tr("Undo"), command=undo).pack(side="right", padx=4)
    canvas.bind("<Configure>", fit)
    canvas.bind("<MouseWheel>", zoom)
    canvas.bind("<Button-1>", place)
    canvas.bind("<Button-3>", begin)
    canvas.bind("<B3-Motion>", pan)
    dlg.bind("<Escape>", lambda _: dlg.destroy())
    dlg.bind("<Return>", lambda _: finish())
    dlg.wait_visibility()
    dlg.grab_set()
    canvas.focus_set()
    root.wait_window(dlg)
    return output
