import os
import re
import yt_dlp  # type: ignore
from tkinter import messagebox
import winreg



class DownloadCancelled(Exception):
    pass

def get_default_browser():
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\Shell\Associations\UrlAssociations\https\UserChoice"
        )

        prog_id, _ = winreg.QueryValueEx(key, "ProgId")
        winreg.CloseKey(key)

        if "Chrome" in prog_id:
            return "chrome"
        elif "Firefox" in prog_id:
            return "firefox"
        elif "Edge" in prog_id or "MSEdge" in prog_id:
            return "edge"

    except Exception as e:
        print("Could not detect default browser:", e)

    return None

def get_video_info(url, extract_flat=False):
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "extract_flat": extract_flat,
        "ignoreerrors": True
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        return ydl.extract_info(url, download=False)


def clean_filename(name):

    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", str(name))

    return name.strip(" .")


def format_filename(file_name, info, index=1):

    replacements = {
        "<title>": info.get("title") or "",
        "<channel>": info.get("channel") or "",
        "<views>": str(info.get("view_count") or ""),
        "<likes>": str(info.get("like_count") or ""),
        "<comments>": str(info.get("comment_count") or ""),
        "<duration>": str(info.get("duration") or ""),
        "<description>": info.get("description") or "",
        "<upload_date>": info.get("upload_date") or "",
        "<tags>": ", ".join(info.get("tags") or []),
        "<id>": info.get("id") or "",
        "<ext>": info.get("ext") or "",
        "<uploader>": info.get("uploader") or "",
        "<channel_id>": info.get("channel_id") or "",
        "<resolution>": info.get("resolution") or "",
        "<fps>": str(info.get("fps") or ""),
        "<width>": str(info.get("width") or ""),
        "<height>": str(info.get("height") or ""),
        "<filesize>": str(
            info.get("filesize")
            or info.get("filesize_approx")
            or ""
        ),
        "<webpage_url>": info.get("webpage_url") or "",
        "<categories>": ", ".join(info.get("categories") or []),
        "<language>": info.get("language") or "",
        "<playlist>": info.get("playlist_title") or "",
        "<i>": str(index)
    }

    for placeholder, value in replacements.items():
        file_name = file_name.replace(placeholder, value)

    return file_name


def get_video_url(entry):

    video_url = entry.get("webpage_url") or entry.get("url")

    if not video_url:
        video_id = entry.get("id")

        if video_id:
            video_url = f"https://www.youtube.com/watch?v={video_id}"

    if not video_url:
        raise ValueError("Could not determine video URL.")

    if not video_url.startswith(("http://", "https://")):
        video_url = f"https://www.youtube.com/watch?v={video_url}"

    return video_url


def start_download(
    url,
    path,
    quality,
    format_type,
    file_name="",
    progress_callback=None,
    cancel_event=None
):

    os.makedirs(path, exist_ok=True)

    # Get video or playlist information
    info = get_video_info(url, extract_flat=True)

    # Default filename
    if not file_name:
        file_name = "<title>"

    # Detect playlist
    is_playlist = (
        info.get("_type") == "playlist"
        or info.get("entries") is not None
    )

    if is_playlist:

        playlist_title = info.get("title") or "Playlist"

        entries = [
            entry for entry in info.get("entries", [])
            if entry is not None
        ]

        total = len(entries)

        if total == 0:
            raise ValueError("No available videos found in playlist.")

        # Download every playlist video
        failed_videos = []
        successful_videos = []

        for index, entry in enumerate(entries, start=1):

            if cancel_event and cancel_event.is_set():
                raise DownloadCancelled()

            video_title = entry.get("title", f"Video {index}")

            try:
                video_url = get_video_url(entry)

                # Metadata extraction can fail too!
                video_info = get_video_info(video_url)
                video_info["playlist_title"] = playlist_title

                download_single_video(
                    url=video_url,
                    path=path,
                    quality=quality,
                    format_type=format_type,
                    file_name=file_name,
                    info=video_info,
                    progress_callback=progress_callback,
                    index=index,
                    total=total,
                    cancel_event=cancel_event
                )

                successful_videos.append(video_title)

            except DownloadCancelled:
                raise

            except Exception as e:
                failed_videos.append({
                    "title": video_title,
                    "error": str(e)
                })

                print(
                    f"Skipping video {index}/{total}: "
                    f"{video_title} - {e}"
                )

                continue

        if cancel_event and cancel_event.is_set():
            raise DownloadCancelled()

        info["download_summary"] = {
            "successful": successful_videos,
            "failed": failed_videos
        }

        if not successful_videos:
            raise Exception(
                "No videos could be downloaded. "
                f"{len(failed_videos)} videos failed."
            )

        return info

    else:

        # Single video
        return download_single_video(
            url=url,
            path=path,
            quality=quality,
            format_type=format_type,
            file_name=file_name,
            info=info,
            progress_callback=progress_callback
        )


def download_single_video(
    url,
    path,
    quality,
    format_type,
    file_name,
    info,
    progress_callback=None,
    index=1,
    total=1,
    cancel_event=None
):

    # Generate filename using metadata
    file_name = format_filename(file_name, info, index)

    file_name = clean_filename(file_name)

    if not file_name:
        file_name = "download"

    # Progress hook
    def progress_hook(data):

        if cancel_event and cancel_event.is_set():
            raise yt_dlp.utils.DownloadError(
                "Download cancelled by user"
            )

        if data["status"] == "downloading":

            total_bytes = (
                data.get("total_bytes")
                or data.get("total_bytes_estimate")
            )

            downloaded = data.get("downloaded_bytes", 0)

            if total_bytes and progress_callback:

                percent = downloaded / total_bytes * 100

                # Overall playlist progress
                overall_percent = (
                    (index - 1 + percent / 100) / total
                ) * 100

                progress_callback(
                    overall_percent,
                    f"Downloading {index}/{total}..."
                )

        elif data["status"] == "finished":

            if progress_callback:
                progress_callback(
                    (index / total) * 100,
                    f"Processing {index}/{total}..."
                )

    ydl_opts = {
        "outtmpl": os.path.join(path, file_name + ".%(ext)s"),
        "progress_hooks": [progress_hook],
        "noplaylist": True
    }

    # browser = get_default_browser()

    # if browser:
    #     ydl_opts["cookiesfrombrowser"] = ("opera",)

    # Video
    if format_type.lower() == "video":

        quality_map = {
            "Best": "bestvideo+bestaudio/best",
            "2160p": "bestvideo[height<=2160]+bestaudio/best",
            "1440p": "bestvideo[height<=1440]+bestaudio/best",
            "1080p": "bestvideo[height<=1080]+bestaudio/best",
            "720p": "bestvideo[height<=720]+bestaudio/best",
            "480p": "bestvideo[height<=480]+bestaudio/best",
            "360p": "bestvideo[height<=360]+bestaudio/best"
        }

        ydl_opts["format"] = quality_map.get(
            quality,
            "bestvideo+bestaudio/best"
        )

        ydl_opts["merge_output_format"] = "mp4"

    # Audio
    elif format_type.lower() == "audio":

        ydl_opts.update({
            "format": "bestaudio/best",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "320"
            }]
        })

    else:
        raise ValueError("Unsupported format type")

    # Download

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

    except Exception:
        if cancel_event and cancel_event.is_set():
            raise DownloadCancelled()
        raise

    return info

def finish_download(root, window, download_btn, success, result=None):

    # Close progress window
    if window.winfo_exists():
        window.grab_release()
        window.destroy()

    # Re-enable button
    download_btn.config(state="normal")

    if success:
        messagebox.showinfo(
            "Download complete",
            "Your download has finished successfully!",
            parent=root
        )

        # Metadata is available here if you want to display it
        print("Downloaded video:", result.get("title"))

    if result == "cancelled":
        messagebox.showinfo(
            "Download Cancelled",
            "The download was cancelled."
        )

    else:
        messagebox.showerror(
            "Download failed",
            str(result),
            parent=root
        )