import tkinter as tk
from tkinter import ttk, filedialog
from pathlib import Path
import os
import sys

from handlers import downloadBtnHandler



def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

# Main window
root = tk.Tk()
root.title("YouTube Downloader")
root.iconbitmap(resource_path("res/icon.ico"))
root.geometry("550x410")
root.minsize(550, 410)


# Theme
style = ttk.Style()
style.theme_use("clam")

style.configure(
    "TButton",
    padding=6
)

style.configure(
    "TLabel",
    font=("Segoe UI", 10)
)


# Main frame
main = ttk.Frame(root, padding=15)
main.pack(fill="both", expand=True)


# Header
header = ttk.Label(
    main,
    text="YouTube Downloader",
    font=("Segoe UI", 18, "bold")
)
header.pack(pady=(0, 15))


# URL entry
url_label = ttk.Label(main, text="YouTube URL:")
url_label.pack(anchor="w")

url_entry = ttk.Entry(main)
url_entry.pack(fill="x", pady=(3, 10))


# Format and quality options
options = ttk.Frame(main)
options.pack(fill="x", pady=5)

options.columnconfigure(0, weight=1)
options.columnconfigure(1, weight=1)


# Format
format_label = ttk.Label(
    options,
    text="Format:"
)
format_label.grid(row=0, column=0, sticky="w")

format_var = tk.StringVar(value="Video")

format_combo = ttk.Combobox(
    options,
    textvariable=format_var,
    values=["Video", "Audio"],
    state="readonly"
)
format_combo.grid(
    row=1,
    column=0,
    sticky="ew",
    padx=(0, 10),
    pady=3
)


# Quality
quality_label = ttk.Label(
    options,
    text="Quality:"
)
quality_label.grid(row=0, column=1, sticky="w")

quality_var = tk.StringVar(value="Best")

quality_combo = ttk.Combobox(
    options,
    textvariable=quality_var,
    values=[
        "Best",
        "2160p",
        "1440p",
        "1080p",
        "720p",
        "480p",
        "360p"
    ],
    state="readonly"
)
quality_combo.grid(
    row=1,
    column=1,
    sticky="ew",
    pady=3
)


# File name - separate frame using pack
name_frame = ttk.Frame(main)
name_frame.pack(fill="x", pady=5)

name_label = ttk.Label(
    name_frame,
    text="File name:"
)
name_label.pack(anchor="w")

name_entry = ttk.Entry(name_frame)
name_entry.pack(fill="x", pady=3)

name_entry.insert(0, "My Download")


# Output folder - separate frame using pack
output_frame = ttk.Frame(main)
output_frame.pack(fill="x", pady=5)

output_label = ttk.Label(
    output_frame,
    text="Save location:"
)
output_label.pack(anchor="w")


# Output entry and Browse button
output_row = ttk.Frame(output_frame)
output_row.pack(fill="x", pady=3)

output_entry = ttk.Entry(output_row)
output_entry.pack(
    side="left",
    fill="x",
    expand=True,
    padx=(0, 5)
)

output_entry.insert(
    0,
    str(Path.home() / "Downloads")
)


def browse_folder():
    folder = filedialog.askdirectory(
        title="Select download location",
        initialdir=output_entry.get()
    )

    if folder:
        output_entry.delete(0, tk.END)
        output_entry.insert(0, folder)


browse_btn = ttk.Button(
    output_row,
    text="Browse",
    command=browse_folder
)
browse_btn.pack(side="right")


# Download button
download_btn = ttk.Button(
    main,
    text="Download",
    command=lambda: downloadBtnHandler.handle(
        root,
        url_entry,
        output_entry,
        quality_var,
        format_var,
        name_entry,
        download_btn
    )
)

download_btn.pack(
    fill="x",
    pady=10,
    ipady=5
)


# Start application
root.mainloop()
