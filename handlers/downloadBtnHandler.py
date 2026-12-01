import threading
from tkinter import messagebox

from handlers.downloadHandler import DownloadCancelled, start_download
from handlers.downloadHandler import finish_download
from handlers.openProgressWindow import open_progress_window


def handle(
    root,
    url_entry,
    output_entry,
    quality_var,
    format_var,
    name_entry,
    download_btn
):
    # Get values from the interface
    url = url_entry.get().strip()
    path = output_entry.get().strip()
    quality = quality_var.get()
    format_type = format_var.get()
    file_name = name_entry.get().strip()

    # Validate inputs
    if not url:
        messagebox.showwarning(
            "Missing URL",
            "Please enter a YouTube URL.",
            parent=root
        )
        return

    if not path:
        messagebox.showwarning(
            "Missing location",
            "Please select a save location.",
            parent=root
        )
        return

    # Disable button while downloading
    download_btn.config(state="disabled")

    cancel_event = threading.Event()

    def cancel_download():
        cancel_event.set()
        cancel_button.config(
            state="disabled",
            text="Cancelling..."
        )
        progress_label.config(text="Cancelling download...")

    # Open progress window on the main thread
    window, progress_bar, progress_label, cancel_button = open_progress_window(root, cancel_download)

    # Update progress through Tkinter's event loop
    def update_progress(percent, status="Downloading..."):

        def update():
            if window.winfo_exists():
                progress_bar["value"] = percent
                progress_label.config(
                    text=f"{status} {percent:.1f}%"
                )

        root.after(0, update)

    # Run download in background
    def download_task():
        try:
            info = start_download(
                url=url,
                path=path,
                quality=quality,
                format_type=format_type,
                file_name=file_name,
                progress_callback=update_progress,
                cancel_event=cancel_event
            )

            root.after(
                0,
                lambda: finish_download(
                    root, window, download_btn, True, info
                )
            )
            
        except DownloadCancelled:
            root.after(
                0,
                lambda: finish_download(
                    root, window, download_btn, False, "cancelled"
                )
            )

        except Exception as e:
            root.after(
                0,
                lambda error=str(e): finish_download(
                    root, window, download_btn, False, error
                )
            )


    threading.Thread(
        target=download_task,
        daemon=True
    ).start()