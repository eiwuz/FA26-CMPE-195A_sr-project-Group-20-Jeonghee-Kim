"""Application entry point for the StringSense tuner."""

import tkinter as tk

from gui import TunerApp


def main():
    root = tk.Tk()
    app = TunerApp(root)
    root.bind("<Configure>", lambda _event: app.redraw_gauge())
    root.protocol("WM_DELETE_WINDOW", lambda: (app.stop(), root.destroy()))
    root.mainloop()


if __name__ == "__main__":
    main()
