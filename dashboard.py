"""Shared visual controls for the Windows dashboard."""

from pathlib import Path
import tkinter as tk
from tkinter import font, ttk

from PIL import Image, ImageDraw, ImageTk, ImageOps

DARK = ("#0d0d0e","#131314","#1c1c1e","#28282b","#404044","#f6f6f7","#b5b5ba","#eeeeef","#fafafa","#343438")
LIGHT = ("#ffffff","#f0f0f1","#fafafa","#ededee","#c3c3c6","#18181a","#515156","#252528","#151517","#dedee1")
NAV, BG, CARD, INPUT, LINE, TEXT, MUTED, BLUE, ACCENT, ACTIVE = DARK
FONT = "Segoe UI"

def theme(root, light=False):
    global FONT, NAV, BG, CARD, INPUT, LINE, TEXT, MUTED, BLUE, ACCENT, ACTIVE
    NAV, BG, CARD, INPUT, LINE, TEXT, MUTED, BLUE, ACCENT, ACTIVE = LIGHT if light else DARK
    families = {x.lower() for x in font.families(root)}
    FONT = next(
        (f for f in ("Segoe UI", "Open Sans", "DejaVu Sans") if f.lower() in families),
        "Arial",
    )
    root.option_add("*Font", (FONT, 10))
    root.option_add("*TCombobox*Listbox.background", INPUT)
    root.option_add("*TCombobox*Listbox.foreground", TEXT)
    root.option_add("*TCombobox*Listbox.selectBackground", ACTIVE)
    s = ttk.Style(root)
    s.theme_use("clam")
    s.configure(
        ".",
        font=(FONT, 10),
        background=BG,
        foreground=TEXT,
        bordercolor=LINE,
        lightcolor=LINE,
        darkcolor=LINE,
        focuscolor=BLUE,
    )
    s.configure("Card.TFrame", background=CARD)
    s.configure("Card.TLabel", background=CARD)
    s.configure("Section.TLabel", background=CARD, font=(FONT, 12, "bold"))
    s.configure("Field.TLabel", background=CARD, foreground=MUTED, font=(FONT, 9))
    s.configure(
        "TButton",
        background=INPUT,
        padding=(9, 6),
        width=0,
        relief="flat",
        lightcolor=INPUT,
        darkcolor=INPUT,
    )
    s.map(
        "TButton",
        background=[("disabled", CARD), ("active", ACTIVE)],
        foreground=[("disabled", MUTED)],
    )
    s.configure(
        "Primary.TButton",
        background=BLUE,
        foreground=NAV,
        lightcolor=BLUE,
        darkcolor=BLUE,
        bordercolor=BLUE,
        padding=(16, 9),
        font=(FONT, 10, "bold"),
    )
    s.map(
        "Primary.TButton",
        background=[("disabled", INPUT), ("active", ACCENT)],
        foreground=[("disabled", MUTED), ("!disabled", NAV)],
    )
    for name in ("TEntry", "TCombobox"):
        s.configure(
            name,
            fieldbackground=INPUT,
            foreground=TEXT,
            insertcolor=TEXT,
            arrowcolor=TEXT,
            padding=(7, 5),
        )
        s.map(
            name,
            fieldbackground=[("disabled", CARD), ("readonly", INPUT)],
            foreground=[("disabled", MUTED), ("readonly", TEXT)],
            bordercolor=[("focus", BLUE)],
        )
    for name in ("TRadiobutton", "TCheckbutton"):
        s.configure(
            name,
            background=CARD,
            indicatorbackground=INPUT,
            indicatorforeground=BLUE,
            indicatordiameter=14,
            padding=2,
        )
        s.map(
            name,
            background=[("active", CARD)],
            indicatorbackground=[("selected", BLUE)],
            indicatorforeground=[("selected", NAV)],
        )
    s.layout(
        "Segment.TRadiobutton",
        [
            (
                "Radiobutton.padding",
                {
                    "sticky": "nswe",
                    "children": [("Radiobutton.label", {"sticky": "nswe"})],
                },
            )
        ],
    )
    s.configure(
        "Segment.TRadiobutton",
        background=INPUT,
        anchor="center",
        padding=(5, 6),
        font=(FONT, 9, "bold"),
    )
    s.map(
        "Segment.TRadiobutton",
        background=[("selected", BLUE), ("active", ACTIVE)],
        foreground=[("selected", NAV), ("disabled", MUTED)],
    )
    s.configure(
        "Treeview", rowheight=28, background=CARD, fieldbackground=CARD, borderwidth=0
    )
    s.configure("Treeview.Heading", background=INPUT, padding=6, font=(FONT, 9, "bold"))
    s.map(
        "Treeview", background=[("selected", ACTIVE)], foreground=[("selected", ACCENT)]
    )
    s.configure(
        "Vertical.TScrollbar",
        background=LINE,
        troughcolor=BG,
        borderwidth=0,
        arrowsize=9,
        arrowcolor=MUTED,
    )
    return FONT


def icon(master, name, size=20, color=None, tile=None):
    """Render the same line icons at sidebar, heading and card sizes."""
    color = color or BLUE
    ratio = 4
    im = Image.new("RGBA", (24 * ratio, 24 * ratio))
    d = ImageDraw.Draw(im)

    def coords(points):
        return tuple(round(x * ratio) for x in points)

    def line(*points):
        d.line(coords(points), fill=color, width=2 * ratio, joint="curve")

    def circle(x, y, r, fill=None):
        d.ellipse(
            coords((x - r, y - r, x + r, y + r)),
            outline=color,
            fill=fill,
            width=round(1.7 * ratio),
        )

    def rect(points, radius=2):
        d.rounded_rectangle(
            coords(points), radius=ratio * radius, outline=color, width=2 * ratio
        )

    if name == "sun":
        circle(12,12,4)
        for ray in ((12,1,12,4),(12,20,12,23),(1,12,4,12),(20,12,23,12),(4,4,6,6),(18,18,20,20),(4,20,6,18),(18,6,20,4)):
            line(*ray)
    elif name == "moon":
        d.ellipse(coords((3,3,21,21)), fill=color)
        d.ellipse(coords((9,0,23,15)), fill=(0,0,0,0))
    elif name == "cursor":
        line(5, 3, 19, 13, 13, 14, 16, 20, 13, 22, 10, 15, 6, 19, 5, 3)
    elif name == "targets":
        line(6, 6, 18, 10, 9, 19)
        for x, y in ((6, 6), (18, 10), (9, 19)):
            circle(x, y, 2.6, tile or NAV)
    elif name == "record":
        circle(12, 12, 9)
        circle(12, 12, 3, color)
    elif name == "settings":
        circle(12, 12, 7)
        circle(12, 12, 2.6)
        for a in (
            (12, 2, 12, 5),
            (12, 19, 12, 22),
            (2, 12, 5, 12),
            (19, 12, 22, 12),
            (5, 5, 7, 7),
            (17, 17, 19, 19),
            (5, 19, 7, 17),
            (17, 7, 19, 5),
        ):
            line(*a)
    elif name == "time":
        circle(12, 12, 8.6)
        line(12, 6, 12, 12, 16, 14)
    elif name == "repeat":
        line(4, 11, 4, 8, 7, 5, 19, 5, 16, 2)
        line(19, 5, 16, 8)
        line(20, 13, 20, 16, 17, 19, 5, 19, 8, 22)
        line(5, 19, 8, 16)
    elif name == "mouse":
        rect((5, 2, 19, 22), 6)
        line(12, 3, 12, 9)
    elif name == "point":
        circle(12, 12, 7)
        circle(12, 12, 2, color)
        for a in ((12, 1, 12, 6), (12, 18, 12, 23), (1, 12, 6, 12), (18, 12, 23, 12)):
            line(*a)
    elif name == "help":
        circle(12, 12, 9)
        line(9, 9, 10, 7, 14, 7, 15, 9, 15, 10, 12, 13, 12, 14)
        circle(12, 17, 0.8, color)
    elif name == "keys":
        rect((2, 5, 22, 19))
        line(6, 10, 8, 10)
        line(11, 10, 13, 10)
        line(16, 10, 18, 10)
        line(8, 14, 16, 14)
    elif name == "sliders":
        line(3, 7, 21, 7)
        line(3, 17, 21, 17)
        circle(9, 7, 2.5, tile or BG)
        circle(15, 17, 2.5, tile or BG)
    elif name == "play":
        d.polygon(coords((6, 3, 21, 12, 6, 21)), fill=color)
    elif name == "window":
        rect((2, 4, 22, 20))
        line(3, 9, 21, 9)
    elif name == "file":
        line(6, 2, 15, 2, 19, 6, 19, 22, 6, 22, 6, 2)
        line(9, 12, 16, 12)
        line(9, 16, 15, 16)
    else:
        circle(12, 12, 8)
    im = im.resize((size, size), Image.Resampling.LANCZOS)
    if tile:
        pad = max(4, size // 3)
        tiled = Image.new("RGBA", (size + 2 * pad, size + 2 * pad))
        ImageDraw.Draw(tiled).rounded_rectangle(
            (0, 0, tiled.width - 1, tiled.height - 1), radius=6, fill=tile
        )
        tiled.alpha_composite(im, (pad, pad))
        im = tiled
    return ImageTk.PhotoImage(im, master=master)


def pict(widget, name, **kw):
    image = icon(widget, name, **kw)
    widget.configure(image=image)
    widget.icon_image = image


def label(parent, text, fg=None, bg=None, size=10, bold=False, **kw):
    return tk.Label(
        parent,
        text=text,
        fg=fg or TEXT,
        bg=bg or CARD,
        font=(FONT, size, "bold" if bold else "normal"),
        anchor="w",
        justify="left",
        bd=0,
        **kw,
    )


def card(parent, title, symbol, subtitle=None):
    outer = tk.Frame(parent, bg=BG)
    surface = tk.Canvas(outer, bg=BG, highlightthickness=0, bd=0)
    surface.place(x=0, y=0, relwidth=1, relheight=1)

    def round_panel(event):
        w, h = event.width - 1, event.height - 1
        r = min(9, w / 2, h / 2)
        surface.delete("panel")
        surface.create_polygon(
            r,
            1,
            w - r,
            1,
            w,
            1,
            w,
            r,
            w,
            h - r,
            w,
            h,
            w - r,
            h,
            r,
            h,
            1,
            h,
            1,
            h - r,
            1,
            r,
            1,
            1,
            smooth=True,
            fill=CARD,
            outline=LINE,
            tags="panel",
        )

    surface.bind("<Configure>", round_panel)
    inset = tk.Frame(outer, bg=CARD)
    inset.pack(fill="both", expand=True, padx=16, pady=14)
    head = tk.Frame(inset, bg=CARD)
    head.pack(fill="x", pady=(0, 7))
    mark = label(head, "")
    pict(mark, symbol, size=17, tile=ACTIVE)
    mark.pack(side="left", padx=(0, 9))
    label(head, title, size=12, bold=True).pack(side="left", fill="x", expand=True)
    if subtitle:
        wrap_text(label(inset, subtitle, fg=MUTED, size=9)).pack(fill="x", pady=(0, 8))
    return outer, inset


def cards(parent, panels):
    """Keep two equal columns on wide windows and stack on smaller ones."""
    last = [None]

    def layout(e):
        cols = min(len(panels), max(1, int(e.width / (325 * scale(parent)))))
        if last[0] == cols:
            return
        last[0] = cols
        for c in range(len(panels)):
            parent.grid_columnconfigure(
                c, weight=int(c < cols), uniform="cards" if c < cols else ""
            )
        for i, w in enumerate(panels):
            w.grid(
                row=i // cols,
                column=i % cols,
                sticky="nsew",
                padx=(0, 10 if i % cols < cols - 1 else 0),
                pady=(0, 10),
            )

    parent.bind("<Configure>", layout)
    for i, w in enumerate(panels):
        w.grid(row=i, column=0, sticky="ew")


def segment(parent, var, options, tr, command=None):
    row = tk.Frame(parent, bg=LINE, padx=1, pady=1)
    row.pack(fill="x", pady=(3, 8))
    for i, val in enumerate(options):
        b = ttk.Radiobutton(
            row,
            text=tr(val),
            value=val,
            variable=var,
            command=command,
            style="Segment.TRadiobutton",
        )
        b.grid(row=0, column=i, sticky="ew", padx=(int(i > 0), 0))
        row.columnconfigure(i, weight=1, uniform="option")
    flow_fields(
        row,
        minimum=max(
            46, max(b.winfo_reqwidth() for b in row.winfo_children()) / scale(row)
        ),
    )
    return row


def scale(widget):
    return max(0.75, widget.winfo_fpixels("1i") / 96)


def wrap_controls(row):
    """Wrap a toolbar without replacing its buttons or their keyboard focus."""
    children = row.winfo_children()
    for child in children:
        child.pack_forget()

    def layout(event):
        available = max(1, event.width)
        x = y = line_height = 0
        for child in children:
            width = min(available, child.winfo_reqwidth())
            height = child.winfo_reqheight()
            if x and x + width > available:
                x = 0
                y += line_height + 4
                line_height = 0
            child.place(x=x, y=y, width=width, height=height)
            x += width + 5
            line_height = max(line_height, height)
        needed = y + line_height
        if int(row.cget("height") or 0) != needed:
            row.configure(height=needed)

    row.bind("<Configure>", layout, add="+")


def flow_fields(row, minimum=96):
    boxes = row.winfo_children()
    last = [0]

    def layout(event):
        cols = max(1, min(len(boxes), int(event.width / (minimum * scale(row)))))
        if cols == last[0]:
            return
        for col in range(len(boxes)):
            row.columnconfigure(
                col, weight=int(col < cols), uniform="fields" if col < cols else ""
            )
        for i, box in enumerate(boxes):
            box.grid(row=i // cols, column=i % cols, sticky="ew", padx=(0, 4), pady=2)
        last[0] = cols

    row.bind("<Configure>", layout, add="+")


def wrap_text(widget):
    def fit(event):
        width = max(16, event.width - 4)
        if int(widget.cget("wraplength") or 0) != width:
            widget.configure(wraplength=width)

    widget.bind("<Configure>", fit, add="+")
    return widget


def scroll_area(parent, padding=8, floor=285):
    frame = ttk.Frame(parent)
    frame.pack(fill="both", expand=True)
    frame.columnconfigure(0, weight=1)
    frame.rowconfigure(0, weight=1)
    canvas = tk.Canvas(frame, bg=BG, bd=0, highlightthickness=0, width=1, height=1)
    canvas.grid(row=0, column=0, sticky="nsew")
    for axis, rc, sticky in (("y", (0, 1), "ns"), ("x", (1, 0), "ew")):
        bar = ttk.Scrollbar(
            frame,
            orient="vertical" if axis == "y" else "horizontal",
            command=getattr(canvas, axis + "view"),
        )
        bar.grid(row=rc[0], column=rc[1], sticky=sticky)

        def sync(first, last, b=bar):
            b.set(first, last)
            if float(first) <= 0 and float(last) >= 1:
                b.grid_remove()
            else:
                b.grid()

        canvas.configure(**{axis + "scrollcommand": sync})
    content = ttk.Frame(canvas, padding=padding)
    item = canvas.create_window(0, 0, window=content, anchor="nw")
    canvas.bind(
        "<Configure>",
        lambda e: canvas.itemconfigure(
            item, width=max(e.width, round(floor * scale(canvas)))
        ),
    )
    content.bind(
        "<Configure>", lambda _: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    def reveal(e):
        w = e.widget
        if not isinstance(w, tk.Misc) or not str(w).startswith(str(content) + "."):
            return
        for view, move, sz, pos, total in (
            (
                canvas.yview,
                canvas.yview_moveto,
                w.winfo_height(),
                w.winfo_rooty() - content.winfo_rooty(),
                content.winfo_height(),
            ),
            (
                canvas.xview,
                canvas.xview_moveto,
                w.winfo_width(),
                w.winfo_rootx() - content.winfo_rootx(),
                content.winfo_width(),
            ),
        ):
            if total < 2:
                continue
            start, end = view()
            if pos < start * total:
                move(max(0, (pos - 4) / total))
            elif pos + sz > end * total:
                move(min(1, (pos + sz + 4) / total - (end - start)))

    # The page is rebuilt when the mode changes. Scope these focus handlers to
    # its widgets so stale bindings cannot survive the page.
    def wire(widget):
        widget.bind("<FocusIn>", reveal, add="+")
        for child in widget.winfo_children():
            wire(child)

    content.bind("<Map>", lambda _: wire(content))
    return canvas, content

def brand_image(widget, light):
    with Image.open(Path(__file__).with_name("app_icon.ico")) as icon:
        image = icon.convert("RGBA").resize((38,38), Image.Resampling.LANCZOS)
    if light:
        alpha = image.getchannel("A")
        image = ImageOps.invert(image.convert("RGB"))
        image.putalpha(alpha)
    widget.icon_image = ImageTk.PhotoImage(image, master=widget)
    widget.configure(image=widget.icon_image)

def gradient(parent):
    canvas = tk.Canvas(parent, highlightthickness=0, height=4, bd=0)
    canvas.place(x=0, y=0, relwidth=1)
    def paint(event):
        canvas.delete("all")
        start, end = int(NAV[1:3],16), int(LINE[1:3],16)
        for i in range(64):
            shade = round(start+(end-start)*i/63)
            canvas.create_rectangle(event.width*i/64, 0, event.width*(i+1)/64+1, 4,
                                    fill=f"#{shade:02x}{shade:02x}{shade:02x}", outline="")
    canvas.bind("<Configure>",paint)
