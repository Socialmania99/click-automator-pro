"""Click Automator Pro v2.0 for Linux X11."""
import ctypes as C
import os
import tkinter as tk
from tkinter import ttk, messagebox

def main():
    root = tk.Tk()
    root.title("Click Automator Pro v2.0")
    if os.getenv("XDG_SESSION_TYPE") == "wayland":
        messagebox.showerror("Desktop session", "Log in with an X11 session to automate desktop input.")
        return
    x = C.CDLL("libX11.so.6")
    xt = C.CDLL("libXtst.so.6")
    ptr, i, u, l = C.c_void_p, C.c_int, C.c_uint, C.c_ulong
    x.XOpenDisplay.argtypes = [C.c_char_p]
    x.XOpenDisplay.restype = ptr
    d = x.XOpenDisplay(None)
    if not d:
        raise RuntimeError("X11 display unavailable")
    x.XKeysymToKeycode.argtypes = [ptr, l]
    x.XQueryKeymap.argtypes = [ptr, C.c_char_p]
    x.XFlush.argtypes = [ptr]
    xt.XTestFakeMotionEvent.argtypes = [ptr, i, i, i, l]
    xt.XTestFakeButtonEvent.argtypes = [ptr, u, i, l]
    code = x.XKeysymToKeycode(d, 0xffc3)  # F6
    panel = ttk.Frame(root, padding=20)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="Automation desk", font=("Sans", 22, "bold")).pack(anchor="w")
    ttk.Label(panel, text="Linux X11   /   Stop anywhere with F6").pack(anchor="w")
    values = {}
    for title, default in [("Interval (ms)", "500"), ("Cycles (0 = continuous)", "1"), ("Start delay (ms)", "1500")]:
        ttk.Label(panel, text=title).pack(anchor="w", pady=(8, 0))
        entry = ttk.Entry(panel)
        entry.insert(0, default)
        entry.pack(fill="x")
        values[title] = entry
    button = tk.StringVar(value="Left")
    ttk.Combobox(panel, state="readonly", textvariable=button, values=("Left","Middle","Right")).pack(fill="x", pady=6)
    points = []
    listing = tk.Listbox(panel, height=4)
    listing.pack(fill="x")
    status = tk.StringVar(value="Empty sequence follows the live pointer.")
    ttk.Label(panel, textvariable=status).pack(anchor="w", pady=6)
    pending = None
    def stop():
        nonlocal pending
        if pending is not None:
            root.after_cancel(pending)
            pending = None
            status.set("Stopped")
    def pick():
        nonlocal pending
        stop()
        status.set("Move the pointer to a target within 2 seconds")
        def take():
            nonlocal pending
            pending = None
            points.append(root.winfo_pointerxy())
            listing.insert("end", str(len(points)) + ".   " + str(points[-1]))
            status.set("Target added")
        pending = root.after(2000, take)
    def clear():
        stop()
        points.clear()
        listing.delete(0,"end")
        status.set("Following live pointer")
    def start():
        nonlocal pending
        stop()
        try:
            interval, cycles, delay = [int(v.get()) for v in values.values()]
            if not (10 <= interval <= 86400000 and 0 <= cycles <= 1000000 and 0 <= delay <= 60000):
                raise ValueError()
        except ValueError:
            messagebox.showerror("Run settings","Use 10–86400000 ms, 0–1000000 cycles and 0–60000 ms start delay.")
            return
        sequence = list(points) or [None]
        btn = ("Left","Middle","Right").index(button.get())+1
        count = 0
        def step():
            nonlocal count,pending
            pos = sequence[count % len(sequence)]
            if pos:
                xt.XTestFakeMotionEvent(d,-1,*pos,0)
            for down in (1,0):
                xt.XTestFakeButtonEvent(d,btn,down,0)
            x.XFlush(d)
            count+=1
            if cycles and count >= cycles*len(sequence):
                pending=None
                status.set(f"Completed · {count} clicks")
            else:
                status.set(f"Running · {count} clicks")
                pending=root.after(interval,step)
        status.set("Starting · F6 stops")
        pending=root.after(delay,step)
    for title, fn in [("Pick point in 2 seconds",pick),("Clear points",clear),("Start sequence",start),("Stop",stop)]:
        ttk.Button(panel,text=title,command=fn).pack(fill="x",pady=2)
    def poll():
        keys=C.create_string_buffer(32)
        x.XQueryKeymap(d,keys)
        if keys.raw[code//8] & (1 << (code%8)):
            stop()
        root.after(30,poll)
    poll()
    root.mainloop()

if __name__ == "__main__":
    main()
