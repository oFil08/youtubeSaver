import tkinter as tk
from tkinter import ttk
from pathlib import Path
import os
import sys



def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

def open_progress_window(root, cancel_callback):
    window = tk.Toplevel(root)
    window.title("Downloading")
    window.iconbitmap(resource_path("res/icon.ico"))
    window.geometry("350x155")
    window.resizable(False, False)
    window.transient(root)

    window.update_idletasks()

    x = root.winfo_rootx() + (
        root.winfo_width() - window.winfo_width()
    ) // 2

    y = root.winfo_rooty() + (
        root.winfo_height() - window.winfo_height()
    ) // 2

    window.geometry(f"+{x}+{y}")

    progress_label = ttk.Label(
        window,
        text="Downloading... 0.0%"
    )
    progress_label.pack(pady=(15, 5))

    progress_bar = ttk.Progressbar(
        window,
        orient="horizontal",
        mode="determinate",
        maximum=100,
        length=300
    )
    progress_bar.pack(padx=20, pady=10)

    cancel_button = ttk.Button(
        window,
        text="Cancel Download",
        command=cancel_callback
    )
    cancel_button.pack(pady=(0, 10))

    window.grab_set()

    return window, progress_bar, progress_label, cancel_button
